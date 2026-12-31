"""Tool thu du lieu PC <- STM32 qua USB-CDC/UART cho RACK V2 (Python 3.10+; can pyserial khi dung cong that).
 
MCU gui MOT khung cho moi su kien trigger, mac dinh 960 mau/kenh o 8 kHz (160 truoc trigger
+ 800 tu t = 0 -> -20 ... +99,875 ms). Hai dinh dang (dac ta: KHUNG_TRUYEN_PC_MCU.md):
  bin : khung nhi phan RKV1 (nhanh, co CRC32; tuy chon kem timestamp tung mau)
  text: dong CSV "t_us,s1,s2" giua "#RKV1T ..." va "#END" (de viet bang printf)
Tool di theo lich trials.csv (thu tu co dinh). Voi moi luot PENDING:
  hien ma luot -> Enter de ARM -> go -> nhan khung -> luu khung tho -> KIEM TRA TUC THI:
  dt (buoc lay mau that neu co timestamp), fs, mat mau/khoang trong, clipping tung kenh,
  dinh phang, do dai -20..+100 ms, va chay chinh ham features() cua P01/analyze.py
  -> ghi signals/Txxx.csv (t_ms,s1,s2) -> nguoi thao tac xac nhan OK/FAIL + ly do
  -> chi cap nhat status/note cua dong do trong trials.csv, them dong run_metadata.csv, ghi log.
Khong ghi de file tin hieu da co; khong doi nhan/split/thu tu; FAIL giu ID va ly do.
Khong danh FAIL vi thuat toan doan sai hay tin hieu yeu don thuan (Huong dan muc 5).
 
Lenh:
  python capture_pc_mcu.py --list-ports
  python capture_pc_mcu.py --config capture_config.json --port COM5 [--format bin|text]
  python capture_pc_mcu.py --decode T001.bin [--out T001.csv] --config capture_config.json
  python capture_pc_mcu.py --simulate --config capture_config.json --workdir THU_MUC_TAM
       (gia lap MCU de tap thao tac; tu choi ghi vao 03_raw; KHONG phai du lieu)
"""
import argparse, csv, datetime as dt, json, math, os, random, shutil, statistics as st, struct, sys, time, zlib
from pathlib import Path
 
MAGIC = b'RKV1'
TEXT_MAGIC = b'#RKV1T'
HDR = struct.Struct('<4sBBHIHHII')      # 24 byte
FLAG_CLIP1, FLAG_CLIP2, FLAG_OVERRUN, FLAG_EXT_TRIG, FLAG_TSTAMP = 1, 2, 4, 8, 16
META_FIELDS = ['trial_id', 'block_id', 'session_id', 'timestamp', 'load_id', 'sensor1_id', 'sensor2_id', 'fs_hz',
               'unit', 'gain1', 'gain2', 'trigger_method', 'qc_clipping', 'qc_sync', 'qc_missing', 'raw_path',
               'photo_path', 'note']
DEFAULT_CFG = {
    'baud': 921600, 'timeout_s': 30, 'format': 'bin', 'adc_bits': 12, 'adc_signed': False,
    'unit': 'count', 'scale_s1': 1.0, 'scale_s2': 1.0, 'offset_s1': 0.0, 'offset_s2': 0.0,
    'fs_min_hz': 8000, 'dt_tol_frac': 0.10, 'flat_run_warn': 3,
    'sensor1_id': '', 'sensor2_id': '', 'gain1': '', 'gain2': '', 'trigger_method': '',
    'block_id': '', 'session_id': '', 'arm_command': 'ARM\n'}
HERE = Path(__file__).resolve().parent
 
 
class FrameError(ValueError):
    pass
 
 
# ---------------------------------------------------------------- khung nhi phan
def build_frame(seq, fs, s1, s2, n_pre, flags=0, tick_us=0, counter0=0, t_us=None):
    n = len(s1)
    if t_us is not None:
        flags |= FLAG_TSTAMP
    body = HDR.pack(MAGIC, 1, flags, seq & 0xFFFF, fs, n_pre, n - n_pre, tick_us, counter0)
    body += b''.join(struct.pack('<hh', int(x), int(y)) for x, y in zip(s1, s2))
    if t_us is not None:
        body += struct.pack(f'<{n}I', *[int(v) & 0xFFFFFFFF for v in t_us])
    return body + struct.pack('<I', zlib.crc32(body) & 0xFFFFFFFF)
 
 
def frame_len(flags, n):
    return HDR.size + 4 * n + (4 * n if flags & FLAG_TSTAMP else 0) + 4
 
 
def parse_frame(buf):
    if len(buf) < HDR.size + 4:
        raise FrameError('Khung qua ngan')
    magic, ver, flags, seq, fs, n_pre, n_post, tick, c0 = HDR.unpack_from(buf)
    if magic != MAGIC or ver != 1:
        raise FrameError('Sai magic/phien ban khung')
    n = n_pre + n_post
    need = frame_len(flags, n)
    if len(buf) != need:
        raise FrameError(f'Do dai {len(buf)} != {need}')
    (crc,) = struct.unpack_from('<I', buf, need - 4)
    if zlib.crc32(buf[:need - 4]) & 0xFFFFFFFF != crc:
        raise FrameError('Sai CRC32')
    raw = struct.unpack_from(f'<{2 * n}h', buf, HDR.size)
    t_us = list(struct.unpack_from(f'<{n}I', buf, HDR.size + 4 * n)) if flags & FLAG_TSTAMP else None
    return dict(flags=flags, seq=seq, fs=fs, n_pre=n_pre, n_post=n_post, tick_us=tick, counter0=c0,
                s1=list(raw[0::2]), s2=list(raw[1::2]), t_us=t_us)
 
 
# ---------------------------------------------------------------- khung van ban
def parse_text_frame(buf):
    """#RKV1T seq=.. fs=.. n_pre=.. n_post=.. flags=..\\n t_us,s1,s2 ... \\n#END"""
    lines = [l.strip() for l in buf.decode('ascii', errors='replace').splitlines() if l.strip()]
    if not lines or not lines[0].startswith('#RKV1T'):
        raise FrameError('Thieu dong #RKV1T')
    kv = dict(x.split('=', 1) for x in lines[0].split()[1:] if '=' in x)
    try:
        fs, n_pre, n_post = int(kv['fs']), int(kv['n_pre']), int(kv['n_post'])
        flags, seq = int(kv.get('flags', '0'), 0), int(kv.get('seq', '0'))
    except (KeyError, ValueError) as e:
        raise FrameError(f'Header van ban sai: {e}')
    body = [l for l in lines[1:] if not l.startswith('#') and not l.lower().startswith('t_us')]
    t_us, s1, s2 = [], [], []
    for l in body:
        p = l.split(',')
        if len(p) != 3:
            raise FrameError(f'Dong sai dinh dang: {l[:40]}')
        try:
            t_us.append(int(p[0])); s1.append(int(p[1])); s2.append(int(p[2]))
        except ValueError:
            raise FrameError(f'Dong khong phai so: {l[:40]}')
    if len(s1) != n_pre + n_post:
        raise FrameError(f'So mau {len(s1)} != n_pre+n_post {n_pre + n_post} (mat dong?)')
    return dict(flags=flags | FLAG_TSTAMP, seq=seq, fs=fs, n_pre=n_pre, n_post=n_post, tick_us=0, counter0=0,
                s1=s1, s2=s2, t_us=t_us)
 
 
def read_frame(stream, timeout_s, fmt='bin'):
    """Tra ve bytes cua mot khung (bin hoac text) hoac None neu het gio."""
    end = time.monotonic() + timeout_s
    win = b''
    magic = MAGIC if fmt == 'bin' else TEXT_MAGIC
    while time.monotonic() < end:
        c = stream.read(1)
        if not c:
            continue
        win = (win + c)[-len(magic):]
        if win != magic:
            continue
        if fmt == 'bin':
            hdr = MAGIC + _read_exact(stream, HDR.size - 4, end)
            _, _, flags, _, _, n_pre, n_post, _, _ = HDR.unpack(hdr)
            return hdr + _read_exact(stream, frame_len(flags, n_pre + n_post) - HDR.size, end)
        out = magic
        while not out.rstrip().endswith(b'#END'):
            if time.monotonic() > end:
                raise FrameError('Het thoi gian truoc #END (mat dong?)')
            out += stream.read(4096)
        return out
    return None
 
 
def _read_exact(stream, n, end):
    out = b''
    while len(out) < n:
        if time.monotonic() > end:
            raise FrameError('Het thoi gian giua khung (mat byte?)')
        out += stream.read(n - len(out))
    return out
 
 
def decode(buf):
    return parse_text_frame(buf) if buf.startswith(TEXT_MAGIC) else parse_frame(buf)
 
 
# ---------------------------------------------------------------- kiem tra tuc thi
def times_ms(fr):
    """t_ms tuong doi trigger: dung timestamp that neu co, neu khong dung luoi fs khai bao."""
    if fr.get('t_us'):
        t0 = fr['t_us'][fr['n_pre']]
        return [(((u - t0 + (1 << 31)) & 0xFFFFFFFF) - (1 << 31)) / 1000.0 for u in fr['t_us']], True  # chiu tran uint32
    return [(i - fr['n_pre']) * 1000.0 / fr['fs'] for i in range(fr['n_pre'] + fr['n_post'])], False
 
 
def qc(fr, cfg):
    """Tra ve (loi FAIL, canh bao, cot qc cho run_metadata, so lieu tom tat)."""
    fails, warns = [], []
    bits = cfg['adc_bits']
    lo, hi = (-(1 << (bits - 1)), (1 << (bits - 1)) - 1) if cfg['adc_signed'] else (0, (1 << bits) - 1)
    stats = {}
    # --- dt / fs / mat mau
    t, measured = times_ms(fr)
    dts = [y - x for x, y in zip(t, t[1:])]
    if any(d <= 0 for d in dts):
        fails.append('thoi gian khong tang (timestamp lui/trung)')
    dmed = st.median(dts)
    dev = max(abs(d - dmed) for d in dts) / dmed if dmed > 0 else float('inf')
    gaps = sum(1 for d in dts if d > 1.5 * dmed)
    fs_meas = 1000.0 / dmed if dmed > 0 else 0
    stats.update(dt_median_us=round(dmed * 1000, 3), dt_min_us=round(min(dts) * 1000, 3),
                 dt_max_us=round(max(dts) * 1000, 3), dt_dev_pct=round(100 * dev, 2), gaps=gaps,
                 fs_meas=round(fs_meas, 1), dt_source='timestamp MCU' if measured else 'fs khai bao (chua do)')
    if fs_meas < cfg['fs_min_hz'] * 0.993:      # analyze.py: dt <= 0.126 ms
        fails.append(f'fs {fs_meas:.0f} Hz < {cfg["fs_min_hz"]} Hz')
    if dev > cfg['dt_tol_frac']:
        fails.append(f'dt lech {100 * dev:.1f}% > {100 * cfg["dt_tol_frac"]:.0f}% (khong deu)')
    if gaps:
        fails.append(f'{gaps} khoang trong > 1,5 dt (mat mau)')
    if fr['flags'] & FLAG_OVERRUN:
        fails.append('mat mau (DMA overrun bao tu MCU)')
    if measured and abs(fs_meas - fr['fs']) / fr['fs'] > 0.01:
        warns.append(f'fs do {fs_meas:.1f} Hz lech fs khai bao {fr["fs"]} Hz > 1%')
    # --- do dai: dung dieu kien cua analyze.py
    npre = sum(1 for x in t if -20 <= x < 0)
    stats.update(n=len(t), n_pre_20ms=npre, t_first=round(t[0], 3), t_last=round(t[-1], 3))
    if t[0] > -19.8 or npre < 20:
        fails.append(f'pre-trigger chi tu {t[0]:.2f} ms (can <= -19,8 ms)')
    if t[-1] < 99.8:
        fails.append(f'post-trigger toi {t[-1]:.2f} ms (can >= 99,8 ms)')
    # --- clipping / dinh phang tung kenh
    clip = []
    for k, x, fl in (('s1', fr['s1'], FLAG_CLIP1), ('s2', fr['s2'], FLAG_CLIP2)):
        rail = sum(1 for v in x if v <= lo or v >= hi)
        mx, mn = max(x), min(x)
        run = best = 0
        for v in x:
            run = run + 1 if v in (mx, mn) else 0
            best = max(best, run)
        pre = x[:fr['n_pre']]
        off = st.mean(pre) if pre else 0
        pk = max(abs(v - off) for v in x[fr['n_pre']:]) if fr['n_post'] else 0
        stats.update({f'{k}_min': mn, f'{k}_max': mx, f'{k}_rail': rail, f'{k}_flat': best,
                      f'{k}_peak': round(pk, 1), f'{k}_headroom_pct': round(100 * min(hi - mx, mn - lo) / (hi - lo), 1),
                      f'{k}_noise': round(st.pstdev(pre), 2) if len(pre) > 1 else 0})
        if fr['flags'] & fl or rail:
            clip.append(k)
        elif best >= cfg['flat_run_warn']:
            warns.append(f'{k}: {best} mau lien tiep bang dinh -> xem lai (nghi bao hoa AFE)')
    if clip:
        fails.append('clipping ' + '+'.join(clip))
    cols = dict(qc_clipping='FAIL ' + '+'.join(clip) if clip else 'OK',
                qc_sync='OK (cung khung ADC kep, moc chung)',
                qc_missing=('FAIL ' if (gaps or fr['flags'] & FLAG_OVERRUN or dev > cfg['dt_tol_frac']) else 'OK ')
                + f'dt={stats["dt_median_us"]}us dev={stats["dt_dev_pct"]}% gaps={gaps} ({stats["dt_source"]})')
    return fails, warns, cols, stats
 
 
def report(stats):
    s = stats
    return '\n'.join([
        f"  dt  : trung vi {s['dt_median_us']} us (min {s['dt_min_us']}, max {s['dt_max_us']}, lech {s['dt_dev_pct']}%)"
        f" -> fs {s['fs_meas']} Hz, khoang trong {s['gaps']}  [{s['dt_source']}]",
        f"  khung: {s['n']} mau, t = {s['t_first']} .. {s['t_last']} ms, {s['n_pre_20ms']} mau truoc trigger",
        f"  S1  : min {s['s1_min']} max {s['s1_max']} | cham bien ADC {s['s1_rail']} | dinh phang {s['s1_flat']} | "
        f"dinh {s['s1_peak']} | nen {s['s1_noise']} | du tru {s['s1_headroom_pct']}%",
        f"  S2  : min {s['s2_min']} max {s['s2_max']} | cham bien ADC {s['s2_rail']} | dinh phang {s['s2_flat']} | "
        f"dinh {s['s2_peak']} | nen {s['s2_noise']} | du tru {s['s2_headroom_pct']}%"])
 
 
def to_rows(fr, cfg):
    t, _ = times_ms(fr)
    return [(tt, x * cfg['scale_s1'] + cfg['offset_s1'], y * cfg['scale_s2'] + cfg['offset_s2'])
            for tt, x, y in zip(t, fr['s1'], fr['s2'])]
 
 
def write_signal(path, fr, cfg):
    path = Path(path)
    if path.exists():
        raise FileExistsError(f'{path} da ton tai: khong ghi de du lieu goc')
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['t_ms', 's1', 's2'])
        for t, a, b in to_rows(fr, cfg):
            w.writerow([f'{t:.6f}', f'{a:.9g}', f'{b:.9g}'])
    os.replace(tmp, path)
 
 
def analyze_check(path, analyze):
    """Chay features() cua analyze.py tren file vua ghi: bao ngay neu analyze se loai luot nay."""
    if analyze is None:
        return 'bo qua (khong nap duoc analyze.py)'
    with open(path, encoding='utf-8') as f:
        v = [(float(q['t_ms']), float(q['s1']), float(q['s2'])) for q in csv.DictReader(f)]
    t, a, b = map(list, zip(*v))
    try:
        r = analyze.features(t, a, b)
    except ValueError as e:
        return f'analyze.py SE LOAI: {e}'
    return 'analyze.py chap nhan; r: ' + ', '.join(f'{k}={x:+.3f}' for k, x in r.items())
 
 
def load_analyze_quiet(path=None):
    p = Path(path) if path else HERE.parent / 'P01' / 'analyze.py'
    if not p.is_file():
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location('rack_analyze', p)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod
 
 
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
 
 
def ask(prompt, auto):
    if auto is not None:
        a = auto.pop(0) if auto else 'q'
        print(prompt + a)
        return a
    return input(prompt)
 
 
 
 
class SimMCU:
    """MCU gia lap (STM32 Dual ADC 8 kHz, 960 mau): tra mot khung tong hop sau lenh ARM.
    fault: None | 'clip' | 'gap' | 'jitter' de tap nhan biet loi. Chi de tap/test tool."""
    def __init__(self, schedule, fs=8000, seed=1, fmt='bin', faults=None):
        self.rng = random.Random(seed); self.buf = b''; self.fs = fs; self.seq = 0; self.fmt = fmt
        self.zone_of = {r['trial_id']: r['zone'] for r in schedule}; self.current = None
        self.faults = faults or {}
 
    def write(self, data):
        self.seq += 1
        z = self.zone_of.get(self.current, 'M'); fault = self.faults.get(self.current)
        ratio = {'A': 2.0, 'M': 1.0, 'B': 0.5}[z]
        n_pre, n_post = 160, 800
        amp = 2600 if fault == 'clip' else 600
        s1, s2, tus = [], [], []
        t_us = 1_000_000 + self.seq * 500_000
        for i in range(n_pre + n_post):
            t = (i - n_pre) / self.fs
            env = math.exp(-t / 0.02) * math.sin(2 * math.pi * 180 * t) if t >= 0 else 0.0
            s1.append(max(0, min(4095, 2048 + int(amp * ratio ** 0.5 * env + self.rng.gauss(0, 3)))))
            s2.append(max(0, min(4095, 2048 + int(amp / ratio ** 0.5 * env + self.rng.gauss(0, 3)))))
            tus.append(t_us)
            step = 125
            if fault == 'gap' and i == 400:
                step = 375                   # mat 2 mau
            if fault == 'jitter' and i % 50 == 0:
                step = 140
            t_us += step
        if self.fmt == 'text':
            lines = [f'#RKV1T seq={self.seq} fs={self.fs} n_pre={n_pre} n_post={n_post} flags=8', 't_us,s1,s2']
            lines += [f'{u},{x},{y}' for u, x, y in zip(tus, s1, s2)] + ['#END', '']
            self.buf += b'boot log...\r\n' + '\r\n'.join(lines).encode()
        else:
            self.buf += b'\x00\x11junk' + build_frame(self.seq, self.fs, s1, s2, n_pre, flags=FLAG_EXT_TRIG, t_us=tus)
 
    def read(self, n):
        out, self.buf = self.buf[:n], self.buf[n:]
        return out
 
 
def run_session(a, cfg, port, auto=None):
    trials, signals, raw, meta = Path(a.trials), Path(a.signals), Path(a.raw), Path(a.metadata)
    analyze = load_analyze_quiet(a.analyze)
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
    L(f'BAT DAU phien {cfg["session_id"] or "(chua dat)"}; trials={trials} sao luu={bak.name}; format={cfg["format"]}; '
      f'unit={cfg["unit"]} scale=({cfg["scale_s1"]},{cfg["scale_s2"]}) analyze={"co" if analyze else "KHONG"} sim={bool(a.simulate)}')
    ext = '.bin' if cfg['format'] == 'bin' else '.txt'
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
        base_meta = dict(trial_id=tid, block_id=cfg['block_id'], session_id=cfg['session_id'], timestamp=t_arm,
                         load_id=r['load'], sensor1_id=cfg['sensor1_id'], sensor2_id=cfg['sensor2_id'], unit=cfg['unit'],
                         gain1=cfg['gain1'], gain2=cfg['gain2'], trigger_method=cfg['trigger_method'])
        while True:
            try:
                buf = read_frame(port, cfg['timeout_s'], cfg['format'])
                err = 'khong nhan duoc khung (het thoi gian)' if buf is None else ''
            except FrameError as e:
                buf, err = None, str(e)
            if buf is not None:
                break
            L(f'{tid}: {err}')
            c = ask('Chua ghi gi cho luot nay. w = cho them (chua go/trigger chua kich); f = danh FAIL "khong thu duoc": ', auto).strip().lower()
            if c == 'f':
                note = ask('Ly do FAIL (bat buoc): ', auto).strip() or err
                update_trial(trials, tid, 'FAIL', note)
                append_meta(meta, dict(base_meta, qc_missing='FAIL khong co khung', note=note))
                L(f'{tid}: FAIL - {note}'); break
            port.write(cfg['arm_command'].encode())
        if buf is None:
            continue
        raw.mkdir(parents=True, exist_ok=True)
        rawp = raw / f'{tid}{ext}'
        if rawp.exists():
            rawp = raw / f'{tid}_{dt.datetime.now().strftime("%H%M%S")}{ext}'
        rawp.write_bytes(buf)
        try:
            fr = decode(buf)
            fails, warns, cols, stats = qc(fr, cfg)
        except FrameError as e:
            fr, fails, warns, cols, stats = None, [f'khung hong: {e}'], [], dict(qc_missing=f'FAIL {e}'), None
        chk = ''
        if fr:
            write_signal(signals / f'{tid}.csv', fr, cfg)
            chk = analyze_check(signals / f'{tid}.csv', analyze)
            L(f"{tid}: khung seq={fr['seq']} fs={fr['fs']} n_pre={fr['n_pre']} n_post={fr['n_post']} flags=0x{fr['flags']:02x} raw={rawp.name}")
            print(report(stats)); log.write(report(stats) + '\n')
            L(f'{tid}: {chk}')
            if chk.startswith('analyze.py SE LOAI') and not fails:
                fails.append(chk)
        for w in warns:
            L(f'{tid}: CANH BAO {w}')
        if fails:
            L(f'{tid}: QC KHONG DAT: {"; ".join(fails)}')
            c = ask('QC khong dat -> FAIL. Ghi chu them (Enter = dung ly do tu dong): ', auto).strip()
            status, note = 'FAIL', '; '.join(fails) + (f' | {c}' if c else '')
        else:
            L(f'{tid}: QC tu dong DAT')
            c = ask('o = OK; f = FAIL (loi thu nhin thay: ga long, tai dich, go sai diem...): ', auto).strip().lower()
            if c == 'f':
                status, note = 'FAIL', ask('Ly do FAIL (bat buoc): ', auto).strip() or 'FAIL do nguoi thao tac (chua ghi ly do)'
            else:
                status, note = 'OK', ask('Ghi chu (tuy chon): ', auto).strip()
        update_trial(trials, tid, status, note)
        append_meta(meta, dict(base_meta, fs_hz=stats['fs_meas'] if stats else '', raw_path=os.path.relpath(rawp, trials.parent),
                               note=note, **cols))
        L(f'{tid}: {status} {note}')
    L('KET THUC phien'); log.close()
 
 
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--config'); ap.add_argument('--port'); ap.add_argument('--format', choices=('bin', 'text'))
    ap.add_argument('--trials', default='trials.csv'); ap.add_argument('--signals', default='signals')
    ap.add_argument('--raw', default='raw_mcu'); ap.add_argument('--metadata', default='run_metadata.csv')
    ap.add_argument('--log', default=f'capture_{dt.date.today().isoformat()}.log')
    ap.add_argument('--analyze', help='duong dan analyze.py (mac dinh ../P01/analyze.py)')
    ap.add_argument('--list-ports', action='store_true')
    ap.add_argument('--decode'); ap.add_argument('--out')
    ap.add_argument('--simulate', action='store_true'); ap.add_argument('--workdir')
    ap.add_argument('--sim-faults', help='vd T002=clip,T003=gap,T004=jitter (chi khi --simulate)')
    ap.add_argument('--auto', help=argparse.SUPPRESS)
    a = ap.parse_args()
    cfg = dict(DEFAULT_CFG)
    if a.config:
        cfg.update(json.loads(Path(a.config).read_text(encoding='utf-8')))
    if a.format:
        cfg['format'] = a.format
    if a.list_ports:
        from serial.tools import list_ports
        for p in list_ports.comports():
            print(p.device, '-', p.description)
        return
    if a.decode:
        fr = decode(Path(a.decode).read_bytes())
        fails, warns, _, stats = qc(fr, cfg)
        print(report(stats))
        for w in warns:
            print('CANH BAO', w)
        print('QC:', 'DAT' if not fails else '; '.join(fails))
        out = a.out or str(Path(a.decode).with_suffix('.csv'))
        write_signal(out, fr, cfg); print('Da ghi', out)
        print(analyze_check(out, load_analyze_quiet(a.analyze))); return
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
        faults = dict(x.split('=') for x in a.sim_faults.split(',')) if a.sim_faults else {}
        with open(a.trials, encoding='utf-8-sig') as f:
            port = SimMCU(list(csv.DictReader(f)), fmt=cfg['format'], faults=faults)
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
 