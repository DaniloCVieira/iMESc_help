"""Help icons in the style of the existing ones:
side_dbscan.png  - sidebar item 'Density-based (DBSCAN)' (fa circle-nodes), white on #05668d, rounded (as side*.png)
a_temporal.png   - Data Bank button Temporal-Attribute (fa calendar, regular), black on #dcdcdc (as a1-a4.png)
The glyphs come from the fontawesome R package (the same icons as the app)."""
import os, subprocess, pathlib
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
RS = r"C:/Program Files/R/R-4.5.1/bin/Rscript.exe"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def glyph(name, colour, regular=False):
    """renders the icon big on a transparent page and returns it cropped to its ink"""
    svgf = os.path.join(HERE, f"_{name}.svg")
    extra = ',prefer_type="regular"' if regular else ''
    r = 'cat(as.character(fontawesome::fa("' + name + '",fill="' + colour + '",height="800px"' + extra + ')))'
    svg = subprocess.run([RS, "-e", r], capture_output=True, text=True).stdout
    html = os.path.join(HERE, f"_{name}.html")
    open(html, "w").write(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
    png = os.path.join(HERE, f"_{name}.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    "--window-size=1000,1000", f"--screenshot={png}", pathlib.Path(html).as_uri()], capture_output=True, timeout=60)
    im = Image.open(png).convert("RGBA")
    return im.crop(im.getbbox())


def icon(g, out, size, bg, target_h, top, radius=0):
    w, h = size
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    canvas.paste(Image.new("RGBA", size, bg), (0, 0), mask)
    gw, gh = g.size
    g2 = g.resize((round(gw * target_h / gh), target_h), Image.LANCZOS)
    canvas.alpha_composite(g2, ((w - g2.width) // 2, top))
    if radius == 0:
        canvas = canvas.convert("RGB")
    canvas.save(os.path.join(HERE, out))
    print(out, canvas.size, g2.size)


icon(glyph("circle-nodes", "white"), "side_dbscan.png", (243, 134), "#05668d", 85, 24, radius=14)
icon(glyph("calendar-days", "black", regular=True), "a_temporal.png", (243, 134), "#dcdcdc", 87, 23)
