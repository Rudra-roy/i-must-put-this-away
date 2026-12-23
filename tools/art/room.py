"""The nursery: every slot in the "Room slots" table of BUILD.md, plus plaster.webp and grain.webp.
   python3 tools/art/room.py            all slots, then the self-check
   python3 tools/art/room.py bed rings  only these;  `check` runs the self-check alone
Sources: 1910 iron bed engraving (PD), Peeling Painted Wall (CC0), Paper006 (CC0), wp_base_a.webp or the 1899 cover (PD). The rest is drawn here."""
import sys, os, math, numpy as np, cv2, cairo
from PIL import Image
from ink import *
W, H = 1920, 1080
class Pen(Pen):
    def _res(s, pts, step=7, wob=1.0):                             # small curves need finer steps or they turn into polygons
        if len(pts) > 5: step = min(7, max(1, np.hypot(*np.diff(np.array(pts, float), axis=0).T).sum() / 24))
        return super()._res(pts, step, wob)
# ---- shared geometry: every layer reads these
OPX0, OPX1, OPY0, OPY1 = 168, 446, 152, 536                       # window opening inside its casing (120-480, 110-575)
BARS = [OPX0 + (OPX1 - OPX0) * k / 10 for k in range(1, 10)]      # the 9 iron bars
DOOR = (1590, 130, 1860, 735); VP = (960, 300)
RINGS = [(590, 330), (1530, 330)]
FEET = [(862, 738, .8), (1130, 780, 1), (1466, 780, 1)]           # bed feet: x, y, size

def mix(a, b, t): return '#%02X%02X%02X' % tuple(round(255 * (x * (1 - t) + y * t)) for x, y in zip(rgb(a), rgb(b)))
WOOD, WOODD, IRON = mix(SHADE, GRAPH, .28), mix(SHADE, GRAPH, .55), mix(INK, GRAPH, .25)
def clamp(v, a=0, b=1): return max(a, min(b, v))
def box(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def reseed(p, k): p.r = np.random.default_rng(k)

def tone(p, poly, angle, gap, dens, w=1.3, col=INK, seg=(28, 90), wob=.7):
    """Engraver's tone: broken parallel strokes whose presence and weight follow dens(x, y) in 0..1."""
    d = dens if callable(dens) else (lambda x, y: dens)
    P = np.array(poly, float); c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    U, V = P @ [c, s], P @ [-s, c]
    a, b = np.floor(P.min(0)) - 1, np.ceil(P.max(0)) + 1            # draw into a boxed group, then stamp it through the polygon once
    p.c.save(); p.c.new_path(); p.c.rectangle(*a, *(b - a)); p.c.clip(); p.c.push_group(); v = V.min() - gap * p.r.random()
    while v < V.max():
        u = U.min() - p.r.uniform(0, seg[1])
        while u < U.max():
            l = p.r.uniform(*seg); m = u + l / 2; q = d(m * c - v * s, m * s + v * c)
            if p.r.random() < q * 1.15:
                l2 = l * p.r.uniform(.85, 1.25); dv = p.r.normal(0, gap * .08)
                p.line([(u * c - (v + dv) * s, u * s + (v + dv) * c), ((u + l2) * c - v * s, (u + l2) * s + v * c)], w * (.55 + .75 * q), col, 1, wob)
            u += l
        v += gap * p.r.uniform(.78, 1.24)
    p.c.pop_group_to_source(); p.path(poly); p.c.fill(); p.c.restore()

def paperize(im, k=1.0, seed=5):
    """Printed-on-cheap-paper tooth and old stains on the light parts, so no fill is flat."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32); h, w = a.shape[:2]; r = np.random.default_rng(seed)
    g = cv2.imread(SRC + 'paper/ambientcg_Paper006_2K_Color.jpg', 0).astype(np.float32); g = np.tile(g, (1 + h // 2048, 1 + w // 2048))[:h, :w]
    g = (g - cv2.GaussianBlur(g, (0, 0), 25)) / 60
    st = cv2.resize(r.normal(0, 1, (h // 90 + 2, w // 90 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    a[..., :3] *= (1 + k * (g * .55 + st * .028))[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
def scale_alpha(im, k):
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * k).astype(np.uint8); return Image.fromarray(a, 'RGBA')
def clip_boxes(p, boxes):
    p.c.new_path(); [p.c.rectangle(a, b, c - a, d - b) for a, b, c, d in boxes]; p.c.clip()
def gaps():
    """The see-through strips between the bars."""
    e = [OPX0 + 9] + BARS + [OPX1 - 9]; return [(a + 5, OPY0 + 10, b - 5, OPY1 - 12) for a, b in zip(e, e[1:])]

# ---------------------------------------------------------------- window
def bars(p, k=1.0, ink=False):
    reseed(p, 71)
    for x in BARS:
        x += p.r.uniform(-.6, .6); w = 4.6 * k; b = p.r.normal(0, .8)
        poly = [(x - w, 143), (x + w, 143), (x + w + b, 340), (x + w, 548), (x - w, 548), (x - w + b, 340)]
        p.fill(poly, INK if ink else IRON, wob=.5); p.line([(x - w, 143), (x - w + b, 340), (x - w, 548)], 1.6 * k, wob=.6); p.line([(x + w, 143), (x + w + b, 340), (x + w, 548)], 2.6 * k, wob=.6)
        if not ink:
            y = 156
            while y < 535:                                          # light catches the iron in broken pieces
                l = p.r.uniform(14, 60); p.line([(x - 1.6, y), (x - 1.6 + b * .5, min(y + l, 538))], 1.5, SHADE); y += l + p.r.uniform(4, 26)
        for y in (150, 541): p.fill([(x - 8 * k, y - 5), (x + 8 * k, y - 4), (x + 7 * k, y + 5), (x - 7 * k, y + 5)], INK, wob=.6)
def window(p, ink=False):
    reseed(p, 7); k = 1.7 if ink else 1.0; L = lambda pts, w=2: p.line(pts, w * k)
    if not ink:
        for b in ((120, 110, 480, OPY0), (120, OPY1, 480, 575), (120, 110, OPX0, 575), (OPX1, 110, 480, 575)): p.fill(box(*b), PAPER)
        p.fill([(150, 142), (OPX0, OPY0), (OPX0, OPY1), (150, 545)], mix(SHADE, GRAPH, .25)); p.fill([(450, 142), (OPX1, OPY0), (OPX1, OPY1), (450, 545)], WOODD)
        p.fill([(150, 142), (450, 142), (OPX1, OPY0), (OPX0, OPY0)], WOODD); p.fill([(150, 545), (450, 545), (OPX1, OPY1), (OPX0, OPY1)], PAPER)
        p.fill(box(120, 110, 480, 124), SHADE); p.fill(box(120, 560, 480, 575), SHADE)
        # sash behind the bars, with one horizontal meeting rail
        for b in ((OPX0, OPY0, OPX0 + 9, OPY1), (OPX1 - 9, OPY0, OPX1, OPY1), (OPX0, OPY0, OPX1, OPY0 + 10), (OPX0, OPY1 - 12, OPX1, OPY1), (OPX0, 336, OPX1, 351)): p.fill(box(*b), mix(SHADE, GRAPH, .3))
        tone(p, box(OPX0, 338, OPX1, 351), 0, 2.6, .85, 1.3)
        tone(p, box(120, 124, 150, 560), 90, 4.2, lambda x, y: .25 + .5 * (y < 190) + .35 * (y > 480) + .3 * (x > 140), 1.1)
        tone(p, box(450, 124, 480, 560), 90, 3.2, lambda x, y: .55 + .4 * (x < 460) + .3 * (y < 200), 1.4)
        tone(p, box(120, 124, 480, 142), 0, 3.2, lambda x, y: .35 + .5 * (y > 134) + .3 * (x > 380), 1.2)
        tone(p, box(OPX1, 142, 450, 545), 90, 2, .95, 1.5); tone(p, box(150, 142, OPX0, 545), 90, 3, lambda x, y: .5 + .5 * (y < 260), 1.3); tone(p, box(150, 142, 450, OPY0), 0, 2.2, .95, 1.5)
        tone(p, box(120, 545, 480, 560), 0, 4, lambda x, y: .2 + .5 * (x > 420), 1.1); tone(p, box(120, 560, 480, 575), 0, 2.4, .9, 1.5)
    else:
        tone(p, box(120, 124, 150, 560), 90, 5, .6, 2); tone(p, box(450, 124, 480, 560), 90, 4, .9, 2.4); tone(p, box(120, 110, 480, 142), 0, 4, .8, 2); tone(p, box(120, 547, 480, 575), 0, 4, .8, 2)
        L([(OPX0, 337), (OPX1, 336)], 3); L([(OPX0, 351), (OPX1, 350)], 3.4)
    reseed(p, 8)
    for q in (box(120, 110, 480, 575), box(150, 142, 450, 545)): L(q + [q[0]], 3.2)
    L([(118, 124), (482, 124)], 2.6); L([(118, 560), (482, 560)], 2.6); L([(OPX0, OPY0), (OPX0, OPY1)], 2); L([(OPX1, OPY0), (OPX1, OPY1)], 3); L([(OPX0, OPY0), (OPX1, OPY0)], 2.6); L([(OPX0, OPY1), (OPX1, OPY1)], 2)
    for a, b in (((150, 142), (OPX0, OPY0)), ((450, 142), (OPX1, OPY0)), ((150, 545), (OPX0, OPY1)), ((450, 545), (OPX1, OPY1))): L([a, b], 1.8)
    L([(128, 126), (128, 558)], 1.2); L([(472, 126), (472, 558)], 1.6); L([(OPX0 + 9, 162), (OPX0 + 9, 524)], 1.4); L([(OPX1 - 9, 162), (OPX1 - 9, 524)], 1.4); L([(OPX0, 336), (OPX1, 336)], 1.6); L([(OPX0, 351), (OPX1, 351)], 2.6)
    bars(p, 1.35 if ink else 1, ink)

# ---------------------------------------------------------------- door
def door_leaf(p, M=lambda x, y: (x, y), seed=21):
    reseed(p, seed); x0, y0, x1, y1 = DOOR; m = lambda q: [M(*t) for t in q]; R = lambda *b: m(box(*b)); B = mix(SHADE, GRAPH, .5)
    p.fill(R(x0, y0, x1, y1), B)
    ds = lambda x, y: .34 + .4 * clamp((y0 + 90 - y) / 90) + .35 * clamp((x - x1 + 60) / 60) + .3 * clamp((y - 640) / 90)
    tone(p, R(x0, y0, x1, y1), 90, 4.2, ds, 1.25, seg=(20, 110))
    P = [(x0 + 36, y0 + 38, x0 + 122, y0 + 300), (x0 + 150, y0 + 38, x1 - 36, y0 + 300), (x0 + 36, y0 + 372, x0 + 122, y1 - 48), (x0 + 150, y0 + 372, x1 - 36, y1 - 48)]
    for a, b, c, d in P:
        i = 9; p.fill(R(a, b, c, d), WOODD); p.fill(m([(a, d), (c, d), (c - i, d - i), (a + i, d - i)]), PAPER); p.fill(m([(c, b), (c, d), (c - i, d - i), (c - i, b + i)]), SHADE)
        tone(p, m([(a, b), (c, b), (c - i, b + i), (a + i, b + i)]), 0, 2, 1, 1.6); tone(p, m([(a, b), (a + i, b + i), (a + i, d - i), (a, d)]), 90, 2, 1, 1.6)
        In = R(a + i, b + i, c - i, d - i); p.fill(In, mix(SHADE, GRAPH, .42))
        tone(p, In, 90, 3.6, lambda x, y: .9 - .55 * clamp((y - b) / (d - b)), 1.2, seg=(20, 80)); tone(p, m([(a + i, b + i), (c - i, b + i), (c - i, b + 60), (a + i, b + 110)]), 38, 4.4, .8, 1.1)
        p.line(R(a, b, c, d) + [M(a, b)], 2.6); p.line(R(a + i, b + i, c - i, d - i) + [M(a + i, b + i)], 1.6)
        j = 17; p.line(R(a + j, b + j, c - j, d - j) + [M(a + j, b + j)], 1)
    for y in (y0 + 318, y0 + 352): p.line(m([(x0 + 6, y), (x1 - 6, y)]), 1.1)
    for x in (x0 + 128, x0 + 144): p.line(m([(x, y0 + 44), (x, y0 + 296)]), .9)
    for y in (y0 + 80, y1 - 110):                                   # hinges on the right
        p.fill(R(x1 - 7, y, x1 + 1, y + 44), INK); [p.line(m([(x1 - 6, y + t), (x1, y + t)]), 1.1, SHADE) for t in (11, 22, 33)]
    # plate, knob, keyhole: brass by shape and shine, not by colour
    c = x0 + 20; y = y0 + 336; pl = m([(c - 11, y - 34), (c, y - 43), (c + 11, y - 34), (c + 11, y + 52), (c, y + 62), (c - 11, y + 52)])
    p.fill(pl, SHADE); tone(p, pl, 90, 3, lambda x, yy: .75 if x > M(c, y)[0] else .15, 1.1); p.line(pl + [pl[0]], 2.4)
    for t in (-35, 53): q = M(c, y + t); p.fill([(q[0] + 2 * math.cos(a), q[1] + 2 * math.sin(a)) for a in np.linspace(0, 6.28, 9)], INK)
    k = M(c, y); ci = lambda r, dx=0, dy=0: [(k[0] + dx + r * math.cos(a), k[1] + dy + r * .94 * math.sin(a)) for a in np.linspace(0, 6.28, 26)]
    p.fill(ci(15, 5, 6), INK); p.fill(ci(13.5), mix(PAPER, GRAPH, .2)); p.c.save(); p.path(ci(13.5)); p.c.clip()
    for r in (13, 10.5, 8, 5.6): p.line(p.bezier((k[0] + r * .2, k[1] + r), (k[0] + r, k[1] + r * .9), (k[0] + r * 1.05, k[1]), (k[0] + r * .7, k[1] - r * .7)), 1.9)
    p.c.restore(); p.fill(ci(3.4, -5, -5), '#F1EBDC'); p.line(ci(13.5), 2.4)
    q = M(c, y + 32); p.fill([(q[0] + 4 * math.cos(a), q[1] + 4 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], INK); p.fill([(q[0] - 2, q[1]), (q[0] + 2, q[1]), (q[0] + 4, q[1] + 13), (q[0] - 4, q[1] + 13)], INK)
    p.line(R(x0, y0, x1, y1) + [M(x0, y0)], 3.2)

# ---------------------------------------------------------------- floor
F = lambda u, y: (VP[0] + (u - VP[0]) * (y - VP[1]) / (H - VP[1]), y)   # board coordinate u (its x at the bottom edge) -> screen
def quiet(x, y): return 1 if x < 330 or x > 1590 or y < 772 else .42    # the journal sits here
def floor(p):
    reseed(p, 31); p.fill(box(0, 735, W, H), WOOD, wob=0); u = -800; k = 0
    def dark(x, y): return clamp(.30 + .55 * clamp((790 - y) / 55) + .32 * clamp((x - 1100) / 800) + .5 * clamp((130 - x) / 160) * clamp((y - 850) / 200) + .4 * clamp((x - 1500) / 420) * clamp((y - 820) / 260))
    while u < 2750:
        w = p.r.uniform(118, 176); v = u + w; ys = [735]; y = 735 + p.r.uniform(40, 330)
        while y < H: ys.append(y); y += p.r.uniform(210, 420)
        ys.append(H)
        for a, b in zip(ys, ys[1:]):                               # one length of board
            q = [F(u, a), F(v, a), F(v, b), F(u, b)]
            if max(t[0] for t in q) < 0 or min(t[0] for t in q) > W: continue
            p.fill(q, mix(mix(PAPER, WOODD, p.r.uniform(.22, .78)), INK, .26 * clamp((q[0][0] - 800) / 1100)), wob=.5)
            p.c.save(); p.path(q); p.c.clip(); kn = [(p.r.uniform(u + 25, v - 25), p.r.uniform(a, b)) for _ in range(p.r.integers(0, 3))]
            for t in np.arange(u + 4, v - 2, 7.5):                 # grain, bending round the knots
                t += p.r.normal(0, 1.6); y = a - p.r.uniform(0, 40); f = p.r.uniform(.75, 1.25)
                while y < b:
                    l = p.r.uniform(18, 75); X, Y = F(t, y + l / 2)
                    if p.r.random() < dark(X, Y) * quiet(X, Y) * f * 1.25:
                        pts = []
                        for s in np.linspace(max(y, a), y + l, 7):
                            d = sum(math.copysign(11 * math.exp(-((s - ky) / 15) ** 2 - ((t - ku) / 26) ** 2), t - ku) for ku, ky in kn); pts.append(F(t + d, s))
                        p.line(pts, (.8 + 1.1 * dark(X, Y)) * (Y / 900), INK, 1, .5)
                    y += l + p.r.uniform(0, 14)
            for ku, ky in kn:
                if quiet(*F(ku, ky)) < 1 and p.r.random() < .5: continue
                X, Y = F(ku, ky); s = (ky - 300) / 780
                for r in (3, 6.5, 10): p.line([(X + r * s * math.cos(g), Y + r * .55 * s * math.sin(g)) for g in np.linspace(0, 6.3, 14)], 1.5 if r < 5 else .9)
            p.c.restore()
            if a > 735:
                p.line([F(u, a), F(v, a)], 3); p.line([F(u + 4, a + 3), F(v - 4, a + 3)], 1, PAPER)
                for s in (.2, .8):
                    for dy in (-9, 11): X, Y = F(u + w * s, a + dy); p.fill([(X + 2.6 * math.cos(g), Y + 1.9 * math.sin(g)) for g in np.linspace(0, 6.28, 8)], INK)
        X = [F(u, y) for y in np.linspace(735, H, 14)]
        for (A, B) in zip(X, X[1:]):                                # seam: a dark gap that opens toward us, lit on one lip
            if -30 < A[0] < W + 30: p.line([A, B], p.r.uniform(2.2, 4.6) * (A[1] / 950), wob=.6, taper=.7); p.line([(A[0] + 3.2, A[1]), (B[0] + 3.6, B[1])], 1, PAPER, wob=.6)
        u = v; k += 1
    # gouged and splintered, she says
    for X, Y, l in ((640, 772, 60), (742, 790, 45), (1540, 800, 70), (255, 850, 90), (1700, 900, 80), (180, 985, 70), (815, 758, 40)):
        for j in range(5): p.line([(X + p.r.uniform(-8, 8), Y + j * 3.2), (X + l * p.r.uniform(.6, 1), Y + j * 3.2 - 7 + p.r.normal(0, 2))], p.r.uniform(1, 2.4), INK if j % 3 else PAPER)
    tone(p, box(0, 735, W, 752), 0, 2.6, lambda x, y: .95 - .035 * (y - 735), 1.7); tone(p, box(0, 748, W, 776), 0, 4.2, lambda x, y: .75 - .02 * (y - 748), 1.2)
    tone(p, [(0, 830), (190, H), (0, H)], -40, 7, lambda x, y: .8 - x / 260, 1.6); tone(p, [(1920, 800), (1920, H), (1600, H)], 48, 6.5, lambda x, y: .35 + (x - 1600) / 420, 1.7); tone(p, [(1920, 900), (1920, H), (1730, H)], -38, 7, .75, 1.5)

def skirting(p):
    reseed(p, 41)
    for a, b in ((0, 1572), (1878, W)):
        p.fill(box(a, 700, b, 736), mix(SHADE, GRAPH, .12)); p.fill(box(a, 700, b, 707), PAPER)
        tone(p, box(a, 709, b, 733), 0, 3.4, lambda x, y: .25 + .3 * (y < 715) + .4 * clamp((x - 700) / 1100) + .45 * clamp((110 - x) / 110), 1.15)
        tone(p, box(a, 707, b, 733), 90, 6.5, lambda x, y: .12 + .5 * clamp((x - 1250) / 500) + .5 * clamp((90 - x) / 90), 1.1, seg=(10, 26))
        for y, w in ((700, 3), (707, 1.5), (712, 1), (733, 1.4), (736, 4)): p.line([(a, y), (b, y)], w, wob=.7)
    for x in (322, 1236): p.line([(x, 701), (x + 1, 735)], 1.8)
    for x in (12, 510, 806, 1545): p.fill([(x + 2 * math.cos(g), 722 + 2 * math.sin(g)) for g in np.linspace(0, 6.28, 8)], INK)
def ceiling(p):
    reseed(p, 51); p.fill(box(0, 0, W, 46), mix(SHADE, GRAPH, .22), wob=0); p.fill(box(0, 30, W, 40), PAPER, wob=0)
    e = lambda x: clamp(1 - x / 420) + clamp((x - 1300) / 620)          # corners gather the dark
    tone(p, box(0, 0, W, 30), 0, 3.6, lambda x, y: .42 + .7 * e(x), 1.5); tone(p, box(0, 0, W, 30), 52, 6, lambda x, y: .12 + 1.1 * e(x), 1.5, seg=(12, 30)); tone(p, box(0, 0, W, 46), -46, 6, lambda x, y: 1.1 * e(x) - .25, 1.5, seg=(12, 40))
    tone(p, box(0, 40, W, 46), 0, 2, .95, 1.5); tone(p, box(0, 31, W, 40), 90, 5, lambda x, y: .22 + .6 * e(x), 1.1, seg=(6, 12))
    for y, w in ((30, 2.4), (40, 1.8), (46, 4)): p.line([(0, y), (W, y)], w, wob=.8)
    c = [(640, 0), (668, 9), (661, 16), (700, 22), (722, 30)]; p.line(c, 1.8); p.line([(668, 9), (712, 7), (740, 12)], 1.2)
def door_case(p):
    reseed(p, 61); x0, y0, x1, y1 = DOOR
    p.fill([(1580, y1 - 2), (1870, y1 - 2), (1870, 753), (1580, 753)], INK, wob=0)   # the gap under the door
    for a, b in ((1568, x0), (x1, 1882)):
        p.fill(box(a, 124, b, 740), mix(SHADE, GRAPH, .1)); p.fill(box(a - 2, 706, b + 2, 754), mix(SHADE, GRAPH, .2))
        tone(p, box(a, 130, b, 706), 90, 3.2, lambda x, y: (.3 if a < 1700 else .75) + .3 * (y < 220), 1.25); tone(p, box(a, 706, b, 754), 90, 3.4, .6, 1.3)
        for x in (a, a + 6, b - 5, b): p.line([(x, 130), (x, 752)], 2.6 if x in (a, b) else 1.2)
        p.line([(a - 2, 706), (b + 2, 706)], 2.2); p.line([(a - 2, 754), (b + 2, 754)], 3)
    p.fill(box(1562, 104, 1888, 130), SHADE); p.fill(box(1558, 98, 1892, 106), PAPER); tone(p, box(1562, 108, 1888, 130), 0, 3, lambda x, y: .4 + .03 * (y - 108), 1.3)
    p.line(box(1558, 98, 1892, 106) + [(1558, 98)], 2); p.line(box(1562, 106, 1888, 130) + [(1562, 106)], 2.4); p.line([(1564, 124), (1886, 124)], 1.2)
    tone(p, box(1590, 753, 1862, 768), 0, 2.6, .8, 1.6)
def room():
    p = Pen(W, H, 1); floor(p); skirting(p); ceiling(p); window(p); door_case(p); door_leaf(p); save(paperize(p.image()), 'room.webp', 86)
def ink_window(): p = Pen(W, H, 1); window(p, True); p.save('ink_window.webp')

def door_open():
    """Hung on the right, swung a hand's width into the room."""
    p = Pen(W, H, 2); reseed(p, 81); x0, y0, x1, y1 = DOOR; p.fill(box(x0, y0, x1, 753), DARK, wob=0)
    p.fill([(1590, 700), (1660, 712), (1660, 753), (1590, 753)], mix(DARK, GRAPH, .45)); tone(p, box(1590, 130, 1662, 702), 90, 4, .8, 1.8); tone(p, box(1590, 130, 1662, 702), 24, 7, .55, 1.4)
    for a, b in ((1596, 1650), (1604, 1656)): p.line([(a, 150), (a + 1, 700)], 1, GRAPH)
    p.line([(1590, 701), (1660, 712)], 2, GRAPH); tone(p, box(1590, 704, 1660, 753), 10, 5, .5, 1.3)
    src = np.float32([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); dst = np.float32([(1662, 118), (1860, 130), (1860, 735), (1662, 757)]); T = cv2.getPerspectiveTransform(src, dst)
    def M(x, y): q = T @ [x, y, 1]; return (q[0] / q[2], q[1] / q[2])
    p.fill([(1662, 757), (1860, 735), (1860, 754), (1676, 772)], INK); tone(p, [(1600, 757), (1662, 757), (1860, 742), (1890, 754), (1690, 790)], -6, 3.4, .85, 1.8)
    door_leaf(p, M); e = [(1650, 119), (1662, 118), (1662, 757), (1650, 755)]; p.fill(e, PAPER); tone(p, e, 90, 3.4, .35, 1); p.line(e + [e[0]], 2.6); p.fill(box(1653, 452, 1659, 488), GRAPH, wob=.3); p.line(box(1653, 452, 1659, 488), 1.2, wob=.3, close=True)
    save(paperize(p.image()), 'door_open.webp', 86)
def doorlight():
    p = Pen(W, H, 3); C = '#F0E9D8'; p.fill([(1592, 738), (1858, 737), (1858, 752), (1592, 752)], C, wob=1.2)
    for i in range(70): x = p.r.uniform(1592, 1858); l = p.r.uniform(6, 30); p.line([(x, 752), (x + (x - 1725) * .12 * l / 20, 752 + l)], p.r.uniform(1, 2.6), C, wob=.5)
    for i in range(9): x = p.r.uniform(1600, 1850); p.line([(x, 740), (x + p.r.uniform(8, 30), 741)], 1, GRAPH)
    save(scale_alpha(p.image(), .92), 'doorlight.webp')

# ---------------------------------------------------------------- outside
def outside():
    p = Pen(W, H, 4, bg=PAPER); a, b = 100, 500; T = lambda q, ang, gap, d, w=1.1, c=INK, seg=(10, 34): tone(p, q, ang, gap, d, w, c, seg)
    T(box(a, 100, b, 330), 0, 7, lambda x, y: .75 - (y - 100) / 260, 1, GRAPH, (30, 90))                                # sky ruled thin toward the horizon
    for cx, cy, s in ((190, 215, 1), (372, 176, .8)):
        c = [(cx - 52 * s, cy + 14 * s), (cx - 34 * s, cy - 6 * s), (cx - 12 * s, cy - 18 * s), (cx + 16 * s, cy - 12 * s), (cx + 38 * s, cy - 2 * s), (cx + 60 * s, cy + 13 * s)]; p.fill(c, PAPER, wob=2); p.line(c, 1.3, GRAPH, wob=2.4)
    p.fill([(a, 330), (170, 312), (250, 322), (340, 304), (430, 318), (b, 308), (b, 372), (a, 372)], mix(PAPER, GRAPH, .28)); T([(a, 330), (170, 312), (250, 322), (340, 304), (430, 318), (b, 308), (b, 356), (a, 356)], 12, 4, .8, 1, GRAPH)
    p.fill(box(a, 352, b, 372), mix(PAPER, GRAPH, .08)); T(box(a, 352, b, 372), 0, 4, .45, 1, GRAPH)                    # the bay
    p.fill([(a, 370), (b, 366), (b, 470), (a, 470)], mix(PAPER, SHADE, .8)); T([(a, 372), (b, 368), (b, 458), (a, 458)], -4, 6, .4, 1, GRAPH, (14, 44))
    def foliage(poly, base, n, d, seed):                                                                              # scalloped leaf-strokes, darker to the right and below
        reseed(p, seed); P = np.array(poly); x0, y0 = P.min(0); x1, y1 = P.max(0); p.fill(poly, base, wob=2); p.c.save(); p.path(poly); p.c.clip()
        for _ in range(n):
            x, y = p.r.uniform(x0, x1), p.r.uniform(y0, y1); q = .35 * (x - x0) / (x1 - x0) + .65 * (y - y0) / (y1 - y0)
            if p.r.random() < d * (.35 + q): r = p.r.uniform(2.6, 6); g = p.r.uniform(-.6, .6); p.line([(x + r * math.cos(t + g), y - r * .8 * math.sin(t + g)) for t in np.linspace(.2, 2.9, 5)], p.r.uniform(.9, 2.2), INK, 1, .3)
        p.c.restore(); m = len(poly)
        for i in range(m): p.line([poly[i], poly[(i + 1) % m]], 1.6, wob=2.4)
    def blob(cx, cy, rx, ry, seed): r = np.random.default_rng(seed); return [(cx + rx * (1 + r.uniform(-.13, .13)) * math.cos(g), cy + ry * (1 + r.uniform(-.13, .13)) * math.sin(g)) for g in np.linspace(0, 6.28, 22)[:-1]]
    for cx, cy, rx, ry, s in ((275, 366, 24, 20, 1), (318, 370, 30, 17, 2), (232, 374, 22, 13, 3)): foliage(blob(cx, cy, rx, ry, s), mix(SHADE, GRAPH, .3), 260, .7, s)
    # lane: the one pale, empty band
    p.fill([(a, 452), (b, 448), (b, 490), (a, 492)], '#EFE8D6'); [p.line([(a, y), (b, y - 3)], 1.1, GRAPH, wob=1.2) for y in (454, 489)]; T([(a, 478), (b, 476), (b, 488), (a, 490)], -1, 5, .35, 1, GRAPH, (20, 60))
    foliage([(a, 424), (150, 418), (205, 424), (262, 420), (330, 425), (392, 418), (b, 421), (b, 450), (a, 454)], mix(SHADE, GRAPH, .45), 1500, .8, 11)   # far hedge
    # elm on the left, arching in; its trunk stands this side of the lane
    tr = [(186, 520), (199, 440), (197, 330), (209, 330), (215, 430), (232, 520)]; p.fill(tr, IRON); T(tr, 86, 3, .5, 1.2, GRAPH)
    for q in ([(204, 350), (232, 306), (270, 270)], [(202, 345), (180, 300), (160, 262)], [(204, 340), (212, 270), (230, 214)]): p.line(q, 7)
    for cx, cy, rx, ry, s in ((226, 236, 72, 50, 5), (166, 262, 48, 48, 6), (278, 262, 36, 27, 7), (176, 190, 66, 44, 8), (236, 178, 40, 30, 9)):
        bl = blob(cx, cy, rx, ry, s); foliage(bl, mix(SHADE, GRAPH, .35), int(rx * ry * .42), .8, s); T([(x, y) for x, y in bl if y > cy - 4], 35, 4, lambda x, y: clamp((y - cy) / ry), 1.6)
    # near hedge and box-edged path
    foliage([(a, 508), (190, 500), (240, 512), (285, 520), (285, 590), (a, 590)], WOODD, 1500, 1, 12); foliage([(b, 500), (420, 498), (368, 510), (338, 522), (338, 590), (b, 590)], WOODD, 1400, 1, 13)
    p.fill([(300, 492), (322, 491), (338, 590), (285, 590)], '#EFE8D6'); p.line([(300, 492), (285, 590)], 1.6); p.line([(322, 491), (338, 590)], 1.6)
    save(paperize(p.image().convert('RGBA')).convert('RGB'), 'outside.webp', 82)
def rain():
    p = Pen(W, H, 5); clip_boxes(p, gaps())
    for i in range(430):
        x, y, l = p.r.uniform(160, 470), p.r.uniform(140, 530), p.r.uniform(16, 70); c = '#F2EDE0' if i % 5 < 3 else GRAPH; p.line([(x, y), (x - l * .22, y + l)], p.r.uniform(.9, 2), c, wob=.4)
    for x0, y0, x1, y1 in gaps():
        for _ in range(3):                                          # runnels creeping down the glass
            x, y = p.r.uniform(x0 + 3, x1 - 3), p.r.uniform(y0, 440); q = [(x, y)]
            for _ in range(p.r.integers(3, 8)): x = clamp(x + p.r.normal(0, 3), x0 + 2, x1 - 2); y += p.r.uniform(9, 24); q.append((x, y))
            p.line(q, 2, '#F2EDE0'); p.line([(a + 1.7, b) for a, b in q], 1, INK); p.fill([(x + 3 * math.cos(g), y + 4 * math.sin(g)) for g in np.linspace(0, 6.28, 10)], '#F2EDE0'); p.line([(x + 3 * math.cos(g), y + 4 * math.sin(g)) for g in np.linspace(-.4, 2.6, 7)], 1.2)
    save(scale_alpha(p.image(), .85), 'rain.webp')

# ---------------------------------------------------------------- rings, brackets
def ring(p, x, y, k=1.0, ink=False):
    reseed(p, int(x)); c = lambda r, cy, n=30, e=1: [(x + r * math.cos(a), cy + e * r * math.sin(a)) for a in np.linspace(0, 6.283, n)]
    if not ink:
        tone(p, [(x + 6, y - 22), (x + 40, y - 6), (x + 44, y + 50), (x + 8, y + 64), (x + 2, y + 30)], 62, 4.4, .75, 1.2)   # shadow on the wall
        p.fill([(x - 13, y - 30), (x + 13, y - 31), (x + 14, y - 4), (x, y + 3), (x - 14, y - 4)], GRAPH); tone(p, [(x - 13, y - 30), (x + 13, y - 31), (x + 14, y - 4), (x, y + 3), (x - 14, y - 4)], 60, 3.4, lambda a, b: .4 + .5 * (a > x), 1.3)
    p.line([(x - 13, y - 30), (x + 13, y - 31), (x + 14, y - 4), (x, y + 3), (x - 14, y - 4)], 2.8 * k, close=True)
    for d in (-8, 8): p.fill([(x + d + 2.6 * k * math.cos(a), y - 23 + 2.6 * k * math.sin(a)) for a in np.linspace(0, 6.28, 10)], INK)
    p.line(c(24, y + 18), 8.5 * k, wob=.7, close=True); p.line(p.bezier((x - 8, y - 14), (x - 10, y + 6), (x + 10, y + 6), (x + 8, y - 14)), 6.5 * k)
    if not ink: p.line([(x + 24.5 * math.cos(a) - .6, y + 18 + 24.5 * math.sin(a)) for a in np.linspace(2.3, 4.2, 14)], 2, PAPER, wob=.3); p.line([(x + 23 * math.cos(a), y + 17.4 + 23 * math.sin(a)) for a in np.linspace(.5, 1.3, 9)], 1.5, SHADE, wob=.3); p.line([(x - 5, y - 9), (x - 5, y - 2)], 1.5, SHADE)
def rings(): p = Pen(W, H, 6); [ring(p, *r) for r in RINGS]; save(paperize(p.image()), 'rings.webp')
def ink_rings(): p = Pen(W, H, 6); [ring(p, *r, 1.35, True) for r in RINGS]; p.save('ink_rings.webp')
def bracket(p, x, y, s, k=1.0, ink=False):
    """An iron shoe: flat plate nailed to the boards, strap over the foot."""
    reseed(p, int(x)); q = lambda *t: [(x + a * s, y + b * s) for a, b in t]
    pl = q((-34, -4), (-28, -9), (28, -10), (36, -5), (32, 5), (-30, 7)); st = q((-15, -30), (14, -31), (16, -6), (-17, -4))
    if not ink: tone(p, q((-44, -2), (44, -6), (56, 6), (-30, 13)), 0, 2.6, .85, 1.8); p.fill(pl, GRAPH); tone(p, pl, 12, 3, .5, 1.2)
    else: p.fill(pl, INK)
    p.line(pl, 2.8 * k, close=True); p.fill(st, INK if ink else IRON); p.line(st, 2.4 * k, close=True)
    if not ink: p.line(q((-32, 5), (31, 3)), 1.4, SHADE); p.line(q((-10, -28), (-11, -8)), 1.8, SHADE); p.line(q((-14, -18), (14, -19)), 1.2, SHADE)
    for a, b in ((-24, -2), (24, -3)):
        p.fill([(x + a * s + 4.2 * k * s * math.cos(g), y + b * s + 3 * k * s * math.sin(g)) for g in np.linspace(0, 6.28, 12)], INK)
        if ink: p.line([(x + a * s + 5.6 * s * math.cos(g), y + b * s + 4 * s * math.sin(g)) for g in np.linspace(0, 6.28, 16)], 1.3, SHADE, wob=.2)
        if not ink: p.fill([(x + a * s - 1.2 + 1.8 * s * math.cos(g), y + b * s - 1 + 1.3 * s * math.sin(g)) for g in np.linspace(0, 6.28, 8)], PAPER, wob=0)
def ink_brackets(): p = Pen(W, H, 7); [bracket(p, *f, 1.25, True) for f in FEET]; p.save('ink_brackets.webp')

# ---------------------------------------------------------------- bed
K = 3072 / 2224                                                    # the notes below are in 2224-px-wide coordinates of the scan
BX, BY = (lambda x: 842.7 + .2867 * x), (lambda y: 360 + .2707 * y)
def bed_iron():
    """Split the 1910 engraving into headboard + side rail, and footboard; tubes opaque, gaps clear, springs gone."""
    g = cv2.imread(SRC + 'reference/ironbed_1910_LesDessousElegants_p49.png', 0); h, w = g.shape; ink = g < 128
    lab_in = cv2.distanceTransform((~ink).astype(np.uint8), cv2.DIST_L2, 5); n, lab, st, _ = cv2.connectedComponentsWithStats((~ink).astype(np.uint8), connectivity=4)
    mx = np.zeros(n); np.maximum.at(mx, lab.ravel(), lab_in.ravel()); solid = ink | (mx[lab] < 20)     # thin whites are highlights on the iron
    def rgba(mask):
        o = np.zeros((h, w, 4), np.uint8); o[..., :3] = [int(c * 255) for c in rgb(PAPER)]; o[ink, :3] = [int(c * 255) for c in rgb(INK)]; o[..., 3] = 255 * (mask & solid); return o
    def draw(polys=(), lines=()):
        m = np.zeros((h, w), np.uint8); [cv2.fillPoly(m, [np.int32(np.array(q) * K)], 1) for q in polys]; [cv2.polylines(m, [np.int32(np.array(q) * K)], False, 1, int(t * K)) for q, t in lines]; m[int(1553 * K):] = 0; return m > 0
    head = draw([[(20, 0), (1210, 0), (1210, 700), (960, 700), (960, 885), (112, 885), (112, 1345), (20, 1345)], [(90, 1118), (965, 1300), (965, 1350), (90, 1182)]], [([(1160, 180), (1160, 1100)], 74)])
    arch = [(1005, 790), (1012, 720), (1035, 655), (1080, 605), (1140, 580), (1210, 572), (2000, 562), (2075, 585), (2130, 630), (2160, 690), (2172, 790)]
    X = [1166, 1298, 1428, 1576, 1714, 1855, 2003]
    foot = draw([], [(arch, 78), ([(1003, 780), (1003, 1560)], 74), ([(2172, 780), (2172, 1560)], 74), ([(1040, 799), (2140, 786)], 56), ([(1045, 1420), (2140, 1405)], 56), ([(1080, 735), (2100, 708)], 62)] + [([(x, 700), (x, 860)], 66) for x in X] + [([(x, 840), (x, 1380)], 29) for x in X] + [([(x, 1362), (x, 1460)], 66) for x in X] + [([(1003, y), (1003, y + 60)], 96) for y in (770, 1265, 1395, 1510)] + [([(2172, y), (2172, y + 60)], 104) for y in (755, 1255, 1360, 1500)])
    def place(o):                                                   # scan -> stage at 2x, then down
        o = o.astype(np.float32); o[..., :3] *= o[..., 3:] / 255; s = 4
        A = np.float32([[.2867 / K * s, 0, 842.7 * s], [0, .2707 / K * s, 360 * s]]); x0, y0 = 830, 350; A[:, 2] -= (x0 * s, y0 * s); o = cv2.GaussianBlur(o, (0, 0), .8)
        o = cv2.warpAffine(o, A, (680 * s, 450 * s), flags=cv2.INTER_LINEAR); o = cv2.resize(o, (680, 450), interpolation=cv2.INTER_AREA); al = np.maximum(o[..., 3:], 1e-3); o[..., :3] *= 255 / al
        full = np.zeros((H, W, 4), np.uint8); full[y0:y0 + 450, x0:x0 + 680] = o.clip(0, 255); return full
    a, b = rgba(head), place(rgba(foot)); a = place(a)
    a[708:742, 840:885] = a[np.linspace(695, 712, 34).astype(int), 840:885]                       # lengthen the back leg to reach the boards
    return Image.fromarray(a, 'RGBA'), Image.fromarray(b, 'RGBA')
def bed():
    A, C = bed_iron(); u = Pen(W, H, 8); reseed(u, 91)
    # dark under the bed: gives it weight and hides wall and skirting
    un = [(872, 636), (1118, 700), (1462, 712), (1472, 778), (1130, 782), (866, 738)]; u.fill(un, mix(GRAPH, DARK, .45)); u.fill([(862, 736), (1130, 779), (1470, 779), (1496, 792), (1120, 799), (850, 745)], mix(GRAPH, DARK, .2))
    tone(u, un, 0, 3.4, .95, 1.9); tone(u, un, 48, 5, .8, 1.6); tone(u, [(846, 740), (1130, 776), (1476, 776), (1540, 790), (1120, 812), (838, 750)], 2, 3.2, .9, 1.7); tone(u, [(1300, 770), (1540, 776), (1580, 794), (1330, 806)], 4, 4, .7, 1.4)
    p = Pen(W, H, 9); reseed(p, 92)
    BL, BR, FR, FL = map(np.array, ((872., 592.), (1150., 584.), (1456., 634.), (1112., 642.)))
    pt = lambda a, v: tuple((1 - v) * ((1 - a) * BL + a * BR) + v * ((1 - a) * FL + a * FR))
    side = [BL, FL, (1112, 706), (872, 650)]; end = [FL, FR, (1456, 700), (1112, 708)]
    p.fill([BL, BR, FR, FL], PAPER); p.fill(side, mix(PAPER, SHADE, .7)); p.fill(end, mix(SHADE, GRAPH, .25))
    tone(p, side, 11, 4.4, lambda x, y: .3 + .5 * (y > 604 + (x - 872) * .23 + 34), 1.1); p.line([BL, FL], 2.2); p.line([(872, 650), (1112, 706)], 2.6)
    for i in range(9): X, Y = 884 + i * 27, 624 + i * 6.1; p.line([(X - 4, Y - 3), (X + 4, Y + 3)], 1.5); p.line([(X + 3, Y - 4), (X - 3, Y + 4)], 1.5)     # tufting
    # pillow, still dented
    pil = p.bezier((888, 606), (876, 590), (882, 562), (896, 546)) + p.bezier((896, 546), (902, 536), (930, 535), (962, 536)) + p.bezier((962, 536), (990, 545), (1022, 546), (1050, 534)) + p.bezier((1050, 534), (1086, 528), (1112, 530), (1124, 540)) + p.bezier((1124, 540), (1136, 556), (1144, 578), (1138, 594)) + p.bezier((1138, 594), (1090, 606), (1040, 604), (1004, 612)) + p.bezier((1004, 612), (960, 618), (916, 616), (888, 606))
    p.fill(pil, '#EDE6D4', wob=0); p.c.save(); p.path(pil); p.c.clip()
    dent = p.bezier((956, 552), (980, 540), (1040, 542), (1066, 554)) + p.bezier((1066, 554), (1078, 576), (1052, 594), (1016, 596)) + p.bezier((1016, 596), (972, 598), (944, 576), (956, 552))
    tone(p, dent, 24, 3.6, lambda x, y: .95 - .75 * clamp((x - 965) / 85), 1.25, seg=(10, 30)); tone(p, dent, 66, 5, lambda x, y: .75 - .9 * clamp((x - 965) / 60), 1.1, seg=(8, 20))
    for q in (((896, 548), (920, 552), (940, 556), (954, 562)), ((890, 570), (914, 566), (934, 568), (950, 574)), ((898, 600), (924, 590), (940, 588), (962, 588)), ((1122, 542), (1104, 548), (1086, 554), (1072, 558)), ((1134, 568), (1112, 566), (1094, 570), (1074, 572)), ((1134, 592), (1110, 584), (1086, 584), (1060, 588)), ((984, 544), (990, 552), (988, 560), (992, 566)), ((1036, 542), (1030, 552), (1032, 558), (1026, 564)), ((1000, 608), (1004, 600), (1002, 596), (1008, 590))): p.line(p.bezier(*q), 1.8)
    tone(p, [(884, 596), (1142, 580), (1142, 600), (1000, 618), (884, 612)], -6, 3, .75, 1.2, seg=(12, 40)); tone(p, [(1100, 528), (1134, 534), (1146, 596), (1112, 602)], 74, 3.6, .75, 1.2, seg=(10, 30)); tone(p, [(884, 540), (908, 536), (904, 608), (878, 606)], 80, 5, .4, 1, seg=(8, 24)); p.c.restore(); p.line(pil, 2.8, wob=.5)
    # sheet thrown back, blanket rucked toward the foot and dragged over the near side
    sh = [pt(-.04, .30)] + p.bezier(pt(.2, .20), pt(.45, .30), pt(.7, .18), pt(1.0, .34)) + [pt(1.02, .62), pt(.5, .60), pt(-.02, .62), (968, 676), (938, 668)]
    p.fill(sh, '#EFE8D7'); tone(p, sh, 66, 5, .33, 1); p.line(sh, 2.4, close=True)
    for q in (((952, 612), (990, 600), (1040, 606), (1100, 596)), ((950, 622), (1010, 610), (1060, 616), (1130, 602)), ((944, 640), (958, 632), (964, 650), (962, 672))): p.line(p.bezier(*q), 1.6)
    BLK = mix(SHADE, GRAPH, .38); top = p.bezier((968, 614), (1010, 590), (1062, 606), (1110, 594)) + p.bezier((1110, 594), (1160, 574), (1190, 598), (1240, 590)) + p.bezier((1240, 590), (1300, 578), (1330, 608), (1380, 604)) + p.bezier((1380, 604), (1420, 602), (1444, 616), (1460, 634))
    bl = top + [(1458, 694), (1300, 697), (1114, 703)] + p.bezier((1108, 722), (1086, 706), (1064, 720), (1040, 700)) + p.bezier((1040, 700), (1018, 706), (1000, 684), (976, 692)) + [(962, 654)]
    p.fill(bl, BLK, wob=0); p.c.save(); p.path(bl); p.c.clip()
    face = [(964, 624), (1112, 648), (1112, 730), (950, 700)]; front = [(1112, 648), (1470, 638), (1470, 710), (1112, 712)]
    tone(p, face, 74, 3.8, lambda x, y: .45 + .4 * clamp((y - 660) / 40), 1.3, seg=(14, 40)); tone(p, front, 88, 3.4, lambda x, y: .8 + .2 * clamp((x - 1300) / 120), 1.5, seg=(14, 40))
    tone(p, [(960, 590), (1460, 575), (1460, 640), (1112, 648), (964, 624)], 14, 4, lambda x, y: .32 + .45 * clamp((x - 1150) / 300), 1.15, seg=(12, 44))
    for q in (((990, 612), (1040, 624), (1090, 606), (1150, 622)), ((1060, 604), (1110, 620), (1160, 600), (1216, 626)), ((1150, 592), (1180, 612), (1250, 604), (1276, 634)), ((1240, 592), (1272, 616), (1330, 610), (1360, 632)), ((1320, 602), (1350, 620), (1400, 614), (1430, 630)), ((1000, 626), (1004, 650), (992, 668), (1000, 686)), ((1040, 634), (1050, 660), (1036, 680), (1044, 698)), ((1080, 642), (1084, 664), (1072, 690), (1084, 710))):
        b = p.bezier(*q); p.line(b, 3.4); p.line([(x + 1, y + 4) for x, y in b], 1.4); p.line([(x, y - 3.4) for x, y in b], 1.7, PAPER)
    for o in (0, 9): p.line([(x, y - 14 - o) for x, y in p.bezier((1112, 722), (1084, 708), (1064, 722), (1040, 702)) + p.bezier((1040, 702), (1018, 706), (1000, 686), (966, 694))], 3 if o else 1.6)          # woven border
    p.line([(964, 624), (1112, 648), (1466, 638)], 2.2); p.line([(1112, 648), (1113, 720)], 2.4); p.c.restore(); p.line(bl, 2.8, wob=.4, close=True)
    q = Pen(W, H, 10); [bracket(q, *f) for f in FEET]
    im = paperize(u.image()); im.alpha_composite(A); im.alpha_composite(paperize(p.image())); im.alpha_composite(C); im.alpha_composite(q.image()); save(im, 'bed.webp', 88)

# ---------------------------------------------------------------- washstand
def washstand():
    p = Pen(W, H, 11); reseed(p, 101); T = lambda *a, **k: tone(p, *a, **k); el = lambda cx, cy, rx, ry, a=0, b=6.283, n=28: [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(a, b, n)]
    T([(540, 742), (706, 742), (770, 758), (600, 764)], 3, 3, .85, 1.8)                                                 # cast shadow, away from the window
    un = [(556, 600), (686, 600), (686, 734), (556, 734)]; p.fill(un, mix(GRAPH, DARK, .2)); T(un, 90, 3.6, .9, 1.7); T(un, 40, 5, .7, 1.5)
    for x0, x1, y1 in ((560, 572, 736), (672, 684, 736)): p.fill(box(x0, 600, x1, y1), WOODD); p.line(box(x0, 600, x1, y1), 1.6, close=True)
    p.fill([(552, 690), (688, 690), (696, 702), (544, 702)], SHADE); p.fill(box(544, 702, 696, 709), WOODD); p.line([(552, 690), (688, 690), (696, 702), (696, 709), (544, 709), (544, 702)], 2, close=True); p.line([(544, 702), (696, 702)], 1.5); T([(552, 690), (688, 690), (696, 702), (544, 702)], 0, 3, lambda x, y: .3 + .5 * (x > 620), 1.1)
    pail = [(604, 652), (648, 652), (643, 696), (609, 696)]; p.fill(pail, '#E3DAC6'); T(pail, 90, 3, lambda x, y: .15 + .8 * (x > 628), 1.2); p.line(pail, 2, close=True); p.fill(el(626, 652, 22, 5), INK); p.line(el(626, 652, 22, 5), 1.8, SHADE); p.line(el(626, 652, 24, 22, .2, 2.94), 1.5, SHADE)
    fr = box(546, 550, 694, 606); p.fill(fr, WOOD); T(fr, 0, 3.6, lambda x, y: .4 + .35 * (x > 640) + .35 * (y < 558), 1.2); p.line(fr, 2.6, close=True)
    dr = box(560, 562, 680, 597); p.fill(dr, mix(SHADE, GRAPH, .2)); T(dr, 0, 4, .5, 1.1, seg=(20, 60)); p.line(dr, 2, close=True); p.line([(561, 598.5), (682, 598.5), (682, 563)], 2.4)
    for x in (594, 646): p.fill(el(x, 580, 5.5, 5.5), PAPER); p.line(el(x, 580, 5.5, 5.5), 2); p.line(el(x + 1, 581, 3, 3, 0, 1.8), 1.6)
    for x, s in ((548, 1), (692, -1)):                                                                              # turned front legs
        L = [(5, 606), (6.5, 616), (4, 624), (7, 640), (5, 672), (7.5, 684), (7.5, 712), (4, 720), (6, 730), (3.5, 742)]; q = [(x - a, y) for a, y in L] + [(x + a, y) for a, y in L[::-1]]
        p.fill(q, mix(SHADE, GRAPH, .3), wob=.3); T(q, 90, 2.6, lambda a, b: .25 + .7 * (a > x), 1.2, seg=(10, 30)); p.line(q, 2.2, wob=.4, close=True); [p.line([(x - 7, y), (x + 7, y)], 1.7) for y in (624, 684, 712)]
    top = [(550, 526), (690, 526), (700, 541), (540, 541)]; p.fill(top, '#EAE2CF'); p.fill(box(540, 541, 700, 551), SHADE); T(box(540, 542, 700, 551), 0, 2.8, .7, 1.2); p.line(top, 2, close=True); p.line(box(540, 541, 700, 551), 2.4, close=True)
    bk = p.bezier((552, 527), (552, 490), (560, 500), (590, 492)) + p.bezier((590, 492), (612, 480), (630, 480), (650, 492)) + p.bezier((650, 492), (680, 500), (688, 490), (688, 527)); p.fill(bk, '#DFD6C1'); T(bk, 90, 4, lambda x, y: .3 + .5 * (x > 640), 1.1); p.line(bk, 2.4); p.line([(556, 530), (600, 527)], 1.2, GRAPH); p.line([(640, 533), (672, 536)], 1, GRAPH)
    bowl = p.bezier((566, 507), (572, 532), (592, 536), (598, 537)) + p.bezier((628, 537), (636, 536), (656, 532), (662, 507)); p.fill(bowl, PAPER); T(bowl, 72, 3, lambda x, y: .15 + .85 * clamp((x - 600) / 50), 1.2, seg=(8, 22)); p.line(bowl, 2.4); p.fill(el(614, 507, 49, 8), mix(SHADE, GRAPH, .3)); T(el(614, 507, 49, 8), 0, 2.6, lambda x, y: .85 if x < 625 else .3, 1.2); p.line(el(614, 507, 49, 8), 2.2)
    jug = p.bezier((596, 508), (582, 498), (588, 482), (604, 474)) + p.bezier((604, 474), (607, 466), (602, 462), (597, 456)) + [(622, 459), (634, 456)] + p.bezier((630, 464), (626, 468), (626, 472), (630, 476)) + p.bezier((630, 476), (644, 484), (648, 500), (634, 509)); p.fill(jug, '#EBE3D1'); T(jug, 80, 2.8, lambda x, y: .1 + .9 * clamp((x - 612) / 18), 1.2, seg=(7, 20)); p.line(jug, 2.5, wob=.5, close=True)
    p.line(p.bezier((632, 462), (654, 456), (658, 480), (643, 492)), 3.4); p.line(p.bezier((600, 478), (610, 482), (620, 482), (632, 478)), 1.4)
    tw = [(700, 556), (718, 558), (720, 640), (712, 644), (704, 638), (698, 642)]; p.line([(694, 556), (722, 556)], 4); p.fill(tw, '#EDE6D4'); T(tw, 90, 3.6, .5, 1.2); p.line(tw, 2, close=True); [p.line([(699, y), (720, y)], 1.6) for y in (620, 626)]
    save(paperize(p.image()), 'washstand.webp', 87)

# ---------------------------------------------------------------- light, shadow, marks
def quadmap(q, s, t): a, b, c, d = map(np.array, q); return tuple((1 - t) * ((1 - s) * a + s * b) + t * ((1 - s) * d + s * c))
def patch(p, q, col, sp=10, n=9, frac=.33):
    """Window-shaped light cut by the n bar shadows and the sash rail."""
    for t0, t1 in ((0, .475), (.525, 1)):
        for k in range(n + 1):
            a, b = (k + (frac / 2 if k else 0)) / (n + 1), (k + 1 - (frac / 2 if k < n else 0)) / (n + 1)
            p.fill([quadmap(q, a, t0), quadmap(q, b, t0), quadmap(q, b, t1), quadmap(q, a, t1)], col, wob=1.3)
            for s, d in ((a, -1), (b, 1)):                          # scratchy edge, like tone lifted from the plate
                for _ in range(16): t = p.r.uniform(t0, t1); X, Y = quadmap(q, s, t); X2, Y2 = quadmap(q, s, min(t + .1, t1)); o = d * p.r.uniform(1, 5); p.line([(X + o, Y), (X2 + o, Y2)], p.r.uniform(.7, 1.6), col, wob=.4)
def light_day(): p = Pen(W, H, 12); patch(p, [(470, 742), (860, 742), (1330, 1072), (640, 1072)], '#F3EEE0'); save(scale_alpha(p.image(), .5), 'light_day.webp')
def light_moon(): p = Pen(W, H, 13); patch(p, [(742, 150), (1050, 118), (1064, 618), (756, 664)], '#E9E8E1'); save(scale_alpha(p.image(), .5), 'light_moon.webp')
def shadow_bars():
    p = Pen(W, H, 14); clip_boxes(p, [(0, 46, 118, 700), (482, 46, W, 700), (118, 46, 482, 108), (118, 577, 482, 700)])      # not on the window it comes through
    for k in range(9):
        x = 70 + k * 208; w = 30 + k * 2.2; s = 34 + (k - 4) * 9; q = [(x - w - s, 40), (x + w - s, 40), (x + w + s, 705), (x - w + s, 705)]; p.fill(q, DARK, wob=2); tone(p, [(q[0][0] - 9, 40), (q[1][0] + 9, 40), (q[2][0] + 9, 705), (q[3][0] - 9, 705)], math.degrees(math.atan2(665, 2 * s)), 4.6, .8, 2.2, DARK, (40, 160))
    save(scale_alpha(p.image(), .56), 'shadow_bars.webp')
def mark_(name, d, al, seed=15):
    """The smooch: a long low smear at shoulder height of someone creeping."""
    p = Pen(W, H, seed); wave = lambda x: 664 + 3 * math.sin(x / 170) + 2 * math.sin(x / 47); C = mix(GRAPH, INK, .5)
    for i in range(int(900 * d)):
        x, l = p.r.uniform(-60, W), p.r.uniform(40, 260); o = p.r.normal(0, 4.6); o = clamp(o, -11, 11)
        p.line([(t, wave(t) + o + .8 * math.sin(t / 23 + i)) for t in np.linspace(x, x + l, 8)], p.r.uniform(.8, 3.4), C, wob=.6)
    for i in range(int(60 * d)): x = p.r.uniform(0, W); tone(p, [(x, 653), (x + 50, 652), (x + 44, 676), (x - 4, 675)], p.r.uniform(-14, 14), 4, .6, 1.5, C, (10, 30))
    a = np.asarray(p.image()).copy(); g = np.random.default_rng(3).normal(0, 1, (1, 26)).astype(np.float32); f = np.clip(.8 + .28 * cv2.resize(g, (W, 1), interpolation=cv2.INTER_CUBIC), .35, 1.2); a[..., 3] = (a[..., 3] * f * al).clip(0, 255); save(Image.fromarray(a, 'RGBA'), name)
def mark(): mark_('mark.webp', .8, .34)
def mark_dark(): mark_('mark_dark.webp', 1.7, .85)

# ---------------------------------------------------------------- plaster, patches, grain
def plaster_rgb():
    g = cv2.cvtColor(cv2.imread(SRC + 'texture/peeling_painted_wall_diff_2k.jpg'), cv2.COLOR_BGR2LAB).astype(np.float32)[900:900 + H, 100:100 + W]
    L = g[..., 0]; lo = cv2.GaussianBlur(L, (0, 0), 60); d = (L - lo); chip = cv2.GaussianBlur(np.clip((146 - g[..., 1]) / 10, 0, 1), (0, 0), 1)   # where the red paint is gone
    f = 1 + d / 115 - .17 * chip + (lo - lo.mean()) / 420 - .42 * np.clip((-d - 9) / 7, 0, 1); r = np.random.default_rng(8)
    for sc, k in ((240, .035), (70, .018)): f += k * cv2.resize(r.normal(0, 1, (H // sc + 2, W // sc + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    base = np.array(rgb(PLASTER)) * 255; return (base * np.clip(f, .35, 1.09)[..., None]).clip(0, 236)
def plaster():
    p = Pen(W, H, 16); C = mix(GRAPH, INK, .35)
    def crack(x, y, a, n, w):
        q = [(x, y)]                                                # a crack keeps its heading but jumps about it
        for i in range(n):
            b = a + p.r.choice([-1, 1]) * p.r.uniform(.15, .85); l = p.r.uniform(8, 30); x += l * math.cos(b); y += l * math.sin(b); q.append((x, y))
            if p.r.random() < .22 and w > 1: crack(x, y, a + p.r.choice([-1, 1]) * p.r.uniform(.6, 1.3), n // 3, w * .6)
        for A, B in zip(q, q[1:]): p.line([A, B], w * p.r.uniform(.6, 1.2), C, wob=.5, taper=.8)
        p.line([(a + 2.6, b + 1.6) for a, b in q], w * .5, PAPER, wob=.6)
    for a in ((60, 50, 1.2, 26, 2.6), (1240, 60, 1.8, 30, 2.8), (700, 690, -1.2, 22, 2.2), (1880, 420, 2.9, 22, 2.4), (1000, 230, .3, 20, 1.8), (520, 60, 1.4, 18, 2)): crack(*a)
    for _ in range(26):                                             # nail and tack holes, little spalls
        x, y = p.r.uniform(20, 1900), p.r.uniform(60, 690); s = p.r.uniform(1.5, 3.4); p.fill([(x + s * math.cos(g), y + s * math.sin(g)) for g in np.linspace(0, 6.28, 9)], INK); tone(p, [(x + 2, y), (x + 13, y + 4), (x + 8, y + 15)], 50, 3, .7, .9, C, (4, 12))
    tone(p, box(0, 40, W, 130), 0, 7, lambda x, y: .5 - (y - 40) / 180, 1, C); tone(p, box(0, 40, 90, 700), 90, 7, lambda x, y: .55 - x / 170, 1, C); tone(p, box(1500, 40, W, 700), 90, 7, lambda x, y: (x - 1600) / 900, 1, C)
    im = Image.fromarray(plaster_rgb().astype(np.uint8)).convert('RGBA'); im.alpha_composite(scale_alpha(p.image(), .8)); save(im.convert('RGB'), 'plaster.webp', 84)
def torn(r, pts, rough=5, step=6):
    """Polygon -> ragged tear outline."""
    P = np.array(list(pts) + [pts[0]], float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, L[-1], max(12, int(L[-1] / step)))[:-1]; n = np.cumsum(r.normal(0, rough * .45, (len(t), 2)), 0); n -= np.linspace(0, 1, len(t))[:, None] * n[-1]; n -= cv2.blur(n.astype(np.float32), (1, 15)) * .75
    return (np.c_[np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])] + n + r.normal(0, rough * .22, (len(t), 2))).tolist()
def surf(rgbim):
    a = np.asarray(rgbim.convert('RGBA'))[..., [2, 1, 0, 3]].copy(order='C'); return cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, a.shape[1], a.shape[0]), a
def paint(p, poly, S, mat=None):
    pat = cairo.SurfacePattern(S[0]); pat.set_extend(cairo.EXTEND_REFLECT); mat and pat.set_matrix(mat); p.path(poly); p.c.set_source(pat); p.c.fill()
def patches():
    S = surf(Image.open(OUT + 'plaster.webp')); p = Pen(W, H, 17); r = np.random.default_rng(5)
    for q in ([(902, 404), (908, 340), (902, 300), (918, 268), (930, 262), (940, 300), (952, 290), (958, 240), (974, 200), (984, 204), (988, 250), (1000, 292), (1014, 270), (1046, 256), (1076, 224), (1086, 230), (1080, 274), (1108, 296), (1096, 326), (1118, 350), (1120, 384), (1090, 408), (1050, 396), (1004, 418), (960, 400), (930, 416)],
              [(1150, 414), (1156, 372), (1144, 336), (1166, 312), (1176, 262), (1194, 252), (1204, 208), (1214, 206), (1222, 268), (1240, 300), (1226, 340), (1238, 396), (1204, 418), (1180, 402)], [(1128, 226), (1142, 206), (1150, 240), (1140, 272), (1130, 262)]):
        rim = torn(r, [((x - np.mean([a for a, _ in q])) * 1.07 + np.mean([a for a, _ in q]), (y - np.mean([b for _, b in q])) * 1.06 + np.mean([b for _, b in q])) for x, y in q], 5); t = torn(r, q, 5)
        p.fill(rim, '#EFE8D8', wob=0); tone(p, rim, 62, 4, .3, .8, GRAPH, (5, 14)); paint(p, t, S); p.c.save(); p.path(t); p.c.clip()
        X = np.array(t); [p.line([(a + 3.5, b + 4), (c + 3.5, d + 4)], 5, mix(GRAPH, INK, .3), wob=0) for (a, b), (c, d) in zip(X[::1], np.roll(X, -1, 0)) if c - a > 0 or d - b < 0]    # paper edge throws a thin shadow
        c = X.mean(0); tone(p, t, 56, 5, lambda x, y: .16 + .4 * (x < c[0] - 24), 1, GRAPH, (8, 26)); 
        for _ in range(5): x, y = c + r.normal(0, 26, 2); [p.line([(x + k * 4, y), (x + k * 4 - 5, y + r.uniform(16, 34))], 1.3, GRAPH) for k in range(3)]     # fingernails
        p.c.restore(); p.line(t, 1.5, wob=0, close=True); p.line(rim, 1, mix(GRAPH, INK, .3), wob=0, close=True)
    for x, y, l in ((1190, 262, 60),):                              # shreds still hanging
        q = p.bezier((x - 8, y - 8), (x - 9, y + l * .5), (x + 5, y + l * .7), (x + 2, y + l)) + p.bezier((x + 2, y + l), (x + 14, y + l * .6), (x + 6, y + l * .4), (x + 9, y - 8)); p.fill(q, SHADE); tone(p, q, 80, 3, .55, 1, seg=(6, 16)); p.line(q, 1.7, close=True)
    for q in ([(1036, 318), (1062, 304), (1068, 330), (1056, 372), (1044, 360)], [(958, 336), (974, 322), (980, 350), (964, 366)]):                  # islands of paper she could not shift
        t = torn(r, q, 4); m = np.mean(q, 0); p.fill([(x + 4, y + 5) for x, y in t], mix(GRAPH, INK, .3), wob=0); p.fill([(m[0] + (x - m[0]) * 1.2, m[1] + (y - m[1]) * 1.14) for x, y in t], '#EFE8D8', wob=0); p.erase(t); p.line(t, 1.5, wob=0, close=True)
    save(p.image(), 'patches.webp', 87)
def grain():
    g = cv2.resize(cv2.imread(SRC + 'paper/ambientcg_Paper006_2K_Color.jpg', 0), (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32); t = np.tile(g, (3, 3)); d = (t - cv2.GaussianBlur(t, (0, 0), 12))[512:1024, 512:1024]; d /= d.std()
    r = np.random.default_rng(2); f = np.zeros((512 * 3, 512 * 3), np.float32)
    for _ in range(420):                                            # long pulp fibres, wrapped so the tile closes
        x, y = r.uniform(512, 1024, 2); a = r.uniform(0, 6.28); q = [(x, y)]
        for _ in range(7): a += r.normal(0, .35); x += 5 * math.cos(a); y += 5 * math.sin(a); q.append((x, y))
        c = float(r.choice([-1, 1]) * r.uniform(1, 2.6)); [cv2.polylines(f, [np.int32((np.array(q) + (ox, oy)) * 8)], False, c, 1, cv2.LINE_AA, 3) for ox in (-512, 0, 512) for oy in (-512, 0, 512)]
    d = d + f[512:1024, 512:1024]; o = np.zeros((512, 512, 4), np.uint8); o[..., :3] = [int(c * 255) for c in rgb(INK)]; o[d > 0, :3] = [int(c * 255) for c in rgb(PAPER)]; o[..., 3] = np.clip(np.where(d > 0, d * 10, -d * 15), 0, 62); save(Image.fromarray(o, 'RGBA'), 'grain.webp', 90)

# ---------------------------------------------------------------- pieces of the wallpaper
def wall():
    if os.path.exists(OUT + 'wp_base_a.webp'): return Image.open(OUT + 'wp_base_a.webp').convert('RGB')
    c = Image.open(SRC + 'story/small_maynard_1899_pg1.jpg').convert('RGB').crop((220, 1640, 2420, 3340)); a = np.asarray(c, float); t = np.clip((a[..., 2] - 45) / 70, 0, 1)[..., None]
    o = (np.array(rgb(YELD)) * (1 - t) + np.array(rgb(YEL)) * t) * 255; o = Image.fromarray(o.astype(np.uint8)).resize((960, 742)); w = Image.new('RGB', (W, H)); [w.paste(o, (x, y)) for x in (0, 960) for y in (0, 742)]; return w
FL = [(746, 540), (834, 543), (833, 600), (836, 659), (790, 662), (745, 657)]
def flap():
    p = Pen(W, H, 18); r = np.random.default_rng(6); S = surf(wall()); t = torn(r, FL, 3.2, 5); p.fill([(790 + (x - 790) * (1 + .05 * clamp((y - 560) / 90)), y + 5 * clamp((y - 560) / 90)) for x, y in t], DARK, wob=0); p.fill([(790 + (x - 790) * (1 + .03 * clamp((y - 560) / 90)), y + 2.4 * clamp((y - 560) / 90)) for x, y in t], mix(PAPER, YEL, .25), wob=0); paint(p, t, S)
    tone(p, [(800, 620), (836, 600), (838, 662), (790, 662)], -42, 4.4, .6, 1.1, seg=(8, 24)); [p.line([a, b], .5 + 1.5 * clamp((a[1] - 545) / 60), wob=0, taper=1) for a, b in zip(t, t[1:]) if a[1] > 549]
    cu = [(812, 663), (838, 634), (816, 640)]; p.fill([(812, 664), (838, 664), (838, 633)], DARK); p.fill(cu, mix(PAPER, YEL, .3)); tone(p, cu, 40, 3, .5, 1, seg=(5, 14)); p.line(cu, 2, close=True); p.line([(760, 548), (768, 590), (764, 640)], 1, YELD); save(p.image(), 'flap.webp', 88)
def flap_open():
    """Hinged at the top: the sheet bellies out and shows its back and the dark behind it."""
    p = Pen(W, H, 19); r = np.random.default_rng(6); S = surf(wall()); hole = torn(r, FL, 3, 5); p.fill(hole, DARK, wob=0); tone(p, hole, 90, 3.4, .9, 1.6); tone(p, box(746, 610, 834, 664), 30, 5, .7, 1.3, GRAPH); p.line(hole, 1.8, wob=0, close=True)
    sh = [(748, 650), (836, 600), (872, 640), (862, 676), (800, 682)]; tone(p, sh, 58, 3.6, .8, 1.7)
    f = [(746, 541), (834, 543)] + p.bezier((834, 543), (850, 566), (858, 590), (846, 612)) + [(806, 622)] + p.bezier((762, 632), (752, 610), (744, 580), (746, 541)); f = torn(r, f, 1.6, 6); m = cairo.Matrix(); m.scale(1, 1.18); m.translate(0, -84); paint(p, f, S, m)
    tone(p, [(800, 543), (860, 543), (862, 620), (820, 622)], 82, 4, lambda x, y: .35 + (x - 800) / 70, 1.2, seg=(10, 34)); p.line(f, 2, wob=0, close=True)
    back = p.bezier((762, 634), (790, 612), (824, 604), (848, 610)) + p.bezier((848, 610), (858, 622), (846, 636), (828, 640)) + p.bezier((828, 640), (806, 640), (780, 648), (762, 634)); p.fill(back, mix(PAPER, YEL, .22), wob=0); tone(p, back, 24, 3.2, .6, 1, seg=(8, 26)); p.line(back, 2.3, wob=.5, close=True); save(p.image(), 'flap_open.webp', 88)
def scraps():
    p = Pen(W, H, 20); r = np.random.default_rng(12); S = surf(wall()); pcs = []
    for i in range(84):
        g = r.random(); heap = g < .62; x = clamp(1010 + r.normal(0, 190), 560, 1420) if heap else r.uniform(530, 1450); hump = math.exp(-((x - 1010) / 200) ** 2)
        pcs.append(((790 + r.uniform(0, 1) * 46 - hump * 34 * r.random()) if heap else r.uniform(748, 836), x, i, heap))
    base = [(700, 812), (790, 786), (900, 766), (1010, 758), (1120, 764), (1230, 782), (1310, 806), (1330, 830), (1180, 850), (900, 852), (740, 840)]; tone(p, [(x + 14, y + 8) for x, y in base], 4, 3.4, .9, 2)
    for y, x, i, heap in sorted(pcs):
        page = i % 6 == 0; w, h = (r.uniform(44, 64), r.uniform(22, 32)) if page else ((r.uniform(60, 120), r.uniform(6, 12)) if r.random() < .38 else (r.uniform(26, 60), r.uniform(10, 24))) if heap else (r.uniform(14, 34), r.uniform(5, 12)); a = r.uniform(-.75, .75); c, s = math.cos(a), math.sin(a)
        q0 = [(-w, -h), (w * r.uniform(.5, 1), -h * r.uniform(.6, 1.2)), (w, h * r.uniform(.3, 1)), (w * .1, h * r.uniform(.8, 1.3)), (-w * r.uniform(.7, 1), h)]; f = lambda u, v: (x + u * c - v * s * .8, clamp(y + (u * s * .5 + v * c), 702, 858)); q = [f(*t) for t in q0]; t = torn(r, q, 2.4 if page else 3.6, 6)
        p.c.save(); tone(p, [(u + 9, v + 10) for u, v in t], 6, 3, .95, 1.9); p.c.restore()
        if page:
            p.fill(t, mix(PAPER, YEL, .32), wob=0); p.c.save(); p.path(t); p.c.clip()
            for k in np.arange(-h + 7, h * 1.2, 8.5):
                p.line([f(-w, k + 3), f(w, k + 3)], .8, GRAPH); u = -w * .8                                          # ruled, and her small quick hand
                while u < w * .75: l = r.uniform(6, 17); h1, h2 = r.uniform(1.5, 2.2), r.uniform(0, 6); p.c.set_source_rgb(*rgb(INK)); p.c.set_line_width(.75); p.c.new_path(); [p.c.line_to(*f(u + l * z + 1.1 * math.cos(z * l * h1 + h2), k + (.7 + 2 * math.sin(z * 7 + h2) ** 4) * math.sin(z * l * h1 + h2))) for z in np.linspace(0, 1, 60)]; p.c.stroke(); u += l + 5
            p.c.restore()
        else:
            p.fill([(x + (u - x) * 1.07, y + (v - y) * 1.12) for u, v in t], mix(PAPER, YEL, .2), wob=0); m = cairo.Matrix(); m.translate(r.uniform(200, 1500), r.uniform(200, 600)); m.rotate(-a); m.scale(1.15, 1.8); m.translate(-x, -y); paint(p, t, S, m)
            tone(p, t, 70 + r.uniform(-30, 30), 4, lambda u, v: .1 + .75 * clamp((u - x) / w), 1.1, seg=(6, 20))
        p.line(t, 1.7, wob=0, close=True)
        if r.random() < .42 and (heap or page):                    # one end curls over and shows its back
            A, B, D = np.array(q[1]), np.array(q[2]), np.array(q[0]); e = A + (D - A) * .30; g2 = B + (np.array(q[3]) - B) * .30; lift = np.array([0, -8 - r.uniform(0, 9)]); cu = p.bezier(e, e + lift * 1.6, (A + e) / 2 + lift, (A + B) / 2 + lift * .4) + p.bezier((A + B) / 2 + lift * .4, (B + g2) / 2, g2, g2); p.fill(cu, mix(PAPER, YEL, .2 if not page else .3), wob=0); tone(p, cu, 65, 3, .55, 1, seg=(5, 14)); p.line(cu, 2, close=True, wob=.4)
    save(p.image(), 'scraps.webp', 86)

# ---------------------------------------------------------------- run + self-check
ALL = [plaster, outside, room, bed, washstand, ink_window, ink_rings, ink_brackets, rings, door_open, doorlight, light_day, light_moon, shadow_bars, mark, mark_dark, flap, flap_open, patches, scraps, rain, grain]
def check():
    import colorsys
    for f in ALL:
        n = f.__name__; im = Image.open(OUT + n + '.webp'); a = np.asarray(im.convert('RGBA')); assert im.size == ((512, 512) if n == 'grain' else (W, H)), n
        if n in ('plaster', 'outside'): assert a[..., 3].min() == 255, n
        elif n != 'grain': assert a[..., 3].min() == 0 and a[..., 3].max() > 40, n
        if n not in ('flap', 'flap_open', 'scraps'):
            px = a[a[..., 3] > (160 if a[..., 3].max() > 230 else 30)][:, :3].astype(float); sat = (px.max(1) - px.min(1)) / np.maximum(px.max(1), 1); assert np.mean((sat > .38) & (px.max(1) > 90)) < .002, ('yellow in', n)
    a = np.asarray(Image.open(OUT + 'room.webp'))[..., 3]; assert a[60:92].max() == 0 and a[110:690, 490:1550].max() == 0 and a[60:690, :112].max() == 0, 'wall not clear'
    for x0, y0, x1, y1 in gaps(): m = int((x0 + x1) / 2); assert max(a[170:330, m - 1:m + 2].max(), a[360:515, m - 1:m + 2].max()) < 9, 'bars gap'   # < 9: WebP alpha ringing
    print('check ok')
if __name__ == '__main__':
    want = sys.argv[1:]
    for f in ALL:
        if not want or f.__name__ in want: f()
    if not want or 'check' in want: check()
