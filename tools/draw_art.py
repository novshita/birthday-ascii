"""Draw the cake and the envelope from shapes (no photos). Each function returns (RGBA image, marks).

Flat colours, soft cylinder shading and clear outlines: the same recipe as the knight and the lily, so the
pictures turn into clean, readable cells. marks are the candle wicks, in canvas pixels; the page lights a flame on each.
"""
import math

from PIL import Image, ImageDraw

SS = 3                                   # draw 3x bigger, shrink later: smooth edges without anti-aliasing code


def _canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _s(v):
    return round(v * SS)


def _pts(pts):
    return [(x * SS, y * SS) for x, y in pts]


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c) + (255,)


def _ellipse(d, cx, cy, rx, ry, fill, outline=None, w=0):
    d.ellipse([_s(cx - rx), _s(cy - ry), _s(cx + rx), _s(cy + ry)], fill=fill, outline=outline, width=_s(w))


def _line(d, pts, fill, w):
    d.line(_pts(pts), fill=fill, width=_s(w), joint="curve")
    for x, y in (pts[0], pts[-1]):                       # round caps
        _ellipse(d, x, y, w / 2, w / 2, fill)


def _bezier(p0, p1, p2, n=28):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def _rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def _star(d, cx, cy, r, fill):                           # four-point sparkle
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(_pts(pts), fill=fill)


def _heart(d, cx, cy, r, fill, outline=None, ow=0):
    pts = [(cx + r * 16 * math.sin(t) ** 3 / 16, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16)
           for t in (i * math.pi / 60 for i in range(121))]
    d.polygon(_pts(pts), fill=fill)
    if outline:
        d.line(_pts(pts + pts[:1]), fill=outline, width=_s(ow), joint="curve")


# ============================================================ cake
# saturated on purpose: the page brightens every cell, so pale colours would all turn white
BODY, TOP, CREAM, CREAM_HI, EDGE = (226, 120, 156), (244, 170, 196), (255, 226, 200), (255, 244, 228), (110, 40, 76)
CHERRY, CANDLE = (190, 14, 44), (96, 170, 250)


def _tier(d, cx, rx, ry, ytop, ybot):
    """A drum: shaded sides, a lighter top face. ytop/ybot are the centres of the top and bottom ellipses."""
    for x in range(int((cx - rx) * SS), int((cx + rx) * SS) + 1):
        n = (x / SS - cx) / rx
        s = math.sqrt(max(0.0, 1 - n * n))
        k = 0.5 + 0.62 * max(0.0, 1 - ((n + 0.4) / 1.25) ** 2)         # light from the upper left
        d.line([(x, _s(ytop + ry * s)), (x, _s(ybot + ry * s))], fill=_shade(BODY, k))
    d.arc([_s(cx - rx), _s(ybot - ry), _s(cx + rx), _s(ybot + ry)], 0, 180, fill=EDGE + (255,), width=_s(5))
    _line(d, [(cx - rx, ytop), (cx - rx, ybot)], EDGE + (255,), 5)
    _line(d, [(cx + rx, ytop), (cx + rx, ybot)], EDGE + (255,), 5)
    _ellipse(d, cx, ytop, rx, ry, TOP + (255,), EDGE + (255,), 5)


def _swags(d, cx, rx, ry, ytop, drop, count, width):
    """Piped drapes hanging along the front of a tier, with a bead where each one is pinned."""
    angs = [-74 + 148 * i / count for i in range(count + 1)]
    anchors = [(cx + rx * math.sin(math.radians(a)), ytop + ry * math.cos(math.radians(a)) + 26) for a in angs]
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        for sag, w, col in ((drop, width, CREAM_HI), (drop * 0.45, width * 0.6, CREAM)):
            c = _bezier((x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + sag * 1.9), (x1, y1))
            _line(d, c, EDGE + (255,), w + 5)
            _line(d, c, col + (255,), w)
    for x, y in anchors:
        _ellipse(d, x, y, width * 0.75, width * 0.75, CREAM_HI + (255,), EDGE + (255,), 3)


def _scallops(d, cx, rx, ry, y, r, step, tint):
    """A ruffle of little piped shells along the front curve of an ellipse."""
    a = -88.0
    while a <= 88:
        x, yy = cx + rx * math.sin(math.radians(a)), y + ry * math.cos(math.radians(a))
        _ellipse(d, x, yy, r, r * 0.9, tint + (255,), EDGE + (255,), 3)
        _ellipse(d, x - r * 0.25, yy - r * 0.3, r * 0.4, r * 0.3, CREAM_HI + (255,))
        a += step


def _candle(d, x, y, h):
    """A striped candle standing at (x, y). Returns the wick tip."""
    w = 24
    d.rectangle([_s(x - w / 2), _s(y - h), _s(x + w / 2), _s(y)], fill=CANDLE + (255,), outline=EDGE + (255,), width=_s(3))
    for i in range(0, int((h - 8) // 30)):                # stripes stay inside the candle
        yy = y - h + 6 + i * 30
        d.polygon(_pts([(x - w / 2 + 2, yy + 14), (x + w / 2 - 2, yy), (x + w / 2 - 2, yy + 12), (x - w / 2 + 2, yy + 26)]),
                  fill=(255, 255, 255, 255))
    d.rectangle([_s(x - w / 2), _s(y - h), _s(x + w / 2), _s(y - h + 4)], fill=(230, 244, 255, 255))
    _line(d, [(x, y - h), (x, y - h - 14)], (90, 60, 48, 255), 4)
    return (x, y - h - 14)


def _cherry(d, x, y, r=24):
    _line(d, _bezier((x, y - r * 0.6), (x + 6, y - r * 2.0), (x + r * 0.9, y - r * 2.4)), (96, 120, 48, 255), 5)
    _ellipse(d, x, y, r, r, CHERRY + (255,), (120, 10, 30, 255), 3)
    _ellipse(d, x - r * 0.35, y - r * 0.35, r * 0.28, r * 0.2, (255, 190, 200, 255))


def cake():
    W, H = 800, 1000
    im, d = _canvas(W, H)
    cx = 400
    # stand: pedestal, foot, plate
    _ellipse(d, cx, 946, 132, 24, (120, 130, 160, 255), EDGE + (255,), 4)
    d.polygon(_pts([(368, 876), (432, 876), (446, 944), (354, 944)]), fill=(150, 160, 190, 255), outline=EDGE + (255,), width=_s(4))
    _ellipse(d, cx, 872, 352, 44, (120, 130, 160, 255), EDGE + (255,), 4)
    _ellipse(d, cx, 858, 352, 44, (200, 206, 236, 255), EDGE + (255,), 4)
    # bottom tier
    _tier(d, cx, 272, 46, 560, 842)
    _swags(d, cx, 272, 46, 560, 60, 5, 15)
    _scallops(d, cx, 272, 46, 842, 25, 12, CREAM_HI)
    _scallops(d, cx, 272, 46, 560, 17, 13, CREAM)
    # top tier
    _tier(d, cx, 190, 33, 330, 560)
    _swags(d, cx, 190, 33, 330, 52, 4, 14)
    _scallops(d, cx, 190, 33, 560, 20, 14, CREAM_HI)
    _scallops(d, cx, 190, 33, 330, 15, 15, CREAM)
    # candles and cherries, back to front
    items = [("c", 338, 352), ("c", 402, 338), ("c", 466, 352), ("h", 370, 372), ("h", 436, 372),
             ("c", 190, 590), ("c", 610, 590), ("h", 228, 604), ("h", 572, 604), ("c", 400, 616), ("h", 448, 622)]
    marks = []
    for kind, x, y in sorted(items, key=lambda t: t[2]):
        if kind == "c":
            marks.append(_candle(d, x, y, 118))
        else:
            _cherry(d, x, y)
    return im.resize((W, H), Image.LANCZOS), marks


# ============================================================ envelope
PINK, ROSE, BLUSH, BUTTER, BUTTER_D, PAPER = (206, 52, 120), (236, 110, 166), (232, 130, 178), (236, 190, 84), (206, 150, 60), (255, 250, 242)
INK = (156, 24, 84, 255)


def _card(d, cx, cy, w, h, deg, fill, edge):
    box = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    r = _rot(box, cx, cy, deg)
    d.polygon(_pts(r), fill=fill + (255,), outline=edge + (255,), width=_s(6))
    inner = _rot([(cx - w / 2 + 16, cy - h / 2 + 16), (cx + w / 2 - 16, cy - h / 2 + 16), (cx + w / 2 - 16, cy + h / 2 - 16), (cx - w / 2 + 16, cy + h / 2 - 16)], cx, cy, deg)
    for a, b in zip(inner, inner[1:] + inner[:1]):        # dashed stitching
        for i in range(0, 20, 2):
            p, q = [a[0] + (b[0] - a[0]) * i / 20, a[1] + (b[1] - a[1]) * i / 20], [a[0] + (b[0] - a[0]) * (i + 1) / 20, a[1] + (b[1] - a[1]) * (i + 1) / 20]
            _line(d, [tuple(p), tuple(q)], (255, 236, 244, 255), 4)
    return r


def letter():
    W, H = 740, 1000
    im, d = _canvas(W, H)
    # postcard behind, top right (deep pink) with a stamp, and a blush one behind, lower left
    _card(d, 540, 700, 470, 300, 28, BLUSH, ROSE)
    _card(d, 470, 270, 470, 290, 24, PINK, (130, 20, 80))
    stamp = _rot([(560, 130), (650, 130), (650, 220), (560, 220)], 470, 270, 24)
    d.polygon(_pts(stamp), fill=(255, 244, 236, 255), outline=(130, 20, 80, 255), width=_s(4))
    sx, sy = sum(p[0] for p in stamp) / 4, sum(p[1] for p in stamp) / 4
    _star(d, sx, sy, 34, ROSE + (255,))
    for i in range(3):                                    # address lines
        _line(d, _rot([(500, 230 + i * 34), (660, 215 + i * 34)], 470, 270, 24), (255, 236, 244, 255), 5)
    # envelope: open flap, letter, front
    ex0, ex1, ey0, ey1 = 130, 610, 470, 800
    d.polygon(_pts([(ex0, ey0), (370, 290), (ex1, ey0)]), fill=BUTTER_D + (255,), outline=PINK + (255,), width=_s(5))
    paper = _rot([(150, 330), (580, 330), (580, 600), (150, 600)], 365, 470, -8)
    d.polygon(_pts(paper), fill=PAPER + (255,), outline=ROSE + (255,), width=_s(5))
    for i in range(7):                                    # ruled lines
        p = _rot([(160, 372 + i * 32), (570, 372 + i * 32)], 365, 470, -8)
        _line(d, p, (246, 210, 226, 255), 3)
    for i, (a, b, wv) in enumerate([(210, 500, 0), (190, 520, 1), (240, 470, 2)]):    # handwriting: wavy ink strokes
        ys = 392 + i * 44
        stroke = [(x, ys + 7 * math.sin(x / 15 + wv)) for x in range(a, b, 6)]
        _line(d, _rot(stroke, 365, 470, -8), INK, 8)
    d.polygon(_pts([(ex0, ey0), (ex1, ey0), (ex1, ey1), (ex0, ey1)]), fill=BUTTER + (255,), outline=PINK + (255,), width=_s(6))
    # front folds
    for a, b in (((ex0, ey0), (370, 660)), ((ex1, ey0), (370, 660)), ((ex0, ey1), (370, 660)), ((ex1, ey1), (370, 660))):
        _line(d, [a, b], PINK + (255,), 6)
    d.polygon(_pts([(ex0, ey0), (370, 660), (ex0, ey1)]), fill=(226, 176, 70, 255))
    d.polygon(_pts([(ex1, ey0), (370, 660), (ex1, ey1)]), fill=(226, 176, 70, 255))
    d.polygon(_pts([(ex0, ey1), (370, 660), (ex1, ey1)]), fill=(210, 156, 56, 255))
    for a, b in (((ex0, ey0), (370, 660)), ((ex1, ey0), (370, 660)), ((ex0, ey1), (370, 660)), ((ex1, ey1), (370, 660))):
        _line(d, [a, b], PINK + (255,), 6)
    # air-mail stripes round the edge
    for i in range(0, 24):
        x = ex0 + i * 20
        d.polygon(_pts([(x, ey1 - 14), (x + 12, ey1 - 14), (x + 20, ey1), (x + 8, ey1)]), fill=PINK + (255,))
    for i in range(0, 17):
        y = ey0 + i * 20
        d.polygon(_pts([(ex0, y), (ex0 + 14, y + 8), (ex0 + 14, y + 20), (ex0, y + 12)]), fill=PINK + (255,))
        d.polygon(_pts([(ex1 - 14, y + 8), (ex1, y), (ex1, y + 12), (ex1 - 14, y + 20)]), fill=PINK + (255,))
    # seal and decorations: a heart seal, little flowers and leaves
    _heart(d, 370, 588, 50, PINK + (255,), (110, 14, 60, 255), 5)
    _heart(d, 362, 576, 18, ROSE + (255,))
    for x, y in ((250, 700), (490, 700), (330, 760), (410, 760), (200, 560), (540, 560)):
        for k in range(5):
            a = k * 2 * math.pi / 5
            _ellipse(d, x + 9 * math.cos(a), y + 9 * math.sin(a), 6, 6, ROSE + (255,))
        _ellipse(d, x, y, 5, 5, (255, 240, 200, 255))
    for sx_, sy_, sr, col in ((70, 240, 34, ROSE), (672, 380, 30, (120, 40, 140)), (690, 600, 22, (230, 120, 170)), (110, 760, 26, (240, 150, 200)),
                              (80, 830, 18, ROSE), (630, 440, 18, (250, 200, 220))):
        _star(d, sx_, sy_, sr, col + (255,))
    return im.resize((W, H), Image.LANCZOS), []


# ============================================================ bouquet (the lily recipe: tilted 6-petal flowers, deep throat -> light tip)
# palette values are the ones lily_bouquet.html uses (0..1): deep = throat, mid = body, tip = petal ends
LILY = {
    "pink":   dict(deep=(.62, .02, .30), mid=(.96, .28, .55), tip=(1, .86, .92), spots=12),
    "white":  dict(deep=(.62, .80, .40), mid=(.96, .96, .92), tip=(1, 1, .98), spots=0),
    "yellow": dict(deep=(.92, .50, .04), mid=(1, .84, .18), tip=(1, .95, .60), spots=4),
    "orange": dict(deep=(.80, .22, .02), mid=(1, .48, .06), tip=(1, .66, .24), spots=16),
    "coral":  dict(deep=(.88, .30, .22), mid=(1, .55, .45), tip=(1, .84, .74), spots=5),
    "red":    dict(deep=(.40, .02, .08), mid=(.80, .05, .14), tip=(.96, .30, .38), spots=9),
}
LEAF_D, LEAF_L, STEM_C = (30, 92, 44), (110, 190, 80), (64, 150, 70)


def _mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _rgb(c, k=1.0):
    return tuple(max(0, min(255, int(v * 255 * k if max(c) <= 1 else v * k))) for v in c) + (255,)


def _v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _v_norm(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / n for x in v)


def _blade(d, pts, hws, colour_at, edge, rib=None):
    """A shape along a centreline: strips from base to tip, each its own colour, with an outline."""
    left, right = [], []
    for i, ((x, y), hw) in enumerate(zip(pts, hws)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, ty) or 1.0
        left.append((x - ty / n * hw, y + tx / n * hw))
        right.append((x + ty / n * hw, y - tx / n * hw))
    for i in range(len(pts) - 1):
        d.polygon(_pts([left[i], left[i + 1], right[i + 1], right[i]]), fill=colour_at(i / (len(pts) - 1)))
    d.line(_pts(left + right[::-1] + left[:1]), fill=edge, width=_s(3), joint="curve")
    if rib:
        _line(d, pts[1:-1], rib, 2.5)


def _lily(d, c, axis, R, pal, rot, seed):
    a = _v_norm(axis)
    u = _v_norm(_v_cross(a, (0, 0, 1))) if abs(a[2]) < 0.98 else (1, 0, 0)
    v = _v_cross(a, u)
    deep, mid, tip = pal["deep"], pal["mid"], pal["tip"]
    petals = []
    for k in range(6):
        inner = k % 2
        phi = rot + k * math.pi / 3
        dv = tuple(math.cos(phi) * u[i] + math.sin(phi) * v[i] for i in range(3))
        e = _v_norm(_v_cross(dv, a))
        L, Wm = R * (1.12 if inner else 1.28), R * (0.33 if inner else 0.27)
        cen = [tuple(c[j] if j < 2 else 0 for j in range(3)) for _ in range(1)]
        P3 = []
        for i in range(15):
            s = i / 14
            lift = 0.55 * s - 1.0 * s * s                    # the petal opens toward us, then its tip curls back
            P3.append(tuple((c[j] if j < 2 else 0) + L * (0.92 * s * dv[j] + lift * a[j]) for j in range(3)))
        petals.append((inner, P3[-1][2], dv, e, L, Wm, P3, k))
    for inner, _, dv, e, L, Wm, P3, k in sorted(petals, key=lambda t: (t[0], t[1])):
        pts = [(p[0], p[1]) for p in P3]
        hws = [Wm * math.sin(math.pi * min(1.0, (i / 14) ** 0.72)) ** 0.85 * (abs(e[0]) * 0.0 + 1) for i in range(15)]
        # foreshortening: a petal seen edge-on gets thin
        fs = max(0.35, math.sqrt(max(0.0, 1 - (dv[2] * 0.6) ** 2)))
        bright = 1.0 if inner else 0.84

        def col(t, deep=deep, mid=mid, tip=tip, bright=bright):
            g = _mix(deep, mid, t / 0.5) if t < 0.5 else _mix(mid, tip, (t - 0.5) / 0.5)
            return _rgb(g, bright)
        _blade(d, pts, [h * fs for h in hws], col, _rgb(mid, 0.38), _rgb(deep, 0.85) if inner else None)
        if inner and pal["spots"]:
            for j in range(pal["spots"]):
                t = 0.16 + 0.34 * ((seed * 7 + k * 13 + j * 29) % 100) / 100
                i0 = min(13, int(t * 14))
                off = (((seed + j * 17 + k * 5) % 100) / 100 - 0.5) * hws[i0] * fs * 1.1
                nx, ny = -(pts[i0 + 1][1] - pts[i0][1]), pts[i0 + 1][0] - pts[i0][0]
                nn = math.hypot(nx, ny) or 1.0
                _ellipse(d, pts[i0][0] + nx / nn * off, pts[i0][1] + ny / nn * off, 3.2, 3.2, _rgb(deep, 0.7))
    # stamens and pistil, pointing the way the flower faces
    for k in range(6):
        phi = rot + 0.5 + k * math.pi / 3
        sp = tuple(math.cos(phi) * u[i] + math.sin(phi) * v[i] for i in range(3))
        tipp = (c[0] + R * 0.95 * (0.5 * a[0] + 0.32 * sp[0]), c[1] + R * 0.95 * (0.5 * a[1] + 0.32 * sp[1]))
        _line(d, [c, tipp], (236, 230, 150, 255), 3)
        _ellipse(d, tipp[0], tipp[1], 8, 5, (240, 108, 26, 255), (140, 50, 10, 255), 2)
    pt = (c[0] + R * 0.95 * 0.55 * a[0], c[1] + R * 0.95 * 0.55 * a[1])
    _line(d, [c, pt], (150, 200, 90, 255), 4)
    _ellipse(d, pt[0], pt[1], 6, 6, (170, 215, 100, 255), (60, 110, 40, 255), 2)


def _leaf(d, base, tip, wid, bend):
    mid = ((base[0] + tip[0]) / 2 + bend, (base[1] + tip[1]) / 2 - abs(bend) * 0.4)
    pts = _bezier(base, mid, tip, 14)
    hws = [wid * math.sin(math.pi * min(1.0, (i / 14) ** 0.8)) for i in range(15)]
    _blade(d, pts, hws, lambda t: _rgb(_mix(LEAF_D, LEAF_L, 0.25 + 0.55 * t)), (20, 64, 34, 255), (150, 215, 110, 255))


def _bud(d, base, tip, wid, pal):
    pts = _bezier(base, ((base[0] + tip[0]) / 2 + 8, (base[1] + tip[1]) / 2), tip, 14)
    hws = [wid * math.sin(math.pi * (0.1 + 0.9 * i / 14) ** 0.9) * (1 - 0.15 * i / 14) for i in range(15)]
    green = (128, 188, 84)
    _blade(d, pts, hws, lambda t: _rgb(_mix(tuple(x / 255 for x in green), pal["mid"], max(0, (t - 0.45) / 0.55) * 0.8)), (40, 90, 40, 255), (230, 245, 190, 255))


def bouquet():
    W, H = 1340, 1060
    im, d = _canvas(W, H)
    T = lambda p: (670 + (p[0] - 550) * 1.3, 90 + (p[1] - 100) * 1.16)       # spread the layout out so bigger flowers do not pile up
    base = T((550, 880))
    flowers = [  # (centre, radius, axis x/y/z, palette), back to front
        ((390, 250), 92, (-.5, -.45, .74), "white"), ((715, 235), 90, (.5, -.5, .7), "yellow"), ((555, 160), 82, (0, -.75, .66), "coral"),
        ((290, 430), 108, (-.74, -.1, .66), "orange"), ((815, 420), 108, (.74, -.12, .66), "pink"), ((545, 350), 112, (-.02, -.34, .94), "red"),
        ((380, 600), 98, (-.55, .12, .83), "yellow"), ((730, 600), 98, (.55, .12, .83), "red"),
        ((468, 505), 124, (-.22, -.12, .97), "pink"), ((645, 515), 120, (.25, -.1, .96), "white"), ((556, 645), 112, (0, -.06, 1), "coral"),
    ]
    buds = [((235, 150), 36, "pink"), ((860, 140), 34, "yellow"), ((445, 70), 30, "white"), ((660, 70), 32, "coral"), ((120, 330), 30, "orange"), ((985, 300), 30, "pink")]
    flowers = [(T(c), R, ax, pal) for c, R, ax, pal in flowers]
    buds = [(T(c), size, pal) for c, size, pal in buds]
    # stems behind everything, fanning out of one bundle
    for (cx_, cy_), *_ in [(f[0],) for f in flowers] + [(b[0],) for b in buds]:
        bx = base[0] + (cx_ - 670) * 0.07
        c = _bezier((bx, base[1]), (bx + (cx_ - bx) * 0.15, (base[1] + cy_) / 2 + 60), (cx_, cy_), 22)
        _line(d, c, (24, 70, 36, 255), 15)
        _line(d, c, _rgb(STEM_C), 9)
    # leaves
    for tipp, wid, bend, bx in (((120, 620), 20, -30, 520), ((235, 770), 18, 24, 505), ((980, 600), 20, 30, 580), ((865, 770), 18, -24, 595), ((330, 700), 17, -16, 535),
                                ((775, 710), 17, 16, 565)):
        _leaf(d, T((bx, 815)), T(tipp), wid, bend)
    for (cx_, cy_), size, pal in buds:
        _bud(d, (cx_ + (670 - cx_) * 0.04, cy_ + size * 3.2), (cx_, cy_ - size * 1.5), size, LILY[pal])
    for i, (c, R, ax, pal) in enumerate(flowers):
        _lily(d, c, ax, R * 1.25, LILY[pal], 0.35 + i * 0.7, i * 11 + 3)   # bigger flowers
    return im.resize((W, H), Image.LANCZOS), []


DRAWN = {"cake": cake, "letter": letter, "bouquet": bouquet}
