"""Loopback QC 2 kenh cho RACK V2 (Python 3.10+, thu vien chuan; can pyserial khi thu tu MCU).

Cap CUNG MOT tin hieu vao hai dau vao S1/S2 roi kiem offset, gain, dong bo, clipping, buoc lay mau.
Cac khung thu o day la kiem tra thiet bi: luu o 03_raw/thiet_bi, KHONG tinh vao 126 luot P01.

Ten tep theo tien to (.bin/.txt khung RKV1 hoac .csv t_ms,s1,s2):
  NEN_01...  dau vao o muc tinh (nguon phat tat AC, giu DC giua dai)  -> offset, nhieu nen
  LB_01...   cung mot tin hieu vao S1 va S2, vai muc bien do          -> gain, dong bo, clipping
  DAO_01...  nhu LB nhung TRAO hai day cap tin hieu (tuy chon)        -> tach lech do day/bo chia va do kenh

Lenh:
  python loopback_qc.py thu --port COM5 --config capture_config.json --out ../../03_raw/thiet_bi/loopback_YYYYMMDD
  python loopback_qc.py kiem ../../03_raw/thiet_bi/loopback_YYYYMMDD --config capture_config.json
Nguong nam trong nguong_loopback.json (DE XUAT; Huong dan muc 4 khong cho con so).
Ma thoat: 0 = DAT, 1 = KHONG DAT, 2 = CHUA DU (thieu khung hoac chua do dt that).
"""
import argparse, csv, datetime as dt, json, math, statistics as st, sys
from pathlib import Path
import capture_pc_mcu as cap
from rack_common import write_csv, sha256

HERE = Path(__file__).resolve().parent
KINDS = ('NEN', 'LB', 'DAO')
MAX_LAG = 15


def load_csv_frame(path, cfg):
    with open(path, encoding='utf-8-sig', newline='') as f:
        v = [(float(q['t_ms']), float(q['s1']), float(q['s2'])) for q in csv.DictReader(f)]
    if len(v) < 100:
        raise ValueError('tep qua ngan')
    t = [x[0] for x in v]
    n_pre = sum(x < 0 for x in t)
    dmed = st.median(y - x for x, y in zip(t, t[1:]))
    if dmed <= 0 or not 0 < n_pre < len(t):
        raise ValueError('cot t_ms khong hop le (can tu -20 den +100 ms)')
    un = lambda x, k: (x - cfg[f'offset_{k}']) / cfg[f'scale_{k}']     # ve count ADC de xet cham bien
    return dict(flags=0, seq=0, fs=1000.0 / dmed, n_pre=n_pre, n_post=len(t) - n_pre, tick_us=0, counter0=0,
                s1=[un(x[1], 's1') for x in v], s2=[un(x[2], 's2') for x in v], t_us=[round(x * 1000) for x in t])


def compare(a, b):
    """gain = S2/S1, tre cua S2 so voi S1 (mau, duong = S2 den sau), tuong quan sau khi bu tre nguyen."""
    ma, mb = st.fmean(a), st.fmean(b)
    a, b = [x - ma for x in a], [x - mb for x in b]
    n, best = len(a), None
    for lag in range(-MAX_LAG, MAX_LAG + 1):
        x = a[MAX_LAG:n - MAX_LAG]
        y = b[MAX_LAG + lag:n - MAX_LAG + lag]
        d = math.sqrt(sum(p * p for p in x) * sum(q * q for q in y))
        c = sum(p * q for p, q in zip(x, y)) / d if d else 0.0
        if best is None or c > best[0]:
            best = (c, lag)
    c, lag = best
    # phan le: binh phuong toi thieu y = g*x + h*x'  =>  tre them = -h/g
    i0, i1 = MAX_LAG + 1, n - MAX_LAG - 1
    x = a[i0:i1]; dx = [(a[i + 1] - a[i - 1]) / 2 for i in range(i0, i1)]; y = b[i0 + lag:i1 + lag]
    sxx, sdd = sum(p * p for p in x), sum(p * p for p in dx)
    sxd = sum(p * q for p, q in zip(x, dx))
    sxy, sdy = sum(p * q for p, q in zip(x, y)), sum(p * q for p, q in zip(dx, y))
    det = sxx * sdd - sxd * sxd
    if det <= 1e-9 * max(sxx * sdd, 1e-30):
        raise ValueError('tin hieu khong du bien thien de do gain/dong bo')
    g, h = (sxy * sdd - sdy * sxd) / det, (sdy * sxx - sxy * sxd) / det
    if g <= 0:
        raise ValueError('hai kenh khong cung dang hoac nguoc cuc')
    return g, lag - h / g, c


def check(folder, cfg, th):
    folder = Path(folder)
    lo, hi = ((-(1 << (cfg['adc_bits'] - 1)), (1 << (cfg['adc_bits'] - 1)) - 1) if cfg['adc_signed']
              else (0, (1 << cfg['adc_bits']) - 1))
    fs_range, mid = hi - lo, (hi + lo) / 2
    files = {}
    for p in sorted(folder.iterdir()):
        if p.suffix in ('.bin', '.txt', '.csv') and p.stem.split('_')[0] in KINDS:
            if p.stem not in files or p.suffix != '.csv':       # uu tien khung goc hon csv
                files[p.stem] = p
    rows, items = [], []
    for stem, p in files.items():
        kind = stem.split('_')[0]
        r = dict(tep=p.name, loai=kind, sha256=sha256(p)[:16])
        try:
            fr = load_csv_frame(p, cfg) if p.suffix == '.csv' else cap.decode(p.read_bytes())
            fails, warns, _, s = cap.qc(fr, cfg)
            r.update(dt_us=s['dt_median_us'], dt_lech_pct=s['dt_dev_pct'], fs_hz=s['fs_meas'], mat_mau=s['gaps'],
                     nguon_dt='tep csv' if p.suffix == '.csv' else s['dt_source'],
                     do_thoi_gian=int(p.suffix == '.csv' or bool(fr['t_us'])),
                     rail_s1=s['s1_rail'], rail_s2=s['s2_rail'],
                     du_tru_min_pct=min(s['s1_headroom_pct'], s['s2_headroom_pct']))
            if kind == 'NEN':
                for k in ('s1', 's2'):
                    r[f'offset_{k}'] = round(st.fmean(fr[k]), 3)
                    r[f'offset_{k}_pct'] = round(100 * (st.fmean(fr[k]) - mid) / fs_range, 3)
                    r[f'nhieu_{k}_pct'] = round(100 * st.pstdev(fr[k]) / fs_range, 4)
            else:
                amp = min((max(fr[k]) - min(fr[k])) / 2 for k in ('s1', 's2'))
                r['bien_do_pct'] = round(100 * amp / fs_range, 2)
                # Doi don vi bang scale trong cau hinh: gain duoc xet la gain SAU hieu chinh.
                g, d, c = compare([x * cfg['scale_s1'] for x in fr['s1']], [x * cfg['scale_s2'] for x in fr['s2']])
                r.update(gain_s2_s1=round(g, 5), tre_mau=round(d, 4), tre_us=round(d * s['dt_median_us'], 2),
                         tuong_quan=round(c, 5))
            r['loi_khung'] = '; '.join(fails); r['canh_bao'] = '; '.join(warns)
        except (ValueError, KeyError) as e:
            r['loi_khung'] = str(e)
        rows.append(r)
    good = [r for r in rows if not r.get('loi_khung')]
    nen, lb = [r for r in good if r['loai'] == 'NEN'], [r for r in good if r['loai'] == 'LB']
    dao = [r for r in good if r['loai'] == 'DAO']

    def item(name, value, limit, ok):
        items.append(dict(muc=name, do_duoc=value, nguong=limit, ket_qua={True: 'DAT', False: 'KHONG DAT', None: 'CHUA DU'}[ok]))

    bad = [r for r in rows if r.get('loi_khung')]
    item('Khung hop le (dt deu, >=8 kHz, khong mat mau, khong clipping)', f'{len(good)}/{len(rows)} khung', 'moi khung',
         (not bad) if rows else None)
    item('dt do that tu timestamp', f"{sum(r['do_thoi_gian'] for r in good)}/{len(good)} khung", 'moi khung',
         (True if all(r['do_thoi_gian'] for r in good) else None) if good else None)
    enough_n, enough_l = len(nen) >= th['so_khung_NEN_toi_thieu'], len(lb) >= th['so_khung_LB_toi_thieu']
    item('So khung NEN / LB hop le', f'{len(nen)} / {len(lb)}',
         f">={th['so_khung_NEN_toi_thieu']} / >={th['so_khung_LB_toi_thieu']}", True if enough_n and enough_l else None)
    if nen:
        for k in ('s1', 's2'):
            o = max((r[f'offset_{k}_pct'] for r in nen), key=abs)
            item(f'Offset {k.upper()} so voi giua dai', f'{o:+.2f} %FS', f"+-{th['offset_lech_giua_dai_pct_FS']} %FS",
                 abs(o) <= th['offset_lech_giua_dai_pct_FS'])
            n = max(r[f'nhieu_{k}_pct'] for r in nen)
            item(f'Nhieu nen {k.upper()} (std)', f'{n:.3f} %FS', f"<={th['nhieu_nen_std_pct_FS']} %FS", n <= th['nhieu_nen_std_pct_FS'])
    if lb:
        amp = min(r['bien_do_pct'] for r in lb)
        item('Bien do loopback nho nhat', f'{amp:.1f} %FS', f">={th['bien_do_LB_toi_thieu_pct_FS']} %FS",
             True if amp >= th['bien_do_LB_toi_thieu_pct_FS'] else None)
        gs = [r['gain_s2_s1'] for r in lb]; g = st.median(gs)
        item('Gain S2/S1 (trung vi)', f'{g:.4f} (lech r = {-math.log(g):+.4f})', f"1 +- {th['gain_lech_pct']} %",
             abs(g - 1) * 100 <= th['gain_lech_pct'])
        sp = 100 * (max(gs) - min(gs)) / g
        item('Gain tan man giua cac khung/muc', f'{sp:.2f} %', f"<={th['gain_tan_man_pct']} %", sp <= th['gain_tan_man_pct'])
        w = max(lb, key=lambda r: abs(r['tre_mau']))
        item('Lech thoi gian S2-S1 lon nhat', f"{w['tre_mau']:+.3f} mau ({w['tre_us']:+.1f} us)", f"+-{th['lech_thoi_gian_mau']} mau",
             abs(w['tre_mau']) <= th['lech_thoi_gian_mau'])
        c = min(r['tuong_quan'] for r in lb)
        item('Tuong quan hai kenh nho nhat', f'{c:.4f}', f">={th['tuong_quan_min']}", c >= th['tuong_quan_min'])
        hr = min(r['du_tru_min_pct'] for r in lb)
        item('Du tru toi bien ADC nho nhat', f'{hr:.1f} %', f">={th['du_tru_bien_ADC_pct']} %", hr >= th['du_tru_bien_ADC_pct'])
        if dao:
            gd = st.median(r['gain_s2_s1'] for r in dao)
            items.append(dict(muc='Trao day: gain rieng cua kenh / cua day cap', do_duoc=f'{math.sqrt(g * gd):.4f} / {math.sqrt(g / gd):.4f}',
                              nguong='tham khao', ket_qua='-'))
    res = [i['ket_qua'] for i in items]
    verdict = 'KHONG DAT' if 'KHONG DAT' in res else 'CHUA DU' if 'CHUA DU' in res else 'DAT'
    return rows, items, verdict


def cmd_check(folder, cfg, th, thp):
    rows, items, verdict = check(folder, cfg, th)
    folder = Path(folder)
    fields = list(dict.fromkeys(k for r in rows for k in r))
    if rows:
        write_csv(folder / 'loopback_tung_khung.csv', rows, fields)
    approved = bool(str(th.get('nguoi_duyet', '')).strip())
    out = dict(ket_luan=verdict, thoi_diem=dt.datetime.now().isoformat(timespec='seconds'), nguong_da_duyet=approved,
               nguoi_duyet=th.get('nguoi_duyet', ''), sha256_nguong=sha256(thp), gain1=cfg['gain1'], gain2=cfg['gain2'],
               sensor1_id=cfg['sensor1_id'], sensor2_id=cfg['sensor2_id'], muc=items)
    (folder / 'loopback_ket_luan.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    w = max(len(i['muc']) for i in items)
    for r in rows:
        if r.get('loi_khung'):
            print(f"LOI {r['tep']}: {r['loi_khung']}")
        if r.get('canh_bao'):
            print(f"CANH BAO {r['tep']}: {r['canh_bao']}")
    for i in items:
        print(f"{i['muc']:<{w}} | {i['do_duoc']:<28} | {i['nguong']:<16} | {i['ket_qua']}")
    print(f'\nKET LUAN LOOPBACK: {verdict}' + ('' if approved else '  (nguong moi la DE XUAT, chua ghi nguoi duyet)'))
    print('Loopback chi kiem phan dien tu (AFE + ADC), chua kiem cam bien va cach ga.')
    return {'DAT': 0, 'KHONG DAT': 1, 'CHUA DU': 2}[verdict]


def cmd_capture(a, cfg):
    import serial
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    plan = [('NEN', a.n_nen, 'tat AC, giu muc DC giua dai'), ('LB', a.n_lb, 'cung mot tin hieu vao S1 va S2, doi bien do giua cac khung'),
            ('DAO', a.n_dao, 'trao hai day cap tin hieu')]
    ext = '.bin' if cfg['format'] == 'bin' else '.txt'
    with serial.Serial(a.port, cfg['baud'], timeout=0.05) as port:
        for kind, n, hint in plan:
            for i in range(1, n + 1):
                p = out / f'{kind}_{i:02d}{ext}'
                if p.exists():
                    print(p.name, 'da co, bo qua'); continue
                while True:
                    if input(f'{p.stem} ({hint}). Enter = ARM roi kich trigger; q = dung: ').strip().lower() == 'q':
                        return
                    port.reset_input_buffer(); port.write(cfg['arm_command'].encode())
                    try:
                        buf = cap.read_frame(port, cfg['timeout_s'], cfg['format'])
                    except cap.FrameError as e:
                        print('Khung hong:', e); continue
                    if buf:
                        break
                    print('Khong nhan duoc khung, thu lai.')
                p.write_bytes(buf)
                try:
                    fr = cap.decode(buf); print(cap.report(cap.qc(fr, cfg)[3]))
                except cap.FrameError as e:
                    print('Khung hong (van giu tep goc):', e)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    t = sub.add_parser('thu'); t.add_argument('--port', required=True); t.add_argument('--out', required=True)
    t.add_argument('--n-nen', type=int, default=3); t.add_argument('--n-lb', type=int, default=6); t.add_argument('--n-dao', type=int, default=0)
    k = sub.add_parser('kiem'); k.add_argument('folder')
    for p in (t, k):
        p.add_argument('--config'); p.add_argument('--nguong', default=str(HERE / 'nguong_loopback.json'))
    a = ap.parse_args()
    cfg = dict(cap.DEFAULT_CFG)
    if a.config:
        cfg.update(json.loads(Path(a.config).read_text(encoding='utf-8-sig')))
    if a.cmd == 'thu':
        cmd_capture(a, cfg); folder = a.out
    else:
        folder = a.folder
    sys.exit(cmd_check(folder, cfg, json.loads(Path(a.nguong).read_text(encoding='utf-8-sig')), a.nguong))


if __name__ == '__main__':
    main()
