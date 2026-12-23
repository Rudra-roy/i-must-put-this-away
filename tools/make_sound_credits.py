"""Fills the sound table in site/credits.html from the files prep_audio.py really used. Run from the project root."""
import re, sys, html, collections; sys.path.insert(0, 'tools')
import prep_audio as P
rows = {}
for l in open('planning/audio_candidates.md', encoding='utf-8'):
    c = [x.strip().strip('`') for x in l.strip().strip('|').split('|')]
    if len(c) == 6 and re.search(r'\.(mp3|ogg)$', c[0]): rows[c[0].split('/')[-1]] = c
used = collections.OrderedDict(); real = P.src; cur = None
def spy(f):
    p = real(f)
    if p: used.setdefault(p.split('/')[-1], []).append(cur)
    return p
P.src = spy
for cur in P.S: P.S[cur]()
NICE = dict(steps_up='footsteps', steps_down='footsteps', handle='door handle', scrape='John taking the journal', pencil='her pencil', finger='her finger on the wall', big_tear='the great tear', sleeve='her sleeve along the wall', press='the wall', murmur='John’s voice through the door', party='the visitors', watch='a watch', hum='Jennie humming', breath='John asleep')
play = set(re.findall(r"(?:sfx|loop)\('([a-z_0-9]+)", open('site/play/beats.js').read() + open('site/play/engine.js').read())) | {'tear_1', 'tear_2', 'tear_3', 'finger', 'pencil'}
out, miss = [], []
for f, names in used.items():
    n = [x for x in dict.fromkeys(names) if x in play]
    if not n: continue
    if f not in rows: miss.append(f); continue
    _, title, who, lic, url, _d = rows[f]; e = html.escape; label = ', '.join(dict.fromkeys(NICE.get(x, x.replace('_', ' ')) for x in n))
    out.append(f'<tr><th scope="row">{e(label)}</th><td>{e(title)}</td><td>{e(who)}</td><td>{e(lic)}</td><td><a href="{e(url)}">{e(re.sub("^https?://(www.)?", "", url).split("/")[0])}</a></td></tr>')
p = 'site/credits.html'; s = open(p, encoding='utf-8').read(); s, k = re.subn(r'<!--SOUND-->.*?(?=</tbody>)', lambda m: '<!--SOUND-->\n' + '\n'.join(out) + '\n', s, count=1, flags=re.S); assert k == 1; open(p, 'w', encoding='utf-8').write(s)
print(len(out), 'sounds credited; no credit found for:', miss or 'none'); print('asked for by the game but not made:', sorted(play - set(P.S)) or 'none'); print('made but never played:', sorted(set(P.S) - play) or 'none')
