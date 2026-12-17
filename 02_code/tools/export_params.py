"""Xuat tham so cA/cM/cB va dac trung r tung luot (Python 3.10+, thu vien chuan).

Dung SAU khi thu du lieu va chay analyze.py. Khong thay analyze.py; chi xuat ro
nhung gi analyze.py tinh ngam (centroid = trung vi r cua tap cal theo vung).

  python export_params.py TRIALS.csv SIGNALS_DIR OUT_DIR [--results results.csv]
         [--analyze ../P01/analyze.py] [--version P01_v1]

Dau ra trong OUT_DIR:
  params_cA_cM_cB.csv  : moi phuong phap x vung: centroid, so luot cal hop le, Q1/Q3, min/max
  features_r.csv       : r cua moi luot OK (cal + test), khoang cach toi cA/cM/cB, bien (margin)
  feature_shift.csv    : trung vi r cua test theo tai x vung so voi centroid cal (sai lech do tai)
  centroids.h          : hang so C cho firmware/replay (kem phien ban va SHA256 dau vao)
  params_manifest.txt  : SHA256 cac file dau vao va analyze.py da dung
Neu thieu cal hop le o bat ky vung nao: dung, khong tu tao tham so.
"""
import argparse, datetime as dt, statistics as st, sys
from pathlib import Path
from rack_common import (ZONES, LOADS, METHODS, CODE, WINDOW_MS, read_csv, write_csv,
                         sha256, load_analyze, read_signal, nearest, distances, quartiles, fmt)


def compute(trials, signals, analyze):
    rows = read_csv(trials)
    ids = [r['trial_id'] for r in rows]
    if len(set(ids)) != len(ids) or not all(ids):
        raise SystemExit('trial_id trung hoac rong')
    feats, invalid = {}, {}
    for r in rows:
        tid = r['trial_id']
        try:
            if r['status'] != 'OK':
                raise ValueError('record status ' + r['status'])
            t, a, b = read_signal(Path(signals) / (tid + '.csv'))
            feats[tid] = analyze.features(t, a, b)
        except (OSError, ValueError, KeyError) as e:
            invalid[tid] = str(e)
    centers, prow = {}, []
    for m in METHODS:
        centers[m] = {}
        for z in ZONES:
            planned = [r for r in rows if r['split'] == 'cal' and r['zone'] == z]
            vals = [feats[r['trial_id']][m] for r in planned if r['trial_id'] in feats]
            if not vals:
                raise SystemExit(f'Thieu cal hop le cho vung {z} ({m}): dung, khong tu tao tham so')
            c = st.median(vals)
            q1, q3 = quartiles(vals)
            centers[m][z] = c
            prow.append(dict(method=m, code=CODE[m], window_ms=WINDOW_MS[m], zone=z,
                             param='c' + z, centroid=fmt(c), n_cal_valid=len(vals),
                             n_cal_planned=len(planned), q1=fmt(q1), q3=fmt(q3),
                             min=fmt(min(vals)), max=fmt(max(vals)),
                             spread_iqr=fmt(q3 - q1)))
    return rows, feats, invalid, centers, prow


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('trials'); ap.add_argument('signals'); ap.add_argument('out_dir')
    ap.add_argument('--results', help='results.csv cua analyze.py de doi chieu du doan')
    ap.add_argument('--analyze', help='duong dan analyze.py (mac dinh ../P01/analyze.py)')
    ap.add_argument('--version', default='', help='nhan phien ban tham so, vd P01_20270110')
    a = ap.parse_args()
    analyze, apath = load_analyze(a.analyze)
    rows, feats, invalid, centers, prow = compute(a.trials, a.signals, analyze)
    out = Path(a.out_dir)

    # Kiem tra tach vung: khoang cach nho nhat giua centroid so voi do trai IQR cal
    notes = []
    for m in METHODS:
        c = centers[m]
        order = sorted(ZONES, key=lambda z: -c[z])
        sep = min(abs(c[x] - c[y]) for x, y in (('A', 'M'), ('M', 'B'), ('A', 'B')))
        iqr = max(float(p['spread_iqr']) for p in prow if p['method'] == m)
        notes.append(f'{m} ({CODE[m]}): thu tu giam dan {">".join(order)}; '
                     f'khoang cach centroid nho nhat {sep:.4g}; IQR cal lon nhat {iqr:.4g}'
                     + ('  <-- CANH BAO: vung chong lan trong cal' if iqr >= sep else ''))
    write_csv(out / 'params_cA_cM_cB.csv', prow)

    frows = []
    for r in rows:
        base = {k: r.get(k, '') for k in ('trial_id', 'split', 'load', 'zone', 'point', 'energy', 'repeat')}
        if r['trial_id'] not in feats:
            frows.append(dict(base, valid=0, reason=invalid.get(r['trial_id'], '')))
            continue
        x = feats[r['trial_id']]
        row = dict(base, valid=1, reason='')
        for m in METHODS:
            d, margin = distances(x[m], centers[m])
            p = nearest(x[m], centers[m])
            row.update({f'{m}_r': fmt(x[m]), f'{m}_pred': p, f'{m}_correct': int(p == r['zone']),
                        f'{m}_dA': fmt(d['A']), f'{m}_dM': fmt(d['M']), f'{m}_dB': fmt(d['B']),
                        f'{m}_margin': fmt(margin)})
        frows.append(row)
    fields = ['trial_id', 'split', 'load', 'zone', 'point', 'energy', 'repeat', 'valid', 'reason']
    for m in METHODS:
        fields += [f'{m}_{s}' for s in ('r', 'pred', 'correct', 'dA', 'dM', 'dB', 'margin')]
    write_csv(out / 'features_r.csv', frows, fields)

    srows = []
    for m in METHODS:
        for load in LOADS:
            for z in ZONES:
                v = [feats[r['trial_id']][m] for r in rows if r['split'] == 'test' and r['load'] == load
                     and r['zone'] == z and r['trial_id'] in feats]
                if not v:
                    srows.append(dict(method=m, load=load, zone=z, n_valid=0)); continue
                med = st.median(v)
                srows.append(dict(method=m, code=CODE[m], load=load, zone=z, n_valid=len(v),
                                  median_r=fmt(med), centroid=fmt(centers[m][z]),
                                  shift=fmt(med - centers[m][z]),
                                  nearest_of_median=nearest(med, centers[m]),
                                  min_r=fmt(min(v)), max_r=fmt(max(v))))
    write_csv(out / 'feature_shift.csv', srows,
              ['method', 'code', 'load', 'zone', 'n_valid', 'median_r', 'centroid', 'shift',
               'nearest_of_median', 'min_r', 'max_r'])

    ver = a.version or 'chua_dat_ten'
    stamp = dt.datetime.now().isoformat(timespec='seconds')
    h_tr, h_an = sha256(a.trials), sha256(apath)
    lines = ['/* Tham so phan vung RACK V2 - sinh tu export_params.py. KHONG sua tay. */',
             '#ifndef RACK_CENTROIDS_H', '#define RACK_CENTROIDS_H',
             f'#define RACK_PARAM_VERSION "{ver}"', f'#define RACK_PARAM_CREATED "{stamp}"',
             f'#define RACK_TRIALS_SHA256 "{h_tr}"', f'#define RACK_ANALYZE_SHA256 "{h_an}"',
             '#define RACK_EPS 1e-12f', '/* thu tu mang: A, M, B; hoa -> chon A truoc M truoc B */']
    for m in METHODS:
        c = centers[m]
        lines.append(f'static const float RACK_C_{m.upper()}[3] = {{ {c["A"]:.9g}f, {c["M"]:.9g}f, {c["B"]:.9g}f }}; '
                     f'/* {CODE[m]}, {WINDOW_MS[m]} ms */')
    lines += ['#endif', '']
    (out / 'centroids.h').write_text('\n'.join(lines), encoding='utf-8')

    mismatch = []
    if a.results:
        for q in read_csv(a.results):
            if q.get('valid') != '1':
                continue
            x = feats.get(q['trial_id'])
            for m in METHODS:
                if x is None or nearest(x[m], centers[m]) != q[m + '_pred']:
                    mismatch.append(f"{q['trial_id']} {m}")
    man = [f'version: {ver}', f'created: {stamp}', f'trials: {Path(a.trials).resolve()}  sha256={h_tr}',
           f'analyze.py: {apath}  sha256={h_an}', f'signals: {Path(a.signals).resolve()}',
           f'cal hop le: {sum(1 for r in rows if r["split"]=="cal" and r["trial_id"] in feats)}'
           f' / {sum(1 for r in rows if r["split"]=="cal")}',
           f'test hop le: {sum(1 for r in rows if r["split"]=="test" and r["trial_id"] in feats)}'
           f' / {sum(1 for r in rows if r["split"]=="test")}', ''] + notes
    if a.results:
        man.append(f'Doi chieu results.csv: {"KHOP" if not mismatch else "LECH " + str(len(mismatch)) + " du doan"}')
        man += mismatch[:20]
    (out / 'params_manifest.txt').write_text('\n'.join(man) + '\n', encoding='utf-8')
    print('\n'.join(man))
    for p in prow:
        print(f"{p['code']} {p['method']:9s} {p['param']} = {p['centroid']:>10}  (n_cal={p['n_cal_valid']}/{p['n_cal_planned']})")
    print('Da ghi', out)
    if mismatch:
        sys.exit('Du doan lech voi results.csv: kiem tra lai phien ban analyze.py / du lieu')


if __name__ == '__main__':
    main()
