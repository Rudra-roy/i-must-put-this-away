"""Look at the game. python3 tools/shoot.py OUTDIR 'beat=1.2&auto=300&speed=4' 0.5,2,5 [clicks]
Serves site/ on a free port, opens play/ with the query, saves a still at each time (seconds), prints errors."""
import sys, asyncio, threading, http.server, functools, os
from playwright.async_api import async_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
def serve():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory='site')); threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_port
async def shoot(b, port, out, q, times, size=(1280, 720)):
    p = await b.new_page(viewport=dict(width=size[0], height=size[1])); err = []
    p.on('console', lambda m: m.type in ('error', 'warning') and err.append(m.text[:200])); p.on('pageerror', lambda e: err.append('PAGEERROR ' + str(e)[:400]))
    await p.goto(f'http://127.0.0.1:{port}/play/?{q}'); await p.wait_for_function('window.__ready', timeout=30000); t0 = asyncio.get_event_loop().time(); tag = q.split('&')[0].replace('=', '_')
    for t in times:
        await asyncio.sleep(max(0, t - (asyncio.get_event_loop().time() - t0))); f = f'{out}/{tag}_{t:05.1f}.png'; await p.screenshot(path=f)
        print(tag, t, await p.evaluate('[__game.beat, __game.at, __game.J.y|0].join(" ")'))
    print(tag, 'errors:', sorted(set(err)) or 'none'); await p.close()
async def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); port = serve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        await asyncio.gather(*[shoot(b, port, out, sys.argv[i], [float(x) for x in sys.argv[i + 1].split(',')]) for i in range(2, len(sys.argv) - 1, 2)]); await b.close()
def sheet(out, cols=3, w=640):
    from PIL import Image; import glob; f = sorted(glob.glob(out + '/*.png')); I = [Image.open(x).convert('RGB').resize((w, w * 9 // 16)) for x in f if 'sheet' not in x]
    s = Image.new('RGB', (w * cols, w * 9 // 16 * -(-len(I) // cols))); [s.paste(im, (i % cols * w, i // cols * w * 9 // 16)) for i, im in enumerate(I)]; s.save(out + '/sheet.png')
if __name__ == '__main__': asyncio.run(main()); sheet(sys.argv[1])
