"""Fig. S4.1 (Datalist) redrawn: same style as the 2024 figure + Temporal-Attribute and the unsupervised/supervised model types."""
import base64, io, os, subprocess, pathlib
from PIL import Image
ORIG = r'C:\Danilo\iMESc-Dev\imesc_git_2026\iMESc_help\source\images\imesc-datalist.png'
HERE = os.path.dirname(os.path.abspath(__file__))
im = Image.open(ORIG).convert('RGB')
def crop(box, size=None):
    c = im.crop(box)
    if size: c = c.resize(size, Image.LANCZOS)
    b = io.BytesIO(); c.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
ARROW = crop((45, 236, 104, 283)); ARROW_W = crop((107, 673, 166, 720)); GEAR_H = crop((1438, 298, 1486, 346)); GEAR_W = crop((106, 743, 156, 793))
DOTS = crop((1503, 366, 1622, 450)); READER = crop((1518, 604, 1602, 700))
BASE = crop((751, 556, 963, 757)); LAYER = crop((1031, 556, 1199, 730))
W, H = 1885, 917
HEAD, BOX, CELL, TXT = '#b8b8b8', '#e9ecf4', '#e6e6e6', '#000'
F = "font-family:Verdana,sans-serif"
o = []
def a(s): o.append(s)
def text(x, y, s, size=32, anchor='middle', italic=False, weight='normal'):
    a(f'<text x="{x}" y="{y}" style="{F};font-size:{size}px;font-style:{"italic" if italic else "normal"};font-weight:{weight}" text-anchor="{anchor}">{s}</text>')
def line(x1, y1, x2, y2): a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="1.5"/>')
def rect(x, y, w, h, fill, stroke='#000', sw=1.5): a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def img(href, x, y, w, h): a(f'<image href="{href}" x="{x}" y="{y}" width="{w}" height="{h}"/>')
def table(x, y, title, w=210, arrow=True):
    if arrow: img(ARROW, x - 58, y + 3, 59, 47)
    rect(x, y, w, 56, HEAD); text(x + w / 2, y + 40, title, 32)
    cw, ch = w / 4, 30
    for r in range(4):
        for c in range(4):
            rect(x + c * cw, y + 56 + r * ch, cw, ch, CELL, '#333', 1.2)
def header_box(x, y, w, title, size=30, arrow=True):
    if arrow: img(ARROW, x - 58, y + 5, 59, 47)
    rect(x, y, w, 56, HEAD); text(x + w / 2, y + 39, title, size)
# page and title
rect(0, 0, W, H, '#fff', '#000', 2)
rect(0, 0, W, 95, HEAD, HEAD); text(W / 2, 68, 'Datalist', 60)
# component boxes
rect(40, 213, 580, 367, BOX); text(330, 555, 'Analytical components', 40, italic=True)
rect(650, 213, 725, 640, BOX); text(1012, 832, 'Spatial and temporal components', 40, italic=True)
rect(1405, 205, 440, 648, BOX); text(1625, 832, 'Trained models', 40, italic=True)
# Sheets branch
line(496, 95, 496, 233); line(210, 175, 1121, 175)
for xc in (210, 829, 1121): line(xc, 175, xc, 233)
text(527, 151, 'Sheets', 40, 'start', True)
table(105, 233, 'Numeric'); table(391, 233, 'Factor')
table(724, 233, 'Coords'); table(1016, 233, 'Temporal')
# Shapes branch
line(1240, 95, 1240, 498); line(925, 440, 1240, 440); line(925, 440, 925, 498)
text(1257, 151, 'Shapes', 40, 'start', True)
header_box(820, 498, 210, 'Base-Shape', 28); img(BASE, 820, 554, 211, 200)
header_box(1135, 498, 210, 'Layer-Shape', 28); img(LAYER, 1135, 554, 168, 173)
# Models branch
line(1625, 95, 1625, 290); line(1625, 445, 1625, 520)
text(1640, 151, 'Models', 40, 'start', True)
cards = [(290, 'Unsupervised', DOTS, ['SOM, k-Means', 'HC, DBSCAN']),
         (520, 'Supervised', READER, ['Random Forest,', 'kNN, SVM,', 'CART, ANN...'])]
for y, t, icon, lines in cards:
    rect(1450, y, 350, 52, HEAD, '#000', 1.5)
    img(GEAR_H, 1456, y + 3, 46, 46)
    text(1650, y + 37, t, 30)
    rect(1450, y + 52, 350, 113, '#dcdcdc', '#dcdcdc', 0)
    if icon is DOTS: img(DOTS, 1475, y + 72, 96, 68)
    else: img(READER, 1488, y + 66, 66, 76)
    for k, s_ in enumerate(lines):
        text(1582, y + (100 if len(lines) == 2 else 86) + k * 30, s_, 25, 'start')
# legend
img(ARROW_W, 108, 670, 59, 47); text(190, 707, 'User-provided', 40, 'start')
img(GEAR_W, 106, 743, 50, 50); text(190, 780, 'Model results', 40, 'start')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + ''.join(o) + '</svg>'
open(os.path.join(HERE, 'imesc-datalist.svg'), 'w', encoding='utf-8').write(svg)
html = os.path.join(HERE, 'fig.html')
open(html, 'w', encoding='utf-8').write(f'<html><body style="margin:0">{svg}</body></html>')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
png = os.path.join(HERE, 'imesc-datalist.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--window-size={W},{H}', '--force-device-scale-factor=1',
                f'--screenshot={png}', pathlib.Path(html).as_uri()], capture_output=True, timeout=60)
print(png, Image.open(png).size)
