"""Bang doi chung cap B*/M* tren CUNG su kien, cung mau so (Python 3.10+, thu vien chuan).
Dung cho P01 (tham do) va P02 (sau khi khoa). Bo sung cho evaluate_p02.py: tach
them theo diem P1/P2, muc low/high, khoi va tinh suy giam D so voi ke trong.

  python paired_table.py RESULTS.csv BASELINE CANDIDATE OUT_DIR [--metadata run_metadata.csv]

Voi P02 hay chay evaluate_p02.py truoc (kiem tra du ID/nhan theo lich khoa).
Luot valid=0 tinh la FAIL (sai) cho ca hai phuong phap. Khong coi cac lan go lap la doc lap.
"""
import argparse
from pathlib import Path
from rack_common import ZONES, LOADS, METHODS, CODE, read_csv, write_csv, pct


def outcome(r, m):
    return r['valid'] == '1' and r.get(m + '_pred') == r['zone']


def group_row(name, key, ids, rows, b, c):
    n = len(ids)
    ob = [outcome(rows[i], b) for i in ids]; oc = [outcome(rows[i], c) for i in ids]
    cb, cc = sum(ob), sum(oc)
    only_c = sum(1 for x, y in zip(ob, oc) if y and not x)
    only_b = sum(1 for x, y in zip(ob, oc) if x and not y)
    both = sum(1 for x, y in zip(ob, oc) if x and y)
    return dict(group=name, value=key, n=n, valid=sum(rows[i]['valid'] == '1' for i in ids),
                B_correct=cb, B_acc_pct=round(pct(cb, n), 2), M_correct=cc, M_acc_pct=round(pct(cc, n), 2),
                M_only=only_c, B_only=only_b, both_correct=both, both_wrong=n - only_c - only_b - both,
                delta_pp=round(pct(cc - cb, n), 2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('results'); ap.add_argument('baseline', choices=METHODS); ap.add_argument('candidate', choices=METHODS)
    ap.add_argument('out_dir'); ap.add_argument('--metadata')
    a = ap.parse_args()
    data = [r for r in read_csv(a.results) if r.get('split', 'test') == 'test']
    rows = {r['trial_id']: r for r in data}
    if len(rows) != len(data):
        raise SystemExit('trial_id trung trong results')
    meta = {}
    if a.metadata:
        meta = {r['trial_id']: r for r in read_csv(a.metadata)}
        for i, r in rows.items():
            r['block_id'] = meta.get(i, {}).get('block_id', '').strip() or '(trong)'
    dims = [('load', ('load',)), ('load_point', ('load', 'point')), ('load_energy', ('load', 'energy')),
            ('point', ('point',)), ('energy', ('energy',)), ('zone', ('zone',))]
    if meta:
        dims += [('block', ('block_id',)), ('load_block', ('load', 'block_id'))]
    b, c = a.baseline, a.candidate
    out = [group_row('all', 'all', list(rows), rows, b, c)]
    for name, keys in dims:
        vals = sorted({tuple(r[k] for k in keys) for r in rows.values()},
                      key=lambda t: tuple(LOADS.index(x) if x in LOADS else 9 for x in t) + t)
        for v in vals:
            ids = [i for i, r in rows.items() if tuple(r[k] for k in keys) == v]
            out.append(group_row(name, '/'.join(v), ids, rows, b, c))
    # Suy giam D = Acc(empty) - Acc(tai khac), diem %
    acc = {(g['value']): g for g in out if g['group'] == 'load'}
    if 'empty' in acc:
        for g in out:
            if g['group'] == 'load':
                g['D_B_pp'] = round(acc['empty']['B_acc_pct'] - g['B_acc_pct'], 2)
                g['D_M_pp'] = round(acc['empty']['M_acc_pct'] - g['M_acc_pct'], 2)
    fields = list(out[0]) + ['D_B_pp', 'D_M_pp']
    od = Path(a.out_dir)
    write_csv(od / f'doi_chung_{CODE[b]}_{CODE[c]}.csv', out, fields)
    cm = []
    for m in (b, c):
        for load in sorted({r['load'] for r in rows.values()}, key=lambda x: LOADS.index(x) if x in LOADS else 9):
            for z in ZONES:
                sub = [r for r in rows.values() if r['load'] == load and r['zone'] == z]
                row = dict(method=m, load=load, true_zone=z)
                for p in (*ZONES, 'FAIL'):
                    row[p] = sum((r[m + '_pred'] if r['valid'] == '1' else 'FAIL') == p for r in sub)
                cm.append(row)
    write_csv(od / f'ma_tran_nham_{CODE[b]}_{CODE[c]}.csv', cm)
    md = [f'# Doi chung cap {b} ({CODE[b]}) vs {c} ({CODE[c]})', '', f'Nguon: {Path(a.results).resolve()}', '',
          '| Nhom | Gia tri | n | B dung | M dung | Chi M dung | Chi B dung | Ca hai dung | Ca hai sai | M-B (pp) | D_B | D_M |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for g in out:
        md.append(f"| {g['group']} | {g['value']} | {g['n']} | {g['B_correct']} ({g['B_acc_pct']}%) | {g['M_correct']} ({g['M_acc_pct']}%) | "
                  f"{g['M_only']} | {g['B_only']} | {g['both_correct']} | {g['both_wrong']} | {g['delta_pp']} | {g.get('D_B_pp', '')} | {g.get('D_M_pp', '')} |")
    md += ['', 'D = Accuracy(empty) - Accuracy(tai do), diem %. Cac lan go lap tren cung mot ke khong doc lap; '
           'khong tuyen bo tinh moi chi tu bang nay. Neu M* khong tot hon B* hoac chi tot o mot dieu kien, ghi dung ket qua.']
    (od / f'doi_chung_{CODE[b]}_{CODE[c]}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md[:4 + 1 + 1 + 4]))
    print('Da ghi', od)


if __name__ == '__main__':
    main()
