"""Help figures from the 3x app captures (survey/layout_app.png, survey/savepoint_app.png):
imesc-layout.png              - app layout with labels (Sidebar menu, Pre-processing tools, Main panel), as the 2024 figure
imesc-essentials-savepoint.png - toolbar + top of the Savepoint panel
pre_8.png                     - Savepoint panel content (Create / Load savepoint)"""
import os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.join(HERE, "survey")
GREEN = "#005900"
FONT = "C:/Windows/Fonts/arialbd.ttf"
info = json.load(open(os.path.join(SV, "layout_info.json")))

# ---- layout: 2x final resolution (2732 px of app width)
K = 2
app = Image.open(os.path.join(SV, "layout_app.png")).convert("RGB")
app = app.resize((1366 * K, 611 * K), Image.LANCZOS)
L, T = 46 * K, 32 * K                      # white margins (left: rotated label; top: toolbar label)
fig = Image.new("RGB", (app.width + L, app.height + T), "white")
fig.paste(app, (L, T))
d = ImageDraw.Draw(fig)
f = ImageFont.truetype(FONT, 26 * K)

# Pre-processing tools: over the toolbar, right aligned with it
bar = info["bar"]
txt = "Pre-processing tools"
w = d.textlength(txt, font=f)
d.text((L + (bar["x"] + bar["w"]) * K - w, T / 2), txt, font=f, fill=GREEN, anchor="lm")

# Main panel: centre of the main panel
m = info["main"]
d.text((L + (m["x"] + m["w"] / 2) * K, T + (m["y"] + m["h"] / 2) * K), "Main panel", font=f, fill=GREEN, anchor="mm")

# Sidebar menu: rotated, in the left margin, centred on the sidebar menu items
lab = Image.new("RGBA", (int(d.textlength("Sidebar menu", font=f)) + 20, 40 * K), (255, 255, 255, 0))
ImageDraw.Draw(lab).text((10, 20 * K), "Sidebar menu", font=f, fill=GREEN, anchor="lm")
lab = lab.rotate(90, expand=True)
cy = T + 190 * K
fig.paste(lab, ((L - lab.width) // 2, int(cy - lab.height / 2)), lab)
fig.save(os.path.join(HERE, "imesc-layout.png"))
print("imesc-layout.png", fig.size)

# ---- savepoint crops (3x capture)
S = 3
sp = Image.open(os.path.join(SV, "savepoint_app.png")).convert("RGB")


def crop(x0, y0, x1, y1, out):
    im = sp.crop((x0 * S, y0 * S, x1 * S, y1 * S))
    im.save(os.path.join(HERE, out))
    print(out, im.size)


crop(790, 0, 1366, 346, "imesc-essentials-savepoint.png")
crop(833, 104, 1352, 346, "pre_8.png")
