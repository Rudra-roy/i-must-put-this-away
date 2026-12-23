"""Records the game being played, picture and sound, into site/video/playthrough.mp4 (and poster.webp).
python3 tools/capture.py [chapters e.g. 123456]    Each chapter is recorded in real time, three at once, then joined.
The Full HD recordings of the chapters stay in build/capture, with N.json saying when each beat and voice starts; tools/timelapse.py uses them."""
import sys, asyncio, base64, os, subprocess, shutil, json
sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
W, H, FPS, TMP = 1920, 1080, 24, 'build/capture'
LEVEL = 'volume=8dB,aresample=192000,alimiter=limit=0.5:attack=5:release=120:level=false,aresample=48000'   # the quiet room stays quiet, but can be heard on a laptop
def poster():
    from PIL import Image
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '700', '-i', 'site/video/playthrough.mp4', '-frames:v', '1', 'build/poster.png'], check=True); Image.open('build/poster.png').convert('RGB').save('site/video/poster.webp', quality=82)
REC = """async () => { window.__vo = []; const f0 = sfx; sfx = async (n, o) => { const v = await f0(n, o); if (v && n.startsWith('vo/')) __vo.push([n.slice(3), Date.now() / 1000, v.dur]); return v; };
  await soundOn(); const d = A.ctx.createMediaStreamDestination(); A.master.connect(d); const r = window.__rec = new MediaRecorder(d.stream, {mimeType: 'audio/webm;codecs=opus', audioBitsPerSecond: 160000}); window.__chunks = [];
  r.ondataavailable = e => __chunks.push(e.data); const t = new Promise(ok => r.onstart = () => ok(Date.now() / 1000)); r.start(1000); return t; }"""
STOP = """async () => { await new Promise(ok => { __rec.onstop = ok; __rec.stop(); }); const b = new Uint8Array(await new Blob(__chunks).arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(s); }"""
async def chapter(pw, port, n, gate):
    async with gate:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])   # a browser each: they do not wait for one another
        d = f'{TMP}/{n}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); cx = await b.new_context(viewport=dict(width=W, height=H)); p = await cx.new_page(); err = []; p.on('pageerror', lambda e: err.append(str(e)[:200]))
        await p.goto(f'http://127.0.0.1:{port}/play/?ch={n}&auto=1500'); await p.wait_for_function('window.__ready'); a0 = await p.evaluate(REC); frames = []; cdp = await cx.new_cdp_session(p)
        def on(e):
            f = f'{d}/{len(frames):06d}.jpg'; open(f, 'wb').write(base64.b64decode(e['data'])); frames.append((e['metadata']['timestamp'], f)); asyncio.ensure_future(cdp.send('Page.screencastFrameAck', dict(sessionId=e['sessionId'])))
        cdp.on('Page.screencastFrame', on); await cdp.send('Page.startScreencast', dict(format='jpeg', quality=88, maxWidth=W, maxHeight=H))
        while True:
            await asyncio.sleep(.25); c = await p.evaluate("[+__game.beat.split('.')[0] || 0, !!window.__done]")
            if c[0] > n or c[1]: break
        if n == 6: await asyncio.sleep(12)
        await cdp.send('Page.stopScreencast'); t1 = await p.evaluate('Date.now() / 1000'); log = await p.evaluate('({beats: __beats.map(([b, t]) => [b, (performance.timeOrigin + t) / 1000]), vo: __vo})'); open(f'{d}/a.webm', 'wb').write(base64.b64decode(await p.evaluate(STOP))); await cx.close(); await b.close()
        t0 = frames[0][0]; json.dump(dict(beats=[[b, round(t - t0, 2)] for b, t in log['beats']], vo=[[i, round(t - t0, 2), round(u, 2)] for i, t, u in log['vo']], length=round(t1 - t0, 2)), open(f'{TMP}/{n}.json', 'w')); ts = [f[0] for f in frames] + [max(t1, frames[-1][0] + .05)]
        with open(f'{d}/list.txt', 'w') as o:
            for i, (t, f) in enumerate(frames): o.write(f"file '{os.path.abspath(f)}'\nduration {max(.001, ts[i + 1] - t):.4f}\n")
        gap = max(b - a for a, b in zip(ts, ts[1:])); off = a0 - t0; print(f'chapter {n}: {t1 - t0:.0f}s, {len(frames)} frames ({len(frames) / (t1 - t0):.1f}/s), longest gap {gap:.2f}s, errors {err or "none"}', flush=True)
        cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', *(['-ss', f'{-off:.3f}'] if off < 0 else ['-itsoffset', f'{off:.3f}']), '-i', f'{d}/a.webm', '-map', '0:v', '-map', '1:a', '-t', f'{t1 - t0:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', f'{TMP}/{n}.mp4']
        pr = await asyncio.create_subprocess_exec(*cmd); await pr.wait(); [os.remove(f) for _, f in frames]; return t1 - t0
async def main():
    which = [int(c) for c in (sys.argv[1] if len(sys.argv) > 1 else '123456')]; os.makedirs(TMP, exist_ok=True); port = serve(); gate = asyncio.Semaphore(3)
    async with async_playwright() as pw:
        L = await asyncio.gather(*[chapter(pw, port, n, gate) for n in which])
    print(f'total {sum(L) / 60:.1f} minutes')
    if len(which) == 6:
        open(f'{TMP}/all.txt', 'w').write(''.join(f"file '{n}.mp4'\n" for n in which)); os.makedirs('site/video', exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/all.txt', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '34', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-af', LEVEL, '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', 'site/video/playthrough.mp4'], check=True); poster(); print(os.path.getsize('site/video/playthrough.mp4') // 1048576, 'MB')
if __name__ == '__main__': asyncio.run(main())
