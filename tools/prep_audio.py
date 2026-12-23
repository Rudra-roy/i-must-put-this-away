"""assets_src/audio -> site/assets/audio/*.mp3. Every game sound is cut, cleaned and levelled here. Run from the project root.
python3 tools/prep_audio.py [name ...]"""
import subprocess, sys, os, glob, numpy as np
R, SRC, OUT = 44100, 'assets_src/audio/', 'site/assets/audio/'
def src(f):
    g = sorted(glob.glob(SRC + f + '*')); return g[0] if g else None
_c = {}
def rd(f, a=0, d=None, af=None):
    p = src(f)
    if not p: raise FileNotFoundError(f)
    k = (p, a, d, af)
    if k not in _c: _c[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', p, *(['-af', af] if af else []), '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
    return _c[k]
def fade(x, i=.008, o=.03):
    x = x.copy(); n, m = min(len(x), int(i * R)), min(len(x), int(o * R))
    if n: x[:n] *= np.linspace(0, 1, n)
    if m: x[-m:] *= np.linspace(1, 0, m) ** 1.5
    return x
def pk(x, db=-3): return x * (10 ** (db / 20) / (np.abs(x).max() + 1e-9))
def filt(x, af): # any ffmpeg filter on an array
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-af', af, '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).copy()
def mix(*L): # (sound, at seconds, gain)
    n = max(int(t * R) + len(x) for x, t, g in L); o = np.zeros(n, np.float32)
    for x, t, g in L: i = int(t * R); o[i:i + len(x)] += x * g
    return o
def loop(x, xf=1.0): # seamless: the tail is folded under the head
    n = int(xf * R); u = np.linspace(0, 1, n); h = x[:n] * np.sqrt(u) + x[-n:] * np.sqrt(1 - u); return np.concatenate([h, x[n:-n]])
def cut(f, a, d, db=-3, i=.008, o=.05, af=None): return pk(fade(rd(f, a, d, af), i, o), db)
rng = np.random.default_rng(3)
def onsets(x, n, gap=.3): # the n cleanest hits in a recording
    e = np.convolve(np.abs(x), np.ones(400) / 400, 'same'); L = []; y = e.copy()
    while len(L) < n: i = int(y.argmax()); L.append(i); y[max(0, i - int(gap * R)): i + int(gap * R)] = 0
    return sorted(L)
def steps(count, every, vols, lp=None, jitter=.05, cutlen=.34):
    x = rd('footsteps_wood/footsteps_wood_alt', 1.3, 7.8, 'highpass=f=70,afftdn=nf=-38'); H = [fade(x[max(0, i - 900): i + int(cutlen * R)], .004, .12) for i in onsets(x, 7, .32)]; H = [pk(h, 0) for h in H]
    L = []; t = 0
    for k in range(count): L.append((H[(k * 3) % len(H)], t, np.interp(k, np.linspace(0, count - 1, len(vols)), vols) * rng.uniform(.82, 1))); t += every * rng.uniform(1 - jitter, 1 + jitter)
    o = mix(*L); return pk(filt(o, f'lowpass=f={lp}') if lp else o, -4)
tl, ta, br = 'paper_tear_long/paper_tear_long_top', 'paper_tear_long/paper_tear_long_alt', 'fabric_brush/fabric_brush_top'
soft = 'highpass=f=90,afftdn=nf=-45'
def big():
    a, b = fade(rd(tl, .75, 4.0), .01, .5), fade(rd(tl, 8.0, 4.1), .4, .6); c = fade(rd(tl, 15.3, 3.6), .02, .9)
    return pk(mix((a, 0, 1), (b, 3.4, 1.0), (filt(c, 'asetrate=30000,aresample=44100,lowpass=f=2500'), .3, .8), (fade(rd('low_drone/low_drone_top', 0, 7), 2, 2), 0, .22)), -.8)
S = {
 # her pencil and paper
 'pencil': lambda: pk(loop(rd('pencil_writing/pencil_writing_top', 1, 20, 'highpass=f=180,afftdn=nf=-50')), -5),
 'pencil_test': lambda: cut('pencil_writing/pencil_writing_top', 23.0, 1.1, -6, af='highpass=f=180'),
 'strike': lambda: cut('pencil_writing/pencil_writing_top', 22.95, .42, -4, af='highpass=f=250'),
 'dot': lambda: cut('pencil_writing/pencil_writing_alt', .35, .09, -6, .002, .05),
 'pencil_down': lambda: cut('pencil_drop_roll/', 1.86, .45, -8, .002, .2),
 'pencil_roll': lambda: cut('pencil_drop_roll/', 6.3, 3.2, -4, o=.3),
 'finger': lambda: pk(loop(rd(br, 4.5, 7, 'highpass=f=500,lowpass=f=5200')), -9),
 'page': lambda: cut('page_turn/', .16, .85, -5, o=.2, af='highpass=f=150'),
 'tear_page': lambda: cut('paper_tear_short/paper_tear_short_alt', .3, 1.7, -4, .02, .15, 'highpass=f=150'),
 'slide_in': lambda: cut('paper_scrape_slide/paper_scrape_slide_top', .12, 2.0, -6, .03, .3, 'highpass=f=200,afftdn=nf=-60'),
 'notebook_down': lambda: pk(mix((fade(rd('paper_scrape_slide/paper_scrape_slide_top', .12, 2.0, 'highpass=f=200,afftdn=nf=-60') * 30, .03, .3), 0, 1), (fade(rd(br, 5.5, 7, 'lowpass=f=1300'), .5, 5.5) * 3, .9, .9)), -5),
 # John
 'scrape': lambda: pk(filt(mix((fade(rd('paper_scrape_slide/paper_scrape_slide_top', 1.0, .55, 'highpass=f=250,afftdn=nf=-60') * 40, .004, .12), 0, 1), (fade(rd('paper_tear_short/paper_tear_short_top', .3, .4) * 6, .01, .2), .03, .35)), 'acompressor=threshold=0.1:ratio=4'), -2),
 'steps_up': lambda: steps(8, .56, [.16, .35, .7, 1]), 'steps_down': lambda: steps(9, .55, [.8, .5, .25, .08], 2600),
 'steps_run': lambda: pk(fade(rd('steps_running/', 3.1, 4.2, 'highpass=f=60'), .9, .3), -2), 'bare_steps': lambda: cut('bare_feet/', 2.0, 4.3, -10, .1, .5, 'highpass=f=70,afftdn=nf=-45'),
 'handle': lambda: cut('door_handle/door_handle_top', 2.32, .75, -3, .004, .2), 'door_soft': lambda: cut('door_close/door_close_alt', 5.2, 1.65, -5, .05, .1),
 'door_far': lambda: cut('door_close/door_close_alt', 5.2, 1.65, -5, .05, .1, 'lowpass=f=420'), 'lock': lambda: cut('key_in_lock/key_in_lock_top', .98, .75, -3), 'key_out': lambda: cut('key_in_lock/key_in_lock_top', 2.88, 1.1, -5),
 'knock': lambda: cut('knocking_fist/knocking_fist_top', .55, 1.52, -2, .002, .15), 'laugh': lambda: cut('man_laugh/', 0, 2.6, -5, o=.6), 'murmur': lambda: pk(filt(fade(rd('distant_party_crowd/distant_party_crowd_alt', 24, 7), .8, 1.5), 'lowpass=f=700'), -6),
 'breath': lambda: pk(loop(rd('man_breathing_sleep/', 0, 30), 1.2), -8), 'fall': lambda: cut('body_fall/body_fall_alt', .05, 1.6, -1, af='lowpass=f=1800'),
 # the house
 'trunk': lambda: cut('trunk_down/', .05, .68, -4, .01, .25, 'lowpass=f=2200'), 'wind': lambda: pk(loop(rd('wind_window/wind_window_top', 34, 24), 2), -8), 'room': lambda: pk(loop(rd('room_tone/room_tone_top', 5, 24), 2), -16),
 'bed': lambda: cut('bed_creak/bed_creak_top', 9.3, 1.3, -5), 'bedclothes': lambda: cut('bedclothes/', .38, 1.2, -4, .03, .4), 'tap': lambda: cut('knocking_fist/knocking_fist_alt', 1.2, .6, -10, .002, .1, 'highpass=f=400'),
 'drawer': lambda: cut('drawer/', 2.8, 1.35, -6, .05, .08), 'chair': lambda: cut('chair_scrape/', 25.4, 1.6, -7, .1, .3, 'afftdn=nf=-35'), 'baby': lambda: cut('baby_laugh/', 1.4, 1.9, -6, o=.4),
 'spoon': lambda: cut('spoon_cup/', 1.95, 2.2, -8, o=.4), 'plate': lambda: cut('plate_cutlery/', 3.05, 1.8, -8, o=.4), 'tray': lambda: cut('tray_cup_rattle/tray_cup_rattle_alt', 0, 2.1, -8, o=.3), 'hum': lambda: cut('woman_humming/woman_humming_top', 0, 7, -7, .3, 1.5),
 'party': lambda: pk(loop(rd('distant_party_crowd/distant_party_crowd_alt', 14, 36), 2), -6), 'firework': lambda: cut('firecrackers/firecrackers_alt', 8.3, 1.4, -4, .01, .6), 'carriage': lambda: cut('carriage_gravel/carriage_gravel_alt', 0, 9, -8, .6, 4), 'cart': lambda: cut('carriage_gravel/carriage_gravel_top', 3, 7, -8, 1.5, 2.5),
 'watch': lambda: pk(loop(rd('clock_tick/clock_tick_alt', .3, 12, 'highpass=f=1200,afftdn=nf=-35'), .1), -8), 'rain': lambda: pk(loop(rd('rain/rain_top', 30, 24), 2), -8), 'bird': lambda: cut('bird_dawn/', .7, 3.4, -8, .1, .8),
 'furniture': lambda: pk(mix((fade(rd('chair_scrape/', 41.7, 2.2, 'afftdn=nf=-35') * 2, .1, .3), 0, .8), (rd('body_fall/body_fall_alt', .05, 1.5), 1.2, .8), (rd('body_fall/body_fall_alt', .05, 1.5), 3.0, .5)), -6),
 'sniff': lambda: cut('gasp_woman/', .2, .45, -12, af='highpass=f=1500'), 'gasp': lambda: cut('gasp_woman/', .13, .62, -8), 'gasp_john': lambda: pk(filt(rd('gasp_woman/', .13, .62), 'asetrate=33000,aresample=44100'), -6), 'cloth': lambda: cut(br, 12.3, 1.8, -8, .05, .3),
 'key_drop': lambda: cut('key_drop/key_drop_top', 0, .47, -5, o=.2),
 # the wall
 'press': lambda: pk(filt(rd(br, 9, 5), 'asetrate=22000,aresample=44100,lowpass=f=520,afade=t=in:d=2,afade=t=out:st=6:d=4'), -5), 'rattle': lambda: cut('iron_rattle/', 7.7, 2.7, -5, .02, .7, 'afftdn=nf=-32'), 'railings': lambda: pk(mix(*[(pk(fade(rd('railings/', a, .8, 'highpass=f=250,afftdn=nf=-32'), .004, .5), 0), i * .52, .7 + .035 * i) for i, a in enumerate([1.06, 3.9, 6.42] * 3)]), -4), 'rustle': lambda: cut('paper_rustle/', .4, 1.5, -8, .05, .5),
 'sleeve': lambda: pk(loop(rd(br, 4.5, 8, 'highpass=f=160,lowpass=f=3600'), 1), -5), 'soft_hit': lambda: cut('body_fall/body_fall_alt', .1, .6, -12, .01, .3, 'lowpass=f=500'),
 'tear_1': lambda: cut(ta, .8, 1.1, -4, .02, .1), 'tear_2': lambda: cut(ta, 3.0, 1.7, -3, .02, .15), 'tear_3': lambda: cut(ta, 27.5, 2.6, -2, .02, .2), 'big_tear': big,
}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); miss = []
    for n in sys.argv[1:] or S:
        try: x = S[n]()
        except (FileNotFoundError, ValueError) as e: miss.append(f'{n} (needs {e})'); continue
        q = '6' if len(x) > 5 * R else '4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-q:a', q, OUT + n + '.mp3'], input=x.clip(-1, 1).astype(np.float32).tobytes(), check=True)
    f = glob.glob(OUT + '*.mp3'); print(len(f), 'sounds', sum(map(os.path.getsize, f)) // 1024, 'KB; missing:', miss or 'none')
