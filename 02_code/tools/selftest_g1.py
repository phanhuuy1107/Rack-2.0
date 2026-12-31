"""SELFTEST loopback_qc.py va doi_chieu_nguong.py bang du lieu GIA LAP (tu xoa, khong phai du lieu nhom).
  python selftest_g1.py [--keep THU_MUC]
"""
import csv, json, math, random, shutil, subprocess, sys, tempfile
from pathlib import Path
import capture_pc_mcu as cap
from rack_common import METHODS, write_csv

HERE = Path(__file__).resolve().parent
P01 = HERE.parents[1] / '03_raw' / 'P01'
MAU = HERE.parents[1] / '05_report' / 'Mau_bao_cao_thay_P01.docx'


def run(args):
    r = subprocess.run([sys.executable, *map(str, args)], cwd=HERE, capture_output=True, text=True, encoding='utf-8')
    return r.returncode, r.stdout + r.stderr


def loop(folder, gain=1.01, delay=0.1, off=(20, -15), amp=0.35, ts=True, drop=False, wave='sin'):
    rng = random.Random(3); folder.mkdir(parents=True)
    def sig(t):
        if wave == 'sin':
            return math.sin(2 * math.pi * 200 * t + 0.7)
        return math.exp(-t / 0.02) * math.sin(2 * math.pi * 180 * t) if t >= 0 else 0.0
    for stem, a in [(f'NEN_{i:02d}', 0) for i in range(1, 4)] + [(f'LB_{i:02d}', amp * k) for i, k in enumerate((.4, .4, .7, .7, 1, 1), 1)]:
        A = a * 4095
        q = lambda x: max(0, min(4095, round(x)))
        s1 = [q(2048 + off[0] + A * sig((i - 160) / 8000) + rng.gauss(0, 2)) for i in range(960)]
        s2 = [q(2048 + off[1] + gain * A * sig((i - 160 - delay) / 8000) + rng.gauss(0, 2)) for i in range(960)]
        t = [1000 + 125 * i + (250 if drop and i > 400 else 0) for i in range(960)]
        (folder / f'{stem}.bin').write_bytes(cap.build_frame(1, 8000, s1, s2, 160, t_us=t if ts else None))


def p01_case(w, correct, fail_test=(), meta_bad=False):
    """correct[(method, load)] = so luot dung; ghi results/summary/metadata tuong ung."""
    w.mkdir(parents=True)
    rows = list(csv.DictReader(open(P01 / 'trials_original.csv', encoding='utf-8-sig')))
    shutil.copy2(P01 / 'trials_original.csv', w); shutil.copy2(P01 / 'summarize.py', w)
    seen, res, meta = {}, [], []
    for r in rows:
        bad = r['trial_id'] in fail_test
        r['status'], r['note'] = ('FAIL', 'GIA LAP') if bad else ('OK', '')
        meta.append(dict(dict.fromkeys(cap.META_FIELDS, ''), trial_id=r['trial_id'], sensor1_id='a', sensor2_id='b', gain1='1', gain2='1', unit='count',
                         qc_clipping='FAIL s1' if meta_bad and r['trial_id'] == 'T060' else 'OK', qc_sync='OK', qc_missing='OK'))
        if r['split'] != 'test':
            continue
        o = {k: r[k] for k in ('trial_id', 'split', 'load', 'zone', 'point', 'energy')}
        o.update(valid=0 if bad else 1, reason='x' if bad else '')
        for m in METHODS:
            k = (m, r['load'])
            if bad:
                o[m + '_pred'] = ''; continue
            seen[k] = seen.get(k, 0) + 1
            o[m + '_pred'] = r['zone'] if seen[k] <= correct[k] else {'A': 'M', 'M': 'B', 'B': 'A'}[r['zone']]
        res.append(o)
    write_csv(w / 'trials.csv', rows); write_csv(w / 'results.csv', res); write_csv(w / 'run_metadata.csv', meta)
    subprocess.run([sys.executable, 'summarize.py', 'results.csv'], cwd=w, check=True, capture_output=True)


def main():
    keep = Path(sys.argv[2]) if sys.argv[1:2] == ['--keep'] else None
    tmp = keep or Path(tempfile.mkdtemp(prefix='RACK_G1_'))
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        th = json.loads((HERE / 'nguong_loopback.json').read_text(encoding='utf-8'))
        th['nguoi_duyet'] = 'GIA LAP'; nf = tmp / 'nguong.json'; nf.write_text(json.dumps(th), encoding='utf-8')
        cf = tmp / 'cfg.json'; cf.write_text('{"gain1": "1", "gain2": "1"}', encoding='utf-8')
        cases = [('dat', {}, 0, ''), ('dat_xung', dict(wave='xung', amp=.4), 0, ''), ('gain', dict(gain=1.12), 1, 'Gain S2/S1'),
                 ('tre', dict(delay=1.3), 1, 'Lech thoi gian'), ('offset', dict(off=(400, 0), amp=.25), 1, 'Offset S1'),
                 ('clip', dict(amp=.55), 1, 'clipping'), ('mat_mau', dict(drop=True), 1, 'mat mau'), ('khong_ts', dict(ts=False), 2, 'dt do that')]
        for name, kw, code, text in cases:
            loop(tmp / name, **kw)
            c, out = run(['loopback_qc.py', 'kiem', tmp / name, '--nguong', nf, '--config', cf])
            assert c == code and text in out, (name, c, out)
            j = json.loads((tmp / name / 'loopback_ket_luan.json').read_text(encoding='utf-8'))
            m = {i['muc']: i['do_duoc'] for i in j['muc']}
            if name in ('dat', 'gain', 'tre'):
                g, d = float(m['Gain S2/S1 (trung vi)'].split()[0]), float(m['Lech thoi gian S2-S1 lon nhat'].split()[0])
                assert abs(g - kw.get('gain', 1.01)) < .004 and abs(d - kw.get('delay', .1)) < .06, (name, g, d)
            print(f'PASS loopback {name}: {j["ket_luan"]}')
        lb = tmp / 'dat' / 'loopback_ket_luan.json'
        E, B, A = 'empty', 'balanced', 'asymmetric'
        def tab(b1, b2, m1, m2):
            return {(m, l): v for m, vs in zip(METHODS, (b1, b2, m1, m2)) for l, v in zip((E, B, A), vs)}
        test_ids = [r['trial_id'] for r in csv.DictReader(open(P01 / 'trials_original.csv', encoding='utf-8-sig')) if r['load'] == A]
        P = [('n1_33_ca_ba', tab((36, 33, 33), (30, 30, 30), (20, 20, 20), (20, 20, 20)), {}, 'KET LUAN SANG LOC: Baseline dài đạt'),
             ('n3_32', tab((36, 32, 33), (30, 30, 30), (20, 20, 20), (20, 20, 20)), {}, 'KET LUAN SANG LOC: Không rơi vào'),
             ('n3_giam5', tab((32, 27, 30), (20, 20, 20), (20, 20, 20), (20, 20, 20)), {}, 'KET LUAN SANG LOC: Không rơi vào'),
             ('n2_giam6', tab((32, 26, 30), (20, 20, 20), (34, 33, 32), (20, 20, 20)), {}, 'tín hiệu thăm dò'),
             ('n2_do_fail', tab((34, 34, 28), (20, 20, 20), (20, 20, 20), (20, 20, 20)), dict(fail_test=test_ids[:8]), 'do lỗi thu'),
             ('n0_clip', tab((36, 36, 36), (36, 36, 36), (36, 36, 36), (36, 36, 36)), dict(meta_bad=True), 'KET LUAN SANG LOC: QC chưa đạt')]
        for name, c, kw, text in P:
            w = tmp / name; p01_case(w, c, **kw)
            code, out = run(['doi_chieu_nguong.py', '--p01', w, '--loopback', lb, '--out', w / 'dc', '--mau', MAU, '--nhan', 'GIẢ LẬP – KHÔNG PHẢI DỮ LIỆU'])
            assert code == 0 and text in out, (name, out)
            if name.startswith('n2'):
                assert 'Baseline dài tốt nhất giảm' in out, out
            assert list((w / 'dc').glob('*.docx')), out
            print(f'PASS nguong {name}')
        code, out = run(['doi_chieu_nguong.py', '--p01', tmp / 'n1_33_ca_ba', '--out', tmp / 'x'])
        assert 'QC chưa đạt' in out; print('PASS thieu loopback -> khong dien giai')
        w = tmp / 'pend'; w.mkdir(); shutil.copy2(P01 / 'trials_original.csv', w / 'trials.csv')
        code, out = run(['doi_chieu_nguong.py', '--p01', w]); assert code and 'PENDING' in out
        code, out = run(['doi_chieu_nguong.py', '--p01', w, '--tien-do']); assert code == 0 and 'T001 empty M-P1 low' in out, out
        print('PASS con PENDING -> tu choi doi chieu; --tien-do chay duoc')
        print('PASS SELFTEST G1 (du lieu gia lap, khong phai bang chung nghien cuu)')
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
