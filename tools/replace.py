"""Put your own drawing into the game.
  python3 tools/replace.py my_scan.jpg john_hand           ink on white paper -> cut out, resized, saved in place of the stand-in
  python3 tools/replace.py my_scan.jpg john_hand --lines   keep only the lines (the inside of the shape stays see-through)
  python3 tools/replace.py my_painting.jpg wp_base_a --whole    a picture that fills the whole frame, colours kept
  python3 tools/replace.py photo.jpg bed                   names on the pale tracing pages (bed, washstand, room, wp_fig_*, creep_1, creep_2) are put in exactly the right place
  python3 tools/replace.py --sheet photo.jpg 2             a photo of one of the five easy sheets (planning/draw_simple.pdf): every box on it goes to its own place
  python3 tools/replace.py --sheet photo.jpg 3 --turn 90 --as woman_hand --spin -90    the photo lies on its side; the page holds another picture; that picture must be turned
  python3 tools/replace.py --undo john_hand                bring the stand-in back
A phone photo is fine: uneven light is evened out. The stand-in is kept in assets_src/standins/."""
import sys, os, shutil, json, numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
import cv2
IMG, OLD = 'site/assets/img/', 'assets_src/standins/'; INK, PAPER = (30, 26, 21), (232, 223, 200)
def cut(path, size, solid=True):
    g = np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('L'), float); k = max(1, max(g.shape) // 2400); g = g[::k, ::k] if k > 1 else g
    bg = nd.gaussian_filter(nd.maximum_filter(g, 25), 40); v = g / np.maximum(bg, 1)               # flatten the light
    ink = np.clip((.80 - v) / .38, 0, 1); core = ink > .5; lab, n = nd.label(nd.binary_dilation(core, iterations=3)); keep = np.zeros_like(core)
    for i, a in enumerate(nd.sum(core, lab, range(1, n + 1)) if n else []): keep |= (lab == i + 1) if a > core.size * 2e-5 else False   # drop dust
    if not keep.any(): raise SystemExit('No drawing found on that page. Is it dark ink on light paper?')
    ink = ink * keep; body = nd.binary_fill_holes(core & keep) if solid else np.zeros_like(core); soft = nd.gaussian_filter(body.astype(float), .8)
    a = np.maximum(ink, soft); rgb = np.stack([PAPER[c] * (1 - ink) + INK[c] * ink for c in range(3)], -1); im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
    y, x = np.where(keep); im = im.crop((x.min(), y.min(), x.max() + 1, y.max() + 1)); im = ImageOps.contain(im, size, Image.LANCZOS)
    o = Image.new('RGBA', size, (0, 0, 0, 0)); o.paste(im, ((size[0] - im.width) // 2, size[1] - im.height)); return o     # stands on the bottom edge
def squares(v): # the four black corner squares of a tracing page, in reading order
    lab, n = nd.label(v < .55); H, W = v.shape; C = []
    for i, sl in enumerate(nd.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if max(H, W) * .008 < min(h, w) and max(h, w) < max(H, W) * .05 and .6 < h / w < 1.65 and (lab[sl] == i + 1).mean() > .72: C.append(((sl[1].start + sl[1].stop) / 2, (sl[0].start + sl[0].stop) / 2, h * w))
    best = None
    from itertools import combinations
    C = sorted(C, key=lambda c: -c[2])[:14]
    for q in combinations(C, 4): # of all sets of four of like size, the widest upright rectangle
        if min(c[2] for c in q) < .45 * max(c[2] for c in q): continue
        t = sorted(q, key=lambda c: c[1]); P = np.float32([c[:2] for c in sorted(t[:2]) + sorted(t[2:])]); a, b, c_, d = P; top, bot, le, ri = np.hypot(*(b - a)), np.hypot(*(d - c_)), np.hypot(*(c_ - a)), np.hypot(*(d - b))
        if min(top, bot) < .75 * max(top, bot) or min(le, ri) < .75 * max(le, ri): continue
        area = top * le
        if best is None or area > best[0]: best = (area, P)
    if best is None: raise SystemExit('I cannot find the four black squares. Keep all four in the photo, upright and without shadow.')
    return best[1]
def over(path, name, T, keep):
    im = np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('RGB'), np.float32); g = im.max(2); k = max(g.shape) / 2600; g = cv2.resize(g, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) if k > 1 else g   # the pale blue is bright in one channel, black ink in none
    v = g / np.maximum(nd.gaussian_filter(nd.maximum_filter(g, 41), 40), 1); (w, h), o = T['size'], T['o']; to = np.float32([(-o, -o), (w + o, -o), (-o, h + o), (w + o, h + o)]) * 2
    f = cv2.warpPerspective(v, cv2.getPerspectiveTransform(squares(v), to), (w * 2, h * 2), flags=cv2.INTER_AREA, borderValue=1); ink = np.clip((.66 - cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)) / .3, 0, 1)
    old = np.asarray(keep, float); body = old[..., 3] / 255; col = old[..., :3]; C0 = np.array(INK, float)
    if name.startswith('wp_'): base = np.ones_like(col) * (140, 124, 34); C0 = np.array((46, 39, 12.))                             # the woman belongs to the wallpaper
    elif name == 'room': wt = nd.gaussian_filter(body, 9) + 1e-6; base = np.stack([nd.gaussian_filter(col[..., c] * body, 9) / wt for c in range(3)], -1) * .5 + np.array(PAPER) * .5
    else: base = np.ones_like(col) * PAPER
    return Image.fromarray(np.dstack([base * (1 - ink[..., None]) + C0 * ink[..., None], np.maximum(ink, body) * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
def traced(path, name):
    T = json.load(open('planning/trace_pages.json'))[name]; slot = 'creep' if name.startswith('creep') else name; dst = IMG + slot + '.webp'; os.makedirs(OLD, exist_ok=True)
    if not os.path.exists(OLD + slot + '.webp'): shutil.copy(dst, OLD)
    base, cur = (Image.open(p + slot + '.webp').convert('RGBA') for p in (OLD, IMG))
    if slot == 'creep':
        i0 = 0 if name == 'creep_1' else 6; g = Image.new('RGBA', (1440, 600)); at = [(i % 3 * 480, i // 3 * 300) for i in range(6)]; [g.paste(base.crop(((i0 + i) * 480, 0, (i0 + i + 1) * 480, 300)), at[i]) for i in range(6)]
        n = over(path, name, T, g); [cur.paste(n.crop((*at[i], at[i][0] + 480, at[i][1] + 300)), ((i0 + i) * 480, 0)) for i in range(6)]
    else: x0, y0, x1, y1 = T['box']; n = over(path, name, T, base.crop((x0, y0, x1, y1))); cur = Image.new('RGBA', base.size, (0, 0, 0, 0)); cur.paste(n, (x0, y0))
    cur.save(dst, quality=88, method=5); print(f'{name} put in place ({os.path.getsize(dst) // 1024} KB)')
def even(f): # the light is read from the blank paper of the whole sheet, so a big black area is not taken for a shadow
    yy, xx = np.mgrid[0:f.shape[0]:12, 0:f.shape[1]:12]; B = lambda y, x: np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1); z = f[::12, ::12].ravel(); X = B(yy.ravel() / f.shape[0], xx.ravel() / f.shape[1]); ok = z > .75 * np.percentile(z, 90) * .75
    for _ in range(6): c = np.linalg.lstsq(X[ok], z[ok], rcond=None)[0]; ok = z > .93 * (X @ c)
    y, x = np.mgrid[0:f.shape[0], 0:f.shape[1]].astype(np.float32); return f / np.maximum(B(y / f.shape[0], x / f.shape[1]) @ c.astype(np.float32), 1) * 250
GROW = {'woman_hand': (260, 416, 0, 400)}   # her drawn arm is longer than the stand-in's: a taller picture, with the fingertips where they were (width, height, top, drawing height)
def tidy(core, name): # specks away from the drawing go; what lies inside or beside it stays
    lab, n = nd.label(nd.binary_dilation(core, iterations=6)); a = nd.sum(core, lab, range(1, n + 1))
    if name[:3] == 'dot': return lab == 1 + int(np.argmax(a))
    big = np.isin(lab, 1 + np.flatnonzero(a > .25 * a.max())); near = nd.binary_dilation(nd.binary_fill_holes(big), iterations=25); return np.isin(lab, np.unique(lab[near & (lab > 0)]))
def inside(core, gap): # everything the outside cannot reach, even through a small gap in the outline
    pad = np.pad(core, gap + 2); D = nd.distance_transform_edt(~pad) > gap; lab, _ = nd.label(D); out = lab == lab[0, 0]; out = nd.distance_transform_edt(~out) <= gap + 1; return (~out | pad)[gap + 2:-gap - 2, gap + 2:-gap - 2]
def drawn(f, name, mode, spin): # one box of a real sheet -> the picture, as big as the stand-in and in its place
    v = np.rot90(f, spin // 90 % 4) / 250; thin = {'str': 7, 'tic': 7, 'sou': 5}.get(name[:3]); v = nd.minimum_filter(v, thin) if thin else v; ink = np.clip(((.90 if name == 'john_shadow' else .74) - v) / .34, 0, 1)   # thin pen lines are made a little thicker, or they vanish at game size
    if (ink > .5).sum() < 40: return None
    keep = tidy(ink > .5, name) if mode != 'place' or name[:3] == 'dot' else nd.binary_dilation(ink > .3, iterations=2); ink = ink * nd.binary_dilation(keep, iterations=3); core = ink > .3
    body = inside(core, 12 if name in ('john_hand', 'john_shadow') else 4) if mode == 'fill' or name == 'key' else np.zeros_like(core)
    if name == 'key': lab, n = nd.label(body & ~core); sl = nd.find_objects(lab); y0 = np.where(core)[0].min(); H = np.ptp(np.where(core)[0]); hole = [k + 1 for k in range(n) if sl[k][0].stop < y0 + .4 * H and sl[k][0].stop - sl[k][0].start > .1 * H]; body &= ~np.isin(lab, hole)   # one can look through the ring
    if name == 'john_shadow': ink = (.72 + .28 * ink) * body                                       # a shadow: dark all over, with the pencil still in it
    a = np.maximum(ink, nd.gaussian_filter(body.astype(float), 1)); rgb = np.stack([PAPER[c] * (1 - ink) + INK[c] * ink for c in range(3)], -1); im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA'); old = Image.open(OLD + name + '.webp').convert('RGBA'); size = old.size
    if name[:3] == 'dot': y, x = nd.center_of_mass(keep); h = 56; return im.crop((round(x) - h, round(y) - h, round(x) + h, round(y) + h)).resize(size, Image.LANCZOS)
    if mode == 'place': return im.resize(size, Image.LANCZOS)
    x0, y0, x1, y1 = old.getchannel('A').point(lambda q: 255 * (q > 90)).getbbox(); im = im.crop(Image.fromarray((a > .2).astype(np.uint8) * 255).getbbox())
    if name in GROW: W, H, t, h = GROW[name]; im = ImageOps.contain(im, (W, h), Image.LANCZOS); o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.paste(im, ((x0 + x1 - im.width) // 2, t + y0)); return o
    if name[:4] == 'tick': x0, y0, x1, y1 = 7, 6, 57, 56
    if name[:5] == 'sound': x0, y0, x1, y1 = 10, 8, size[0] - 10, size[1] - 8
    if name == 'john_shoes': x0, x1 = 6, size[0] - 6
    im = ImageOps.contain(im, (x1 - x0, y1 - y0), Image.LANCZOS); o = Image.new('RGBA', size, (0, 0, 0, 0)); o.paste(im, (x1 - im.width if name == 'john_hand' else (x0 + x1 - im.width) // 2, y1 - im.height if name in ('john_shoes', 'john_shadow') else (y0 + y1 - im.height) // 2))
    if name[:5] == 'sound': b = Image.new('RGBA', size, PAPER + (0,)); b.putalpha(old.getchannel('A')); b.alpha_composite(o); return b     # the bell sits on its scrap of paper
    return o
def sheet(path, n, turn=0, named=None, spin=0):
    T = json.load(open('planning/simple_sheets.json'))[n]; k = 4; w, h = (v * k for v in T['size']); g = np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('RGB').rotate(turn, expand=True), np.float32).max(2); q = max(1, max(g.shape) / 2600); s = cv2.resize(g, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA)
    v = s / np.maximum(nd.gaussian_filter(nd.maximum_filter(s, 41), 40), 1); f = cv2.warpPerspective(g, cv2.getPerspectiveTransform(squares(v) * q, np.float32([(0, 0), (w, 0), (0, h), (w, h)])), (w, h), flags=cv2.INTER_CUBIC if max(g.shape) < w else cv2.INTER_AREA, borderValue=255); f = even(f); os.makedirs(OLD, exist_ok=True)
    for b in T['boxes']:
        x, y, bw, bh = (round(v * k) for v in b['at']); name = named or b['name']; e = -10 * k if name[:4] == 'tick' else 3 * k; dst = IMG + name + '.webp'   # a tick may run a little over its box
        os.path.exists(OLD + name + '.webp') or shutil.copy(dst, OLD); im = drawn(f[max(0, y + e):y + bh - e, max(0, x + e):x + bw - e], name, b['mode'], spin)
        if im is None: print('empty box, picture kept:', name); continue
        im.save(dst, quality=92, method=5); print('replaced', name, im.size)
def main(a):
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    if a and a[0] == '--sheet': return sheet(a[1], a[2], int(opt('--turn', 0)), opt('--as', None), int(opt('--spin', 0)))
    if a and a[0] == '--undo': shutil.copy(OLD + a[1] + '.webp', IMG + a[1] + '.webp'); return print('stand-in restored:', a[1])
    f = [x for x in a if not x.startswith('--')]
    if len(f) != 2: raise SystemExit(__doc__)
    if f[1] in json.load(open('planning/trace_pages.json')): return traced(*f)
    dst = IMG + f[1] + '.webp'
    if not os.path.exists(dst): raise SystemExit(f'There is no picture called {f[1]}. The names are in planning/drawing_list.md')
    size = Image.open(dst).size; os.makedirs(OLD, exist_ok=True); os.path.exists(OLD + f[1] + '.webp') or shutil.copy(dst, OLD)
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(f[0])).convert('RGB'), size, Image.LANCZOS) if '--whole' in a else cut(f[0], size, '--lines' not in a)
    im.save(dst, quality=88, method=5); print(f'{f[1]} replaced ({size[0]}x{size[1]}, {os.path.getsize(dst) // 1024} KB)')
if __name__ == '__main__': main(sys.argv[1:])
