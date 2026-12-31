"""Chay toan bo phan tich P01 bang MOT lenh (Python 3.10+, thu vien chuan).

  python run_p01_pipeline.py [--p01 ../../03_raw/P01] [--results-dir ../../04_results/P01]
                             [--log-dir ../../06_logs] [--tie-baseline peak100|energy100]
                             [--label "P01 du lieu nhom"]

Thu tu (Huong dan muc 6): audit_p01.py -> analyze.py -> summarize.py (script goc, chay trong
thu muc P01, khong sua) -> export_params (cA/cM/cB) -> select_bstar_mstar (B*/M*) ->
paired_table (B* vs M*) -> error_cases (ca loi + dang song) -> plot_p01 (bieu do 3 tai).
Neu audit_p01.py bao con PENDING/thieu file thi DUNG (khong phan tich du lieu chua du).
Toan bo man hinh duoc luu vao 06_logs/<ngay>_P01_pipeline.log (log thuc nghiem chua centroid
va so luot cal hop le, theo Huong dan muc 6).
"""
import argparse, datetime as dt, subprocess, sys
from pathlib import Path
from rack_common import read_csv, sha256

HERE = Path(__file__).resolve().parent
PY = sys.executable


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--p01', default=str(HERE.parents[1] / '03_raw' / 'P01'))
    ap.add_argument('--results-dir', default=str(HERE.parents[1] / '04_results' / 'P01'))
    ap.add_argument('--log-dir', default=str(HERE.parents[1] / '06_logs'))
    ap.add_argument('--tie-baseline', choices=('peak100', 'energy100'))
    ap.add_argument('--label', default='P01')
    ap.add_argument('--version', default='P01_' + dt.date.today().strftime('%Y%m%d'))
    a = ap.parse_args()
    p01, res = Path(a.p01).resolve(), Path(a.results_dir).resolve()
    logp = Path(a.log_dir) / f'{dt.date.today().isoformat()}_P01_pipeline.log'
    logp.parent.mkdir(parents=True, exist_ok=True); res.mkdir(parents=True, exist_ok=True)
    log = logp.open('a', encoding='utf-8')

    def say(msg):
        print(msg); log.write(msg + '\n'); log.flush()

    def step(name, args, cwd, ok=(0,)):
        say(f'\n===== {name}: python {" ".join(map(str, args))}  (cwd={cwd})')
        r = subprocess.run([PY, *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding='utf-8')
        say(r.stdout.rstrip()); say(r.stderr.rstrip()) if r.stderr.strip() else None
        if r.returncode not in ok:
            say(f'DUNG o buoc {name} (ma thoat {r.returncode}).'); log.close(); sys.exit(r.returncode or 1)
        return r

    say(f'#### RACK V2 P01 pipeline {dt.datetime.now().isoformat(timespec="seconds")} | nhan: {a.label}')
    for f in ('trials.csv', 'trials_original.csv', 'analyze.py', 'audit_p01.py', 'summarize.py'):
        say(f'sha256 {f}: {sha256(p01 / f)}')
    step('audit_p01', ['audit_p01.py'], p01)
    step('analyze', ['analyze.py', 'trials.csv', 'signals', 'results.csv'], p01)
    step('summarize', ['summarize.py', 'results.csv'], p01)
    par = res / 'tham_so'
    step('export_params', [HERE / 'export_params.py', p01 / 'trials.csv', p01 / 'signals', par,
                           '--results', p01 / 'results.csv', '--analyze', p01 / 'analyze.py', '--version', a.version], HERE)
    sel = ['select_bstar_mstar.py', p01 / 'summary_by_load.csv', res / 'chon_B_M']
    if a.tie_baseline:
        sel += ['--tie-baseline', a.tie_baseline]
    r = step('select_bstar_mstar', [HERE / sel[0], *sel[1:]], HERE, ok=(0, 2))
    b = next((l.split('= ')[1].split()[0] for l in r.stdout.splitlines() if l.startswith('- B* = ')), 'CHUA')
    m = next((l.split('= ')[1].split()[0] for l in r.stdout.splitlines() if l.startswith('- M* = ')), 'energy5')
    if b == 'CHUA':
        say('B1/B2 hoa: bang cap dung tam peak100; chay lai voi --tie-baseline sau khi nhom chon theo chi phi.')
        b = 'peak100'
    meta = p01 / 'run_metadata.csv'
    mt = ['--metadata', meta] if meta.is_file() and read_csv(meta) else []
    step('paired_table', [HERE / 'paired_table.py', p01 / 'results.csv', b, m, res / 'doi_chung', *mt], HERE)
    step('error_cases', [HERE / 'error_cases.py', par, p01 / 'signals', res / 'ca_loi', '--svg', *mt], HERE)
    step('plot_p01', [HERE / 'plot_p01.py', p01 / 'summary_by_load.csv', par, res / 'bieu_do', '--label', a.label], HERE)
    say(f'\nXONG. Ket qua: {res}\nLog: {logp.resolve()}\nNhac lai: QC thiet bi thu cong van bat buoc; B*/M* la de xuat, can thay duyet.')
    log.close()


if __name__ == '__main__':
    main()
