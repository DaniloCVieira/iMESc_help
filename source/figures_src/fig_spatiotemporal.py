"""Spatio-temporal Features: which observations are the neighbours (images/spatiotemporal-neighbours.png).
The neighbour sets come from fig_spatiotemporal_data.R, which evaluates the app's own neighbor_index (Options >
Spatio-temporal Features) on 12 synthetic sites sampled at two dates: (a) Spatial context with Same time unchecked,
(b) Spatial context with Same time checked, (c) Space-time lag, Observed time levels, lag 1; k = 4 in all panels.
Neighbours are other locations, except in the Space-time lag, which keeps the site's own earlier record.
Inline SVG rendered by headless Chrome at 2x."""
import os, subprocess, pathlib, json, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
APP = os.path.join(HERE, "..", "..", "..", "outubro", "iMESc")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
RSCRIPT = r"C:/Program Files/R/R-4.6.1/bin/Rscript.exe"

INK, MUTED, GREY, USED, FOCAL, PAST = "#1f2a33", "#5f6b75", "#d3dbe1", "#0B88A8", "#1f2a33", "#0B88A8"
PW, PH = 300, 250
W = 990
R = 11

js = os.path.join(tempfile.gettempdir(), "st_nb.json")
subprocess.run([RSCRIPT, os.path.join(HERE, "fig_spatiotemporal_data.R"),
                os.path.join(APP, "inst", "R", "module00_preprocess.R"), js], check=True)
D = json.load(open(js))
XY = D["xy"]
F = D["focal"]          # 1-based site index
K = D["k"]


def P(site):
    x, y = XY[site - 1]
    return 20 + x * 26.0, PH - 16 - y * 31.0


def half(cx, cy, side, fill, stroke="white"):
    sweep = 0 if side == "L" else 1
    return (f'<path d="M{cx:.1f},{cy - R:.1f} A{R},{R} 0 0 {sweep} {cx:.1f},{cy + R:.1f} Z" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1"/>')


def glyph(site, used):
    """used: set of time levels (1 = t-1, left half; 2 = t, right half) used as neighbours"""
    cx, cy = P(site)
    lf = USED if 1 in used else GREY
    rf = USED if 2 in used else GREY
    if site == F:
        rf = FOCAL
    s = half(cx, cy, "L", lf) + half(cx, cy, "R", rf)
    s += f'<line x1="{cx:.1f}" y1="{cy - R:.1f}" x2="{cx:.1f}" y2="{cy + R:.1f}" stroke="white" stroke-width="1.4"/>'
    if site == F:
        s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R + 3.2}" fill="none" stroke="{INK}" stroke-width="1.6"/>'
    return s


def panel(pairs, n, note=None):
    used = {}
    for s, t in pairs:
        used.setdefault(s, set()).add(t)
    fx, fy = P(F)
    inner = ""
    for s in used:
        if s == F:
            continue
        x, y = P(s)
        inner += (f'<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{USED}" stroke-width="1.6" '
                  f'stroke-dasharray="5 3" stroke-opacity="0.85"/>')
    for s in range(1, len(XY) + 1):
        inner += glyph(s, used.get(s, set()))
    if note:
        inner += (f'<text x="{fx + 16:.1f}" y="{fy - 16:.1f}" font-size="11" font-weight="600" fill="{INK}" '
                  f'stroke="#f6f8f9" stroke-width="4" stroke-linejoin="round" paint-order="stroke">{note}</text>')
    return (f'<svg width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}"><defs><clipPath id="cp{n}">'
            f'<rect width="{PW}" height="{PH}" rx="8"/></clipPath></defs>'
            f'<g clip-path="url(#cp{n})"><rect width="{PW}" height="{PH}" fill="#f6f8f9"/>{inner}</g>'
            f'<rect x="0.5" y="0.5" width="{PW - 1}" height="{PH - 1}" rx="8" fill="none" stroke="#d5dde3"/></svg>')


na = len({s for s, _ in D["a"]})
PANELS = [
    ("(a) Spatial context", f"Same time unchecked; k = {K}", panel(D["a"], 1),
     f"The {K} nearest observations at other locations, from any date: here both dates of the {na} nearest sites. "
     "With more dates, past and future dates are mixed. The site's own records are never neighbours."),
    ("(b) Spatial context", f"Same time checked; k = {K}", panel(D["b"], 2),
     f"Only observations with the same value of the temporal column: the {K} nearest sites at t."),
    ("(c) Space-time lag", f"lag 1 (Observed time levels); k = {K}", panel(D["c"], 3, "own site at t−1"),
     f"The {K} nearest observations at the previous time level, including the site's own record at t−1: "
     "past values only, the choice for forecasting."),
]
cards = "".join(f'<div class="card"><div class="t">{t}</div><div class="p">{p}</div>{s}<div class="n">{n}</div></div>'
                for t, p, s, n in PANELS)


def leg_glyph(lf, rf, ring=False):
    c, r = 11, 7.5
    s = (f'<svg width="24" height="22" viewBox="0 0 24 22">'
         f'<path d="M{c},{c - r} A{r},{r} 0 0 0 {c},{c + r} Z" fill="{lf}"/>'
         f'<path d="M{c},{c - r} A{r},{r} 0 0 1 {c},{c + r} Z" fill="{rf}"/>'
         f'<line x1="{c}" y1="{c - r}" x2="{c}" y2="{c + r}" stroke="white" stroke-width="1.2"/>')
    if ring:
        s += f'<circle cx="{c}" cy="{c}" r="{r + 2.6}" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    return s + "</svg>"


html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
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
.foot {{ margin-top:6px; font-size:12.5px; color:{MUTED}; }}
</style></head><body><div class="wrap">
<div class="row">{cards}</div>
<div class="legend">
<div>{leg_glyph(GREY, GREY)}One site sampled at two dates: left half t−1, right half t</div>
<div>{leg_glyph(GREY, FOCAL, True)}Observation that receives the feature (site at t)</div>
<div>{leg_glyph(USED, GREY)}Value used as neighbour</div>
</div>
<div class="foot">With <b>radius</b> instead of k, all the observations within the distance are used. Distances are Euclidean, in the units of the coordinates (degrees for longitude/latitude).</div>
</div></body></html>"""

out_html = os.path.join(HERE, "_st.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "spatiotemporal-neighbours.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},700", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box_ = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box_[3] + 24)))
im.save(png)
print(png, im.size)
