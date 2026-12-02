"""k-means concepts (images/kmeans-iterations-k.png).
The iterations and the k diagnostics are computed by fig_kmeans_data.R as in the iMESc app (stats::kmeans,
factoextra::fviz_nbclust): run it first, then this script with the JSON it writes.
Usage: python fig_kmeans.py <km.json>. Inline SVG rendered by headless Chrome at 2x."""
import os, sys, json, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
D = json.load(open(sys.argv[1], encoding="utf-8"))

INK, MUTED, GRID = "#1f2a33", "#5f6b75", "#e3e8ec"
PAL = ["#0B88A8", "#8E5EA2", "#D9822B"]
W = 990
X = D["X"]
S = D["steps"]


def scaler(pts, w, h, pad=14):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = min((w - 2 * pad) / (x1 - x0), (h - 2 * pad) / (y1 - y0))
    ox = pad + ((w - 2 * pad) - k * (x1 - x0)) / 2
    oy = pad + ((h - 2 * pad) - k * (y1 - y0)) / 2
    return lambda p: (ox + k * (p[0] - x0), h - (oy + k * (p[1] - y0)))


def frame(w, h, inner, defs=""):
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs><rect x="0.5" y="0.5" width="{w - 1}" '
            f'height="{h - 1}" rx="8" fill="#f6f8f9" stroke="#d5dde3"/>{inner}</svg>')


ARROW = (f'<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>')
WC, HC = 298, 220
f = scaler(X, WC, HC, pad=20)


def centre(p, c):
    x, y = f(p)
    return (f'<path d="M{x:.1f},{y - 10:.1f} L{x + 10:.1f},{y:.1f} L{x:.1f},{y + 10:.1f} L{x - 10:.1f},{y:.1f} z" fill="{c}" '
            f'stroke="{INK}" stroke-width="2"/>')


def state(cluster, centres, prev=None):
    out = "".join(f'<circle cx="{f(p)[0]:.1f}" cy="{f(p)[1]:.1f}" r="4.2" fill="{PAL[cluster[i] - 1]}" stroke="white" '
                  f'stroke-width="0.8"/>' for i, p in enumerate(X))
    if prev is not None:
        for a, b in zip(prev, centres):
            (x1, y1), (x2, y2) = f(a), f(b)
            if abs(x1 - x2) + abs(y1 - y2) > 4:
                out += (f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{INK}" stroke-width="1.8" '
                        f'stroke-dasharray="4 2" marker-end="url(#ar)"/>')
    out += "".join(centre(c, PAL[j]) for j, c in enumerate(centres))
    return out


# first state equal to the final one (the next kmeans runs only confirm the convergence)
conv = next(i for i, st in enumerate(S) if st["centers"] == S[-1]["centers"])
last = S[conv]
cards = [("Start", state(S[0]["cluster"], S[0]["centers"]),
          "k = 3 centres (&#9670;) drawn at random among the observations, here two in the same group. Each observation joins its nearest centre."),
         ("Iteration 1", state(S[0]["cluster"], S[1]["centers"], S[0]["centers"]),
          "Each centre moves to the mean of its observations (arrows); then the observations are reassigned to the nearest centre."),
         (f"Converged (iteration {conv})", state(last["cluster"], last["centers"], S[1]["centers"]),
          "Repeat until no observation changes group. Each run can end in a different solution: nstart runs several starts and keeps the lowest WSS.")]
cards_html = "".join(f'<div class="mc"><div class="mt">{t}</div>{frame(WC, HC, s, ARROW)}<div class="n">{n}</div></div>'
                     for t, s, n in cards)


# ---- (b) elbow and silhouette
def chart(ks, vals, best, ylab, note, w=461, h=210, ticks=None):
    L, R, T, B = 52, 16, 16, 38
    x0, x1 = 1, max(D["k"])
    y1 = max(vals) * 1.08
    px = lambda k: L + (w - L - R) * (k - x0) / (x1 - x0)
    py = lambda v: h - B - (h - T - B) * v / y1
    s = ""
    for v in ticks:
        s += (f'<path d="M{L},{py(v):.1f} H{w - R}" stroke="{GRID}"/><text x="{L - 6}" y="{py(v) + 4:.1f}" font-size="11" '
              f'text-anchor="end" fill="{MUTED}">{v:g}</text>')
    for k in range(x0, x1 + 1):
        s += f'<text x="{px(k):.1f}" y="{h - B + 16}" font-size="11" text-anchor="middle" fill="{MUTED}">{k}</text>'
    s += "<path d=\"M" + " L".join(f"{px(k):.1f},{py(v):.1f}" for k, v in zip(ks, vals)) + f'" fill="none" stroke="{INK}" stroke-width="2"/>'
    s += "".join(f'<circle cx="{px(k):.1f}" cy="{py(v):.1f}" r="3.5" fill="{INK}"/>' for k, v in zip(ks, vals))
    bv = vals[ks.index(best)]
    s += (f'<path d="M{px(best):.1f},{T} V{h - B}" stroke="#c0392b" stroke-width="1.5" stroke-dasharray="4 3"/>'
          f'<circle cx="{px(best):.1f}" cy="{py(bv):.1f}" r="6" fill="#c0392b"/>'
          f'<text x="{px(best) + 9:.1f}" y="{py(bv) - 8:.1f}" font-size="12.5" fill="#c0392b">{note}</text>'
          f'<text x="{(L + w - R) / 2:.1f}" y="{h - 6}" font-size="12" text-anchor="middle" fill="{MUTED}">number of clusters k</text>'
          f'<text x="14" y="{(T + h - B) / 2:.1f}" font-size="12" text-anchor="middle" fill="{MUTED}" '
          f'transform="rotate(-90 14 {(T + h - B) / 2:.1f})">{ylab}</text>')
    return frame(w, h, s)


wk = [int(k) for k in D["k"]]
sk = [int(k) for k in D["sil_k"]]
best_sil = sk[D["sil"].index(max(D["sil"]))]
elbow = chart(wk, D["wss"], 3, "WSS", "elbow: k = 3", ticks=[0, 100, 200, 300])
silh = chart(sk, D["sil"], best_sil, "average silhouette", f"maximum: k = {best_sil}", ticks=[0, 0.2, 0.4, 0.6, 0.8])

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.wrap {{ padding:14px 18px 12px; }}
.row {{ display:flex; gap:24px; margin-bottom:16px; }}
.t {{ font-weight:700; font-size:15px; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; }}
.mc {{ width:{WC}px; }}
.mt {{ font-weight:600; font-size:13px; margin-bottom:5px; }}
.n {{ font-size:12.5px; line-height:1.35; margin-top:5px; }}
</style></head><body><div class="wrap">
<div class="t">(a) The k-means iterations (Lloyd)</div>
<div class="p">60 observations in 3 groups, k = 3; colour = cluster of each observation, &#9670; = cluster centre</div>
<div class="row">{cards_html}</div>
<div class="t">(b) Choosing k (2. Optimal number of clusters)</div>
<div class="p">the same data clustered with k = 1 to 8</div>
<div class="row" style="margin-bottom:6px"><div>{elbow}<div class="n">Elbow: the within-cluster sum of squares (WSS) always falls as k grows; look for the bend after which an extra cluster gains little.</div></div>
<div>{silh}<div class="n">Silhouette: how much closer each observation is to its own cluster than to the next one (-1 to 1); the average peaks at the best separated partition.</div></div></div>
<div class="n" style="margin-top:6px">Here both point to k = 3. With real data they often disagree: treat them as candidates, together with the Gap statistic and the meaning of the groups.</div>
</div></body></html>"""

out_html = os.path.join(HERE, "_kmeans.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "kmeans-iterations-k.png")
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
