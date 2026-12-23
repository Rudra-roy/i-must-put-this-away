"""Step 1 for a voice recording: find every phrase between pauses and write down what is said in it, fumbles included.
python3 tools/vo_pieces.py build/vo/c1.wav [model] [threads]  -> build/vo/c1.<model>.json"""
import sys, json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
def pieces(x, sr, gap=.32):
    y = sosfilt(butter(4, [120, 7000], 'band', fs=sr, output='sos'), x); h = sr // 100; n = len(y) // h; db = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7); db = np.convolve(db, np.ones(3) / 3, 'same')
    floor, top = np.percentile(db, 8), np.percentile(db, 90); on = db > floor + .33 * (top - floor); out = []; s = None; quiet = 0
    for i, v in enumerate(on):
        if v: s = i if s is None else s; quiet = 0
        elif s is not None:
            quiet += 1
            if quiet > gap * 100: out.append((s, i - quiet)); s = None
    if s is not None: out.append((s, n))
    return [(max(0, a / 100 - .10), min(len(x) / sr, b / 100 + .16)) for a, b in out if b - a > 12], floor, top
if __name__ == '__main__':
    from faster_whisper import WhisperModel
    f = sys.argv[1]; m = sys.argv[2] if len(sys.argv) > 2 else 'small.en'; sr, x = wavfile.read(f); x = x / 32768.; P, lo, hi = pieces(x, sr); print(f'{f}: {len(x) / sr:.0f}s, {len(P)} phrases, quiet {lo:.0f} dB, voice {hi:.0f} dB', flush=True)
    M = WhisperModel(m, compute_type='int8', cpu_threads=int(sys.argv[3]) if len(sys.argv) > 3 else 5); R = []
    for a, b in P:
        s = resample_poly(np.r_[np.zeros(sr // 4), x[int(a * sr):int(b * sr)], np.zeros(sr // 4)], 1, sr // 16000).astype(np.float32); W = [w for g in M.transcribe(s, language='en', beam_size=3, temperature=0, max_new_tokens=90, word_timestamps=True, condition_on_previous_text=False)[0] for w in g.words]
        R.append(dict(a=round(a, 2), b=round(b, 2), words=[(w.word.strip(), round(a + w.start - .25, 2), round(a + w.end - .25, 2), round(w.probability, 2)) for w in W]))
    json.dump(R, open(f[:-3] + m + '.json', 'w'))
    for i, r in enumerate(R): print(f"{i:3d} {r['a']:6.1f}-{r['b']:6.1f}", ' '.join(w[0] for w in r['words']))
