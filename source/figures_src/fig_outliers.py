"""Outlier Handling concept figure (images/outlier-concepts.png).
The numbers come from the app's own functions (out_detect / out_univariate / out_mahalanobis / out_treat in
inst/www/funs_pre_treat.R), run by fig_outliers_data.R on synthetic data with the default settings of the window
(Options > Outlier Handling): Robust z k = 3.5, IQR k = 1.5 with quartiles 0.25/0.75, Z-score k = 3, Hampel k = 3 and
Half window = 5, Mahalanobis Alpha = 0.025, Flag values = Below and above the limits, Detect on = Original values.
Usage: Rscript fig_outliers_data.R <funs_pre_treat.R> out.json ; python fig_outliers.py out.json
Inline SVG rendered by headless Chrome at 2x."""
import os, sys, json, math, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
D = json.load(open(sys.argv[1], encoding="utf-8"))

INK, MUTED, EDGE, BG = "#1f2a33", "#5f6b75", "#aab7c0", "#f6f8f9"
KEPT, FLAG, LIM = "#97a6b2", "#D7301F", "#2166AC"     # app plots: kept grey, flagged red, limits blue
PW, PH = 300, 250
W = 990


def dot(x, y, col=KEPT, r=3.4, op=1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="{op}" stroke="white" stroke-width="0.8"/>'


def flagdot(x, y, r=4.4):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{FLAG}" stroke="white" stroke-width="0.9"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 3.2}" fill="none" stroke="{FLAG}" stroke-width="1.3"/>')


def label(x, y, txt, anchor="start", col=INK, size=11.5, weight=600, italic=False):
    st = "italic" if italic else "normal"
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-style="{st}" font-weight="{weight}" '
            f'stroke="{BG}" stroke-width="4" stroke-linejoin="round" paint-order="stroke" fill="{col}">{txt}</text>')


def axes(xl, yl):
    return (f'<path d="M14,{PH - 14} H70 M14,{PH - 14} V{PH - 70}" stroke="{MUTED}" stroke-width="1.2" fill="none" '
            f'marker-end="url(#ar)"/>'
            f'<text x="30" y="{PH - 19}" font-size="10.5" fill="{MUTED}">{xl}</text>'
            f'<text transform="translate(26,{PH - 30}) rotate(-90)" font-size="10.5" fill="{MUTED}">{yl}</text>')


def frame(inner, n):
    return (f'<svg width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}"><defs>'
            f'<marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L8,4 L0,8 z" fill="{MUTED}"/></marker>'
            f'<clipPath id="cp{n}"><rect width="{PW}" height="{PH}" rx="8"/></clipPath></defs>'
            f'<g clip-path="url(#cp{n})"><rect width="{PW}" height="{PH}" fill="{BG}"/>{inner}</g>'
            f'<rect x="0.5" y="0.5" width="{PW - 1}" height="{PH - 1}" rx="8" fill="none" stroke="#d5dde3"/></svg>')


def swarm(xs, step=6.2, rad=5.6):
    """deterministic vertical offsets so that dots on a line do not overlap"""
    offs = [0, -1, 1, -2, 2, -3, 3]
    placed, out = [], [0] * len(xs)
    for i in sorted(range(len(xs)), key=lambda i: xs[i]):
        for o in offs:
            y = o * step
            if all(math.hypot(xs[i] - px, y - py) >= rad for px, py in placed):
                break
        placed.append((xs[i], y))
        out[i] = y
    return out


# ---- (a) one variable, three univariate methods ------------------------------------------------------------------
A = D["a"]
xa = A["x"]
v0, v1 = 3.5, 21.5
X0, X1 = 22, PW - 16


def ax(v):
    return X0 + (v - v0) / (v1 - v0) * (X1 - X0)


rows = [("z", "Z-score (mean ± k·SD), k = 3"), ("iqr", "IQR (Tukey fences), k = 1.5"),
        ("mad", "Robust z (median ± k·MAD), k = 3.5")]
off = swarm([ax(v) for v in xa])
fx = sorted((ax(v), i) for i, v in enumerate(xa) if v > 13.9)       # the three flagged by the robust methods
for (x1_, i1), (x2_, i2) in zip(fx, fx[1:]):
    if x2_ - x1_ < 15:
        off[i1], off[i2] = -7, 7
inner_a = axes("Value", "")
for r, (key, name) in enumerate(rows):
    m = A["methods"][key]
    cy = 52 + 66 * r
    lo, hi = ax(m["lower"]), ax(m["upper"])
    inner_a += (f'<rect x="{lo:.1f}" y="{cy - 20}" width="{hi - lo:.1f}" height="40" fill="{LIM}" fill-opacity="0.09"/>'
                f'<path d="M{lo:.1f},{cy - 20} V{cy + 20} M{hi:.1f},{cy - 20} V{cy + 20}" stroke="{LIM}" stroke-width="1.4" '
                f'stroke-dasharray="4 3"/>')
    for v, o, f in zip(xa, off, m["flag"]):
        inner_a += flagdot(ax(v), cy + o, r=3.6) if f else dot(ax(v), cy + o)
    nf = sum(m["flag"])
    inner_a += label(12, cy - 25, name, size=11.5)
    inner_a += label(PW - 12, cy - 25, f"{nf} flagged", "end", col=FLAG, size=11.5)
svg_a = frame(inner_a, 1)

# ---- (b) Hampel filter on a seasonal series -------------------------------------------------------------------------
B = D["b"]
tb, xb = B["t"], B["x"]
yv0, yv1 = 15.4, 28.8
BX0, BX1, BY0, BY1 = 40, 224, PH - 42, 30


def bx(t):
    return BX0 + (t - tb[0]) / (tb[-1] - tb[0]) * (BX1 - BX0)


def by(v):
    return BY0 + (v - yv0) / (yv1 - yv0) * (BY1 - BY0)


up = [(bx(t), by(u)) for t, u in zip(tb, B["upper"]) if u is not None]
lo = [(bx(t), by(l)) for t, l in zip(tb, B["lower"]) if l is not None]
band = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in up) + " L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in lo[::-1]) + " Z"
inner_b = axes("Time", "Value")
inner_b += f'<path d="{band}" fill="{LIM}" fill-opacity="0.13" stroke="none"/>'
inner_b += ''.join(f'<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
                   f'" fill="none" stroke="{LIM}" stroke-width="1" stroke-dasharray="4 3"/>' for pts in (up, lo))
inner_b += ('<path d="M' + " L".join(f"{bx(t):.1f},{by(v):.1f}" for t, v in zip(tb, xb)) +
            f'" fill="none" stroke="{KEPT}" stroke-width="0.9"/>')
sp = B["spike"] - 1
for i, (t, v) in enumerate(zip(tb, xb)):
    if not B["flag"][i]:
        inner_b += dot(bx(t), by(v), r=2.1)
for i, (t, v) in enumerate(zip(tb, xb)):
    if B["flag"][i]:
        inner_b += flagdot(bx(t), by(v), r=3.6)
# whole series, without time: the spike is an ordinary value
MX = 262
inner_b += f'<line x1="{MX - 22}" y1="{BY1 - 8}" x2="{MX - 22}" y2="{BY0 + 4}" stroke="#d5dde3" stroke-width="1"/>'
order = sorted(range(len(xb)), key=lambda i: xb[i])
moff = {}
placed = []
for i in order:
    y = by(xb[i])
    for o in (0, -1, 1, -2, 2, -3, 3):
        x = MX + o * 5.2
        if all(math.hypot(x - px, y - py) >= 4.6 for px, py in placed):
            break
    placed.append((x, y))
    moff[i] = x
inner_b += "".join(dot(moff[i], by(xb[i]), r=2.4) for i in range(len(xb)) if i != sp)
inner_b += flagdot(moff[sp], by(xb[sp]), r=3.4)
inner_b += label(MX, BY1 - 14, "all values", "middle", col=MUTED, size=10.5, weight=400)
ly = by(26.7)
inner_b += (f'<line x1="{bx(tb[sp]):.1f}" y1="{ly + 5:.1f}" x2="{bx(tb[sp]):.1f}" y2="{by(xb[sp]) - 9:.1f}" '
            f'stroke="{FLAG}" stroke-width="1.1"/>')
inner_b += label(bx(tb[sp]), ly, "spike in winter", "middle", col=FLAG, size=11.5)
inner_b += label(12, 18, "band: rolling median ± k·MAD", col=LIM, size=10.5, weight=400)
svg_b = frame(inner_b, 2)

# ---- (c) Mahalanobis distance -----------------------------------------------------------------------------------------
C = D["c"]
c1, c2, ell = C["v1"], C["v2"], C["ell"]
ex = [p[0] for p in ell] + c1
ey = [p[1] for p in ell] + c2
CX0, CX1, CY0, CY1 = 50, PW - 18, PH - 46, 34
mx0, mx1, my0, my1 = min(ex), max(ex), min(ey), max(ey)


def cx(v):
    return CX0 + (v - mx0) / (mx1 - mx0) * (CX1 - CX0)


def cy(v):
    return CY0 - (v - my0) / (my1 - my0) * (CY0 - CY1)


inner_c = axes("Variable 1", "Variable 2")
inner_c += ('<path d="M' + " L".join(f"{cx(p[0]):.1f},{cy(p[1]):.1f}" for p in ell) +
            f' Z" fill="{LIM}" fill-opacity="0.09" stroke="{LIM}" stroke-width="1.4" stroke-dasharray="4 3"/>')
# rugs: each value alone lies inside the range of its variable
ry, rx = PH - 30, 30
inner_c += "".join(f'<line x1="{cx(v):.1f}" y1="{ry - 5}" x2="{cx(v):.1f}" y2="{ry + 1}" stroke="{KEPT}" stroke-width="1"/>'
                   for v, f in zip(c1, C["flag"]) if not f)
inner_c += "".join(f'<line x1="{rx - 1}" y1="{cy(v):.1f}" x2="{rx + 5}" y2="{cy(v):.1f}" stroke="{KEPT}" stroke-width="1"/>'
                   for v, f in zip(c2, C["flag"]) if not f)
for v1_, v2_, f, d in zip(c1, c2, C["flag"], C["dist"]):
    if f:
        inner_c += (f'<line x1="{cx(v1_):.1f}" y1="{ry - 7}" x2="{cx(v1_):.1f}" y2="{ry + 2}" stroke="{FLAG}" stroke-width="2"/>'
                    f'<line x1="{rx - 2}" y1="{cy(v2_):.1f}" x2="{rx + 7}" y2="{cy(v2_):.1f}" stroke="{FLAG}" stroke-width="2"/>')
inner_c += "".join(dot(cx(a), cy(b)) for a, b, f in zip(c1, c2, C["flag"]) if not f)
for a, b, f, d in zip(c1, c2, C["flag"], C["dist"]):
    if f:
        inner_c += flagdot(cx(a), cy(b), r=4)
        inner_c += label(cx(a) + 12, cy(b) + 4, f"D = {d:.2f}", col=FLAG, size=12)
inner_c += label(12, 18, f"dashed ellipse: D = {C['cutoff']:.2f} (cutoff)", col=LIM, size=10.5, weight=400)
svg_c = frame(inner_c, 3)

zf = A["methods"]["z"]
PANELS = [
    ("(a) Univariate limits", "the same 40 values; default k of each method", svg_a,
     f"A gross error ({max(xa):g}) inflates the SD: the z-score flags only it and misses the two moderate outliers "
     "(masking). The IQR and the robust z flag all three."),
    ("(b) Temporal: Hampel filter", "k = 3, Half window = 5 observations on each side", svg_b,
     f"A summer-like value in winter is far from its neighbours in time, but ordinary for the whole series: "
     f"the robust z on all values (limits {B['glower']:.1f} to {B['gupper']:.1f}) flags nothing."),
    ("(c) Multivariate: Mahalanobis", "Alpha = 0.025, cutoff from χ² with 2 df", svg_c,
     "Each value of the flagged observation is ordinary for its variable (ticks on the axes; the robust z flags "
     "nothing), but the combination breaks the correlation."),
]
cards = "".join(f'<div class="card"><div class="t">{t}</div><div class="p">{p}</div>{s}<div class="n">{n}</div></div>'
                for t, p, s, n in PANELS)

# ---- (d) treatments: table of the first rows under each action ---------------------------------------------------------
T = D["d"]
ids, tab = T["ids"], T["tab"]
flags = {(f["id"], f["variable"]) for f in T["flags"]}
VARS = [("Temperature", "Temp.", 1), ("Chlorophyll", "Chl.", 2)]
GROUPS = [("original", "Original values"), ("na", "Replace by NA"), ("cap", "Cap at the limits"),
          ("median", "Replace by the median"), ("remove", "Remove the observations")]
TW = 3 * PW + 48
IDW, GAP = 52, 10
GW = (TW - IDW - GAP * (len(GROUPS) - 1)) / len(GROUPS)
RH, HY = 23, 44
TH = HY + RH * len(ids) + 6


def fmt(v, d):
    return "NA" if v is None else f"{v:.{d}f}"


tb_ = f'<svg width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}">'
tb_ += f'<text x="4" y="{HY - 6}" font-size="12" font-weight="600" fill="{MUTED}">ID</text>'
for g, (key, name) in enumerate(GROUPS):
    gx = IDW + g * (GW + GAP)
    col = INK if key == "original" else LIM
    tb_ += f'<text x="{gx + GW / 2:.1f}" y="15" text-anchor="middle" font-size="13" font-weight="700" fill="{col}">{name}</text>'
    tb_ += f'<line x1="{gx:.1f}" y1="22" x2="{gx + GW:.1f}" y2="22" stroke="{EDGE}" stroke-width="1"/>'
    for vname, short, k in VARS:
        tb_ += (f'<text x="{gx + GW * (2 * k - 1) / 4:.1f}" y="{HY - 6}" text-anchor="middle" font-size="12" '
                f'font-weight="600" fill="{MUTED}">{short}</text>')
for r, i in enumerate(ids):
    y = HY + RH * r
    if r % 2 == 0:
        tb_ += f'<rect x="0" y="{y}" width="{TW}" height="{RH}" fill="{BG}"/>'
    tb_ += f'<text x="4" y="{y + 16}" font-size="12.5" fill="{INK}">{i}</text>'
    for g, (key, name) in enumerate(GROUPS):
        gx = IDW + g * (GW + GAP)
        t = tab[key]
        if not t["present"][r]:
            tb_ += (f'<rect x="{gx + 2:.1f}" y="{y + 3}" width="{GW - 4:.1f}" height="{RH - 6}" rx="4" fill="#eceff1"/>'
                    f'<line x1="{gx + 10:.1f}" y1="{y + RH / 2}" x2="{gx + GW - 10:.1f}" y2="{y + RH / 2}" stroke="{EDGE}" stroke-width="1"/>'
                    f'<text x="{gx + GW / 2:.1f}" y="{y + 16}" text-anchor="middle" font-size="12" font-style="italic" '
                    f'stroke="#eceff1" stroke-width="5" paint-order="stroke" fill="{MUTED}">row removed</text>')
            continue
        for vname, short, k in VARS:
            v = t[vname][r]
            d = 1 if vname == "Temperature" else 2
            if key == "cap" and (i, vname) in flags:
                d = 2
            xc = gx + GW * (2 * k - 1) / 4
            fl = (i, vname) in flags
            if fl and key == "original":
                tb_ += (f'<rect x="{xc - 30:.1f}" y="{y + 3}" width="60" height="{RH - 6}" rx="4" fill="{FLAG}" fill-opacity="0.13"/>'
                        f'<text x="{xc:.1f}" y="{y + 16}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{FLAG}">{fmt(v, d)}</text>')
            elif fl:
                tb_ += (f'<rect x="{xc - 30:.1f}" y="{y + 3}" width="60" height="{RH - 6}" rx="4" fill="{LIM}" fill-opacity="0.12"/>'
                        f'<text x="{xc:.1f}" y="{y + 16}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{LIM}"'
                        f'{" font-style=" + chr(34) + "italic" + chr(34) if v is None else ""}>{fmt(v, d)}</text>')
            else:
                tb_ += f'<text x="{xc:.1f}" y="{y + 16}" text-anchor="middle" font-size="12.5" fill="{INK}">{fmt(v, d)}</text>'
tb_ += "</svg>"

lim = {l["Variable"]: l for l in T["lims"]}
lt, lc = lim["Temperature"], lim["Chlorophyll"]
NOTE_D = (f"Robust z, k = 3.5: limits {lt['Lower_limit']:.2f} to {lt['Upper_limit']:.2f} (Temperature) and "
          f"{lc['Lower_limit']:.2f} to {lc['Upper_limit']:.2f} (Chlorophyll); medians without the flagged values "
          f"{T['med']['Temperature']:.2f} and {T['med']['Chlorophyll']:.2f}. NA, Cap and Median change only the flagged "
          f"cells. Remove deletes the whole observation, with its valid values: {T['n_after_remove']} of {T['n']} remain.")

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400;1,600&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
.wrap {{ padding:14px 18px 12px; }}
.row {{ display:flex; gap:24px; }}
.card {{ width:{PW}px; }}
.t {{ font-weight:700; font-size:15px; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; }}
.n {{ font-size:12.5px; line-height:1.35; margin-top:6px; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 22px; margin-top:12px; font-size:13px; align-items:center; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.sec {{ margin-top:16px; padding-top:10px; border-top:1px solid #e3e8ec; }}
.sec .t {{ margin-bottom:8px; }}
.sec .t span {{ font-weight:400; color:{MUTED}; font-size:12.5px; }}
</style></head><body><div class="wrap">
<div class="row">{cards}</div>
<div class="legend">
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.2" fill="{KEPT}"/></svg>Kept value</div>
<div><svg width="18" height="18"><circle cx="9" cy="9" r="4" fill="{FLAG}"/><circle cx="9" cy="9" r="7.2" fill="none" stroke="{FLAG}" stroke-width="1.3"/></svg>Flagged</div>
<div><svg width="30" height="14"><rect x="1" y="1" width="28" height="12" fill="{LIM}" fill-opacity="0.12"/><path d="M1,1 V13 M29,1 V13" stroke="{LIM}" stroke-width="1.4" stroke-dasharray="3 2"/></svg>Limits (shaded: accepted range)</div>
<div><svg width="26" height="16"><rect x="1" y="1" width="24" height="14" rx="3" fill="{LIM}" fill-opacity="0.12"/></svg>Treated value</div>
</div>
<div class="sec"><div class="t">(d) Treatment of the selected flags
<span>&nbsp;first 6 of 40 observations; detection changes nothing, each action writes a new Datalist.</span></div>
{tb_}<div class="n" style="margin-top:8px">{NOTE_D}</div></div>
</div></body></html>"""

out_html = os.path.join(HERE, "_outliers.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "outlier-concepts.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},1000", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box_ = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box_[3] + 24)))
im.save(png)
print(png, im.size)
