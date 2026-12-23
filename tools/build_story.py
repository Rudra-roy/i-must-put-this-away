"""planning/script.md -> site/play/story.json. Line IDs match the recording sheet. Run from the project root."""
import re, json
from collections import Counter
REPLAY = {'c1_001': '{slow=12}I have been in this room before.'}   # second_playthrough.md, candidate A
JOHN = {}                                                           # caption text -> recording number

def curl(t):
    t = re.sub(r'(^|[\s(\u2014])"', '\\1\u201c', t).replace('"', '\u201d')
    return re.sub(r"(^|[\s(])'", '\\1\u2018', t).replace("'", '\u2019')
def tokens(raw):
    """[{s:text,c:cps,f:frag,k:struck}, {p:ms}, {cut:1}]"""
    out, st = [], dict(c=28, f=0, k=0)
    raw = curl(raw)
    for part in re.split(r'(\{[^}]*\})', raw):
        if not part: continue
        if m := re.fullmatch(r'\{slow=(\d+)\}', part): st['c'] = int(m[1])
        elif m := re.fullmatch(r'\{pause=(\d+)\}', part): out.append({'p': int(m[1])})
        elif part == '{frag}': st['f'] = 1
        elif part == '{struck}': st['k'] = 1
        elif part == '{/struck}': st['k'] = 0
        elif part == '{cut}': out.append({'cut': 1})
        elif part in ('{q}', '{/q}'): pass
        elif part.startswith('{'): raise SystemExit('unknown tag ' + part)
        else: out.append({'s': part, 'c': st['c'], **({'f': 1} if st['f'] else {}), **({'k': 1} if st['k'] else {})})
    return out

for row in open('planning/john_vo_lines.md', encoding='utf-8'):
    if m := re.match(r'\| (\d+) \| [^|]+\| ([^|]+) \|', row): JOHN[m[2].strip()] = f'john_{int(m[1]):02d}'
beats, ch, beat, n = {}, 0, None, Counter()
for row in open('planning/script.md', encoding='utf-8'):
    row = row.rstrip('\n')
    if m := re.match(r'## Chapter (\d+)', row): ch = int(m[1]); continue
    if row.startswith('## '): ch = 0
    if not ch: continue
    if m := re.match(r'### (\d+\.\d+)', row): beat = beats.setdefault(m[1], []); branch = None; continue
    if row.startswith('[IF:'): branch = 'waited' if 'waited' in row else 'clicked'
    elif row.startswith('[END IF'): branch = None
    elif m := re.match(r'\[JOHN-VO: (.*)\]', row): beat.append({'j': JOHN[m[1]], 'text': curl(m[1])})
    elif row.startswith('> '):
        n[ch] += 1; i = f'c{ch}_{n[ch]:03d}'
        e = {'id': i, 't': tokens(row[2:])}
        if i in REPLAY: e['replay'] = tokens(REPLAY[i]); e['replayId'] = i + 'b'
        if branch: e['if'] = branch
        beat.append(e)
json.dump(beats, open('site/play/story.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
L = [e for b in beats.values() for e in b if 'id' in e]
print(len(beats), 'beats', len(L), 'lines', sum('j' in e for b in beats.values() for e in b), 'John cues;', sum(any('cut' in t for t in e['t']) for e in L), 'cuts')
