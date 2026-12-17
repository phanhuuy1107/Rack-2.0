"""Bang doi chung 4 phuong phap P01 va de xuat B*/M* theo tieu chi da ghi trong
Huong dan V2.0 muc 7 (Python 3.10+, thu vien chuan).

  python select_bstar_mstar.py summary_by_load.csv OUT_DIR [--tie-baseline peak100|energy100]

Tieu chi (ghi TRUOC khi xem ket qua, khong doi sau):
  1) accuracy THAP NHAT qua ba tai cao hon thi tot hon;
  2) neu bang nhau: accuracy toan bo (108 luot) cao hon;
  3) neu van hoa: B* chon theo chi phi thuc te (--tie-baseline, do nhom quyet), M* chon cua so ngan hon (energy5).
Quy tac sang loc P01 (De cuong muc 3.2): baseline dai >=33/36 ca ba tai; hoac
baseline dai tot nhat giam >=15 diem % o mot tai so voi ke trong.
Day la DE XUAT de dien protocol_lock.csv; thay duyet moi co hieu luc. Cong cu khong kiem tra QC vat ly.
"""
import argparse, math, sys
from pathlib import Path
from rack_common import LOADS, METHODS, BASELINES, CANDIDATES, CODE, WINDOW_MS, read_csv, write_csv, pct


def table(summary):
    rows = read_csv(summary)
    idx = {(r['method'], r['load']): r for r in rows}
    out = []
    for m in METHODS:
        miss = [l for l in LOADS if (m, l) not in idx]
        if miss:
            raise SystemExit(f'summary thieu {m} o tai {miss}')
        c = {l: int(idx[m, l]['correct']) for l in LOADS}
        n = {l: int(idx[m, l]['n']) for l in LOADS}
        acc = {l: pct(c[l], n[l]) for l in LOADS}
        tot_c, tot_n = sum(c.values()), sum(n.values())
        row = dict(method=m, code=CODE[m], window_ms=WINDOW_MS[m])
        for l in LOADS:
            row[f'{l}_correct'] = f'{c[l]}/{n[l]}'
            row[f'{l}_acc_pct'] = round(acc[l], 2)
            row[f'{l}_macro_f1'] = round(float(idx[m, l]['macro_f1']), 4)
            row[f'{l}_valid'] = idx[m, l]['valid']
        row['min_acc_pct'] = round(min(acc.values()), 2)
        row['worst_load'] = min(LOADS, key=lambda l: acc[l])
        row['all_correct'] = f'{tot_c}/{tot_n}'
        row['all_acc_pct'] = round(pct(tot_c, tot_n), 2)
        row['D_balanced_pp'] = round(acc['empty'] - acc['balanced'], 2)
        row['D_asymmetric_pp'] = round(acc['empty'] - acc['asymmetric'], 2)
        row['ge33_all_loads'] = int(all(c[l] >= 33 for l in LOADS) and all(n[l] == 36 for l in LOADS))
        out.append(row)
    return out


def pick(rows, group, tie):
    cand = [r for r in rows if r['method'] in group]
    key = lambda r: (r['min_acc_pct'], r['all_acc_pct'])
    best = max(key(r) for r in cand)
    top = [r for r in cand if key(r) == best]
    if len(top) == 1:
        return top[0]['method'], 'thang theo tieu chi 1/2'
    if tie:
        return tie, 'hoa tieu chi 1/2, chon theo quy tac hoa'
    return None, 'HOA tieu chi 1/2 giua ' + ', '.join(r['method'] for r in top) + ': nhom chon theo chi phi thuc te (--tie-baseline)'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('summary'); ap.add_argument('out_dir')
    ap.add_argument('--tie-baseline', choices=BASELINES)
    a = ap.parse_args()
    rows = table(a.summary)
    out = Path(a.out_dir)
    write_csv(out / 'p01_doi_chung_4_phuong_phap.csv', rows)
    b, bwhy = pick(rows, BASELINES, a.tie_baseline)
    m, mwhy = pick(rows, CANDIDATES, 'energy5')  # hoa -> cua so ngan hon
    by = {r['method']: r for r in rows}
    md = ['# P01 - Bang doi chung va de xuat B*/M*', '',
          'Nguon: ' + str(Path(a.summary).resolve()), '',
          '| Ma | Phuong phap | empty | balanced | asymmetric | Thap nhat | Toan bo | D bal (pp) | D asym (pp) |',
          '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        md.append(f"| {r['code']} | {r['method']} | {r['empty_correct']} ({r['empty_acc_pct']}%) | "
                  f"{r['balanced_correct']} ({r['balanced_acc_pct']}%) | {r['asymmetric_correct']} ({r['asymmetric_acc_pct']}%) | "
                  f"{r['min_acc_pct']}% ({r['worst_load']}) | {r['all_correct']} ({r['all_acc_pct']}%) | "
                  f"{r['D_balanced_pp']} | {r['D_asymmetric_pp']} |")
    md += ['', 'Accuracy tinh tren so luot du kien; luot FAIL/khong hop le tinh la sai.', '',
           '## De xuat B*/M* (can thay duyet)', '',
           f'- B* = {b or "CHUA CHON"} ({CODE.get(b, "")}): {bwhy}',
           f'- M* = {m} ({CODE[m]}): {mwhy}', '']
    md.append('## Quy tac sang loc P01 (De cuong 3.2)')
    any33 = [r['method'] for r in rows if r['method'] in BASELINES and r['ge33_all_loads']]
    if any33:
        md.append(f'- Baseline dai >=33/36 ca ba tai: {", ".join(any33)} -> khong uu tien phat trien chong bien dong tai; trinh thay.')
    if b:
        drop = max(by[b]['D_balanced_pp'], by[b]['D_asymmetric_pp'])
        if drop >= 15:
            md.append(f'- B* {b} giam {drop} diem % o mot tai (>=15): neu QC dat, kiem tra nguyen nhan, cua so 5/20 ms va ca sai; trinh de xuat P02.')
        elif not any33:
            md.append(f'- B* {b} giam toi da {drop} diem %: khong suy giam ro -> kiem tra bo tri, cam bien; khong san bien the de ep ket qua.')
        if m and by[m]['min_acc_pct'] > by[b]['min_acc_pct']:
            md.append('- M* tot hon B* o tai kem nhat trong pilot: chi la tin hieu tham do, chua chung minh tinh moi.')
    md += ['- QC khong dat thi khong dien giai thuat toan (cong cu nay KHONG kiem tra QC).', '',
           '## Dong goi y cho protocol_lock.csv', '',
           '```', 'field,value,evidence,approved_by,date',
           f'baseline_B_star,{b or ""},04_results/p01_chon_BM/p01_doi_chung_4_phuong_phap.csv,,',
           f'candidate_M_star,{m},04_results/p01_chon_BM/p01_doi_chung_4_phuong_phap.csv,,',
           f'windows_ms,{WINDOW_MS[b] if b else "?"} (B*) / {WINDOW_MS[m]} (M*),,,', '```']
    (out / 'p01_chon_BM.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))
    if not b:
        sys.exit(2)


if __name__ == '__main__':
    main()
