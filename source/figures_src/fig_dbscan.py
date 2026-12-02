"""DBSCAN / HDBSCAN concepts (images/dbscan-concepts.png).
Clusters, core points and core distances are computed by fig_dbscan_data.R with the engine of the iMESc app
(inst/R/module09_dbscan.R): run it first, then this script with the JSON it writes.
Usage: python fig_dbscan.py <dbs.json>. Inline SVG rendered by headless Chrome at 2x."""
import os, sys, json, math, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
D = json.load(open(sys.argv[1], encoding="utf-8"))

INK, MUTED, NOISE = "#1f2a33", "#5f6b75", "#9aa7b0"
PAL = ["#0B88A8", "#8E5EA2", "#D9822B", "#4d9221"]
W = 990


def scaler(pts, w, h, pad=14):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = min((w - 2 * pad) / (x1 - x0), (h - 2 * pad) / (y1 - y0))
    ox = pad + ((w - 2 * pad) - k * (x1 - x0)) / 2
    oy = pad + ((h - 2 * pad) - k * (y1 - y0)) / 2
    return (lambda p: (ox + k * (p[0] - x0), h - (oy + k * (p[1] - y0)))), k


def noise_mark(x, y, s=4):
    return (f'<path d="M{x - s:.1f},{y - s:.1f} L{x + s:.1f},{y + s:.1f} M{x - s:.1f},{y + s:.1f} L{x + s:.1f},{y - s:.1f}" '
            f'stroke="{NOISE}" stroke-width="1.8"/>')


def points_svg(pts, cl, f, core=None, r=4.2):
    out = ""
    for i, p in enumerate(pts):
        x, y = f(p)
        c = cl[i]
        if c == 0:
            out += noise_mark(x, y)
        elif core is not None and not core[i]:
            out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="white" stroke="{PAL[c - 1]}" stroke-width="2"/>'
        else:
            out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{PAL[c - 1]}" stroke="white" stroke-width="0.8"/>'
    return out


def frame(w, h, inner):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" '
            f'fill="#f6f8f9" stroke="#d5dde3"/>{inner}</svg>')


# ---- (a) core, border and noise points
A, clA, coreA, eps = D["A"], D["clA"], D["coreA"], D["epsA"]
WA, HA = 470, 300
fA, kA = scaler(A, WA, HA, pad=34)
dist = lambda i, j: math.dist(A[i], A[j])
border = max(i for i in range(len(A)) if clA[i] > 0 and not coreA[i])
core = min((j for j in range(len(A)) if coreA[j] and clA[j] == clA[border]), key=lambda j: dist(border, j))
noise = min((j for j in range(len(A)) if clA[j] == 0), key=lambda j: math.dist(A[j], (5.6, 5.2)))   # the isolated point above the groups


def eps_circle(i, colour):
    x, y = fA(A[i])
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{eps * kA:.1f}" fill="{colour}" fill-opacity="0.08" stroke="{colour}" '
            f'stroke-width="1.5" stroke-dasharray="5 3"/>')


def callout(i, text, dx, dy, anchor="start"):
    x, y = fA(A[i])
    tx, ty = x + dx, y + dy
    return (f'<path d="M{x:.1f},{y:.1f} L{tx:.1f},{ty:.1f}" stroke="{INK}" stroke-width="1"/>'
            f'<text x="{tx + (4 if anchor == "start" else -4):.1f}" y="{ty + 4:.1f}" font-size="12.5" text-anchor="{anchor}" '
            f'fill="{INK}">{text}</text>')


n_core = sum(1 for j in range(len(A)) if dist(core, j) <= eps)
n_border = sum(1 for j in range(len(A)) if dist(border, j) <= eps)
inner_a = (eps_circle(core, PAL[clA[core] - 1]) + eps_circle(border, INK) + eps_circle(noise, NOISE)
           + points_svg(A, clA, fA, coreA))
cx, cy = fA(A[core])
ex, ey = -eps * kA * 0.7071, eps * kA * 0.7071
inner_a += (f'<path d="M{cx:.1f},{cy:.1f} l{ex:.1f},{ey:.1f}" stroke="{INK}" stroke-width="1.3"/>'
            f'<text x="{cx + ex / 2 - 6:.1f}" y="{cy + ey / 2 - 4:.1f}" font-size="12" text-anchor="end" font-style="italic">eps</text>')


for i, t, colour, below in [(core, "core", PAL[clA[core] - 1], True), (border, "border", INK, False), (noise, "noise", MUTED, True)]:
    x, y = fA(A[i])
    ly = y + eps * kA + 16 if below else y - eps * kA - 6
    inner_a += (f'<text x="{x:.1f}" y="{ly:.1f}" font-size="13" font-weight="700" text-anchor="middle" '
                f'fill="{colour}" stroke="#f6f8f9" stroke-width="3" paint-order="stroke">{t}</text>')
NOTE_A = (f"<b>core</b>: {n_core} points within eps (≥ minPts); <b>border</b>: {n_border} points, fewer than minPts, "
          f"but within eps of a core point; <b>noise</b>: neither. Core points within eps of each other form one cluster.")
svg_a = frame(WA, HA, inner_a)

# ---- (b) k-distance plot
kd, knee, eps_s = D["kd"], D["knee"], D["eps_small"]
if isinstance(knee, dict):
    knee = list(knee.values())
WB, HB = 440, 300
L, R, T, B = 52, 16, 16, 40
xmax, ymax = len(kd), max(kd) * 1.05
px = lambda i: L + (WB - L - R) * i / xmax
py = lambda v: HB - B - (HB - T - B) * v / ymax
path = "M" + " L".join(f"{px(i + 1):.1f},{py(v):.1f}" for i, v in enumerate(kd))
ticks = ""
for v in [0, 0.5, 1, 1.5, 2, 2.5, 3]:
    if v <= ymax:
        ticks += (f'<path d="M{L},{py(v):.1f} H{WB - R}" stroke="#e3e8ec"/><text x="{L - 6}" y="{py(v) + 4:.1f}" font-size="11" '
                  f'text-anchor="end" fill="{MUTED}">{v:g}</text>')
for i in [0, 25, 50, 75, 100, 125]:
    if i <= xmax:
        ticks += f'<text x="{px(i):.1f}" y="{HB - B + 16}" font-size="11" text-anchor="middle" fill="{MUTED}">{i}</text>'
kx, ky = px(knee[0]), py(knee[1])
inner_b = (ticks + f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="2"/>'
           f'<path d="M{L},{py(eps_s):.1f} H{WB - R}" stroke="{PAL[0]}" stroke-width="1.6" stroke-dasharray="4 3"/>'
           f'<text x="{L + 6}" y="{py(eps_s) - 5:.1f}" font-size="12" fill="{PAL[0]}">eps = {eps_s:g}: fits the dense group only</text>'
           f'<path d="M{L},{ky:.1f} H{WB - R}" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="4 3"/>'
           f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="5" fill="#c0392b"/>'
           f'<text x="{L + 6}" y="{ky - 6:.1f}" font-size="12" fill="#c0392b">knee: eps = {knee[1]:.2f}</text>'
           f'<text x="{(L + WB - R) / 2:.1f}" y="{HB - 8}" font-size="12" text-anchor="middle" fill="{MUTED}">points sorted by distance</text>'
           f'<text x="14" y="{(T + HB - B) / 2:.1f}" font-size="12" text-anchor="middle" fill="{MUTED}" '
           f'transform="rotate(-90 14 {(T + HB - B) / 2:.1f})">distance to the {D["mpB"] - 1}th neighbour</text>')
svg_b = frame(WB, HB, inner_b)

# ---- (c) one eps vs HDBSCAN on groups of different density
Bp = D["B"]
WC, HC = 298, 220
fC, _ = scaler(Bp, WC, HC, pad=16)


def summary(cl):
    k, nn = max(cl), sum(1 for c in cl if c == 0)
    return f"{k} cluster{'s' if k > 1 else ''}, {nn} noise points"


maps = [("DBSCAN, eps = %g" % eps_s, D["clB1"], "The sparse group breaks up and becomes mostly noise."),
        ("DBSCAN, eps = %.2f (knee)" % D["eps_knee"], D["clB3"], "Fits both groups here; with a smaller density gap the knee often joins groups."),
        ("HDBSCAN, min cluster size 12", D["clB2"], "No eps: clusters are kept where they are most stable across densities.")]
cards_c = "".join(f'<div class="mc"><div class="mt">{t} <span>({summary(cl)})</span></div>{frame(WC, HC, points_svg(Bp, cl, fC))}'
                  f'<div class="n">{n}</div></div>' for t, cl, n in maps)

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.wrap {{ padding:14px 18px 12px; }}
.row {{ display:flex; gap:24px; margin-bottom:18px; }}
.t {{ font-weight:700; font-size:15px; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; }}
.mc {{ width:{WC}px; }}
.mt {{ font-weight:600; font-size:13px; margin-bottom:5px; }}
.mt span {{ font-weight:400; color:{MUTED}; }}
.n {{ font-size:12.5px; line-height:1.35; margin-top:5px; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 22px; margin-top:4px; font-size:13px; align-items:center; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
</style></head><body><div class="wrap">
<div class="row">
<div style="width:{WA}px"><div class="t">(a) DBSCAN points</div><div class="p">minPts = {D['mpA']} (the point itself included); dashed circles: radius eps</div>{svg_a}<div class="n">{NOTE_A}</div></div>
<div><div class="t">(b) k-distance plot</div><div class="p">data of (c), minPts = {D['mpB']}: dense group (left), sparse group, noise (right)</div>{svg_b}</div>
</div>
<div class="t">(c) Groups of different densities</div><div class="p">a dense and a sparse group with scattered points; minPts = {D['mpB']}</div>
<div class="row" style="margin-bottom:8px">{cards_c}</div>
<div class="legend">
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="{PAL[0]}"/></svg>core point (colour = cluster)</div>
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4" fill="white" stroke="{PAL[0]}" stroke-width="2"/></svg>border point</div>
<div><svg width="12" height="12">{noise_mark(6, 6)}</svg>noise</div>
</div></div></body></html>"""

out_html = os.path.join(HERE, "_dbscan.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "dbscan-concepts.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},1000", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box[3] + 24)))
im.save(png)
print(png, im.size, "core", core, "border", border, "noise", noise)
