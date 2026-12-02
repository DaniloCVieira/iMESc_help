"""Hierarchical clustering concepts (images/hc-dendrogram-linkage.png).
The clustering is computed by fig_hc_data.R as in the iMESc app (factoextra::hcut, ward.D2): run it first,
then this script with the JSON it writes. Usage: python fig_hc.py <hc.json>.
Inline SVG rendered by headless Chrome at 2x."""
import os, sys, json, math, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
D = json.load(open(sys.argv[1], encoding="utf-8"))

INK, MUTED, GRID = "#1f2a33", "#5f6b75", "#e3e8ec"
PAL = ["#0B88A8", "#8E5EA2", "#D9822B", "#4d9221"]
W = 990
X, CL = D["X"], D["cluster"]


def scaler(pts, w, h, pad=14):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = min((w - 2 * pad) / (x1 - x0), (h - 2 * pad) / (y1 - y0))
    ox = pad + ((w - 2 * pad) - k * (x1 - x0)) / 2
    oy = pad + ((h - 2 * pad) - k * (y1 - y0)) / 2
    return lambda p: (ox + k * (p[0] - x0), h - (oy + k * (p[1] - y0)))


def frame(w, h, inner):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" '
            f'fill="#f6f8f9" stroke="#d5dde3"/>{inner}</svg>')


def dot(x, y, c, r=8, label=None):
    s = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="white" stroke-width="1"/>'
    if label is not None:
        s += f'<text x="{x:.1f}" y="{y + 3.6:.1f}" font-size="10" font-weight="600" fill="white" text-anchor="middle">{label}</text>'
    return s


# ---- (a1) the data, numbered and coloured by the cut
WA, HA = 300, 270
fA = scaler(X, WA, HA, pad=30)
inner = "".join(dot(*fA(p), PAL[CL[i] - 1], label=i + 1) for i, p in enumerate(X))
svg_pts = frame(WA, HA, inner)

# ---- (a2) dendrogram
WD, HD = 640, 270
L, R, T, B = 52, 16, 18, 34
n = len(X)
hmax = max(s["h"] for s in D["segs"]) * 1.06
px = lambda v: L + (WD - L - R) * (v - 0.5) / n
py = lambda h: HD - B - (HD - T - B) * h / hmax
inner = ""
for v in [0, 2, 4, 6, 8, 10]:
    if v <= hmax:
        inner += (f'<path d="M{L},{py(v):.1f} H{WD - R}" stroke="{GRID}"/><text x="{L - 6}" y="{py(v) + 4:.1f}" font-size="11" '
                  f'text-anchor="end" fill="{MUTED}">{v}</text>')
for s in D["segs"]:
    for x, h0, g in [(s["xa"], s["ha"], s["ga"]), (s["xb"], s["hb"], s["gb"])]:
        if g > 0 and s["ga"] == s["gb"]:
            inner += f'<path d="M{px(x):.1f},{py(h0):.1f} V{py(s["h"]):.1f}" stroke="{PAL[g - 1]}" stroke-width="2" fill="none"/>'
        elif g > 0:   # a group root joined above the cut: coloured up to the cut, then ink
            inner += (f'<path d="M{px(x):.1f},{py(h0):.1f} V{py(D["cut"]):.1f}" stroke="{PAL[g - 1]}" stroke-width="2" fill="none"/>'
                      f'<path d="M{px(x):.1f},{py(D["cut"]):.1f} V{py(s["h"]):.1f}" stroke="{INK}" stroke-width="2" fill="none"/>')
        else:
            inner += f'<path d="M{px(x):.1f},{py(h0):.1f} V{py(s["h"]):.1f}" stroke="{INK}" stroke-width="2" fill="none"/>'
    cbar = PAL[s["ga"] - 1] if s["ga"] > 0 and s["ga"] == s["gb"] else INK
    inner += f'<path d="M{px(s["xa"]):.1f},{py(s["h"]):.1f} H{px(s["xb"]):.1f}" stroke="{cbar}" stroke-width="2"/>'
for pos, i in enumerate(D["order"], 1):
    inner += (f'<text x="{px(pos):.1f}" y="{HD - B + 15}" font-size="11.5" font-weight="600" text-anchor="middle" '
              f'fill="{PAL[CL[i - 1] - 1]}">{i}</text>')
cy = py(D["cut"])
inner += (f'<path d="M{L},{cy:.1f} H{WD - R}" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="5 3"/>'
          f'<text x="{L + 8}" y="{cy - 6:.1f}" font-size="12.5" text-anchor="start" fill="#c0392b">cut: k = {D["k"]}</text>'
          f'<text x="14" y="{(T + HD - B) / 2:.1f}" font-size="12" text-anchor="middle" fill="{MUTED}" '
          f'transform="rotate(-90 14 {(T + HD - B) / 2:.1f})">height (merge distance)</text>')
top = max(D["segs"], key=lambda s: s["h"])
inner += (f'<text x="{px((top["xa"] + top["xb"]) / 2):.1f}" y="{py(top["h"]) - 6:.1f}" font-size="11.5" text-anchor="middle" '
          f'fill="{MUTED}">last merge: all observations in one group</text>')
svg_dend = frame(WD, HD, inner)

# ---- (b) linkage methods between groups 1 and 2
A, Bg = D["A"], D["B"]
sub = [X[i - 1] for i in A + Bg]
WC, HC = 225, 170
fC = scaler(sub, WC, HC, pad=22)


def groups_svg(r=6):
    return "".join(dot(*fC(X[i - 1]), PAL[CL[i - 1] - 1], r=r) for i in A + Bg)


def line(i, j, c=INK, w=1.8, dash=None, op=1):
    (x1, y1), (x2, y2) = fC(i), fC(j)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-opacity="{op}"{d}/>'


def cross(p, c):
    x, y = fC(p)
    return (f'<path d="M{x - 7:.1f},{y:.1f} H{x + 7:.1f} M{x:.1f},{y - 7:.1f} V{y + 7:.1f}" stroke="{c}" stroke-width="3"/>'
            f'<path d="M{x - 7:.1f},{y:.1f} H{x + 7:.1f} M{x:.1f},{y - 7:.1f} V{y + 7:.1f}" stroke="{INK}" stroke-width="1.2"/>')


ci, cj = D["closest"]
fi, fj = D["farthest"]
single = line(X[ci - 1], X[cj - 1], "#c0392b", 2.4) + groups_svg()
complete = line(X[fi - 1], X[fj - 1], "#c0392b", 2.4) + groups_svg()
average = "".join(line(X[i - 1], X[j - 1], "#c0392b", 1, op=0.35) for i in A for j in Bg) + groups_svg()
ward = ("".join(line(X[i - 1], D["cA"], MUTED, 1, "3 2") for i in A) + "".join(line(X[i - 1], D["cB"], MUTED, 1, "3 2") for i in Bg)
        + groups_svg() + cross(D["cA"], PAL[0]) + cross(D["cB"], PAL[1]))
cards = [("single", single, f"Closest pair (d = {D['dmin']:.1f}). Can chain groups into long strings."),
         ("complete", complete, f"Farthest pair (d = {D['dmax']:.1f}). Compact groups of similar diameter."),
         ("average", average, f"Mean of all pairs (d = {D['dmean']:.1f}). Between single and complete."),
         ("ward.D2", ward, "Merges the pair of groups that least increases the within-group variance (distances to the centroids, +). Compact groups of similar size.")]
cards_html = "".join(f'<div class="mc"><div class="mt">{t}</div>{frame(WC, HC, s)}<div class="n">{nn}</div></div>'
                     for t, s, nn in cards)

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&family=IBM+Plex+Mono:wght@600&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.wrap {{ padding:14px 18px 12px; }}
.row {{ display:flex; gap:14px; margin-bottom:16px; }}
.t {{ font-weight:700; font-size:15px; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; }}
.mc {{ width:{WC}px; }}
.mt {{ font-weight:600; font-size:13.5px; margin-bottom:5px; font-family:'IBM Plex Mono',Consolas,monospace; }}
.n {{ font-size:12.5px; line-height:1.35; margin-top:5px; }}
</style></head><body><div class="wrap">
<div class="t">(a) From the data to the dendrogram</div>
<div class="p">12 observations, Euclidean distance, ward.D2. Each observation starts as its own group; the two closest groups are merged, step by step, until one group remains.</div>
<div class="row">{svg_pts}{svg_dend}</div>
<div class="n" style="margin:-8px 0 16px 0">The height of each merge is the distance between the two groups joined, as defined by the method (b). Long vertical branches mean well separated groups; cutting the tree across them gives the k groups (colours).</div>
<div class="t">(b) Method (linkage): the distance between two groups</div>
<div class="p">the same two groups of (a); the method decides which groups are merged first, and so the shape of the tree</div>
<div class="row" style="margin-bottom:4px">{cards_html}</div>
</div></body></html>"""

out_html = os.path.join(HERE, "_hc.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "hc-dendrogram-linkage.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},1000", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box[3] + 24)))
im.save(png)
print(png, im.size)
