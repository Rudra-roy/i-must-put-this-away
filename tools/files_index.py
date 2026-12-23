"""List every picture, sound and voice the game downloads behind its loading screen: python3 tools/files_index.py  (also run when the site is published)"""
import json, os
A = 'site/assets/'; names = lambda d, e: sorted(f[:-len(e)] for f in os.listdir(A + d) if f.endswith(e))
F = dict(img=[n for n in names('img', '.webp') if not n.startswith('web_')], snd=names('audio', '.mp3') + ['vo/' + n for n in names('audio/vo', '.mp3')])   # web_* belong to the front page
json.dump(F, open(A + 'files.json', 'w')); print(len(F['img']), 'pictures,', len(F['snd']), 'sounds')
