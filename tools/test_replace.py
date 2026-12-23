"""Checks the importer with fake phone photos: a traced page, photographed crooked and in bad light. Works in a temporary copy."""
import sys, os, json, shutil, tempfile, subprocess, numpy as np, cv2
from PIL import Image
root = os.getcwd(); T = json.load(open('planning/trace_pages.json')); tmp = tempfile.mkdtemp(); os.makedirs(tmp + '/planning'); shutil.copy('planning/trace_pages.json', tmp + '/planning'); shutil.copytree('site/assets/img', tmp + '/site/assets/img')
sys.path.insert(0, 'tools'); import replace as R; bad = 0
for name in ('bed', 'creep_2', 'wp_fig_hands'):
    subprocess.run(['pdftoppm', '-r', '200', '-png', '-singlefile', '-f', str(T[name]['page']), '-l', str(T[name]['page']), 'planning/drawing_storyboard.pdf', tmp + '/p'], check=True); a = cv2.imread(tmp + '/p.png'); g = a.min(2)
    a[(g < 185)] = 20                                                                                          # "ink" wherever the pale print is darkest
    h, w = a.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (0, h), (w, h)]), np.float32([(120, 90), (w + 60, 150), (70, h + 40), (w + 130, h + 120)])); f = cv2.warpPerspective(a, M, (w + 260, h + 260), borderValue=(150, 160, 170)).astype(float); f *= np.linspace(.62, 1, f.shape[1])[None, :, None]; cv2.imwrite(tmp + '/photo.jpg', f, [1, 85])
    os.chdir(tmp); slot = 'creep' if name[:5] == 'creep' else name; old = np.asarray(Image.open(R.IMG + slot + '.webp').convert('RGBA'), float); R.main([tmp + '/photo.jpg', name]); new = np.asarray(Image.open(R.IMG + slot + '.webp').convert('RGBA'), float); os.chdir(root)
    x = 2880 if slot == 'creep' else 0; o, n = (((q[:, x:, :3].mean(2) < 90) & (q[:, x:, 3] > 128)).astype(np.float32) for q in (old, new)); (dx, dy), _ = cv2.phaseCorrelate(cv2.GaussianBlur(o, (0, 0), 3), cv2.GaussianBlur(n, (0, 0), 3)); good = abs(dx) < 2 and abs(dy) < 2 and n.sum() > .3 * o.sum() if name != 'wp_fig_hands' else (new[..., 3] > 20).sum() > .9 * (old[..., 3] > 20).sum()
    print('ok  ' if good else 'FAIL', name, f'shift {dx:.2f}, {dy:.2f} px; ink {n.sum() / max(1, o.sum()):.2f} of the original'); bad += not good; Image.open(tmp + '/' + R.IMG + slot + '.webp').save(f'build/shots/imp_{name}.png')
shutil.rmtree(tmp); sys.exit(bad)
