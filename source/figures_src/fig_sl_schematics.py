"""Schematics of how each supervised algorithm works (inst/www/sl-schematics/<model>.png), shown in the algorithm
help of the Supervised Algorithms module above the result figure made by fig_sl_algorithms.R.
Small computations use numpy here (toy trees, k-NN, naive Bayes, logistic regression, Gaussian process, boosting,
PCA, permutation test); the fits that need the R packages behind caret (rpart, kernlab, nnet, caret::avNNet, monmlp)
come from fig_sl_schematics_data.R, which this script runs with Rscript.
Usage: python fig_sl_schematics.py <outdir> [model ...]   (writes <outdir>/sl-schematics/<model>.png)
Inline SVG rendered by headless Chrome at 2x, cropped and quantized with PIL."""
import os, sys, json, math, subprocess, pathlib, tempfile, base64, io
import numpy as np
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
RSCRIPT = r"C:/Program Files/R/R-4.6.1/bin/Rscript.exe"

INK, MUTED, BORDER, BG = "#1f2a33", "#5f6b75", "#d5dde3", "#f6f8f9"
TEAL, ORANGE, ORANGE2 = "#05668D", "#E07A1F", "#FF8A2A"
REG_A, REG_B = "#cfe3ec", "#f8e0c8"
GREY, LIGHT, PT = "#aab7c0", "#e3e8ec", "#8a969f"
CLS = {"A": TEAL, "B": ORANGE}
W = 1000                      # page width at 1x
CW = 964                      # content width (padding 18 px each side)
ARW = 26                      # width of an arrow between panels
GAP = 20                      # width of a plain gap between panels
MODELS = ["rf", "gbm", "cforest", "rpart", "evtree", "nb", "knn", "xyf", "glm", "gaussprRadial", "svmLinear",
          "svmRadial", "svmRadialCost", "dnn", "avNNet", "nnet", "pcaNNet", "monmlp", "mlpML", "rfGA"]
R_MODELS = {"rpart", "svmLinear", "svmRadial", "svmRadialCost", "nnet", "avNNet", "monmlp"}


# ================================================================================================================
# SVG helpers
# ================================================================================================================
def T(x, y, s, size=12, anchor="start", col=INK, w=400, it=False, halo=None, extra=""):
    st = ' font-style="italic"' if it else ""
    h = (f' stroke="{halo}" stroke-width="3.5" stroke-linejoin="round" paint-order="stroke"' if halo else "")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{col}" '
            f'font-weight="{w}"{st}{h}{extra}>{s}</text>')


def L(x1, y1, x2, y2, col=MUTED, w=1.2, dash=None, mk=None, op=1, cap="butt"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{mk})"' if mk else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" '
            f'stroke-opacity="{op}" stroke-linecap="{cap}"{d}{m}/>')


def C(x, y, r, fill, stroke="white", sw=0.8, op=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}/>')


def R(x, y, w, h, fill, stroke="none", rx=4, sw=1, dash=None, op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
            f'fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def P(d, col=INK, w=1.5, fill="none", dash=None, mk=None, op=1, fop=1, join="round"):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{mk})"' if mk else ""
    return (f'<path d="{d}" stroke="{col}" stroke-width="{w}" fill="{fill}" fill-opacity="{fop}" '
            f'stroke-opacity="{op}" stroke-linejoin="{join}" stroke-linecap="round"{ds}{m}/>')


def poly(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def lin(d0, d1, r0, r1):
    return lambda v: r0 + (v - d0) * (r1 - r0) / (d1 - d0)


def star(x, y, r=7, fill=INK):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return P(poly(pts) + " z", col="white", w=1, fill=fill)


def twidth(s, size):
    """rough width of a text in IBM Plex Sans (tags removed)"""
    import re
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"&[a-z#0-9]+;", "x", s)
    return 0.56 * size * len(s)


def chip(x, y, txt, fill, col="white", size=11.5, w=600, pad=7, h=19, anchor="middle", stroke="none"):
    tw = twidth(txt, size) + 2 * pad
    x0 = x - tw / 2 if anchor == "middle" else x
    return (R(x0, y - h / 2, tw, h, fill, stroke=stroke, rx=5) +
            T(x0 + tw / 2, y + size * 0.36, txt, size, "middle", col, w)), tw


def mini_axes(x0, y0, xl, yl, ln=46):
    """small axis arrows in the lower-left corner (as in fig_smote.py)"""
    return (P(f"M{x0},{y0} H{x0 + ln} M{x0},{y0} V{y0 - ln}", MUTED, 1.2, mk="am") +
            T(x0 + 14, y0 - 5, xl, 11, col=MUTED, it=True) +
            T(0, 0, yl, 11, col=MUTED, it=True, extra=f' transform="translate({x0 + 11},{y0 - 14}) rotate(-90)"'))


CLIPN = [0]


def frame(w, h, inner, bg=BG):
    CLIPN[0] += 1
    n = CLIPN[0]
    mk = ""
    for mid, col in (("am", MUTED), ("ak", INK), ("at", TEAL), ("ao", ORANGE)):
        mk += (f'<marker id="{mid}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" '
               f'orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="{col}"/></marker>')
    border = (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{BORDER}"/>'
              if bg else "")
    fill = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{mk}'
            f'<clipPath id="cp{n}"><rect width="{w}" height="{h}" rx="8"/></clipPath></defs>'
            f'<g clip-path="url(#cp{n})">{fill}{inner}</g>{border}</svg>')


def scaler(xr, yr, box, equal=True):
    """data -> pixels inside box = (x0, y0, x1, y1); y upwards"""
    x0, y0, x1, y1 = box
    kx = (x1 - x0) / (xr[1] - xr[0])
    ky = (y1 - y0) / (yr[1] - yr[0])
    if equal:
        kx = ky = min(kx, ky)
    ox = x0 + ((x1 - x0) - kx * (xr[1] - xr[0])) / 2
    oy = y0 + ((y1 - y0) - ky * (yr[1] - yr[0])) / 2
    fx = lambda v: ox + kx * (v - xr[0])
    fy = lambda v: y1 - (oy - y0) - ky * (v - yr[0])
    return fx, fy, kx


def curve(xs, ys, fx, fy):
    return poly([(fx(a), fy(b)) for a, b in zip(xs, ys)])


# ---- trees ------------------------------------------------------------------------------------------------------
def tree_draw(t, x0, y0, w, h, fs=11, mode="label", leafw=None, edge_lab=False, num=None):
    """t: {'lab', 'sub', 'l', 'r', 'hl'} or leaf {'leaf', 'col', 'sub', 'hl'}; mode label or icon"""
    t = json.loads(json.dumps(t))     # a fresh copy: the same leaf dict may appear several times
    leaves = []

    def rec(n, d):
        n["_d"] = d
        if "l" in n:
            rec(n["l"], d + 1)
            rec(n["r"], d + 1)
            n["_x"] = (n["l"]["_x"] + n["r"]["_x"]) / 2
        else:
            n["_x"] = len(leaves)
            leaves.append(n)
    rec(t, 0)
    depth = max(1, max(n["_d"] for n in leaves))
    nl = len(leaves)
    X = lambda v: x0 + (v + 0.5) * w / nl
    Y = lambda d: y0 + d * h / depth
    edges, nodes = "", ""

    def rec2(n):
        nonlocal edges, nodes
        x, y = X(n["_x"]), Y(n["_d"])
        if "l" in n:
            for side, ch in (("l", n["l"]), ("r", n["r"])):
                cx, cy = X(ch["_x"]), Y(ch["_d"])
                hl = ch.get("ehl")
                edges += L(x, y, cx, cy, ORANGE if hl else GREY, 2.2 if hl else 1.3)
                if edge_lab and n["_d"] == 0:
                    mx, my = (x + cx) / 2, (y + cy) / 2
                    edges += T(mx + (-6 if side == "l" else 6), my - 3, "yes" if side == "l" else "no", 10.5,
                               "end" if side == "l" else "start", MUTED, halo=BG)
                rec2(ch)
            if mode == "icon":
                nodes += C(x, y, 4.2, ORANGE if n.get("hl") else MUTED, "white", 1)
            else:
                tw = twidth(n["lab"], fs) + 12
                stroke = ORANGE if n.get("hl") else "#b8c3cb"
                nodes += R(x - tw / 2, y - 10.5, tw, 21, "white", stroke, 5, 1.8 if n.get("hl") else 1.1)
                nodes += T(x, y + fs * 0.36, n["lab"], fs, "middle", INK, 600)
                if n.get("sub"):
                    nodes += T(x, y + 22, n["sub"], fs - 1.5, "middle", MUTED, halo=BG)
                if n.get("num"):
                    nodes += C(x - tw / 2 - 2, y - 10, 7.5, INK, "white", 1) + \
                        T(x - tw / 2 - 2, y - 6.2, n["num"], 10, "middle", "white", 700)
        else:
            col = n.get("col", CLS.get(n.get("leaf"), MUTED))
            if mode == "icon":
                nodes += R(x - 5, y - 5, 10, 10, col, "white" if not n.get("hl") else INK, 2,
                           1 if not n.get("hl") else 1.6)
            else:
                lw = leafw or max(22, twidth(n["leaf"], fs) + 10)
                nodes += R(x - lw / 2, y - 10.5, lw, 21, col, ORANGE if n.get("hl") else "none", 5,
                           2 if n.get("hl") else 1)
                nodes += T(x, y + fs * 0.36, n["leaf"], fs, "middle", "white", 700)
                if n.get("sub"):
                    nodes += T(x, y + 23, n["sub"], fs - 1.5, "middle", MUTED, halo=BG)
    rec2(t)
    return edges + nodes


# ---- networks ---------------------------------------------------------------------------------------------------
def net(layers, x0, x1, y0, y1, r=7, fills=None, drop=(), ecol="#b8c3cb", ew=0.9, eop=1, efun=None,
        spmax=26, stroke=None, glyph=None):
    """layers: units per layer; fills: colour per layer; drop: set of (layer, unit) shown as dropped out.
    efun(layer, a, b) -> (colour, width) for the edge from unit a of layer to unit b of layer + 1.
    Returns svg and the list of unit positions per layer."""
    nL = len(layers)
    xs = [x0 + i * (x1 - x0) / (nL - 1) for i in range(nL)]
    pos = []
    for i, n in enumerate(layers):
        sp = min(spmax, (y1 - y0) / max(n, 1))
        yc = (y0 + y1) / 2
        pos.append([(xs[i], yc + (k - (n - 1) / 2) * sp) for k in range(n)])
    s = ""
    for i in range(nL - 1):
        for a, (ax, ay) in enumerate(pos[i]):
            for b, (bx, by) in enumerate(pos[i + 1]):
                if (i, a) in drop or (i + 1, b) in drop:
                    continue
                col, wd = efun(i, a, b) if efun else (ecol, ew)
                s += L(ax, ay, bx, by, col, wd, op=eop)
    for i, layer in enumerate(pos):
        for k, (x, y) in enumerate(layer):
            if (i, k) in drop:
                s += C(x, y, r, "white", GREY, 1.2, dash="2.5 2")
                s += L(x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55, GREY, 1.1)
                s += L(x - r * 0.55, y + r * 0.55, x + r * 0.55, y - r * 0.55, GREY, 1.1)
            else:
                f = fills[i] if fills else "white"
                st = stroke[i] if stroke else ("white" if f != "white" else MUTED)
                s += C(x, y, r, f, st, 1.2)
                if glyph and glyph[i]:
                    s += P(f"M{x - r * 0.6:.1f},{y + r * 0.35:.1f} C{x - r * 0.05:.1f},{y + r * 0.35:.1f} "
                           f"{x + r * 0.05:.1f},{y - r * 0.35:.1f} {x + r * 0.6:.1f},{y - r * 0.35:.1f}",
                           "white" if f != "white" else INK, 1.3)
    return s, pos


def layer_labels(pos, labels, y, size=11.5, col=MUTED, it=True):
    return "".join(T(layer[0][0], y, lab, size, "middle", col, it=it) for layer, lab in zip(pos, labels) if lab)


# ---- data helpers -----------------------------------------------------------------------------------------------
def moons(n, noise, rng):
    t1 = rng.uniform(0, math.pi, n // 2)
    t2 = rng.uniform(0, math.pi, n // 2)
    x = np.r_[np.c_[np.cos(t1), np.sin(t1)], np.c_[1 - np.cos(t2), 0.5 - np.sin(t2)]]
    x = x + rng.normal(0, noise, x.shape)
    return x, np.array(["A"] * (n // 2) + ["B"] * (n // 2))


def truth(x):
    return np.sin(1.2 * x) + 0.15 * x


def gini_split(X, y, feats, minleaf):
    best = None
    n = len(y)
    for f in feats:
        o = np.argsort(X[:, f])
        xs, ys = X[o, f], (y[o] == "B").astype(float)
        cb = np.cumsum(ys)
        for i in range(minleaf, n - minleaf + 1):
            if xs[i - 1] == xs[min(i, n - 1)]:
                continue
            nl, nr = i, n - i
            pl, pr = cb[i - 1] / nl, (cb[-1] - cb[i - 1]) / nr
            g = nl * 2 * pl * (1 - pl) + nr * 2 * pr * (1 - pr)
            if best is None or g < best[0]:
                best = (g, f, (xs[i - 1] + xs[i]) / 2)
    return best


def grow_cls(X, y, d, maxd, mtry, rng, names, minleaf=5):
    nA, nB = int((y == "A").sum()), int((y == "B").sum())
    maj = "A" if nA >= nB else "B"
    if d == maxd or nA == 0 or nB == 0 or len(y) < 2 * minleaf:
        return {"leaf": maj}
    feats = sorted(rng.choice(X.shape[1], mtry, replace=False))
    b = gini_split(X, y, feats, minleaf)
    if b is None:
        return {"leaf": maj}
    _, f, cut = b
    f, cut = int(f), float(cut)
    m = X[:, f] < cut
    l = grow_cls(X[m], y[m], d + 1, maxd, mtry, rng, names, minleaf)
    r = grow_cls(X[~m], y[~m], d + 1, maxd, mtry, rng, names, minleaf)
    if "leaf" in l and "leaf" in r and l["leaf"] == r["leaf"]:
        return {"leaf": l["leaf"]}
    return {"lab": f"{names[f]} &lt; {cut:.2f}".replace("-", "&#8722;"), "f": f, "cut": cut,
            "sub": "{" + ", ".join(names[k] for k in feats) + "}", "l": l, "r": r}


def tree_predict(t, x):
    while "l" in t:
        t = t["l"] if x[t["f"]] < t["cut"] else t["r"]
    return t["leaf"]


def reg_tree(x, r, nsplit, minleaf):
    """best-first regression tree on one predictor (gbm: interaction.depth = number of splits)"""
    o = np.argsort(x)
    xs, rs = x[o], r[o]
    leaves = [(0, len(xs))]
    for _ in range(nsplit):
        best = None
        for li, (a, b) in enumerate(leaves):
            seg = rs[a:b]
            n = len(seg)
            if n < 2 * minleaf:
                continue
            cs, cs2 = np.cumsum(seg), np.cumsum(seg ** 2)
            tot = cs2[-1] - cs[-1] ** 2 / n
            for i in range(minleaf, n - minleaf + 1):
                if xs[a + i - 1] == xs[a + i]:
                    continue
                sl = cs2[i - 1] - cs[i - 1] ** 2 / i
                sr = (cs2[-1] - cs2[i - 1]) - (cs[-1] - cs[i - 1]) ** 2 / (n - i)
                gain = tot - sl - sr
                if best is None or gain > best[0]:
                    best = (gain, li, a + i)
        if best is None:
            break
        _, li, cut = best
        a, b = leaves.pop(li)
        leaves += [(a, cut), (cut, b)]
    leaves.sort()
    cuts = [(xs[a - 1] + xs[a]) / 2 for a, _ in leaves[1:]]
    means = [rs[a:b].mean() for a, b in leaves]
    return lambda q: np.array(means)[np.searchsorted(cuts, q)]


def png_data_uri(arr_rgb):
    im = Image.fromarray(arr_rgb.astype("uint8"), "RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def contour0(z, gx, gy, fx, fy, mask=None):
    """marching squares for the 0 level; z[j, i] at (gx[i], gy[j]); mask[j, i] False skips that cell"""
    segs = []
    ny, nx = z.shape
    for j in range(ny - 1):
        for i in range(nx - 1):
            if mask is not None and not mask[j, i]:
                continue
            c = [(gx[i], gy[j], z[j, i]), (gx[i + 1], gy[j], z[j, i + 1]),
                 (gx[i + 1], gy[j + 1], z[j + 1, i + 1]), (gx[i], gy[j + 1], z[j + 1, i])]
            pts = []
            for k in range(4):
                (xa, ya, va), (xb, yb, vb) = c[k], c[(k + 1) % 4]
                if (va > 0) != (vb > 0):
                    t = va / (va - vb)
                    pts.append((xa + t * (xb - xa), ya + t * (yb - ya)))
            for k in range(0, len(pts) - 1, 2):
                segs.append(f"M{fx(pts[k][0]):.1f},{fy(pts[k][1]):.1f} L{fx(pts[k + 1][0]):.1f},{fy(pts[k + 1][1]):.1f}")
    return " ".join(segs)


def region_image(z, gx, gy, fx, fy, scale=2):
    """decision regions as an embedded raster (bilinear upsampling of the decision values, then thresholded)"""
    x0, x1, y0, y1 = fx(gx[0]), fx(gx[-1]), fy(gy[-1]), fy(gy[0])
    wpx, hpx = int(round((x1 - x0) * scale)), int(round((y1 - y0) * scale))
    im = Image.fromarray(z[::-1].astype("float32"), "F").resize((wpx, hpx), Image.BILINEAR)
    a = np.array(im)
    rgb = np.where(a[..., None] > 0, np.array([248, 224, 200]), np.array([207, 227, 236]))
    return (f'<image href="{png_data_uri(rgb)}" x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" '
            f'height="{y1 - y0:.1f}" preserveAspectRatio="none"/>')


# ================================================================================================================
# figures: each returns (panels, joins, foot); panel = dict(t, p, w, h, svg); joins: "arrow" | "gap"
# ================================================================================================================
H = 232


def fig_rf(D):
    rng = np.random.RandomState(3)
    X2, y = moons(120, 0.25, rng)
    X = np.c_[X2, rng.normal(size=(120, 2))]
    names = ["x1", "x2", "x3", "x4"]
    # (a) bootstrap samples, 12 observations shown symbolically
    wa = 292
    cls12 = ["A", "B", "A", "A", "B", "A", "B", "B", "A", "A", "B", "A"]
    sa = T(12, 24, "training rows", 11.5, col=MUTED)
    sq = 18
    xa0 = 68

    def row(idx, y, fade=None):
        s = ""
        for k, i in enumerate(idx):
            x = xa0 + k * sq
            s += R(x, y, sq - 2.5, sq - 2.5, CLS[cls12[i]], rx=3, op=0.95)
            s += T(x + (sq - 2.5) / 2, y + 12.3, str(i + 1), 10, "middle", "white", 600)
        return s
    sa += row(range(12), 32)
    rs = np.random.RandomState(8)
    trees = []
    ya = 82
    for b in range(3):
        idx = sorted(rs.randint(0, 12, 12))
        oob = sorted(set(range(12)) - set(idx))
        sa += T(12, ya + 13, f"sample {b + 1}", 11.5, col=INK, w=600)
        sa += row(idx, ya)
        sa += T(xa0, ya + 32, "out-of-bag: " + ", ".join(str(i + 1) for i in oob), 10.5, col=MUTED)
        ya += 50
    sa += L(wa / 2, 56, wa / 2, 74, MUTED, 1.2, mk="am")
    # (b) trees grown on bootstrap samples with mtry = 2
    wb = 444
    sb = ""
    tw = wb / 3

    def nsplits(t):
        return 0 if "l" not in t else 1 + nsplits(t["l"]) + nsplits(t["r"])
    b = 0
    while len(trees) < 3:            # show trees with at least two splits (single-split trees say little)
        idx = rng.randint(0, 120, 120)
        t = grow_cls(X[idx], y[idx], 0, 2, 2, rng, names, minleaf=6)
        if nsplits(t) < 2:
            continue
        trees.append(t)
        sb += T(b * tw + tw / 2, 22, f"tree {b + 1}", 12, "middle", INK, 700)
        sb += tree_draw(t, b * tw + 2, 52, tw - 4, 116, fs=10.5, mode="label", leafw=24)
        if b:
            sb += L(b * tw, 14, b * tw, H - 34, LIGHT, 1)
        b += 1
    sb += T(wb / 2, H - 12, "{&#8230;}: the mtry = 2 predictors drawn at random for that split; left = yes",
            11, "middle", MUTED)
    # (c) the trees vote for a new observation
    wc = CW - wa - wb - 2 * ARW
    xs_new = None
    for i in range(120):
        p = [tree_predict(t, X[i]) for t in trees]
        if len(set(p)) == 2:
            xs_new, preds = X[i], p
            break
    if xs_new is None:
        preds = [tree_predict(t, X[0]) for t in trees]
    maj = max(set(preds), key=preds.count)
    sc = star(22, 32, 8) + T(36, 36, "new observation", 11.5, w=600)
    for b, p in enumerate(preds):
        yy = 66 + b * 28
        sc += L(22, 42, 22, yy, GREY, 1.1) + L(22, yy, 36, yy, GREY, 1.1)
        sc += T(42, yy + 4, f"tree {b + 1}", 11.5, col=MUTED)
        sc += chip(118, yy, p, CLS[p], size=11.5)[0]
    sc += L(14, 148, wc - 14, 148, LIGHT, 1)
    sc += T(14, 172, "majority vote:", 12, col=INK, w=700) + chip(140, 168, maj, CLS[maj])[0]
    sc += T(14, 190, f"{preds.count(maj)} of 3 trees", 11, col=MUTED)
    sc += T(14, 214, "regression: their mean", 11, col=MUTED)
    panels = [dict(t="(a) Bootstrap samples", p="rows drawn with replacement", w=wa, svg=sa),
              dict(t="(b) One tree per sample", p="each split: best of a random subset of predictors", w=wb, svg=sb),
              dict(t="(c) Combine", p="vote or average", w=wc, svg=sc)]
    return panels, ["arrow", "arrow"], None


def fig_gbm(D):
    rng = np.random.RandomState(4)
    x = np.sort(rng.uniform(0, 10, 70))
    y = truth(x) + rng.normal(0, 0.3, len(x))
    xg = np.linspace(0, 10, 300)
    nu, depth = 0.1, 3
    F, Fg = np.full(len(x), y.mean()), np.full(len(xg), y.mean())
    snaps = {}
    show = [0, 1, 10, 100]
    for m in range(0, 101):
        sub = np.sort(rng.choice(len(x), len(x) // 2, replace=False))
        r = y - F
        h = reg_tree(x[sub], r[sub], depth, 4)
        if m in show:
            snaps[m] = dict(Fg=Fg.copy(), r=r.copy(), hg=h(xg), sub=set(sub.tolist()),
                            rmse=float(np.sqrt(np.mean(r ** 2))))
        F, Fg = F + nu * h(x), Fg + nu * h(xg)
    wp = (CW - 3 * GAP) / 4
    panels = []
    titles = {0: "(a) Start: the mean", 1: "(b) After 1 tree", 10: "(c) After 10 trees", 100: "(d) After 100 trees"}
    for m in show:
        sn = snaps[m]
        fx = lin(0, 10, 12, wp - 10)
        fy = lin(-1.5, 2.9, 128, 12)
        s = T(10, 22, f"model F<tspan font-size='9' dy='3'>{m}</tspan>", 11.5, col=MUTED, it=True)
        s += "".join(C(fx(a), fy(b), 2.6, PT, "white", 0.5) for a, b in zip(x, y))
        s += P(curve(xg, sn["Fg"], fx, fy), TEAL, 2.4)
        # residuals and the next tree
        s += L(8, 138, wp - 8, 138, LIGHT, 1)
        gy = lin(-1.6, 1.6, 222, 152)
        s += L(fx(0), gy(0), fx(10), gy(0), GREY, 1, dash="3 3")
        for i, (a, rr) in enumerate(zip(x, sn["r"])):
            used = i in sn["sub"]
            s += L(fx(a), gy(0), fx(a), gy(rr), ORANGE, 1, op=0.55)
            s += C(fx(a), gy(rr), 2.3, ORANGE if used else "white", ORANGE if not used else "white",
                   0.9 if not used else 0.4)
        s += P(curve(xg, sn["hg"], fx, gy), INK, 1.6, dash="4 2.5")
        s += T(10, 156, "residuals y &#8722; F", 11, col=MUTED, it=True, halo=BG)
        panels.append(dict(t=titles[m], p=f"residual RMSE {sn['rmse']:.2f}", w=wp, svg=s))
    foot = ("Dashed: the next tree, fitted to the residuals of a random half of the data (filled dots) and added "
            "with weight shrinkage = 0.1: F<sub>m</sub> = F<sub>m&#8722;1</sub> + 0.1 &#183; tree<sub>m</sub>.")
    return panels, ["gap"] * 3, foot


def fig_cforest(D):
    rng = np.random.RandomState(12)
    n = 60
    yv = np.array(["A"] * 30 + ["B"] * 30)
    x1 = np.r_[rng.normal(-0.75, 0.65, 30), rng.normal(0.75, 0.65, 30)]
    x3 = rng.normal(0, 1, n)

    def stat(x, yy):
        a = (yy == "A").astype(float)
        T_ = (x * a).sum()
        mA = a.sum()
        E = mA * x.mean()
        V = mA * (n - mA) / (n - 1) * x.var()     # permutation variance of the linear statistic
        return abs(T_ - E) / math.sqrt(V)
    res = {}
    for nm, xv in (("x1", x1), ("x3", x3)):
        obs = stat(xv, yv)
        null = np.array([stat(xv, rng.permutation(yv)) for _ in range(2000)])
        p = (1 + (null >= obs).sum()) / 2001
        res[nm] = (obs, null, p)
    # (a) node data
    wa = 232
    sa = T(12, 22, "one node, 60 observations", 11.5, col=MUTED)
    fx = lin(-2.6, 2.6, 40, wa - 12)
    for k, (nm, xv) in enumerate((("x1", x1), ("x3", x3))):
        yb = 66 + k * 84
        sa += T(12, yb + 9, nm, 13, w=700, it=True)
        sa += L(36, yb + 24, wa - 10, yb + 24, GREY, 1)
        for cl, dy in (("A", 0), ("B", 14)):
            for v in xv[yv == cl]:
                sa += C(fx(v), yb + dy + rng.uniform(-3, 3), 3, CLS[cl], "white", 0.5, op=0.9)
    sa += T(12, H - 12, "mtry = 2 predictors drawn at random", 10.5, col=MUTED)
    # (b) permutation test
    wb = 250
    sb = ""
    for k, nm in enumerate(("x1", "x3")):
        obs, null, p = res[nm]
        y0, y1 = 30 + k * 98, 92 + k * 98
        fxh = lin(0, 7, 34, wb - 14)
        hist, edges = np.histogram(null, bins=np.arange(0, 7.01, 0.25))
        hy = lin(0, hist.max(), y1, y0 + 10)
        for c_, e in zip(hist, edges[:-1]):
            if c_:
                sb += R(fxh(e) + 0.5, hy(c_), fxh(0.25) - fxh(0) - 1, y1 - hy(c_), GREY, rx=0)
        sb += L(fxh(0), y1, fxh(7), y1, MUTED, 1)
        sb += L(fxh(obs), y0 + 2, fxh(obs), y1, ORANGE, 2.2)
        sb += T(12, y0 + 12, nm, 13, w=700, it=True)
        ptxt = "p &lt; 0.001" if p < 0.001 else f"p = {p:.2f}"
        xl = fxh(obs) - 5 if obs > 3.5 else wb - 14
        sb += T(xl, y0 + 12, f"T = {obs:.1f}", 11.5, "end", ORANGE, 700, halo=BG)
        sb += T(xl, y0 + 26, ptxt, 11.5, "end", INK, 600, halo=BG)
    sb += T(wb / 2, H - 26, "grey: statistic after permuting the classes", 10.5, "middle", MUTED)
    sb += T(wb / 2, H - 12, "orange: observed association", 10.5, "middle", MUTED)
    # (c) decision
    wc = 236
    sc = R(18, 22, wc - 36, 42, "white", "#b8c3cb", 6, 1.1)
    sc += T(wc / 2, 39, "strongest association", 11.5, "middle", INK, 600)
    sc += T(wc / 2, 54, "significant?", 11.5, "middle", INK, 600)
    sc += P(f"M{wc / 2 - 30},64 L{58},96", MUTED, 1.2, mk="am") + P(f"M{wc / 2 + 30},64 L{wc - 58},96", MUTED, 1.2, mk="am")
    sc += T(wc / 2 - 50, 84, "yes", 10.5, "end", MUTED) + T(wc / 2 + 50, 84, "no", 10.5, "start", MUTED)
    cut = gini_split(x1[:, None], yv, [0], 5)[2]
    sc += tree_draw({"lab": f"x1 &lt; {cut:.2f}".replace("-", "&#8722;"), "hl": True, "l": {"leaf": "A"}, "r": {"leaf": "B"}}, 8, 112, 104, 50,
                    fs=10.5, leafw=22)
    sc += T(60, 188, "split on x1", 11.5, "middle", INK, 600)
    sc += T(60, 202, "(best cut point)", 10.5, "middle", MUTED)
    sc += R(wc - 92, 102, 70, 21, MUTED, rx=5) + T(wc - 57, 116.5, "stop", 11, "middle", "white", 700)
    sc += T(wc - 57, 140, "terminal", 11, "middle", MUTED) + T(wc - 57, 154, "node", 11, "middle", MUTED)
    sc += T(wc / 2, H - 10, "caret default: statistic &gt; 1.28 (mincriterion)", 10, "middle", MUTED)
    # (d) forest
    wd = CW - wa - wb - wc - 3 * ARW
    sd = ""
    shapes = [{"l": {"l": {"leaf": "A"}, "r": {"leaf": "B"}}, "r": {"leaf": "B"}},
              {"l": {"leaf": "A"}, "r": {"l": {"leaf": "A"}, "r": {"leaf": "B"}}},
              {"l": {"l": {"leaf": "A"}, "r": {"leaf": "B"}}, "r": {"l": {"leaf": "B"}, "r": {"leaf": "A"}}}]
    for k, t in enumerate(shapes):
        sd += tree_draw(t, 10 + k * (wd - 20) / 3, 40, (wd - 20) / 3 - 4, 44, mode="icon")
    sd += T(wd / 2, 122, "&#8230; ntree = 500", 11.5, "middle", MUTED)
    sd += T(wd / 2, 150, "bootstrap samples", 11.5, "middle", INK)
    sd += T(wd / 2, 166, "+ mtry, as in rf", 11.5, "middle", INK)
    sd += T(wd / 2, 196, "vote / average", 12, "middle", INK, 700)
    panels = [dict(t="(a) Candidates", p="association with the classes?", w=wa, svg=sa),
              dict(t="(b) Permutation test", p="for each candidate predictor", w=wb, svg=sb),
              dict(t="(c) Split or stop", p="variable chosen by the test", w=wc, svg=sc),
              dict(t="(d) Forest", p="many such trees", w=wd, svg=sd)]
    return panels, ["arrow"] * 3, None


def fig_rpart(D):
    d = D["rpart"]
    X = np.array(d["X"])
    y = np.array(d["y"])
    nodes = {nd["id"]: nd for nd in d["nodes"]}
    # (a) partition
    wa = 290
    xr = (X[:, 0].min() - 0.15, X[:, 0].max() + 0.15)
    yr = (X[:, 1].min() - 0.15, X[:, 1].max() + 0.15)
    fx, fy, _ = scaler(xr, yr, (14, 12, wa - 14, H - 12), equal=False)
    rects, lines, nums = "", "", ""
    order = [i for i in sorted(nodes) if not nodes[i]["leaf"]]
    numlab = {i: str(k + 1) for k, i in enumerate(order)}

    def part(i, b):
        nonlocal rects, lines, nums
        nd = nodes[i]
        if nd["leaf"]:
            x0, x1, y0, y1 = b
            rects += R(fx(x0), fy(y1), fx(x1) - fx(x0), fy(y0) - fy(y1), REG_A if nd["cls"] == "A" else REG_B, rx=0)
            return
        c = nd["cut"]
        x0, x1, y0, y1 = b
        if nd["var"] == "x1":
            lines += L(fx(c), fy(y0), fx(c), fy(y1), INK, 1.6)
            nums += C(fx(c), fy((y0 + y1) / 2), 8, INK, "white", 1.2) + \
                T(fx(c), fy((y0 + y1) / 2) + 3.8, numlab[i], 10.5, "middle", "white", 700)
            lo, hi = (x0, c, y0, y1), (c, x1, y0, y1)
        else:
            lines += L(fx(x0), fy(c), fx(x1), fy(c), INK, 1.6)
            nums += C(fx((x0 + x1) / 2), fy(c), 8, INK, "white", 1.2) + \
                T(fx((x0 + x1) / 2), fy(c) + 3.8, numlab[i], 10.5, "middle", "white", 700)
            lo, hi = (x0, x1, y0, c), (x0, x1, c, y1)
        left, right = (lo, hi) if nd["left_lt"] else (hi, lo)
        part(2 * i, left)
        part(2 * i + 1, right)
    part(1, (xr[0], xr[1], yr[0], yr[1]))
    pts = "".join(C(fx(a), fy(b), 3, CLS[c], "white", 0.6) for (a, b), c in zip(X, y))
    sa = rects + pts + lines + nums + mini_axes(14, H - 14, "x1", "x2", 34)

    # (b) tree
    def build(i):
        nd = nodes[i]
        if nd["leaf"]:
            return {"leaf": nd["cls"], "sub": f"{nd['counts'][0]} / {nd['counts'][1]}"}
        op = "&lt;" if nd["left_lt"] else "&#8805;"
        return {"lab": f"{nd['var']} {op} {nd['cut']:.2f}".replace("-", "&#8722;"), "num": numlab[i], "l": build(2 * i), "r": build(2 * i + 1)}
    wb = 330
    sb = tree_draw(build(1), 16, 34, wb - 32, 130, fs=11.5, edge_lab=True, leafw=28)
    sb += T(wb / 2, H - 28, "leaf: predicted class; A / B training counts", 10.5, "middle", MUTED)
    sb += T(wb / 2, H - 13, "numbers: the order of the splits in (a)", 10.5, "middle", MUTED)
    # (c) cp table
    wc = CW - wa - wb - 2 * GAP
    cpt = np.array(d["cptable"])
    iu = d["i_use"] - 1
    k = len(cpt)
    px = lin(0, k - 1, 46, wc - 18)
    py = lin(0, 1.35, H - 40, 30)
    sc = ""
    for v in (0, 0.5, 1):
        sc += L(46, py(v), wc - 14, py(v), LIGHT, 1) + T(40, py(v) + 4, f"{v:g}", 10.5, "end", MUTED)
    thr = cpt[:, 3].min() + cpt[np.argmin(cpt[:, 3]), 4]
    sc += L(46, py(thr), wc - 14, py(thr), ORANGE, 1, dash="3 3", op=0.8)
    sc += P(poly([(px(i), py(v)) for i, v in enumerate(cpt[:, 2])]), GREY, 2)
    sc += P(poly([(px(i), py(v)) for i, v in enumerate(cpt[:, 3])]), ORANGE, 2.2)
    for i in range(k):
        sc += L(px(i), py(cpt[i, 3] - cpt[i, 4]), px(i), py(cpt[i, 3] + cpt[i, 4]), ORANGE, 1, op=0.7)
        sc += C(px(i), py(cpt[i, 2]), 3, GREY, "white", 0.6) + C(px(i), py(cpt[i, 3]), 3.4, ORANGE, "white", 0.6)
        sc += T(px(i), H - 26, f"{int(cpt[i, 1])}", 10.5, "middle", MUTED)
        sc += T(px(i), 20, f"{cpt[i, 0]:.2g}", 10, "middle", MUTED)
    sc += C(px(iu), py(cpt[iu, 3]), 8, "none", INK, 1.6)
    sc += T(px(iu), py(cpt[iu, 3]) - 26, f"keep {int(cpt[iu, 1])} splits", 11, "middle", INK, 700, halo=BG)
    sc += T(px(iu), py(cpt[iu, 3]) - 13, f"(cp = {cpt[iu, 0]:.2g})", 10.5, "middle", MUTED, halo=BG)
    sc += T((46 + wc) / 2, H - 10, "number of splits", 10.5, "middle", MUTED)
    sc += T(12, 20, "cp", 10.5, col=MUTED, it=True)
    sc += T(0, 0, "relative error", 10.5, "middle", MUTED, extra=f' transform="translate(14,{py(0.65):.1f}) rotate(-90)"')
    sc += T(wc - 16, py(1.12), "cross-validated", 11, "end", ORANGE, 600, halo=BG)
    sc += T(px(2) - 4, py(cpt[2, 2]) + 18, "training", 11, "end", MUTED, 600, halo=BG)
    panels = [dict(t="(a) Recursive binary splits", p="each split: one predictor, one cut", w=wa, svg=sa),
              dict(t="(b) The same model as a tree", p="Gini index chooses each split", w=wb, svg=sb),
              dict(t="(c) Pruning by cp", p="a split must improve the fit by &#8805; cp", w=wc, svg=sc)]
    return panels, ["gap", "gap"], None


def fig_evtree(D):
    A, B = {"leaf": "A"}, {"leaf": "B"}

    def t(l, r, **k):
        d = {"l": l, "r": r}
        d.update(k)
        return d
    pop = [t(A, t(A, B)), t(t(A, B), B), t(t(B, A), t(A, B)), t(A, B), t(t(A, t(B, A)), B), t(t(A, B), t(B, A))]
    costs = [41.8, 38.6, 44.1, 52.3, 47.0, 39.9]
    # (a) population
    wa = 236
    sa = ""
    for k, (tr, c) in enumerate(zip(pop, costs)):
        cx, cy = 14 + (k % 3) * 72, 30 + (k // 3) * 94
        sa += R(cx, cy - 12, 64, 80, "white", "#d5dde3", 6, 1)
        sa += tree_draw(tr, cx + 4, cy, 56, 38, mode="icon")
        sa += T(cx + 32, cy + 60, f"{c:.1f}", 11, "middle", MUTED)
    sa += T(wa / 2, H - 12, "ntrees = 100 random trees; number: cost", 10.5, "middle", MUTED)
    # (b) variation
    wb = 300
    sb = T(12, 24, "mutation", 12, w=700) + T(80, 24, "change a split, grow or prune", 10.5, col=MUTED)
    sb += tree_draw(t(t(A, B), B), 20, 44, 70, 40, mode="icon")
    sb += L(104, 64, 136, 64, MUTED, 1.3, mk="am")
    sb += tree_draw(t(t(A, B), t(B, A, hl=True, ehl=True)), 150, 44, 70, 40, mode="icon")
    sb += T(230, 70, "new split", 10.5, col=ORANGE, w=600)
    sb += L(10, 114, wb - 10, 114, LIGHT, 1)
    sb += T(12, 136, "crossover", 12, w=700) + T(86, 136, "swap subtrees of two parents", 10.5, col=MUTED)
    p1 = t(t(A, B, hl=True, ehl=True), B)
    p2 = t(A, t(t(B, A), A, hl=True, ehl=True))
    sb += tree_draw(p1, 10, 156, 58, 36, mode="icon") + T(39, 214, "parent 1", 10.5, "middle", MUTED)
    sb += tree_draw(p2, 74, 156, 58, 36, mode="icon") + T(103, 214, "parent 2", 10.5, "middle", MUTED)
    sb += L(144, 176, 170, 176, MUTED, 1.3, mk="am")
    sb += tree_draw(t(t(t(B, A), A, hl=True, ehl=True), B), 182, 156, 70, 36, mode="icon")
    sb += T(217, 214, "offspring", 10.5, "middle", MUTED)
    # (c) selection
    wc = 180
    sc = T(wc / 2, 26, "cost = error + &#945; &#215; size", 11.5, "middle", INK, 600)
    sc += tree_draw(t(t(A, B), B), 18, 60, 56, 36, mode="icon") + T(46, 124, "parent", 10.5, "middle", MUTED)
    sc += T(46, 140, "38.6", 12, "middle", INK, 600)
    sc += tree_draw(t(t(A, B), t(B, A)), 104, 60, 56, 36, mode="icon") + T(132, 124, "offspring", 10.5, "middle", MUTED)
    sc += T(132, 140, "35.2", 12, "middle", INK, 600)
    sc += R(100, 48, 64, 104, "none", TEAL, 6, 2)
    sc += T(wc / 2, 178, "keep the better one", 11.5, "middle", TEAL, 700)
    sc += T(wc / 2, 200, "larger &#945;: smaller trees", 10.5, "middle", MUTED)
    # (d) best tree
    wd = CW - wa - wb - wc - 3 * ARW
    best = t(t(A, t(B, A, ehl=False), lab="x1 &lt; 1.55"), t(A, B, lab="x1 &lt; &#8722;0.78"), lab="x2 &#8805; 0.12")
    best["l"] = {"lab": "x1 &lt; 1.55", "l": A, "r": B}
    sd = tree_draw(best, 6, 44, wd - 12, 100, fs=10.5, leafw=22)
    sd += T(wd / 2, 186, "one interpretable tree,", 10.5, "middle", MUTED)
    sd += T(wd / 2, 200, "splits chosen jointly", 10.5, "middle", MUTED)
    panels = [dict(t="(a) Population", p="candidate trees", w=wa, svg=sa),
              dict(t="(b) Variation", p="new candidate trees", w=wb, svg=sb),
              dict(t="(c) Selection", p="parent vs offspring", w=wc, svg=sc),
              dict(t="(d) Best tree", p="lowest cost at the end", w=wd, svg=sd)]
    foot = ("Steps (b) and (c) repeat on the population for many iterations (up to niterations = 10000; it stops "
            "earlier when the best tree no longer improves).")
    return panels, ["arrow"] * 3, foot


def gauss(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))


def fig_nb(D):
    rng = np.random.RandomState(6)
    XA = np.c_[rng.normal(-0.7, 0.55, 35), rng.normal(0.45, 0.5, 35)]
    XB = np.c_[rng.normal(0.7, 0.5, 35), rng.normal(-0.35, 0.55, 35)]
    mA, sA = XA.mean(0), XA.std(0, ddof=1)
    mB, sB = XB.mean(0), XB.std(0, ddof=1)
    xn = np.array([0.15, 0.25])
    # (a) scatter with the per-class densities of each predictor in the margins
    wa = 330
    box = (34, 66, 236, H - 14)
    fx, fy, _ = scaler((-2, 2), (-1.7, 1.9), box, equal=False)
    sa = "".join(C(fx(a), fy(b), 3, TEAL, "white", 0.6) for a, b in XA)
    sa += "".join(C(fx(a), fy(b), 3, ORANGE, "white", 0.6) for a, b in XB)
    g = np.linspace(-2, 2, 120)
    gy_ = np.linspace(-1.7, 1.9, 120)
    top = lin(0, 0.95, 58, 14)
    right = lin(0, 0.95, box[2] + 8, box[2] + 52)
    for m, s, col in ((mA, sA, TEAL), (mB, sB, ORANGE)):
        sa += P(poly([(fx(a), top(v)) for a, v in zip(g, gauss(g, m[0], s[0]))]), col, 2)
        sa += P(poly([(right(v), fy(b)) for b, v in zip(gy_, gauss(gy_, m[1], s[1]))]), col, 2)
    sa += L(fx(xn[0]), fy(xn[1]), fx(xn[0]), top(0), INK, 1, dash="3 3")
    sa += L(fx(xn[0]), fy(xn[1]), right(0), fy(xn[1]), INK, 1, dash="3 3")
    sa += L(box[0], top(0), box[2], top(0), GREY, 1) + L(right(0), box[1], right(0), box[3], GREY, 1)
    sa += star(fx(xn[0]), fy(xn[1]), 8)
    sa += T(box[2] + 10, 44, "p(x1 | class)", 11, "start", MUTED, it=True)
    sa += T(0, 0, "p(x2 | class)", 11, "middle", MUTED, it=True,
            extra=f' transform="translate({right(0) + 66},{(box[1] + box[3]) / 2:.1f}) rotate(90)"')
    sa += mini_axes(14, H - 14, "x1", "x2", 30)
    # (b) multiply
    wb = 320
    pA = 0.5 * gauss(xn[0], mA[0], sA[0]) * gauss(xn[1], mA[1], sA[1])
    pB = 0.5 * gauss(xn[0], mB[0], sB[0]) * gauss(xn[1], mB[1], sB[1])
    post = {"A": pA / (pA + pB), "B": pB / (pA + pB)}
    sb = T(wb / 2, 26, "P(class | x) &#8733; P(class) &#215; p(x1 | class) &#215; p(x2 | class)", 11.5, "middle",
           INK, 600)
    cols = [62, 124, 186, 252]
    for j, h_ in enumerate(["prior", "p(x1|&#183;)", "p(x2|&#183;)", "product"]):
        sb += T(cols[j], 58, h_, 11, "middle", MUTED, it=j in (1, 2))
    for i, (cl, m, s, pr) in enumerate((("A", mA, sA, pA), ("B", mB, sB, pB))):
        yy = 84 + i * 30
        sb += chip(24, yy, cl, CLS[cl])[0]
        vals = [0.5, gauss(xn[0], m[0], s[0]), gauss(xn[1], m[1], s[1]), pr]
        for j, v in enumerate(vals):
            sb += T(cols[j], yy + 4, f"{v:.2f}" if j < 3 else f"{v:.3f}", 12, "middle", INK, 600 if j == 3 else 400)
        for j in range(3):
            sb += T((cols[j] + cols[j + 1]) / 2, yy + 4, "&#215;" if j < 2 else "=", 12, "middle", MUTED)
    sb += L(14, 134, wb - 14, 134, LIGHT, 1)
    sb += T(14, 156, "posterior (normalised)", 11, col=MUTED)
    bx = lin(0, 1, 40, wb - 60)
    for i, cl in enumerate(("A", "B")):
        yy = 172 + i * 24
        sb += chip(24, yy, cl, CLS[cl])[0]
        sb += R(bx(0), yy - 7, bx(post[cl]) - bx(0), 14, CLS[cl], rx=2)
        sb += T(bx(post[cl]) + 6, yy + 4.5, f"{post[cl]:.2f}", 12, col=INK, w=700)
    win = max(post, key=post.get)
    sb += T(wb - 14, H - 10, f"&#8594; class {win}", 12, "end", CLS[win], 700)
    # (c) independence assumption
    wc = CW - wa - wb - 2 * ARW + ARW - GAP
    rng2 = np.random.RandomState(2)
    cov = np.array([[0.3, 0.24], [0.24, 0.3]])
    CA = rng2.multivariate_normal([-0.55, 0.45], cov, 40)
    CB = rng2.multivariate_normal([0.55, -0.45], cov, 40)
    fx2, fy2, _ = scaler((-2, 2), (-2, 2), (14, 12, wc - 14, H - 34), equal=True)
    sc = ""
    for Xc, col in ((CA, TEAL), (CB, ORANGE)):
        m, s = Xc.mean(0), Xc.std(0, ddof=1)
        for kk in (1, 2):
            th = np.linspace(0, 2 * math.pi, 80)
            sc += P(poly([(fx2(m[0] + kk * s[0] * math.cos(a)), fy2(m[1] + kk * s[1] * math.sin(a))) for a in th]) + " z",
                    col, 1.4, dash="4 3", op=0.9)
        sc += "".join(C(fx2(a), fy2(b), 3, col, "white", 0.6) for a, b in Xc)
    sc += T(wc / 2, H - 14, "dashed: the model ignores the correlation", 10.5, "middle", MUTED)
    sc += mini_axes(14, H - 30, "x1", "x2", 26)
    panels = [dict(t="(a) One density per predictor", p="for each class, x1 and x2 separately", w=wa, svg=sa),
              dict(t="(b) Multiply with the prior", p="for the new observation &#9733;", w=wb, svg=sb),
              dict(t="(c) The naive assumption", p="predictors independent within a class", w=wc, svg=sc)]
    return panels, ["arrow", "gap"], None


def fig_knn(D):
    rng = np.random.RandomState(1)
    XA = np.c_[rng.normal(-0.6, 0.6, 30), rng.normal(0.3, 0.55, 30)]
    XB = np.c_[rng.normal(0.8, 0.55, 26), rng.normal(-0.4, 0.55, 26)]
    X = np.r_[XA, XB]
    y = np.array(["A"] * 30 + ["B"] * 26)
    best = None
    for i in np.where(y == "B")[0]:
        for a in np.linspace(0, 2 * math.pi, 16, endpoint=False):
            q = X[i] + 0.2 * np.array([math.cos(a), math.sin(a)])
            if np.abs(q).max() > 1.2:
                continue
            d = np.sqrt(((X - q) ** 2).sum(1))
            o = np.argsort(d)
            if y[o[0]] != "B":
                continue
            nA = (y[o[:7]] == "A").sum()
            if nA >= 5 and (best is None or nA > best[0] or (nA == best[0] and d[o[6]] < best[3])):
                best = (nA, q, o, d[o[6]])
    _, q, o, _ = best
    d = np.sqrt(((X - q) ** 2).sum(1))

    def panel(k, w):
        fx, fy, kx = scaler((q[0] - 1.45, q[0] + 1.45), (q[1] - 1.1, q[1] + 1.1), (8, 8, w - 8, H - 8))
        s = "".join(C(fx(a), fy(b), 3.4, CLS[c], "white", 0.6, op=0.35 if j not in o[:k] else 1)
                    for j, ((a, b), c) in enumerate(zip(X, y)))
        rad = d[o[k - 1]] * kx + 6
        s += C(fx(q[0]), fy(q[1]), rad, "none", INK, 1.3, dash="5 3")
        s += "".join(L(fx(q[0]), fy(q[1]), fx(X[j, 0]), fy(X[j, 1]), INK, 1, op=0.7) for j in o[:k])
        s += "".join(C(fx(X[j, 0]), fy(X[j, 1]), 4.2, CLS[y[j]], "white", 1) for j in o[:k])
        s += star(fx(q[0]), fy(q[1]), 8.5)
        nA = int((y[o[:k]] == "A").sum())
        pred = "A" if nA > k - nA else "B"
        lab = f"votes: A = {nA}, B = {k - nA}"
        tw = 0.5 * 12 * len(lab)
        s += R(8, H - 34, tw + 64, 26, BG, rx=5, op=0.92)
        s += T(14, H - 16, lab, 12, col=INK) + T(tw + 22, H - 16, "&#8594;", 12, col=INK)
        s += chip(tw + 52, H - 21, pred, CLS[pred])[0]
        return s, pred
    wp = 300
    sa, pa = panel(1, wp)
    sb, pb = panel(7, wp)
    # (c) regression
    wc = CW - 2 * wp - 2 * GAP
    rr = np.random.RandomState(4)
    xr = np.sort(rr.uniform(0, 10, 55))
    yr = truth(xr) + rr.normal(0, 0.3, 55)
    xs = 4.4
    k = 5
    oo = np.argsort(np.abs(xr - xs))[:k]
    yhat = yr[oo].mean()
    fx = lin(0, 10, 14, wc - 12)
    fy = lin(-1.6, 2.8, H - 22, 14)
    sc = L(fx(xs), 14, fx(xs), H - 22, INK, 1, dash="3 3")
    lo, hi = xr[oo].min(), xr[oo].max()
    sc += R(fx(lo) - 4, 14, fx(hi) - fx(lo) + 8, H - 36, TEAL, rx=3, op=0.08)
    sc += "".join(C(fx(a), fy(b), 3.2, PT if j not in oo else TEAL, "white", 0.6, op=0.6 if j not in oo else 1)
                  for j, (a, b) in enumerate(zip(xr, yr)))
    sc += L(fx(lo) - 8, fy(yhat), fx(hi) + 8, fy(yhat), ORANGE, 2.4)
    sc += star(fx(xs), fy(yhat), 8, ORANGE)
    sc += T(fx(hi) + 12, fy(yhat) + 4, "&#375; = mean of the 5", 11.5, col=ORANGE, w=700, halo=BG)
    sc += T(fx(xs), H - 8, "new x", 11, "middle", MUTED, it=True)
    panels = [dict(t="(a) k = 1", p="the single nearest neighbour decides", w=wp, svg=sa),
              dict(t="(b) k = 7", p="majority vote of the 7 nearest", w=wp, svg=sb),
              dict(t="(c) Regression, k = 5", p="mean response of the k nearest", w=wc, svg=sc)]
    foot = "&#9733; new observation; dashed circle: its k nearest training observations (Euclidean distance on standardised predictors)."
    return panels, ["gap", "gap"], foot


def hexagon(cx, cy, r):
    return [(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3))
            for k in range(6)]


def fig_xyf(D):
    nx, ny, rr = 6, 4, 11
    sq3 = math.sqrt(3)
    SH, SQ = 0.55, 0.6                       # shear and vertical squash of the oblique view

    def tf(x, y, ox, oy):
        return ox + x + SH * y, oy + SQ * y

    def layer(ox, oy, colf, bmu=None, neigh=False, lab=""):
        s, cent = "", {}
        gw, gh = (nx - 0.5) * sq3 * rr + sq3 * rr, (ny - 1) * 1.5 * rr
        corners = [tf(-rr * 1.2, -rr * 1.3, ox, oy), tf(gw, -rr * 1.3, ox, oy),
                   tf(gw, gh + rr * 1.3, ox, oy), tf(-rr * 1.2, gh + rr * 1.3, ox, oy)]
        s += P(poly(corners) + " z", "#c3ccd3", 1, fill="white")
        for j in range(ny):
            for i in range(nx):
                cx, cy = i * sq3 * rr + (j % 2) * sq3 / 2 * rr, j * 1.5 * rr
                pts = [tf(a, b, ox, oy) for a, b in hexagon(cx, cy, rr * 0.94)]
                s += P(poly(pts) + " z", "white", 1, fill=colf(i, j))
                cent[(i, j)] = tf(cx, cy, ox, oy)
        if bmu:
            bx, by = cent[bmu]
            if neigh:
                s += (f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{2.6 * rr:.1f}" ry="{2.6 * rr * SQ:.1f}" fill="none" '
                      f'stroke="{INK}" stroke-width="1.1" stroke-dasharray="3 2"/>')
            s += (f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{rr * 1.05:.1f}" ry="{rr * 1.05 * SQ:.1f}" fill="none" '
                  f'stroke="{INK}" stroke-width="2.4"/>')
        s += T(corners[0][0] - 2, corners[0][1] - 6, lab, 12, col=INK, w=700)
        return s, cent

    def xcol(i, j):
        v = int(150 + 70 * (0.5 + 0.5 * math.sin(0.9 * i + 0.7 * j)))
        return f"rgb({v - 14},{v - 4},{v + 6})"

    def ycol(i, j):
        p = 1 / (1 + math.exp(-(1.35 * (i - 2.6) + 0.5 * (j - 1.5))))
        a, b = np.array([5, 102, 141]), np.array([224, 122, 31])
        c = (1 - p) * a + p * b
        return f"rgb({int(c[0])},{int(c[1])},{int(c[2])})"

    def xvec(x0, y0, vals):
        s = ""
        for k, v in enumerate(vals):
            s += R(x0 + k * 15, y0 + 34 - 30 * v, 11, 30 * v, "#7d8a94", rx=1.5)
            s += T(x0 + k * 15 + 5.5, y0 + 48, f"x{k + 1}", 10, "middle", MUTED, it=True)
        return s

    wp = (CW - GAP) / 2
    ox, oyX, oyY = 136, 50, 152
    xt = 328
    # (a) training
    bmu = (2, 1)
    sa = T(12, 22, "observation", 11.5, col=MUTED)
    sa += xvec(14, 40, [0.4, 0.8, 0.55, 0.25]) + T(80, 66, "X", 13, w=700, it=True)
    sa += chip(26, 172, "A 1", TEAL, size=10.5)[0] + chip(68, 172, "B 0", ORANGE, size=10.5)[0]
    sa += T(92, 176, "Y", 13, w=700, it=True)
    lx, cx_ = layer(ox, oyX, xcol, bmu, True, "X layer")
    ly, cy_ = layer(ox, oyY, ycol, bmu, True, "Y layer")
    sa += lx + ly
    sa += L(cx_[bmu][0], cx_[bmu][1] + 8, cy_[bmu][0], cy_[bmu][1] - 8, INK, 1.2, dash="3 3")
    sa += L(92, 62, 124, 62, MUTED, 1.3, mk="am") + L(106, 172, 130, 172, MUTED, 1.3, mk="am")
    sa += T(xt, 92, "best-matching neuron:", 11.5, col=INK, w=600)
    sa += T(xt, 111, "min (1 &#8722; w)&#183;d<tspan font-size='9' dy='3'>X</tspan><tspan dy='-3'> + w&#183;d</tspan>"
            "<tspan font-size='9' dy='3'>Y</tspan>", 12, col=INK)
    sa += T(xt, 129, "w = user.weights", 11, col=MUTED)
    sa += T(xt, 160, "it and its neighbours", 11, col=MUTED) + T(xt, 174, "(dashed) move towards", 11, col=MUTED)
    sa += T(xt, 188, "the observation in", 11, col=MUTED) + T(xt, 202, "both layers", 11, col=MUTED)
    # (b) prediction
    pb = (4, 2)
    sb = T(12, 22, "new observation", 11.5, col=MUTED)
    sb += xvec(14, 40, [0.7, 0.35, 0.9, 0.6]) + T(80, 66, "X", 13, w=700, it=True)
    sb += R(14, 162, 30, 19, "white", GREY, 5, 1, dash="3 2") + T(29, 175.5, "?", 12, "middle", MUTED, 700)
    sb += T(52, 176, "Y unknown", 10.5, col=MUTED)
    lx, cx_ = layer(ox, oyX, xcol, pb, False, "X layer")
    ly, cy_ = layer(ox, oyY, ycol, pb, False, "Y layer")
    sb += lx + ly
    sb += L(cx_[pb][0], cx_[pb][1] + 8, cy_[pb][0], cy_[pb][1] - 9, INK, 1.6, dash="3 3", mk="ak")
    sb += L(92, 62, 124, 62, MUTED, 1.3, mk="am")
    sb += T(xt, 62, "1. find the neuron", 11.5, col=INK, w=600) + T(xt + 15, 78, "with X only", 11, col=MUTED)
    sb += T(xt, 150, "2. read its Y codebook", 11.5, col=INK, w=600)
    sb += chip(xt + 30, 172, "A 0.12", TEAL, size=10.5)[0] + chip(xt + 90, 172, "B 0.88", ORANGE, size=10.5)[0]
    sb += T(xt, 200, "&#8594; class B", 12, col=ORANGE, w=700)
    sb += T(xt, 216, "(regression: the Y value)", 10.5, col=MUTED)
    panels = [dict(t="(a) Training: X and Y together", p="two layers on the same grid of neurons", w=wp, svg=sa),
              dict(t="(b) Prediction: X only", p="the Y layer gives the answer", w=wp, svg=sb)]
    return panels, ["gap"], None


def fig_glm(D):
    rng = np.random.RandomState(9)
    XA = np.c_[rng.normal(-0.6, 0.6, 30), rng.normal(-0.4, 0.6, 30)]
    XB = np.c_[rng.normal(0.6, 0.6, 30), rng.normal(0.4, 0.6, 30)]
    X = np.r_[XA, XB]
    yb = np.r_[np.zeros(30), np.ones(30)]
    Z = np.c_[np.ones(60), X]
    beta = np.zeros(3)
    for _ in range(25):
        p = 1 / (1 + np.exp(-Z @ beta))
        Wd = p * (1 - p)
        beta += np.linalg.solve(Z.T @ (Z * Wd[:, None]) + 1e-8 * np.eye(3), Z.T @ (yb - p))
    wa = 300
    fx, fy, _ = scaler((-2, 2), (-2, 2), (12, 10, wa - 12, H - 10))
    sa = ""
    for c in (-4, -2, 0, 2, 4):
        xs_ = np.array([-3, 3])
        ys_ = (c - beta[0] - beta[1] * xs_) / beta[2]
        sa += L(fx(xs_[0]), fy(ys_[0]), fx(xs_[1]), fy(ys_[1]), INK if c == 0 else GREY, 2 if c == 0 else 1,
                dash=None if c == 0 else "4 3")
    sa += "".join(C(fx(a), fy(b), 3.2, TEAL, "white", 0.6) for a, b in XA)
    sa += "".join(C(fx(a), fy(b), 3.2, ORANGE, "white", 0.6) for a, b in XB)
    for c in (-4, -2, 0, 2, 4):
        # label each line along a perpendicular through the lower right (empty) part of the panel
        bw_ = beta[1:]
        p0 = np.array([0.8, -1.3])
        t_ = (c - beta[0] - bw_ @ p0) / (bw_ @ bw_)
        q_ = p0 + t_ * bw_
        if -1.95 < q_[0] < 1.95 and -1.95 < q_[1] < 1.95:
            lab = f"&#951; = {c}".replace("-", "&#8722;")
            sa += T(fx(q_[0]), fy(q_[1]) + 4, lab, 11, "middle", INK if c == 0 else MUTED, 700 if c == 0 else 400,
                    halo=BG)
    sa += mini_axes(14, H - 14, "x1", "x2", 30)
    # (b) logit link
    wb = 340
    fe = lin(-7, 7, 46, wb - 14)
    fp = lin(0, 1, H - 34, 20)
    eta = Z @ beta
    sb = ""
    for v in (0, 0.5, 1):
        sb += L(46, fp(v), wb - 14, fp(v), LIGHT, 1) + T(40, fp(v) + 4, f"{v:g}", 10.5, "end", MUTED)
    sb += R(fe(0), fp(1), fe(7) - fe(0), fp(0) - fp(1), ORANGE, rx=0, op=0.07)
    sb += L(fe(0), fp(1), fe(0), fp(0), INK, 1, dash="3 3")
    g = np.linspace(-7, 7, 200)
    sb += P(poly([(fe(a), fp(1 / (1 + math.exp(-a)))) for a in g]), INK, 2.4)
    rj = np.random.RandomState(1)
    for e, t_ in zip(eta, yb):
        sb += C(fe(max(-6.8, min(6.8, e))), fp(t_) + (3 if t_ == 0 else -3) * rj.uniform(0.3, 1.6),
                2.8, ORANGE if t_ else TEAL, "white", 0.5, op=0.85)
    sb += T(fe(-6.6), fp(0.62), "p(B) = 1 / (1 + e<tspan font-size='9' dy='-5'>&#8722;&#951;</tspan><tspan dy='5'>)</tspan>",
            12, col=INK, w=600, halo=BG)
    sb += T(fe(0.3), fp(0.36), "p &gt; 0.5 &#8594; B", 11, col=ORANGE, w=700, halo=BG)
    sb += T((46 + wb) / 2, H - 10, "linear predictor &#951;", 10.5, "middle", MUTED, it=True)
    sb += T(0, 0, "probability", 10.5, "middle", MUTED, extra=f' transform="translate(14,{fp(0.5):.1f}) rotate(-90)"')
    # (c) identity link
    wc = CW - wa - wb - ARW - GAP
    rr = np.random.RandomState(3)
    xr = rr.uniform(0, 10, 35)
    yr = 0.8 + 0.3 * xr + rr.normal(0, 0.45, 35)
    b1, b0 = np.polyfit(xr, yr, 1)
    fx3 = lin(0, 10, 16, wc - 12)
    fy3 = lin(0, 4.6, H - 16, 14)
    sc = "".join(L(fx3(a), fy3(b), fx3(a), fy3(b0 + b1 * a), ORANGE, 1, op=0.5) for a, b in zip(xr, yr))
    sc += "".join(C(fx3(a), fy3(b), 3, PT, "white", 0.6) for a, b in zip(xr, yr))
    sc += L(fx3(0), fy3(b0), fx3(10), fy3(b0 + 10 * b1), TEAL, 2.4)
    sc += T(16, 26, "&#375; = &#951; = &#946;<tspan font-size='9' dy='3'>0</tspan><tspan dy='-3'> + &#946;</tspan>"
            "<tspan font-size='9' dy='3'>1</tspan><tspan dy='-3'>x</tspan>", 12, col=INK, w=600)
    sc += T(16, 44, "least squares (= maximum likelihood)", 10.5, col=MUTED)
    panels = [dict(t="(a) Linear predictor", p="&#951; = &#946;0 + &#946;1&#183;x1 + &#946;2&#183;x2; "
                   "lines of equal &#951;", w=wa, svg=sa),
              dict(t="(b) Logit link (two classes)", p="&#951; becomes a probability", w=wb, svg=sb),
              dict(t="(c) Identity link (regression)", p="&#951; is the prediction", w=wc, svg=sc)]
    return panels, ["arrow", "gap"], None


def fig_gp(D):
    rng = np.random.RandomState(5)
    # (a) kernel
    wa = 280
    fd = lin(0, 3, 48, wa - 14)
    fk = lin(0, 1, H - 34, 22)
    sa = ""
    for v in (0, 0.5, 1):
        sa += L(48, fk(v), wa - 14, fk(v), LIGHT, 1) + T(42, fk(v) + 4, f"{v:g}", 10.5, "end", MUTED)
    g = np.linspace(0, 3, 150)
    for sg, col, lx in ((0.3, TEAL, 2.2), (1.5, INK, 1.25), (8, ORANGE, 0.55)):
        sa += P(poly([(fd(a), fk(math.exp(-sg * a * a))) for a in g]), col, 2.2)
        sa += T(fd(lx) + 4, fk(math.exp(-sg * lx * lx)) - 6, f"&#963; = {sg:g}", 11, col=col, w=700, halo=BG)
    sa += T((48 + wa) / 2, H - 10, "distance &#8214;x &#8722; x&#8242;&#8214;", 10.5, "middle", MUTED)
    sa += T(0, 0, "similarity k", 10.5, "middle", MUTED, extra=f' transform="translate(14,{fk(0.5):.1f}) rotate(-90)"')
    # data with a gap
    x = np.sort(rng.uniform(0, 10, 34))
    x = x[(x < 5.4) | (x > 7.8)]
    y = truth(x) + rng.normal(0, 0.25, len(x))
    sg = 1.2
    k = lambda a, b: np.exp(-sg * (a[:, None] - b[None, :]) ** 2)
    sn2 = 0.06
    xg = np.linspace(0, 10, 300)
    Kinv = np.linalg.inv(k(x, x) + sn2 * np.eye(len(x)))
    ks = k(xg, x)
    mu = ks @ Kinv @ y
    var = 1 - np.einsum("ij,jk,ik->i", ks, Kinv, ks)
    sd = np.sqrt(np.maximum(var, 0))
    # (b) one prediction
    wb = 330
    fx = lin(0, 10, 14, wb - 12)
    fy = lin(-1.8, 2.8, H - 52, 14)
    xs = 2.2
    w_ = np.exp(-sg * (x - xs) ** 2)
    sb = ""
    gk = np.linspace(0, 10, 200)
    base = H - 18
    sb += P(poly([(fx(a), base - 26 * math.exp(-sg * (a - xs) ** 2)) for a in gk]) + f" L{fx(10):.1f},{base} L{fx(0):.1f},{base} z",
            TEAL, 1, fill=TEAL, fop=0.15)
    sb += L(fx(0), base, fx(10), base, GREY, 1)
    sb += T(wb - 14, base - 6, "similarity to x*", 10.5, "end", TEAL, 600, halo=BG)
    sb += L(fx(xs), 14, fx(xs), base, INK, 1, dash="3 3")
    for a, b, ww in zip(x, y, w_):
        sb += C(fx(a), fy(b), 2.4 + 3.2 * ww, TEAL if ww > 0.05 else PT, "white", 0.6, op=0.35 + 0.65 * ww)
    ys = float(np.interp(xs, xg, mu))
    sb += star(fx(xs), fy(ys), 8, ORANGE)
    sb += T(fx(xs) + 12, fy(ys) - 8, "&#375;(x*)", 12, col=ORANGE, w=700, halo=BG)
    sb += T(fx(xs), base + 13, "x*", 11, "middle", INK, it=True)
    # (c) posterior mean and band
    wc = CW - wa - wb - 2 * GAP
    fx3 = lin(0, 10, 14, wc - 12)
    fy3 = lin(-2.2, 3.0, H - 14, 14)
    band = poly([(fx3(a), fy3(m + 2 * s)) for a, m, s in zip(xg, mu, sd)] +
                [(fx3(a), fy3(m - 2 * s)) for a, m, s in list(zip(xg, mu, sd))[::-1]]) + " z"
    sc = P(band, TEAL, 0, fill=TEAL, fop=0.16)
    sc += P(curve(xg, truth(xg), fx3, fy3), MUTED, 1.2, dash="4 3")
    sc += P(curve(xg, mu, fx3, fy3), TEAL, 2.4)
    sc += "".join(C(fx3(a), fy3(b), 3, PT, "white", 0.6) for a, b in zip(x, y))
    sc += T(fx3(6.6), fy3(-1.95), "no data: wider band", 11, "middle", TEAL, 600, halo=BG)
    panels = [dict(t="(a) Radial kernel", p="k = exp(&#8722;&#963; &#8214;x &#8722; x&#8242;&#8214;&#178;)", w=wa, svg=sa),
              dict(t="(b) Prediction at a new x*", p="weighted by similarity to x* (circle size)", w=wb, svg=sb),
              dict(t="(c) A smooth function", p="posterior mean &#177; 2 SD; dashed: true function", w=wc, svg=sc)]
    return panels, ["gap", "gap"], None


def fig_svmlinear(D):
    d = D["svmlin"]

    def panel(X, y, fit, w, title_note):
        X = np.array(X)
        fx, fy, kx = scaler((-2.15, 2.15), (-1.85, 1.85), (6, 6, w - 6, H - 6))
        wv, b = np.array(fit["w"]), fit["b"]
        s = ""
        xs_ = np.array([-6, 6])

        def lp(c):
            return [(fx(a), fy((c + b - wv[0] * a) / wv[1])) for a in xs_]
        p1, m1 = lp(1), lp(-1)
        s += P(poly([p1[0], p1[1], m1[1], m1[0]]) + " z", "none", 0, fill="#e6ebef", fop=1)
        s += P(poly(p1), MUTED, 1.2, dash="5 3") + P(poly(m1), MUTED, 1.2, dash="5 3") + P(poly(lp(0)), INK, 2.2)
        sv = set(i - 1 for i in fit["sv"])
        f = X @ wv - b
        signA = np.sign(np.mean(f[np.array(y) == "A"]))
        nviol = 0
        for i, ((a, bb), c) in enumerate(zip(X, y)):
            yi = 1 if (c == "A") == (signA > 0) else -1
            viol = yi * f[i] < 1 - 1e-3
            nviol += viol
            s += C(fx(a), fy(bb), 3.6, CLS[c], "white", 0.7)
            if i in sv:
                s += C(fx(a), fy(bb), 7, "none", INK, 1.3)
        return s, len(sv), int(nviol)
    wp = (CW - 3 * GAP) / 4
    sa, nsv, _ = panel(d["sep"]["X"], d["sep"]["y"], d["sep"]["fit"], wp, "")
    # margin arrow on (a)
    wv, b = np.array(d["sep"]["fit"]["w"]), d["sep"]["fit"]["b"]
    fx, fy, kx = scaler((-2.15, 2.15), (-1.85, 1.85), (6, 6, wp - 6, H - 6))
    nrm = wv / np.dot(wv, wv)
    p0 = np.array([-0.2, (b + 0.2 * wv[0]) / wv[1]])         # a point on f = 0
    pa_, pb_ = p0 - nrm, p0 + nrm
    sa += L(fx(pa_[0]), fy(pa_[1]), fx(pb_[0]), fy(pb_[1]), ORANGE, 1.6, mk="ao")
    sa += L(fx(pb_[0]), fy(pb_[1]), fx(pa_[0]), fy(pa_[1]), ORANGE, 1.6, mk="ao")
    dl = np.array([wv[1], -wv[0]]) / np.linalg.norm(wv)
    dl = dl if dl[1] < 0 else -dl                       # along the boundary, downwards
    ml = p0 + 0.95 * dl
    sa += T(fx(ml[0]), fy(ml[1]) + 4, "margin", 11.5, "middle", ORANGE, 700, halo=BG)
    so = d["ovl"]
    sb, nsb, vb = panel(so["X"], so["y"], so["small"], wp, "")
    sc, nsc, vc = panel(so["X"], so["y"], so["large"], wp, "")
    # (d) eps-SVR
    r = D["svr"]
    fx4 = lin(0, 10, 12, wp - 10)
    fy4 = lin(-0.4, 4.2, H - 12, 12)
    xs_ = np.array([0, 10])
    yl = r["w"] * xs_ - r["b"]
    sd = P(poly([(fx4(0), fy4(yl[0] + r["eps"])), (fx4(10), fy4(yl[1] + r["eps"])), (fx4(10), fy4(yl[1] - r["eps"])),
                 (fx4(0), fy4(yl[0] - r["eps"]))]) + " z", "none", 0, fill="#e6ebef")
    sd += L(fx4(0), fy4(yl[0] + r["eps"]), fx4(10), fy4(yl[1] + r["eps"]), MUTED, 1.2, dash="5 3")
    sd += L(fx4(0), fy4(yl[0] - r["eps"]), fx4(10), fy4(yl[1] - r["eps"]), MUTED, 1.2, dash="5 3")
    sd += L(fx4(0), fy4(yl[0]), fx4(10), fy4(yl[1]), TEAL, 2.2)
    svs = set(i - 1 for i in r["sv"])
    for i, (a, b_) in enumerate(zip(r["x"], r["y"])):
        out = abs(b_ - (r["w"] * a - r["b"])) > r["eps"] + 1e-6
        sd += C(fx4(a), fy4(b_), 3.4, PT, "white", 0.6)
        if out:
            sd += L(fx4(a), fy4(b_), fx4(a), fy4(r["w"] * a - r["b"] + math.copysign(r["eps"], b_ - (r["w"] * a - r["b"]))),
                    ORANGE, 1.3)
    sd += T(12, 24, "errors &lt; &#949; ignored", 11, col=MUTED, halo=BG)
    sd += T(12, 40, "orange: penalised part", 11, col=ORANGE, halo=BG)
    panels = [dict(t="(a) Widest margin", p=f"{nsv} support vectors (circled) define it", w=wp, svg=sa),
              dict(t="(b) Small C (0.05)", p=f"wide margin, {vb} violations allowed", w=wp, svg=sb),
              dict(t="(c) Large C (100)", p=f"narrow margin, {vc} violations", w=wp, svg=sc),
              dict(t="(d) Regression", p="a tube of half-width &#949; around the line", w=wp, svg=sd)]
    return panels, ["gap"] * 3, None


def fig_svmradial(D, cost=False):
    d = D["svmrad"]
    wp = (CW - ARW - 2 * GAP) / 4
    # (a) 1-D, not separable
    xb = np.r_[np.linspace(-2.7, -1.6, 4), np.linspace(1.5, 2.6, 4)]
    xa = np.linspace(-0.9, 0.9, 6)
    fx = lin(-3, 3, 14, wp - 14)
    ya = 120
    sa = L(fx(-3), ya, fx(3), ya, GREY, 1.2)
    sa += "".join(C(fx(v), ya, 5, ORANGE, "white", 1) for v in xb) + "".join(C(fx(v), ya, 5, TEAL, "white", 1) for v in xa)
    for c_ in (-1.25, 1.2):
        sa += L(fx(c_), ya - 34, fx(c_), ya + 34, INK, 1.2, dash="3 3")
    sa += T(fx(0), ya - 44, "two cuts needed", 11.5, "middle", INK, 600)
    sa += T(wp / 2, ya + 62, "one straight cut cannot", 11, "middle", MUTED)
    sa += T(wp / 2, ya + 76, "separate A from B", 11, "middle", MUTED)
    sa += T(fx(2.9), ya + 18, "x", 11.5, "end", MUTED, it=True)
    # (b) lifted by a radial feature
    sg = 0.5
    fz = lin(0, 1, H - 30, 26)
    sb = L(fx(-3), fz(0), fx(3), fz(0), GREY, 1.2)
    sb += P(poly([(fx(v), fz(math.exp(-sg * v * v))) for v in np.linspace(-3, 3, 100)]), GREY, 1, dash="2 3")
    sb += R(fx(-3), fz(0.62), fx(3) - fx(-3), fz(0.38) - fz(0.62), "#e6ebef", rx=0)
    sb += L(fx(-3), fz(0.5), fx(3), fz(0.5), INK, 2)
    for v in xb:
        sb += L(fx(v), fz(0), fx(v), fz(math.exp(-sg * v * v)), ORANGE, 0.8, op=0.5) + C(fx(v), fz(math.exp(-sg * v * v)), 5, ORANGE, "white", 1)
    for v in xa:
        sb += L(fx(v), fz(0), fx(v), fz(math.exp(-sg * v * v)), TEAL, 0.8, op=0.5) + C(fx(v), fz(math.exp(-sg * v * v)), 5, TEAL, "white", 1)
    sb += T(14, 22, "z = exp(&#8722;&#963; x&#178;)", 11.5, col=INK, w=600)
    sb += T(wp - 12, fz(0.5) - 6, "a straight cut", 11, "end", INK, 600, halo=BG)
    sb += T(fx(2.9), fz(0) + 16, "x", 11.5, "end", MUTED, it=True)
    gx, gy = np.array(d["gx"]), np.array(d["gy"])
    X = np.array(d["X"])
    y = d["y"]

    def rad_panel(fit):
        z = np.array(fit["z"]).reshape(len(gy), len(gx))
        fx2, fy2, _ = scaler((gx[0], gx[-1]), (gy[0], gy[-1]), (0, 0, wp, H), equal=False)
        s = region_image(z, gx, gy, fx2, fy2)
        sv = set(i - 1 for i in fit["sv"])
        s += "".join(C(fx2(a), fy2(b), 3, CLS[c], "white", 0.6) for (a, b), c in zip(X, y))
        s += "".join(C(fx2(X[i, 0]), fy2(X[i, 1]), 5.6, "none", INK, 0.9) for i in sv)
        s += P(contour0(z, gx, gy, fx2, fy2), INK, 1.8)
        return s, len(sv)
    if not cost:
        sc, nc = rad_panel(d["s_small"])
        sd, nd = rad_panel(d["s_large"])
        tc, pc = "(c) &#963; = 0.5, C = 1", f"smooth boundary; {nc} support vectors"
        td, pd = "(d) &#963; = 25, C = 1", f"hugs the training points; {nd} SVs"
        sub_a = "the classes alternate along x"
        foot = ("Line: decision boundary; circled: support vectors. Larger &#963;: narrower kernel, more local "
                "boundary. Larger C: fewer margin violations, a closer fit.")
    else:
        sc, nc = rad_panel(d["c_small"])
        sd, nd = rad_panel(d["c_large"])
        tc, pc = f"(c) C = 0.25", f"&#963; = {d['sig_auto']:.2f} (sigest); wide margin, {nc} SVs"
        td, pd = f"(d) C = 256", f"same &#963;; fewer violations, {nd} SVs"
        sub_a = "the classes alternate along x"
        foot = ("&#963; is estimated from the data (kernlab::sigest) and kept fixed; only C is tuned. "
                "Line: decision boundary; circled: support vectors.")
    panels = [dict(t="(a) Not linearly separable", p=sub_a, w=wp, svg=sa),
              dict(t="(b) Kernel: a new dimension", p="similarity to a landmark lifts A", w=wp, svg=sb),
              dict(t=tc, p=pc, w=wp, svg=sc), dict(t=td, p=pd, w=wp, svg=sd)]
    return panels, ["arrow", "gap", "gap"], foot


def fig_dnn(D):
    INC, HID, HID2, OUT, REC = "#7d8a94", TEAL, "#0a8fbf", ORANGE, "#c3ccd3"
    wa = wb = 272
    sa, pos = net([4, 3, 4], 44, wa - 44, 44, H - 44, r=10, fills=[INC, HID, REC], stroke=["white", "white", MUTED],
                  drop={(1, 2)}, spmax=40)
    sa += layer_labels(pos, ["x", "h1", "x&#770;"], 26, 13)
    sa += T(pos[0][0][0], H - 14, "input", 11, "middle", MUTED) + T(pos[1][0][0], H - 14, "encode", 11, "middle", MUTED)
    sa += T(pos[2][0][0] - 8, H - 14, "reconstruction", 11, "middle", MUTED)
    sb, pos = net([3, 2, 3], 44, wb - 44, 44, H - 44, r=10, fills=[HID, HID2, REC], stroke=["white", "white", MUTED],
                  spmax=40)
    sb += layer_labels(pos, ["h1", "h2", "h&#770;1"], 26, 13)
    sb += T(pos[0][0][0] + 6, H - 14, "codes of (a)", 11, "middle", MUTED) + T(pos[1][0][0], H - 14, "encode", 11, "middle", MUTED)
    sb += T(pos[2][0][0] - 8, H - 14, "reconstruction", 11, "middle", MUTED)
    wc = CW - wa - wb - 2 * ARW

    def ef(i, a, b):
        return ((TEAL, 1.2) if i == 0 else (HID2, 1.2) if i == 1 else (OUT, 1.2))
    sc, pos = net([4, 3, 2, 1], 56, wc - 64, 40, H - 74, r=10, fills=[INC, HID, HID2, OUT], efun=ef,
                  drop={(0, 1), (1, 2)}, spmax=34)
    sc += layer_labels(pos, ["x", "h1", "h2", "y"], 24, 13)
    yl = H - 50
    sc += T((pos[0][0][0] + pos[1][0][0]) / 2, yl, "from (a)", 11, "middle", TEAL, 600)
    sc += T((pos[1][0][0] + pos[2][0][0]) / 2, yl, "from (b)", 11, "middle", HID2, 600)
    sc += T((pos[2][0][0] + pos[3][0][0]) / 2, yl, "new", 11, "middle", OUT, 600)
    sc += L(wc - 40, H - 30, 40, H - 30, INK, 1.4, mk="ak")
    sc += T(wc / 2, H - 12, "fine-tune all weights by back-propagation", 11, "middle", INK, 600)
    panels = [dict(t="(a) Pre-train layer 1", p="autoencoder: reconstruct the inputs", w=wa, svg=sa),
              dict(t="(b) Pre-train layer 2", p="reconstruct the codes of layer 1", w=wb, svg=sb),
              dict(t="(c) Stack and fine-tune", p="add the output; train on the response", w=wc, svg=sc)]
    foot = ("Crossed, dashed units: switched off at random during training (dropout: visible_dropout for inputs, "
            "hidden_dropout for hidden units).")
    return panels, ["arrow", "arrow"], foot


DECAY = 0.01


def fig_nnet(D):
    d = D["nnet"]
    rng = np.random.RandomState(4)
    Wt = [rng.normal(0, 1, (3, 4)), rng.normal(0, 1, (4, 1))]
    wa = 300

    def ef(i, a, b):
        v = Wt[i][a, b]
        return (TEAL if v > 0 else ORANGE, 0.6 + 1.6 * min(abs(v), 1.8))
    sa, pos = net([3, 4, 1], 50, wa - 50, 34, H - 40, r=11, fills=["#7d8a94", "white", INK],
                  stroke=["white", INK, "white"], efun=ef, spmax=40, glyph=[False, True, False])
    sa += layer_labels(pos, ["inputs", "hidden (size = 4)", "output"], 22, 11)
    for k, (x, y) in enumerate(pos[0]):
        sa += T(x - 16, y + 4, f"x{k + 1}", 12, "end", INK, it=True)
    sa += T(pos[2][0][0] + 16, pos[2][0][1] + 4, "&#375;", 13, col=INK, it=True)
    sa += T(wa / 2, H - 22, "edge width: |weight|", 10.5, "middle", MUTED)
    sa += T(wa / 2, H - 8, "teal positive, orange negative", 10.5, "middle", MUTED)
    # (b) one hidden unit
    wb = 280
    sb = T(wb / 2, 30, "h = &#963;(b + w<tspan font-size='9' dy='3'>1</tspan><tspan dy='-3'>x1 + w</tspan>"
           "<tspan font-size='9' dy='3'>2</tspan><tspan dy='-3'>x2 + w</tspan><tspan font-size='9' dy='3'>3</tspan>"
           "<tspan dy='-3'>x3)</tspan>", 12.5, "middle", INK, 600)
    fz = lin(-6, 6, 30, wb - 16)
    fs = lin(0, 1, H - 34, 56)
    for v in (0, 0.5, 1):
        sb += L(30, fs(v), wb - 16, fs(v), LIGHT, 1) + T(24, fs(v) + 4, f"{v:g}", 10.5, "end", MUTED)
    g = np.linspace(-6, 6, 120)
    sb += P(poly([(fz(a), fs(1 / (1 + math.exp(-a)))) for a in g]), INK, 2.4)
    sb += T((30 + wb) / 2, H - 12, "weighted sum of the inputs", 10.5, "middle", MUTED)
    sb += T(fz(-5.5), fs(0.82), "sigmoid", 11.5, col=INK, w=600)
    sb += T(fz(-5.5), fs(0.82) + 15, "&#963;(z) = 1 / (1 + e<tspan font-size='8.5' dy='-5'>&#8722;z</tspan><tspan dy='5'>)</tspan>", 11, col=MUTED)
    # (c) decay
    wc = CW - wa - wb - 2 * GAP
    xg = np.array(d["xg"])
    fx = lin(0, 10, 12, wc - 10)
    fy = lin(-1.8, 2.9, H - 12, 12)
    sc = P(curve(xg, d["truth"], fx, fy), MUTED, 1.1, dash="4 3")
    sc += "".join(C(fx(a), fy(b), 3, PT, "white", 0.6) for a, b in zip(d["x"], d["y"]))
    sc += P(curve(xg, np.clip(d["d0"], -1.8, 2.9), fx, fy), ORANGE, 2)
    kd = d["decays"].index(DECAY)
    sc += P(curve(xg, d["dd"][kd], fx, fy), TEAL, 2.4)
    sc += R(10, 10, 128, 40, BG, rx=4, op=0.9)
    sc += L(16, 22, 34, 22, ORANGE, 2) + T(40, 26, "decay = 0", 11, col=ORANGE, w=700)
    sc += L(16, 40, 34, 40, TEAL, 2.4) + T(40, 44, f"decay = {DECAY:g}", 11, col=TEAL, w=700)
    panels = [dict(t="(a) One hidden layer", p="weights fitted from random starting values", w=wa, svg=sa),
              dict(t="(b) A hidden unit", p="a sigmoid of a weighted sum", w=wb, svg=sb),
              dict(t="(c) Weight decay", p="penalty on large weights: smoother fit (size = 12)", w=wc, svg=sc)]
    return panels, ["gap", "gap"], None


def small_nets(n, x0, y0, w, hgt, layers, labels, r=5.5, outcols=None, sub=None):
    s = ""
    cw = w / n
    for k in range(n):
        rng = np.random.RandomState(k + 3)
        Wk = [rng.normal(0, 1, (layers[i], layers[i + 1])) for i in range(len(layers) - 1)]

        def ef(i, a, b):
            v = Wk[i][a, b]
            return (TEAL if v > 0 else ORANGE, 0.5 + 1.0 * min(abs(v), 1.6))
        oc = outcols[k] if outcols else INK
        sn, _ = net(layers, x0 + k * cw + 9, x0 + (k + 1) * cw - 9, y0, y0 + hgt, r=r,
                    fills=["#7d8a94"] + ["white"] * (len(layers) - 2) + [oc],
                    stroke=["white"] + [INK] * (len(layers) - 2) + ["white"], efun=ef, spmax=17)
        s += sn + T(x0 + (k + 0.5) * cw, y0 + hgt + 18, labels[k], 11, "middle", MUTED)
        if sub:
            s += T(x0 + (k + 0.5) * cw, y0 + hgt + 32, sub[k], 11, "middle", MUTED)
    return s


PAL5 = ["#5b8db8", "#8E5EA2", "#4f9d69", "#c9a227", "#b55d5d"]


def fig_avnnet(D):
    d = D["avnnet"]
    wa = 290
    seeds = d["seeds"]
    sa = small_nets(5, 6, 38, wa - 12, 62, [1, 3, 1], ["seed"] * 5, outcols=PAL5, sub=[str(s) for s in seeds])
    sa += T(wa / 2, 22, "repeats = 5 networks, size = 3", 11.5, "middle", INK, 600)
    sa += L(14, 146, wa - 14, 146, LIGHT, 1)
    sa += T(wa / 2, 166, "same data, different random", 11, "middle", MUTED)
    sa += T(wa / 2, 180, "starting weights", 11, "middle", MUTED)
    sa += T(wa / 2, 204, "bag = TRUE: each network on", 11, "middle", MUTED)
    sa += T(wa / 2, 218, "a bootstrap sample (optional)", 11, "middle", MUTED)
    xg = np.array(d["xg"])
    wb = (CW - wa - 2 * ARW) / 2
    fx = lin(0, 10, 12, wb - 10)
    fy = lin(-1.8, 2.9, H - 12, 12)
    pal = PAL5
    sb = "".join(C(fx(a), fy(b), 2.2, PT, "white", 0.4, op=0.55) for a, b in zip(d["x"], d["y"]))
    for k, m in enumerate(d["members"]):
        sb += P(curve(xg, m, fx, fy), pal[k], 1.8, op=0.95)
    sc = "".join(C(fx(a), fy(b), 2.2, PT, "white", 0.4, op=0.55) for a, b in zip(d["x"], d["y"]))
    for k, m in enumerate(d["members"]):
        sc += P(curve(xg, m, fx, fy), pal[k], 1, op=0.35)
    sc += P(curve(xg, d["truth"], fx, fy), MUTED, 1.2, dash="4 3")
    sc += P(curve(xg, d["mean"], fx, fy), TEAL, 2.8)
    sc += T(12, 24, "average", 12, "start", TEAL, 700, halo=BG)
    sc += T(12, 40, "dashed: true function", 11, "start", MUTED, halo=BG)
    panels = [dict(t="(a) Several nnets", p="one per random start", w=wa, svg=sa),
              dict(t="(b) Five different fits", p="each start ends in a different solution", w=wb, svg=sb),
              dict(t="(c) Average the predictions", p="less dependent on the random start", w=wb, svg=sc)]
    return panels, ["arrow", "arrow"], None


def fig_pcannet(D):
    rng = np.random.RandomState(0)
    n, p = 80, 8
    F = rng.normal(size=(n, 3)) * np.array([1.4, 0.9, 0.5])      # 8 predictors driven by 3 latent factors
    load = rng.uniform(-0.4, 0.4, (p, 3))
    for j in range(p):
        load[j, j % 3] = rng.uniform(0.7, 1)
    X = F @ load.T + rng.normal(0, 0.12, (n, p))
    Xs = (X - X.mean(0)) / X.std(0, ddof=1)
    cr = np.corrcoef(Xs.T)
    np.fill_diagonal(cr, 0)
    i1, i2 = np.unravel_index(np.argmax(np.abs(cr)), cr.shape)
    i1, i2 = min(i1, i2), max(i1, i2)
    Xs = np.c_[Xs[:, [i1, i2]], np.delete(Xs, [i1, i2], axis=1)]
    U, S, Vt = np.linalg.svd(Xs, full_matrices=False)
    ve = S ** 2 / (S ** 2).sum()
    cum = np.cumsum(ve)
    keep = int(np.searchsorted(cum, 0.99) + 1)
    # (a) correlated predictors
    wa = 270
    fx, fy, kx = scaler((-2.8, 2.8), (-2.8, 2.8), (40, 10, wa - 10, H - 30))
    sa = "".join(C(fx(a), fy(b), 3, "#7d8a94", "white", 0.6) for a, b in Xs[:, :2])
    c2 = np.cov(Xs[:, :2].T)
    ev, evec = np.linalg.eigh(c2)
    for j, (lab, col) in enumerate((("PC2", ORANGE), ("PC1", TEAL))):
        v = evec[:, j] * (math.sqrt(ev[j]) * 2 if j else 0.8)      # PC2 drawn with a fixed length
        sa += L(fx(0), fy(0), fx(v[0]), fy(v[1]), col, 2.6, mk="at" if j else "ao")
        sa += T(fx(v[0] * 1.12) + (4 if v[0] > 0 else -4), fy(v[1] * 1.12) - 2, lab, 12, "start" if v[0] > 0 else "end", col, 700, halo=BG)
    sa += mini_axes(14, H - 14, f"x{i1 + 1}", f"x{i2 + 1}", 30)
    sa += T(wa - 12, H - 12, f"2 of the {p} predictors", 11, "end", MUTED, halo=BG)
    # (b) scree
    wb = 300
    fb = lin(0, p, 48, wb - 14)
    fv = lin(0, 1, H - 34, 24)
    sb = ""
    for v in (0, 0.5, 1):
        sb += L(48, fv(v), wb - 14, fv(v), LIGHT, 1) + T(42, fv(v) + 4, f"{v:g}", 10.5, "end", MUTED)
    bw = fb(1) - fb(0)
    for j in range(p):
        col = TEAL if j < keep else GREY
        sb += R(fb(j) + 4, fv(ve[j]), bw - 8, fv(0) - fv(ve[j]), col, rx=2)
        sb += T(fb(j) + bw / 2, H - 20, f"{j + 1}", 10.5, "middle", INK if j < keep else MUTED)
    sb += P(poly([(fb(j) + bw / 2, fv(c)) for j, c in enumerate(cum)]), INK, 1.6)
    sb += "".join(C(fb(j) + bw / 2, fv(c), 3, INK, "white", 0.8) for j, c in enumerate(cum))
    sb += L(48, fv(0.99), wb - 14, fv(0.99), ORANGE, 1.2, dash="4 3")
    sb += T(wb - 16, fv(0.99) + 14, "thresh = 99%", 11, "end", ORANGE, 700, halo=BG)
    sb += T(fb(2.6), fv(0.62), "cumulative variance", 11, col=INK, w=600, halo=BG)
    sb += T(fb(2.6), fv(0.62) + 15, f"keep {keep} components", 11, col=TEAL, w=700, halo=BG)
    sb += T(0, 0, "share of variance", 10.5, "middle", MUTED, extra=f' transform="translate(14,{fv(0.5):.1f}) rotate(-90)"')
    sb += T((48 + wb) / 2, H - 6, "component", 10.5, "middle", MUTED)
    # (c) nnet on components
    wc = CW - wa - wb - 2 * ARW
    sc, pos = net([keep, 4, 1], 70, wc - 60, 34, H - 34, r=10, fills=[TEAL, "white", INK],
                  stroke=["white", INK, "white"], spmax=34, glyph=[False, True, False])
    for k, (x, y) in enumerate(pos[0]):
        sc += T(x - 16, y + 4, f"PC{k + 1}", 11.5, "end", TEAL, 700)
    sc += T(pos[2][0][0] + 16, pos[2][0][1] + 4, "&#375;", 13, col=INK, it=True)
    sc += layer_labels(pos, ["components", "hidden (size)", ""], 20, 11)
    sc += T(wc / 2, H - 10, "an ordinary nnet, with decay", 10.5, "middle", MUTED)
    panels = [dict(t="(a) Correlated predictors", p="centred and scaled", w=wa, svg=sa),
              dict(t="(b) Principal components", p="ordered by the variance they explain", w=wb, svg=sb),
              dict(t="(c) Network on the components", p="the original predictors are not used", w=wc, svg=sc)]
    return panels, ["arrow", "arrow"], None


def fig_monmlp(D):
    d = D["monmlp"]
    wa = 290
    sa = small_nets(5, 6, 38, wa - 12, 62, [1, 4, 1], [f"start {k + 1}" for k in range(5)], outcols=PAL5)
    sa += T(wa / 2, 22, "n.ensemble = 5, hidden1 = 4", 11.5, "middle", INK, 600)
    sa += L(14, 146, wa - 14, 146, LIGHT, 1)
    sa += T(wa / 2, 166, "same data, different random", 11, "middle", MUTED)
    sa += T(wa / 2, 180, "starting weights", 11, "middle", MUTED)
    sa += T(wa / 2, 206, "hidden units: tanh", 11, "middle", MUTED)
    xg = np.array(d["xg"])
    wb = (CW - wa - ARW - GAP) / 2
    fx = lin(0, 10, 12, wb - 10)
    fy = lin(-1.8, 2.9, H - 12, 12)
    sb = "".join(C(fx(a), fy(b), 2.2, PT, "white", 0.4, op=0.55) for a, b in zip(d["x"], d["y"]))
    for k, m in enumerate(d["members"]):
        sb += P(curve(xg, m, fx, fy), PAL5[k], 1.2, op=0.8)
    sb += P(curve(xg, d["mean"], fx, fy), TEAL, 2.8)
    sb += T(12, 24, "ensemble mean", 12, "start", TEAL, 700, halo=BG)
    sb += T(12, 40, "thin: the 5 networks", 11, "start", MUTED, halo=BG)
    fy2 = lin(-0.9, 3.6, H - 12, 12)
    sc = "".join(C(fx(a), fy2(b), 2.4, PT, "white", 0.4, op=0.6) for a, b in zip(d["xm"], d["ym"]))
    sc += P(curve(xg, d["free"], fx, fy2), GREY, 1.8, dash="5 3")
    sc += P(curve(xg, d["mono"], fx, fy2), ORANGE, 2.8)
    sc += T(12, 24, "monotone in x: only increasing", 11.5, col=ORANGE, w=700, halo=BG)
    sc += T(12, 40, "dashed: unconstrained (as in iMESc)", 11, col=MUTED, halo=BG)
    panels = [dict(t="(a) An ensemble of MLPs", p="each from a random start", w=wa, svg=sa),
              dict(t="(b) Average the networks", p="smooth, stable prediction", w=wb, svg=sb),
              dict(t="(c) Optional monotone constraint", p="not set in iMESc", w=wb, svg=sc)]
    return panels, ["arrow", "gap"], None


def fig_mlpml(D):
    wa = 580
    archs = [([3, 5, 1], "layer1 = 5", "layer2 = 0, layer3 = 0"),
             ([3, 5, 4, 1], "layer1 = 5, layer2 = 4", "layer3 = 0"),
             ([3, 5, 4, 3, 1], "layer1 = 5, layer2 = 4", "layer3 = 3")]
    sa = ""
    cw = [150, 190, 230]
    x = 6
    for (lay, l1, l2), w in zip(archs, cw):
        fills = ["#7d8a94"] + [TEAL] * (len(lay) - 2) + [INK]
        sn, pos = net(lay, x + 18, x + w - 18, 30, H - 58, r=6.5, fills=fills, spmax=24)
        sa += sn + T(x + w / 2, H - 34, l1, 10.5, "middle", INK, 600) + T(x + w / 2, H - 19, l2, 10.5, "middle", MUTED)
        x += w
        if x < wa - 20:
            sa += L(x, 18, x, H - 14, LIGHT, 1)
    wb = CW - wa - GAP
    fills = ["#7d8a94", TEAL, TEAL, INK]
    sb, pos = net([3, 5, 4, 1], 50, wb - 50, 66, H - 50, r=7, fills=fills, spmax=22)
    sb += layer_labels(pos, ["x", "layer1", "layer2", "&#375;"], 54, 11)
    sb += T(wb / 2, 20, "forward: inputs &#8594; prediction &#375;", 11, "middle", TEAL, 600)
    sb += L(40, 30, wb - 40, 30, TEAL, 1.6, mk="at")
    sb += L(wb - 40, H - 34, 40, H - 34, ORANGE, 1.6, mk="ao")
    sb += T(wb / 2, H - 14, "backward: error gradients update the weights", 11, "middle", ORANGE, 600)
    panels = [dict(t="(a) One to three hidden layers", p="a layer with 0 units is not used", w=wa, svg=sa),
              dict(t="(b) Back-propagation", p="forward: predict; backward: correct the weights", w=wb, svg=sb)]
    return panels, ["gap"], None


def bits_row(x, y, bits, cw=13, ch=13, hl=(), hlcol=ORANGE):
    """one candidate subset: a cell per predictor, teal = used, light = not used; hl: cells outlined"""
    s = ""
    for k, b in enumerate(bits):
        s += R(x + k * cw, y, cw - 2, ch, TEAL if b else LIGHT, rx=2)
        if k in hl:
            s += R(x + k * cw - 1, y - 1, cw, ch + 2, "none", hlcol, 2.5, 2)
    return s


def fig_rfga(D):
    pop = [[1, 0, 1, 1, 0, 0, 1, 0, 0, 1], [0, 1, 1, 0, 0, 1, 0, 1, 0, 0], [1, 1, 0, 1, 0, 0, 1, 0, 1, 0],
           [0, 0, 1, 0, 1, 1, 0, 0, 1, 1], [1, 0, 1, 1, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 1, 0, 1, 1, 1, 0]]
    fit = [0.81, 0.64, 0.77, 0.58, 0.84, 0.61]
    cw = 13
    # (a) population
    wa = 214
    x0 = 46
    sa = "".join(T(x0 + k * cw + 5.5, 26, f"x{k + 1}" if k in (0, 9) else "", 9.5, "middle", MUTED) for k in range(10))
    sa += T(x0 + 5 * cw - 1, 26, "&#8230;", 9.5, "middle", MUTED)
    for r, b in enumerate(pop):
        y = 36 + r * 21
        sa += T(x0 - 8, y + 10.5, f"s{r + 1}", 10.5, "end", MUTED, it=True) + bits_row(x0, y, b)
    sa += R(x0, 170, 11, 11, TEAL, rx=2) + T(x0 + 16, 179.5, "predictor used", 10.5, col=MUTED)
    sa += R(x0 + 104, 170, 11, 11, LIGHT, rx=2) + T(x0 + 120, 179.5, "not used", 10.5, col=MUTED)
    sa += T(wa / 2, H - 14, "popSize subsets drawn at random", 10.5, "middle", MUTED)
    # (b) fitness
    wb = 236
    sb = T(12, 24, "randomForest on each subset", 11.5, w=600)
    bx = 154
    for r, (b, f) in enumerate(zip(pop, fit)):
        y = 36 + r * 21
        sb += bits_row(12, y, b, cw=10.5, ch=12)
        sb += L(124, y + 6, 142, y + 6, MUTED, 1.1, mk="am")
        best = f == max(fit)
        sb += R(bx, y + 1, (f - 0.5) * 150, 10, TEAL if best else GREY, rx=2)
        sb += T(bx + (f - 0.5) * 150 + 4, y + 10, f"{f:.2f}", 10.5, col=INK if best else MUTED, w=600 if best else 400)
    sb += T(wb / 2, 182, "fitness: out-of-bag accuracy", 10.5, "middle", MUTED)
    sb += T(wb / 2, 197, "(RMSE for regression)", 10.5, "middle", MUTED)
    sb += T(wb / 2, H - 14, "ntree trees per forest", 10.5, "middle", MUTED)
    # (c) new generation
    wc = 262
    sc = T(12, 22, "selection", 12, w=700) + T(78, 22, "fitter subsets are more often parents", 10.5, col=MUTED)
    sc += L(10, 34, wc - 10, 34, LIGHT, 1)
    sc += T(12, 54, "crossover", 12, w=700) + T(80, 54, "swap the tails (pcrossover)", 10.5, col=MUTED)
    p1, p2 = pop[4], pop[0]
    cut = 4
    sc += bits_row(12, 66, p1, cw=10.5, ch=11) + bits_row(12, 81, p2, cw=10.5, ch=11)
    sc += L(12 + cut * 10.5 - 1, 62, 12 + cut * 10.5 - 1, 96, ORANGE, 1.5, dash="3 2")
    sc += L(124, 77, 144, 77, MUTED, 1.3, mk="am")
    c1, c2 = p1[:cut] + p2[cut:], p2[:cut] + p1[cut:]
    sc += bits_row(150, 66, c1, cw=10.5, ch=11) + bits_row(150, 81, c2, cw=10.5, ch=11)
    sc += L(150 + cut * 10.5 - 1, 62, 150 + cut * 10.5 - 1, 96, ORANGE, 1.5, dash="3 2")
    sc += T(64, 110, "parents", 10.5, "middle", MUTED) + T(202, 110, "children", 10.5, "middle", MUTED)
    sc += L(10, 122, wc - 10, 122, LIGHT, 1)
    sc += T(12, 142, "mutation", 12, w=700) + T(76, 142, "switch one predictor (pmutation)", 10.5, col=MUTED)
    m = list(c1)
    m[7] = 1 - m[7]
    sc += bits_row(12, 156, c1, cw=10.5, ch=11) + L(124, 161.5, 144, 161.5, MUTED, 1.3, mk="am")
    sc += bits_row(150, 156, m, cw=10.5, ch=11, hl=(7,))
    sc += L(10, 184, wc - 10, 184, LIGHT, 1)
    sc += T(12, 204, "elite", 12, w=700) + T(50, 204, "best subsets copied unchanged", 10.5, col=MUTED)
    # (d) result
    wd = CW - wa - wb - wc - 3 * ARW
    best = [1, 0, 1, 1, 0, 0, 0, 1, 0, 0]
    sd = T(wd / 2, 26, "best subset", 11.5, "middle", INK, 600)
    sd += bits_row(wd / 2 - 59, 38, best, cw=12, ch=12)
    sel = [f"x{k + 1}" for k, b in enumerate(best) if b]
    y = 82
    for k, v in enumerate(sel):
        sd += chip(wd / 2 + (k - (len(sel) - 1) / 2) * 38, y, v, TEAL, size=10.5, pad=6)[0]
    sd += T(wd / 2, 120, "selected predictors", 10.5, "middle", MUTED)
    sd += chip(wd / 2, 152, "Create Datalist", "white", INK, 11, 600, stroke=BORDER)[0]
    sd += T(wd / 2, 184, "only these columns,", 10.5, "middle", MUTED)
    sd += T(wd / 2, 199, "for any model", 10.5, "middle", MUTED)
    panels = [dict(t="(a) Population", p="subsets of the predictors", w=wa, svg=sa),
              dict(t="(b) Fitness", p="how well each subset predicts", w=wb, svg=sb),
              dict(t="(c) Next generation", p="genetic operators", w=wc, svg=sc),
              dict(t="(d) Result", p="after iters generations", w=wd, svg=sd)]
    foot = ("Steps (b) and (c) repeat for iters generations. The whole search runs inside each resample (e.g. "
            "cv folds): the left-out fold gives an external estimate that sets the number of generations, and a "
            "final search on all the training data gives the selected predictors.")
    return panels, ["arrow"] * 3, foot


FIGS = {"rf": fig_rf, "gbm": fig_gbm, "cforest": fig_cforest, "rpart": fig_rpart, "evtree": fig_evtree,
        "nb": fig_nb, "knn": fig_knn, "xyf": fig_xyf, "glm": fig_glm, "gaussprRadial": fig_gp,
        "svmLinear": fig_svmlinear, "svmRadial": fig_svmradial,
        "svmRadialCost": lambda D: fig_svmradial(D, cost=True), "dnn": fig_dnn, "avNNet": fig_avnnet,
        "nnet": fig_nnet, "pcaNNet": fig_pcannet, "monmlp": fig_monmlp, "mlpML": fig_mlpml,
        "rfGA": fig_rfga}


# ================================================================================================================
# page and rendering
# ================================================================================================================
def arrow_svg(h):
    return (f'<svg width="{ARW}" height="{h}" viewBox="0 0 {ARW} {h}"><path d="M5,{h / 2} H{ARW - 6}" stroke="{MUTED}" '
            f'stroke-width="1.8"/><path d="M{ARW - 11},{h / 2 - 5.5} L{ARW - 4},{h / 2} L{ARW - 11},{h / 2 + 5.5} z" '
            f'fill="{MUTED}"/></svg>')


def page(panels, joins, foot):
    cells = []
    for k, p in enumerate(panels):
        h = p.get("h", H)
        cells.append(f'<div class="card" style="width:{p["w"]:.1f}px"><div class="t">{p["t"]}</div>'
                     f'<div class="p">{p["p"]}</div>{frame(p["w"], h, p["svg"])}</div>')
        if k < len(joins):
            if joins[k] == "arrow":
                cells.append(f'<div class="card" style="width:{ARW}px"><div class="t">&nbsp;</div><div class="p">&nbsp;</div>'
                             f'{arrow_svg(h)}</div>')
            else:
                cells.append(f'<div style="width:{GAP}px"></div>')
    total = sum(p["w"] for p in panels) + sum(ARW if j == "arrow" else GAP for j in joins)
    if total > CW + 0.5:
        print(f"  warning: content {total:.0f} px > {CW}")
    fh = f'<div class="n">{foot}</div>' if foot else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,600;0,700;1,400;1,600&display=swap');
body {{ margin:0; width:{W}px; background:white; font-family:'IBM Plex Sans',Arial,sans-serif; color:{INK}; }}
.wrap {{ padding:14px 18px 10px; }}
.row {{ display:flex; align-items:flex-start; }}
.card {{ flex:none; }}
.t {{ font-weight:700; font-size:15px; white-space:nowrap; }}
.p {{ color:{MUTED}; font-size:12.5px; margin-bottom:6px; white-space:nowrap; }}
.n {{ color:{MUTED}; font-size:12.5px; line-height:1.35; margin-top:8px; }}
svg {{ display:block; font-family:'IBM Plex Sans',Arial,sans-serif; }}
</style></head><body><div class="wrap"><div class="row">{''.join(cells)}</div>{fh}</div></body></html>"""


def render(html, png):
    tmp = os.path.join(tempfile.gettempdir(), f"_sl_schem_{os.getpid()}.html")
    open(tmp, "w", encoding="utf-8").write(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={W},700", "--virtual-time-budget=6000", f"--screenshot={png}",
                    pathlib.Path(tmp).as_uri()], capture_output=True, timeout=120)
    os.remove(tmp)
    im = Image.open(png).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    im = im.crop((0, 0, im.width, min(im.height, box[3] + 20)))
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(png, optimize=True)
    return im.size


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = os.path.join(sys.argv[1], "sl-schematics")
    os.makedirs(out, exist_ok=True)
    models = sys.argv[2:] or MODELS
    D = {}
    if R_MODELS & set(models):
        js = os.path.join(tempfile.gettempdir(), f"_sl_schem_{os.getpid()}.json")
        r = subprocess.run([RSCRIPT, os.path.join(HERE, "fig_sl_schematics_data.R"), js], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr)
        D = json.load(open(js, encoding="utf-8"))
        os.remove(js)
    for m in models:
        panels, joins, foot = FIGS[m](D)
        png = os.path.join(out, f"{m}.png")
        size = render(page(panels, joins, foot), png)
        print(m, size, f"{os.path.getsize(png) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
