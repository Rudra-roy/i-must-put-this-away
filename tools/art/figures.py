"""Figure slots: the creeping narrator (rotoscoped from Muybridge 1887, plate 182, then dressed), John in pieces, Jennie, a hand, a key.
Borrowed CC0 line art is in assets_src/visual/openclipart/, see planning/credits_extra.md.  Run: python3 tools/art/figures.py [slot ...]"""
import sys, math, numpy as np, cairo, cv2
from PIL import Image
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from ink import *
OC = SRC + 'openclipart/'
TAU = 2 * math.pi

# ---------- small drawing helpers ----------
def spline(P, n=14, closed=False):
    """Catmull-Rom through P: smooth, repeatable, no random wobble (so animation frames do not boil)."""
    P = np.array(P, float); Q = np.vstack([P[-1], P, P[:2]]) if closed else np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        out.append(.5*((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t**2 + (3*b-a-3*c+d)*t**3))
    return np.vstack(out + ([] if closed else [P[-1:]]))
def ribbon(X, w0, w1=None, prof=None):
    """Outline of a tapering strip along X. prof(u) gives the half width; default swells in the middle like a graver's cut."""
    X = np.array(X, float); u = np.linspace(0, 1, len(X)); T = np.gradient(X, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9
    h = prof(u) if prof else (np.interp(u, [0, 1], [w0, w1]) if w1 is not None else w0 * np.sin(np.pi * u) ** .7 + .12)
    N = np.c_[-T[:, 1], T[:, 0]] * np.asarray(h)[:, None] / (1 if prof else 2); return np.vstack([X + N, (X - N)[::-1]])
def geo(p, g, col=INK, a=1):
    """Fill a shapely shape."""
    p.c.set_source_rgba(*rgb(col), a)
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'Polygon' or q.is_empty: continue
        p.c.new_path()
        for ring in [q.exterior, *q.interiors]:
            c = list(ring.coords); p.c.move_to(*c[0]); [p.c.line_to(*k) for k in c[1:]]; p.c.close_path()
        p.c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); p.c.fill()
def clip(p, g):
    p.c.save(); p.c.new_path()
    for q in getattr(g, 'geoms', [g]):
        c = list(q.exterior.coords); p.c.move_to(*c[0]); [p.c.line_to(*k) for k in c[1:]]; p.c.close_path()
    p.c.set_fill_rule(cairo.FILL_RULE_WINDING); p.c.clip()
def cut(p, pts, w=1.6, col=PAPER, a=1, n=14): p.fill(ribbon(spline(pts, n), w), col, a, 0)
def poly(X): return Polygon(X).buffer(0)
def rim(im, px=2.2, col=PAPER, soft=.7):
    """Paper left round the figure by the scissors, a little uneven."""
    a = np.asarray(im)[..., 3]; k = 4; A = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    d = cv2.distanceTransform((A < 128).astype(np.uint8), cv2.DIST_L2, 5) / k
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]] / k
    w = px * (1 + .28*np.sin(xx*.11 + 1) * np.sin(yy*.13) + .15*np.sin(xx*.31 + yy*.23))
    m = cv2.resize(np.clip((w - d) * 2 + .5, 0, 1).astype(np.float32), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    base = np.zeros(a.shape + (4,), np.uint8); base[..., :3] = [round(c*255) for c in rgb(col)]; base[..., 3] = (m*255).astype(np.uint8)
    b = Image.fromarray(base, 'RGBA'); b.alpha_composite(im); return b
def lineart(name, lo=70, hi=190):
    """CC0 line art -> (ink alpha, inside mask), both float 0..1. Transparent areas count as white."""
    im = Image.open(OC + name).convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im)
    ink = 1 - np.clip((np.asarray(w.convert('L'), float) - lo) / (hi - lo), 0, 1)
    ink = np.pad(ink, 12); m = cv2.morphologyEx((ink > .4).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    f = m.copy(); cv2.floodFill(f, None, (0, 0), 2); return ink[12:-12, 12:-12], ((f != 2).astype(float))[12:-12, 12:-12]
def layer(alpha, col):
    o = np.zeros(alpha.shape + (4,), np.uint8); o[..., :3] = [round(c*255) for c in rgb(col)]; o[..., 3] = (np.clip(alpha, 0, 1)*255).astype(np.uint8)
    return Image.fromarray(o, 'RGBA')
def warp(a, M, size, ss=2):
    M = np.array(M, float) * ss; return np.clip(cv2.warpAffine(a.astype(np.float32), M, (size[0]*ss, size[1]*ss), flags=cv2.INTER_AREA if abs(np.linalg.det(M[:, :2])) < 1 else cv2.INTER_CUBIC), 0, 1)

# ---------- creep ----------
# Read off the 12 side views of plate 182 by eye: x from the middle of the back, height above the boards, in 480-wide frames.
# The far limbs are half a cycle behind. While a hand or knee is planted it slides back exactly STRIDE px a frame, so nothing skates.
STRIDE, K, CX, GY = 16.6, 1.03, 256, 290
_st = lambda x0, n: [(x0 - STRIDE*i, 0) for i in range(n)]
HAND = [(67, 0), (76, 13), (124, 27), (178, 22)] + _st(200, 8)                                        # near fingertips, frames 1..12
KNEE = _st(1, 7) + [(-93, 5), (-62, 8), (-24, 7), (8, 3), (17.6, 0)]                                  # near knee, frames 1..12
def P(x, h): return (CX + K*x, GY - K*h)
def Ps(L): return [P(*q) for q in L]
def ik(S, W, a=80, b=78):
    d = np.subtract(W, S); L = min(np.hypot(*d), a + b - .5); u = d / np.hypot(*d); x = (a*a - b*b + L*L) / (2*L); y = math.sqrt(max(a*a - x*x, 0))
    return S + u*x + np.array([u[1], -u[0]]) * y                                                      # elbow points back, as on the plate
_u = np.linspace(0, 1, 60); PUFF = (_u, np.where(_u < .38, 28*np.sqrt(np.clip(1 - ((.38 - _u)/.39)**2, 0, 1)), 8.5 + 19.5*np.cos(np.clip((_u - .38)/.5, 0, 1)*np.pi/2)**1.5))
R = np.random.default_rng(182); FOLD = R.uniform(0, 1, (26, 6))
def arm(p, f, near):
    t = f / 12 * TAU; S = np.array([80 if near else 88, 150 + 1.5*math.cos(2*t)]); tip, h = (HAND[f % 12]); tip -= 0 if near else 9
    lift = h / 27; W = np.array([tip - 35 + 6*lift, 13 + h*1.05 + 8*lift]); E = ik(S, W); u = (W - E) / np.hypot(*(W - E)); v = np.array([-u[1], u[0]])
    puff = ribbon(spline([S - (E - S)*.26 + [1, 2], S - (E - S)*.08, S*.6 + E*.4 + [-2, 0], E], 16), 0, prof=lambda s: np.interp(s, *PUFF))
    fore = ribbon(spline([S*.12 + E*.88, E, E*.5 + W*.5 + v*1, W - u*3], 10), 0, prof=lambda s: np.interp(s, [0, .3, 1], [10, 9.5, 6.6]))
    cuff = [W - u*9 + v*8, W + u*1 + v*8.8, W + u*1 - v*8.8, W - u*9 - v*8]
    # hand: fingers spread on the boards when planted, hanging from the wrist when it swings
    q = -.62*lift; H = lambda a, b: (W[0] + a*math.cos(q) - b*math.sin(q), W[1] + a*math.sin(q) + b*math.cos(q))
    fingers = [([H(10, -6), H(19, -8.4), H(26, -12.3)], 5.4), ([H(11, -4), H(24, -5.6), H(34.5, -12)], 5.8), ([H(12, -1), H(26, -1.6), H(40, -9.8)], 5.8), ([H(12, 2), H(24, 2.6), H(37, -3.6)], 5.6)]
    hand = [H(-6, 5.6), H(4, 6.6), H(13, 5), H(18, 1), H(17, -6), H(11, -11.6), H(2, -12.8), H(-6, -7)]
    g = unary_union([poly(Ps(puff)), poly(Ps(fore)), Point(P(*E)).buffer(9.4*K)]).buffer(7).buffer(-7); hg = unary_union([poly(spline(Ps(hand), 6, True))] + [poly(ribbon(spline(Ps(q), 8), w*K, w*.5*K)).union(Point(Ps(q)[-1]).buffer(w*.25)) for q, w in fingers])
    if near: geo(p, unary_union([g, hg]).buffer(1.5), PAPER)                                          # the cut line that keeps her arm off her dress
    geo(p, hg); geo(p, g); geo(p, poly(Ps(cuff)).buffer(.7), INK); geo(p, poly(Ps(cuff)).buffer(-.7), PAPER)
    for y in (-4.6, -2.2, .6): cut(p, Ps([H(7, y*.8 + 1), H(13, y*1.05 + .4), H(20, y*1.3)]), .75)
    if near:                                                                                          # gathers of the big sleeve, seams, button row
        ax = E - S; n = np.array([-ax[1], ax[0]]) / np.hypot(*ax)
        for k, (o, a, b, w) in enumerate([(-15, .02, .55, 1.5), (-9, -.08, .7, 1.1), (-2, -.1, .5, 1.6), (5, -.1, .78, 1.2), (11, -.04, .6, 1.5), (16, .08, .5, 1.)]):
            cut(p, Ps([S + ax*a + n*o*.7, S + ax*(a*.5 + b*.5) + n*o*1.12, S + ax*b + n*o*.5]), w)
        cut(p, Ps([E*.8 + W*.2 + v*3.5, E*.5 + W*.5 + v*3.5, E*.15 + W*.85 + v*2.5]), 1.1)
        for k in (.55, .68, .81): q = P(*(E*(1-k) + W*k - v*3.2)); geo(p, Point(q).buffer(1.05), PAPER)
def creep_frame(f):
    p = Pen(480, 300, 5, ss=4); t = f / 12 * TAU; bob = 2.2*math.cos(2*t + .6); sway = math.sin(t - .7)
    kn, kf = KNEE[f % 12], KNEE[(f + 6) % 12]; arm(p, f + 6, False)
    hip = np.array([-52, 113 + bob]); cap = lambda A, B, r0, r1: poly(ribbon(spline([A, (np.add(A, B)/2), B], 8), 2*r0, 2*r1)).union(Point(B).buffer(r1)).union(Point(A).buffer(r0))
    heel = lambda k: (k[0]*.8 - 104, 24 + 9*math.sin((k[0] + 100) / 118 * 2.4) + k[1])
    tail = -238 + 5*math.sin(t - 1.9); front = max(kn[0], kf[0])
    legs = unary_union([Point(hip).buffer(41)] + [cap(hip, (k[0], k[1] + 17), 36, 19) for k in (kn, kf)] + [cap((k[0], k[1] + 15), heel(k), 17, 11) for k in (kn, kf)])
    train = poly(spline([(-80, 110), (-104, 74 + 4*sway), (-140, 45 + 5*math.sin(t - 1.2)), (-186, 25 + 4*math.sin(t - 1.6)), (tail + 22, 11 + 2*math.sin(t - 2)), (tail + 4, 3.5), (tail - 4, 0), (-150, -3), (front + 10, -3), (front + 25 + 3*sway, 1), (front + 17, 16), (front*.55 + 22, 55), (22, 98 + bob), (-10, 140), (-50, 140)], 8, True))
    skirt = unary_union([legs, train]).buffer(24).buffer(-24).buffer(-7).buffer(7)
    bod = poly(spline([(-30, 152 + bob), (-8, 160 + bob), (18, 168 + bob), (50, 177 + bob), (78, 178), (99, 171), (108, 158), (100, 138), (84, 121), (66, 113 + bob*.5), (48, 113 + bob), (28, 104 + bob), (4, 100 + bob), (-26, 110 + bob)], 8, True))
    bust = poly(spline([(-34, 146 + bob), (-52, 157 + bob), (-74, 148 + bob), (-90, 122 + bob), (-70, 100), (-30, 110)], 8, True))    # gathers behind the waist
    dress = unary_union([skirt, bod, bust]).buffer(4).buffer(-4); fl = lambda g: Polygon(Ps(g.exterior.coords)).intersection(box(0, 0, 480, GY + .4))
    hemx = np.linspace(tail - 8, front + 40, 60); notch = poly(np.vstack([np.c_[hemx, 1.9*np.abs(np.sin((hemx - tail)*.105)) ** 3 * (1 + .5*np.sin(hemx*.31))], [(front + 40, -9), (tail - 8, -9)]]))
    D = fl(dress.difference(notch)); D = max(getattr(D, 'geoms', [D]), key=lambda q: q.area); geo(p, D)
    # head: low, looking at the boards ahead
    nod = -.5 + .05*math.sin(2*t + .4); HC = np.array([127, 157 + 1.6*math.cos(2*t - .5)]); ca, sa = math.cos(nod), math.sin(nod)
    F = lambda L: Ps([HC + [x*ca - y*sa, x*sa + y*ca] for x, y in L])
    geo(p, poly(ribbon(spline(Ps([(92, 160), (108, 160), HC + [-2, -4]]), 8), 25*K, 21*K)))
    geo(p, poly(spline(F([(-20, 6), (-14, 19), (2, 24), (15, 19), (20.5, 10), (21, 4.5), (28.5, -4), (27, -5.8), (22, -6.6), (24, -9.4), (21.6, -11), (23, -13.4), (19.6, -15.6), (20.4, -20), (17, -23.5), (11, -24.5), (2, -19), (-6, -17), (-16, -10)]), 7, True)))
    cut(p, Ps([(97, 172), (102, 160), (99, 147)]), 2.4)                                               # stand collar
    # folds: gathered at the waist, thrown over the hips, spilling to the hem
    clip(p, D.buffer(-2.2))
    ends = np.linspace(tail + 14, front + 8, 13)
    for i, e in enumerate(ends):
        r = FOLD[i]; u = i / 12; x0 = -36 + 52*u; w = .9 + 1.7*r[0]; top = 145 + bob - 34*u
        mid = (-98 + 104*u + 6*r[1] + 3*math.sin(t - 1 - 2*(1-u)), 84 - 18*abs(u - .45) + 8*r[2]); hem = (e + 9*(r[3] - .5), 5 + 7*r[4])
        a = np.array(spline([(x0, top), (mid[0]*.6 + x0*.4 - 20*(1-u), 122 - 16*u), mid, (mid[0]*.35 + e*.65, 34 - 6*u), hem], 12)); n = len(a)
        s0, s1 = int(n*(.05 + .22*r[5])), int(n*[.34, .78, .55, .9][i % 4]); s2 = min(s1 + int(n*.07), n - 7)
        s0 = min(s0, s1 - 9); cut(p, Ps(a[s0:s1:3]), w); cut(p, Ps(a[s2::3]), w*1.2)
        b = a + [6.5, 1.5]; q = [.3, .5, .12, .42][i % 4]; cut(p, Ps(b[int(n*q):int(n*(q + .3 + .15*r[0])):3]), w*.55)
        if i % 3 == 0: b = a + [10.5, 2]; cut(p, Ps(b[int(n*(q + .1)):int(n*(q + .34)):3]), w*.45)
    for k in range(4): cut(p, Ps([(-40 - 4*k, 152 - 5*k + bob), (-58 - 3*k, 150 - 7*k + bob), (-74 - 1*k, 139 - 8*k + bob)]), 1.5 - .2*k)
    for i in range(16):                                                                               # short hatching where the hem rubs along the floor
        r = FOLD[i + 10]; x = tail + 24 + (front - tail - 26)*(i + .5*r[0]) / 16; cut(p, Ps([(x, 3), (x + 4 + 3*r[1], 7 + 4*r[2]), (x + 7, 12 + 8*r[3])]), .9)
    for dx, w in ((-18, 1.3), (-8, 1.0), (2, 1.4)): cut(p, Ps([(dx - 14, 157 + bob), (dx - 2, 132 + bob), (dx + 8, 104 + bob)][::1]), w if dx > -10 else w)   # waistband
    for i, (x, h, L) in enumerate([(22, 164, 17), (31, 167, 24), (40, 170, 28), (50, 172, 25), (60, 172, 20)]): cut(p, Ps([(x, h + bob), (x + 6, h - L*.5 + bob), (x + 7, h - L + bob)]), 1.2)
    p.c.restore(); arm(p, f, True)
    # loose hair: locks hang from the crown and swing a beat behind her
    locks = []
    for i in range(9):
        u = i / 8; r = FOLD[i]; root = HC + np.array([-15 + 22*u, 9 + 12*math.sin(u*2.6) - 2*u]); L = [66, 92, 78, 108, 88, 101, 74, 84, 60][i]; s = 6.5*math.sin(t - .9 - .5*r[1]) + 3*math.sin(2*t - 1.4)
        a = spline([root + [-3 + 2*u, 0], root + [-8 + 12*u, -16], root + [-9 + 15*u + s*.35, -L*.55], root + [-6 + 15*u + s*.8 + 5*(r[2] - .5), -L*.82], root + [-3 + 16*u + s*1.25 + 8*(r[3] - .5), -L]], 9)
        if i > 6: a = a[:int(len(a)*.78)]
        locks.append((a, 12 - 4*u)); 
    cover = unary_union([poly(ribbon(Ps(a), 0, prof=lambda s, w=w: K*w*(np.clip(s*4, .3, 1)) * np.clip((1 - s)*1.35, .03, 1)**1.0 / 1.9)) for a, w in locks[:7]])
    geo(p, cover.buffer(1.2), PAPER); geo(p, cover); geo(p, poly(spline(F([(-21, 4), (-15, 20), (2, 26), (16, 20), (13, 12), (4, 4), (-2, -8), (-14, -10)]), 7, True)))
    for a, w in locks[7:]: cut(p, Ps(a[::3]), 3.2, INK)
    for i, (a, w) in enumerate(locks[:7]): cut(p, Ps((a + [1.5, 0])[4:int(len(a)*(.62 + .25*FOLD[i][4])):3]), .75 + .55*FOLD[i][5])
    for k in range(6): cut(p, F([(9 - 1.5*k, 23 - .6*k), (2.5 + 2.2*k - 9, 19.5 - 1.6*k + (k > 3)), (-13 + 3.6*k, 6 - 1.2*k)]), 1.05)       # hair drawn down from the crown into the locks
    for k, (a, b, c_) in enumerate([((-10, 21), (-19, 21.5), (-26, 13)), ((-16, 14), (-23, 9), (-26, -2)), ((13, 21), (20, 16.5), (23.5, 8))]):
        w = 1.6*math.sin(t - 1.1 - .7*k); cut(p, F([a, (b[0] + w*.5, b[1]), (c_[0] + w, c_[1] - w)]), 1.5, INK)
    cut(p, F([(12.5, 1.2), (15.5, 2.6), (19, 1.4)]), 1.5)
    a = np.array(rim(p.image(), 1.8)); a[GY + 1:, :, 3] = 0; return Image.fromarray(a, 'RGBA')           # flat on the boards: nothing below the ground line
def creep():
    S = Image.new('RGBA', (480*12, 300))
    for f in range(12):
        im = creep_frame(f); a = np.asarray(im)[..., 3]
        assert a[:, [0, -1]].max() < 8 and a[0].max() < 8, f'frame {f} touches its cell'
        S.paste(im, (480*f, 0))
    save(S, 'creep.webp', 88)


# ---------- the others ----------
def over(size, *ims):
    b = Image.new('RGBA', size)
    for i in ims: b.alpha_composite(i)
    return b
def cuts(p, L, w=1.6, col=PAPER, r=None):
    for q in L: cut(p, q, w * (r.uniform(.7, 1.3) if r else 1), col)
def john_hand():
    W, H = 520, 320; ink, ins = lineart('318760.png'); ink, ins = ink[:, ::-1], ins[:, ::-1]
    th, k = math.radians(27), .79; c, s = k*math.cos(th), k*math.sin(th); M = [[c, -s, 178], [s, c, -166]]; T = lambda x, y: (c*x - s*y + 178, s*x + c*y - 166)
    A, B = warp(ink, M, (W, H), 4), warp(ins, M, (W, H), 4)
    q = Pen(W, H, 3, ss=4); r = q.r; t0, b0 = T(402, 84), T(526, 262)                                 # sleeve mouth, top and bottom
    yy, xx = np.mgrid[:H*4, :W*4] / 4.; off = xx > np.interp(yy, [t0[1] - 40, t0[1], b0[1], H], [t0[0] + 4, t0[0] + 10, b0[0] + 10, b0[0] + 14]); off |= (xx > t0[0] - 8) & (yy < t0[1] + .5*(xx - t0[0]) - 1); A[off] = 0; B[off] = 0   # its printed sleeve goes, a dark one is cut below
    ring = spline([(222, 356), (186, 382), (156, 408), (139, 434), (143, 450), (160, 446), (188, 422), (214, 396), (240, 366)], 8); C = [(np.array([T(*z) for z in ring])*4).round().astype(np.int32)]
    blob = np.zeros(A.shape, np.uint8); cv2.fillPoly(blob, [(np.array([T(*z) for z in [(196, 372), (226, 372), (206, 404), (166, 452), (130, 456), (132, 424), (160, 396)]])*4).astype(np.int32)], 1); A[blob > 0] = 0; B[blob > 0] = 0
    z = np.zeros(A.shape, np.uint8); cv2.fillPoly(z, C, 1); A[(z > 0)] = 0; B = np.maximum(B, z)       # the print leaves this finger a blot: draw it curled under
    # shading on the hand, inside its own outline
    def hs(L, w): cuts(q, [[T(*a) for a in l] for l in L], w, INK, r)
    for i in range(24): u = i / 23; x, y = 372 + 60*(1-u), 172 + 150*u; hs([[(x - 8, y + 6), (x - 26 - 14*math.sin(u*3), y + 2 - 6*u), (x - 40 - 26*math.sin(u*3.1), y - 12)]], 1.25)
    for i in range(18): u = i / 17; x, y = 96 + 170*u, 408 - 78*u; hs([[(x, y - 4), (x + 5, y - 20 - 4*math.sin(u*3)), (x + 15, y - 34 - 10*math.sin(u*3))]], 1.05)
    for a, b in (((300, 196), (206, 262)), ((330, 214), (236, 290)), ((286, 176), (178, 250))): hs([[a, ((a[0]+b[0])/2 + 6, (a[1]+b[1])/2 - 2), b], [(a[0]+4, a[1]+7), ((a[0]+b[0])/2 + 11, (a[1]+b[1])/2 + 6), (b[0]+22, b[1]-6)]], 1.2)
    cut(q, [T(*a) for a in ring[::6]], 3.6, INK); cut(q, [T(*a) for a in [(150, 446), (143, 440), (148, 430), (155, 434)]], 1.2, INK)
    hs([[(158 + 9*i, 440 - 8*i), (152 + 9*i, 430 - 8.5*i), (150 + 9.4*i, 420 - 8.6*i)] for i in range(8)], 1.3)
    lines = np.asarray(q.image().resize((W*4, H*4), 3))[..., 3] / 255.
    hand = over((W*4, H*4), layer(B, PAPER), layer(lines * (B > .5), INK), layer(A, INK))
    p = Pen(W, H, 4, ss=4); t0, b0 = np.array(t0), np.array(b0)
    top = spline([t0, (424, 44), (470, 33), (W + 8, 30)]); bot = spline([(W + 8, 262), (500, 268), (456, 262), b0]); mouth = spline([b0, (b0 + t0)/2 + [-1, -4], t0])
    S = poly(np.vstack([top, bot, mouth])); geo(p, S); clip(p, S.buffer(-3))
    for i in range(17):                                                                               # cloth: long scratches, with creases bunched near the elbow side
        u = (i + .5) / 17; y0, y1 = t0[1] + (b0[1] - t0[1])*u, 34 + 228*u; n = r.integers(2, 4)
        for j in range(n):
            x0 = 405 + (W - 405)*(j + r.uniform(0, .5)) / n; x1 = x0 + r.uniform(22, 52); f = lambda x: y0 + (y1 - y0)*(x - 395)/125 + 5*math.sin(x*.045 + u*2)
            cut(p, [(x0, f(x0)), ((x0+x1)/2, f((x0+x1)/2) + 1.5), (x1, f(x1))], r.uniform(.7, 1.6))
    cuts(p, [[(470, 60), (452, 104), (462, 150)], [(494, 48), (474, 110), (488, 176)], [(462, 150), (448, 190), (458, 236)], [(478, 184), (470, 214), (480, 246)]], 2.6, INK)
    cuts(p, [[(473, 62), (456, 104), (465, 146)], [(497, 52), (478, 110), (491, 170)], [(465, 160), (452, 192), (461, 230)]], 2.2)
    cut(p, spline([t0 + [11, 4], (b0 + t0)/2 + [9, -2], b0 + [9, -5]]), 1.3); p.c.restore()
    for k in range(3): x, y = b0 + np.array([22 + 2*k, -20 - 19*k]); geo(p, Point(x, y).buffer(5.6), PAPER); geo(p, Point(x + .4, y + .4).buffer(4.4)); cut(p, [(x - 2.4, y - 2), (x, y - 2.8), (x + 2.4, y - 2)], 1)
    z = .64; im = premul_resize(over((W*2, H*2), premul_resize(hand, (W*2, H*2)), p.image().resize((W*2, H*2), 3)), (round(W*z), round(H*z)))
    o = Image.new('RGBA', (W, H)); o.paste(im, (W - im.width, (H - im.height)//2)); save(rim(o, 2), 'john_hand.webp', 90)   # sized so that, with the sprite against the stage edge, the fingertips lie on the door's edge
def john_shoes():
    p = Pen(220, 60, 6, ss=4); r = p.r
    for cx, m in ((62, 1), (156, -1)):                                                                # seen from the front, toes a little out
        X = lambda L: [(cx - m*x, y) for x, y in L]
        leg = X([(-25, -2), (22, -2), (25, 10), (27, 20), (12, 25), (-14, 25), (-28, 20)]); up = poly(spline(X([(-22, 16), (0, 10), (22, 16), (33, 32), (38, 46), (34, 54), (6, 57), (-24, 55), (-32, 48), (-29, 32)]), 8, True)); sole = poly(spline(X([(-35, 49), (-10, 52), (20, 52), (41, 48), (40, 56), (22, 59), (-20, 59), (-35, 56)]), 8, True))
        geo(p, unary_union([up, sole])); geo(p, poly(leg)); cuts(p, [X([(-28, 20.5), (-8, 26), (12, 26), (27, 20.5)])], 1.7)
        cuts(p, [X([(-33, 49.5), (-8, 53), (20, 53), (39, 49)])], 1.5)                                # welt
        cuts(p, [X([(-27, 39), (-10, 33), (10, 33), (32, 40)]), X([(-26, 41.5), (-10, 35.5), (10, 35.5), (31, 42.5)])], .9)   # toecap seam
        cuts(p, [X([(-17, 48), (-15, 42), (-6, 38.5)]), X([(-13, 48.5), (-11, 44), (-5, 41)])], 2.6)  # polish
        cuts(p, [X([(20, 48), (25, 45), (27, 42)])], 1.1)
        cuts(p, [X([(-7, 30), (0, 28), (8, 30)]), X([(-5, 27.4), (1, 25.6), (7, 27.4)])], 1.3)
        cuts(p, [X([(x, 1), (x + r.uniform(-1, 1), 9), (x + r.uniform(-2, 2), r.uniform(13, 20))]) for x in (-19, -14, -8, 3, 9, 15, 19)], 1., r=r); cuts(p, [X([(-2, 0), (-1, 10), (-1, 22)])], 1.6)
    save(rim(p.image(), 1.6), 'john_shoes.webp', 90)
def john_coat():
    p = Pen(300, 560, 7, ss=3); r = p.r; geo(p, Point(150, 13).buffer(7)); cut(p, [(147, 12), (150, 8.5), (153, 11)], 1.6)    # peg, then the loop
    p.line([(141, 40), (143, 22), (150, 14), (157, 22), (159, 40)], 2.6, wob=.2)
    body = poly(spline([(150, 34), (178, 40), (206, 62), (228, 96), (236, 150), (234, 220), (240, 330), (252, 440), (258, 524), (236, 536), (206, 531), (180, 540), (152, 534), (124, 541), (96, 533), (66, 538), (42, 526), (50, 440), (62, 330), (66, 220), (64, 150), (72, 96), (94, 62), (122, 40)], 10, True))
    def sleeve(m):
        X = lambda L: [(150 + m*x, y) for x, y in L]
        return poly(spline(X([(50, 58), (74, 76), (96, 120), (108, 190), (112, 270), (108, 338), (104, 372), (80, 378), (64, 370), (66, 330), (66, 260), (58, 180), (48, 110)]), 10, True)), X
    geo(p, body); clip(p, body.buffer(-3))
    for i in range(46):                                                                               # the weight of it: folds dropping from the peg
        x = 48 + 206*(i + r.uniform(.1, .9))/46; tx = 150 + (x - 150)*.62; a = np.array(spline([(150 + (x - 150)*.3, 60), (tx, 170), (150 + (x-150)*.84, 330), (x + r.uniform(-3, 3), 532)], 20)); u0 = r.uniform(.02, .7); u1 = u0 + r.uniform(.12, .42)
        if 134 < tx < 166 and u0 < .3: continue
        cut(p, a[int(u0*60):max(int(u1*60), int(u0*60) + 5):4], r.uniform(.8, 2.1))
    for x in (86, 112, 196, 222): cuts(p, [[(150 + (x-150)*.7, 300), (x, 400), (x + (x-150)*.12, 536)]], 6.5, INK); cuts(p, [[(153 + (x-150)*.7, 320), (x + 4, 420), (x + 5 + (x-150)*.12, 530)]], 2.4)
    p.c.restore()
    geo(p, poly([(136, 60), (150, 52), (164, 60), (157, 118), (150, 176), (144, 118)]))               # the empty neck: only lining
    cuts(p, [[(141 + 3*k, 66 + 3*abs(k - 3)), (144 + 2*k, 96), (146 + 1.3*k, 128)] for k in range(7)], .8, GRAPH)
    for m, L in ((1, 1), (-1, 1)):                                                                    # collar and lapels
        X = lambda Q: [(150 + m*x, y) for x, y in Q]
        lap = poly(X([(3, 40), (20, 36), (38, 52), (56, 84), (42, 92), (54, 112), (28, 150), (1, 196), (3, 160), (13, 110), (14, 72)])); geo(p, lap.buffer(1.8), PAPER); geo(p, lap)
        cuts(p, [X([(24, 48), (40, 70), (42, 90)]), X([(18, 60), (30, 78), (40, 91)])], 1.5); cuts(p, [X([(46 - 6*k, 100 + 8*k), (36 - 5*k, 118 + 10*k), (22 - 3*k, 142 + 9*k)]) for k in range(4)], 1.2, r=r)
    cuts(p, [[(151, 196), (153, 300), (150, 420), (154, 532)]], 2.6)                                  # front edge
    for y in (212, 262, 312): geo(p, Point(166, y).buffer(7.4), PAPER); geo(p, Point(166.6, y + .6).buffer(5.7)); cuts(p, [[(163.5, y - 2), (166, y - 3.6), (169, y - 2.4)]], 1.3)
    for m in (1, -1):
        X = lambda L: [(150 + m*x, y) for x, y in L]; fl = poly(X([(30, 336), (62, 342), (62, 360), (30, 354)])); geo(p, fl.buffer(1.4), PAPER); geo(p, fl)
    for m in (-1, 1):
        g, X = sleeve(m); geo(p, g.buffer(2), PAPER); geo(p, g); clip(p, g.buffer(-3))
        for i in range(20):
            u = r.uniform(0, 1); y = r.uniform(80, 330); L = r.uniform(24, 60); f = lambda y: 53 + 12*min((y - 60)/120, 1) + u*(20 + 22*min((y - 60)/160, 1)); cut(p, X([(f(y), y), (f(y + L/2) + 2, y + L/2), (f(y + L), y + L)]), r.uniform(.8, 2))
        cuts(p, [X([(66, 196), (84, 212), (110, 206)]), X([(66, 222), (82, 234), (100, 230)]), X([(108, 240), (90, 254), (72, 250)]), X([(70, 176), (84, 188), (98, 186)])], 2.2, r=r)
        cuts(p, [X([(62, 348), (84, 355), (110, 349)])], 1.6); p.c.restore()
        geo(p, poly(spline(X([(66, 372), (82, 376), (102, 371), (84, 369)]), 6, True)), GRAPH)          # nobody's wrist in it
        for y in (330, 340): geo(p, Point(150 + m*74, y).buffer(2.4), PAPER)
    a = np.asarray(p.image()).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; yy, xx = np.mgrid[:560, :300].astype(np.float32)   # let it hang a little crooked
    a = cv2.remap(a, xx - 7*np.sin(np.clip(yy - 40, 0, 999)/520*2.6), yy + (xx - 150)*.035*np.clip(yy/200, 0, 1), cv2.INTER_CUBIC); al = np.clip(a[..., 3:], 0, 255)
    im = Image.fromarray(np.concatenate([np.where(al > 0, a[..., :3]*255/np.maximum(al, 1), 0).clip(0, 255), al], -1).astype(np.uint8), 'RGBA'); save(rim(im, 2.4), 'john_coat.webp', 88)
def john_shadow():
    W, H = 620, 960; a = np.asarray(Image.open(OC + '262078.png').convert('RGBA')); m = np.pad((a[..., 3] > 128).astype(np.uint8), 8)
    f = np.pad(m, 2); cv2.floodFill(f, None, (0, 0), 1); m = m | (1 - f[2:-2, 2:-2])                  # the engraving filled in: a shadow has no whites
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); head = np.zeros_like(m); cv2.ellipse(head, (163, 54), (32, 46), 0, 0, 360, 1, -1); cv2.fillPoly(head, [np.array([(143, 80), (183, 80), (188, 126), (134, 126)])], 1)
    m[:108] = head[:108]; m = m | head; m[560:] = 0                                                   # 1890s haircut; trousers and shoes drawn, the engraved ground dropped
    m[352:402, :58] = 0
    for x, y in ((133, 62), (193, 60)): cv2.ellipse(m, (x, y), (3, 9), 0, 0, 360, 1, -1)
    for L in ([(93, 540), (160, 540), (155, 640), (144, 768), (142, 790), (120, 796), (84, 797), (66, 792), (74, 782), (98, 770), (99, 660)], [(160, 540), (216, 540), (214, 650), (212, 768), (236, 781), (246, 790), (228, 797), (192, 797), (174, 792), (173, 768), (167, 640)]): cv2.fillPoly(m, [spline(L, 8, True).round().astype(np.int32)], 1)
    sx, sy = 1.45, 1.165; M = [[sx, -.03, 310 - sx*140 + 12], [0, sy, 8]]; g = cv2.GaussianBlur(warp(m.astype(float), M, (W, H), 2), (0, 0), 4) > .5
    d = np.where(g, -cv2.distanceTransform(g.astype(np.uint8), 2, 5), cv2.distanceTransform((~g).astype(np.uint8), 2, 5)) / 2
    p = Pen(W, H, 8, ss=2); r = p.r; box_ = [(0, 0), (W, 0), (W, H), (0, H)]; p.hatch(box_, 52, 6.2, 2.7, a=1, skip=.02, wob=.5); h1 = np.asarray(p.image().resize((W*2, H*2), 3))[..., 3] / 255.
    p = Pen(W, H, 9, ss=2); p.hatch(box_, 18, 7.5, 1.9, a=1, skip=.05, wob=.5); h2 = np.asarray(p.image().resize((W*2, H*2), 3))[..., 3] / 255.
    n = cv2.resize(r.random((70, 46)).astype(np.float32), (W*2, H*2), interpolation=cv2.INTER_CUBIC)   # the pen does not stop at the same place each time
    k = lambda e: np.clip((e - d) * 1.5, 0, 1); al = np.maximum.reduce([k(-9 + 5*n), h1 * k(3 + 13*n), h2 * k(-3 + 6*n)])
    save(premul_resize(layer(al, INK), (W, H)), 'john_shadow.webp', 85)
def woman_hand():
    W, H = 260, 300; a = np.asarray(Image.open(OC + '319422.png').convert('RGBA'))[..., 3] > 100; m = cv2.morphologyEx(np.pad(a.astype(np.uint8), ((0, 60), (0, 60)), 'edge'), cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (25, 25)))
    cs = max(cv2.findContours(m, 0, 1)[0], key=len)[:, 0].astype(float)[::6]; g = cv2.GaussianBlur(np.pad(cs, ((9, 9), (0, 0)), 'wrap'), (1, 0), 0, sigmaY=1.5)[9:-9] if len(cs) else cs
    th, k = math.radians(9), .305; c, s_ = k*math.cos(th), k*math.sin(th); T = lambda q: [(c*x - s_*y + 62, s_*x + c*y + 4) for x, y in q]
    p = Pen(W, H, 11, ss=4); r = p.r; hand = poly(T(g)).buffer(-1.1).intersection(box(0, 0, W, 262)); geo(p, hand.buffer(1.9)); geo(p, hand, PAPER); clip(p, hand)
    I = lambda L, w=1.: cuts(p, [T(q) for q in L], w, INK, r)
    for (tx, ty), (bx, by) in (((150, 88), (246, 325)), ((276, 9), (343, 308)), ((422, 35), (431, 308)), ((563, 144), (498, 352))):   # nails, joints, a shaded side to each finger
        t, b = np.array([tx, ty], float), np.array([bx, by], float); u = (b - t) / np.hypot(*(b - t)); v = np.array([-u[1], u[0]]); L = np.hypot(*(b - t))
        I([[t + u*46 + v*11, t + u*20 + v*10, t + u*13, t + u*20 - v*10, t + u*46 - v*11], [t + u*46 + v*11, t + u*51, t + u*46 - v*11]], 1.)
        for z in (.40, .69): I([[t + u*(L*z + o) + v*(14 - abs(o)*.3), t + u*(L*z + o*1.5 + 4), t + u*(L*z + o) - v*(12 - abs(o)*.3)] for o in (-10, 0, 9)], .8)
        I([[t + u*(L*z) - v*31, t + u*(L*z + 7) - v*19] for z in np.arange(.2, 1.12, .042)], .8)
        w = np.array([470, 720.]); I([[b + u*22, b*.62 + w*.38 + v*3, b*.36 + w*.64]], 1.15); I([[b + v*22 + u*6, b + u*20 + v*8, b + u*16 - v*14]], 1.)
    t = np.array([18, 422.]); I([[(62, 424), (34, 412), (22, 424), (32, 440), (58, 446)], [(120, 470), (128, 484), (122, 498)], [(132, 474), (141, 490), (134, 506)]], 1.)
    I([[(214 + 9*i, 560 + 13*i), (236 + 9*i, 566 + 10*i), (258 + 10*i, 556 + 9*i)] for i in range(17)], .85); I([[(560 - 3*i, 400 + 16*i), (540 - 2*i, 412 + 16*i), (524 - i, 420 + 15*i)] for i in range(15)], .85); I([[(360, 690), (420, 712), (500, 704)], [(372, 706), (430, 726), (490, 720)]], 1.)
    p.c.restore(); wx = T([(484, 800)])[0][0]
    cuff = poly(spline([(wx - 45, 250), (wx, 257), (wx + 45, 248), (wx + 49, 270), (wx, 279), (wx - 49, 272)], 8, True))
    for i in range(44):
        x = wx - 43 + 86*i/43; y1 = 284 + 13*r.random() + 2*math.cos((x - wx)/28); cut(p, [(x, 268), (wx + (x - wx)*1.05, 279), (wx + (x - wx)*1.1, y1)], r.uniform(2, 3.4), INK)
    geo(p, cuff.buffer(1)); geo(p, cuff.buffer(-1), PAPER); cuts(p, [[(wx - 44, 268), (wx, 274.5), (wx + 44, 265.5)]], .8, INK)
    geo(p, Point(wx + 26, 264).buffer(2.2))
    save(rim(p.image(), 2), 'woman_hand.webp', 90)
def boots(p, cx, y, k, spread):
    """A pair of women's laced boots, toes to us; y is the floor."""
    for m in (-1, 1):
        X = lambda L: [(cx + m*spread + m*x*k, y + v*k) for x, v in L]
        g = poly(spline(X([(-15, -40), (13, -40), (15, -26), (21, -14), (22, -5), (14, 0), (-6, 0), (-14, -4), (-16, -16), (-14, -28)]), 8, True)); geo(p, g.buffer(1.3), PAPER); geo(p, g)
        cuts(p, [X([(-11, -13), (2, -17), (17, -12)]), X([(-13, -4.5), (2, -2.6), (20, -4.6)])], 1.1*k); cuts(p, [X([(10, -9), (13, -11), (14, -14)])], 2*k); cuts(p, [X([(-5, -22 - 5*i), (0, -20.5 - 5*i), (6, -22 - 5*i)]) for i in range(4)], .9*k)
def jennie_hem():
    p = Pen(260, 70, 12, ss=4); r = p.r; boots(p, 126, 69, .95, 26)
    x = np.linspace(4, 256, 80); hem = 60.5 + .5*np.sin(x*.07) + .4*np.sin(x*.19 + 1); sk = poly(np.vstack([np.c_[x, hem], [(250, -2), (10, -2)]])); geo(p, sk); clip(p, sk.buffer(-1.6))
    cuts(p, [[(x, r.uniform(-4, 14)), (x + (x-130)*.03, 32), (x + (x-130)*.06, r.uniform(44, 58))] for x in np.arange(10, 252, 6.)], 1.3, r=r); p.c.restore()
    cuts(p, [np.c_[x, hem - 1.7][::6]], 1.)
    ah = 56.6 + .5*np.sin(x*.085 + 1.2); ap = poly([(a, b) for a, b in zip(x, ah) if 42 < a < 214] + [(208, -2), (48, -2)]); geo(p, ap.buffer(1.7)); geo(p, ap, PAPER); clip(p, ap)
    cuts(p, [np.c_[x, ah - 6][::6], np.c_[x, ah - 7.8][::6]], .9, INK)
    for q in (62, 88, 118, 146, 176, 198):
        cuts(p, [[(q, -2), (q + 2, 20), (q + 4, 46)]], 1.7, INK); cuts(p, [[(q + 3 + 2.6*i, r.uniform(-3, 6)), (q + 4 + 2.6*i, 18), (q + 5 + 2.6*i, r.uniform(24, 44))] for i in range(5)], .85, INK, r)
    p.c.restore(); save(rim(p.image(), 1.6), 'jennie_hem.webp', 90)
def jennie_door():
    W, H = 240, 600; p = Pen(W, H, 13, ss=3); r = p.r; boots(p, 196, 597, 1.05, 34)
    p.c.save(); p.c.translate(38, 0); W = 206
    # she is cut off on the right by the door, and at the collar
    sk = poly([*spline([(172, 236), (140, 268), (112, 340), (84, 440), (52, 540), (36, 578)], 12), *spline([(36, 578), (80, 586), (120, 579), (160, 587), (205, 580), (W + 4, 585)], 8), (W + 4, 236)])
    bod = poly(spline([(188, 66), (168, 76), (150, 96), (152, 150), (166, 200), (172, 240), (W + 40, 246), (W + 40, 60)], 10, True)); geo(p, sk); geo(p, bod); clip(p, sk.buffer(-3))
    for i in range(34):
        u = r.uniform(0, .75); a = np.array(spline([(174 + 60*u, 240), (142 + 100*u, 300), (92 + 150*u, 440), (44 + 200*u, 578)], 16)); q = r.uniform(.05, .75); z = min(q + r.uniform(.12, .4), .97); cut(p, a[int(q*48):int(z*48) + 4:4], r.uniform(.9, 2.3))
    p.c.restore(); cuts(p, [[(40, 569), (80, 577), (120, 570), (160, 578), (205, 571), (W, 575)]], 1.3)
    ap = poly([*spline([(184, 238), (164, 280), (144, 360), (128, 450), (116, 520)], 12), *spline([(116, 520), (150, 527), (186, 519), (W + 4, 525)], 8), (W + 4, 238)]); bib = poly([(196, 240), (188, 170), (180, 118), (206, 112), (W + 4, 112), (W + 4, 240)])
    for g in (ap, bib): geo(p, g.buffer(2.2)); geo(p, g, PAPER)
    clip(p, ap)
    for i, u in enumerate((.1, .3, .47, .66, .86)):                                                   # apron: gathers from the band, shaded on one side of each fold
        a = np.array(spline([(186 + 56*u, 242), (168 + 76*u, 320), (142 + 104*u, 430), (118 + 128*u, 524)], 16)); cut(p, a[2:40 + 2*i:4], 2.4, INK)
        for j in range(1, 6): z = r.integers(2, 9 + 2*j); cut(p, a[z:z + r.integers(22, 40 - 3*j + 8*(i % 2)):4] + [3.1*j, .8*j], 1.15 - .1*j, INK)
    cuts(p, [[(112, 507), (150, 514), (186, 506), (W, 512)], [(113, 503), (150, 510), (186, 502), (W, 508)]], 1.1, INK); p.c.restore()
    clip(p, bib); cuts(p, [[(200 + 7*i, 236), (198 + 8*i, 210), (197 + 8*i, r.uniform(150, 190))] for i in range(6)], 1.2, INK, r); cuts(p, [[(184, 122), (208, 117), (W, 117)], [(185, 127), (208, 122), (W, 122)]], 1.1, INK); p.c.restore()
    band = poly([(176, 232), (W + 4, 230), (W + 4, 246), (178, 248)]); geo(p, band.buffer(1.8)); geo(p, band, PAPER); cuts(p, [[(180, 236), (210, 234.5), (W, 234.5)], [(181, 244), (210, 242.5), (W, 242)]], .9, INK)
    strap = poly(spline([(182, 120), (180, 92), (190, 64), (206, 62), (200, 92), (206, 116)], 8, True)); geo(p, strap.buffer(1.8)); geo(p, strap, PAPER); cuts(p, [[(186, 112), (185, 92), (194, 68)], [(202, 110), (196, 92), (202, 68)]], .9, INK)
    col = poly([(204, 66), (208, 30), (W + 4, 26), (W + 4, 70)]); geo(p, col); cuts(p, [[(210, 36), (225, 34), (W, 33)], [(208, 58), (224, 59), (W, 58)]], 1.3)
    p.c.restore(); W = 240
    # sleeve: full to the elbow, tight below, the hand laid round the edge of the door
    puff = poly(ribbon(spline([(202, 64), (172, 104), (142, 168), (132, 232)], 20), 0, prof=lambda u: np.interp(u, *(PUFF[0], PUFF[1]*1.25 + 2)))); fore = poly(ribbon(spline([(132, 226), (134, 252), (150, 272), (176, 283)], 12), 0, prof=lambda u: np.interp(u, [0, .3, 1], [15, 15, 9.5])))
    arm_ = unary_union([puff, fore]).buffer(4).buffer(-4); geo(p, arm_.buffer(2.2), PAPER); geo(p, arm_); clip(p, arm_.buffer(-2.5))
    cuts(p, [[(182 + 6*i, 74 + 3*abs(i - 2)), (150 + 10*i, 118), (131 + 7*i, 185), (127 + 3*i, r.uniform(200, 226))] for i in range(6)], 2, r=r); cuts(p, [[(168 + 7*i, 88), (150 + 9*i, 124), (137 + 8*i, 160)] for i in range(5)], 1.1, r=r); cuts(p, [[(130, 246), (142, 263), (166, 275)], [(122, 236), (132, 244), (144, 244)], [(125, 251), (137, 257), (148, 255)]], 1.4); p.c.restore()
    ink, ins = lineart('201556.png'); y, x = np.mgrid[:ink.shape[0], :ink.shape[1]]                    # her hand: CC0 engraving, lace and ring taken off
    glint = ((x - 436)**2 + (y - 42)**2 < 46**2) & (ins > .5) & (cv2.erode(ins.astype(np.uint8), np.ones((15, 15))) > 0); ink = np.where(glint, 0, ink); keep = x > 262 + (y - 80)*.25
    th, k = math.radians(9), .235; c, s_ = k*math.cos(th), k*math.sin(th); M = [[c, -s_, 123], [s_, c, 254]]
    im = p.image(); b = premul_resize(over((W*4, H*4), layer(warp(ins*keep, M, (W, H), 4), PAPER), layer(warp(np.clip(ink*1.25, 0, 1)*keep, M, (W, H), 4), INK)), (W, H)); im.alpha_composite(rim(b, 1.4, INK))
    q = Pen(W, H, 14, ss=3); cf = poly([(167, 270), (183, 273), (179, 297), (163, 293)]); geo(q, cf.buffer(1.8)); geo(q, cf, PAPER); cuts(q, [[(178, 274), (176, 285), (174, 294)]], .9, INK); im.alpha_composite(q.image())
    save(rim(im, 2.2), 'jennie_door.webp', 88)
def key():
    W, H = 60, 140; ink, ins = lineart('1734.png', 40, 215); k = .164; M = [[0, -k, 30 + k*146], [k, 0, 4]]                      # turned to hang by its bow... then flipped so the bow is up
    M = [[0, k, 30 - k*160], [-k, 0, 136]]; A, B = warp(ink, M, (W, H), 4), warp(ins, M, (W, H), 4); hi = np.clip(B - A, 0, 1)
    # ins also fills the holes of the bow: open them again
    m = (ink > .4).astype(np.uint8); f = np.pad(m, 1); cv2.floodFill(f, None, (0, 0), 2); n, lab, st, _ = cv2.connectedComponentsWithStats((f[1:-1, 1:-1] == 0).astype(np.uint8), connectivity=4)
    big = 1 + int(np.argmax([st[i, 4] if st[i, 0] > 550 else 0 for i in range(1, n)])); hole = warp((lab == big).astype(float), M, (W, H), 4)
    base = np.clip(B - hole, 0, 1); im = over((W*4, H*4), layer(base, GRAPH), layer(np.clip(hi - hole, 0, 1)*.34, PAPER), layer(A*(base > .3), INK)); save(rim(premul_resize(im, (W, H)), 1.3), 'key.webp', 92)

SLOTS = {'creep': (creep, 5760, 300), 'john_shoes': (john_shoes, 220, 60), 'john_hand': (john_hand, 520, 320), 'john_coat': (john_coat, 300, 560), 'john_shadow': (john_shadow, 620, 960),
         'jennie_hem': (jennie_hem, 260, 70), 'jennie_door': (jennie_door, 240, 600), 'woman_hand': (woman_hand, 260, 300), 'key': (key, 60, 140)}
if __name__ == '__main__':
    for n in sys.argv[1:] or SLOTS:
        SLOTS[n][0](); im = Image.open(OUT + n + '.webp'); assert im.size == SLOTS[n][1:] and im.mode == 'RGBA', (n, im.size, im.mode)
