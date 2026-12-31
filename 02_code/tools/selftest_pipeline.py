"""SELFTEST toan bo chuoi cong cu bang du lieu GIA LAP (Python 3.10+).
KHONG PHAI DU LIEU THUC NGHIEM. Moi file sinh ra nam trong thu muc tam va bi xoa.
 
  python selftest_pipeline.py [--keep THU_MUC]   (chay tu 02_code/tools)
 
Kiem tra: tin hieu tong hop -> analyze.py goc -> summarize.py goc -> export_params ->
select_bstar_mstar -> paired_table -> error_cases -> evaluate_p02 goc (P02 gia lap)
-> capture_pc_mcu --simulate (MCU gia lap) -> decode khung.
"""
import csv, importlib.util, math, random, shutil, subprocess, sys, tempfile
from pathlib import Path
 
HERE = Path(__file__).resolve().parent
P01 = HERE.parent / 'P01'
ROOT_CODE = HERE.parent
PY = sys.executable
 
 
def run(args, cwd, ok=(0,)):
    r = subprocess.run([PY, *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    if r.returncode not in ok:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit(f'LOI: {" ".join(map(str, args))} -> {r.returncode}')
    return r.stdout
 
 
def synth(path, zone, load, energy, point, window_bias, rng, fs=8000):
    """r som (0-5 ms) phu thuoc vung; thanh phan muon (>8 ms) phu thuoc tai -> lam lech cua so dai."""
    ratio = {'A': 2.2, 'M': 1.0, 'B': 0.45}[zone] * (1.15 if point == 'P2' else 1.0)
    late = {'empty': 1.0, 'balanced': 1.6, 'asymmetric': 0.45}[load] * window_bias
    amp = 300 if energy == 'low' else 700
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['t_ms', 's1', 's2'])
        for i in range(-160, 801):
            t = i / fs * 1000
            e = l = 0.0
            if t >= 0:
                e = math.exp(-t / 2.0) * math.sin(2 * math.pi * 1.2 * t)
                l = (math.exp(-(t - 8) / 30) * math.sin(2 * math.pi * 0.18 * t)) if t >= 8 else 0.0
            s1 = 2048 + amp * (math.sqrt(ratio) * e + 0.8 * late * l) + rng.gauss(0, 2)
            s2 = 2048 + amp * (e / math.sqrt(ratio) + 0.8 * l) + rng.gauss(0, 2)
            w.writerow([f'{t:.6f}', f'{s1:.3f}', f'{s2:.3f}'])
 
 
def main():
    keep = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None
    tmp = Path(keep) if keep else Path(tempfile.mkdtemp(prefix='RACK_SELFTEST_'))
    if keep:
        if '03_raw' in tmp.resolve().parts:
            raise SystemExit('Khong dung 03_raw cho SELFTEST')
        tmp.mkdir(parents=True, exist_ok=True)
    rng = random.Random(7)
    try:
        print('SELFTEST - du lieu GIA LAP, khong phai du lieu nhom. Thu muc:', tmp)
        w = tmp / 'P01'; (w / 'signals').mkdir(parents=True)
        for f in ('analyze.py', 'summarize.py'):
            shutil.copy2(P01 / f, w / f)
        with open(P01.parent.parent / '03_raw' / 'P01' / 'trials_original.csv', encoding='utf-8-sig') as f:
            plan = list(csv.DictReader(f))
        assert len(plan) == 126
        fails = {'T010', 'T050'}
        for r in plan:
            if r['trial_id'] in fails:
                r['status'], r['note'] = 'FAIL', 'GIA LAP: mat mau'
                continue
            r['status'], r['note'] = 'OK', 'GIA LAP'
            synth(w / 'signals' / f"{r['trial_id']}.csv", r['zone'], r['load'], r['energy'], r['point'], 1.0, rng)
        with open(w / 'trials.csv', 'w', newline='', encoding='utf-8') as f:
            dw = csv.DictWriter(f, fieldnames=list(plan[0])); dw.writeheader(); dw.writerows(plan)
        for f in ('audit_p01.py', 'trials_original.csv'):
            shutil.copy2(P01.parent.parent / '03_raw' / 'P01' / f, w / f)
        (w / 'run_metadata.csv').write_text('trial_id,block_id\n', encoding='utf-8')
        out = run([HERE / 'run_p01_pipeline.py', '--p01', w, '--results-dir', tmp / 'pipe', '--log-dir', tmp / 'logs',
                   '--label', 'GIA LAP - khong phai du lieu', '--tie-baseline', 'peak100'], HERE)
        print(out[-500:])
        svgs = sorted(p.name for p in (tmp / 'pipe' / 'bieu_do').glob('*.svg'))
        assert len(svgs) == 9, svgs
        assert (tmp / 'pipe' / 'ca_loi' / 'ca_loi.csv').is_file()
        par = tmp / 'params'
        print(run([HERE / 'export_params.py', w / 'trials.csv', w / 'signals', par, '--results', w / 'results.csv',
                   '--analyze', w / 'analyze.py', '--version', 'SELFTEST'], HERE)[-900:])
        with open(par / 'params_cA_cM_cB.csv', encoding='utf-8') as f:
            pr = list(csv.DictReader(f))
        assert len(pr) == 12 and all(int(p['n_cal_valid']) >= 5 for p in pr)
        assert (par / 'centroids.h').read_text().count('RACK_C_') == 4
        sel = tmp / 'chon'
        out = run([HERE / 'select_bstar_mstar.py', w / 'summary_by_load.csv', sel, '--tie-baseline', 'peak100'], HERE, ok=(0,))
        print(out[:1500])
        assert 'B* = ' in out and 'M* = ' in out
        print(run([HERE / 'paired_table.py', w / 'results.csv', 'peak100', 'energy5', tmp / 'cap'], HERE)[-800:])
        meta = tmp / 'meta.csv'
        with open(meta, 'w', newline='', encoding='utf-8') as f:
            mw = csv.writer(f); mw.writerow(['trial_id', 'block_id'])
            for r in plan:
                mw.writerow([r['trial_id'], 'B0' + str(int(r['repeat']))])
        out = run([HERE / 'paired_table.py', w / 'results.csv', 'energy100', 'energy5', tmp / 'cap2', '--metadata', meta], HERE)
        assert (tmp / 'cap2' / 'doi_chung_B2_M1.csv').read_text(encoding='utf-8').count('load_block') == 9
        print(run([HERE / 'error_cases.py', par, w / 'signals', tmp / 'ca_loi', '--methods', 'peak100,energy5', '--svg'], HERE)[-1200:])
        with open(tmp / 'ca_loi' / 'ca_loi.csv', encoding='utf-8') as f:
            cl = list(csv.DictReader(f))
        assert any('F_THU' in c['goi_y'] for c in cl), 'FAIL gia lap phai xuat hien trong ca loi'
        # P02 gia lap nho: kiem tra evaluate_p02 goc + paired_table voi block
        print(run([ROOT_CODE / 'evaluate_p02.py', '--self-test'], ROOT_CODE))
        # MCU gia lap: 3 luot dau
        sim = tmp / 'sim'
        auto = '|'.join(['', 'o', ''] + ['', ''] * 3 + ['q'])
        out = run([HERE / 'capture_pc_mcu.py', '--simulate', '--workdir', sim, '--trials', P01.parent.parent / '03_raw' / 'P01' / 'trials_original.csv',
                   '--config', HERE / 'capture_config.example.json', '--analyze', w / 'analyze.py',
                   '--sim-faults', 'T002=clip,T003=gap,T004=jitter', '--auto', auto], HERE)
        print(out[-1200:])
        with open(sim / 'trials.csv', encoding='utf-8') as f:
            st = [r['status'] for r in csv.DictReader(f)]
        assert st[:4] == ['OK', 'FAIL', 'FAIL', 'FAIL'] and st[4:].count('PENDING') == 122, st[:5]
        assert out.count('960 mau') >= 4 and 'clipping' in out and 'mat mau' in out and 'khong deu' in out
        bins = sorted((sim / 'raw_mcu').glob('*.bin'))
        print(run([HERE / 'capture_pc_mcu.py', '--decode', bins[0], '--out', tmp / 'decoded.csv'], HERE))
        spec = importlib.util.spec_from_file_location('a', w / 'analyze.py'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        rows = list(csv.DictReader(open(sim / 'signals' / 'T001.csv', encoding='utf-8')))
        mod.features([float(r['t_ms']) for r in rows], [float(r['s1']) for r in rows], [float(r['s2']) for r in rows])
        print('PASS SELFTEST toan chuoi (du lieu gia lap; khong phai bang chung nghien cuu)')
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)
 
 
if __name__ == '__main__':
    main()
 