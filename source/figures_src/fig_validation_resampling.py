"""Resampling methods of the Validation box (images/validation-resampling-schemes.png).
Methods as passed to caret::trainControl in inst/R/module08_SL.R: repeatedcv (number = CV folds, repeats),
boot (number), LOOCV, LGOCV (p = Percentage/100) and adaptive_cv (adaptive = min, alpha, method, complete).
Train/test colours are those of the app Preview. HTML/CSS grid rendered by headless Chrome at 2x."""
import os, subprocess, pathlib, random

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

TRAIN, TEST, INK, MUTED = "#0B88A8", "#FF8A2A", "#1f2a33", "#5f6b75"
N = 12          # observations
W = 990
rng = random.Random(7)


def cv_rows(k, repeats):
    rows = []
    for r in range(repeats):
        ids = list(range(N))
        rng.shuffle(ids)
        folds = [sorted(ids[i::k]) for i in range(k)]
        for f, test in enumerate(folds):
            rows.append((f"R{r + 1} F{f + 1}", ["x" if i in test else "t" for i in range(N)]))
    return rows


def boot_rows(n):
    rows = []
    for b in range(n):
        draws = [rng.randrange(N) for _ in range(N)]
        rows.append((f"{b + 1}", [draws.count(i) if draws.count(i) else "x" for i in range(N)]))
    return rows


def loo_rows():
    rows = []
    for i in (0, 1, 2, None, N - 1):
        if i is None:
            rows.append(("", "dots"))
        else:
            rows.append((f"{i + 1}", ["x" if j == i else "t" for j in range(N)]))
    return rows


def lgo_rows(n, p=0.75):
    rows = []
    for s in range(n):
        test = set(rng.sample(range(N), N - int(round(N * p))))
        rows.append((f"{s + 1}", ["x" if i in test else "t" for i in range(N)]))
    return rows


# adaptive: tuning combinations (rows) x resamples (columns); a combination is dropped after `min` resamples
R_ADAPT, MIN = 10, 5
DROP = {"mtry = 2": 5, "mtry = 5": None, "mtry = 9": 7, "mtry = 12": None, "mtry = 16": 6}


def adaptive_rows():
    rows = []
    for name, stop in DROP.items():
        rows.append((name, ["e" if stop is None or j < stop else "d" for j in range(R_ADAPT)] + [None] * (N - R_ADAPT)))
    return rows


PANELS = [
    ("Repeated Cross-Validation", "CV folds 3, Repeat 2", cv_rows(3, 2),
     "Each observation is tested once in each repeat; <b>Repeat</b> draws new folds."),
    ("Boot", "Number 3", boot_rows(3),
     "Training: 12 draws with replacement (numbers = copies of an observation). Test: the observations not drawn (out-of-bag)."),
    ("Leave one out", "12 observations, 12 splits", loo_rows(),
     "Each observation is tested alone, with a model fitted on all the others."),
    ("Leave-group out", "Percentage 75, 3 splits", lgo_rows(3),
     "Independent random splits: an observation can be tested several times, or never."),
]


def cell(c):
    if c is None:
        return '<div></div>'
    if c == "t":
        return '<div class="c t"></div>'
    if c == "x":
        return '<div class="c x"></div>'
    if c == "e":
        return '<div class="c e"></div>'
    if c == "d":
        return '<div class="c d"></div>'
    return f'<div class="c t n">{"" if c == 1 else "×" + str(c)}</div>'      # bootstrap copies


def panel(title, params, rows, note, idx_head=None):
    n = len(rows)
    out = f'<div class="pl" style="grid-row: span {n + (1 if idx_head else 0)}"><b>{title}</b><span>{params}</span></div>'
    if idx_head:
        out += '<div></div>' + "".join(f'<div class="h sm">{h}</div>' for h in idx_head)
        out += f'<div class="note" style="grid-row: span {n + 1}">{note}</div>'
    for k, (lab, r) in enumerate(rows):
        if r == "dots":
            out += '<div class="i"></div>' + '<div class="dots">⋮</div>' * N
        else:
            out += f'<div class="i">{lab}</div>' + "".join(cell(c) for c in r)
        if k == 0 and not idx_head:
            out += f'<div class="note" style="grid-row: span {n}">{note}</div>'
    return out + '<div class="sep"></div>'


head = ('<div></div><div></div>' + "".join(f'<div class="h">{i + 1}</div>' for i in range(N))
        + '<div class="h arrow">observations</div>')
body = "".join(panel(*p) for p in PANELS)
body += panel("Adaptive CV", f"min {MIN}; rows: tuning combinations", adaptive_rows(),
              f"Resamples as in Repeated CV. After <b>min</b> resamples, combinations clearly worse than the best "
              f"(<b>alpha</b>) are no longer evaluated, which saves time.",
              idx_head=[f"r{j + 1}" for j in range(R_ADAPT)] + [""] * (N - R_ADAPT))

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
.wrap {{ padding:14px 18px 12px; }}
.grid {{ display:grid; grid-template-columns: 196px 64px repeat({N}, 32px) 214px; column-gap:4px; row-gap:4px; align-items:center; }}
.h {{ text-align:center; font-weight:600; font-size:13px; color:{MUTED}; padding-bottom:2px; }}
.h.sm {{ font-size:11.5px; font-weight:400; padding:0; }}
.h.arrow {{ text-align:left; padding-left:12px; font-weight:400; font-style:italic; }}
.pl {{ align-self:start; font-size:14px; line-height:1.25; padding-top:1px; }}
.pl span {{ display:block; color:{MUTED}; font-size:12.5px; }}
.i {{ font-size:11px; color:{MUTED}; text-align:right; white-space:nowrap; }}
.c {{ height:17px; border-radius:3px; box-sizing:border-box; }}
.c.t {{ background:{TRAIN}; }}
.c.x {{ background:{TEST}; }}
.c.n {{ color:white; font-size:11px; font-weight:600; text-align:center; line-height:17px; }}
.c.e {{ background:#c9dde6; }}
.c.d {{ background:white; border:1.3px dashed #c3cdd4; }}
.dots {{ text-align:center; color:{MUTED}; font-size:13px; line-height:10px; }}
.note {{ align-self:start; font-size:12.5px; line-height:1.3; padding-left:12px; }}
.sep {{ grid-column:1 / -1; height:8px; border-bottom:1px solid #e3e8ec; margin-bottom:7px; }}
.grid > .sep:last-child {{ display:none; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 22px; margin:12px 0 0 264px; font-size:13px; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.legend .c {{ width:24px; height:14px; }}
</style></head><body><div class="wrap">
<div class="grid">{head}{body}</div>
<div class="legend">
<div><span class="c t"></span>Train</div>
<div><span class="c x"></span>Test</div>
<div><span class="c e"></span>Combination evaluated</div>
<div><span class="c d"></span>Combination dropped</div>
</div></div></body></html>"""

out_html = os.path.join(HERE, "_resampling.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "validation-resampling-schemes.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},1200", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, im.width, min(im.height, box[3] + 24)))
im.save(png)
print(png, im.size)
