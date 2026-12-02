"""SMOTE concept figure (images/smote-concept.png).
Follows imesc_smote / smote_extended in inst/www/funs_smote.R with the default settings of the SMOTE window
(Options > SMOTE): Classic SMOTE, Strategy = Balance to largest group, k = 5, p = 2, Scale variables internally.
Neighbours are searched among the observations of the same class on the standardized variables; each seed receives
floor(need / n) new rows (the remainder to random seeds); x_new = x_i + u (x_nn - x_i), u ~ U(0, 1). The larger class
is not reduced. SMOTE writes a new Datalist; it is not applied inside the resamples, so the help asks to partition first
and run SMOTE on the training rows only. Synthetic points; inline SVG rendered by headless Chrome at 2x."""
import os, subprocess, pathlib, random, math

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

TRAIN, TEST, INK, MUTED, EDGE = "#0B88A8", "#FF8A2A", "#1f2a33", "#5f6b75", "#aab7c0"
CLA, CLB = "#97a6b2", "#8a3fa8"       # class A (common), class B (rare): not the train/test colours
PW, PH = 300, 250
W = 990
K = 5
N_A, N_B = 40, 8
rng = random.Random(5)

# ---- synthetic training data: 2 variables, class A common, class B rare -------------------------------------
def cloud(n, cx, cy, sx, sy):
    out = []
    while len(out) < n:
        x, y = rng.gauss(cx, sx), rng.gauss(cy, sy)
        if 34 < x < PW - 14 and 14 < y < PH - 34 and not (x < 190 and y < 56) and all((x - a) ** 2 + (y - b) ** 2 > 12 ** 2 for a, b in out):
            out.append((x, y))
    return out


A = cloud(N_A, 118, 150, 46, 36)
B = []
while len(B) < N_B:                                  # rare class, away from (but near) the common one
    x, y = rng.gauss(214, 30), rng.gauss(82, 24)
    if 34 < x < PW - 18 and 18 < y < PH - 34 and not (x < 190 and y < 56) and all((x - a) ** 2 + (y - b) ** 2 > 22 ** 2 for a, b in B + A):
        B.append((x, y))

# ---- SMOTE as in smote_extended: scale with all rows, kNN within class B, balance to largest class ------------
allp = A + B
mu = [sum(p[j] for p in allp) / len(allp) for j in (0, 1)]
sd = [math.sqrt(sum((p[j] - mu[j]) ** 2 for p in allp) / (len(allp) - 1)) for j in (0, 1)]
Bs = [((x - mu[0]) / sd[0], (y - mu[1]) / sd[1]) for x, y in B]


def knn(i):
    d = sorted(((Bs[i][0] - q[0]) ** 2 + (Bs[i][1] - q[1]) ** 2, j) for j, q in enumerate(Bs) if j != i)
    return [j for _, j in d[:min(K, len(Bs) - 1)]]


NN = [knn(i) for i in range(N_B)]
need = N_A - N_B
per_seed = [need // N_B] * N_B
for j in rng.sample(range(N_B), need - sum(per_seed)):
    per_seed[j] += 1
SYN = []
for i in range(N_B):
    for _ in range(per_seed[i]):
        j = rng.choice(NN[i])
        u = rng.random()
        SYN.append((B[i][0] + u * (B[j][0] - B[i][0]), B[i][1] + u * (B[j][1] - B[i][1])))


# ---- drawing helpers --------------------------------------------------------------------------------------------
def dot(x, y, col, r=4.2, op=1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="{op}" stroke="white" stroke-width="0.9"/>'


def ring(x, y, r=3.9, w=1.7):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="white" stroke="{CLB}" stroke-width="{w}"/>'


def label(x, y, txt, anchor="start", col=INK, size=13, italic=True):
    st = "italic" if italic else "normal"
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-style="{st}" font-weight="600" '
            f'stroke="#f6f8f9" stroke-width="4" stroke-linejoin="round" paint-order="stroke" fill="{col}">{txt}</text>')


AXES = (f'<path d="M14,{PH - 14} H70 M14,{PH - 14} V{PH - 70}" stroke="{MUTED}" stroke-width="1.2" fill="none" '
        f'marker-end="url(#ar)"/>'
        f'<text x="30" y="{PH - 19}" font-size="10.5" fill="{MUTED}">Variable 1</text>'
        f'<text transform="translate(26,{PH - 30}) rotate(-90)" font-size="10.5" fill="{MUTED}">Variable 2</text>')


def frame(inner, n):
    return (f'<svg width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}"><defs>'
            f'<marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L8,4 L0,8 z" fill="{MUTED}"/></marker>'
            f'<clipPath id="cp{n}"><rect width="{PW}" height="{PH}" rx="8"/></clipPath></defs>'
            f'<g clip-path="url(#cp{n})"><rect width="{PW}" height="{PH}" fill="#f6f8f9"/>{inner}</g>'
            f'<rect x="0.5" y="0.5" width="{PW - 1}" height="{PH - 1}" rx="8" fill="none" stroke="#d5dde3"/></svg>')


def tally(nb_orig, nb_syn):
    """class sizes in the upper-left corner of a panel"""
    y0 = 20
    w = 62 if not nb_syn else 112
    out = f'<rect x="7" y="6" width="{w}" height="38" rx="5" fill="#f6f8f9" fill-opacity="0.92"/>'
    rows = [(CLA, f"A: {N_A}"), (CLB, f"B: {nb_orig}" + (f" + {nb_syn} = {nb_orig + nb_syn}" if nb_syn else ""))]
    for k, (c, t) in enumerate(rows):
        y = y0 + 17 * k
        out += f'<circle cx="16" cy="{y - 4}" r="4.2" fill="{c}"/>' + \
               f'<text x="26" y="{y}" font-size="12" font-weight="600" fill="{INK}">{t}</text>'
    return out


# (a) imbalanced training data
svg_a = frame(AXES + "".join(dot(x, y, CLA) for x, y in A) + "".join(dot(x, y, CLB) for x, y in B) + tally(N_B, 0), 1)

# (b) zoom on class B: one seed, its k = 5 nearest neighbours of class B, one synthetic row
bx0, bx1 = min(p[0] for p in B), max(p[0] for p in B)
by0, by1 = min(p[1] for p in B), max(p[1] for p in B)
Z = min((PW - 80) / (bx1 - bx0), (PH - 110) / (by1 - by0))
ox_, oy_ = 46 - Z * bx0, 62 - Z * by0


def T(p):
    return (ox_ + Z * p[0], oy_ + Z * p[1])


Bz = [T(p) for p in B]
cbx = sum(p[0] for p in Bz) / N_B
cby = sum(p[1] for p in Bz) / N_B
seed = min(range(N_B), key=lambda i: (Bz[i][0] - cbx) ** 2 + (Bz[i][1] - cby) ** 2)
nn_pick = max(NN[seed], key=lambda j: (Bz[j][0] - Bz[seed][0]) ** 2 + (Bz[j][1] - Bz[seed][1]) ** 2)
U = 0.45
sx, sy = Bz[seed]
nx, ny = Bz[nn_pick]
new = (sx + U * (nx - sx), sy + U * (ny - sy))
inner_b = AXES                       # class A is not used to create class B rows
inner_b += "".join(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{Bz[j][0]:.1f}" y2="{Bz[j][1]:.1f}" stroke="{CLB}" '
                   f'stroke-opacity="0.8" stroke-width="1.4" stroke-dasharray="5 4"/>' for j in NN[seed] if j != nn_pick)
inner_b += f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{CLB}" stroke-width="2.6"/>'
inner_b += "".join(dot(x, y, CLB, r=5, op=1 if (i in NN[seed] or i == seed) else 0.35) for i, (x, y) in enumerate(Bz))
inner_b += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="9.5" fill="none" stroke="{INK}" stroke-width="1.6"/>'
inner_b += f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="9.5" fill="none" stroke="{INK}" stroke-width="1.3" stroke-dasharray="3 2"/>'
inner_b += ring(*new, r=5.5, w=2.4)

# label placement: among 16 directions, keep the position farthest from points, segments and earlier labels
obst = Bz + [new]
for j in NN[seed]:
    for t in (0.25, 0.5, 0.75):
        obst.append((sx + t * (Bz[j][0] - sx), sy + t * (Bz[j][1] - sy)))
placed = []
for (px, py), txt in (((sx, sy), "x<tspan font-size='10.5' dy='3'>i</tspan>"),
                      ((nx, ny), "x<tspan font-size='10.5' dy='3'>nn</tspan>"),
                      (new, "x<tspan font-size='10.5' dy='3'>new</tspan>")):
    best = None
    for a in range(16):
        ang = 2 * math.pi * a / 16
        cx, cy = px + 21 * math.cos(ang), py + 19 * math.sin(ang)
        if not (20 < cx < PW - 20 and 50 < cy < PH - 30):
            continue
        sc = min([math.hypot(cx - q[0], cy - q[1]) for q in obst if (q[0], q[1]) != (px, py)] +
                 [math.hypot(cx - q[0], cy - q[1]) * 0.6 for q in placed])
        if best is None or sc > best[0]:
            best = (sc, cx, cy)
    placed.append((best[1], best[2]))
    inner_b += label(best[1], best[2] + 4, txt, "middle", size=14)
inner_b += (f'<text x="12" y="20" font-size="11" fill="{MUTED}">'
            f'<tspan x="12">dashed: the other k − 1 neighbours</tspan>'
            f'<tspan x="12" dy="14">faded B: not among the k nearest</tspan></text>')
svg_b = frame(inner_b, 2)

# (c) after SMOTE: class B balanced to the size of class A
svg_c = frame(AXES + "".join(dot(x, y, CLA) for x, y in A) + "".join(ring(x, y) for x, y in SYN)
              + "".join(dot(x, y, CLB) for x, y in B) + tally(N_B, len(SYN)), 3)

FORMULA = ('<div class="f"><i>x</i><sub>new</sub> = <i>x</i><sub>i</sub> + <i>u</i> · (<i>x</i><sub>nn</sub> − '
           '<i>x</i><sub>i</sub>),&nbsp;&nbsp;<i>u</i> ~ U(0, 1)</div>')
PANELS = [
    ("(a) Imbalanced training data", f"two classes, {N_A} and {N_B} observations", svg_a,
     "Class B is rare: a model learns mostly from class A and predicts B poorly."),
    ("(b) One synthetic row", f"Classic SMOTE, k = {K}; zoom on class B", svg_b,
     FORMULA + "A neighbour <i>x</i><sub>nn</sub> is drawn among the k nearest of the same class, and the new row "
               "is placed at a random fraction <i>u</i> of the segment."),
    ("(c) After SMOTE", "Strategy: Balance to largest group", svg_c,
     f"Each class B observation seeds {need // N_B} new rows, until B has the size of A. "
     "Class A is not reduced."),
]
cards = "".join(f'<div class="card"><div class="t">{t}</div><div class="p">{p}</div>{s}<div class="n">{n}</div></div>'
                for t, p, s, n in PANELS)


# ---- workflow strip: SMOTE on the training rows only ----------------------------------------------------------
def box(x, y, w, h, txt, fill="white", stroke=EDGE, col=INK, bold=False, sub=None):
    t = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
         f'<text x="{x + w / 2}" y="{y + h / 2 + (-2 if sub else 4.5)}" text-anchor="middle" font-size="13" '
         f'font-weight="{700 if bold else 600}" fill="{col}">{txt}</text>')
    if sub:
        t += (f'<text x="{x + w / 2}" y="{y + h / 2 + 13}" text-anchor="middle" font-size="11" '
              f'fill="{col}" fill-opacity="0.9">{sub}</text>')
    return t


def arrow(x1, y1, x2, y2, dash=False):
    d = ' stroke-dasharray="4 3"' if dash else ""
    return (f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{MUTED}" stroke-width="1.4" fill="none"{d} '
            f'marker-end="url(#ar2)"/>')


SW, SH = 3 * PW + 48, 112
yT, yE, bh = 8, 66, 38
fl = (f'<svg width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}"><defs>'
      f'<marker id="ar2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
      f'<path d="M0,0 L8,4 L0,8 z" fill="{MUTED}"/></marker></defs>')
ym = (yT + yE + bh) / 2
fl += box(0, ym - bh / 2, 86, bh, "Datalist")
fl += arrow(88, ym, 112, ym)
fl += box(114, ym - bh / 2, 124, bh, "Data partition")
fl += f'<path d="M240,{ym} C256,{ym} 254,{yT + bh / 2} 272,{yT + bh / 2}" stroke="{MUTED}" stroke-width="1.4" fill="none" marker-end="url(#ar2)"/>'
fl += f'<path d="M240,{ym} C256,{ym} 254,{yE + bh / 2} 272,{yE + bh / 2}" stroke="{MUTED}" stroke-width="1.4" fill="none" marker-end="url(#ar2)"/>'
fl += box(274, yT, 128, bh, "Training rows", fill=TRAIN, stroke=TRAIN, col="white")
fl += arrow(404, yT + bh / 2, 428, yT + bh / 2)
fl += box(430, yT, 80, bh, "SMOTE", stroke=CLB, col=CLB, bold=True)
fl += arrow(512, yT + bh / 2, 536, yT + bh / 2)
fl += box(538, yT, 204, bh, "Training rows + synthetic rows", fill=TRAIN, stroke=CLB, col="white")
fl += arrow(744, yT + bh / 2, 768, yT + bh / 2)
fl += box(770, yT, 176, bh, "Train the model")
fl += box(274, yE, 468, bh, "Test rows: no synthetic rows, original class proportions", fill=TEST, stroke=TEST, col="white")
fl += arrow(744, yE + bh / 2, 768, yE + bh / 2)
fl += box(770, yE, 176, bh, "Evaluate the model")
fl += arrow(858, yT + bh + 1, 858, yE - 2)
fl += "</svg>"

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
.wrap {{ padding:14px 18px 12px; }}
.row {{ display:flex; gap:24px; }}
.card {{ width:{PW}px; }}
.t {{ font-weight:700; font-size:15px; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; }}
.n {{ font-size:12.5px; line-height:1.35; margin-top:6px; }}
.f {{ font-size:14px; margin:0 0 5px; padding:4px 8px; background:#f6f8f9; border:1px solid #d5dde3; border-radius:6px;
      text-align:center; white-space:nowrap; }}
.f sub {{ font-size:10px; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 22px; margin-top:12px; font-size:13px; align-items:center; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.sec {{ margin-top:16px; padding-top:10px; border-top:1px solid #e3e8ec; }}
.sec .t {{ margin-bottom:8px; }}
.sec .t span {{ font-weight:400; color:{MUTED}; font-size:12.5px; }}
</style></head><body><div class="wrap">
<div class="row">{cards}</div>
<div class="legend">
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="{CLA}"/></svg>Class A (common)</div>
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="{CLB}"/></svg>Class B (rare)</div>
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.2" fill="white" stroke="{CLB}" stroke-width="1.8"/></svg>Synthetic row of class B</div>
</div>
<div class="sec"><div class="t">(d) Create synthetic rows from the training observations only
<span>&nbsp;SMOTE writes a new Datalist; it is not applied inside the resamples.</span></div>{fl}</div>
</div></body></html>"""

out_html = os.path.join(HERE, "_smote.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "smote-concept.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},900", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box_ = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box_[3] + 24)))
im.save(png)
print(png, im.size)
