"""Pictures only the web pages use: Hatfield's 1892 plate as ink, torn-edge masks, a roll of the wallpaper that tiles, and its loose curls.
Run again whenever wp_base_a.webp changes. Usage: web.py [folder holding wp_base_a.webp]"""
import os, sys, numpy as np
from PIL import Image, ImageFilter
from ink import OUT, SRC, INK, ink_from_scan, save
IN = sys.argv[1] if len(sys.argv) > 1 else OUT
R = np.random.default_rng(1892)

def noise(n, steps):
    """Sum of value noises: steps = [(spacing px, amplitude)], a tear is long wander plus short fibres."""
    y, x = np.zeros(n), np.arange(n)
    for s, a in steps:
        k = np.r_[R.normal(0, 1, n // s + 1)]; k = np.r_[k, k[0]]            # closes on itself, so it tiles
        y += a * np.interp(x, np.linspace(0, n, len(k)), k)
    return y
def mask(a, name):
    o = np.zeros(a.shape + (4,), np.uint8); o[..., 3] = a.clip(0, 1) * 255
    im = Image.fromarray(o, 'RGBA'); im.save(OUT + name, lossless=True, exact=False, method=6); print(name, im.size, os.path.getsize(OUT + name) // 1024, 'KB')

# Hatfield, cleaned of the page around him and cut to the drawing (his printed caption is set again in type).
h = ink_from_scan(SRC + 'story/hatfield_1892_yellow_wallpaper.png', INK, 90, 190, (20, 0, 1090, 1255))
h = h.resize((900, round(900 * h.height / h.width)), Image.LANCZOS); h.save(OUT + 'web_hatfield.webp', quality=50, alpha_quality=50, method=6); print('web_hatfield.webp', h.size, os.path.getsize(OUT + 'web_hatfield.webp') // 1024, 'KB')

# Side growth. Height is the whole page, width the widest the paper ever gets. It opens in steps, as a peel does.
H, W = 3600, 400
u = np.linspace(0, 1, H); grow = np.interp(u, [0, .05, .2, .24, .42, .46, .66, .7, .86, 1], [0, .05, .13, .22, .30, .43, .52, .66, .76, .92])
edge = W * grow + noise(H, [(300, 9), (90, 7), (24, 3), (6, 1.4)]) * np.interp(u, [0, .1], [.2, 1])
x = np.arange(W)[None, :]
mask(edge[:, None] - x, 'web_edge.webp')
edge = W * grow + noise(H, [(300, 9), (90, 7), (24, 3), (6, 1.4)]) * np.interp(u, [0, .1], [.2, 1])
mask((edge[:, None] - x)[:, ::-1], 'web_edge_r.webp')

for name, flip in (('web_reach.webp', 1), ('web_reach_r.webp', -1)):   # how far the bare curls get: long uneven tongues
    e2 = W * grow * .86 + (noise(H, [(230, 26), (110, 26), (45, 12), (9, 3)]) - 10) * np.interp(u, [0, .12, .5], [0, .5, 1])
    mask((e2[:, None] - x)[:, ::flip], name)

# Bottom of the opening wall: torn off, tiles sideways. Two masks in one picture is not possible, so the rim is its own file.
w, hh = 1920, 90
e = 46 + noise(w, [(240, 13), (70, 7), (18, 3), (5, 1.3)]); y = np.arange(hh)[:, None]
mask(y - e[None, :], 'web_tear.webp')
mask(y - (e - 5 - np.abs(noise(w, [(60, 5), (9, 2)])))[None, :], 'web_tear_rim.webp')

# One roll of paper for the margins and the foot: wp_base_a cut to whole repeats and mirrored downwards, so it tiles both ways.
# The curls are lifted from the same picture, dark line only, to run past the torn edge on to the page.
def period(g):
    """Sideways repeat of the pattern in px, found by sliding the wall over itself."""
    g = g - g.mean(0); return min(range(300, 900), key=lambda k: np.abs(g[:, k:] - g[:, :-k]).mean())
p = IN + '/wp_base_a.webp'
if os.path.exists(p):
    im = np.asarray(Image.open(p).convert('RGB'), float); G = np.asarray(Image.open(p).convert('L').filter(ImageFilter.GaussianBlur(3)), float)
    P = period(G); n = (im.shape[1] - 24) // P * P; print('repeat', P, 'cut', n)
    t = np.linspace(1, 0, 24)[None, :, None]; roll = im[:, :n].copy(); roll[:, :24] = im[:, n:n + 24] * t + roll[:, :24] * (1 - t)
    roll = np.concatenate([roll, roll[::-1]]); wall = Image.fromarray(roll.astype(np.uint8))
    size = (1200, round(1200 * wall.height / wall.width)); save(wall.resize(size, Image.LANCZOS), 'web_wall.webp', 62)
    from wallpaper import base_mask                                     # the pattern itself, in the same place as in wp_base_a
    m = base_mask(0); c = m[:, :n].copy(); c[:, :24] = m[:, n:n + 24] * t[..., 0] + c[:, :24] * (1 - t[..., 0])
    c = Image.fromarray((np.concatenate([c, c[::-1]]).clip(0, 1) * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    o = np.zeros(size[::-1] + (4,), np.uint8); o[..., :3] = [0x8C, 0x7C, 0x22]; o[..., 3] = np.asarray(c)
    Image.fromarray(o, 'RGBA').save(OUT + 'web_curls.webp', quality=50, alpha_quality=55, method=6); print('web_curls.webp', size, os.path.getsize(OUT + 'web_curls.webp') // 1024, 'KB')

    # Stage 5 for the strip of stages: strips pulled upwards from the skirting, each leaning and narrowing to its own tip.
    X, Y = np.meshgrid(np.arange(1920), np.arange(1080)); gone = np.zeros(X.shape, bool); rim = gone.copy()
    for foot, half, tip, lean, k in ((640, 120, 300, 40, .3), (840, 170, 190, -30, .28), (1090, 190, 330, 30, .25), (1330, 180, 250, -45, .3), (1500, 80, 400, 10, .35),
                                     (700, 62, 60, 95, .55), (905, 90, -160, 60, .6), (1120, 60, 70, -80, .5), (1275, 96, -120, 90, .6), (1440, 50, 150, -60, .5)):
        up = ((Y - tip) / (735 - tip)).clip(0, 1); c = foot + lean * (1 - up) * 1.6; hw = half * up ** k * (Y > tip)
        l, r = (noise(1080, [(130, 12), (40, 7), (11, 4), (3, 2)])[:, None] * np.minimum(1, up * 4) for _ in 'lr')
        gone |= (X > c - hw + l) & (X < c + hw + r); w2 = 9 + np.abs(noise(1080, [(60, 9), (12, 4)]))[:, None]
        rim |= (X > c - hw + l - w2 * (lean > 0)) & (X < c + hw + r + w2 * (lean <= 0)) & (Y > tip - 6)
    keep = im.copy(); keep[rim & ~gone] = [0xF0, 0xE8, 0xCF]
    o = np.dstack([keep, np.where(gone, 0, 255)]).astype(np.uint8)
    Image.fromarray(o, 'RGBA').resize((1200, 675), Image.LANCZOS).save(OUT + 'web_torn.webp', quality=66, alpha_quality=70, method=6); print('web_torn.webp', os.path.getsize(OUT + 'web_torn.webp') // 1024, 'KB')
else: print('no wp_base_a.webp yet, web_wall, web_curls and web_torn skipped')

# A slip of the notebook's own paper with the ruled lines taken out; the page stretches it by its corners.
p = IN + '/page.webp'
if os.path.exists(p):
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    for y0 in (74, 140, 206, 272, 337): a[y0 - 8:y0 + 8, 24:1165] = a[y0 - 26:y0 - 10, 24:1165]
    im = Image.fromarray(a, 'RGBA'); im.save(OUT + 'web_slip.webp', quality=82, method=6); print('web_slip.webp', im.size, os.path.getsize(OUT + 'web_slip.webp') // 1024, 'KB')

# Stage 4 for the strip of stages: the creeping sheet recoloured to the pattern's own two tones, small and many, some already past the bars.
p, q = IN + '/creep.webp', IN + '/wp_bars_a.webp'
if os.path.exists(p) and os.path.exists(q):
    sheet = Image.open(p).convert('RGBA'); wall = Image.new('RGBA', (1920, 1080)); bars = Image.open(q).convert('RGBA')
    def put(x, y, w, f, d):
        c = sheet.crop((480 * f, 0, 480 * f + 480, 300)); g = np.asarray(c.convert('L'), float)[..., None] / 230
        a = np.dstack([np.array([0x3E, 0x35, 0x10]) * (1 - g) + np.array([0xDD, 0xC9, 0x62]) * g, np.asarray(c)[..., 3]]).clip(0, 255).astype(np.uint8)
        c = Image.fromarray(a, 'RGBA').resize((w, w * 300 // 480), Image.LANCZOS); c = c if d > 0 else c.transpose(Image.FLIP_LEFT_RIGHT); wall.alpha_composite(c, (x, y))
    for w in ((500, 40, 330, 2, 1), (1130, 20, 340, 9, 1), (820, 205, 330, 5, -1), (1290, 210, 300, 7, -1)): put(*w)
    wall.alpha_composite(bars)
    for w in ((800, 40, 360, 0, 1), (490, 245, 320, 10, -1), (1080, 235, 260, 3, 1)): put(*w)
    wall.resize((1200, 675), Image.LANCZOS).save(OUT + 'web_women.webp', quality=70, alpha_quality=70, method=6); print('web_women.webp', os.path.getsize(OUT + 'web_women.webp') // 1024, 'KB')
