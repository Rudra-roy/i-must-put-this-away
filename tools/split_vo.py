"""Cut a chapter recording into one clip per script line.
usage: python3 tools/split_vo.py chapter1.wav 1 [--out site/assets/audio/vo] [--dry]
       python3 tools/split_vo.py john.wav john      (three tries per line: the first good one is used)
Needs ffmpeg and faster-whisper. Matches takes to lines by words, last good take wins."""
import re, sys, csv, json, subprocess, difflib, argparse, os, tempfile

ap = argparse.ArgumentParser()
ap.add_argument('wav'); ap.add_argument('chapter', help='1 to 6, or john')
ap.add_argument('--out', default='site/assets/audio/vo'); ap.add_argument('--gap', type=float, default=1.4)
ap.add_argument('--noise', default='-38dB'); ap.add_argument('--min', type=float, default=0.6)
ap.add_argument('--dry', action='store_true', help='find takes only, skip speech matching and export')
a = ap.parse_args()

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def norm(t): return re.findall(r"[a-z']+", t.lower().replace('\u2014', ' '))

dur = float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',a.wav]).stdout)
sd = run(['ffmpeg','-hide_banner','-i',a.wav,'-af',f'silencedetect=noise={a.noise}:d={a.gap}','-f','null','-']).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', sd)]
ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', sd)]
# speech lies between silence_end and the next silence_start
segs, t = [], 0.0
for i, s in enumerate(starts):
    e_prev = ends[i-1] if i else 0.0
    if s - e_prev > 0.25: segs.append((e_prev, s))
if ends and ends[-1] < dur - 0.25 and len(ends) == len(starts): segs.append((ends[-1], dur))
segs = [s for s in segs if s[1] - s[0] >= 0.3]
JOHN = a.chapter == 'john'
lines = [r for r in csv.DictReader(open('planning/narrator_vo_lines.csv', encoding='utf-8')) if r['chapter'] == a.chapter]
if JOHN: lines = [dict(id=k, text=v) for k, v in sorted({e['j']: e['text'] for b in json.load(open('site/play/story.json')).values() for e in b if 'j' in e}.items())]
print(f'{a.wav}: {dur:.1f}s, {len(segs)} takes found, {len(lines)} lines expected')
if a.dry:
    for i, (s, e) in enumerate(segs): print(f'  take {i:3d}  {s:8.2f} - {e:8.2f}  ({e-s:5.2f}s)')
    sys.exit(0)

from faster_whisper import WhisperModel
model = WhisperModel('base.en', compute_type='int8')
def hear(s, e):
    tmp = os.path.join(tempfile.gettempdir(), f'take_{os.getpid()}.wav')
    run(['ffmpeg','-y','-v','error','-ss',str(s),'-to',str(e),'-i',a.wav,'-ar','16000','-ac','1',tmp])
    return ' '.join(x.text for x in model.transcribe(tmp, language='en', beam_size=1, temperature=0, without_timestamps=True)[0])
heard = [hear(s, e) for s, e in segs]

def score(line, text):
    return difflib.SequenceMatcher(None, norm(line), norm(text)).ratio()
best, used = {}, set()
for ln in lines:
    cands = []
    for i in range(len(segs)):
        cands.append((score(ln['text'], heard[i]), i, i))               # one take
        if i + 1 < len(segs): cands.append((score(ln['text'], heard[i] + ' ' + heard[i+1]), i, i+1))  # line split by a long pause
    good = [c for c in cands if c[0] >= a.min]
    if good:
        top = max(c[0] for c in good)                                   # best words first ...
        best[ln['id']] = max((c for c in good if c[0] >= top - 0.05), key=lambda c: (-c[1] if JOHN else c[1], -c[2]))  # ... then the latest take, unmerged
    else: print(f"  UNMATCHED {ln['id']}: {ln['text'][:60]}")

os.makedirs(a.out, exist_ok=True)
# one gain for the whole chapter so lines stay consistent (-20 LUFS)
loud = run(['ffmpeg','-hide_banner','-i',a.wav,'-af','ebur128','-f','null','-']).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', loud)[-1]); gain = -20 - I
manifest, flags = [], []
for ln in lines:
    if ln['id'] not in best: continue
    sc, i, j = best[ln['id']]; s, e = max(0, segs[i][0] - 0.12), min(dur, segs[j][1] + 0.12)
    base = f"{a.out}/{ln['id']}"
    af = f'highpass=f=80,volume={gain:.2f}dB,afade=t=in:d=0.01,afade=t=out:st={e-s-0.01:.3f}:d=0.01'
    run(['ffmpeg','-y','-v','error','-ss',f'{s:.3f}','-to',f'{e:.3f}','-i',a.wav,'-af',af,'-ac','1','-c:a','libmp3lame','-q:a','4', f'{base}.mp3'])
    d = e - s
    if d < 0.4 or d > 25: flags.append(f"{ln['id']} duration {d:.1f}s")
    if sc < 0.8: flags.append(f"{ln['id']} weak match {sc:.2f}: heard '{heard[i][:60]}'")
    manifest.append(dict(id=ln['id'], start=round(s,3), end=round(e,3), duration=round(d,3), match=round(sc,2)))
json.dump(manifest, open(f'{a.out}/vo_manifest_ch{a.chapter}.json', 'w'), indent=1)
ignored = len(segs) - len({k for v in best.values() for k in range(v[1], v[2]+1)})
print(f'exported {len(manifest)}/{len(lines)} lines, {ignored} extra takes ignored, gain {gain:+.1f} dB')
for f in flags: print('  CHECK', f)
