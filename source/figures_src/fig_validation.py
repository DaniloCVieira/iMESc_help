"""Temporal validation schemes (images/validation-temporal-schemes.png).
Checked against inst/www/funs_spatiotemporal_validation.R (make_time_block_prequential) and the Preview of
inst/R/module08_SL.R: origins run from initial_train_blocks to B - horizon - gap by step; expanding trains on
blocks 1..origin, rolling on the last rolling_train_blocks; test = origin+gap+1 .. origin+gap+horizon.
Train/test colours are those of the app Preview. HTML/CSS grid rendered by headless Chrome at 2x."""
import os, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

TRAIN, TEST, GAP, INK, MUTED = "#0B88A8", "#FF8A2A", "#9aa7b0", "#1f2a33", "#5f6b75"
B = 8          # temporal blocks
W = 960


def prequential(initial, horizon, gap=0, step=1, rolling=None):
    rows = []
    for origin in range(initial, B - horizon - gap + 1, step):
        r = ["u"] * B
        start = 1 if rolling is None else origin - rolling + 1
        for b in range(start, origin + 1):
            r[b - 1] = "t"
        for b in range(origin + 1, origin + gap + 1):
            r[b - 1] = "g"
        for b in range(origin + gap + 1, origin + gap + horizon + 1):
            r[b - 1] = "x"
        rows.append((r, origin))
    n = (B - initial - gap - horizon) // step + 1
    assert n == len(rows), (n, len(rows))
    return rows


lobo = []
for i in range(B):
    r = ["t"] * B
    r[i] = "x"
    lobo.append((r, None))

RANDOM_TEST = {1, 6, 10, 15, 20}      # one fold of a random 5-fold CV, 24 observations (3 per block)

PANELS = [
    ("Repeated Cross-Validation", "random 5-fold; fold 1 shown", [("random", None)],
     "Test observations sit between training ones: with autocorrelated data the error is underestimated.", ""),
    ("Leave-one-time-block-out", f"{B} blocks", lobo,
     "Each block is tested once; training also uses the blocks after it (the future).", ""),
    ("Prequential, expanding", "initial train 2, horizon 1,<br>gap 0, step 1", prequential(2, 1),
     "Training grows with the origin; the model never sees data after the test block.", (2, 0, 1)),
    ("Prequential, rolling", "initial train 3, rolling train 3,<br>horizon 1, gap 0, step 1", prequential(3, 1, rolling=3),
     "Training keeps only the last 3 blocks.", (3, 0, 1)),
    ("Prequential with gap", "initial train 2, horizon 2,<br>gap 1, step 1", prequential(2, 2, gap=1),
     "A gap block separates training from testing; each split tests 2 blocks ahead.", (2, 1, 2)),
]


def cell(code):
    return f'<div class="c {code}"></div>'


def random_cell(b):
    subs = "".join(f'<i class="{"x" if b * 3 + j in RANDOM_TEST else "t"}"></i>' for j in range(3))
    return f'<div class="c sub">{subs}</div>'


head = ('<div class="ph"></div><div></div>' + "".join(f'<div class="h">T{i + 1}</div>' for i in range(B))
        + '<div class="h arrow">time →</div>')

body = ""
for title, params, rows, note, f in PANELS:
    n = len(rows)
    formula = f" = ⌊({B} − {f[0]} − {f[1]} − {f[2]}) / 1⌋ + 1" if f else ""
    nsplit = "" if rows[0][0] == "random" else f'<em>{n} splits{formula}</em>'
    body += (f'<div class="pl" style="grid-row: span {n}"><b>{title}</b><span>{params}</span>{nsplit}</div>')
    for k, (r, origin) in enumerate(rows):
        if r == "random":
            body += '<div class="i"></div>' + "".join(random_cell(b) for b in range(B))
        else:
            body += f'<div class="i">{k + 1}</div>' + "".join(cell(c) for c in r)
        if k == 0:
            body += f'<div class="note" style="grid-row: span {n}">{note}</div>'
    body += '<div class="sep"></div>'

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
.wrap {{ padding:14px 18px 12px; }}
.grid {{ display:grid; grid-template-columns: 206px 20px repeat({B}, 52px) 214px; column-gap:5px; row-gap:4px; align-items:center; }}
.h {{ text-align:center; font-weight:600; font-size:13.5px; color:{MUTED}; padding-bottom:2px; }}
.h.arrow {{ text-align:left; padding-left:12px; font-weight:400; font-style:italic; }}
.pl {{ align-self:start; font-size:14px; line-height:1.25; padding-top:1px; }}
.pl span {{ display:block; color:{MUTED}; font-size:12.5px; }}
.pl em {{ display:block; font-style:normal; color:{TEST}; font-weight:600; font-size:12.5px; margin-top:2px; }}
.i {{ font-size:11px; color:{MUTED}; text-align:right; }}
.c {{ height:17px; border-radius:3px; box-sizing:border-box; }}
.c.t {{ background:{TRAIN}; }}
.c.x {{ background:{TEST}; }}
.c.u {{ background:white; border:1.3px solid #d5dde3; }}
.c.g {{ background:repeating-linear-gradient(135deg,#eef2f4 0 4px,{GAP} 4px 5.5px); border:1.3px solid {GAP}; }}
.c.sub {{ display:flex; gap:2px; }}
.c.sub i {{ flex:1; border-radius:2px; }}
.c.sub i.t {{ background:{TRAIN}; }} .c.sub i.x {{ background:{TEST}; }}
.note {{ align-self:start; font-size:12.5px; line-height:1.3; color:{INK}; padding-left:12px; }}
.sep {{ grid-column:1 / -1; height:9px; border-bottom:1px solid #e3e8ec; margin-bottom:7px; }}
.grid > .sep:last-child {{ display:none; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 22px; margin:12px 0 0 230px; font-size:13px; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.legend .c {{ width:24px; height:14px; }}
</style></head><body><div class="wrap">
<div class="grid">{head}{body}</div>
<div class="legend">
<div><span class="c t"></span>Train</div>
<div><span class="c x"></span>Test</div>
<div><span class="c g"></span>Gap (left out)</div>
<div><span class="c u"></span>Not used</div>
</div></div></body></html>"""

out_html = os.path.join(HERE, "_validation.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "validation-temporal-schemes.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},1200", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im.crop((0, 0, im.width, min(im.height, box[3] + 24))).save(png)
print(png, im.size)
