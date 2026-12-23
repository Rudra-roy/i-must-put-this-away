"""The yellow wallpaper: every wp_* and trace_* slot plus bars.json.
Pattern: the 1899 Small, Maynard cover (public domain). Behind it: 'Branch', 1872 (public domain).
Age: Poly Haven textures (CC0). Run: python3 tools/art/wallpaper.py [base bars fig eyes second push replay trace check preview]"""
import sys, os, json, heapq, numpy as np, cv2
from scipy.interpolate import splprep, splev
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ink
W, H, SS = 1920, 1080, 2
C = lambda h: np.array(ink.rgb(h), np.float32) * 255
YEL, YELD, DEEP, PALE = C(ink.YEL), C(ink.YELD), C('#5C5118'), C('#E6D98F')
MOTIF, X0, Y0 = 378., 527., -260.           # motif width, first motif axis, top of the first row on stage
BARS, BW = [527 + 126 * i for i in range(9)], 42
PREV = os.environ.get('PREV', 'build/shots/')

# ---------- the source: one half of the mirror-symmetric motif, lettering and author plaque both outside the crop
AX0, AX1, TOP, BOT = 789, 1333, 1612, 3400
K = MOTIF / 2 / (AX1 - AX0); ROW = (BOT - TOP) * K
SPOTS = [(111, 1168 - 12), (269, 1686 - 12)]; SR = 64 * K   # paired round spots, half-motif px
def half():
    b = cv2.imread(ink.SRC + 'story/small_maynard_1899_pg1.jpg')
    lab = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32)
    f = cv2.GaussianBlur(lab[..., 0], (0, 0), 1.5) - 1.2 * cv2.GaussianBlur(lab[..., 1], (0, 0), 4)
    p = f[TOP:BOT, AX0:AX1]
    lo = cv2.GaussianBlur(cv2.erode(p, np.ones((61, 61))), (0, 0), 40); hi = cv2.GaussianBlur(cv2.dilate(p, np.ones((121, 121))), (0, 0), 60)
    m = ((p - lo) / (hi - lo) > .52).astype(np.uint8)
    for v in (0, 1):                         # drop specks, close pinholes
        n, l, s, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            if s[i, 4] < 260 or (v and s[i, 4] < 2600 and s[i, 1] > 1700): m[l == i] = 1 - v   # also the stubs of the plaque's scrolls
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6)
HALF = half()
GY, GX = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32); GX = (GX + .5) / SS; GY = (GY + .5) / SS
def noise(seed, cell, amp=1., w=W, h=H):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (int(h / cell) + 4, int(w / cell) + 4)).astype(np.float32)
    return amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
def up(a): return cv2.resize(a, (W * SS, H * SS), interpolation=cv2.INTER_LINEAR)
def down(m): return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
def pat(x, y):
    """Pattern coverage at stage coordinates: folded sideways on the motif axis, alternate rows folded upside down."""
    u = np.abs((x - X0 + MOTIF / 2) % MOTIF - MOTIF / 2) / K; v = (y - Y0) % (2 * ROW); v = np.minimum(v, 2 * ROW - v) / K
    return cv2.remap(HALF, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def warp(p):
    s = 100 * (p + 1); return [up(np.clip(noise(s + i, 110, .55) + noise(s + 5 + i, 14, .3), -1.4, 1.4)) for i in (0, 1)]
WARP = [warp(i) for i in range(3)]
SAG = [up(noise(7, 420, 2.2)), up(noise(8, 420, 2.2))]      # hand-hung paper is never true; shared by all passes
HANG = 3. * (((GX - 149) // 756).astype(int) % 2)            # one drop hung a hair low
def base_mask(i, dx=0, dy=0): return down(pat(GX + SAG[0] + WARP[i][0] - dx, GY + SAG[1] + HANG + WARP[i][1] - dy))
def smooth(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def tex(name, blur=0, flip=False):
    g = cv2.imread(ink.SRC + 'texture/' + name, 0)[300:300 + H, 60:60 + W].astype(np.float32)
    if flip: g = g[::-1, ::-1]
    if blur: g = cv2.GaussianBlur(g, (0, 0), blur)
    g = g / cv2.GaussianBlur(g, (0, 0), 130); return (g - g.mean()) / g.std()
def mix(img, col, a):
    r, c = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))           # only touch the part that changes
    if not len(r): return img
    q = np.s_[r[0]:r[-1] + 1, c[0]:c[-1] + 1]; out = img.copy(); col = np.asarray(col, np.float32)
    out[q] = img[q] + ((col[q] if col.ndim == 3 else col) - img[q]) * a[q][..., None]; return out

# ---------- ground: old printed paper, identical under all three passes
def make_ground():
    grain = tex('decrepit_wallpaper_diff_2k.jpg'); pl = tex('yellow_plaster_02_diff_2k.jpg', flip=True); fib = noise(21, 2.2)
    g = np.tile(C('#C4AC3C'), (H, W, 1)).astype(np.float32) * (1 + .035 * grain + .03 * pl + .018 * fib)[..., None]
    ragged = noise(33, 9, .13) + noise(34, 3, .10) + noise(35, 26, .16) + .12 * grain
    big = noise(31, 260, .8) + noise(32, 90, .28) + ragged
    fade = smooth(big, .75, 1.0)                                                # sun-faded, hard-edged like a tide mark
    g = mix(g, C('#D3C063'), .8 * fade)
    st = .22 + noise(41, 230, .8) + noise(42, 70, .25) + ragged                       # damp: flat tone with a darker rim
    g = mix(g, C('#A08A2E'), .72 * smooth(st, .72, .9)); g = mix(g, C('#6E5C1E'), .85 * np.exp(-((st - .87) / .055) ** 2))
    g = mix(g, C('#A8922C'), .25 * smooth(st, 1.35, 1.42))
    run = noise(51, 1, 1, W, 1) ; run = cv2.GaussianBlur(np.repeat(run, H, 0), (0, 0), 3); run = run / run.std()
    y = np.arange(H)[:, None] / H
    g = mix(g, C('#8E7B25'),   .62 * smooth(run + .35 * grain, 1.2, 1.9) * smooth(noise(52, 300) - 1.1 * y + .5, 0, .8))   # runs from the ceiling
    g = mix(g, C('#8E7B25'), .5 * smooth(-GY1 + 95 + 26 * noise(53, 60) + 14 * grain, 0, 70))                            # soot under the ceiling
    g = mix(g, C('#94822A'), .45 * smooth(GY1 - 600 + 30 * noise(54, 80) + 16 * grain, 0, 90))                          # low, where hands and shoulders go
    g = mix(g, C('#5F5320'), .55 * smooth(noise(55, 2.6) + .6 * noise(56, 40), 2.5, 2.9))                              # foxing
    seam = [149 + 756 * i for i in range(3)]
    for x in seam:
        d = np.abs(GX1 - x - .8 * noise(60 + x % 7, 90)); g = mix(g, C('#6E601F'), .55 * (d < .9)); g = mix(g, C('#D9C76B'), .4 * ((GX1 - x > 1) & (GX1 - x < 3.2)))
    return g.clip(0, 255), fade, grain
GX1, GY1 = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
GROUND, FADE, GRAIN = make_ground()
WEAR = np.clip(1 - .5 * smooth(GRAIN + .4 * noise(71, 5), 1.1, 2.) - .38 * FADE - .22 * smooth(noise(72, 180), .5, 1.4), .3, 1)
WOB = noise(73, 30, 1.2); PATCHY = noise(74, 14)
RULE = smooth(np.sin((GX1 + WOB) * 2 * np.pi / 6), .35, .8) * (noise(75, 7) > -1.1)
TICK = smooth(np.sin((GY1 - .25 * GX1 + WOB) * 2 * np.pi / 3.9), -.1, .45)
def engrave(m, period=5.0, d0=4.5):
    """Burin lines cut across the fat parts of a printed shape."""
    d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)
    s = np.sin((GY1 + .35 * GX1 + WOB) * 2 * np.pi / period); return smooth(s, .15, .55) * smooth(d, d0, d0 + 3)
def printed(m, key, on=None, fill=YELD, line=DEEP):
    """Two plates that do not quite meet: flat shade blocks, then a thin key line with an engraver's short hatching on the shadow side."""
    im = (GROUND if on is None else on).copy(); g = np.clip(1 - m, 0, 1)
    im = mix(im, fill, .20 * RULE * g)
    sh = np.clip(cv2.GaussianBlur(np.roll(np.roll(key, 3, 0), 6, 1), (0, 0), 1.2) - key, 0, 1) * g
    im = mix(im, line, .2 * sh * TICK * WEAR)
    im = mix(im, fill, m * WEAR * .97)
    im = mix(im, C('#D0BB55'), .45 * engrave(m) * m)
    k = cv2.GaussianBlur(key, (0, 0), .8); return mix(im, line, .72 * smooth(4 * k * (1 - k), .25, .9) * np.clip(WEAR * 1.15 - .1 * (PATCHY > .9), 0, 1))
def rgba(im, a): return Image.fromarray(np.dstack([im.clip(0, 255), np.clip(a, 0, 1) * 255]).round().astype(np.uint8), 'RGBA')
def base(i): return printed(base_mask(i), base_mask(i, 2.7, -2.0))
def do_base():
    ink.os.makedirs(ink.OUT, exist_ok=True)
    for i, n in enumerate('abc'): ink.save(Image.fromarray(base(i).clip(0, 255).round().astype(np.uint8)), f'wp_base_{n}.webp')


# ---------- shapes
def curve(pts, close=True, n=400):
    P = np.array(pts, float); P = np.vstack([P, P[:1]]) if close else P
    t, _ = splprep(P.T, s=0, per=close, k=min(3, len(P) - 1)); return np.array(splev(np.linspace(0, 1, n), t)).T
def raster(polys):
    A = np.vstack(polys); x0, y0 = np.floor(np.clip(A.min(0) - 3, 0, [W - 2, H - 2])).astype(int); x1, y1 = np.ceil(np.clip(A.max(0) + 3, 1, [W, H])).astype(int)
    m = np.zeros(((y1 - y0) * 4, (x1 - x0) * 4), np.uint8)
    for q in polys: cv2.fillPoly(m, [np.round((q - [x0, y0]) * 64).astype(np.int32)], 255, cv2.LINE_AA, 4)
    o = np.zeros((H, W), np.float32); o[y0:y1, x0:x1] = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) / 255.; return o
def shape(*polys, raw=False): return raster([np.array(q, float) if raw else curve(q) for q in polys])
def limb(pts, widths, n=60):
    """A tapering stroke (arm, finger, lock of hair) along a spline."""
    c = curve(pts, False, n); w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)
    d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; nn = np.c_[-d[:, 1], d[:, 0]] * w[:, None] / 2
    a = np.arctan2(d[-1, 1], d[-1, 0]); th = np.linspace(a - np.pi / 2, a + np.pi / 2, 9)[::-1]
    cap = c[-1] + np.c_[np.cos(th), np.sin(th)] * w[-1] / 2
    a0 = np.arctan2(-d[0, 1], -d[0, 0]); t0 = np.linspace(a0 - np.pi / 2, a0 + np.pi / 2, 9)[::-1]
    return np.vstack([c + nn, cap, (c - nn)[::-1], c[0] + np.c_[np.cos(t0), np.sin(t0)] * w[0] / 2])
def OR(*m): return np.maximum.reduce(m)

# ---------- the woman, facing the window, stooped under the top of the pattern
TORSO = [(728,232),(742,176),(776,126),(822,104),(866,122),(900,172),(918,236),(918,292),(906,340),(858,352),(838,332),(812,322),(778,316),(746,290)]
SKIRT = [(842,326),(876,328),(908,322),(948,334),(972,380),(974,460),(966,550),(972,630),(979,692),(930,682),(890,694),(840,684),(790,695),(740,685),(694,694),(664,680),(700,610),(742,530),(780,450),(812,386)]
PUFF = [(770,172),(806,158),(842,182),(854,226),(842,276),(812,316),(780,326),(756,296),(746,244),(752,200)]
CROWN = [(750,214),(744,186),(724,168),(698,167),(678,184),(668,210),(667,240),(676,268),(694,284),(720,284),(740,262)]
LOCKS = [([(722,176),(682,206),(676,280),(688,350),(682,420),(668,470)], [18,46,42,30,18,3]),
         ([(700,176),(668,206),(658,262),(660,320),(646,362),(634,366)], [14,24,20,13,7,3]),
         ([(742,190),(740,270),(752,340),(748,400),(760,440),(770,436)], [18,40,34,22,9,3]),
         ([(730,176),(712,230),(710,310),(722,384),(716,452),(694,500),(682,498)], [18,50,46,32,20,9,3])]
FAR = [[(722,286),(680,336),(618,372)], [66,64,46]], [[(626,370),(590,352),(566,284)], [40,34,30]]
NEAR = [[(796,268),(786,356),(752,424)], [84,74,44]], [[(760,418),(722,440),(690,424)], [42,38,32]]
HANDS = [(527, 262), (653, 404)]
DARK, CURL, HAIR, BARC, SKIN, LINE, STRAND = C('#4C4218'), C('#9A872C'), C('#3A3213'), C('#BFA83A'), C('#D8C66E'), C('#2E2710'), C('#8A7828')
def polar(cx, cy, k=300, r0=0): return X0 + 60 + np.arctan2(GX1 - cx, GY1 - cy) * k, np.hypot(GX1 - cx, GY1 - cy) + r0
def ptn(x, y): return smooth(cv2.GaussianBlur(pat(x, y), (0, 0), 1.4), .45, .9)      # thinned, so the dark cloth wins
def cloth(x, y): return printed(ptn(x, y), ptn(x + 1.5, y + 1.2), GROUND * (DARK / C('#C4AC3C')), C('#7D6D23'))
def halo(m, r): return cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)), (0, 0), .7)
class Sheet:
    """Pieces cut from the same paper and laid over one another, each with a sliver of bare ground round it."""
    def __init__(s): s.im = GROUND.copy(); s.a = np.zeros((H, W), np.float32)
    def lay(s, m, art, rim=3, gap=4, line=C('#2E2710')):
        if gap: s.im = mix(s.im, GROUND * .97, halo(m, gap)) ; s.a = OR(s.a, halo(m, gap))
        s.im = mix(s.im, art, m); inner = 1 - cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rim + 1,) * 2))
        s.im = mix(s.im, line, m * inner * (.8 + .2 * (PATCHY > -.6))); s.a = OR(s.a, m)
    def strokes(s, lines, w, col, a=1, clip=None):
        m = raster([limb(q, [w * .3, w, w * .8, w * .2]) for q in lines]); s.im = mix(s.im, col, m * a * (1 if clip is None else clip))
    def shade(s, m, a=.75): s.im = mix(s.im, DEEP, m * TICK * a)
    def out(s, name, bars=True):
        a = s.a.copy()
        if bars:
            for x in BARS: a[:, int(x - BW / 2 + 5):int(x + BW / 2 - 5)] = 0
        if bars == 'grip': a = OR(a, s.keep)
        if name: ink.save(rgba(s.im, a), name)
        return rgba(s.im, a)
def interp(A, B, n, jit=0, seed=0):
    r = np.random.default_rng(seed); A, B = np.array(A, float), np.array(B, float)
    return [A + (B - A) * t + r.normal(0, jit, A.shape) for t in np.linspace(0, 1, n)]
def side(m, dx, dy): return np.clip(m - np.roll(np.roll(m, dy, 0), dx, 1), 0, 1)

def fig_back():
    s = Sheet(); sk, to, pu = shape(SKIRT), shape(TORSO), shape(PUFF)
    whole = OR(sk, to, pu); s.lay(whole, np.tile(DARK, (H, W, 1)), 2, 5)                  # one halo round the whole body; the seams inside stay dark
    s.lay(sk, cloth(*polar(870, 210, 330, 60)), gap=0)
    s.strokes(interp([(850,350),(826,430),(770,560),(704,684)], [(936,348),(962,430),(956,560),(964,682)], 9, 5, 3), 5, DEEP, .8, sk)
    s.strokes(interp([(858,350),(840,430),(800,560),(742,684)], [(926,344),(946,430),(940,560),(930,682)], 6, 6, 4), 2.2, STRAND, .9, sk)
    s.shade(side(sk, -46, 6)); s.shade(side(sk, 16, 0), .5)
    s.lay(to, cloth(*polar(800, 400, 260, 120)), 2, 0)
    s.strokes(interp([(752,196),(800,132),(866,140),(900,220),(906,330)], [(770,250),(812,210),(850,220),(872,270),(876,334)], 5, 2, 5), 4, DEEP, .75, to)
    s.shade(side(to, 0, -40)); s.shade(side(to, -26, 0), .6)
    s.lay(shape(limb([(846,340),(876,346),(908,334)], [16, 18, 16]), raw=True), np.tile(HAIR, (H, W, 1)), 1, 0)
    s.lay(pu, cloth(GX1 + 150, GY1 + 560), 2, 0)
    s.strokes(interp([(766,186),(752,240),(772,312)], [(830,180),(846,240),(806,312)], 6, 1.5, 6), 3.5, DEEP, .8, pu); s.shade(side(pu, -22, 4))
    return s
def fig_head(shift=(0, 0)):
    s = Sheet(); d = np.array(shift); cr = shape(np.array(CROWN) + d)
    hair = GROUND * (HAIR / C('#C4AC3C'))
    for j, (p, w) in enumerate(LOCKS):
        p = np.array(p) + d; m = OR(shape(limb(p, w), raw=True), cr) if j == 0 else shape(limb(p, w), raw=True) * smooth(GY1 - d[1] + .2 * (GX1 - 700), 205, 235); s.lay(m, hair, 2, 3 if j < 2 else 0)
        c = curve(p, False, 24); g = np.gradient(c, axis=0); g /= np.hypot(*g.T)[:, None]; nn = np.c_[-g[:, 1], g[:, 0]]; ww = np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(w)), w)[:, None]
        if j == 3:
            f = shape(np.array([(700,222),(716,226),(725,250),(722,282),(711,312),(700,304),(694,284),(688,274),(693,256),(691,240)]) + d); s.lay(f, GROUND * (C('#CDBB66') / C('#C4AC3C')), 2, 0); s.shade(side(f, -9, 0)); s.shade(f * (GY1 < 250 + d[1]), .8)
            s.strokes([np.array([(712 + t, 190), (700 + t, 240), (706 + t, 330)]) + d for t in (2, 17)], 3.2, HAIR, 1); s.strokes([np.array([(688 + 1, 247), (700, 243), (712, 248)]) + d], 3, HAIR, 1)
        s.strokes([(c + nn * ww * t)[1 + (i * 5) % 4:-1 - (i * 3) % 4:3] for i, t in enumerate(np.linspace(-.4, .4, 6))], 1.8, STRAND, 1, m)
    cap = cr * (1 - smooth(GY1 - d[1] + .2 * (GX1 - 700), 215, 236)); s.im = mix(s.im, hair, cap)
    s.im = mix(s.im, LINE, cap * (1 - cv2.erode(cr, np.ones((5, 5)))))
    for t in np.linspace(0, 1, 9):                                          # strands combed from a parting at the back of the crown
        s.strokes([curve(np.array([(752 - 8 * t, 196 - 14 * t), (716 - 12 * t, 208 - 34 * t), (688 - 12 * t, 238 - 38 * t), (684 - 14 * t, 282 - 30 * t)]) + d, False, 30)], 1.8, STRAND, 1, cr)
    return s
def hand(s, x, y, h=1.0):
    """Four fingers closed round an upright, seen from the free side; the wrist comes in from the right."""
    skin = GROUND * (SKIN / C('#C4AC3C')); k = lambda q: [(x + a * h, y + b * h) for a, b in q]; keep = None
    th = shape(limb(k([(40, 6), (33, -24), (17, -41), (1, -47)]), [v * h for v in (28, 23, 18, 12)]), raw=True); s.lay(th, skin, 2, 3); s.shade(side(th, -7, -2), .8)
    s.strokes([k([(-3, -52), (2, -52), (4, -46)])], 1.6, LINE, .8)
    palm = shape(k([(22,-30),(36,-26),(46,-6),(50,18),(44,38),(26,40),(14,30),(12,-10)])); s.lay(palm, skin, 2, 3); s.shade(side(palm, -10, -6), .8); keep = OR(halo(palm, 3), halo(th, 3))
    for i in (3, 2, 1, 0):
        o = [0, -4, -2, 5][i]; yy = -24 + 17.5 * i
        p = k([(36, yy + 3), (12, yy - 5), (-14, yy - 2), (-27 + o, yy + 4)]); m = shape(limb(p, [v * h for v in (18, 21, 19.5, 14)]), raw=True)
        s.lay(m, skin, 1, 1); s.shade(side(m, 0, -6), .85); keep = OR(keep, halo(m, 2))
        s.strokes([k([(9, yy - 11), (12, yy - 5), (11, yy + 1)]), k([(-9, yy - 9), (-7, yy - 5)])], 1.8, LINE, .8)     # knuckle creases
        s.strokes([k([(-31 + o, yy + 1), (-25 + o, yy - 2), (-24 + o, yy + 6)])], 1.6, LINE, .8)                     # nail
    s.keep = OR(getattr(s, 'keep', keep), keep)
def arm(s, spec, seed, under=None):
    (p, w), (q, v) = spec; skin = GROUND * (SKIN / C('#C4AC3C')); f = shape(limb(q, v), raw=True); u = shape(limb(p, w), raw=True)
    if under is not None: before = (s.im.copy(), s.a.copy())
    s.lay(f, skin, 2, 3); s.shade(side(f, 2, -9)); s.lay(u, cloth(GX1 * .9 + 40 * seed, GY1 + 90 * seed), 2, 2 if seed == 2 else 4); s.shade(side(u, -4, -16))
    c = curve(p, False, 9); s.strokes([[c[-1] + (dx, -14), c[-1] + (dx * 1.3, 14)] for dx in (-7, 0, 6)], 3, LINE, .8, u)
    if under is not None: s.im = mix(s.im, before[0], under); s.a = s.a * (1 - under) + before[1] * under
def fig_hands():
    s = Sheet(); arm(s, FAR, 1, fig_head().a); arm(s, NEAR, 2, shape(PUFF))
    for x, y in HANDS: hand(s, x, y)
    return s
def do_fig():
    fig_back().out('wp_fig_back.webp', False); fig_head().out('wp_fig_head.webp', False);   # the engine draws the bars over these two
    fig_hands().out('wp_fig_hands.webp', 'grip')

# ---------- bars: the pattern's own centre spindle, stood on end and closed up into uprights
def bar(cx, i, p):
    t = (GY1 + 32 + 9 * ((i * 5) % 4) + WARPD[p][1]) % 724; t = np.minimum(t, 724 - t); v = np.interp(t, [0, 75, 362], [250, 465, 1030]).astype(np.float32)     # collars at ceiling and skirting, one long spindle between
    x = GX1 - cx + noise(300 + i, 160, .9) + WARPD[p][0]; a = np.abs(x)
    core = np.clip(BW / 2 - 1.5 - a + noise(320 + i + 20 * p, 11, .5), 0, 1)
    spin = cv2.remap(HALF, (a * 1.75 / K).astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    wing = cv2.remap(HALF, (a / K / .68).astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (v > 287) * (v < 452) * (a < 229 * K * .68)
    n, l, st, _ = cv2.connectedComponentsWithStats((OR(core, wing) > .5).astype(np.uint8)); wing = wing * np.isin(l, [k for k in range(1, n) if st[k, 4] > 5000])    # no loose crumbs
    return core, spin, wing, x
def do_bars():
    for p, n in enumerate('ab'):
        s = Sheet()
        for i, cx in enumerate(BARS):
            core, spin, wing, x = bar(cx, i, p); solid = OR(core, wing)
            art = printed(np.clip(spin, 0, 1), np.roll(spin, 1, 1), GROUND * (C('#5B5019') / C('#C4AC3C')), C('#AE9835')); art = mix(art, DEEP, .8 * TICK * smooth(x, 6, 12) * (1 - .5 * spin))
            s.lay(solid, art, 3, 5)
        s.out(f'wp_bars_{n}.webp', False)
    json.dump({'x': BARS, 'w': 120}, open(ink.OUT + 'bars.json', 'w'))      # w is the slice the engine fades and rattles as one: the 42 px upright plus its collars
WARPD = [[down(q) for q in w] for w in WARP]

# ---------- stage 1: the paired spots
def spots():
    for m in range(-1, 6):
        for r in range(-1, 3):
            for (u, v) in SPOTS:
                for sg in (-1, 1):
                    x = X0 + m * MOTIF + sg * u * K; y = Y0 + (r * ROW + v * K if r % 2 == 0 else (r + 1) * ROW - v * K)
                    if -30 < x < W + 30 and -30 < y < H + 30:
                        i, j = int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1)); g = lambda a: a[min(i * SS, H * SS - 1), min(j * SS, W * SS - 1)]
                        low = sg > 0 and 480 < x < 760 or (sg < 0 and u > 200 and 480 < x < 760)
                        yield x - g(SAG[0]), y - g(SAG[1]) - g(HANG), (x - g(SAG[0]), y - g(SAG[1]) - g(HANG)), low
def ball(x, y, r, seed):
    a = np.linspace(0, 2 * np.pi, 9)[:-1]; q = r * (1 + np.random.default_rng(seed).normal(0, .025, 8)); return shape(np.c_[x + np.cos(a) * q, y + np.sin(a) * q * .97])
def do_eyes():
    pale = GROUND * (C('#E2D594') / C('#C4AC3C')); r = SR * 1.06
    for p, n in enumerate('ab'):
        s = Sheet()
        for i, (x, y, _, low) in enumerate(spots()):
            dy = 17 if low else 0
            if low: s.im, s.a = s.im, OR(s.a, ball(x, y, r + 4, i))                              # bare paper where the spot used to be
            dx = [-.5, .6][p]; b = ball(x + dx, y + dy + dx * .7, r, i + 50 * p); s.lay(b, pale, 2, 3, DEEP)
            s.shade(b * (1 - ball(x + dx - 2, y + dy + 8, r + 1, i)), 1)                            # shadow of the lid
            c, h = (x + dx, y + dy + dx), r + 1.5
            s.strokes([[(c[0] - h * 1.12, c[1] - 3), (c[0] - h * .72, c[1] - h * .78), (c[0], c[1] - h * 1.1), (c[0] + h * .72, c[1] - h * .78), (c[0] + h * 1.12, c[1] - 3)]], 5.5, YELD * .8, 1)
        s.out(f'wp_eyes_{n}.webp', False)
    s = Sheet(); ink_ = GROUND * 0 + C('#2E2710')
    for i, (x, y, _, low) in enumerate(spots()):
        y = y + (17 if low else 0) + 1; b = ball(x, y, r * .42, i + 9); o = ball(x, y, r * .6, i + 30); s.im = mix(mix(s.im, YELD * .9, o), ink_, b); s.a = OR(s.a, b, o * (.45 + .5 * TICK))
    s.out('wp_pupils.webp', False)

# ---------- a second paper showing through: 'Branch' behind the first pattern
def do_second():
    g = cv2.imread(ink.SRC + 'ornament/cooperhewitt_sidewall_branch_1872.jpg', 0)[300:3000, 230:230 + 3000]
    g = cv2.resize(g, None, fx=.41, fy=.41, interpolation=cv2.INTER_AREA).astype(np.float32); g = np.hstack([g, g[:, ::-1]])[:H, 250:250 + W]; g = cv2.GaussianBlur(g, (0, 0), 1.1)
    lo, hi = cv2.GaussianBlur(cv2.erode(g, np.ones((61, 61))), (0, 0), 40), cv2.GaussianBlur(cv2.dilate(g, np.ones((61, 61))), (0, 0), 40)
    leaf = smooth((g - lo) / (hi - lo), .4, .68); top = OR(base_mask(0), base_mask(1), base_mask(2)); behind = 1 - smooth(top, .1, .6)
    k = smooth(4 * leaf * (1 - leaf), .35, .95); im = mix(GROUND * (C('#9A8730') / C('#C4AC3C')), C('#E3D592'), leaf); im = mix(im, C('#75661F'), .8 * k)
    ink.save(rgba(im, behind * np.clip(.78 * leaf + .62 * (1 - leaf) + .3 * k, 0, .92) * np.clip(WEAR + .1, 0, 1)), 'wp_second.webp')

# ---------- pushing, and the faint figure on replay
def palm(s, x, y, flip=1):
    skin = GROUND * (SKIN / C('#C4AC3C')); k = lambda q: [(x + flip * a, y + b) for a, b in q]
    for q, w in [([(16,4),(30,-14),(38,-32)], [22,16,10]), ([(-20,-14),(-27,-40),(-30,-60)], [17,15,10]), ([(-8,-18),(-11,-50),(-12,-76)], [18,16,11]), ([(5,-18),(7,-52),(8,-80)], [18,16,11]), ([(17,-14),(22,-44),(26,-68)], [17,15,10])]:
        m = shape(limb(k(q), w), raw=True); s.lay(m, skin, 1, 2); s.shade(side(m, -4, -2), .8); c = curve(k(q), False, 9)
        s.strokes([[c[j] + (-6, 1), c[j] + (6, -1)] for j in (3, 6)], 1.6, LINE, .7)
    m = shape(k([(-28,-18),(-10,-26),(14,-24),(28,-10),(26,18),(12,38),(-12,38),(-26,14)])); s.lay(m, skin, 1, 0); s.shade(side(m, -8, -6), .7)
    s.strokes([k([(-20,-6),(0,0),(20,-10)]), k([(-18,6),(0,10),(14,4)]), k([(18,-8),(4,8),(4,32)])], 2, LINE, .7)
def do_push():
    b, h = fig_back(), fig_head((16, 6)); s = Sheet(); s.im, s.a = mix(b.im, h.im, h.a), OR(b.a, h.a)
    arm(s, [([(736,300),(690,336),(652,330)], [66,60,44]), ([(660,334),(622,322),(592,298)], [40,34,31])], 1, h.a); palm(s, 590, 262, -1)
    arm(s, [([(800,276),(790,372),(768,436)], [84,72,46]), ([(774,430),(748,462),(720,466)], [42,36,32])], 2, shape(PUFF)); palm(s, 716, 432, -1)
    s.out('wp_fig_push.webp', False)
def crouch(ox, oy, k, turned):
    s = Sheet(); q = lambda P: [(ox + (x - 600) * k, oy + (y - 660) * k) for x, y in P]; hair = GROUND * (HAIR / C('#C4AC3C'))
    b = shape(q([(502,650),(512,628),(530,602),(532,560),(540,520),(562,492),(596,482),(630,490),(654,516),(664,556),(672,596),(692,622),(699,650),(660,657),(610,652),(556,659)])); s.lay(b, cloth(*polar(ox + 20, oy - 230 * k, 300, 90)), 2, 4); s.shade(side(b, -24, 6), .8)
    s.strokes([q([(596 + t * .35, 505), (598 + t * .75, 560), (600 + t * .8, 610), (600 + t * 1.15, 650)]) for t in (-82, -64, -46, -28, 28, 44, 60, 76)], 3, LINE, .7, b)
    s.strokes([q([(536, 606), (570, 622), (610, 612), (668, 594)])], 4, LINE, .8, b)                 # the waist, where the back folds over the skirt
    hx, tl = (612, 10) if turned else (584, -6); hd = shape(q([(hx - 31, 478), (hx - 25, 450), (hx + 2, 438), (hx + 27, 452), (hx + 32, 480), (hx + 20, 506), (hx - 18, 506)])); s.lay(hd, hair, 2, 3)
    if turned:
        f = shape(q([(hx - 15, 470), (hx, 460), (hx + 17, 470), (hx + 16, 494), (hx + 5, 512), (hx - 9, 504)])); s.lay(f, GROUND * (C('#D6C67C') / C('#C4AC3C')), 1, 0); s.shade(side(f, -12, 6), .9)
        for x in (hx - 6, hx + 10): c = q([(x, 482)])[0]; s.lay(ball(*c, 6.2 * k, 3), GROUND * (C('#E2D594') / C('#C4AC3C')), 1, 0); s.im = mix(s.im, LINE, ball(*c, 2.9 * k, 4))
    for x0, x1, e, w in (((-26, -36, 566, 26), (27, 40, 590, 24), (-13, -20, 540, 12)) if turned else ((-24, -34, 570, 26), (24, 26, 584, 26), (-8, -12, 606, 26), (10, 10, 592, 24))):
        m = shape(limb(q([(hx + x0 * .55, 456), (hx + x0, 505), (hx + x1 + tl, e)]), [18 * k, w * k, 3]), raw=True); s.lay(m, hair, 2, 2)
        s.strokes([q([(hx + x0 * .55 + t * .5, 454), (hx + x0 + t, 505), (hx + x1 + tl + t * .2, e - 14)]) for t in ((-8, -2.5, 3, 8) if w > 20 else (-2, 2))], 2.2, CURL, .9, m)
    cap = hd * (GY1 < oy + (462 - 660) * k); s.im = mix(s.im, hair, cap); s.im = mix(s.im, LINE, cap * (1 - cv2.erode(hd, np.ones((4, 4)))))
    s.strokes([q([(hx + 2, 439), (hx + t * .7, 448), (hx + t, 470)]) for t in (-26, -17, -8, 8, 17, 26)], 2.2, CURL, .85, cap)
    return s
def do_replay():
    crouch(600, 658, 1, 0).out('wp_replay_1.webp', False); crouch(780, 658, .8, 1).out('wp_replay_2.webp', False)
    s = Sheet(); sk = shape([(1508,486),(1530,480),(1548,486),(1562,560),(1572,640),(1580,688),(1540,684),(1500,690),(1482,684),(1490,620),(1498,550)]); s.lay(sk, cloth(*polar(1528, 380, 300, 60)), 2, 4)
    s.strokes([[(1528 + t * .4, 496), (1528 + t * .7, 580), (1530 + t, 680)] for t in range(-40, 45, 13)], 3, LINE, .7, sk)
    to = shape([(1506,424),(1520,408),(1542,410),(1556,434),(1552,462),(1546,490),(1510,490),(1504,456)]); s.lay(to, cloth(GX1 - 60, GY1 + 200), 2, 3)
    ar = shape(limb([(1526,428),(1518,478),(1532,524)], [28,22,13]), raw=True); hn = shape(limb([(1531,520),(1536,538),(1540,554)], [12,12,5]), raw=True); s.lay(hn, GROUND * (SKIN / C('#C4AC3C')), 1, 1); s.lay(ar, cloth(GX1, GY1), 2, 2); s.shade(side(ar, 6, 0), .8)
    f = shape([(1534,346),(1552,348),(1557,360),(1564,374),(1557,378),(1556,390),(1546,396),(1540,412),(1524,408),(1524,370)]); s.lay(f, GROUND * (C('#DCCD86') / C('#C4AC3C')), 2, 3); s.shade(side(f, 8, -4), .7); s.strokes([[(1549,366),(1555,365)], [(1552,385),(1557,385)]], 2, LINE, .9)
    for p, w in (([(1548,342),(1524,352),(1518,392),(1512,450)], [10,30,30,5]), ([(1544,340),(1518,356),(1506,400),(1496,440)], [10,26,18,3]), ([(1552,346),(1536,360),(1530,400),(1526,470)], [6,18,16,3])):
        m = shape(limb(p, w), raw=True); s.lay(m, GROUND * (HAIR / C('#C4AC3C')), 2, 2); s.strokes([np.array(p) + (t, 0) for t in (-6, 0, 6)], 2.2, CURL, .9, m)
    s.out('wp_replay_3.webp', False)

# ---------- the pencil line that follows a curl
def route(pts):
    m = cv2.resize(base_mask(0), (W // 2, H // 2), interpolation=cv2.INTER_AREA); cost = 1 + 45 * (1 - np.clip(cv2.GaussianBlur(m, (0, 0), 1.2) * 1.25, 0, 1)) ** 2; out = []
    for A, B in zip(pts, pts[1:]):
        a, b = [(int(p[1] / 2), int(p[0] / 2)) for p in (A, B)]; D = {a: 0}; prev = {}; q = [(0, a)]
        while q:
            d, c = heapq.heappop(q)
            if c == b: break
            if d > D[c]: continue
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    n = (c[0] + i, c[1] + j)
                    if (i or j) and 0 <= n[0] < H // 2 and 0 <= n[1] < W // 2:
                        e = d + cost[n] * (1.414 if i and j else 1)
                        if e < D.get(n, 1e9): D[n] = e; prev[n] = c; heapq.heappush(q, (e, n))
        leg = [b]
        while leg[-1] != a: leg.append(prev[leg[-1]])
        out += leg[::-1]
    P = np.array(out, float)[:, ::-1] * 2 + 1; k = np.hanning(17); k /= k.sum(); pad = np.pad(P, ((8, 8), (0, 0)), 'edge'); return np.c_[np.convolve(pad[:, 0], k, 'valid'), np.convolve(pad[:, 1], k, 'valid')]
def pencil(P, name, cut=()):
    n = len(P); r = np.random.default_rng(5); u = np.linspace(0, n / 14, n); w = np.interp(u, np.arange(int(n / 14) + 2), r.uniform(2.4, 4.1, int(n / 14) + 2)); a = np.zeros((H, W), np.float32)
    for off, o in ((0, 1), (1.6, .45)):
        for i in range(0, n - 3, 3): a = seg(a, P[i:i + 4] + (off, -off), w[i], o)
    a *= np.clip(.86 + .24 * noise(81, 1.4) + .12 * noise(82, 9), .15, 1)
    for x in cut: a[:, int(x - BW / 2 - 2):int(x + BW / 2 + 2)] = 0
    ink.save(rgba(np.zeros((H, W, 3), np.float32) + C('#4A453B'), a), name)
def seg(a, P, w, o):
    x0, y0 = np.maximum(P.min(0).astype(int) - 6, 0); x1, y1 = P.max(0).astype(int) + 7; b = a[y0:y1, x0:x1]; m = np.zeros((b.shape[0] * 4, b.shape[1] * 4), np.uint8)
    cv2.polylines(m, [np.round((P - [x0, y0]) * 64).astype(np.int32)], False, 255, max(1, int(round(w * 4))), cv2.LINE_AA, 4); a[y0:y1, x0:x1] = np.maximum(b, o * cv2.resize(m, b.shape[::-1], interpolation=cv2.INTER_AREA) / 255.); return a
def do_trace():
    P = route([(1588, 136), (1472, 300), (1330, 180), (1200, 200), (1178, 245), (1072, 150), (935, 325), (862, 392)]); pencil(P, 'trace_1.webp')
    pencil(P[:np.argmax(P[:, 0] < BARS[6] + BW / 2 + 3)], 'trace_3.webp', BARS[7:])      # the same line again: behind two uprights, stopped dead by the third

def do_check():
    A = [np.asarray(Image.open(ink.OUT + f'wp_base_{n}.webp').convert('RGB')).astype(float) for n in 'abc']
    for i, j in ((0, 1), (1, 2), (0, 2)):                                       # boil: a breath of movement, never a jump
        f = cv2.calcOpticalFlowFarneback(*[cv2.GaussianBlur(A[k], (0, 0), 1.5).mean(2).astype(np.uint8) for k in (i, j)], None, .5, 3, 21, 3, 7, 1.5, 0)
        d = np.percentile(np.hypot(f[..., 0], f[..., 1]), 99); print('pass', i, j, 'moves', round(float(d), 2), 'px'); assert .2 < d < 3
    for n in ['wp_second', 'wp_eyes_a', 'wp_eyes_b', 'wp_pupils', 'wp_bars_a', 'wp_bars_b', 'wp_fig_back', 'wp_fig_head', 'wp_fig_hands', 'wp_fig_push', 'wp_replay_1', 'wp_replay_2', 'wp_replay_3', 'trace_1', 'trace_3']:
        im = Image.open(ink.OUT + n + '.webp'); assert im.size == (W, H) and im.mode == 'RGBA', n; print(n, im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox())
    b = json.load(open(ink.OUT + 'bars.json')); assert len(b['x']) == 9 and all(490 <= x - BW / 2 and x + BW / 2 <= 1580 for x in b['x'])

# ---------- preview: every stage stacked, bare and with the furniture blocked in
def do_preview():
    have = lambda n: os.path.exists(ink.OUT + n + '.webp'); op = lambda n: Image.open(ink.OUT + n + '.webp').convert('RGBA'); room = [n for n in ('room', 'washstand', 'bed') if have(n)]
    late = ['wp_second', 'wp_eyes_a', 'wp_pupils']                                   # from stage 2 on the engine keeps the second paper at half strength
    for k, ns in enumerate([[], late[1:], late + ['wp_bars_a'], late + ['wp_fig_back', 'wp_fig_head', 'wp_bars_a', 'wp_fig_hands']]):
        st = op('wp_base_a')
        for n in ns:
            im = op(n)
            if n == 'wp_second': im.putalpha(im.getchannel('A').point(lambda v: v // 2))
            st = Image.alpha_composite(st, im)
        st.save(PREV + f'wallpaper_stage{k}.png')
        for n in room: st = Image.alpha_composite(st, op(n))
        st.resize((960, 540)).save(PREV + f'wallpaper_room{k}.png')

if __name__ == '__main__':
    want = sys.argv[1:] or ['base', 'bars', 'fig', 'eyes', 'second', 'push', 'replay', 'trace', 'check', 'preview']
    for w in want: globals()['do_' + w]()
