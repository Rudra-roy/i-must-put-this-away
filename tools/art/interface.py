"""Journal page, the yellow soaking into it, folded corner, pencil marks, bell, cursor, title plaque.
python3 tools/art/interface.py [page fill corner oldpage marks bell cursor plaque]   (no names = all)
Sources: 1849 and 1882 Lesquereux letters (paper only), 1899 Small, Maynard cover (pattern). Rest is drawn here."""
import sys, os, math, functools, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from ink import *
Image.MAX_IMAGE_PIXELS = None
col = lambda h: np.array(rgb(h))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]

@functools.lru_cache(None)
def noise(w, h, sc, seed):
    """Smooth noise, mean 0, sd 1. sc may be a number or (x, y)."""
    sx, sy = sc if isinstance(sc, tuple) else (sc, sc)
    n = np.random.default_rng(seed).normal(size=(int(h / sy) + 5, int(w / sx) + 5))
    yy, xx = np.mgrid[0:h, 0:w]
    n = nd.map_coordinates(n, [yy / sy + 1, xx / sx + 1], order=3); return (n - n.mean()) / n.std()
def fbm(w, h, sc, seed, oct=4): return sum(noise(w, h, max(1, sc / 2**i), seed + i) * .55**i for i in range(oct))

class Lay:
    """Premultiplied float layer."""
    def __init__(s, w, h): s.p = np.zeros((h, w, 3)); s.a = np.zeros((h, w))
    def over(s, c, a):
        a = np.where(a < 1e-3, 0, np.minimum(a, 1)); s.p = s.p * (1 - a[..., None]) + np.broadcast_to(c, s.p.shape) * a[..., None]; s.a = s.a * (1 - a) + a
    def pil(s, im, x=0, y=0):
        q = np.asarray(im, float) / 255; H, W = s.a.shape; h, w = q.shape[:2]
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H); q = q[y0-y:y1-y, x0-x:x1-x]
        full = np.zeros((H, W, 4)); full[y0:y1, x0:x1] = q; s.over(full[..., :3], full[..., 3])
    def cut(s, m): s.p *= m[..., None]; s.a *= m
    def image(s, size):
        c = np.where(s.a[..., None] > 1e-4, s.p / np.maximum(s.a, 1e-4)[..., None], 0)
        return premul_resize(Image.fromarray((np.dstack([c, s.a]).clip(0, 1) * 255).round().astype(np.uint8), 'RGBA'), size)

def sheet(w, h, src, box, base=PAPER, k=1.0, flip=False):
    """Real old paper: luminance of a clean crop (specks, folds, stains) on the contract's paper colour."""
    im = Image.open(SRC + 'paper/' + src).convert('L').crop(box).resize((w, h), Image.LANCZOS)
    g = np.asarray(im, float); g = g[:, ::-1] if flip else g
    g = nd.median_filter(g, 3) * .4 + g * .6
    d = np.clip((g - np.median(g)) / 255, -.4, .12)
    return np.clip(col(base) * (1 + k * d[..., None] * np.array([1.0, 1.05, 1.2])), 0, 1)
L49, L82 = 'letter_1849_lesquereux_BHL43677647.jpg', 'letter_1882_lesquereux_BHL43677707.jpg'

def torn(w, h, box, seed, amp=5, fibre=6):
    """Hand-torn rectangle -> (whole sheet, printed face). The ring between is bare pulp."""
    yy, xx = np.mgrid[0:h, 0:w]; x0, y0, x1, y1 = box
    d = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)).astype(float)
    d += amp * (.8 * noise(w, h, 150, seed) + .5 * noise(w, h, 34, seed + 1) + .28 * noise(w, h, 9, seed + 2)) + 1.1 * noise(w, h, 2, seed + 3)
    f = d - fibre * np.clip(.75 + .75 * noise(w, h, 46, seed + 4) + .35 * noise(w, h, 5, seed + 5), .05, 3)
    return ss(-.8, .8, d), ss(-.8, .8, f)
def pulp(L, whole, face, tex, seed):
    h, w = whole.shape; st = noise(w, h, (7, 1.6), seed) + noise(w, h, (1.6, 7), seed + 1)
    L.over(np.clip(tex * (1.07 + .035 * st[..., None]), 0, 1), whole)
    L.over(tex, face)
    rim = face * (1 - nd.gaussian_filter(face, 1.5)); L.over(col(GRAPH), rim * .75 * ss(-.6, .9, noise(w, h, 22, seed + 2)))

# ---------------------------------------------------------------- journal page (worked at 2x)
W, H = 2400, 760
@functools.lru_cache(None)
def page_masks():
    under = torn(W, H, (18, 30, 2390, 750), 60, 3, 3); front = torn(W, H, (14, 12, 2372, 728), 11, 6, 7)
    return under, front
def do_page():
    (uw, uf), (fw, ff) = page_masks(); L = Lay(W, H)
    tex = sheet(W, H, L49, (150, 3660, 3690, 4781), k=1.25)
    # two leaves of the notebook showing under the top one
    pulp(L, uw, uf, sheet(W, H, L49, (150, 2560, 3690, 3681), SHADE, 1.2, True), 70)
    p = Pen(W, H, 5, ss=1)
    for off in (6, 11, 17):
        p.line([(26, 728 + off), (900, 733 + off), (1700, 729 + off), (2368, 732 + off)], 2.4, INK, .8, 1.6)
        p.line([(2370 + off * .8, 40), (2373 + off * .8, 400), (2369 + off * .8, 736)], 2.2, INK, .75, 1.6)
    for x in np.arange(30, 2380, 9): p.line([(x, 722), (x - 9, 748)], 1.7, INK, .5, .6)
    for y in np.arange(40, 740, 11): p.line([(2366, y), (2388, y + 9)], 1.7, INK, .5, .6)
    q = np.asarray(p.image(), float) / 255; L.over(q[..., :3], q[..., 3] * uw)
    pulp(L, fw, ff, tex, 20)
    # ruled lines, printed badly in thin grey ink
    r = Pen(W, H, 8, ss=1)
    for y in range(148, 740, 132):
        a, b = r.r.uniform(-2.5, 2.5, 2); r.line([(20, y + a), (1200, y + b), (2370, y - a)], 2.7, GRAPH, .62, .9, 0)
    q = np.asarray(r.image(), float) / 255; brk = .35 + .65 * ss(-1.1, .5, noise(W, H, (60, 4), 31) + .5 * noise(W, H, 3, 32))
    L.over(q[..., :3], q[..., 3] * brk * ff * .62)
    # the fold: a crease catching light on one side, fine hatching on the other
    f = Pen(W, H, 9, ss=1); crease = [(1204, 8), (1199, 260), (1206, 500), (1201, 740)]
    f.line([(x - 3, y) for x, y in crease], 3, '#F3ECD9', .9, .8, 0); f.line(crease, 1.8, GRAPH, .55, .8, 0)
    for y in np.arange(16, 730, 10): f.line([(1206, y), (1206 + f.r.uniform(9, 26), y + 5)], 1.4, GRAPH, .32, .5)
    # hatching round the rim gives the sheet weight without touching the writing area
    for x in np.arange(24, 2372, 10): f.line([(x, 727), (x + 7, 727 - f.r.uniform(8, 34))], 1.5, GRAPH, .5, .7)
    for y in np.arange(20, 724, 11): f.line([(2372, y), (2372 - f.r.uniform(8, 38), y + 6)], 1.5, GRAPH, .45, .7)
    q = np.asarray(f.image(), float) / 255; L.over(q[..., :3], q[..., 3] * ff)
    save(L.image((1200, 380)), 'page.webp', 88)

# ---------------------------------------------------------------- the pattern
@functools.lru_cache(None)
def motif():
    """Curl mask 0..1 from the 1899 cover, one sideways repeat, between 41.5% and 85% of its height."""
    im = Image.open(SRC + 'story/small_maynard_1899_pg1.jpg').convert('RGB'); w, h = im.size
    a = np.asarray(im.crop((int(.137 * w) - 110, int(.415 * h), int(.137 * w) + 1090 - 110, int(.85 * h))), float)
    a = nd.gaussian_filter(a, (2.2, 2.2, 0)); return ss(.79, .865, a[..., 1] / a[..., 0])
def curls(w, h, scale, ox=0, oy=0):
    """Tile sideways; go down then back up (mirrored) so there is no seam."""
    m = motif(); yy, xx = np.mgrid[0:h, 0:w]; mh, mw = m.shape
    v = (yy + oy) / scale % (2 * mh); v = np.where(v >= mh, 2 * mh - 1 - v, v)
    wx, wy = 3 * noise(w, h, 70, 90), 3 * noise(w, h, 70, 91)
    return nd.map_coordinates(m, [np.clip(v + wy, 0, mh - 1), ((xx + ox) / scale + wx) % mw], order=1, mode='grid-wrap')

def bar(p, x, seed, y0=-20, y1=780, amp=30):
    """An upright grown out of the pattern: two curls winding round a stem, paired spots in the loops."""
    r = np.random.default_rng(seed); T = 262 + r.uniform(-14, 14); ph = r.uniform(0, 6.28); ys = np.arange(y0, y1, 6)
    def ribbon(cx, wd):
        l = [(c - k, y) for c, k, y in zip(cx, wd, ys)]; q = [(c + k, y) for c, k, y in zip(cx, wd, ys)]
        poly = l + q[::-1]; p.fill(poly, '#75681F', 1, 0)
        p.c.save(); p.path(poly); p.c.clip()
        for y in np.arange(y0, y1, 7):
            i = min(len(ys) - 1, int((y - y0) / 6)); p.line([(cx[i] + wd[i] + 2, y), (cx[i] + wd[i] * r.uniform(-.5, .1), y + 5)], 2.1, INK, .8, .4)
        p.c.restore(); p.line(q, 3.6, INK, .95, .8, 0); p.line(l, 2.2, INK, .9, .8, 0)
        p.line([(c - k * .45, y) for c, k, y in zip(cx, wd, ys)][4:-4], 2.0, YEL, .9, .8, 0)
    t = ys / T * 2 * math.pi + ph; s = np.sin(t / 2)
    ribbon(x + 0 * ys, 8 + 12 * np.abs(np.sin(t / 2)) ** 1.5)
    ribbon(x - amp * s, 5 + 5 * np.abs(np.cos(t / 2)))
    ribbon(x + amp * s, 5 + 5 * np.abs(np.cos(t / 2)))
def disc(x, y, r, n=22): return [(x + r * math.cos(i / n * 6.2832), y + r * math.sin(i / n * 6.2832)) for i in range(n)]

def woman():
    """The creeping woman: frame 1 of creep.webp when that set exists, otherwise a small drawn one. Faces left."""
    if os.path.exists(OUT + 'creep.webp'):
        return Image.open(OUT + 'creep.webp').convert('RGBA').crop((0, 0, 480, 300)).transpose(Image.FLIP_LEFT_RIGHT)
    p = Pen(480, 300, 3); b = p.bezier
    dress = b((120, 128), (190, 82), (290, 74), (350, 128)) + b((350, 128), (400, 180), (440, 240), (470, 290)) + [(290, 290), (276, 250), (240, 214), (190, 196), (140, 178)]
    p.fill(dress, INK); p.fill([(150, 150), (120, 230), (92, 276), (60, 280), (58, 290), (104, 290), (134, 244), (184, 180)], INK)
    p.fill([(190, 160), (178, 236), (160, 278), (130, 290), (186, 290), (202, 240), (222, 186)], INK)
    p.fill(b((128, 130), (110, 84), (62, 92), (56, 132)) + b((56, 132), (52, 168), (96, 178), (126, 158)), INK)
    for i in range(14): x = 70 + i * 5; p.line(b((x, 110), (x - 22, 160), (x + 4, 200), (x - 26, 236 + i % 5 * 8)), 5, INK)
    for i in range(16): p.line(b((210 + i * 9, 110 + i * 2), (260 + i * 8, 160), (290 + i * 9, 220), (300 + i * 10, 284)), 2.2, SHADE, .6)
    return p.image()

def lum(c): c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return c @ np.array([.2126, .7152, .0722])
def contrast(c): return (lum(c) + .05) / (lum(col(INK)) + .05)

def do_fill():
    if not os.path.exists(OUT + 'page.webp'): do_page()
    (_, _), (fw, ff) = page_masks(); yy, xx = np.mgrid[0:H, 0:W].astype(float)
    # same scheme as the wall: yellow ground, curls in the shade. Mirrored so the drooping stem runs down the middle of both margins
    M = curls(W, H, .43, 40, 250); M = np.where(xx > W / 2, M[:, ::-1], M); hard = ss(.35, .65, M)
    nest = 1 - np.hypot((xx - 2204) / 190, (yy - 610) / 158) + .1 * fbm(W, H, 60, 77)               # where the small woman is
    lit = nd.shift(hard, (-3.4, -3.4), order=1, mode='nearest'); core = np.clip(hard - lit, 0, 1)      # lower right edge of every curl
    rim = np.clip(hard - nd.shift(hard, (2, 2), order=1, mode='nearest'), 0, 1)
    fat = nd.distance_transform_edt(hard > .5)
    tooth = noise(W, H, 2.2, 41) * .6 + noise(W, H, 5, 42) * .5; big = fbm(W, H, 190, 43, 5)
    hatch = ss(.1, .75, np.sin((xx * .75 + yy) / 3.3 + .8 * noise(W, H, 40, 44)))
    def soak(L, d, strength, line=True):
        """d > 0 = wet. Flat stain with the hard brown tide lines a drying puddle leaves."""
        wet = ss(-3, 3, d); L.over(col(YEL) * (1 + .05 * noise(W, H, 30, 45))[..., None], wet * strength * (.86 + .1 * tooth.clip(-1, 1)))
        for off, a, wd in ((0, .85, 5), (34, .4, 4), (62, .3, 7)) if line else ():
            e = d - off - 5 * noise(W, H, 28, 46 + off); L.over(col(YELD), np.exp(-(e / wd) ** 2) * a * calm * (.65 + .35 * ss(-1, 1, noise(W, H, 60, 47))))
    def print_curls(L, d, a=1.0, bare=None):
        """The curls arrive as a dry print: solid near the edge, breaking up over the paper's tooth at the front."""
        k = ss(-.25, .25, d / 40 + .3 * tooth) * a * (1 - .35 * ss(.9, 1.6, tooth))
        if bare is not None: k = k * ss(.06, -.02, bare)
        L.over(col(YELD) * (1 + .1 * tooth.clip(-1.5, 1.5))[..., None], hard * k)
        L.over(col(YEL), hard * k * (1 - ss(0, .2, core)) * hatch * .4 * ss(3, 6, fat))
        L.over(col(INK), np.clip(core * .9 + rim * .3, 0, 1) * k)
    def field(l=None, t=None, r=None, b=None):
        """Signed reach of the stain from each edge, in 2x pixels, rounded where edges meet, with a wandering front."""
        ds = [q for q in ((l - xx) if l else None, (t - yy) if t else None, (xx - W + r) if r else None, (yy - H + b) if b else None) if q is not None]
        return functools.reduce(lambda a, b: np.logaddexp(a / 18, b / 18) * 18, ds) + 15 * big.clip(-1.6, 1.1)
    pool = fbm(W, H, 120, 53, 4)
    drips = functools.reduce(np.maximum, [r - np.hypot(xx - x, yy - y) + 2.5 * pool for x, y, r in ((70, 372, 20), (118, 420, 9), (712, 58, 13), (500, 190, 8), (330, 296, 10))])
    calm = np.where((xx > 176) & (xx < 2224) & (yy > 64) & (yy < 664), .5, 1.)
    bloom = 400 - np.hypot(xx - 20, (yy - 10) * 1.5) + 24 * pool
    bloom2 = 105 - np.hypot(xx - 560, (yy - 4) * 1.2) + 13 * pool
    bars_l, bars_r = (70, 322), (2078, 2330)
    def bars(L):
        p = Pen(W, H, 21, ss=1)
        for i, x in enumerate(bars_l + bars_r): bar(p, x, 200 + i)
        L.pil(p.image())
    page = np.asarray(Image.open(OUT + 'page.webp').convert('RGBA'), float) / 255; pc = page[..., :3]
    clear = {1: (90, 1110, 34, 330), 2: (90, 1110, 34, 330), 3: (190, 1010, 34, 330), 4: (190, 1010, 34, 330), 5: (210, 990, 60, 320)}
    for n in range(1, 6):
        L = Lay(W, H)
        if n == 1:
            soak(L, bloom2, .5); soak(L, bloom, .62); soak(L, bloom - 150, .5); soak(L, drips, .6); print_curls(L, bloom - 250, .7)
        if n == 2:
            soak(L, bloom2, .5); soak(L, bloom, .62); soak(L, drips, .6); e = field(l=140, t=44); soak(L, e, .74); print_curls(L, e + 14)
        if n in (3, 4):
            soak(L, np.maximum(bloom, bloom2) * (yy < 60) - 1e3 * (yy >= 60), .4, False); e = field(l=350, t=48, r=350, b=66 if n == 4 else None); soak(L, e, .9)
            print_curls(L, e + 8, .95, nest if n == 4 else None)
            if n == 4: tenant(L)
            bars(L)
        if n == 5:
            e = -(np.minimum(np.minimum(xx - 400, 2000 - xx), np.minimum(yy - 100, 658 - yy)) + 9 * big.clip(-1.5, 1.5))
            soak(L, e, .97); print_curls(L, e + 4, 1, nest); tenant(L); bars(L)
        L.cut(fw); im = np.array(L.image((1200, 380)), float) / 255
        # writing area: thin the stain wherever it would drop ink text under 7:1
        x0, x1, y0, y1 = clear[n]; box = np.s_[y0:y1, x0:x1]; P0, C1, a = pc[box], im[box][..., :3], im[box][..., 3].copy(); plain = contrast(P0) >= 7.35
        laid = lambda: contrast(P0 * (1 - a[..., None]) + C1 * a[..., None])
        for _ in range(40):
            bad = (laid() < 7.35) & plain
            if not bad.any(): break
            a[bad] *= .88
        im[box][..., 3] = a; c = laid()[plain]
        assert c.min() >= 7, (n, c.min()); print(f'fill {n}: lowest contrast behind the writing {c.min():.2f} (ruled lines and specks of the page aside, {1 - plain.mean():.2%})')
        save(Image.fromarray((im * 255).round().astype(np.uint8), 'RGBA'), f'page_fill_{n}.webp', 88)
def tenant(L):
    """The small woman in the margin, on a few engraved ground lines so she has weight."""
    p = Pen(W, H, 23, ss=1)
    for i in range(7): p.line([(2050 + p.r.uniform(-14, 40), 706 + i * 4.5), (2370 - p.r.uniform(0, 60), 705 + i * 4.5)], 2.2, INK, .75, 1)
    L.pil(p.image()); L.pil(woman().resize((320, 200), Image.LANCZOS), 2070, 522)

# ---------------------------------------------------------------- folded and torn corner (240x240 = 2x)
def under_leaf(seed):
    (uw, _), (fw, _) = page_masks(); m = np.maximum(uw, fw)[520:760, :240]; m = nd.gaussian_filter(nd.maximum_filter(m, 5), 1.1)
    L = Lay(240, 240); t = sheet(240, 240, L82, (420, 3560, 1020, 4160), SHADE, .8); L.over(t * .93, m)
    return L, m
def poly_mask(poly, w=240, h=240):
    im = Image.new('L', (w * 3, h * 3)); ImageDraw.Draw(im).polygon([(x * 3, y * 3) for x, y in poly], fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
def do_corner():
    page = np.asarray(Image.open(OUT + 'page.webp').convert('RGBA').resize((2400, 760)), float)[520:760, :240] / 255
    # folded: the earlier leaf shows in the triangle, the flap lies back over the page
    A, B, C = (12, 40), (196, 214), (188, 62); b = Pen.bezier
    L, m = under_leaf(1); p = Pen(240, 240, 4, ss=2)
    for y in (70, 136, 202): p.line([(0, y + 8), (240, y + 6)], 2, GRAPH, .5)
    for i in range(22): x = 14 + i * 8.4; y = 42 + i * 7.9; p.line([(x, y), (x - 6, y + p.r.uniform(26, 60))], 2.4, INK, .85, .8)
    tri = poly_mask([(-4, 26), (12, 40), (196, 214), (214, 244), (-4, 244)]); q = np.asarray(p.image(), float) / 255
    L.over(q[..., :3], q[..., 3] * m); L.cut(tri)
    s = Pen(240, 240, 6, ss=2)                                   # hatching the flap throws on the page
    for i in range(20): t = i / 19; x = C[0] + (B[0] - C[0]) * t; y = C[1] + (B[1] - C[1]) * t; s.line([(x - 6, y - 2), (x + s.r.uniform(10, 24) * (1 - .6 * t), y + 9)], 2, INK, .7, .6)
    L.pil(s.image())
    flap = b(p, A, (70, 34), (130, 46), C) + b(p, C, (184, 110), (200, 160), B) + b(p, B, (140, 168), (70, 92), A)
    f = poly_mask(flap); tex = sheet(240, 240, L49, (300, 2700, 900, 3300), '#DDD2B7', 1.1); L.over(tex, f); L.over(col('#F1EAD8'), f * (1 - ss(2, 5 , nd.distance_transform_edt(f > .5) + 1.2 * noise(240, 240, 6, 90))) * .9)
    k = Pen(240, 240, 7, ss=2); k.c.save(); k.path(flap); k.c.clip()
    for i in range(44): t = i / 43; x = A[0] + (B[0] - A[0]) * t; y = A[1] + (B[1] - A[1]) * t; k.line([(x, y + 3), (x + (q := k.r.uniform(14, 40) * (.5 + 1.1 * math.sin(3.14 * t))), y - 1.05 * q)], 2, INK, .75, .5)
    for i in range(9): k.line([(C[0] - 4, C[1] + 10 + i * 9), (C[0] - 26 + i * 2, C[1] + 14 + i * 9)], 1.7, GRAPH, .6)
    k.c.restore(); k.line(b(p, A, (70, 34), (130, 46), C), 3.4, INK, 1); k.line(b(p, C, (184, 110), (200, 160), B), 4.4, INK, 1)
    k.line(b(p, A, (70, 92), (140, 168), B), 5, INK, 1); L.pil(k.image())
    L.cut(np.maximum(m, nd.maximum_filter(f, 3))); save(L.image((120, 120)), 'corner.webp', 90)
    # torn: ragged diagonal, bare pulp along the tear, the next leaf in shadow behind it
    L, m = under_leaf(2); yy, xx = np.mgrid[0:240, 0:240].astype(float)
    d = (yy - 26 - xx * .97 + 9 * noise(240, 240, 42, 61) + 5 * noise(240, 240, 13, 62) + 2.2 * noise(240, 240, 4, 63)) * .71     # >0 is gone
    p = Pen(240, 240, 9, ss=2)
    for y in (70, 136, 202): p.line([(0, y + 8), (240, y + 6)], 2, GRAPH, .5)
    for i in range(30): x = i * 8; y = 24 + i * 7.8; p.line([(x + 6, y - 6), (x - 5, y + p.r.uniform(24, 66))], 2.6, INK, .9, .9)
    for i in range(16): x = i * 14; y = 30 + i * 13.6; p.line([(x + 14, y), (x - 16, y + p.r.uniform(10, 26))], 2.2, INK, .7, .9)
    q = np.asarray(p.image(), float) / 255; L.over(q[..., :3], q[..., 3])
    width = np.clip(9 + 5 * noise(240, 240, 26, 64) + 2 * noise(240, 240, 4, 65), 2, 24)
    st = noise(240, 240, 2, 66); L.over(np.clip(col('#F1EAD8') * (1 + .05 * st)[..., None], 0, 1), 1 - ss(-1, 1, d))
    L.over(col(INK), np.exp(-((d - .5) / 1.5) ** 2) * .9 * ss(-1.3, .2, noise(240, 240, 20, 67))); L.over(col(GRAPH), np.exp(-((d + width) / 1.1) ** 2) * .55)
    L.cut(ss(-1, 1, d + width) * m); save(L.image((120, 120)), 'corner_torn.webp', 90)

# ---------------------------------------------------------------- old page
def do_oldpage():
    w, h = 1040, 600; L = Lay(w, h); wh, fc = torn(w, h, (12, 12, 1026, 588), 130, 7, 8)
    tex = sheet(w, h, L49, (150, 3420, 2450, 4745), '#D8CBA9', 1.6, True); big = fbm(w, h, 160, 131)
    tex = tex * (1 - .035 * ss(.9, .95, big) - .04 * ss(1.5, 1.55, big))[..., None]
    pulp(L, wh, fc, tex, 133)
    r = Pen(w, h, 14, ss=1)
    for y in range(92, 580, 58): r.line([(16, y + r.r.uniform(-2, 2)), (1022, y + r.r.uniform(-2, 2))], 2, GRAPH, .5, .9, 0)
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); ft = ImageFont.truetype(SRC + 'fonts/reeniebeanie/ReenieBeanie.ttf', 62)
    # the first page of the script, rubbed and faded until only the rhythm of the lines is left
    for i, t in enumerate(('I have never been in this room before.', 'I put that down first because it is the only', 'thing today that I am sure of. The house is let', 'for the summer. It is old and much too large, with',
                           'a hedge round the garden and a wall round the', 'hedge. There are a great many gates. I counted', 'five from the carriage. Every one had a lock on it,', 'and every lock had been oiled.')): d.text((48 + i % 3 * 5, 42 + i * 58), t, font=ft, fill=255)
    g = np.asarray(im, float) / 255; gone = ss(-.5, .7, noise(w, h, (34, 12), 140) + .7 * noise(w, h, 3, 141))
    smear = nd.uniform_filter1d(g, 15, axis=1)
    L.over(col(GRAPH), (g * gone * .2 + smear * .17) * fc)
    q = np.asarray(r.image(), float) / 255; L.over(q[..., :3], q[..., 3] * fc * .6)
    f = Pen(w, h, 15, ss=1)
    for c in ([(8, 306), (500, 299), (1030, 303)], [(524, 6), (518, 300), (527, 596)]):
        f.line([(x - 3, y - 3) for x, y in c], 3, '#EFE7D0', .9, .8, 0); f.line(c, 1.8, GRAPH, .6, 1.2, 0)
    for x in np.arange(20, 1020, 12): f.line([(x, 304), (x + 6, 304 + f.r.uniform(6, 20))], 1.4, GRAPH, .5, .5)
    for x in np.arange(16, 1026, 9): f.line([(x, 590), (x + 8, 590 - f.r.uniform(8, 34))], 1.7, INK, .5, .7)
    for y in np.arange(16, 590, 10): f.line([(1030, y), (1030 - f.r.uniform(8, 32), y + 6)], 1.7, INK, .5, .7)
    q = np.asarray(f.image(), float) / 255; L.over(q[..., :3], q[..., 3] * wh)
    save(L.image((520, 300)), 'oldpage.webp', 86)

# ---------------------------------------------------------------- pencil
Z = 4
class Lead:
    """Soft pencil at 4x: many loose strands per stroke, then the paper's tooth bites holes where the hand is light."""
    def __init__(s, w, h, seed): s.p = Pen(w * Z, h * Z, seed, ss=1); s.w, s.h, s.seed, s.r = w, h, seed, np.random.default_rng(seed + 900)
    def stroke(s, pts, w=2.4, dark=.8, press=(.7, 1, .8), wob=.35, col=INK):
        X = s.p._res([(x * Z, y * Z) for x, y in pts], 5, wob * Z); n = len(X); u = np.linspace(0, 1, n)
        P = np.interp(u, np.linspace(0, 1, len(press)), press) * (1 + .1 * np.interp(u, np.linspace(0, 1, max(3, n // 9)), s.r.normal(size=max(3, n // 9))))
        g = np.gradient(X, axis=0); N = np.c_[-g[:, 1], g[:, 0]] / np.maximum(np.hypot(*g.T), 1e-6)[:, None]; k = max(5, int(w * 3.2))
        s.p.c.set_source_rgba(*rgb(col), 1)
        for j in range(k):
            o = (j / (k - 1) - .5) * w * Z; a = dark * (1 - .45 * abs(2 * j / (k - 1) - 1)) * s.r.uniform(.45, 1)
            i0, i1 = int(s.r.uniform(0, .04) * n), n - int(s.r.uniform(0, .05) * n)
            for i in range(i0, i1 - 1):
                q = X[i] + N[i] * o * P[i]; v = X[i + 1] + N[i + 1] * o * P[i + 1]
                s.p.c.set_source_rgba(*rgb(col), min(1, max(0, a * P[i] ** 1.4))); s.p.c.set_line_width(w * Z / k * 1.9); s.p.c.move_to(*q); s.p.c.line_to(*v); s.p.c.stroke()
    def image(s, bite=.75):
        im = np.asarray(s.p.image(), float) / 255; h, w = im.shape[:2]; a = im[..., 3]
        t = .6 * noise(w, h, 3.4, s.seed + 50) + .5 * noise(w, h, 7, s.seed + 51)
        a = a * (1 - bite * (1 - a * .75) * ss(-.1, 1.1, t)); L = Lay(w, h)
        c = mix(col(INK), col(GRAPH), np.clip(.55 - .55 * a + .12 * t, 0, 1)); L.over(c, a); return L.image((s.w, s.h))
    def save(s, name, **k): save(s.image(**k), name, 92)

def do_marks():
    B = lambda *a: Pen.bezier(None, *a)
    for i, (dn, up) in enumerate(((((14, 34), (18, 38), (21, 44), (24, 50)), ((24, 50), (30, 36), (42, 20), (54, 11))),
                                  (((10, 30), (15, 33), (19, 41), (22, 47)), ((22, 47), (26, 38), (36, 26), (57, 17))),
                                  (((16, 38), (19, 39), (24, 47), (26, 54)), ((26, 54), (30, 38), (36, 22), (47, 8)))), 1):
        s = Lead(64, 64, 10 + i); s.stroke(B(*dn), 4.2, .95, (.6, 1, 1.15)); s.stroke(B(*up), 3.8, .95, (1.2, .9, .7, .35)); s.save(f'tick_{i}.webp', bite=.5)
    # dots: pressed, ground round, jabbed, skidded, crumbled
    for i, (r, turns, sx, sy, tail) in enumerate(((5, 3, 1, 1, None), (7, 4, 1.05, .85, None), (4, 3, 1, 1.1, ((20, 20), (27, 16))), (6.5, 3, .85, 1.1, ((20, 22), (16, 33))),
                                                  (3.4, 3, 1.1, .9, None), (8, 5, 1, .95, None), (4.8, 3, 1.5, .7, ((22, 20), (34, 22))), (6, 4, 1, 1, ((21, 17), (24, 7)))), 1):
        s = Lead(40, 40, 30 + i); th = np.linspace(0, turns * 6.28, 70) + i * 1.7; rr = r * (.2 + .8 * np.linspace(0, 1, 70) ** .7) * (1 + .22 * np.interp(np.linspace(0, 9, 70), range(10), s.r.normal(size=10)))
        s.stroke(np.c_[20 + rr * np.cos(th) * sx + .8 * np.cos(i * th / 3), 20 + rr * np.sin(th) * sy], 2.1, .95, (1.25, 1.1, 1, .7), .5)
        if tail: s.stroke(tail, 2.2, .85, (1.1, .7, .2))
        for _ in range(5 if i == 6 else i % 3):
            a, q = s.r.uniform(0, 6.28), r + s.r.uniform(3, 8); x, y = 20 + q * math.cos(a), 20 + q * math.sin(a); s.stroke([(x, y), (x + 1, y + .6)], 1.3, .8, (1, .6), .1)
        s.save(f'dot_{i}.webp', bite=.7)
    S = lambda i: Lead(320, 70, 60 + i)
    s = S(1); s.stroke(B((22, 40), (110, 34), (210, 37), (298, 33)), 5, .95, (.9, 1.05, .9, .95, .6)); s.save('strike_1.webp')                                   # certain: one tidy line
    s = S(2); s.stroke(B((8, 37), (100, 40), (220, 35), (315, 39)), 4.8, .95, (1, .9, 1, .9, .8, .35)); s.save('strike_2.webp')                                  # waiting: tidy, a little too long
    s = S(3); s.stroke(B((18, 31), (110, 27), (210, 31), (304, 26)), 4.4, .9, (1, .9, 1, .6)); s.stroke(B((24, 45), (120, 43), (200, 47), (298, 41)), 4.6, .92, (.8, 1.1, .9, .5)); s.save('strike_3.webp')  # shown
    s = S(4); s.stroke(B((12, 47), (100, 38), (220, 33), (310, 18)), 4.2, .9, (1.1, .9, .7, .25)); s.stroke(B((306, 30), (280, 27), (120, 46), (16, 56)), 3.8, .85, (.5, .8, 1, .5)); s.stroke(((310, 18), (314, 23), (306, 30)), 1.8, .55, (.4, .3, .5)); s.save('strike_4.webp')  # pattern: quick pair
    s = S(5); s.stroke(B((16, 34), (120, 30), (210, 36), (262, 41)) + B((262, 41), (286, 44), (302, 54), (314, 68)), 4.8, .9, (.9, 1.1, 1, .8, .5, .2)); s.save('strike_5.webp')   # comes: slips off the end
    s = S(6); n = 25; z = [(14 + i * 292 / n + s.r.uniform(-2.5, 2.5), (20 if i % 2 else 53) + s.r.uniform(-5, 5)) for i in range(n + 1)]; s.stroke(z, 3.6, .92, (1, .8, 1.1, .9, 1.1, .7), .5); s.stroke(((10, 38), (160, 35), (308, 40)), 2.6, .7, (.8, 1, .5)); s.save('strike_6.webp')  # women
    s = S(7); z = []                                                                                                                                            # do: gone over and over
    for i in range(7): y = 25 + i * 4 + s.r.uniform(-3, 3); z += ([(12 + s.r.uniform(0, 20), y), (160, y + s.r.uniform(-4, 4)), (308 - s.r.uniform(0, 22), y + s.r.uniform(-4, 4))])[::1 if i % 2 else -1]
    s.stroke(z, 3.4, .95, (1, 1.2, 1, 1.25, 1.1), .9); s.stroke(((26, 37), (150, 40), (296, 35)), 6.5, 1, (.7, 1.2, 1, 1.3, .6), .8); s.save('strike_7.webp', bite=.4)
    s = S(8); s.stroke(B((40, 38), (120, 42), (190, 38), (276, 43)), 3, .62, (.35, .8, .6, .7, .2)); s.save('strike_8.webp', bite=.95)                            # her: hardly bothers

# ---------------------------------------------------------------- bell
def do_bell():
    def bell(off):
        s = Lead(80, 80, 80); th = math.radians(16); c, q = math.cos(th), math.sin(th)
        T = lambda P: [(40 + (x - 40) * c - (y - 40) * q, 40 + (x - 40) * q + (y - 40) * c) for x, y in P]; b = lambda *a: T(Pen.bezier(None, *a))
        g = lambda pts, *a, **k: s.stroke(pts, *a, **k)
        body = Pen.bezier(None, (34, 33), (27, 38), (28, 54), (18, 63)) + [(62, 63)] + Pen.bezier(None, (62, 63), (52, 54), (53, 38), (46, 33))
        for x in (46, 50, 53.5, 56.5, 59):                          # shade on the right flank, following the flare
            k = (x - 40) / 20; g(b((40 + k * 7, 35), (40 + k * 11, 44), (40 + k * 12.5, 54), (40 + k * 21, 62)), 1.3, .5 + .4 * k, (.5, 1, 1), .3)
        for y in np.arange(38, 60, 3.4): g(T([(47, y), (52 + (y - 38) * .16, y + 2)]), 1.2, .6, (.4, .9), .2)
        g(b((33, 36), (30, 44), (30, 54), (23, 61)), 1.1, .5, (.5, .8, .3))
        g(b((34, 33), (27, 38), (28, 54), (18, 63)), 2.4, .95, (.8, 1, 1.2)); g(b((46, 33), (53, 38), (52, 54), (62, 63)), 3, .98, (.9, 1.2, 1.2))
        g(b((34, 33), (37, 30), (43, 30), (46, 33)), 2.4, .95); g(b((18, 63), (28, 68), (52, 68), (62, 63)), 3, 1, (1, 1.2, 1)); g(b((18, 63), (30, 60), (50, 60), (62, 63)), 1.5, .8)
        g(b((25, 57), (34, 60), (46, 60), (55, 57)), 1.2, .7)
        g(T(disc(42, 69, 2.6)), 2.6, 1)                             # clapper
        h = Pen.bezier(None, (37.5, 30), (35, 22), (33, 14), (38, 9)) + Pen.bezier(None, (42, 9), (47, 14), (45, 22), (42.5, 30))
        g(T(h + [h[0]]), 2.2, .95); [g(T([(42 + i * .9, 11 + i), (41.5 + i * .5, 28 - i)]), 1.3, .8) for i in range(3)]; g(b((36, 10), (38, 5), (43, 5), (44, 10)), 2.4, .95)
        for y in (13, 16, 19, 22, 25): g(T([(40, y), (44, y + 1)]), 1.4, .9)
        g(T([(36, 27), (44, 27)]), 2, .95)
        if off: g([(8, 70), (38, 42), (73, 9)], 5, 1, (.8, 1.2, 1.1, .5)); g([(10, 12), (42, 40), (70, 72)], 4.6, 1, (1, 1.2, 1, .5))
        else:
            for P in (((10, 40), (6, 47), (6, 55), (9, 61)), ((71, 52), (75, 58), (74, 66), (70, 72))): g(Pen.bezier(None, *P), 1.8, .8, (.4, 1, .4))
        return s
    # on a torn scrap, so it can be read over the dark ceiling as well as over the wallpaper
    wh, fc = torn(160, 160, (7, 7, 153, 153), 82, 2.2, 3)
    for off, n in enumerate(('sound_on.webp', 'sound_off.webp')):
        L = Lay(160, 160); pulp(L, wh, fc, sheet(160, 160, L49, (400 + off * 500, 3700, 800 + off * 500, 4100), PAPER, 1.4), 84)
        a = L.image((80, 80)); a.alpha_composite(bell(off).image(bite=.35)); save(a, n, 92)

# ---------------------------------------------------------------- cursor
def do_cursor():
    k = 8; p = Pen(48 * k, 48 * k, 2, ss=1); tip, ang = np.array([4., 44.]), math.radians(-45); u = np.array([math.cos(ang), math.sin(ang)]); v = np.array([-u[1], u[0]])
    P = lambda *q: [tuple((tip + u * a + v * b) * k) for a, b in q]; w = 4.6
    out = P((0, 0), (12, -w), (52, -w), (54.5, -w * .6), (54.5, w * .6), (52, w), (12, w))
    p.c.set_line_width(2.6 * k); p.path(out); p.c.set_source_rgb(*rgb(PAPER)); p.c.stroke()          # paper halo: readable on ink and on wallpaper
    p.fill(P((0, 0), (12, -w), (12, w)), PAPER, 1, 0); p.fill(P((0, 0), (4.8, -1.9), (4.8, 1.9)), INK, 1, 0)
    p.fill(P((12, -w), (47, -w), (47, w), (10.5, w * .33), (12, 0), (10.5, -w * .33)), GRAPH, 1, 0); p.fill(P((12, w * .3), (47, w * .3), (47, w), (12, w)), DARK, 1, 0)
    p.fill(P((12, -w), (47, -w), (47, -w * .35), (11, -w * .35)), SHADE, 1, 0); p.fill(P((47, -w), (54, -w), (54, w), (47, w)), PAPER, 1, 0)
    for a in np.arange(13, 47, 1.5): p.line(P((a, w * .1), (a + 1.6, w * .9)), 3.2, INK, .8, 1)
    for a in (6, 7.6, 9.2, 10.8): p.line(P((a, a / 12 * w * .2), (a, a / 12 * w * .9)), 3, INK, .8, 1)
    for a in (47, 49): p.line(P((a, -w), (a, w)), 6, INK, 1, 1)
    p.line(P((11.4, -w), (10.4, -w * .33), (12, 0), (10.4, w * .33), (11.4, w)), 5, INK, 1, 1); p.line(out, 8, INK, 1, 1.5, close=True); p.line(P((13, -w * .35), (47, -w * .35)), 3.5, INK, .9, 1)
    save(premul_resize(p.image(), (48, 48)), 'cursor.png')

# ---------------------------------------------------------------- title plaque
def do_plaque():
    w, h = 2200, 1040; b = lambda *a: Pen.bezier(None, *a)
    # left half, traced from the author's label on the 1899 cover (dip in the middle, high shoulder, bite, horn, round end), made deeper
    top = b((1100, 140), (980, 132), (860, 150), (700, 122)) + b((700, 122), (668, 44), (500, 26), (424, 96)) + b((424, 96), (400, 176), (280, 176), (268, 88)) + b((268, 88), (262, 40), (222, 44), (208, 92))
    side = b((208, 92), (196, 150), (120, 128), (74, 190)) + b((74, 190), (26, 270), (92, 420), (78, 520)) + b((78, 520), (92, 640), (24, 760), (72, 850)) + b((72, 850), (104, 908), (170, 904), (214, 926))
    bot = b((214, 926), (250, 1000), (330, 1000), (372, 940)) + b((372, 940), (470, 1010), (640, 1006), (760, 930)) + b((760, 930), (900, 900), (1000, 912), (1100, 896))
    half = top + side + bot; shape = half + [(w - x, y) for x, y in half[::-1]]
    P = np.array(shape); ctr = np.array([1100, 520]); m = poly_mask(shape, w, h)
    d = nd.distance_transform_edt(m > .5) - nd.distance_transform_edt(m <= .5) + 1.8 * noise(w, h, 90, 301) + .9 * noise(w, h, 7, 302)
    whole, face = ss(-1, 1, d), ss(-1, 1, d - 4 - 3 * noise(w, h, 40, 303).clip(-1, 2)); L = Lay(w, h)
    pulp(L, whole, face, sheet(w, h, L49, (150, 3420, 2950, 4745), PAPER, 1.35), 305)
    gy, gx = np.gradient(nd.gaussian_filter(d, 5)); g = np.hypot(gx, gy) + 1e-6; lee = np.clip((-gx * .6 - gy * .8) / g, -1, 1)   # >0: lower right rim
    yy, xx = np.mgrid[0:h, 0:w].astype(float); j = noise(w, h, 130, 306)
    ln = lambda at, wd: ss(wd + 1, wd - 1, np.abs(d - at - 1.6 * j))
    L.over(col(INK), ln(7, 3.2 + 2.6 * lee + .8 * j) * whole)                                  # heavy outer rule, swelling on the lee side
    L.over(col(INK), ln(30, 1.8 + .5 * j) * .9 * ss(-1.9, -1.2, noise(w, h, 25, 307)))          # fine inner rule
    burr = noise(w, h, 9, 308); hat = ss(.0, .7, np.sin((xx * .8 - yy * .62) / 2.9 + .5 * noise(w, h, 50, 309)))
    L.over(col(INK), hat * ss(1, -1, d - 28) * ss(8, 9, d) * ss(-.35, .1, lee + .15 * burr) * .85)   # hatched bevel between the rules
    L.over(col(INK), ss(.25, .8, np.sin((xx * .3 + yy * .95) / 3.4 + .4 * j)) * ss(0, 6, d - 33) * ss(30, 0, d - 34 - 14 * lee - 6 * burr) * ss(.1, .5, lee) * .6)
    # cover ornament, redrawn in ink inside the shoulders and the dips
    p = Pen(w, h, 31, ss=1)
    def swell(pts, wd):
        n = len(pts); q = np.array(pts); g = np.gradient(q, axis=0); N = np.c_[-g[:, 1], g[:, 0]] / np.maximum(np.hypot(*g.T), 1e-6)[:, None]; k = (1.55 * wd * np.sin(np.linspace(.06, 3.08, n)) ** 1.3)[:, None]
        poly = (q + N * k).tolist() + (q - N * k).tolist()[::-1]; p.fill(poly, INK, 1, .5)
    for f in (lambda x, y: (x, y), lambda x, y: (w - x, y)):
        F = lambda *a: [f(x, y) for x, y in b(*a)]
        swell(F((1086, 176), (960, 166), (840, 196), (726, 150)), 6); swell(F((726, 150), (660, 78), (480, 62), (446, 152)), 7)
        swell(F((1086, 866), (960, 880), (860, 866), (742, 900)), 6); swell(F((742, 900), (640, 984), (470, 984), (436, 900)), 7)
        swell(F((132, 214), (84, 300), (146, 420), (124, 520)), 7); swell(F((124, 520), (146, 620), (84, 740), (132, 830)), 7)
        swell(F((132, 214), (170, 150), (236, 196), (204, 236)), 6); swell(F((132, 830), (170, 896), (236, 850), (204, 808)), 6)
        for x, y, r in ((196, 212, 8), (196, 832, 8), (238, 78, 9), (292, 962, 9)): p.fill(disc(*f(x, y), r), INK, 1, .4)
        # the cover's paired round spots, each a ring with an off-centre ball
        for x, y in ((524, 138), (612, 138), (520, 912), (608, 912)):
            p.fill(disc(*f(x, y), 23), INK, 1, .6); p.erase(disc(*f(x + 1, y + 1), 18)); p.fill(disc(*f(x + 4, y + 4), 11), INK, 1, .5); p.erase(disc(*f(x + 1, y), 4))
        for k in range(5): swell(F((158, 520), (176 + k * 3, 470 + k * 25), (196, 480 + k * 20), (214 - abs(k - 2) * 10, 456 + k * 32)), 3)
    for y, s in ((142, 1), (898, -1)):                                                         # the little drop at the centre
        for k in (-1, 1): swell(b((1100, y + 60 * s), (1100 + 34 * k, y + 44 * s), (1100 + 30 * k, y + 20 * s), (1100 + 8 * k, y + 22 * s)), 5)
        p.fill(disc(1100, y + 34 * s, 7), INK, 1, .4)
    q = np.asarray(p.image(), float) / 255; wear = 1 - .6 * ss(.9, 1.7, noise(w, h, 4, 310) + .5 * noise(w, h, 40, 311)); L.over(q[..., :3], q[..., 3] * wear * whole)
    save(L.image((1100, 520)), 'plaque.webp', 88)

ALL = dict(page=do_page, fill=do_fill, corner=do_corner, oldpage=do_oldpage, marks=do_marks, bell=do_bell, cursor=do_cursor, plaque=do_plaque)
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
