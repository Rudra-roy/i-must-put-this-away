"""Step 3: listen again to finished clips with another model and compare with the script. python3 tools/vo_check.py MODEL THREADS [id ...] [--part 1/4]"""
import sys, csv, glob, os, re, difflib
from faster_whisper import WhisperModel
part = sys.argv.pop() if '/' in sys.argv[-1] else '1/1'; m, th, ids = sys.argv[1], int(sys.argv[2]), [i for i in sys.argv[3:] if i != '--part']; T = {r['id']: r['text'] for r in csv.DictReader(open('planning/narrator_vo_lines.csv', encoding='utf-8'))}; ids = ids or sorted(os.path.basename(f)[:-4] for f in glob.glob('site/assets/audio/vo/c*.mp3')); k, n = map(int, part.split('/')); ids = ids[k - 1::n]; M = WhisperModel(m, compute_type='int8', cpu_threads=th)
for i in ids:
    h = ' '.join(s.text.strip() for s in M.transcribe(f'site/assets/audio/vo/{i}.mp3', language='en', beam_size=3, temperature=0, max_new_tokens=100, condition_on_previous_text=False)[0]); n = lambda t: re.findall(r"[a-z0-9']+", t.lower().replace('’', "'").replace('—', ' ')); a, b = n(T[i]), n(h)
    d = '; '.join(f"{' '.join(a[p:q]) or '-'} > {' '.join(b[r:s]) or '-'}" for t, p, q, r, s in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if t != 'equal'); print(i, 'ok' if not d else 'DIFF ' + d, flush=True)
