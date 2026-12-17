"""Ho so ca loi (ca sai va ca FAIL) cho cac luot test (Python 3.10+, thu vien chuan).

  python error_cases.py PARAMS_DIR SIGNALS_DIR OUT_DIR [--methods peak100,energy5]
         [--metadata run_metadata.csv] [--svg] [--snr-min-db 20] [--margin-frac 0.1]

PARAMS_DIR la thu muc dau ra cua export_params.py (features_r.csv, params_cA_cM_cB.csv,
feature_shift.csv). Moi ca loi duoc gan NHAN GOI Y (co the nhieu nhan) de nhom kiem tra:
  F_THU   luot khong hop le (status FAIL/khong co file/khong dat dieu kien analyze.py)
  F_QC    nghi clipping (dinh phang) hoac SNR thap so voi nen truoc trigger
  F_BIEN  r nam sat bien hai vung (margin < margin-frac x khoang cach centroid nho nhat)
  F_TAI   tai khac 'empty' va trung vi r cua (tai, vung) da troi sang vung du doan
  F_P2    diem P2 (khong co trong cal) -> sai do ngoai suy vi tri
  F_KHAC  khong khop nhan nao
Nhan goi y KHONG phai ket luan. Cot nguyen_nhan_xac_nhan de trong cho nguoi kiem dien
sau khi xem dang song, anh ga, ghi chu thu. Khong sua nhan chuan hay split sau test.
Nguong SNR/margin chi de sap xep; neu dung trong bao cao, khoa truoc khi xem test.
"""
import argparse, math, statistics as st
from collections import Counter
from pathlib import Path
from rack_common import ZONES, METHODS, CODE, read_csv, write_csv, read_signal, fmt


def signal_qc(path, plateau_run=3):
    t, a, b = read_signal(path)
    dts = [y - x for x, y in zip(t, t[1:])]
    dt = st.median(dts) if dts else float('nan')
    q = dict(n_samples=len(t), fs_est_hz=round(1000 / dt, 1) if dt else '',
             dt_jitter_pct=round(100 * max(abs(d - dt) for d in dts) / dt, 2) if dts else '')
    for name, x in (('s1', a), ('s2', b)):
        pre = [v for tt, v in zip(t, x) if -20 <= tt < 0]
        off = st.mean(pre) if pre else 0.0
        noise = st.pstdev(pre) if len(pre) > 1 else 0.0
        post = [abs(v - off) for tt, v in zip(t, x) if 0 <= tt < 100]
        pk = max(post) if post else 0.0
        q[f'{name}_peak'] = fmt(pk)
        q[f'{name}_noise_std'] = fmt(noise)
        q[f'{name}_snr_db'] = round(20 * math.log10(pk / noise), 1) if noise > 0 and pk > 0 else ''
        # dinh phang: >= plateau_run mau lien tiep bang dung gia tri cuc tri tho
        hi, lo = max(x), min(x)
        run = best = 0
        for v in x:
            run = run + 1 if v in (hi, lo) else 0
            best = max(best, run)
        q[f'{name}_flat_top_run'] = best
        q[f'{name}_clip_suspect'] = int(best >= plateau_run)
    return q, (t, a, b)


def svg(path, t, a, b, title):
    W, H, L, R, T, B = 900, 360, 60, 20, 30, 40
    xs = lambda v: L + (v - t[0]) / (t[-1] - t[0]) * (W - L - R)
    lo, hi = min(a + b), max(a + b)
    hi = hi if hi > lo else lo + 1
    ys = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    pts = lambda x: ' '.join(f'{xs(u):.1f},{ys(v):.1f}' for u, v in zip(t, x))
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="white"/>', f'<text x="{L}" y="18">{title}</text>']
    for ms, lab in ((0, 'trigger'), (5, '5 ms'), (20, '20 ms'), (100, '100 ms')):
        if t[0] <= ms <= t[-1]:
            g.append(f'<line x1="{xs(ms):.1f}" y1="{T}" x2="{xs(ms):.1f}" y2="{H-B}" stroke="#999" stroke-dasharray="4 3"/>'
                     f'<text x="{xs(ms)+3:.1f}" y="{H-B+14}" fill="#555">{lab}</text>')
    g.append(f'<polyline fill="none" stroke="#1f5fbf" stroke-width="1" points="{pts(a)}"/>')
    g.append(f'<polyline fill="none" stroke="#d0701a" stroke-width="1" points="{pts(b)}"/>')
    g.append(f'<text x="{W-160}" y="18" fill="#1f5fbf">s1</text><text x="{W-120}" y="18" fill="#d0701a">s2</text>')
    g.append(f'<text x="{L}" y="{H-8}" fill="#555">t (ms); truc doc: don vi tho cua CSV, chua tru offset</text></svg>')
    Path(path).write_text('\n'.join(g), encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('params_dir'); ap.add_argument('signals'); ap.add_argument('out_dir')
    ap.add_argument('--methods', default=','.join(METHODS))
    ap.add_argument('--metadata'); ap.add_argument('--svg', action='store_true')
    ap.add_argument('--snr-min-db', type=float, default=20.0)
    ap.add_argument('--margin-frac', type=float, default=0.1)
    a = ap.parse_args()
    methods = [m.strip() for m in a.methods.split(',') if m.strip()]
    bad = [m for m in methods if m not in METHODS]
    if bad:
        raise SystemExit(f'Phuong phap khong hop le: {bad}')
    pdir, od = Path(a.params_dir), Path(a.out_dir)
    feats = read_csv(pdir / 'features_r.csv')
    params = read_csv(pdir / 'params_cA_cM_cB.csv')
    shift = {(r['method'], r['load'], r['zone']): r for r in read_csv(pdir / 'feature_shift.csv')}
    meta = {r['trial_id']: r for r in read_csv(a.metadata)} if a.metadata else {}
    cen = {m: {p['zone']: float(p['centroid']) for p in params if p['method'] == m} for m in METHODS}
    minsep = {m: min(abs(cen[m][x] - cen[m][y]) for x, y in (('A', 'M'), ('M', 'B'), ('A', 'B'))) for m in METHODS}

    cases, qc_cache = [], {}
    for r in feats:
        if r['split'] != 'test':
            continue
        tid = r['trial_id']
        sig = Path(a.signals) / (tid + '.csv')
        for m in methods:
            valid = r['valid'] == '1'
            pred = r.get(f'{m}_pred', '') if valid else 'FAIL'
            if valid and pred == r['zone']:
                continue
            if tid not in qc_cache:
                try:
                    qc_cache[tid] = signal_qc(sig)
                except (OSError, ValueError, KeyError) as e:
                    qc_cache[tid] = ({'qc_error': str(e)}, None)
            q, wave = qc_cache[tid]
            tags = []
            if not valid:
                tags.append('F_THU')
            if q.get('s1_clip_suspect') or q.get('s2_clip_suspect') or any(
                    q.get(f'{s}_snr_db') not in ('', None) and q[f'{s}_snr_db'] < a.snr_min_db for s in ('s1', 's2')):
                tags.append('F_QC')
            if valid:
                if float(r[f'{m}_margin']) < a.margin_frac * minsep[m]:
                    tags.append('F_BIEN')
                s = shift.get((m, r['load'], r['zone']))
                if r['load'] != 'empty' and s and s.get('nearest_of_median') not in ('', None, r['zone']):
                    tags.append('F_TAI')
            if r['point'] == 'P2':
                tags.append('F_P2')
            if not tags:
                tags.append('F_KHAC')
            mt = meta.get(tid, {})
            row = dict(trial_id=tid, method=m, code=CODE[m], load=r['load'], zone=r['zone'], point=r['point'],
                       energy=r['energy'], repeat=r['repeat'], valid=r['valid'], reason=r['reason'], pred=pred,
                       r=r.get(f'{m}_r', ''), cA=fmt(cen[m]['A']), cM=fmt(cen[m]['M']), cB=fmt(cen[m]['B']),
                       margin=r.get(f'{m}_margin', ''), goi_y=';'.join(tags))
            row.update({k: v for k, v in q.items()})
            row.update({k: mt.get(k, '') for k in ('block_id', 'qc_clipping', 'qc_sync', 'qc_missing', 'raw_path', 'photo_path')})
            row.update(nguyen_nhan_xac_nhan='', nguoi_kiem='', ngay_kiem='', ghi_chu='')
            if a.svg and wave:
                fn = od / 'dang_song' / f'{tid}.svg'
                if not fn.exists():
                    fn.parent.mkdir(parents=True, exist_ok=True)
                    svg(fn, *wave, f'{tid} | tai={r["load"]} vung={r["zone"]} diem={r["point"]} muc={r["energy"]}')
                row['svg'] = f'dang_song/{tid}.svg'
            cases.append(row)

    fields = ['trial_id', 'method', 'code', 'load', 'zone', 'point', 'energy', 'repeat', 'valid', 'reason', 'pred',
              'r', 'cA', 'cM', 'cB', 'margin', 'goi_y', 'n_samples', 'fs_est_hz', 'dt_jitter_pct',
              's1_peak', 's1_noise_std', 's1_snr_db', 's1_flat_top_run', 's1_clip_suspect',
              's2_peak', 's2_noise_std', 's2_snr_db', 's2_flat_top_run', 's2_clip_suspect', 'qc_error',
              'block_id', 'qc_clipping', 'qc_sync', 'qc_missing', 'raw_path', 'photo_path', 'svg',
              'nguyen_nhan_xac_nhan', 'nguoi_kiem', 'ngay_kiem', 'ghi_chu']
    write_csv(od / 'ca_loi.csv', cases, fields)
    n_test = sum(r['split'] == 'test' for r in feats)
    cnt = Counter((c['method'], t) for c in cases for t in c['goi_y'].split(';'))
    by_load = Counter((c['method'], c['load']) for c in cases)
    conf = Counter((c['method'], c['zone'], c['pred']) for c in cases)
    md = ['# Ho so ca loi', '', f'Luot test: {n_test}. Phuong phap: {", ".join(methods)}.', '',
          'Nhan goi y tu dong, CHUA phai nguyen nhan. Moi ca can xem dang song, anh ga va nhat ky thu roi dien cot nguyen_nhan_xac_nhan.', '',
          '## So ca theo phuong phap va tai', '', '| Phuong phap | ' + ' | '.join(('empty', 'balanced', 'asymmetric')) + ' | Tong |', '|---|---|---|---|---|']
    for m in methods:
        v = [by_load[m, l] for l in ('empty', 'balanced', 'asymmetric')]
        md.append(f'| {m} ({CODE[m]}) | ' + ' | '.join(map(str, v)) + f' | {sum(v)} |')
    md += ['', '## Nhan goi y', '', '| Phuong phap | F_THU | F_QC | F_BIEN | F_TAI | F_P2 | F_KHAC |', '|---|---|---|---|---|---|---|']
    for m in methods:
        md.append(f'| {m} | ' + ' | '.join(str(cnt[m, t]) for t in ('F_THU', 'F_QC', 'F_BIEN', 'F_TAI', 'F_P2', 'F_KHAC')) + ' |')
    md += ['', '## Cap nham (vung chuan -> du doan)', '']
    for (m, z, p), k in sorted(conf.items()):
        md.append(f'- {m}: {z} -> {p}: {k}')
    md += ['', 'Mot luot co the co nhieu nhan. Khong sua nhan chuan/split sau test; khong xoa ca loi.']
    (od / 'ca_loi_tom_tat.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))
    print('Da ghi', od / 'ca_loi.csv', f'({len(cases)} dong)')


if __name__ == '__main__':
    main()
