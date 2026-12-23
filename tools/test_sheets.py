"""Fake phone photos of the five easy sheets, filled in by code, go through the importer in a temporary copy."""
import sys, os, json, shutil, tempfile, subprocess, numpy as np, cv2
from PIL import Image
root = os.getcwd(); T = json.load(open('planning/simple_sheets.json')); tmp = tempfile.mkdtemp(); os.makedirs(tmp + '/planning'); shutil.copy('planning/simple_sheets.json', tmp + '/planning'); shutil.copytree('site/assets/img', tmp + '/site/assets/img'); sys.path.insert(0, 'tools'); import replace as R
S = 200 / 72; names = [b['name'] for v in T.values() for b in v['boxes']]; before = {n: open(f'{tmp}/{R.IMG}{n}.webp', 'rb').read() for n in names}; rng = np.random.default_rng(1)
for n, t in T.items():
    subprocess.run(['pdftoppm', '-r', '200', '-png', '-singlefile', '-f', n, '-l', n, 'planning/draw_simple.pdf', tmp + '/p'], check=True); a = cv2.imread(tmp + '/p.png'); h, w = a.shape[:2]; ox, oy = 36 * S, h - 40 * S - t['size'][1] * S; K = (25, 25, 25)
    if n in '45': m = (a[..., 2] < 225) & (a[..., 0] > 150); m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5)))[..., None] > 0; X0 = int(ox + 16 * S); m[:int(oy + 14 * S)] = 0; m[:, :X0] = 0; a[np.broadcast_to(m, a.shape)] = 25
    for b in t['boxes']:
        x, y, bw, bh = (v * S for v in b['at']); x += ox; y += oy; P = lambda *q: np.int32([(x + u * bw, y + v * bh) for u, v in q])
        if b['name'][:4] == 'tick': cv2.polylines(a, [P((.25, .55), (.42, .8), (.8, .2))], 0, K, 9, cv2.LINE_AA)
        if b['name'][:4] == 'stri': cv2.polylines(a, [P((.1, .5), (.5, .45 + rng.random() * .1), (.9, .55))], 0, K, 7, cv2.LINE_AA)
        if b['name'][:4] == 'dot_': cv2.circle(a, tuple(int(v) for v in P((.5, .5))[0]), 9 + int(rng.integers(5)), K, -1, cv2.LINE_AA)
        if b['name'] in ('woman_hand', 'john_hand'):
            H = [(-.13, .0), (-.14, -.2), (-.32, -.34), (-.30, -.39), (-.15, -.32), (-.14, -.6), (-.09, -.6), (-.07, -.36), (-.04, -.66), (.01, -.66), (.02, -.36), (.07, -.62), (.12, -.61), (.09, -.33), (.16, -.5), (.2, -.48), (.14, -.18), (.12, .0)]; L = 640
            if b['name'] == 'woman_hand': cx, cy = x + bw / 2, y + bh - 60 * S; q = [(cx + u * L * 1.35, cy + v * L * 1.6) for u, v in H]; q = [(cx - 62 * S, cy + 50 * S), (cx - 62 * S, cy)] + q + [(cx + 62 * S, cy), (cx + 62 * S, cy + 50 * S)]
            else: cx, cy = x + bw - 104 * S, y + bh / 2; q = [(cx + v * L * 1.6, cy + u * L * 1.35) for u, v in H]; r = cx + 96 * S; cv2.rectangle(a, (int(r - 70 * S), int(cy - 84 * S)), (int(r), int(cy + 84 * S)), K, -1); q = [(r - 70 * S, cy - 62 * S)] + q + [(r - 70 * S, cy + 62 * S)]
            cv2.polylines(a, [np.int32(q)], 1, K, 9, cv2.LINE_AA)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (0, h), (w, h)]), np.float32([(110, 80), (w + 40, 130), (60, h + 30), (w + 110, h + 100)])); f = cv2.warpPerspective(a, M, (w + 220, h + 220), borderValue=(140, 150, 160)).astype(float) * np.linspace(.65, 1, w + 220)[None, :, None]; cv2.imwrite(f'{tmp}/{n}.jpg', f, [1, 85])
    os.chdir(tmp); R.sheet(f'{tmp}/{n}.jpg', n); os.chdir(root)
sh = np.asarray(Image.open(f'{tmp}/{R.IMG}john_shadow.webp').convert('RGBA'), float); solid = (sh[..., :3].mean(2) < 60)[sh[..., 3] > 200].mean(); print(f'shadow filled: {solid:.0%}'); assert solid > .95, 'big black areas come out hollow'
bad = [n for n in names if open(f'{tmp}/{R.IMG}{n}.webp', 'rb').read() == before[n]]; print('not replaced:', bad or 'none')
s = Image.new('RGB', (1500, 900), (190, 178, 90)); x = y = r = 0
for n in names:
    im = Image.open(f'{tmp}/{R.IMG}{n}.webp').convert('RGBA'); im.thumbnail((300, 260)); x, y, r = (0, y + r + 8, 0) if x + im.width > 1500 else (x, y, r); s.paste(im, (x, y), im); x += im.width + 12; r = max(r, im.height)
s.save('build/shots/sheets_in.png'); shutil.rmtree(tmp); sys.exit(bool(bad))
