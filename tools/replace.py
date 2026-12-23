"""Put your own drawing into the game.
  python3 tools/replace.py my_scan.jpg john_hand           ink on white paper -> cut out, resized, saved in place of the stand-in
  python3 tools/replace.py my_scan.jpg john_hand --lines   keep only the lines (the inside of the shape stays see-through)
  python3 tools/replace.py my_painting.jpg wp_base_a --whole    a picture that fills the whole frame, colours kept
  python3 tools/replace.py photo.jpg bed                   names on the pale tracing pages (bed, washstand, room, wp_fig_*, creep_1, creep_2) are put in exactly the right place
  python3 tools/replace.py --sheet photo.jpg 2             a photo of one of the five easy sheets (planning/draw_simple.pdf): every box on it goes to its own place
  python3 tools/replace.py --undo john_hand                bring the stand-in back
A phone photo is fine: uneven light is evened out. The stand-in is kept in assets_src/standins/."""
import sys, os, shutil, json, numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
import cv2
IMG, OLD = 'site/assets/img/', 'assets_src/standins/'; INK, PAPER = (30, 26, 21), (232, 223, 200)
def cut(path, size, solid=True, place=False, right=False, lit=False): # place: the box is kept whole, so the strokes stay where they were drawn
    g = np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('L'), float); k = max(1, max(g.shape) // 2400); g = g[::k, ::k] if k > 1 else g
    bg = 250 if lit else nd.gaussian_filter(nd.maximum_filter(g, 25), 40); v = g / np.maximum(bg, 1)               # flatten the light
    ink = np.clip((.80 - v) / .38, 0, 1); core = ink > .5; lab, n = nd.label(nd.binary_dilation(core, iterations=3)); keep = np.zeros_like(core)
    for i, a in enumerate(nd.sum(core, lab, range(1, n + 1)) if n else []): keep |= (lab == i + 1) if a > core.size * 2e-5 else False   # drop dust
    if not keep.any(): raise SystemExit('No drawing found on that page. Is it dark ink on light paper?')
    ink = ink * keep; body = nd.binary_fill_holes(core & keep) if solid else np.zeros_like(core); soft = nd.gaussian_filter(body.astype(float), .8)
    a = np.maximum(ink, soft); rgb = np.stack([PAPER[c] * (1 - ink) + INK[c] * ink for c in range(3)], -1); im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
    if place: return im.resize(size, Image.LANCZOS)
    y, x = np.where(keep); im = im.crop((x.min(), y.min(), x.max() + 1, y.max() + 1)); im = ImageOps.contain(im, size, Image.LANCZOS)
    o = Image.new('RGBA', size, (0, 0, 0, 0)); o.paste(im, ((size[0] - im.width) // (1 if right else 2), size[1] - im.height)); return o     # stands on the bottom edge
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
def sheet(path, n):
    T = json.load(open('planning/simple_sheets.json'))[n]; k = 4; w, h = (v * k for v in T['size']); g = np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('RGB'), np.float32).max(2); q = max(1, max(g.shape) / 2600); s = cv2.resize(g, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA)
    v = s / np.maximum(nd.gaussian_filter(nd.maximum_filter(s, 41), 40), 1); f = cv2.warpPerspective(g, cv2.getPerspectiveTransform(squares(v) * q, np.float32([(0, 0), (w, 0), (0, h), (w, h)])), (w, h), flags=cv2.INTER_AREA, borderValue=255); f = even(f); os.makedirs(OLD, exist_ok=True); os.makedirs('build', exist_ok=True)
    for b in T['boxes']:
        x, y, bw, bh = (round(v * k) for v in b['at']); e = 3 * k; name = b['name']; dst = IMG + name + '.webp'; Image.fromarray(f[y + e:y + bh - e, x + e:x + bw - e].clip(0, 255).astype(np.uint8)).save('build/box.png')
        os.path.exists(OLD + name + '.webp') or shutil.copy(dst, OLD); size = Image.open(dst).size
        try: im = cut('build/box.png', size, b['mode'] == 'fill', b['mode'] == 'place', name == 'john_hand', True)
        except SystemExit: print('empty box, picture kept:', name); continue
        if name.startswith('sound_'): old = Image.open(OLD + name + '.webp').convert('RGBA'); p = Image.new('RGBA', size, PAPER + (0,)); p.putalpha(old.getchannel('A')); s2 = im.resize((round(size[0] * .8), round(size[1] * .8)), Image.LANCZOS); p.alpha_composite(s2, (size[0] // 10, size[1] // 10)); im = p     # the bell sits on its scrap of paper
        im.save(dst, quality=90, method=5); print('replaced', name)
def main(a):
    if a and a[0] == '--sheet': return sheet(a[1], a[2])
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
