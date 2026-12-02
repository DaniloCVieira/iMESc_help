"""Spatial block CV compared with random CV (images/validation-spatial-schemes.png).
Blocks follow the Spatial Cross-Validation window (blockCV method): hexagonal or square blocks of a given size,
whole blocks assigned to folds (random selection), checkerboard = 2 folds of square blocks.
Synthetic points; the dashed circle is a hypothetical autocorrelation range. Inline SVG rendered by headless Chrome."""
import os, subprocess, pathlib, random, math

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

TRAIN, TEST, INK, MUTED, EDGE = "#0B88A8", "#FF8A2A", "#1f2a33", "#5f6b75", "#aab7c0"
PW, PH = 300, 250          # panel (map) size
RANGE = 34                 # autocorrelation range drawn as a circle
W = 990
rng = random.Random(11)

# synthetic stations: clustered points inside the panel
pts = []
centres = [(rng.uniform(30, PW - 30), rng.uniform(30, PH - 30)) for _ in range(9)]
while len(pts) < 130:
    cx, cy = rng.choice(centres)
    x, y = rng.gauss(cx, 34), rng.gauss(cy, 30)
    if 8 < x < PW - 8 and 8 < y < PH - 8:
        pts.append((x, y))
for _ in range(25):
    pts.append((rng.uniform(10, PW - 10), rng.uniform(10, PH - 10)))


def dot(x, y, test):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{TEST if test else TRAIN}" stroke="white" stroke-width="0.8"/>'


def range_circle(x, y):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{RANGE}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="none" stroke="{INK}" stroke-width="1.6"/>')


def frame(inner):
    return (f'<svg width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}"><defs><clipPath id="cp{id(inner)}">'
            f'<rect width="{PW}" height="{PH}" rx="8"/></clipPath></defs><g clip-path="url(#cp{id(inner)})">'
            f'<rect width="{PW}" height="{PH}" fill="#f6f8f9"/>{inner}</g>'
            f'<rect x="0.5" y="0.5" width="{PW - 1}" height="{PH - 1}" rx="8" fill="none" stroke="#d5dde3"/></svg>')


def pick_test_point(is_test, target=(PW * 0.5, PH * 0.5)):
    cands = [p for p in pts if is_test(p)]
    return min(cands, key=lambda p: (p[0] - target[0]) ** 2 + (p[1] - target[1]) ** 2)


# (a) random 5-fold CV, fold 1 tested
rand_test = set(rng.sample(range(len(pts)), len(pts) // 5))
pa = pick_test_point(lambda p: pts.index(p) in rand_test)
svg_a = frame("".join(dot(x, y, i in rand_test) for i, (x, y) in enumerate(pts)) + range_circle(*pa))

# (b) hexagonal blocks, 5 folds, random selection, fold 1 tested
R = 47
hw, vh = math.sqrt(3) * R, 1.5 * R
hexes = []
for row in range(-1, int(PH / vh) + 2):
    for col in range(-1, int(PW / hw) + 2):
        hexes.append((col * hw + (hw / 2 if row % 2 else 0), row * vh))


def nearest_hex(p):
    return min(range(len(hexes)), key=lambda k: (p[0] - hexes[k][0]) ** 2 + (p[1] - hexes[k][1]) ** 2)


owner = [nearest_hex(p) for p in pts]
used = sorted(set(owner))
folds = {}
order = used[:]
rng.shuffle(order)
for i, k in enumerate(order):
    folds[k] = i % 5 + 1
centre_hex = min(used, key=lambda k: (hexes[k][0] - PW / 2) ** 2 + (hexes[k][1] - PH / 2) ** 2)
if folds[centre_hex] != 1:          # make the central block a test block, keeping fold sizes
    swap = next(k for k in used if folds[k] == 1)
    folds[swap], folds[centre_hex] = folds[centre_hex], 1


def hex_path(cx, cy):
    return "M" + " L".join(f"{cx + R * math.cos(math.radians(60 * i - 30)):.1f},{cy + R * math.sin(math.radians(60 * i - 30)):.1f}"
                           for i in range(6)) + " Z"


inner_b, labels_b = "", ""
for k, (cx, cy) in enumerate(hexes):
    f = folds.get(k)
    fill = "rgba(255,138,42,0.20)" if f == 1 else ("rgba(11,136,168,0.07)" if f else "none")
    inner_b += f'<path d="{hex_path(cx, cy)}" fill="{fill}" stroke="{EDGE}" stroke-width="1"/>'
    if f and 14 < cx < PW - 14 and R * 0.52 + 6 < cy < PH + R * 0.3:
        labels_b += (f'<text x="{cx:.1f}" y="{cy - R * 0.52:.1f}" text-anchor="middle" font-size="11" stroke="white" '
                     f'stroke-width="3" paint-order="stroke" fill="{TEST if f == 1 else MUTED}" font-weight="700">{f}</text>')
inner_b += "".join(dot(x, y, folds[owner[i]] == 1) for i, (x, y) in enumerate(pts)) + labels_b
pb = pick_test_point(lambda p: owner[pts.index(p)] == centre_hex, hexes[centre_hex])
svg_b = frame(inner_b + range_circle(*pb))

# (c) checkerboard: square blocks, 2 folds, fold 1 tested
S = 72
inner_c = ""
for i in range(int(PW / S) + 1):
    for j in range(int(PH / S) + 1):
        test = (i + j) % 2 == 0
        inner_c += (f'<rect x="{i * S}" y="{j * S}" width="{S}" height="{S}" fill="{"rgba(255,138,42,0.20)" if test else "rgba(11,136,168,0.07)"}" '
                    f'stroke="{EDGE}" stroke-width="1"/>')
inner_c += "".join(dot(x, y, (int(x // S) + int(y // S)) % 2 == 0) for (x, y) in pts)
svg_c = frame(inner_c)

PANELS = [
    ("Random cross-validation", "5 folds, fold 1 tested",
     svg_a, "Test points have training neighbours inside the autocorrelation range: the model is tested on almost the same information it was trained on."),
    ("Spatial block CV", "hexagonal blocks, 5 folds, random selection",
     svg_b, "Whole blocks are tested (numbers: fold of each block). Near the centre of a test block, the range holds no training points; near its edges some remain, so blocks should be larger than the range."),
    ("Checkerboard", "square blocks, 2 folds",
     svg_c, "Square blocks alternate between the two folds, which are tested in turn."),
]

cards = "".join(f'<div class="card"><div class="t">{t}</div><div class="p">{p}</div>{s}<div class="n">{n}</div></div>'
                for t, p, s, n in PANELS)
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
.sw {{ width:22px; height:14px; border-radius:3px; border:1px solid {EDGE}; box-sizing:border-box; }}
</style></head><body><div class="wrap">
<div class="row">{cards}</div>
<div class="legend">
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="{TRAIN}"/></svg>Train point</div>
<div><svg width="12" height="12"><circle cx="6" cy="6" r="4.5" fill="{TEST}"/></svg>Test point</div>
<div><span class="sw" style="background:rgba(255,138,42,0.20)"></span>Test block</div>
<div><span class="sw" style="background:rgba(11,136,168,0.07)"></span>Training block</div>
<div><svg width="30" height="14"><path d="M2,7 H28" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/></svg>Autocorrelation range around a test point</div>
</div></div></body></html>"""

out_html = os.path.join(HERE, "_spatial.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "validation-spatial-schemes.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},800", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box[3] + 24)))
im.save(png)
print(png, im.size)
