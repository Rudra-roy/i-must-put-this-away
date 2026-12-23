"""Put your own drawing into the game.
  python3 tools/replace.py my_scan.jpg john_hand           ink on white paper -> cut out, resized, saved in place of the stand-in
  python3 tools/replace.py my_scan.jpg john_hand --lines   keep only the lines (the inside of the shape stays see-through)
  python3 tools/replace.py my_painting.jpg wp_base_a --whole    a picture that fills the whole frame, colours kept
  python3 tools/replace.py --undo john_hand                bring the stand-in back
A phone photo is fine: uneven light is evened out. The stand-in is kept in assets_src/standins/."""
import sys, os, shutil, numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as nd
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
def main(a):
    if a and a[0] == '--undo': shutil.copy(OLD + a[1] + '.webp', IMG + a[1] + '.webp'); return print('stand-in restored:', a[1])
    f = [x for x in a if not x.startswith('--')]
    if len(f) != 2: raise SystemExit(__doc__)
    dst = IMG + f[1] + '.webp'
    if not os.path.exists(dst): raise SystemExit(f'There is no picture called {f[1]}. The names are in planning/drawing_list.md')
    size = Image.open(dst).size; os.makedirs(OLD, exist_ok=True); os.path.exists(OLD + f[1] + '.webp') or shutil.copy(dst, OLD)
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(f[0])).convert('RGB'), size, Image.LANCZOS) if '--whole' in a else cut(f[0], size, '--lines' not in a)
    im.save(dst, quality=88, method=5); print(f'{f[1]} replaced ({size[0]}x{size[1]}, {os.path.getsize(dst) // 1024} KB)')
if __name__ == '__main__': main(sys.argv[1:])
