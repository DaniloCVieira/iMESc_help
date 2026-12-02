"""Spatiotemporal block CV schemes (images/validation-spatiotemporal-schemes.png), in the style of the app's
3D previews (inst/www/prev_spt*.png). Checked against inst/www/funs_spatiotemporal_validation.R:
- make_st_contiguous_block_cv: test = one temporal block x one spatial fold; train = all other observations.
- make_st_contiguous_block_prequential with spatial_mode = "forecast_known_space" (module08_SL.R): train = all
  locations in the blocks up to the origin; test = the next block(s) in one spatial fold; the rest is not used.
Spatial folds are drawn as two halves of the area (schematic). Inline SVG rendered by headless Chrome at 2x."""
import os, subprocess, pathlib

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

TRAIN, TEST, INK, MUTED = "#0B88A8", "#FF8A2A", "#1f2a33", "#5f6b75"
COL = {"t": TRAIN, "x": TEST, "u": "#ffffff"}
NT, NS = 3, 2                     # temporal blocks, spatial folds
BW, BH = 34, 30                   # block width (time), fold height (space)
DX, DY = 24, -18                  # depth offset (long)
W = 1000


def shade(hex_col, f):
    h = hex_col.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f < 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def cube(state, x0=6, y0=22):
    """state[(t, s)] in {'t','x','u'}; s = 0 is the upper (north) fold, drawn on the top face."""
    out = []
    for s in range(NS):                      # front face cells
        for t in range(NT):
            c = COL[state[(t, s)]]
            out.append(f'<rect x="{x0 + t * BW}" y="{y0 + s * BH}" width="{BW}" height="{BH}" fill="{c}" stroke="#55646e" stroke-width="0.9"/>')
    for t in range(NT):                      # top face (fold 0)
        c = shade(COL[state[(t, 0)]], 1.25 if state[(t, 0)] != "u" else 0.97)
        xa, xb = x0 + t * BW, x0 + (t + 1) * BW
        out.append(f'<path d="M{xa},{y0} L{xb},{y0} L{xb + DX},{y0 + DY} L{xa + DX},{y0 + DY} Z" fill="{c}" stroke="#55646e" stroke-width="0.9"/>')
    for s in range(NS):                      # right face (last block)
        c = shade(COL[state[(NT - 1, s)]], 0.82 if state[(NT - 1, s)] != "u" else 0.93)
        xr, ya, yb = x0 + NT * BW, y0 + s * BH, y0 + (s + 1) * BH
        out.append(f'<path d="M{xr},{ya} L{xr + DX},{ya + DY} L{xr + DX},{yb + DY} L{xr},{yb} Z" fill="{c}" stroke="#55646e" stroke-width="0.9"/>')
    w, h = x0 + NT * BW + DX + 6, y0 + NS * BH + 6
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(out)}</svg>'


def st_state(tt, ss):
    return {(t, s): "x" if (t, s) == (tt, ss) else "t" for t in range(NT) for s in range(NS)}


def preq_state(origin, ss):
    st = {}
    for t in range(NT):
        for s in range(NS):
            st[(t, s)] = "t" if t < origin else ("x" if t == origin and s == ss else "u")
    return st


def fold_label(s):
    return f"S{s + 1}"


cards_st = ""
for s in range(NS):
    for t in range(NT):
        cards_st += f'<div class="cb"><div class="lab">test <b>T{t + 1} · {fold_label(s)}</b></div>{cube(st_state(t, s))}</div>'
cards_pq = ""
for s in range(NS):
    for origin in (1, 2):
        tr = "T1" if origin == 1 else "T1–T2"
        cards_pq += (f'<div class="cb"><div class="lab">train {tr} → test <b>T{origin + 1} · {fold_label(s)}</b></div>'
                     f'{cube(preq_state(origin, s))}</div>')

axes = f"""<svg width="118" height="96" viewBox="0 0 118 96"><defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
<path d="M0,0 L8,4 L0,8 z" fill="{INK}"/></marker></defs>
<path d="M18,78 H70" stroke="{INK}" stroke-width="1.6" marker-end="url(#ar)"/><text x="74" y="82" font-size="12">time</text>
<path d="M18,78 V32" stroke="{INK}" stroke-width="1.6" marker-end="url(#ar)"/><text x="6" y="24" font-size="12">lat</text>
<path d="M18,78 L48,56" stroke="{INK}" stroke-width="1.6" marker-end="url(#ar)"/><text x="50" y="52" font-size="12">long</text></svg>"""

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
.wrap {{ padding:14px 18px 12px; display:flex; gap:26px; }}
.side {{ width:120px; flex:none; font-size:12.5px; color:{MUTED}; line-height:1.35; padding-top:28px; }}
.panel .t {{ font-weight:700; font-size:15px; }}
.panel .p {{ color:{MUTED}; font-size:12.5px; margin-bottom:8px; }}
.panel .n {{ font-size:12.5px; line-height:1.35; margin-top:8px; }}
.g3 {{ display:grid; grid-template-columns: repeat(3, 150px); gap:10px 8px; }}
.g2 {{ display:grid; grid-template-columns: repeat(2, 150px); gap:10px 8px; }}
.cb .lab {{ font-size:11.5px; color:{MUTED}; text-align:center; margin-bottom:2px; white-space:nowrap; }}
.cb .lab b {{ color:{INK}; }}
.cb svg {{ margin:0 auto; }}
.legend {{ display:flex; gap:18px; margin:12px 0 0 0; font-size:13px; }}
.legend div {{ display:flex; align-items:center; gap:7px; }}
.sw {{ width:22px; height:14px; border-radius:3px; border:1px solid #55646e; box-sizing:border-box; }}
</style></head><body><div class="wrap">
<div class="side">{axes}<p>T1–T3: temporal blocks.<br>S1, S2: spatial folds (north and south halves, schematic).</p>
<div class="legend" style="flex-direction:column;gap:6px">
<div><span class="sw" style="background:{TRAIN}"></span>Train</div>
<div><span class="sw" style="background:{TEST}"></span>Test</div>
<div><span class="sw" style="background:white"></span>Not used</div></div></div>
<div class="panel" style="width:466px"><div class="t">Spatiotemporal block CV</div><div class="p">3 temporal blocks × 2 spatial folds = 6 splits</div>
<div class="g3">{cards_st}</div>
<div class="n">Each split tests one temporal block in one spatial fold. The model is trained on all the other observations,
including the same places at other times and other places at the same time.</div></div>
<div class="panel" style="width:308px"><div class="t">Prequential spatiotemporal block CV</div><div class="p">expanding, initial train 1, horizon 1:<br>2 origins × 2 spatial folds = 4 splits</div>
<div class="g2">{cards_pq}</div>
<div class="n">Training uses every place in the blocks up to the origin; the next block of one spatial fold is tested; the rest is not used.
The model never sees the future.</div></div>
</div></body></html>"""

out_html = os.path.join(HERE, "_st.html")
open(out_html, "w", encoding="utf-8").write(html)
png = os.path.join(IMG, "validation-spatiotemporal-schemes.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={W},700", "--virtual-time-budget=6000", f"--screenshot={png}",
                pathlib.Path(out_html).as_uri()], capture_output=True, timeout=90)
os.remove(out_html)
from PIL import Image, ImageChops
im = Image.open(png).convert("RGB")
box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
im = im.crop((0, 0, min(im.width, box[2] + 30), min(im.height, box[3] + 24)))
im.save(png)
print(png, im.size)
