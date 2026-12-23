"""The hints appear when they are needed and go away; the help card opens, closes and never turns a page."""
import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
bad = []
def ok(n, c, x=''): print('ok  ' if c else 'FAIL', n, x); c or bad.append(n)
async def main():
    U = f'http://127.0.0.1:{serve()}/play/'; tick = "() => document.getElementById('tick').classList.contains('on')"; H = "() => { const h = document.getElementById('hint'); return h.classList.contains('on') ? h.textContent : ''; }"
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); gate = asyncio.Semaphore(4)
        async def page(q): p = await b.new_page(viewport=dict(width=1280, height=720)); p.on('pageerror', lambda e: ok('no error', False, str(e)[:160])); await p.goto(U + q, timeout=60000); await p.wait_for_function('window.__ready', timeout=60000); return p
        async def says(p, t, name, ms=60000, shot=None):
            try: await p.wait_for_function(f"t => ({H})().includes(t)", arg=t, timeout=ms); ok(name, True)
            except Exception: ok(name, False, repr(await p.evaluate(H)))
            if shot: await p.wait_for_timeout(450); await p.screenshot(path=f'build/shots/hint_{shot}.png')
        async def first():
            async with gate:
                p = await page(''); await p.screenshot(path='build/shots/hint_title.png'); await p.click('#helpBtn'); ok('help opens on the title page', await p.is_visible('#help')); await p.keyboard.press('Escape'); ok('Escape closes it', not await p.is_visible('#help')); await p.wait_for_timeout(600); await p.mouse.click(200, 600); await says(p, 'Click anywhere', 'first line says click to go on', shot='first')
                at = await p.evaluate('__game.at'); await p.click('#helpBtn'); await p.wait_for_timeout(200); await p.screenshot(path='build/shots/hint_help.png'); await p.mouse.click(640, 400); await p.keyboard.press('ArrowRight'); await p.wait_for_timeout(200); ok('help card does not turn the page', await p.evaluate('__game.at') == at and not await p.is_visible('#help'), f'line {at}'); await p.mouse.click(400, 300); await p.wait_for_timeout(500); ok('hint goes after a click', not await p.evaluate(H)); ok('and the game goes on', await p.evaluate('__game.at') == at + 1)
        async def key():
            async with gate: p = await page(''); await p.keyboard.press('Space'); await p.wait_for_timeout(900); ok('Space opens the notebook', not await p.is_visible('#title'))
        async def corner():
            async with gate:
                p = await page('?beat=1.2&speed=3')
                for _ in range(3): await p.wait_for_function(tick, timeout=60000); await p.keyboard.press('Space'); await p.wait_for_timeout(250)
                await says(p, 'folded corner', 'page corner is explained')
        async def run(q, t, name, shot=None, clicks=0):
            async with gate:
                p = await page(q)
                if clicks: # keep clicking, as an impatient player would, until the hint answers
                    await p.wait_for_function("b => __game.beat === b", arg=q[6:9], timeout=60000)
                    for _ in range(80):
                        await p.mouse.click(500, 300); await p.wait_for_timeout(250)
                        if t in await p.evaluate(H): break
                await says(p, t, name, shot=shot)
        async def still():
            async with gate: p = await page('?beat=5.4&speed=2'); await p.evaluate('Hint.n = 9'); await says(p, 'keep still', 'keeping still is explained')
        await asyncio.gather(first(), key(), corner(), still(), run('?beat=6.2&speed=2', 'pull the paper', 'tearing is explained', 'tear'), run('?beat=2.6&speed=2', 'cannot write', 'the dots are explained', 'dots'), run('?beat=3.2', 'hurried', 'she cannot be hurried', clicks=True), run('?beat=3.1', 'ait', 'clicking too early is answered', clicks=True), run('?beat=6.6&speed=2', 'Click anywhere', 'writing on the wall', 'wall')); await b.close()
    print('PASS' if not bad else 'FAIL: ' + ', '.join(bad)); sys.exit(bool(bad))
asyncio.run(main())
