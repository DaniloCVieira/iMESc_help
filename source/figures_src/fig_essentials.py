"""Fig. S6.1 (imesc-essentials.png) redrawn: model setup with the spatial, temporal and spatiotemporal
validations and the supervised algorithms grouped by family (as in the model selector)."""
import os, subprocess, pathlib, math
from PIL import Image, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
VER = r'C:\Windows\Fonts\verdana.ttf'
VERB = r'C:\Windows\Fonts\verdanab.ttf'


def tw(s, size, bold=False):
    return ImageFont.truetype(VERB if bold else VER, size).getlength(s)


# colours of the 2024 figure + two new ones
CELLBG, HEADBG, BX, BY, BN = '#f2f2f2', '#ececec', '#f4d7d7', '#ffe6d5', '#fff6d5'
BLUE, GRAY, THEAD, GREEN = '#aaccff', '#e6e6e6', '#b8b8b8', '#c6e9af'
COORD, TIME = '#d5c6f2', '#a6e0d6'
# columns and rows
C = dict(learn=(0, 250), prob=(250, 560), X=(560, 800), Y=(800, 1050), N=(1050, 1280), alg=(1280, 1700))
W = 1700
ROWS = {'u1': (180, 360), 'u2': (360, 540), 'u3': (540, 720), 'reg': (720, 900), 'cls': (900, 1080),
        'part': (1080, 1260), 'sp': (1260, 1440), 'tm': (1440, 1620), 'st': (1620, 1820)}
BOTTOM = ROWS['st'][1]
F = "font-family:Verdana,sans-serif"
o = []


def a(s):
    o.append(s)


def text(x, y, s, size=32, anchor='middle', bold=False, italic=False, fill='#000'):
    a(f'<text x="{x}" y="{y}" style="{F};font-size:{size}px;font-weight:{"bold" if bold else "normal"};'
      f'font-style:{"italic" if italic else "normal"}" fill="{fill}" text-anchor="{anchor}" dominant-baseline="middle">{s}</text>')


def rect(x, y, w, h, fill, stroke='none', sw=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def line(x1, y1, x2, y2, sw=1.2, c='#333'):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"/>')


def table(cx, y, title, ncol=4, w=172, cell=lambda r, c: GRAY, part=False, size=26):
    x = cx - w / 2
    rect(x, y, w, 46, THEAD, '#000', 1.2)
    text(cx, y + 24, title, size)
    cw = w / ncol
    for r in range(4):
        for c in range(ncol):
            rect(x + c * cw, y + 46 + r * 25, cw, 25, cell(r, c), '#000', 1)
    if part:
        px = x + w
        rect(px, y, 42, 46, GREEN, '#555', 1, '3 2')
        text(px + 21, y + 24, 'Part', 15, italic=True)
        for r in range(4):
            rect(px, y + 46 + r * 25, 42, 25, GREEN if r != 2 else GRAY, '#555', 1, '3 2')


def som(cx, cy):
    r = 18
    dx = 2 * r * math.cos(math.radians(30))
    for row in (-1, 0, 1):
        off = dx / 2 if row == 0 else 0
        for k in range(3):
            x = cx - dx + k * dx + off - dx / 4
            y = cy + row * r * 1.5
            pts = ' '.join(f'{x + r * math.sin(math.radians(60 * i)):.1f},{y + r * math.cos(math.radians(60 * i)):.1f}' for i in range(6))
            a(f'<polygon points="{pts}" fill="{BLUE}" stroke="#000" stroke-width="1"/>')


def mid(row):
    y0, y1 = ROWS[row]
    return (y0 + y1) / 2


def cx(col):
    x0, x1 = C[col]
    return (x0 + x1) / 2


def dash(col, row):
    text(cx(col), mid(row), '-', 32)


def note(col, row, s):
    text(cx(col), mid(row), s, 22, italic=True, fill='#555')


# backgrounds
rect(0, 0, W, BOTTOM, CELLBG)
rect(C['X'][0], 0, C['N'][1] - C['X'][0], 105, HEADBG)
for col, colour in (('X', BX), ('Y', BY), ('N', BN)):
    rect(C[col][0], 105, C[col][1] - C[col][0], BOTTOM - 105, colour)
# header
text(cx('learn'), 55, 'Learning', 34, bold=True)
text(cx('prob'), 55, 'Problem', 34, bold=True)
text((C['X'][0] + C['N'][1]) / 2, 55, 'User-selected Datalist', 34, bold=True)
text(cx('alg'), 55, 'Algorithm', 34, bold=True)
for col, t in (('X', 'Datalist X'), ('Y', 'Datalist Y'), ('N', 'Datalist...<tspan font-style="italic">n</tspan>')):
    rect(cx(col) - 105, 112, 210, 54, THEAD, '#000', 1.2)
    text(cx(col), 140, t, 32)
# grid lines
for x in (C['prob'][0], C['X'][0], C['alg'][0]):
    line(x, 0, x, BOTTOM)
line(0, 180, W, 180)
line(0, 720, W, 720)
for r in ('u1', 'u2'):
    line(C['X'][0], ROWS[r][1], C['alg'][1], ROWS[r][1])
for r in ('reg', 'cls', 'part', 'sp', 'tm'):
    line(C['prob'][0] if r in ('reg', 'cls') else C['prob'][0] + 60, ROWS[r][1], C['alg'][0], ROWS[r][1])
rect(0, 0, W, BOTTOM, 'none', '#000', 1.5)
# Learning / Problem
text(cx('learn'), 450, 'Unsupervised', 32)
text(cx('prob'), 450, 'Clustering', 32)
text(cx('learn'), (720 + BOTTOM) / 2, 'Supervised', 32)
text(cx('prob'), mid('reg'), 'Regression', 32)
text(cx('prob'), mid('cls'), 'Classification', 32)
# validation block in the Problem column: rotated label + one label per scheme
vx = C['prob'][0] + 30
vy = (ROWS['part'][0] + BOTTOM) / 2
line(C['prob'][0] + 60, ROWS['part'][0], C['prob'][0] + 60, BOTTOM)
a(f'<text x="{vx}" y="{vy}" style="{F};font-size:30px;font-style:italic" text-anchor="middle" dominant-baseline="middle" '
  f'transform="rotate(-90 {vx} {vy})">Validation</text>')
px = (C['prob'][0] + 60 + C['prob'][1]) / 2
for r, lines_ in (('part', ['Test', 'partition']), ('sp', ['Spatial', 'block CV']), ('tm', ['Temporal', 'block CV']),
                  ('st', ['Spatiotemporal', 'block CV'])):
    for k, s in enumerate(lines_):
        text(px, mid(r) + (k - (len(lines_) - 1) / 2) * 38, s, 28)
# Datalist cells
blue = lambda r, c: BLUE
table(cx('X'), 198, 'Numeric', cell=blue)
dash('Y', 'u1'); dash('N', 'u1')
rect(cx('X') - 86, 378, 172, 46, THEAD, '#000', 1.2)
text(cx('X'), 402, 'SOM', 26)
som(cx('X'), 478)
dash('Y', 'u2'); dash('N', 'u2')
for col in ('X', 'Y', 'N'):
    table(cx(col), 558, 'Numeric', cell=blue)
table(cx('X'), 738, 'Numeric', cell=blue)
table(cx('Y'), 738, 'Numeric', cell=lambda r, c: BLUE if c == 1 else GRAY)
dash('N', 'reg')
table(cx('X'), 918, 'Numeric', cell=blue)
table(cx('Y'), 918, 'Factor', cell=lambda r, c: BLUE if c == 1 else GRAY)
dash('N', 'cls')
# test partition: the Part column (Factor-Attribute of Y) leaves the test observations out of the training
table(cx('X'), 1098, 'Numeric', cell=lambda r, c: GRAY if r == 2 else BLUE)
table(cx('Y') - 21, 1098, 'Factor', part=True)
dash('N', 'part')
# spatial / temporal / spatiotemporal block CV: Coords and Temporal-Attribute of Datalist X
table(cx('X'), 1278, 'Coords', ncol=2, cell=lambda r, c: COORD)
note('Y', 'sp', 'Y as above'); dash('N', 'sp')
table(cx('X'), 1458, 'Temporal', ncol=3, cell=lambda r, c: TIME if c == 0 else GRAY)
note('Y', 'tm', 'Y as above'); dash('N', 'tm')
table(cx('X') - 58, 1665, 'Coords', ncol=2, w=106, cell=lambda r, c: COORD, size=20)
table(cx('X') + 58, 1665, 'Temporal', ncol=3, w=106, cell=lambda r, c: TIME if c == 0 else GRAY, size=20)
note('Y', 'st', 'Y as above'); dash('N', 'st')
# Algorithm column
ax = C['alg'][0] + 28
for r, items in (('u1', ['SOM,', 'HC,', 'K-Means,', 'DBSCAN']), ('u2', ['HC,', 'K-Means,', 'DBSCAN']), ('u3', ['Supersom*'])):
    for k, s in enumerate(items):
        text(ax, mid(r) + (k - (len(items) - 1) / 2) * 40, s, 32, 'start')
fam = [('Tree-based', ['rf', 'gbm', 'cforest', 'rpart', 'evtree']), ('Miscellaneous', ['nb', 'knn', 'xyf', 'glm']),
       ('Kernel', ['gaussprRadial', 'svmLinear', 'svmRadial', 'svmRadialCost']),
       ('Neural network', ['dnn', 'avNNet', 'nnet', 'pcaNNet', 'monmlp', 'mlpML']), ('Feature selection', ['rfGA'])]
maxw = C['alg'][1] - ax - 32
blocks = []
for name, ms in fam:
    ls, cur = [], ''
    for i, m in enumerate(ms):
        piece = m + (',' if i < len(ms) - 1 else '')
        trial = (cur + ' ' + piece).strip()
        if tw(trial, 28) > maxw and cur:
            ls.append(cur)
            cur = piece
        else:
            cur = trial
    ls.append(cur)
    blocks.append((name, ls))
n_lines = sum(1 + len(ls) for _, ls in blocks)
gap = 30
total = n_lines * 38 + gap * (len(blocks) - 1)
y = (720 + BOTTOM) / 2 - total / 2 + 19
for name, ls in blocks:
    text(ax, y, name, 29, 'start', bold=True)
    y += 38
    for s in ls:
        text(ax + 14, y, s, 28, 'start')
        y += 38
    y += gap
# legend
ly = BOTTOM + 40
leg = [(BLUE, 'Training data'), (GREEN, 'Partition reference (test observations in grey)'),
       (COORD, 'Coords used to build the spatial blocks'), (TIME, 'Time variable used to build the temporal blocks')]
for k, (colour, s) in enumerate(leg):
    rect(48, ly + k * 44 - 12, 44, 24, colour)
    text(108, ly + k * 44, s, 30, 'start')
text(48, ly + 4 * 44 + 6, '* Supersom can include <tspan font-style="italic">n</tspan> Numeric-Attribute', 30, 'start')
H = int(ly + 4 * 44 + 50)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
       f'<rect width="{W}" height="{H}" fill="#fff"/>' + ''.join(o) + '</svg>')
open(os.path.join(HERE, 'imesc-essentials.svg'), 'w', encoding='utf-8').write(svg)
html = os.path.join(HERE, 'fig_models.html')
open(html, 'w', encoding='utf-8').write(f'<html><body style="margin:0">{svg}</body></html>')
S = 1.2
png = os.path.join(HERE, 'imesc-essentials.png')
subprocess.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe", '--headless=new', '--disable-gpu', '--hide-scrollbars',
                f'--window-size={W},{H}', f'--force-device-scale-factor={S}', f'--screenshot={png}', pathlib.Path(html).as_uri()],
               capture_output=True, timeout=60)
print(png, Image.open(png).size)
