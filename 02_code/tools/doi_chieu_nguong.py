"""Theo doi tien do P01, doi chieu nguong sang loc va dien mau bao cao thay (Python 3.10+, thu vien chuan).

  python doi_chieu_nguong.py --tien-do
  python doi_chieu_nguong.py --loopback ../../03_raw/thiet_bi/loopback_YYYYMMDD/loopback_ket_luan.json
                             [--mau ../../05_report/Mau_bao_cao_thay_P01.docx]

--tien-do: so luot OK/FAIL/PENDING theo khoi va so luot cal OK moi vung. KHONG tinh dac trung hay do chinh xac,
           de khong ai nhin ket qua khi con dang do.
Doi chieu (chay sau run_p01_pipeline.py), theo De cuong 3.2 va Huong dan muc 7:
  0) QC khong dat                                             -> khong dien giai thuat toan
  1) mot baseline dai (B1/B2) >=33/36 o CA BA tai             -> khong uu tien chong bien dong tai
  2) baseline dai tot nhat giam >=15 diem % o mot tai so voi ke trong -> tim nguyen nhan, trinh de xuat P02
     (36 luot moi tai: >=15 diem % nghia la dung it hon tu 6 luot)
  3) con lai                                                  -> kiem bo tri/cam bien, danh gia lai huong
Luot FAIL tinh la sai (mau so 36). Tinh them ban chi gom luot hop le de xem suy giam co phai do loi thu.
"""
import argparse, collections, datetime as dt, html, json, sys, zipfile
from pathlib import Path
from rack_common import read_csv, write_csv, ZONES, LOADS, METHODS, BASELINES, CODE, pct
import select_bstar_mstar as sel

HERE = Path(__file__).resolve().parent
KEYS = ('trial_id', 'split', 'load', 'zone', 'point', 'energy', 'repeat')
TEN_TAI = {'empty': 'trống', 'balanced': 'cân đối', 'asymmetric': 'lệch'}
BRANCH = {
    0: 'QC chưa đạt: không diễn giải thuật toán, xử lý lỗi đo trước.',
    1: 'Baseline dài đạt ≥33/36 ở cả ba tải: không ưu tiên phát triển thuật toán chống biến động tải; trình thầy quyết định hướng.',
    2: 'Baseline dài tốt nhất giảm ≥15 điểm % ở ít nhất một tải: kiểm tra nguyên nhân, cửa sổ 5/20 ms và ca sai; trình đề xuất P02.',
    3: 'Không rơi vào hai ngưỡng trên: kiểm tra bố trí, cảm biến, khả năng phân vùng; đánh giá lại hướng, không thêm biến thể để ép kết quả.'}


def progress(p01):
    rows = read_csv(p01 / 'trials.csv')
    for split, load in (('cal', 'empty'),) + tuple(('test', l) for l in LOADS):
        g = [r for r in rows if r['split'] == split and r['load'] == load]
        c = collections.Counter(r['status'] for r in g)
        print(f"{g[0]['trial_id']}-{g[-1]['trial_id']} {split:4} {load:10} OK {c['OK']:3} | FAIL {c['FAIL']:3} | PENDING {c['PENDING']:3} / {len(g)}")
    cal = [r for r in rows if r['split'] == 'cal']
    n = {z: sum(r['zone'] == z and r['status'] == 'OK' for r in cal) for z in ZONES}
    print('Cal OK theo vung (toi da 6):', ', '.join(f'{z}={n[z]}' for z in ZONES))
    if not any(r['status'] == 'PENDING' for r in cal) and min(n.values()) == 0:
        print('DUNG: co vung khong con luot cal hop le, analyze.py se khong chay. Bao thay truoc khi do tiep.')
    for r in rows:
        if r['status'] == 'FAIL':
            print(f"  FAIL {r['trial_id']} {r['load']} {r['zone']}-{r['point']} {r['energy']}: {r['note'] or '(CHUA GHI LY DO)'}")
    nxt = next((r for r in rows if r['status'] == 'PENDING'), None)
    print('Luot tiep theo:', f"{nxt['trial_id']} {nxt['load']} {nxt['zone']}-{nxt['point']} {nxt['energy']}" if nxt else 'het')


def qc_gate(p01, loop):
    rows, orig = read_csv(p01 / 'trials.csv'), read_csv(p01 / 'trials_original.csv')
    res = {r['trial_id']: r for r in read_csv(p01 / 'results.csv')}
    meta = {r['trial_id']: r for r in read_csv(p01 / 'run_metadata.csv')}
    out = []
    add = lambda name, ok, detail: out.append((name, ok, detail))
    c = collections.Counter(r['status'] for r in rows)
    same = [[r[k] for k in KEYS] for r in rows] == [[r[k] for k in KEYS] for r in orig]
    add('Đủ 126 mã, lịch không đổi', same and len(rows) == 126 and c['OK'] + c['FAIL'] == 126,
        f"OK {c['OK']}, FAIL {c['FAIL']}, PENDING {c['PENDING']}" + ('' if same else '; LỊCH KHÁC BẢN KHÓA'))
    if loop and Path(loop).is_file():
        j = json.loads(Path(loop).read_text(encoding='utf-8'))
        g = {(str(m.get('gain1') or '').strip(), str(m.get('gain2') or '').strip()) for m in meta.values()}
        same_gain = g == {(str(j['gain1']).strip(), str(j['gain2']).strip())}
        add('Loopback QC 2 kênh', j['ket_luan'] == 'DAT' and j['nguong_da_duyet'] and same_gain,
            j['ket_luan'].replace('DAT', 'ĐẠT').replace('KHONG', 'KHÔNG').replace('CHUA DU', 'CHƯA ĐỦ')
            + ('' if j['nguong_da_duyet'] else ' (ngưỡng chưa ghi người duyệt)')
            + ('' if same_gain else ' (gain lúc loopback khác gain lúc đo P01)'))
    else:
        add('Loopback QC 2 kênh', False, 'không có loopback_ket_luan.json')
    nc = {z: sum(r['split'] == 'cal' and r['zone'] == z and r['status'] == 'OK' for r in rows) for z in ZONES}
    add('Cal đủ 3 vùng', min(nc.values()) > 0, ', '.join(f'{z}: {nc[z]}/6' for z in ZONES))
    ok_ids = [r['trial_id'] for r in rows if r['status'] == 'OK']
    miss = [i for i in ok_ids if i not in meta]
    bad = [i for i in ok_ids if i in meta and any(not (meta[i].get(k) or '').strip().upper().startswith('OK')
                                                  for k in ('qc_clipping', 'qc_sync', 'qc_missing'))]
    add('Lượt OK không clipping, lệch đồng bộ, mất mẫu', not miss and not bad,
        f'{len(ok_ids) - len(miss) - len(bad)}/{len(ok_ids)} lượt có QC đạt'
        + (f"; thiếu metadata: {', '.join(miss[:8])}" if miss else '') + (f"; QC lỗi/trống: {', '.join(bad[:8])}" if bad else ''))
    cfgs = {tuple((m.get(k) or '').strip() for k in ('sensor1_id', 'sensor2_id', 'gain1', 'gain2', 'unit')) for m in meta.values()}
    filled = len(cfgs) == 1 and all(next(iter(cfgs)))
    add('Cảm biến, gain, đơn vị không đổi', filled, 'một cấu hình suốt phiên' if filled else f'{len(cfgs)} cấu hình, hoặc còn ô trống')
    test = [r for r in rows if r['split'] == 'test']
    stale = [r['trial_id'] for r in test if r['trial_id'] not in res or (res[r['trial_id']]['valid'] == '1') != (r['status'] == 'OK')]
    add('results.csv khớp trials.csv', not stale, 'khớp' if not stale else f"lệch {len(stale)} lượt: {', '.join(stale[:8])}")
    noreason = [r['trial_id'] for r in rows if r['status'] == 'FAIL' and not r['note'].strip()]
    add('Mọi FAIL có lý do', not noreason, f"{c['FAIL']} FAIL" if not noreason else ', '.join(noreason))
    return rows, list(res.values()), out


def valid_only(res, m):
    a = {}
    for l in LOADS:
        v = [r for r in res if r['load'] == l and r['valid'] == '1']
        a[l] = pct(sum(r[m + '_pred'] == r['zone'] for r in v), len(v)) if v else None
    return a


def fill(template, out, tokens):
    with zipfile.ZipFile(template) as zi, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename == 'word/document.xml':
                s = d.decode('utf-8')
                for k, v in tokens.items():
                    s = s.replace('{{' + k + '}}', html.escape(str(v), quote=False))
                d = s.encode('utf-8')
            zo.writestr(it, d)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--p01', default=str(HERE.parents[1] / '03_raw' / 'P01'))
    ap.add_argument('--tien-do', action='store_true')
    ap.add_argument('--loopback'); ap.add_argument('--tie-baseline', choices=BASELINES)
    ap.add_argument('--out', default=str(HERE.parents[1] / '04_results' / 'P01' / 'doi_chieu'))
    ap.add_argument('--mau', default=str(HERE.parents[1] / '05_report' / 'Mau_bao_cao_thay_P01.docx'))
    ap.add_argument('--nhan', default='', help='nhan in dau bao cao, vd GIA LAP')
    a = ap.parse_args()
    p01 = Path(a.p01)
    if a.tien_do:
        return progress(p01)
    if any(r['status'] == 'PENDING' for r in read_csv(p01 / 'trials.csv')):
        raise SystemExit('Con luot PENDING: chua doi chieu nguong. Xem --tien-do.')
    for f in ('results.csv', 'summary_by_load.csv'):
        if not (p01 / f).is_file():
            raise SystemExit(f'Thieu {f}: chay run_p01_pipeline.py truoc.')
    rows, res, gate = qc_gate(p01, a.loopback)
    qc_ok = all(ok for _, ok, _ in gate)
    tab = sel.table(p01 / 'summary_by_load.csv'); by = {r['method']: r for r in tab}
    n_ok = {(m, l): int(by[m][f'{l}_correct'].split('/')[0]) for m in METHODS for l in LOADS}
    for m in METHODS:       # summary phai dung tu results hien tai
        for l in LOADS:
            if n_ok[m, l] != sum(r['load'] == l and r['valid'] == '1' and r[m + '_pred'] == r['zone'] for r in res):
                raise SystemExit('summary_by_load.csv khong khop results.csv: chay lai run_p01_pipeline.py')
    b, why = sel.pick(tab, BASELINES, a.tie_baseline)
    cands = [b] if b else list(BASELINES)       # hoa: xet ca hai
    m_star, _ = sel.pick(tab, sel.CANDIDATES, 'energy5')
    drops = {m: {l: (n_ok[m, 'empty'] - n_ok[m, l]) * 100 / 36 for l in LOADS[1:]} for m in BASELINES}
    ge33 = [m for m in BASELINES if all(n_ok[m, l] >= 33 for l in LOADS)]
    hit = {m: max(drops[m].values()) >= 15 for m in cands}
    notes = []
    if ge33:
        branch = 1
    elif len(set(hit.values())) > 1:
        raise SystemExit('B1 va B2 hoa nhung cho hai ket luan khac nhau: nhom chon theo chi phi roi chay lai voi --tie-baseline.')
    else:
        branch = 2 if hit[cands[0]] else 3
    vo = {m: valid_only(res, m) for m in cands}
    if branch == 2:
        for m in cands:
            v = vo[m]
            dv = max((v['empty'] - v[l] for l in LOADS[1:] if v[l] is not None and v['empty'] is not None), default=None)
            if dv is None or dv < 15:
                notes.append(f'{CODE[m]}: nếu chỉ tính lượt hợp lệ, mức giảm lớn nhất là {"không tính được" if dv is None else f"{dv:.1f} điểm %"} (<15). '
                             'Suy giảm có phần do lỗi thu, cần xử lý FAIL trước khi quy cho tải.')
    if not b:
        notes.append('B1 và B2 hòa theo hai tiêu chí đầu; nhóm chọn theo chi phí thực tế.')
    if by[m_star]['min_acc_pct'] > max(by[m]['min_acc_pct'] for m in cands):
        notes.append(f'{CODE[m_star]} tốt hơn baseline dài ở tải kém nhất: chỉ là tín hiệu thăm dò, chưa chứng minh tính mới.')
    final = branch if qc_ok else 0
    if not qc_ok:
        notes = ['Các con số bên dưới chỉ để tham khảo khi tìm lỗi đo, chưa dùng để kết luận.']
    fails = collections.Counter(r['load'] for r in rows if r['status'] == 'FAIL' and r['split'] == 'test')

    print('CONG QC:')
    for name, ok, d in gate:
        print(f"  [{'DAT' if ok else 'KHONG DAT'}] {name}: {d}")
    print('\nSo luot dung /36 (FAIL tinh sai):')
    for m in METHODS:
        print(f"  {CODE[m]} {m:9} " + ' | '.join(f'{l} {n_ok[m, l]}/36' for l in LOADS)
              + (' | giam ' + ', '.join(f'{l} {drops[m][l]:+.1f}' for l in LOADS[1:]) if m in BASELINES else ''))
    print(f"\nB* = {CODE.get(b, 'HOA')} ({why}); M* = {CODE[m_star]}")
    print('KET LUAN SANG LOC:', BRANCH[final])
    for n in notes:
        print(' -', n)

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    write_csv(out / 'cong_qc.csv', [dict(muc=n, dat=int(ok), chi_tiet=d) for n, ok, d in gate])
    write_csv(out / 'doi_chieu_nguong.csv', [dict(phuong_phap=m, ma=CODE[m], **{l: n_ok[m, l] for l in LOADS},
              dat_33_ca_ba=int(all(n_ok[m, l] >= 33 for l in LOADS)),
              **{f'giam_{l}_diem_pct': round((n_ok[m, 'empty'] - n_ok[m, l]) * 100 / 36, 2) for l in LOADS[1:]}) for m in METHODS])
    if Path(a.mau).is_file():
        t = {'NHAN': a.nhan, 'NGAY': dt.date.today().strftime('%d/%m/%Y'), 'KET_LUAN': BRANCH[final],
             'GHI_CHU': ' '.join(notes) or 'Không có.', 'BSTAR': CODE.get(b, 'hòa B1/B2'), 'MSTAR': CODE[m_star]}
        for i, (name, ok, d) in enumerate(gate, 1):
            t[f'QC{i}'], t[f'QC{i}CT'] = ('Đạt' if ok else 'KHÔNG ĐẠT'), d
        for m in METHODS:
            for l in LOADS:
                t[f'{CODE[m]}_{l}'] = f'{n_ok[m, l]}/36 ({n_ok[m, l] * 100 / 36:.1f}%)'.replace('.', ',')
            for l in LOADS[1:]:
                t[f'{CODE[m]}_D_{l}'] = f"{(n_ok[m, 'empty'] - n_ok[m, l]) * 100 / 36:+.1f}".replace('.', ',')
        for l in LOADS:
            t[f'FAIL_{l}'] = fails[l]
        for i in range(4):
            t[f'X{i}'] = '☒' if i == final else '☐'
        dst = out / f'Bao_cao_thay_P01_{dt.date.today():%Y%m%d}.docx'
        fill(a.mau, dst, t); print('\nDa dien mau bao cao:', dst)
    print('Ket qua:', out.resolve())


if __name__ == '__main__':
    main()
