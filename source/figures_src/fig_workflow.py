"""Fig. S6.0 - typical iMESc workflow (images/imesc-workflow.png).
Cards are absolutely positioned HTML (text wraps), arrows are an SVG layer; icons are the help's PNGs
(the same buttons as the app). Rendered by headless Chrome at 2x."""
import os, subprocess, pathlib, base64

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
BLUE, GREEN, AMBER = "#05668D", "#2E8B57", "#b26a00"

W, H = 1102, 584
CW, CH = 124, 152          # card size
YU, YS = 70, 330           # card top: unsupervised / supervised lanes
YM = (YU + YS) // 2        # cards shared by both lanes
YGAP = (YU + CH + 14 + YS - 42) // 2   # middle of the gap between the lanes
X = {"create": 10, "explore": 164, "l1": 338, "l2": 492, "l3": 646, "l4": 800, "save": 968}


def b64(name):
    with open(os.path.join(IMG, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def card(x, y, title, text, icons, colour):
    imgs = "".join(f'<img src="{b64(i)}">' for i in icons)
    return (f'<div class="card" style="left:{x}px;top:{y}px;border-color:{colour}">'
            f'<div class="icons">{imgs}</div><div class="t" style="color:{colour}">{title}</div>'
            f'<div class="d">{text}</div></div>')


cards = [
    card(X["create"], YM, "Create Datalist", "upload files or example data", ["create_datalist_button.png"], BLUE),
    card(X["explore"], YM, "Explore", "Data Bank and descriptive tools", ["side1_databank.png", "side2_desc.png"], BLUE),
    # unsupervised lane
    card(X["l2"], YU, "Pre-process", "filter, impute, transform", ["filter_obs.png", "imput.png", "transfs.png"], BLUE),
    card(X["l3"], YU, "Cluster", "SOM, HC, K‑means, DBSCAN", ["side5_unsup.png"], BLUE),
    card(X["l4"], YU, "Interpret", "plots and maps; save the clusters", ["side3_map.png"], BLUE),
    # supervised lane
    card(X["l1"], YS, "Partition", "training and test sets", ["split.png"], GREEN),
    card(X["l2"], YS, "Pre-process", "filter, impute by group, transform, SMOTE", ["imput.png", "transfs.png", "cog_button.png"], GREEN),
    card(X["l3"], YS, "Train and validate", "resampling or spatial/temporal blocks", ["side9_sup.png"], GREEN),
    card(X["l4"], YS, "Results", "interpret, compare models, predict", ["side15_comp.png"], GREEN),
    card(X["save"], YM, "Save and share", "models, savepoint, figures and tables", ["savepoint.png"], BLUE),
]

# arrows (SVG): straight between cards of a lane, elbows at the branch and at the merge
def arrow(d, colour="#7d97a5"):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2.2" marker-end="url(#a)"/>'

mid = lambda y: y + CH // 2
xr = lambda k: X[k] + CW
paths = [
    arrow(f"M{xr('create')},{mid(YM)} H{X['explore'] - 4}"),
    # branch from Explore to both lanes
    arrow(f"M{xr('explore')},{mid(YM)} H{xr('explore') + 24} V{mid(YU)} H{X['l2'] - 4}", BLUE),
    arrow(f"M{xr('explore')},{mid(YM)} H{xr('explore') + 24} V{mid(YS)} H{X['l1'] - 4}", GREEN),
    arrow(f"M{xr('l2')},{mid(YU)} H{X['l3'] - 4}", BLUE),
    arrow(f"M{xr('l3')},{mid(YU)} H{X['l4'] - 4}", BLUE),
    arrow(f"M{xr('l1')},{mid(YS)} H{X['l2'] - 4}", GREEN),
    arrow(f"M{xr('l2')},{mid(YS)} H{X['l3'] - 4}", GREEN),
    arrow(f"M{xr('l3')},{mid(YS)} H{X['l4'] - 4}", GREEN),
    # merge into Save
    arrow(f"M{xr('l4')},{mid(YU)} H{xr('l4') + 22} V{mid(YM) - 12} H{X['save'] - 4}", BLUE),
    arrow(f"M{xr('l4')},{mid(YS)} H{xr('l4') + 22} V{mid(YM) + 12} H{X['save'] - 4}", GREEN),
    # clusters saved in the Factor-Attribute can be the response of a supervised model
    f'<path d="M{X['l4'] + CW // 2},{YU + CH} V{YGAP} H{X['l1'] + CW // 2} V{YS - 4}" fill="none" stroke="{BLUE}" '
    f'stroke-width="2.2" stroke-dasharray="7 5" marker-end="url(#a)"/>',
]

band_x, band_w = X["l1"] - 12, xr("l4") - X["l1"] + 24
html = f"""<!doctype html><html><head><meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600;700&display=swap');
body {{ margin:0; width:{W}px; height:{H}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; position:relative; }}
.band {{ position:absolute; left:{band_x}px; width:{band_w}px; border-radius:14px; }}
.lane {{ position:absolute; left:{X['l2']}px; font-weight:700; font-size:16px; }}
.lane span {{ font-weight:400; color:#5f6b75; font-size:14px; }}
.card {{ position:absolute; box-sizing:border-box; width:{CW}px; height:{CH}px; background:white; border:2px solid; border-radius:10px;
        padding:9px 7px 7px; box-shadow:0 1px 3px rgba(0,0,0,.12); text-align:center; }}
.icons {{ height:22px; display:flex; justify-content:center; gap:3px; margin-bottom:7px; }}
.icons img {{ height:22px; border-radius:3px; }}
.t {{ font-weight:700; font-size:15.5px; line-height:1.15; margin-bottom:4px; }}
.d {{ font-size:13px; line-height:1.3; color:#1f2a33; }}
.cl {{ position:absolute; width:140px; text-align:center; font-size:13px; font-style:italic; color:{BLUE}; }}
.note {{ position:absolute; left:{X['l1']}px; top:{YS + CH + 14}px; width:{xr('l4') - X['l1']}px; box-sizing:border-box;
        border-left:4px solid {AMBER}; background:#fff6e0; padding:6px 10px; font-size:13px; line-height:1.35; color:#1f2a33; border-radius:4px; }}
.note b {{ color:{AMBER}; }}
svg {{ position:absolute; left:0; top:0; }}
</style></head><body>
<div class="band" style="top:{YU - 42}px;height:{CH + 56}px;background:#e8f2f6"></div>
<div class="band" style="top:{YS - 42}px;height:{CH + 132}px;background:#eaf5ef"></div>
<div class="lane" style="top:{YU - 35}px;color:{BLUE}">Unsupervised <span>find groups in the data</span></div>
<div class="lane" style="top:{YS - 35}px;color:{GREEN}">Supervised <span>predict a response (Y) from predictors (X)</span></div>
<svg width="{W}" height="{H}"><defs><marker id="a" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
<path d="M0,0 L9,4.5 L0,9 z" fill="context-stroke"/></marker></defs>{''.join(paths)}</svg>
{''.join(cards)}
<div class="cl" style="left:{(X['l1'] + X['l4'] + CW) // 2 - 70}px;top:{YGAP - 24}px">clusters as response (Y)</div>
<div class="note"><b>Partition first.</b> Impute by group learning from the training level, and create SMOTE rows from the training observations only; otherwise the test data leak into the model and the validation is optimistic.</div>
</body></html>"""

out_html = os.path.join(HERE, "_workflow.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "imesc-workflow.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},{H}", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
print(png)
