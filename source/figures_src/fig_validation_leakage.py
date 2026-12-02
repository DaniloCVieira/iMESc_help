"""Leakage of a lead response across the train/test boundary, and how Gap blocks remove it
(images/validation-lead-gap-leakage.png).
Checked against stcv_leakage_check() in inst/www/funs_spatiotemporal_validation.R: when the response is a
lead of h time steps (direct forecast), the training rows of the last h-1 time steps before each origin have
targets inside the test period; the check asks for gap * steps_per_block >= h - 1. Here h = 3, one time
step per block, so gap = 2 blocks. Prequential split as in make_time_block_prequential: train up to the
origin, gap blocks left out, then the test blocks. HTML grid + inline SVG rendered by headless Chrome at 2x."""
import os, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

TRAIN, TEST, GAP, INK, MUTED = "#0B88A8", "#FF8A2A", "#9aa7b0", "#1f2a33", "#5f6b75"
LEAK, OK = "#c62828", "#2f6f3e"
TINT = {"t": "#e3f1f5", "x": "#ffe9d8", "g": "#f1f3f5", "u": "#ffffff"}
N = 12             # time steps (1 block = 1 time step)
LEAD = 3           # y(t) = x(t + 3)
CW, GAPW = 46, 5   # cell width, column gap
W = 1120


def split(train_end, gap, horizon=3):
    r = ["u"] * N
    for t in range(1, train_end + 1):
        r[t - 1] = "t"
    for t in range(train_end + 1, train_end + gap + 1):
        r[t - 1] = "g"
    for t in range(train_end + gap + 1, train_end + gap + horizon + 1):
        r[t - 1] = "x"
    return r


def cx(t):
    return (t - 1) * (CW + GAPW) + CW / 2


def obs_row(row, t, first_test):
    """one training row: its predictors at t and its target x(t + LEAD)."""
    w = N * CW + (N - 1) * GAPW
    h = 26
    target = t + LEAD
    leak = target > first_test
    col = LEAK if leak else OK
    out = []
    for k, code in enumerate(row):
        x0 = (k) * (CW + GAPW)
        if code == "g":
            out.append(f'<rect x="{x0}" y="0" width="{CW}" height="{h}" fill="url(#hatch)"/>')
        else:
            out.append(f'<rect x="{x0}" y="0" width="{CW}" height="{h}" fill="{TINT[code]}"/>')
    x1, x2 = cx(t), cx(target)
    out.append(f'<line x1="{x1 + 7}" y1="{h / 2}" x2="{x2 - 16}" y2="{h / 2}" stroke="{col}" stroke-width="1.8" '
               f'marker-end="url(#arr{"L" if leak else "K"})"/>')
    out.append(f'<circle cx="{x1}" cy="{h / 2}" r="6" fill="{TRAIN}"/>')
    d = 7
    out.append(f'<path d="M{x2},{h / 2 - d} L{x2 + d},{h / 2} L{x2},{h / 2 + d} L{x2 - d},{h / 2} Z" '
               f'fill="{col if leak else "white"}" stroke="{col}" stroke-width="1.8"/>')
    defs = (f'<defs><pattern id="hatch" width="5.5" height="5.5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="5.5" height="5.5" fill="#eef2f4"/><rect width="1.5" height="5.5" fill="{GAP}"/></pattern>'
            f'<marker id="arrL" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L8,4 L0,8 Z" fill="{LEAK}"/></marker>'
            f'<marker id="arrK" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L8,4 L0,8 Z" fill="{OK}"/></marker></defs>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{defs}{"".join(out)}</svg>'


def cell(code):
    return f'<div class="c {code}"></div>'


PANELS = [
    ("Lead response, gap 0", "y(t) = x(t+3); horizon 3", '<em class="bad">data leakage</em>',
     7, 0, [5, 6, 7],
     "Each row is trained with its target x(t+3). Rows 6 and 7 use x at times 9 and 10: values from the "
     "test period, not yet known when the forecast is made at time 8."),
    ("Lead response, gap 2", "gap = lead − 1 = 2 blocks", '<em class="good">no leakage</em>',
     5, 2, [3, 4, 5],
     "The 2 gap blocks leave the rows next to the test period out of training: every training target "
     "is known by time 8, when the first test row is predicted."),
]

head = ('<div class="ph"></div><div></div>' + "".join(f'<div class="h">{i + 1}</div>' for i in range(N))
        + '<div class="h arrow">time →</div>')

body = ""
for title, params, verdict, train_end, gap, rows, note in PANELS:
    sp = split(train_end, gap)
    first_test = train_end + gap + 1
    n = 1 + len(rows)
    body += f'<div class="pl" style="grid-row: span {n}"><b>{title}</b><span>{params}</span>{verdict}</div>'
    body += '<div class="i">split</div>' + "".join(cell(c) for c in sp)
    body += f'<div class="note" style="grid-row: span {n}">{note}</div>'
    for t in rows:
        body += f'<div class="i">row t = {t}</div><div class="obs">{obs_row(sp, t, first_test)}</div>'
    body += '<div class="sep"></div>'

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
.wrap {{ padding:14px 18px 12px; }}
.grid {{ display:grid; grid-template-columns: 170px 62px repeat({N}, {CW}px) 205px; column-gap:{GAPW}px; row-gap:5px; align-items:center; }}
.h {{ text-align:center; font-weight:600; font-size:13.5px; color:{MUTED}; padding-bottom:2px; }}
.h.arrow {{ text-align:left; padding-left:12px; font-weight:400; font-style:italic; }}
.pl {{ align-self:start; font-size:14px; line-height:1.25; padding-top:1px; }}
.pl span {{ display:block; color:{MUTED}; font-size:12.5px; }}
.pl em {{ display:block; font-style:normal; font-weight:600; font-size:12.5px; margin-top:2px; }}
.pl em.bad {{ color:{LEAK}; }} .pl em.good {{ color:{OK}; }}
.i {{ font-size:11px; color:{MUTED}; text-align:right; white-space:nowrap; }}
.c {{ height:17px; border-radius:3px; box-sizing:border-box; }}
.c.t {{ background:{TRAIN}; }}
.c.x {{ background:{TEST}; }}
.c.u {{ background:white; border:1.3px solid #d5dde3; }}
.c.g {{ background:repeating-linear-gradient(135deg,#eef2f4 0 4px,{GAP} 4px 5.5px); border:1.3px solid {GAP}; }}
.obs {{ grid-column: span {N}; height:26px; }}
.note {{ align-self:start; font-size:12.5px; line-height:1.3; color:{INK}; padding-left:12px; }}
.sep {{ grid-column:1 / -1; height:9px; border-bottom:1px solid #e3e8ec; margin-bottom:7px; }}
.grid > .sep:last-child {{ display:none; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 20px; margin:12px 0 0 180px; font-size:13px; max-width:780px; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.legend .c {{ width:24px; height:14px; }}
</style></head><body><div class="wrap">
<div class="grid">{head}{body}</div>
<div class="legend">
<div><span class="c t"></span>Train</div>
<div><span class="c x"></span>Test</div>
<div><span class="c g"></span>Gap (left out)</div>
<div><svg width="14" height="14"><circle cx="7" cy="7" r="6" fill="{TRAIN}"/></svg>Training row at time t</div>
<div><svg width="16" height="16"><path d="M8,1 L15,8 L8,15 L1,8 Z" fill="white" stroke="{OK}" stroke-width="1.8"/></svg>Its target, known in time</div>
<div><svg width="16" height="16"><path d="M8,1 L15,8 L8,15 L1,8 Z" fill="{LEAK}" stroke="{LEAK}" stroke-width="1.8"/></svg>Its target, from the test period (leakage)</div>
</div></div></body></html>"""

out_html = os.path.join(HERE, "_validation_leakage.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "validation-lead-gap-leakage.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},900", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im.crop((0, 0, min(im.width, box[2] + 24), min(im.height, box[3] + 24))).save(png)
print(png, im.size)
