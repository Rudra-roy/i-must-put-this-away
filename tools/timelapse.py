"""The timelapse for YouTube: the whole game at SPEED times, slowing to normal speed for the moments in STOPS so the voices are heard.
python3 tools/timelapse.py [--plan]     Needs the recordings made by tools/capture.py (build/capture/N.mp4 and N.json). Writes youtube/."""
import sys, os, json, re, subprocess, asyncio
from concurrent.futures import ThreadPoolExecutor
SPEED, FPS, CAP, TMP, OUT = 8, 30, 'build/capture', 'build/timelapse', 'youtube'; SND = 'site/assets/audio/'
# (chapter, first voice, last voice, seconds to skip into the first one)
STOPS = [(1, 'c1_001', 'c1_001', 0), (1, 'c1_031', 'john_03', 5.2), (2, 'c2_025', 'john_05', 8.6), (3, 'c3_027', 'c3_027', 0), (4, 'c4_006', 'c4_006', 0), (4, 'john_10', 'john_10', 0), (5, 'c5_016', 'c5_017', 5), (6, 'c6_005', 'c6_006', 0), (6, 'c6_021', 'john_12', 0), (6, 'john_14', 'c6_026', 0), (6, 'c6_030', 'c6_030', 0)]
def ff(*a): subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)
def plan():
    S = []
    for n in range(1, 7):
        J = json.load(open(f'{CAP}/{n}.json')); V = {}; [V.setdefault(i, (t, d)) for i, t, d in J['vo']]; R = []
        for c, a, b, skip in STOPS:
            if c == n: R.append((max(0, V[a][0] - .5 + skip), min(J['length'], V[b][0] + V[b][1] + 1)))
        t = 0
        for a, b in sorted(R):
            if a - t > 1: S.append((n, t, a, SPEED))
            S.append((n, max(t, a), b, 1)); t = b
        if J['length'] - t > 1: S.append((n, t, J['length'], SPEED))
    return S
CSS = """@font-face{font-family:P;src:url(/assets/fonts/imfell.woff2)}@font-face{font-family:H;font-weight:700;src:url(/assets/fonts/hand_bold.woff2)}body{margin:0;width:1920px;height:1080px;font:400 46px/62px P;color:#E8DFC8;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:26px}h1{font:400 150px/150px P;margin:0}p{margin:0}.h{font:700 92px/100px H}.s{font-size:38px;line-height:52px;color:#CFC3A6}"""
CARDS = {'open': '<h1>I Must Put This Away</h1><p>A playable adaptation of “The Yellow Wall-Paper”<br>by Charlotte Perkins Gilman (1892)</p><p class="s">The whole game in a few minutes</p>',
  'end': '<p>Play it free in your browser</p><p class="h">hironmoy.com/i-must-put-this-away</p><p class="s" style="margin-top:40px">The narrator: Nameera Amin<br>John: Ridwan Islam</p>'}
async def cards():
    sys.path.insert(0, 'tools'); from shoot import serve; from playwright.async_api import async_playwright; port = serve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); p = await b.new_page(viewport=dict(width=1920, height=1080)); await p.goto(f'http://127.0.0.1:{port}/credits.html')
        for k, h in CARDS.items(): await p.set_content(f'<base href="http://127.0.0.1:{port}/"><style>{CSS}body{{background:#2A241C}}</style>{h}'); await p.evaluate('document.fonts.ready'); await p.wait_for_timeout(500); await p.screenshot(path=f'{TMP}/{k}.png')
        await p.set_content(f'<base href="http://127.0.0.1:{port}/"><style>{CSS}body{{display:block;background:none}}div{{position:absolute;left:40px;top:30px;padding:6px 24px 10px;background:#1E1A15;color:#E8DFC8;font-size:44px;line-height:52px}}</style><div>{SPEED} times faster</div>'); await p.evaluate('document.fonts.ready'); await p.wait_for_timeout(500); await p.screenshot(path=f'{TMP}/tag.png', omit_background=True); await b.close()
V = ['-r', FPS, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-threads', '3', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2']
def seg(k, n, a, b, s):
    o = f'{TMP}/s{k:02d}.mov'; d = (b - a) / s; fade = f'afade=t=in:d=0.25,afade=t=out:st={max(0, d - .3):.3f}:d=0.3'
    have = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o], capture_output=True, text=True).stdout.strip()
    if have and have != 'N/A' and abs(float(have) - d) < .1: return o   # kept from an interrupted run
    if s == 1: ff('-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', f'{CAP}/{n}.mp4', '-af', f'volume=9dB,{fade},apad', '-t', f'{d:.3f}', *V, o)
    else:  # neighbouring frames are averaged, so the trembling pencil lines do not flicker; the sound is John's watch and the empty room
        ff('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', f'{CAP}/{n}.mp4', '-i', f'{TMP}/tag.png', '-stream_loop', '-1', '-i', SND + 'watch.mp3', '-stream_loop', '-1', '-i', SND + 'room.mp3', '-filter_complex', f'[0:v]tmix=frames=10,setpts=(PTS-STARTPTS)/{s},fps={FPS}[v];[v][1:v]overlay[o];[2:a]volume=-7dB[w];[3:a]volume=-9dB[r];[w][r]amix=inputs=2:normalize=0,{fade}[a]', '-map', '[o]', '-map', '[a]', '-t', f'{d:.3f}', *V, o)
    return o
def card(k, d):
    o = f'{TMP}/{k}.mov'; ff('-loop', '1', '-t', d, '-i', f'{TMP}/{k}.png', '-stream_loop', '-1', '-i', SND + 'room.mp3', '-vf', f'fade=t=in:d=0.6,fade=t=out:st={d - .6}:d=0.6', '-af', f'volume=-9dB,afade=t=in:d=0.6,afade=t=out:st={d - .8}:d=0.8', '-t', d, *V, o); return o
if __name__ == '__main__':
    S = plan(); real = sum(b - a for _, a, b, s in S if s == 1); T = sum((b - a) / s for _, a, b, s in S); print(f'{len(S)} parts, {real:.0f} s at normal speed, {(T + 11) / 60:.1f} minutes in all')
    if '--plan' in sys.argv: [print(n, f'{a:7.1f} {b:7.1f}  x{s}') for n, a, b, s in S]; sys.exit()
    os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True); asyncio.run(cards())
    with ThreadPoolExecutor(4) as ex: F = list(ex.map(lambda x: seg(x[0], *x[1]), enumerate(S)))
    F = [card('open', 4)] + F + [card('end', 7)]; open(f'{TMP}/all.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in F))
    ff('-f', 'concat', '-safe', '0', '-i', f'{TMP}/all.txt', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', f'{OUT}/I Must Put This Away - timelapse.mp4'); print('written', os.path.getsize(f'{OUT}/I Must Put This Away - timelapse.mp4') // 1048576, 'MB')
