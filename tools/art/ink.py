"""Shared pen for every stand-in drawing: wobbly variable-width ink strokes, hatching, palette, saving."""
import math, os, numpy as np, cairo
from PIL import Image
PAPER, SHADE, INK, GRAPH, DARK = '#E8DFC8', '#CFC3A6', '#1E1A15', '#5B554A', '#2A241C'
YEL, YELD, PLASTER = '#C8B03A', '#8C7C22', '#D9D2C2'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT, SRC = ROOT + '/site/assets/img/', ROOT + '/assets_src/visual/'
def rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))

class Pen:
    """p = Pen(1920,1080, seed=1); p.line([(x,y),...], w=3); p.hatch(poly, angle=45, gap=9); p.save('bed.webp')"""
    def __init__(s, w, h, seed=0, bg=None, ss=2):
        s.w, s.h, s.ss, s.r = w, h, ss, np.random.default_rng(seed)
        s.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * ss, h * ss); s.c = cairo.Context(s.surf); s.c.scale(ss, ss)
        s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
        if bg: s.c.set_source_rgb(*rgb(bg)); s.c.paint()
    def _res(s, pts, step=7, wob=1.0):
        P = np.array(pts, float); d = np.hypot(*np.diff(P, axis=0).T); L = np.r_[0, np.cumsum(d)]
        n = max(3, int(L[-1] / step)); t = np.linspace(0, L[-1], n)
        X = np.c_[np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])]
        k = max(2, n // 9 + 2); N = s.r.normal(0, wob, (k, 2)); u = np.linspace(0, k - 1, n)
        return X + np.c_[np.interp(u, range(k), N[:, 0]), np.interp(u, range(k), N[:, 1])]
    def line(s, pts, w=2.5, col=INK, a=1, wob=1.1, taper=.35, close=False):
        """One pen stroke; width swells and thins, ends taper."""
        if close: pts = list(pts) + [pts[0]]
        X = s._res(pts, wob=wob); n = len(X); u = np.linspace(0, 1, n)
        press = np.interp(u, np.linspace(0, 1, max(3, n // 12 + 2)), s.r.uniform(.68, 1.22, max(3, n // 12 + 2)))
        if taper and not close: press = press * np.clip(np.minimum(u, 1 - u) * n / 5, taper, 1)
        s.c.set_source_rgba(*rgb(col), a)
        for i in range(n - 1):
            s.c.set_line_width(max(.4, w * press[i])); s.c.move_to(*X[i]); s.c.line_to(*X[i + 1]); s.c.stroke()
    def path(s, poly, wob=0):
        X = s._res(list(poly) + [poly[0]], wob=wob) if wob else poly
        s.c.new_path(); s.c.move_to(*X[0]); [s.c.line_to(*q) for q in X[1:]]; s.c.close_path()
    def fill(s, poly, col=PAPER, a=1, wob=.8): s.path(poly, wob); s.c.set_source_rgba(*rgb(col), a); s.c.fill()
    def erase(s, poly, wob=0): s.path(poly, wob); s.c.set_operator(cairo.OPERATOR_CLEAR); s.c.fill(); s.c.set_operator(cairo.OPERATOR_OVER)
    def hatch(s, poly, angle=45, gap=9, w=1.3, col=INK, a=.85, skip=.06, wob=.8):
        """Engraver's hatching clipped to a polygon; layer two angles for cross-hatch."""
        P = np.array(poly, float); cx, cy = P.mean(0); R = np.hypot(*(P - [cx, cy]).T).max() + 5
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        s.c.save(); s.path(poly); s.c.clip(); y = -R
        while y < R:
            if s.r.random() > skip:
                x0, x1 = -R * s.r.uniform(.93, 1), R * s.r.uniform(.93, 1)
                s.line([(cx + x0 * ca - y * sa, cy + x0 * sa + y * ca), (cx + x1 * ca - y * sa, cy + x1 * sa + y * ca)], w, col, a, wob)
            y += gap * s.r.uniform(.8, 1.22)
        s.c.restore()
    def bezier(s, p0, p1, p2, p3, n=40):
        t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
        return ((1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t*t*p2 + t**3*p3).tolist()
    def image(s):
        a = np.ndarray((s.h * s.ss, s.w * s.ss, 4), np.uint8, s.surf.get_data()).astype(float)
        al = a[..., 3:4]; c = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)[..., ::-1]
        im = Image.fromarray(np.concatenate([c.clip(0, 255), al], -1).astype(np.uint8), 'RGBA')
        return premul_resize(im, (s.w, s.h))
    def save(s, name, q=85): save(s.image(), name, q)

def premul_resize(im, size):
    a = np.asarray(im.convert('RGBA')).astype(float); a[..., :3] *= a[..., 3:] / 255
    b = np.asarray(Image.fromarray(a.round().astype(np.uint8), 'RGBA').resize(size, Image.LANCZOS)).astype(float)
    b[..., :3] = np.where(b[..., 3:] > 0, b[..., :3] * 255 / np.maximum(b[..., 3:], 1), 0)
    return Image.fromarray(b.clip(0, 255).astype(np.uint8), 'RGBA')
def save(im, name, q=85):
    os.makedirs(OUT, exist_ok=True); im.save(OUT + name, **({'quality': q, 'method': 5} if name.endswith('.webp') else {}))
    print(name, im.size, os.path.getsize(OUT + name) // 1024, 'KB')
def ink_from_scan(path, col=INK, lo=70, hi=175, crop=None):
    """Printed or drawn line art on light paper -> coloured ink on transparency. Works for the student's scans too."""
    g = Image.open(path).convert('L'); g = g.crop(crop) if crop else g
    al = 255 - np.clip((np.asarray(g, float) - lo) * 255 / (hi - lo), 0, 255)
    o = np.zeros(al.shape + (4,), np.uint8); o[..., :3] = [int(c * 255) for c in rgb(col)]; o[..., 3] = al
    return Image.fromarray(o, 'RGBA')

if __name__ == '__main__':
    p = Pen(500, 300, 1, bg=PAPER); q = [(60, 60), (240, 50), (250, 230), (50, 240)]
    p.fill(q, SHADE); p.hatch(q, 40, 9); p.hatch(q, -35, 12, a=.6); p.line(q, 5, close=True); p.line(p.bezier((300, 220), (330, 20), (460, 40), (420, 240)), 4)
    p.image().save('/tmp/ink.png'); assert p.image().size == (500, 300)
