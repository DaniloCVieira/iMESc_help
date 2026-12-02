"""Semivariogram and Moran's I concepts (images/variogram-concepts.png, images/moran-concepts.png).
Semivariances, model fits, Moran's I and the correlogram are computed by fig_spatial_autocorr_data.R with the
functions of the iMESc app (inst/www/funs_autocorr.R): run it first, then this script with the JSON it writes.
Usage: python fig_spatial_autocorr.py <sac.json> [app www folder]. Inline SVG rendered by headless Chrome at 2x."""
import os, sys, json, math, shutil, subprocess, pathlib
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
D = json.load(open(sys.argv[1], encoding="utf-8"))
APP_WWW = sys.argv[2] if len(sys.argv) > 2 else None

INK, MUTED, GRID, BG, EDGE = "#1f2a33", "#5f6b75", "#e3e8ec", "#f6f8f9", "#d5dde3"
TEAL, ORANGE, PURPLE, RED = "#0B88A8", "#D9822B", "#8E5EA2", "#c0392b"
W = 990

CSS = f"""@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.wrap {{ padding:14px 18px 12px; }}
.row {{ display:flex; gap:24px; margin-bottom:16px; }}
.t {{ font-weight:700; font-size:15px; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; }}
.n {{ font-size:12.5px; line-height:1.4; margin-top:5px; }}
.card {{ background:{BG}; border:1px solid {EDGE}; border-radius:8px; padding:10px 12px; font-size:12.5px; line-height:1.42; }}
.card b {{ color:{INK}; }}
.card div + div {{ margin-top:7px; }}
.mc .mt {{ font-weight:600; font-size:13.5px; margin-bottom:2px; }}
.mc .ms {{ font-size:12.5px; color:{MUTED}; margin-bottom:5px; }}
"""


def frame(w, h, inner):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" '
            f'fill="{BG}" stroke="{EDGE}"/>{inner}</svg>')


def axes(w, h, L, R, T, B, xmax, ymin, ymax, xt, yt, xlab, ylab, yfmt="{:g}"):
    px = lambda v: L + (w - L - R) * v / xmax
    py = lambda v: h - B - (h - T - B) * (v - ymin) / (ymax - ymin)
    s = ""
    for v in yt:
        s += (f'<path d="M{L},{py(v):.1f} H{w - R}" stroke="{GRID}"/><text x="{L - 6}" y="{py(v) + 4:.1f}" font-size="11" '
              f'text-anchor="end" fill="{MUTED}">{yfmt.format(v)}</text>')
    for v in xt:
        s += f'<text x="{px(v):.1f}" y="{h - B + 16}" font-size="11" text-anchor="middle" fill="{MUTED}">{v:g}</text>'
    s += f'<path d="M{L},{T} V{h - B} H{w - R}" fill="none" stroke="{MUTED}" stroke-width="1"/>'
    s += f'<text x="{(L + w - R) / 2:.1f}" y="{h - 8}" font-size="12" text-anchor="middle" fill="{MUTED}">{xlab}</text>'
    s += (f'<text x="15" y="{(T + h - B) / 2:.1f}" font-size="12" text-anchor="middle" fill="{MUTED}" '
          f'transform="rotate(-90 15 {(T + h - B) / 2:.1f})">{ylab}</text>')
    return s, px, py


def halo(x, y, text, size=12.5, colour=INK, anchor="start", weight=400, style="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{colour}" font-weight="{weight}" '
            f'font-style="{style}" stroke="{BG}" stroke-width="3.5" paint-order="stroke">{text}</text>')


def render(html, name, h=1000):
    out_html = os.path.join(HERE, f"_{name}.html")
    open(out_html, "w", encoding="utf-8").write(html)
    png = os.path.join(IMG, f"{name}.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={W},{h}", "--virtual-time-budget=6000", f"--screenshot={png}",
                    pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
    os.remove(out_html)
    im = Image.open(png).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    im = im.crop((0, 0, im.width, min(im.height, box[3] + 24)))
    im.save(png)
    if APP_WWW:
        shutil.copy(png, os.path.join(APP_WWW, f"{name}.png"))
    print(png, im.size)


# =====================================================================================================
# (1) semivariogram
V = D["vario"]
nug, ps, rg = V["nugget"], V["psill"], V["range"]
sill = nug + ps
WA, HA = 590, 340
L, R, T, B = 54, 18, 18, 42
xmax, ymax = 1.6, 0.8
ax, px, py = axes(WA, HA, L, R, T, B, xmax, 0, ymax, [0, 0.4, 0.8, 1.2, 1.6], [0, 0.2, 0.4, 0.6, 0.8],
                  "distance h (km)", "semivariance γ(h)", "{:.1f}")
inner = ""
# correlated / uncorrelated zones
inner += (f'<rect x="{L + 1}" y="{T}" width="{px(rg) - L - 1:.1f}" height="{HA - T - B}" fill="{TEAL}" fill-opacity="0.07"/>')
inner += ax
# sill and range lines
inner += f'<path d="M{L},{py(sill):.1f} H{WA - R}" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="6 4"/>'
inner += f'<path d="M{px(rg):.1f},{T} V{HA - B}" stroke="{PURPLE}" stroke-width="1.6" stroke-dasharray="6 4"/>'
# fitted model and empirical points
line = V["line"]
path = "M" + " L".join(f"{px(d):.1f},{py(g):.1f}" for d, g in zip(line["dist"], line["gamma"]) if d <= xmax)
inner += f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="2.2"/>'
inner += f'<path d="M{px(0):.1f},{py(0):.1f} L{px(0):.1f},{py(nug):.1f}" stroke="{INK}" stroke-width="2.2" stroke-dasharray="2 2"/>'
for d, g in zip(V["dist"], V["gamma"]):
    inner += f'<circle cx="{px(d):.1f}" cy="{py(g):.1f}" r="4.6" fill="{TEAL}" stroke="white" stroke-width="1"/>'
# nugget bracket (left of the y axis origin) and partial sill bracket (right side)
bx = px(0) + 10
inner += (f'<path d="M{bx + 5:.1f},{py(0):.1f} h-5 V{py(nug):.1f} h5" fill="none" stroke="{RED}" stroke-width="1.8"/>')
inner += halo(bx + 10, py(nug / 2) + 4, f"nugget = {nug:.2f}", 12.5, RED, weight=700)
bx2 = px(1.385)
inner += (f'<path d="M{bx2 - 5:.1f},{py(nug):.1f} h5 V{py(sill):.1f} h-5" fill="none" stroke="{ORANGE}" stroke-width="1.8"/>'
          f'<path d="M{bx2 - 12:.1f},{py(nug):.1f} H{bx2 + 6:.1f}" stroke="{RED}" stroke-width="1" stroke-dasharray="3 3"/>')
inner += halo(bx2 - 9, py((nug + sill) / 2) + 4, f"partial sill = {ps:.2f}", 12.5, ORANGE, anchor="end", weight=700)
inner += halo(L + 8, py(sill) - 7, f"sill = nugget + partial sill = {sill:.2f}", 12.5, ORANGE, weight=700)
inner += halo(px(rg) + 6, T + 16, f"range = {rg:.2f} km", 12.5, PURPLE, weight=700)
inner += halo(L + 8, py(0.76), "pairs closer than the range:", 12, TEAL)
inner += halo(L + 8, py(0.76) + 15, "the closer, the more similar", 12, TEAL)
inner += halo(px(rg) + 6, py(0.24), "beyond the range: no", 12, MUTED)
inner += halo(px(rg) + 6, py(0.24) + 15, "spatial correlation", 12, MUTED)
svg_a = frame(WA, HA, inner)

# model shapes
SH, a = D["shapes"], D["a"]
WB, HB = 352, 340
Lb, Rb, Tb, Bb = 54, 14, 18, 42
axb, pxb, pyb = axes(WB, HB, Lb, Rb, Tb, Bb, 2, 0, 1.25, [0, 0.5, 1, 1.5, 2], [0, 0.25, 0.5, 0.75, 1, 1.25],
                     "distance h (in units of a)", "semivariance", "{:g}")
cols = {"Sph": TEAL, "Exp": ORANGE, "Gau": PURPLE}
names = {"Sph": "Spherical", "Exp": "Exponential", "Gau": "Gaussian"}
# x ticks are in km of the toy model (a = 0.5): relabel them as multiples of a
innerb = axb
for v, lab in [(0.5, "a"), (1, "2a"), (1.5, "3a"), (2, "4a")]:
    innerb = innerb.replace(f'text-anchor="middle" fill="{MUTED}">{v:g}</text>', f'text-anchor="middle" fill="{MUTED}">{lab}</text>')
s95 = 0.15 + 0.95
innerb += f'<path d="M{Lb},{pyb(1.15):.1f} H{WB - Rb}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="6 4"/>'
innerb += f'<path d="M{pxb(a):.1f},{Tb} V{HB - Bb}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3 3"/>'
for s in SH:
    p = "M" + " L".join(f"{pxb(d):.1f},{pyb(g):.1f}" for d, g in zip(s["dist"], s["gamma"]))
    innerb += f'<path d="{p}" fill="none" stroke="{cols[s["model"]]}" stroke-width="2.2"/>'
# practical range (95 % of the partial sill) of each model
for mod, xr in [("Sph", a), ("Gau", math.sqrt(3) * a), ("Exp", 3 * a)]:
    innerb += f'<circle cx="{pxb(xr):.1f}" cy="{pyb(s95):.1f}" r="4.5" fill="white" stroke="{cols[mod]}" stroke-width="2.2"/>'
innerb += halo(WB - Rb - 4, pyb(1.15) - 7, "sill", 12, INK, anchor="end")
ly = pyb(0.62)
for i, mod in enumerate(["Sph", "Exp", "Gau"]):
    y = ly + i * 17
    innerb += (f'<path d="M{pxb(1.06):.1f},{y - 4:.1f} h18" stroke="{cols[mod]}" stroke-width="2.4"/>'
               + halo(pxb(1.06) + 24, y, names[mod], 12, INK))
innerb += halo(pxb(1.06), ly + 3 * 17 + 4, "○ 95% of the sill", 12, MUTED)
svg_b = frame(WB, HB, innerb)

NOTES = f"""<div class="card" style="width:{W - 36 - 26}px">
<div><b style="color:{RED}">Nugget</b>: the semivariance at (almost) zero distance. Differences between observations taken at nearly
the same place: measurement error and variation at scales smaller than the sampling spacing.</div>
<div><b style="color:{ORANGE}">Sill</b>: the level where the curve flattens, about the variance of the data. The <b style="color:{ORANGE}">partial sill</b>
(sill − nugget) is the part of the variation that is spatially structured; a large nugget compared to the sill means a weak spatial structure.</div>
<div><b style="color:{PURPLE}">Range</b>: the distance at which the sill is reached. Observations closer than the range are correlated, and kriging uses
mainly the observations within it. A flat semivariogram (all nugget) means no spatial structure at the sampled scale.</div></div>"""

html1 = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="wrap">
<div class="row">
<div style="width:{WA}px"><div class="t">(a) Reading a semivariogram</div><div class="p">Meuse topsoil log(zinc), n = {V['n']}. Points: empirical semivariance per lag; line: spherical fit</div>{svg_a}</div>
<div style="width:{WB}px"><div class="t">(b) Model shapes</div><div class="p">same nugget, partial sill and range parameter <i>a</i></div>{svg_b}
<div class="n">Spherical reaches the sill at <i>a</i>; Exponential and Gaussian approach it gradually (95% of the sill at about 3<i>a</i> and 1.7<i>a</i>): their <i>range</i> value is not the distance where the curve flattens.</div></div>
</div>
{NOTES}
</div></body></html>"""
render(html1, "variogram-concepts")

# =====================================================================================================
# (2) Moran's I patterns and correlogram
M = D["moran"]
nx = M["nx"]
allv = sorted(M["clustered"])
NQ = 6   # colour classes of equal size (sextiles of the values, the same in the three maps)
STOPS = [(0, (244, 241, 232)), (0.5, (111, 183, 201)), (1, (11, 63, 84))]


def colour(v):
    rank = sum(1 for a in allv if a < v) / len(allv)
    return colour_t(min(NQ - 1, int(rank * NQ)) / (NQ - 1))


def colour_t(t):
    for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return "#%02x%02x%02x" % tuple(round(c0[k] + f * (c1[k] - c0[k])) for k in range(3))
    return "#%02x%02x%02x" % STOPS[-1][1]


CELL = 18
WM = HM = nx * CELL + 2 * 12


def grid_svg(vals):
    s = ""
    for idx, v in enumerate(vals):
        i, j = idx % nx, idx // nx          # expand.grid: x varies fastest; y upwards
        x, y = 12 + i * CELL, 12 + (nx - 1 - j) * CELL
        s += f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="{colour(v)}" stroke="white" stroke-width="0.6"/>'
    return frame(WM, HM, s)


def fmt_p(p):
    return "p = 0.001" if p <= 0.0011 else f"p = {p:.2f}"


st = M["stats"]
cards = ""
for key, title, note in [("clustered", "Clustered", "Similar values close together: positive autocorrelation."),
                         ("random", "Random", "No spatial pattern: I close to its expectation E(I) = −1/(n−1)."),
                         ("dispersed", "Dispersed", "Neighbours tend to differ: negative autocorrelation.")]:
    s = st[key]
    cards += (f'<div class="mc" style="width:{WM}px"><div class="mt">{title}</div>'
              f'<div class="ms">Moran\'s I = {s["I"]:.2f} ({fmt_p(s["p"])})</div>{grid_svg(M[key])}<div class="n">{note}</div></div>')
legend = ""
for k in range(NQ):
    legend += f'<rect x="{10 + k * 26}" y="6" width="26" height="12" fill="{colour_t(k / (NQ - 1))}"/>'
legend_svg = (f'<svg width="190" height="40">{legend}<text x="10" y="33" font-size="11.5" fill="{MUTED}">low</text>'
              f'<text x="166" y="33" font-size="11.5" fill="{MUTED}" text-anchor="end">high</text></svg>')

# correlogram
C = D["correlogram"]
WC, HC = 590, 300
Lc, Rc, Tc, Bc = 54, 18, 16, 42
axc, pxc, pyc = axes(WC, HC, Lc, Rc, Tc, Bc, 52.5, -0.3, 0.8, [0, 10, 20, 30, 40, 50], [-0.2, 0, 0.2, 0.4, 0.6, 0.8],
                     "distance class (km, midpoint)", "Moran's I", "{:.1f}")
innerc = axc
innerc += f'<path d="M{Lc},{pyc(C["expected"]):.1f} H{WC - Rc}" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="5 4"/>'
pts = [(m, i, sg) for m, i, sg in zip(C["mid"], C["I"], C["significant"]) if i is not None]
innerc += '<path d="M' + " L".join(f"{pxc(m):.1f},{pyc(i):.1f}" for m, i, _ in pts) + f'" fill="none" stroke="{TEAL}" stroke-width="2"/>'
for m, i, sg in pts:
    innerc += (f'<circle cx="{pxc(m):.1f}" cy="{pyc(i):.1f}" r="5" fill="{TEAL if sg else "white"}" stroke="{TEAL}" stroke-width="2"/>')
innerc += halo(Lc + 8, pyc(C["expected"]) + 17, "E(I) = −1/(n−1)", 11.5, MUTED)
# annotations: positive at short distances, crossing zero, negative band
innerc += halo(pxc(C["mid"][0]) + 10, pyc(C["I"][0]) - 2, "neighbours: similar values (I &gt; 0)", 12, INK)
cross = C["mid"][3]
innerc += (f'<path d="M{pxc(cross):.1f},{pyc(0.02) - 8:.1f} V{pyc(0.36):.1f}" stroke="{INK}" stroke-width="1"/>')
innerc += halo(pxc(cross) + 4, pyc(0.42), "I reaches ~0 at about 16–21 km:", 12, INK)
innerc += halo(pxc(cross) + 4, pyc(0.42) + 15, "the approximate size of the patches", 12, INK)
innerc += halo(pxc(28), pyc(-0.23), "21–37 km: pairs tend to differ (I &lt; 0)", 12, INK)
svg_c = frame(WC, HC, innerc)

NOTES2 = f"""<div class="card" style="width:330px; box-sizing:border-box">
<div><b>Moran's I</b> compares each value with the values of its neighbours. Positive: neighbours are similar;
near E(I) ≈ 0: no pattern; negative: neighbours differ.</div>
<div><b>p-value</b>: how often random rearrangements of the same values give an I as far from E(I) as the observed one.</div>
<div><b>Correlogram</b>: Moran's I for successive distance classes. It shows up to which distance values remain similar;
filled points are significant classes.</div>
<div style="color:{MUTED}">Maps: one simulated field (225 cells, 5 km apart), 4 nearest neighbours, 999 permutations.
Correlogram: the clustered map, Holm-adjusted p-values.</div></div>"""

html2 = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="wrap">
<div class="t">(a) The same values in three spatial arrangements</div>
<div class="p" style="display:flex; justify-content:space-between; align-items:center">identical values and histogram; only their positions differ (colours: sextiles) {legend_svg}</div>
<div class="row">{cards}</div>
<div class="row" style="margin-bottom:6px">
<div style="width:{WC}px"><div class="t">(b) Moran correlogram of the clustered map</div><div class="p">filled points: significant distance classes</div>{svg_c}</div>
<div style="padding-top:44px">{NOTES2}</div>
</div>
</div></body></html>"""
render(html2, "moran-concepts", 1100)
