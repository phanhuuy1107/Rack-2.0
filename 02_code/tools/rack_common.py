"""Ham dung chung cho bo cong cu RACK V2 (Python 3.10+, chi thu vien chuan).

Dac trung r duoc tinh bang CHINH ham features() trong P01/analyze.py cua goi goc
(nap truc tiep tu file), de tham so cA/cM/cB va ca loi trung khop voi ket qua.
"""
import csv, hashlib, importlib.util, math, statistics as st
from pathlib import Path

ZONES = ('A', 'M', 'B')
LOADS = ('empty', 'balanced', 'asymmetric')
METHODS = ('peak100', 'energy100', 'energy5', 'energy20')
BASELINES = ('peak100', 'energy100')
CANDIDATES = ('energy5', 'energy20')
CODE = {'peak100': 'B1', 'energy100': 'B2', 'energy5': 'M1', 'energy20': 'M2'}
WINDOW_MS = {'peak100': 100, 'energy100': 100, 'energy5': 5, 'energy20': 20}
HERE = Path(__file__).resolve().parent
DEFAULT_ANALYZE = HERE.parent / 'P01' / 'analyze.py'


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    return path


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 16), b''):
            h.update(chunk)
    return h.hexdigest()


def load_analyze(path=None):
    """Nap module analyze.py cua goi goc de dung lai ham features()."""
    p = Path(path) if path else DEFAULT_ANALYZE
    if not p.is_file():
        raise SystemExit(f'Khong tim thay analyze.py: {p} (dung --analyze de chi duong dan)')
    spec = importlib.util.spec_from_file_location('rack_analyze', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, 'features'):
        raise SystemExit(f'{p} khong co ham features()')
    return mod, p


def read_signal(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        v = [(float(q['t_ms']), float(q['s1']), float(q['s2'])) for q in csv.DictReader(f)]
    if not v:
        raise ValueError('Empty signal file')
    t, a, b = map(list, zip(*v))
    return t, a, b


def nearest(x, centers):
    """Vung gan nhat; hoa thi theo thu tu A, M, B (giong analyze.py)."""
    return min(ZONES, key=lambda z: abs(x - centers[z]))


def distances(x, centers):
    d = {z: abs(x - centers[z]) for z in ZONES}
    s = sorted(d.values())
    return d, s[1] - s[0]


def quartiles(values):
    v = sorted(values)
    if len(v) == 1:
        return v[0], v[0]
    q = st.quantiles(v, n=4, method='inclusive')
    return q[0], q[2]


def fmt(x, nd=6):
    if x is None or x == '':
        return ''
    if isinstance(x, float):
        if not math.isfinite(x):
            return str(x)
        return f'{x:.{nd}g}'
    return x


def pct(n, d):
    return 100.0 * n / d if d else float('nan')
