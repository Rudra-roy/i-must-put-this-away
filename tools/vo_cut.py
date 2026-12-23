"""Step 2 for a voice recording: match the words heard to the script, keep the last complete reading of each line, cut and level the clips.
python3 tools/vo_cut.py 1 build/vo/c1.small.en.json build/vo/clean/c1_d.wav [--dry]"""
import sys, json, csv, re, os, subprocess, difflib, functools, numpy as np
from scipy.io import wavfile
NUM = {'alright': 'all right', 'jenny': 'jennie', '2': 'two', '5': 'five', '8': 'eight', '11': 'eleven', '4': 'four', '10': 'ten', "i'm": 'i am', "he's": 'he is', "there's": 'there is', "i've": 'i have', "it's": 'it is', "that's": 'that is', "she's": 'she is', 'everyone': 'every one', "o'clock": 'oclock', '10.': 'ten'}
def norm(t): return [v for w in re.findall(r"[a-z0-9']+", t.lower().replace('’', "'").replace('—', ' ')) for v in NUM.get(w, w).split()]
@functools.lru_cache(None)
def cost(a, b): return 0 if a == b else (.35 if len(a) > 2 and len(b) > 2 and difflib.SequenceMatcher(None, a, b).ratio() > .66 else 1)
def spans(line, words): # for every start: the best end and how well it matches (1 = every word there, nothing extra)
    n = len(line); out = {}
    for s in range(len(words)):
        if min(cost(line[0], words[s]), cost(line[min(1, n - 1)], words[s]) + .3) > .5: continue
        row = np.arange(n + 1.); best = (-9, 0)
        for e in range(s, min(len(words), s + n + n // 2 + 3)):
            new = [row[0] + 1]
            for k in range(n): new.append(min(row[k] + cost(line[k], words[e]), row[k + 1] + 1, new[k] + 1))
            row = np.array(new); best = max(best, (1 - row[n] / n, e + 1))
        out[s] = best
    return out
def main():
    ch, js, wav = sys.argv[1:4]; dry = '--dry' in sys.argv; P = json.load(open(js)); L = [r for r in csv.DictReader(open('planning/narrator_vo_lines.csv', encoding='utf-8')) if r['chapter'] == ch]
    W = [(v, a, b, i) for i, p in enumerate(P) for w, a, b, c in p['words'] for v in norm(w)]; words = [w[0] for w in W]; N = len(words); lines = [norm(r['text']) for r in L]; S = [spans(l, words) for l in lines]
    best = [[(0, None)] * (N + 1) for _ in range(len(L) + 1)]      # lines are read in order; a later reading of equal quality wins
    for k in range(1, len(L) + 1):
        for e in range(N + 1):
            c = (best[k - 1][e][0], None)
            if e and best[k][e - 1][0] > c[0]: c = best[k][e - 1] if best[k][e - 1][1] else (best[k][e - 1][0], None)
            for s, (q, f) in S[k - 1].items():
                if f == e and q > .45: v = best[k - 1][s][0] + q * (1 + .1 * len(lines[k - 1])) + .06 * s / N; c = max(c, (v, (s, e, q)), key=lambda z: z[0])
            best[k][e] = c
    got = {}; e = N
    for k in range(len(L), 0, -1):
        c = best[k][e][1]
        if c: got[k - 1] = c; e = c[0]
    sr, x = wavfile.read(wav); x = x / 32768.; h = sr // 200; env = np.sqrt(np.convolve(x ** 2, np.ones(h * 4) / (h * 4), 'same'))[::h]; T = lambda t: int(np.clip(t * 200, 0, len(env) - 1)); used = set(); report = []; clips = {}
    def valley(a, b): i, j = T(a), max(T(b), T(a) + 1); return (i + int(np.argmin(env[i:j]))) / 200
    LOW = 10 ** (-58 / 20); SPEECH = 10 ** (-47 / 20)
    def edges(a, b, first, last): # follow the first and last sound until it has really died away, then trim spare silence
        i, j = T(a), T(b)
        while j < T(last) and env[j:j + 12].max() > LOW: j += 1
        j = min(j + 20, max(j, T(last)))
        while i > T(first) and env[max(i - 8, 0):i + 1].max() > LOW: i -= 1
        on = np.convolve(env[i:j] > SPEECH, np.ones(12), 'valid') >= 11; w = np.flatnonzero(on)
        if len(w): i, j = max(i, i + w[0] - 22), min(j, i + w[-1] + 12 + 50)
        return i / 200, j / 200
    for k, r in enumerate(L):
        if k not in got: report.append(f"{r['id']} MISSING: {r['text']}"); continue
        s, e, q = got[k]; used |= set(range(s, e)); a, b = W[s][1], W[e - 1][2]; pa, pb = P[W[s][3]], P[W[e - 1][3]]
        a = pa['a'] if s == 0 or W[s - 1][3] != W[s][3] else valley(max(W[s - 1][1] + .05, a - .25), a + .06); b = pb['b'] if e == N or W[e][3] != W[e - 1][3] else b; a, b = edges(a, b, max(0, a - .3) if s == 0 or W[s - 1][3] != W[s][3] else a, min(b + .6, len(x) / sr) if e == N or W[e][3] != W[e - 1][3] else min(b + .7, max(b, W[e][2] - .1))); clips[r['id']] = (a, b, q)
        heard = ' '.join(words[s:e]); d = [f"{' '.join(lines[k][i1:i2]) or '-'} > {' '.join(words[s:e][j1:j2]) or '-'}" for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, lines[k], words[s:e], False).get_opcodes() if t != 'equal']; report.append(f"{r['id']} {a:6.1f}-{b:6.1f} {q:.2f} {'; '.join(d)}")
    print('\n'.join(report)); g = []; print('\nLEFT OUT:')
    for i in range(N):
        if i in used:
            if g: print(f'  {W[g[0]][1]:6.1f}', ' '.join(words[j] for j in g)); g = []
        else: g.append(i)
    if g: print(f'  {W[g[0]][1]:6.1f}', ' '.join(words[j] for j in g))
    json.dump(clips, open(f'build/vo/clips{ch}.json', 'w'), indent=1)
    if dry: return
    out = 'site/assets/audio/vo'; os.makedirs(out, exist_ok=True); cut = {}
    for n, (a, b, q) in clips.items():
        y = x[int(a * sr):int(b * sr)].copy(); f = env[T(a):T(b)]; quiet = f < 10 ** (-42 / 20); keep = np.ones(len(y), bool); i = 0        # a pause inside a line is held to 0.7 s
        while i < len(f):
            j = i
            while j < len(f) and quiet[j]: j += 1
            if (j - i) / 200 > .7: keep[(i + 70) * h:(j - 70) * h] = False
            i = max(j, i + 1)
        y = y[keep]; m = int(.012 * sr); y[:m] *= np.linspace(0, 1, m); y[-m * 3:] *= np.linspace(1, 0, m * 3); cut[n] = np.r_[y, np.zeros(int(.08 * sr))]
    v = np.concatenate(list(cut.values())); wavfile.write(f'build/vo/w{ch}/all.wav', sr, (v * 32767).astype(np.int16)); I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', f'build/vo/w{ch}/all.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
    rms = {n: 20 * np.log10(np.sqrt((y[abs(y) > .01] ** 2).mean()) + 1e-9) for n, y in cut.items()}; mid = np.median(list(rms.values()))
    for n, y in cut.items(): g = -20 - I + np.clip(.85 * (mid - rms[n]), -6, 6); wavfile.write(f'build/vo/w{ch}/_t.wav', sr, (np.clip(y * 10 ** (g / 20), -1, 1) * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'build/vo/w{ch}/_t.wav', '-af', 'highpass=f=75,alimiter=limit=0.8:level=false', '-ac', '1', '-c:a', 'libmp3lame', '-q:a', '3', f'{out}/{n}.mp3'], check=True)
    print(f'\n{len(cut)}/{len(L)} clips written, {sum(map(len, cut.values())) / sr:.0f}s of speech')
main()
