"""Tool thu du lieu PC <- MCU cho RACK V2 (Python 3.10+; can pyserial khi dung cong that).

MCU gui MOT khung nhi phan cho moi su kien trigger (dac ta: KHUNG_TRUYEN_PC_MCU.md).
Tool di theo lich trials.csv (thu tu co dinh), voi moi luot PENDING:
  hien ma luot/vung/diem/muc -> nguoi thao tac nhan Enter de ARM -> go -> nhan khung
  -> luu khung tho (.bin) -> kiem CRC, toc do, mat mau, clipping, do dai -> ghi
  signals/Txxx.csv (t_ms,s1,s2; -20..+100 ms) -> nguoi thao tac xac nhan OK/FAIL + ly do
  -> chi cap nhat cot status/note cua dong do trong trials.csv, them dong run_metadata.csv.
Khong ghi de file tin hieu da co; khong doi nhan/split/thu tu; FAIL giu ID va ly do.
Khong danh FAIL vi thuat toan doan sai hay tin hieu yeu don thuan (Huong dan muc 5).

Lenh:
  python capture_pc_mcu.py --list-ports
  python capture_pc_mcu.py --config capture_config.json --port COM5
  python capture_pc_mcu.py --decode file.bin --out file.csv --config capture_config.json
  python capture_pc_mcu.py --simulate --config capture_config.json --workdir THU_MUC_TAM
       (gia lap MCU de tap thao tac; tu choi ghi vao 03_raw; KHONG phai du lieu)
"""
import argparse, csv, datetime as dt, json, math, os, random, shutil, struct, sys, time, zlib
from pathlib import Path

MAGIC = b'RKV1'
HDR = struct.Struct('<4sBBHIHHII')      # 24 byte
FLAG_CLIP1, FLAG_CLIP2, FLAG_OVERRUN, FLAG_EXT_TRIG = 1, 2, 4, 8
META_FIELDS = ['trial_id', 'block_id', 'session_id', 'timestamp', 'load_id', 'sensor1_id', 'sensor2_id', 'fs_hz',
               'unit', 'gain1', 'gain2', 'trigger_method', 'qc_clipping', 'qc_sync', 'qc_missing', 'raw_path',
               'photo_path', 'note']
DEFAULT_CFG = {
    'baud': 921600, 'timeout_s': 30, 'adc_bits': 12, 'adc_signed': False,
    'unit': 'count', 'scale_s1': 1.0, 'scale_s2': 1.0, 'offset_s1': 0.0, 'offset_s2': 0.0,
    'fs_min_hz': 8000, 'n_pre_min': 160, 'post_ms_min': 100.0,
    'sensor1_id': '', 'sensor2_id': '', 'gain1': '', 'gain2': '', 'trigger_method': '',
    'block_id': '', 'session_id': '', 'arm_command': 'ARM\n'}


class FrameError(ValueError):
    pass


def build_frame(seq, fs, s1, s2, n_pre, flags=0, tick_us=0, counter0=0):
    n = len(s1)
    body = HDR.pack(MAGIC, 1, flags, seq & 0xFFFF, fs, n_pre, n - n_pre, tick_us, counter0)
    body += b''.join(struct.pack('<hh', int(x), int(y)) for x, y in zip(s1, s2))
    return body + struct.pack('<I', zlib.crc32(body) & 0xFFFFFFFF)


def parse_frame(buf):
    if len(buf) < HDR.size + 4:
        raise FrameError('Khung qua ngan')
    magic, ver, flags, seq, fs, n_pre, n_post, tick, c0 = HDR.unpack_from(buf)
    if magic != MAGIC or ver != 1:
        raise FrameError('Sai magic/phien ban khung')
    n = n_pre + n_post
    need = HDR.size + 4 * n + 4
    if len(buf) != need:
        raise FrameError(f'Do dai {len(buf)} != {need}')
    (crc,) = struct.unpack_from('<I', buf, need - 4)
    if zlib.crc32(buf[:need - 4]) & 0xFFFFFFFF != crc:
        raise FrameError('Sai CRC32')
    raw = struct.unpack_from(f'<{2 * n}h', buf, HDR.size)
    return dict(flags=flags, seq=seq, fs=fs, n_pre=n_pre, n_post=n_post, tick_us=tick, counter0=c0,
                s1=list(raw[0::2]), s2=list(raw[1::2]))


def read_frame(stream, timeout_s):
    """Tim magic, doc header, doc phan con lai. stream co read(n)."""
    end = time.monotonic() + timeout_s
    win = b''
    while time.monotonic() < end:
        c = stream.read(1)
        if not c:
            continue
        win = (win + c)[-4:]
        if win == MAGIC:
            rest = _read_exact(stream, HDR.size - 4, end)
            hdr = MAGIC + rest
            _, _, _, _, _, n_pre, n_post, _, _ = HDR.unpack(hdr)
            body = _read_exact(stream, 4 * (n_pre + n_post) + 4, end)
            return hdr + body
    return None


def _read_exact(stream, n, end):
    out = b''
    while len(out) < n:
        if time.monotonic() > end:
            raise FrameError('Het thoi gian giua khung (mat byte?)')
        out += stream.read(n - len(out))
    return out


def qc(fr, cfg):
    """Kiem tra chat luong thu. Tra ve (danh sach loi FAIL, danh sach canh bao, cot qc)."""
    fails, warns = [], []
    bits = cfg['adc_bits']
    lo, hi = (-(1 << (bits - 1)), (1 << (bits - 1)) - 1) if cfg['adc_signed'] else (0, (1 << bits) - 1)
    clip = []
    for k, x, fl in (('s1', fr['s1'], FLAG_CLIP1), ('s2', fr['s2'], FLAG_CLIP2)):
        if fr['flags'] & fl or any(v <= lo or v >= hi for v in x):
            clip.append(k)
    if clip:
        fails.append('clipping ' + '+'.join(clip))
    if fr['flags'] & FLAG_OVERRUN:
        fails.append('mat mau (DMA overrun bao tu MCU)')
    if fr['fs'] < cfg['fs_min_hz']:
        fails.append(f"fs {fr['fs']} Hz < {cfg['fs_min_hz']} Hz")
    if fr['n_pre'] < cfg['n_pre_min'] or fr['n_pre'] * 1000 / max(fr['fs'], 1) < 19.8:
        fails.append(f"pre-trigger {fr['n_pre']} mau khong du 20 ms")
    if (fr['n_post'] - 1) * 1000 / max(fr['fs'], 1) < cfg['post_ms_min'] - 0.2:
        fails.append(f"post-trigger {fr['n_post']} mau khong du {cfg['post_ms_min']} ms")
    if fr['flags'] & FLAG_EXT_TRIG == 0 and cfg.get('trigger_method', '').lower().startswith('ext'):
        warns.append('cau hinh noi trigger ngoai nhung khung khong co co EXT_TRIG')
    cols = dict(qc_clipping='FAIL ' + '+'.join(clip) if clip else 'OK',
                qc_sync='OK (cung khung ADC kep, moc chung)',
                qc_missing='FAIL overrun' if fr['flags'] & FLAG_OVERRUN else 'OK')
    return fails, warns, cols


def to_rows(fr, cfg):
    fs = fr['fs']
    return [((i - fr['n_pre']) * 1000.0 / fs,
             x * cfg['scale_s1'] + cfg['offset_s1'], y * cfg['scale_s2'] + cfg['offset_s2'])
            for i, (x, y) in enumerate(zip(fr['s1'], fr['s2']))]


def write_signal(path, fr, cfg):
    path = Path(path)
    if path.exists():
        raise FileExistsError(f'{path} da ton tai: khong ghi de du lieu goc')
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['t_ms', 's1', 's2'])
        for t, a, b in to_rows(fr, cfg):
            w.writerow([f'{t:.6f}', repr(a) if isinstance(a, float) else a, repr(b) if isinstance(b, float) else b])
    os.replace(tmp, path)


def update_trial(trials_path, tid, status, note):
    """Chi doi status/note cua dung mot dong; giu thu tu cot, thu tu dong."""
    p = Path(trials_path)
    with p.open(encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f); fields = rd.fieldnames; rows = list(rd)
    hit = [r for r in rows if r['trial_id'] == tid]
    if len(hit) != 1 or hit[0]['status'] != 'PENDING':
        raise SystemExit(f'{tid}: khong tim thay hoac khong con PENDING; dung de tranh ghi sai')
    hit[0]['status'], hit[0]['note'] = status, note
    tmp = p.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    os.replace(tmp, p)


def append_meta(path, row):
    p = Path(path)
    new = not p.exists() or p.stat().st_size == 0
    if not new:
        with p.open(encoding='utf-8-sig', newline='') as f:
            fields = next(csv.reader(f))
        if any(r for r in csv.DictReader(p.open(encoding='utf-8-sig')) if r['trial_id'] == row['trial_id']):
            raise SystemExit(f"run_metadata da co {row['trial_id']}")
    else:
        fields = META_FIELDS
    with p.open('a', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        if new:
            w.writeheader()
        w.writerow(row)


class SimMCU:
    """MCU gia lap: tra mot khung tong hop sau lenh ARM. Chi de tap/test tool."""
    def __init__(self, schedule, fs=8000, seed=1):
        self.rng = random.Random(seed); self.buf = b''; self.fs = fs; self.seq = 0
        self.zone_of = {r['trial_id']: r['zone'] for r in schedule}; self.current = None

    def write(self, data):
        self.seq += 1
        z = self.zone_of.get(self.current, 'M')
        ratio = {'A': 2.0, 'M': 1.0, 'B': 0.5}[z]
        n_pre, n_post = 160, 801
        s1, s2 = [], []
        for i in range(n_pre + n_post):
            t = (i - n_pre) / self.fs
            env = math.exp(-t / 0.02) * math.sin(2 * math.pi * 180 * t) if t >= 0 else 0.0
            s1.append(2048 + int(600 * ratio ** 0.5 * env + self.rng.gauss(0, 3)))
            s2.append(2048 + int(600 / ratio ** 0.5 * env + self.rng.gauss(0, 3)))
        self.buf += b'\x00\x11junk' + build_frame(self.seq, self.fs, s1, s2, n_pre, flags=FLAG_EXT_TRIG)

    def read(self, n):
        out, self.buf = self.buf[:n], self.buf[n:]
        return out


def ask(prompt, auto):
    if auto is not None:
        a = auto.pop(0) if auto else 'q'
        print(prompt + a)
        return a
    return input(prompt)


def run_session(a, cfg, port, auto=None):
    trials, signals, raw, meta = Path(a.trials), Path(a.signals), Path(a.raw), Path(a.metadata)
    with trials.open(encoding='utf-8-sig', newline='') as f:
        sched = list(csv.DictReader(f))
    bak = trials.with_name(trials.stem + '_truoc_phien_' + dt.datetime.now().strftime('%Y%m%d_%H%M%S') + '.csv')
    shutil.copy2(trials, bak)
    log_path = Path(a.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log = log_path.open('a', encoding='utf-8')
    def L(msg):
        line = f'{dt.datetime.now().isoformat(timespec="seconds")} {msg}'
        print(line); log.write(line + '\n'); log.flush()
    L(f'BAT DAU phien {cfg["session_id"] or "(chua dat)"}; trials={trials} sao luu={bak.name}; '
      f'unit={cfg["unit"]} scale=({cfg["scale_s1"]},{cfg["scale_s2"]}) sim={bool(a.simulate)}')
    for r in sched:
        if r['status'] != 'PENDING':
            continue
        tid = r['trial_id']
        if (signals / (tid + '.csv')).exists():
            L(f'{tid}: da co file tin hieu nhung status PENDING -> DUNG, kiem tra tay'); break
        print(f"\n=== {tid} | {r['split']} | tai={r['load']} | VUNG {r['zone']}-{r['point']} | muc {r['energy']} | lap {r['repeat']}")
        c = ask('Enter = ARM roi go; s = bo qua (giu PENDING); q = dung phien: ', auto).strip().lower()
        if c == 'q':
            break
        if c == 's':
            L(f'{tid}: bo qua, van PENDING'); continue
        if isinstance(port, SimMCU):
            port.current = tid
        port.write(cfg['arm_command'].encode())
        t_arm = dt.datetime.now().isoformat(timespec='milliseconds')
        while True:
            try:
                buf = read_frame(port, cfg['timeout_s'])
            except FrameError as e:
                buf, err = None, str(e)
            else:
                err = 'khong nhan duoc khung (het thoi gian)' if buf is None else ''
            if buf is not None:
                break
            L(f'{tid}: {err}')
            c = ask('Chua ghi gi cho luot nay. w = cho them (chua go/trigger chua kich); f = danh FAIL "khong thu duoc": ', auto).strip().lower()
            if c == 'f':
                note = ask('Ly do FAIL (bat buoc): ', auto).strip() or err
                update_trial(trials, tid, 'FAIL', note)
                append_meta(meta, dict(trial_id=tid, block_id=cfg['block_id'], session_id=cfg['session_id'], timestamp=t_arm,
                                       load_id=r['load'], sensor1_id=cfg['sensor1_id'], sensor2_id=cfg['sensor2_id'], unit=cfg['unit'],
                                       gain1=cfg['gain1'], gain2=cfg['gain2'], trigger_method=cfg['trigger_method'],
                                       qc_missing='FAIL khong co khung', note=note))
                L(f'{tid}: FAIL - {note}'); break
            port.write(cfg['arm_command'].encode())
        if buf is None:
            continue
        raw.mkdir(parents=True, exist_ok=True)
        rawp = raw / f'{tid}.bin'
        if rawp.exists():
            rawp = raw / f'{tid}_{dt.datetime.now().strftime("%H%M%S")}.bin'
        rawp.write_bytes(buf)
        try:
            fr = parse_frame(buf)
            fails, warns, cols = qc(fr, cfg)
        except FrameError as e:
            fr, fails, warns, cols = None, [f'khung hong: {e}'], [], dict(qc_missing=f'FAIL {e}')
        if fr:
            write_signal(signals / f'{tid}.csv', fr, cfg)
            pk1 = max(abs(v - fr['s1'][0]) for v in fr['s1']); pk2 = max(abs(v - fr['s2'][0]) for v in fr['s2'])
            L(f"{tid}: khung seq={fr['seq']} fs={fr['fs']} n_pre={fr['n_pre']} n_post={fr['n_post']} flags=0x{fr['flags']:02x} "
              f"peak~(s1={pk1}, s2={pk2}) raw={rawp.name}")
        for w in warns:
            L(f'{tid}: CANH BAO {w}')
        if fails:
            L(f'{tid}: QC KHONG DAT: {"; ".join(fails)}')
            c = ask('QC khong dat -> FAIL. Ghi chu them (Enter = dung ly do tu dong): ', auto).strip()
            status, note = 'FAIL', '; '.join(fails) + (f' | {c}' if c else '')
        else:
            c = ask('QC tu dong dat. o = OK; f = FAIL (loi thu nhin thay: ga long, tai dich...): ', auto).strip().lower()
            if c == 'f':
                status, note = 'FAIL', ask('Ly do FAIL (bat buoc): ', auto).strip() or 'FAIL do nguoi thao tac (chua ghi ly do)'
            else:
                status, note = 'OK', ask('Ghi chu (tuy chon): ', auto).strip()
        update_trial(trials, tid, status, note)
        append_meta(meta, dict(trial_id=tid, block_id=cfg['block_id'], session_id=cfg['session_id'], timestamp=t_arm,
                               load_id=r['load'], sensor1_id=cfg['sensor1_id'], sensor2_id=cfg['sensor2_id'],
                               fs_hz=fr['fs'] if fr else '', unit=cfg['unit'], gain1=cfg['gain1'], gain2=cfg['gain2'],
                               trigger_method=cfg['trigger_method'], raw_path=os.path.relpath(rawp, trials.parent), note=note, **cols))
        L(f'{tid}: {status} {note}')
    L('KET THUC phien'); log.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config'); ap.add_argument('--port')
    ap.add_argument('--trials', default='trials.csv'); ap.add_argument('--signals', default='signals')
    ap.add_argument('--raw', default='raw_mcu'); ap.add_argument('--metadata', default='run_metadata.csv')
    ap.add_argument('--log', default=f'capture_{dt.date.today().isoformat()}.log')
    ap.add_argument('--list-ports', action='store_true')
    ap.add_argument('--decode'); ap.add_argument('--out')
    ap.add_argument('--simulate', action='store_true'); ap.add_argument('--workdir')
    ap.add_argument('--auto', help=argparse.SUPPRESS)
    a = ap.parse_args()
    cfg = dict(DEFAULT_CFG)
    if a.config:
        cfg.update(json.loads(Path(a.config).read_text(encoding='utf-8')))
    if a.list_ports:
        from serial.tools import list_ports
        for p in list_ports.comports():
            print(p.device, '-', p.description)
        return
    if a.decode:
        fr = parse_frame(Path(a.decode).read_bytes())
        fails, warns, _ = qc(fr, cfg)
        print('QC:', 'DAT' if not fails else '; '.join(fails))
        out = a.out or str(Path(a.decode).with_suffix('.csv'))
        write_signal(out, fr, cfg); print('Da ghi', out); return
    auto = a.auto.split('|') if a.auto is not None else None
    if a.simulate:
        wd = Path(a.workdir or 'GIA_LAP_KHONG_PHAI_DU_LIEU')
        if '03_raw' in wd.resolve().parts:
            raise SystemExit('Che do gia lap khong duoc ghi vao 03_raw')
        wd.mkdir(parents=True, exist_ok=True)
        if not (wd / 'trials.csv').exists():
            shutil.copy2(a.trials, wd / 'trials.csv')
        a.trials, a.signals, a.raw = str(wd / 'trials.csv'), str(wd / 'signals'), str(wd / 'raw_mcu')
        a.metadata, a.log = str(wd / 'run_metadata.csv'), str(wd / 'capture_GIA_LAP.log')
        with open(a.trials, encoding='utf-8-sig') as f:
            port = SimMCU(list(csv.DictReader(f)))
        cfg['timeout_s'] = 1
        run_session(a, cfg, port, auto); return
    if not a.port:
        raise SystemExit('Can --port (vd COM5) hoac --simulate')
    try:
        import serial
    except ImportError:
        raise SystemExit('Thieu pyserial: python -m pip install pyserial')
    with serial.Serial(a.port, cfg['baud'], timeout=0.05) as port:
        port.reset_input_buffer()
        run_session(a, cfg, port, auto)


if __name__ == '__main__':
    main()
