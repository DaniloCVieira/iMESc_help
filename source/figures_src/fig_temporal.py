"""Temporal Features: which observations of the series each feature uses (images/temporal-features-windows.png).
Checked against inst/R/module00_preprocess.R: LED uses t-1 and earlier (led_values); Trend, Change, Anomaly and
Cumulative include x(t) unless 'Past values only' shifts them one step (shift_past / shift1); Lead uses t+k.
HTML/CSS grid rendered by headless Chrome at 2x."""
import os, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

BLUE, AMBER, RED, GREY = "#05668D", "#e08a00", "#c0392b", "#7d97a5"
COLS = ["t−5", "t−4", "t−3", "t−2", "t−1", "t", "t+1"]   # index 5 is t
W = 900

# cell codes: p = past value used, c = current value x(t), f = future value, 0..1 = LED weight, k = calendar only
ROWS = [
    ("Lags", "k = 1: x(t−1)", {4: "p"}, "past"),
    ("Lags", "k = 3: x(t−3)", {2: "p"}, "past"),
    ("Lagged Exponential Decay", "α = 0.3: smoothed past", {0: .17, 1: .24, 2: .34, 3: .49, 4: .7}, "past"),
    ("Trend", "summary of the last 3 values", {3: "p", 4: "p", 5: "c"}, "current"),
    ("Trend, Past values only", "the same window, one step back", {2: "p", 3: "p", 4: "p"}, "past"),
    ("Change", "x(t) − x(t−1)", {4: "p", 5: "c"}, "current"),
    ("Anomaly", "x(t) − mean of the last 3 values", {3: "p", 4: "p", 5: "c"}, "current"),
    ("Cumulative", "sum or mean since the first value", {0: "p", 1: "p", 2: "p", 3: "p", 4: "p", 5: "c"}, "current"),
    ("Lead", "k = 1: x(t+1)", {6: "f"}, "future"),
    ("Seasonality", "sin/cos of the date of t", {5: "k"}, "calendar"),
]
TAGS = {
    "past": ("past only", BLUE, "#e8f2f6"),
    "current": ("uses x(t)", AMBER, "#fff6e0"),
    "future": ("future value", RED, "#fbeaea"),
    "calendar": ("calendar only", GREY, "#eef2f4"),
}


def cell(code):
    if code is None:
        return '<div class="c"></div>'
    if code == "p":
        return f'<div class="c" style="background:{BLUE}"></div>'
    if code == "c":
        return f'<div class="c" style="background:{AMBER}"></div>'
    if code == "f":
        return f'<div class="c" style="background:{RED}"></div>'
    if code == "k":
        return ('<div class="c cal"><svg viewBox="0 0 24 24" width="20" height="20"><rect x="3" y="5" width="18" height="16" rx="2" '
                f'fill="none" stroke="{GREY}" stroke-width="2"/><path d="M3 10h18M8 3v4M16 3v4" stroke="{GREY}" stroke-width="2"/></svg></div>')
    return f'<div class="c" style="background:rgba(5,102,141,{code})"></div>'     # LED weight


head = '<div class="lab"></div>' + "".join(f'<div class="h{" now" if i == 5 else ""}">{c}</div>' for i, c in enumerate(COLS)) + '<div></div>'
rows = ""
for name, opt, cells, tag in ROWS:
    t, fg, bg = TAGS[tag]
    rows += (f'<div class="lab"><b>{name}</b><span>{opt}</span></div>'
             + "".join(cell(cells.get(i)) for i in range(len(COLS)))
             + f'<div class="tag" style="color:{fg};background:{bg};border-color:{fg}">{t}</div>')

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:#1f2a33; }}
.wrap {{ padding:16px 18px 14px; }}
.title {{ font-size:14px; color:#5f6b75; margin:0 0 8px 232px; }}
.grid {{ display:grid; grid-template-columns: 222px repeat(7, 62px) 126px; column-gap:6px; row-gap:6px; align-items:center; position:relative; }}
.band {{ position:absolute; top:0; bottom:0; left:{222 + 6 + 5 * 68 - 3}px; width:68px; background:#fff6e0; border-radius:6px; z-index:0; }}
.grid > div:not(.band) {{ position:relative; z-index:1; }}
.h {{ text-align:center; font-weight:600; font-size:14px; color:#5f6b75; padding:4px 0; }}
.h.now {{ color:{AMBER}; font-size:16px; }}
.lab {{ font-size:14px; line-height:1.2; }}
.lab b {{ color:#1f2a33; }}
.lab span {{ display:block; color:#5f6b75; font-size:12.5px; }}
.c {{ height:30px; border-radius:5px; border:1.5px solid #dfe5ea; box-sizing:border-box; background:white; }}
.cal {{ display:flex; align-items:center; justify-content:center; background:#eef2f4; border-style:dashed; border-color:{GREY}; }}
.tag {{ font-size:12.5px; font-weight:600; text-align:center; border:1.5px solid; border-radius:14px; padding:3px 6px; margin-left:8px; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 22px; margin:14px 0 0 0; font-size:13px; line-height:1.35; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.sw {{ width:22px; height:14px; border-radius:3px; flex:none; }}
</style></head><body><div class="wrap">
<div class="title">One series, ordered by the temporal column: values used to compute the feature at observation <b style="color:{AMBER}">t</b></div>
<div class="grid"><div class="band"></div>{head}{rows}</div>
<div class="legend">
<div><span class="sw" style="background:{BLUE}"></span>past value used</div>
<div><span class="sw" style="background:linear-gradient(90deg,rgba(5,102,141,.17),rgba(5,102,141,.7))"></span>LED: weight decreases with age</div>
<div><span class="sw" style="background:{AMBER}"></span>current value x(t): leaks if x is the response; use Past values only</div>
<div><span class="sw" style="background:{RED}"></span>future value: use only as the response</div>
</div></div></body></html>"""

out_html = os.path.join(HERE, "_temporal.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "temporal-features-windows.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},900", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
# crop the empty bottom (keep the page margins)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im.crop((0, 0, im.width, min(im.height, box[3] + 28))).save(png)
print(png)
