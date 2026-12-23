"""John's 14 lines: cut the chosen try of each from one recording, level them to the narrator, and write the clips.
python3 tools/john_cut.py build/vo/clean/john_d.wav [out folder]    Then: python3 tools/vo_index.py
Each entry is (start, end) in seconds of the chosen try. Chosen by which try two speech models understood best; change a pair to use another."""
import sys, os, re, subprocess, numpy as np
from scipy.io import wavfile
TAKE = {1: (6.9, 8.75), 2: (19.6, 23.6), 3: (32.7, 34.65), 4: (46.5, 52.4), 5: (67.3, 69.7), 6: (83.5, 87.0), 7: (93.8, 97.7), 8: (121.4, 124.3), 9: (128.4, 130.6), 10: (135.0, 137.8), 11: (154.6, 158.5), 12: (174.0, 177.2), 13: (177.8, 181.4), 14: (190.5, 191.9)}
sr, x = wavfile.read(sys.argv[1]); x = x / 32768.; out = sys.argv[2] if len(sys.argv) > 2 else 'site/assets/audio/vo'; os.makedirs(out, exist_ok=True); h = sr // 200; cut = {}
for n, (a, b) in TAKE.items():
    y = x[int(a * sr):int(b * sr)]; e = np.sqrt(np.convolve(y ** 2, np.ones(h * 4) / (h * 4), 'same'))[::h]
    on = np.flatnonzero(np.convolve(e > 10 ** (-47 / 20), np.ones(8), 'valid') >= 7); i, j = max(0, on[0] - 20), min(len(e), on[-1] + 8 + 50); y, e = y[i * h:j * h].copy(), e[i:j]
    keep = np.ones(len(y), bool); q = e < 10 ** (-42 / 20); i = 0      # a pause inside a line is held to half a second
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if .5 < (j - i) / 200 and i and j < len(q): keep[(i + 50) * h:(j - 50) * h] = False
        i = max(j, i + 1)
    y = y[keep]; m = int(.012 * sr); y[:m] *= np.linspace(0, 1, m); y[-m * 4:] *= np.linspace(1, 0, m * 4); cut[n] = np.r_[y, np.zeros(int(.08 * sr))]
def loud(y): # LUFS of a clip, repeated so that short ones can be measured
    wavfile.write('build/vo/wjohn/_l.wav', sr, (np.tile(y, int(np.ceil(5 * sr / len(y)))) * 32767).astype(np.int16)); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', 'build/vo/wjohn/_l.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
os.makedirs('build/vo/wjohn', exist_ok=True); L = {n: loud(y) for n, y in cut.items()}; mid = float(np.median(list(L.values())))
for n, y in cut.items():
    g = -20 - mid + .85 * (mid - L[n]); t = 'build/vo/wjohn/_t.wav'; wavfile.write(t, sr, (np.clip(y * 10 ** (g / 20), -1, 1) * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', t, '-af', 'highpass=f=75,alimiter=limit=0.8:level=false', '-ac', '1', '-c:a', 'libmp3lame', '-q:a', '3', f'{out}/john_{n:02d}.mp3'], check=True)
    print(f'john_{n:02d} {len(y) / sr:.2f}s, was {L[n]:.1f} LUFS, gain {g:+.1f} dB')
