"""Turns the student's Calligraphr export into the four fonts the game uses.
python3 tools/make_font.py [fonts/Hironfont-Regular.ttf]
The strokes are the student's own. This removes the template's printed box lines (they made some letters three times too wide),
stands the letters on one line, spaces each pair by its shape, and makes bold, italic and two slightly different copies of every letter."""
import sys, math, itertools, numpy as np
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity as af
SRC = sys.argv[1] if len(sys.argv) > 1 else 'fonts/Hironfont-Regular.ttf'
XH = 745; SX, SY = .465, .50        # drawn height of a small letter; then to game size (same line height as before)
PEN = 10                             # added to each side of the stroke: at this size the pen line would be under a pixel and a half
GAP, NEAR, FAR = 62, 26, 135        # wanted mean white between letters, closest approach, and how deep a hollow counts
SPACE = 235
def contours(gs, g):
    pen = DecomposingRecordingPen(gs); gs[g].draw(pen); out = []; cur = []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            if a[-1] is None: a = (*a[:-1], ((a[0][0] + a[-2][0]) / 2, (a[0][1] + a[-2][1]) / 2)); cur = [a[-1]]     # a loop with no starting point
            off = list(a[:-1]); p0 = cur[-1]
            for i, c in enumerate(off):
                e = a[-1] if i == len(off) - 1 else ((c[0] + off[i + 1][0]) / 2, (c[1] + off[i + 1][1]) / 2)
                cur += [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]) for t in (.25, .5, .75, 1)]; p0 = e
        elif op == 'closePath' and len(cur) > 2: out.append(cur)
    return out
def scrap(p): x0, y0, x1, y1 = p.bounds; return y1 < -600 or x1 - x0 < 20     # the template's box: bottom line, side line
def area(c): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2
def load():
    f = TTFont(SRC); gs = f.getGlyphSet(); G = {}; dropped = 0
    for code, g in f.getBestCmap().items():
        ink, holes = [], []
        for c in contours(gs, g):
            p = Polygon(c).buffer(0)
            if scrap(p): dropped += 1; continue
            if area(c) < 0: ink.append(p)
            elif p.area > 4000: holes.append(p)
        if ink: G[chr(code)] = unary_union(ink).difference(unary_union(holes)) if holes else unary_union(ink)
    print(len(G), 'letters,', dropped, 'template scraps removed'); return G
def settle(G): # one baseline and near enough one height; the hand's own unevenness is kept in part
    out = {}
    for ch, p in G.items():
        x0, y0, x1, y1 = p.bounds; h = y1 - y0; k = 1
        if ch == 'r': p = max(polys(p.difference(box(x0 + .5 * (x1 - x0), y0 - 9, x1 + 9, y0 + .70 * h))), key=lambda q: q.area)     # its hook came down so far that it read as an n
        if ch in 'acemnorsuvwxz': k = 1 + .65 * (XH / h - 1); dy = -y0 * k * .92
        elif ch in 'gyqp': k = {'p': 1}.get(ch, .96); dy = XH - y1 * k
        elif ch == 'j': dy = 1075 - y1
        elif ch in 'JQ': dy = 1010 - y1
        elif ch == ',': dy = 95 - y1
        elif ch == ';': dy = 660 - y1
        elif ch == '-': dy = 380 - (y0 + y1) / 2
        elif ch in '+': dy = 400 - (y0 + y1) / 2
        elif ch in '\'"': dy = 1060 - y1
        elif ch.isupper(): k = 1 + .5 * (1060 / h - 1); dy = -y0 * k * .95
        else: dy = -y0 * .95
        out[ch] = af.translate(af.scale(p, k, k, origin=(0, 0)), 0, dy)
    def at(p, x, y): b = p.bounds; return af.translate(p, x - b[0], y - b[3])
    c = at(out[','], 0, 1070); o = at(af.rotate(out[','], 180), 0, 1070); w = c.bounds[2] + 75                 # real quotation marks from the hand's own comma
    out['’'] = out["'"] = c; out['‘'] = o; out['”'] = unary_union([c, at(c, w, 1060)]); out['“'] = unary_union([o, at(o, w, 1078)]); out['‚'] = out[',']; out['„'] = unary_union([out[','], at(out[','], w, 95)])
    d = out['-']; out['–'] = af.scale(d, 1.35, 1); out['—'] = af.scale(d, 2, 1); dot = at(out['.'], 0, out['.'].bounds[3]); out['…'] = unary_union([af.translate(dot, i * 300, (0, 8, -5)[i]) for i in range(3)]); return out
def bend(p, n): # a second and third try at the same letter
    if not n: return p
    s = 1 if n == 1 else -1; f = lambda x, y: (x + s * 6 * np.sin(y / 95 + n) + s * .018 * (y - 180), y + s * 5 * np.sin(x / 80 + 2 * n) + s * .012 * (x - 170))
    from shapely import transform
    return transform(p, lambda a: np.column_stack(f(a[:, 0], a[:, 1])))
def polys(p): return [q for q in (p.geoms if isinstance(p, MultiPolygon) else [p]) if q.area > 60]
def draw(p): # the outline points steer smooth curves, which also takes the scan's jags away
    pen = TTGlyphPen(None)
    def ring(r, cw):
        c = [(round(x), round(y)) for x, y in r.coords[:-1]]; c = [a for a, b in zip(c, c[1:] + c[:1]) if a != b]
        if (area(c) < 0) != cw: c.reverse()
        pen.qCurveTo(*c, None); pen.closePath()
    for q in polys(p): q = q.segmentize(26); ring(q.exterior, True); [ring(h, False) for h in q.interiors if Polygon(h).area > 40]
    return pen.glyph()
Y = np.arange(-240, 520, 20)
def sides(p): # how far in the ink begins at each height, from the left and from the right
    x0, _, x1, _ = p.bounds; L, R = np.full(len(Y), 9e3), np.full(len(Y), 9e3)
    for i, y in enumerate(Y):
        s = p.intersection(box(x0 - 1, y, x1 + 1, y + 20))
        if not s.is_empty: L[i], R[i] = s.bounds[0] - x0, x1 - s.bounds[2]
    return L, R
def near(a): return np.minimum.reduce([a, np.r_[a[1:], 9e3] + 8, np.r_[9e3, a[:-1]] + 8])                      # ink also keeps its distance from ink just above and below
def shift(R, L): # white to add between two boxes so that the pair looks evenly spaced
    d = near(R) + near(L); z = (Y >= 0) & (Y < 360) if (np.minimum(R, L)[(Y >= 0) & (Y < 360)] < 9e3).any() else Y > -999
    lo, hi = -160., 200.
    for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if np.clip(d[z] + m, 0, FAR).mean() < GAP + 18 else (lo, m)
    return max(lo, NEAR - d.min())
MARKS = set('.,:;!?’‘“”"\'‚„…-–—')
def white(S, a, b): # small marks have hollows all round them, so they get a plain gap instead
    if a in MARKS or b in MARKS: return min(70, max(shift(S[a][1], S[b][0]), 2 if (a in '’‘“”' or b in '’‘“”') else 24))
    return shift(S[a][1], S[b][0])
def build(G, out, bold, slant):
    ps = {}; names = {}; pen = PEN + (15 if bold else 0)
    for ch, p in G.items():
        q = af.scale(p, SX, SY, origin=(0, 0)).buffer(3).buffer(-3).buffer(pen).simplify(1.1); names[ch] = f'u{ord(ch):04X}'; ps[ch] = af.translate(q, -q.bounds[0], 0)
    S = {c: sides(p) for c, p in ps.items()}; oo = white(S, 'o', 'o'); rsb = {c: max(oo / 2 + 8, white(S, c, 'o')) for c in ps}; lsb = {c: max(oo / 2 + 8, white(S, 'o', c)) for c in ps}; m = {}; gl = {}; adv = {}
    for c, p in ps.items():
        l = round(lsb[c] - oo / 2); w = round(l + p.bounds[2] + rsb[c] - oo / 2); adv[c] = w
        for n in range(3):
            q = af.translate(bend(p, n), l, 0); q = af.affine_transform(q, [1, slant, 0, 1, -slant * 180, 0]) if slant else q; g = names[c] + ('', '.b', '.c')[n]; gl[g] = draw(q); m[g] = w
    order = ['.notdef', 'space'] + list(gl); empty = TTGlyphPen(None).glyph(); gl.update({'.notdef': empty, 'space': empty}); m.update({'.notdef': 300, 'space': SPACE}); cmap = {ord(c): g for c, g in names.items()} | {32: 'space', 160: 'space'}
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); lsbs = {g: getattr(gl[g], 'xMin', 0) for g in order}; fb.setupHorizontalMetrics({g: (max(m[g], 0), lsbs[g]) for g in order}); fb.setupHorizontalHeader(ascent=960, descent=-300)
    style = {(0, 0): 'Regular', (1, 0): 'Bold', (0, 1): 'Italic', (1, 1): 'Bold Italic'}[bool(bold), bool(slant)]; fb.setupNameTable(dict(familyName='Hironfont', styleName=style, uniqueFontIdentifier='Hironfont ' + style, fullName='Hironfont ' + style, psName='Hironfont-' + style.replace(' ', ''), version='Version 2.0'))
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-300, usWinAscent=960, usWinDescent=300, usWeightClass=700 if bold else 400, fsSelection=(32 if bold else 0) | (1 if slant else 0) or 64); fb.setupPost(italicAngle=-math.degrees(math.atan(slant))); fb.font['head'].macStyle = bool(bold) | bool(slant) << 1
    cl = lambda c: f'[{names[c]} {names[c]}.b {names[c]}.c]'; K = [(a, b, round(white(S, a, b) - rsb[a] - lsb[b] + oo)) for a, b in itertools.product(ps, ps)]
    base = ' '.join(names.values()); sets = [' '.join(n + s for n in names.values()) for s in ('', '.b', '.c')]
    fea = f'@A=[{sets[0]}];@B=[{sets[1]}];@C=[{sets[2]}];lookup b {{sub @A by @B;}} b;lookup c {{sub @A by @C;}} c;feature calt {{sub @A @A\' lookup b;sub @B @A\' lookup c;}} calt;feature kern {{' + ''.join(f'pos {cl(a)} {cl(b)} {k};' for a, b, k in K if abs(k) > 2) + '} kern;'
    addOpenTypeFeaturesFromString(fb.font, fea); fb.font.flavor = 'woff2'; fb.save(out); return adv, K
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    G = settle(load()); jobs = [('hand', 0, 0), ('hand_bold', 1, 0), ('hand_italic', 0, .19), ('hand_bolditalic', 1, .19)]
    A = []
    with ProcessPoolExecutor(4) as ex:
        for (n, *_), r in zip(jobs, [ex.submit(build, G, f'site/assets/fonts/{n}.woff2', b, s) for n, b, s in jobs]): adv, K = r.result(); A.append(adv); print(n, 'done;', sum(abs(k) > 2 for *_, k in K), 'pairs adjusted')
    adv = A[0]; need = set("abcdefghijklmnopqrstuvwxyABDEFHIJMNOPRSTUWY.,’“”?!-"); assert need <= set(adv), need - set(adv); assert all(25 < adv[c] < 720 for c in need), {c: adv[c] for c in need if not 25 < adv[c] < 720}
