"""Bieu do P01 theo 3 tai (Python 3.10+, chi thu vien chuan, xuat SVG chen duoc vao Word/PowerPoint).

  python plot_p01.py SUMMARY_BY_LOAD.csv PARAMS_DIR OUT_DIR [--label "P01 – du lieu nhom"]

SUMMARY_BY_LOAD.csv: dau ra summarize.py. PARAMS_DIR: dau ra export_params.py.
Sinh (theo bang "Bieu do / bang" cua Huong dan muc 11):
  acc_theo_tai.svg         Accuracy 4 phuong phap x 3 tai, nhan so dung/36, vach 33/36
  ma_tran_nham_<pp>.svg    Ma tran nham tung tai (hang A/M/B, cot A/M/B/FAIL), giu FAIL
  phan_bo_r_<pp>.svg       r tung luot theo tai x vung, cal rieng, duong cA/cM/cB
Khong ve lai so lieu cua published_reanalysis; khong loc luot FAIL.
"""
import argparse, html, math
from pathlib import Path
from rack_common import ZONES, LOADS, METHODS, CODE, read_csv

LOAD_VI = {'empty': 'Kệ trống', 'balanced': 'Tải cân bằng', 'asymmetric': 'Tải lệch'}
MCOL = {'peak100': '#2a5d9f', 'energy100': '#7fa7d9', 'energy5': '#c4561d', 'energy20': '#e8a273'}
ZCOL = {'A': '#2a5d9f', 'M': '#7a7a7a', 'B': '#c4561d'}
FONT = 'font-family="Arial, Helvetica, sans-serif"'


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.g = w, h, []

    def add(self, s):
        self.g.append(s)

    def text(self, x, y, s, size=12, anchor='start', fill='#222', weight='normal', rot=None):
        tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
                 f'font-weight="{weight}"{tr}>{html.escape(str(s))}</text>')

    def line(self, x1, y1, x2, y2, stroke='#999', width=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"{d}/>')

    def rect(self, x, y, w, h, fill, stroke='none'):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}"/>')

    def circle(self, x, y, r, fill, stroke=None):
        st = f' stroke="{stroke}" stroke-width="1.3"' if stroke else ''
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"{st}/>')

    def save(self, path):
        Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                              f'viewBox="0 0 {self.w} {self.h}" {FONT}>\n<rect width="100%" height="100%" fill="white"/>\n'
                              + '\n'.join(self.g) + '\n</svg>\n', encoding='utf-8')


def acc_chart(summary, out, label):
    idx = {(r['method'], r['load']): r for r in summary}
    W, H, L, R, T, B = 820, 430, 70, 190, 50, 60
    s = Svg(W, H)
    s.text(L, 24, f'Accuracy theo tải – 4 phương pháp ({label})', 15, weight='bold')
    pw, ph = W - L - R, H - T - B
    y = lambda v: T + ph * (1 - v / 100)
    for v in range(0, 101, 20):
        s.line(L, y(v), L + pw, y(v), '#e3e3e3'); s.text(L - 8, y(v) + 4, f'{v}%', 11, 'end', '#555')
    thr = 100 * 33 / 36
    s.line(L, y(thr), L + pw, y(thr), '#444', 1, '5 4'); s.text(L + pw + 4, y(thr) + 4, '33/36', 11, fill='#444')
    gw = pw / len(LOADS); bw = gw * 0.8 / len(METHODS)
    for i, load in enumerate(LOADS):
        x0 = L + i * gw + gw * 0.1
        for j, m in enumerate(METHODS):
            r = idx.get((m, load))
            if not r:
                continue
            acc = 100 * float(r['accuracy']); x = x0 + j * bw
            s.rect(x + 1, y(acc), bw - 2, y(0) - y(acc), MCOL[m])
            s.text(x + bw / 2, y(acc) - 4, f"{r['correct']}/{r['n']}", 10, 'middle', '#333')
        s.text(L + i * gw + gw / 2, T + ph + 20, LOAD_VI[load], 13, 'middle')
    s.line(L, y(0), L + pw, y(0), '#333')
    for j, m in enumerate(METHODS):
        yy = T + 60 + j * 22
        s.rect(L + pw + 20, yy - 10, 14, 14, MCOL[m]); s.text(L + pw + 40, yy + 1, f'{CODE[m]} {m}', 12)
    s.text(L, H - 12, 'Mẫu số = số lượt dự kiến/tải; lượt FAIL/không hợp lệ tính là sai. Nét đứt: 33/36 (mốc sàng lọc P01).', 11, fill='#555')
    s.text(18, T + ph / 2, 'Accuracy', 12, 'middle', rot=-90)
    s.save(out)


def confusion(results, m, out, label):
    W, H = 900, 300
    s = Svg(W, H)
    s.text(20, 24, f'Ma trận nhầm lẫn – {CODE[m]} {m} ({label})', 15, weight='bold')
    cols = (*ZONES, 'FAIL'); cw, ch = 46, 40
    for k, load in enumerate(LOADS):
        x0, y0 = 60 + k * 285, 80
        sub = [r for r in results if r['load'] == load]
        s.text(x0 + 2 * cw, y0 - 30, f'{LOAD_VI[load]} (n={len(sub)})', 13, 'middle', weight='bold')
        for j, c in enumerate(cols):
            s.text(x0 + j * cw + cw / 2, y0 - 8, c, 12, 'middle', '#c00' if c == 'FAIL' else '#222')
        for i, z in enumerate(ZONES):
            s.text(x0 - 8, y0 + i * ch + ch / 2 + 4, z, 12, 'end')
            tot = sum(r['zone'] == z for r in sub) or 1
            for j, c in enumerate(cols):
                n = sum(r['zone'] == z and (r[m + '_pred'] if r['valid'] == '1' else 'FAIL') == c for r in sub)
                a = n / tot
                fill = f'rgba(42,93,159,{a:.2f})' if c == z else (f'rgba(196,86,29,{a:.2f})' if n else 'white')
                s.rect(x0 + j * cw, y0 + i * ch, cw - 2, ch - 2, fill, '#ccc')
                s.text(x0 + j * cw + cw / 2 - 1, y0 + i * ch + ch / 2 + 4, n, 13, 'middle', '#fff' if a > 0.6 else '#222')
        s.text(x0 + 2 * cw, y0 + 3 * ch + 18, 'cột: dự đoán; hàng: vùng chuẩn', 10, 'middle', '#555')
    s.save(out)


def r_spread(feats, params, m, out, label):
    cen = {p['zone']: float(p['centroid']) for p in params if p['method'] == m}
    groups = [('cal', 'empty', 'Cal (trống, P1)')] + [('test', l, LOAD_VI[l]) for l in LOADS]
    pts = [(r, float(r[m + '_r'])) for r in feats if r['valid'] == '1' and r.get(m + '_r')]
    if not pts:
        return
    vals = [v for _, v in pts] + list(cen.values())
    lo, hi = min(vals), max(vals); pad = 0.08 * (hi - lo or 1); lo, hi = lo - pad, hi + pad
    W, H, L, R, T, B = 900, 440, 80, 150, 50, 70
    pw, ph = W - L - R, H - T - B
    s = Svg(W, H)
    s.text(L, 24, f'Phân bố r = ln(f1/f2) – {CODE[m]} {m} ({label})', 15, weight='bold')
    y = lambda v: T + ph * (hi - v) / (hi - lo)
    for z in ZONES:
        s.line(L, y(cen[z]), L + pw, y(cen[z]), ZCOL[z], 1.5, '6 4')
        s.text(L + pw + 6, y(cen[z]) + 4, f'c{z} = {cen[z]:.3g}', 12, fill=ZCOL[z])
    gw = pw / len(groups); sw = gw / 3
    for gi, (split, load, name) in enumerate(groups):
        x0 = L + gi * gw
        if gi:
            s.line(x0, T, x0, T + ph, '#ddd')
        s.text(x0 + gw / 2, T + ph + 36, name, 12, 'middle', weight='bold')
        for zi, z in enumerate(ZONES):
            xc = x0 + zi * sw + sw / 2
            s.text(xc, T + ph + 18, z, 11, 'middle', ZCOL[z])
            sel = [(r, v) for r, v in pts if r['split'] == split and r['load'] == load and r['zone'] == z]
            for k, (r, v) in enumerate(sel):
                dx = ((k * 7) % 11 - 5) * sw / 16
                ok = r[m + '_pred'] == z
                s.circle(xc + dx, y(v), 3.2, ZCOL[z] if ok else 'white', None if ok else ZCOL[z])
    s.line(L, T, L, T + ph, '#333')
    raw = (hi - lo) / 5; mag = 10 ** math.floor(math.log10(raw))
    step = next(k * mag for k in (1, 2, 2.5, 5, 10) if k * mag >= raw)
    v = math.ceil(lo / step) * step
    while v <= hi:
        s.line(L - 4, y(v), L, y(v), '#333'); s.text(L - 6, y(v) + 4, f'{v:.4g}', 10, 'end', '#555'); v += step
    s.text(18, T + ph / 2, 'r', 13, 'middle', rot=-90)
    s.text(L, H - 10, 'Chấm đặc: dự đoán đúng; chấm rỗng: dự đoán sai. Nét đứt: centroid từ cal. Lượt FAIL không có r nên không vẽ (xem ma trận nhầm).', 11, fill='#555')
    s.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('summary'); ap.add_argument('params_dir'); ap.add_argument('out_dir')
    ap.add_argument('--label', default='P01')
    a = ap.parse_args()
    od = Path(a.out_dir); od.mkdir(parents=True, exist_ok=True)
    summary = read_csv(a.summary)
    feats = read_csv(Path(a.params_dir) / 'features_r.csv')
    params = read_csv(Path(a.params_dir) / 'params_cA_cM_cB.csv')
    test = [r for r in feats if r['split'] == 'test']
    acc_chart(summary, od / 'acc_theo_tai.svg', a.label)
    made = ['acc_theo_tai.svg']
    for m in METHODS:
        confusion(test, m, od / f'ma_tran_nham_{CODE[m]}_{m}.svg', a.label)
        r_spread(feats, params, m, od / f'phan_bo_r_{CODE[m]}_{m}.svg', a.label)
        made += [f'ma_tran_nham_{CODE[m]}_{m}.svg', f'phan_bo_r_{CODE[m]}_{m}.svg']
    print('Da ve', len(made), 'bieu do vao', od)


if __name__ == '__main__':
    main()
