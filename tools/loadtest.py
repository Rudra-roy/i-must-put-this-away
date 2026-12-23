"""The loading screen: it shows progress, holds the player back until all is here, and after it the game needs nothing more: the server is switched off and the whole game is played."""
import sys, asyncio, threading, functools, http.server, time
from playwright.async_api import async_playwright
bad = []; asked = []
def ok(n, c, x=''): print('ok  ' if c else 'FAIL', n, x, flush=True); c or bad.append(n)
class H(http.server.SimpleHTTPRequestHandler):
    slow = 0
    def log_message(s, *a): pass
    def end_headers(s): s.send_header('Cache-Control', 'max-age=14400'); super().end_headers()
    def do_GET(s):
        asked.append(s.path)
        if '/assets/' in s.path and not s.path.endswith(('.json', '.woff2', '.png')): time.sleep(H.slow)
        try: super().do_GET()
        except (BrokenPipeError, ConnectionResetError): pass
async def main():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory='site')); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{s.server_port}/play/'
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); c = await b.new_context(viewport=dict(width=1280, height=720)); p = await c.new_page(); lost = []; p.on('requestfailed', lambda r: lost.append(r.url)); p.on('pageerror', lambda e: ok('no error', False, str(e)[:200]))
        H.slow = .25; await p.goto(U + '?auto=60&speed=14', wait_until='commit'); await p.wait_for_function("parseInt(document.getElementById('loadN')?.textContent) > 25", timeout=60000); await p.screenshot(path='build/shots/loading.png'); await p.mouse.click(600, 400); await p.keyboard.press('Space')
        ok('the game waits for the loading screen', await p.evaluate("!window.__ready && document.getElementById('title').hidden"), await p.inner_text('#loadN')); await p.wait_for_function('window.__ready', timeout=90000); ok('the loading screen goes away', not await p.query_selector('#loading'))
        n = len(asked); s.shutdown(); s.server_close(); await p.wait_for_function('window.__done', timeout=200000); left = sorted({u.split('/')[-1] for u in lost}); ok('the whole game plays with the server switched off', not left and len(asked) == n, left or f'{n} files fetched'); no = await p.evaluate("Object.entries(A.buf).length"); ok('sounds were ready', no > 100, no); await b.close()
    print('PASS' if not bad else 'FAIL'); sys.exit(bool(bad))
asyncio.run(main())
