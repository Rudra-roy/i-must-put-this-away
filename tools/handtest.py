"""Things a real player does: stop, turn back, refresh, use the keyboard, mute. python3 tools/handtest.py"""
import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
bad = []
def ok(name, v, note=''): print('ok  ' if v else 'FAIL', name, note); v or bad.append(name)
async def main():
    port = serve(); U = f'http://127.0.0.1:{port}/play/'
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        async def page(q, **k):
            c = await b.new_context(viewport=dict(width=1280, height=720), **k); p = await c.new_page(); p.on('pageerror', lambda e: ok('no error', False, str(e)[:200])); await p.goto(U + q); await p.wait_for_function('window.__ready'); return p
        tick = "() => document.getElementById('tick').classList.contains('on')"; text = "[...document.querySelectorAll('#text .on')].map(x => x.textContent).join('')"
        async def still():
            p = await page('?beat=4.6&speed=2'); await p.wait_for_function(tick, timeout=60000); a = await p.evaluate('idle.lvl'); await p.wait_for_function('idle.lvl > .78', timeout=30000); m = await p.evaluate('idle.lvl'); f = await p.evaluate('L.wp_fig_back.a'); await p.mouse.click(600, 600); await p.wait_for_timeout(900); z = await p.evaluate('idle.lvl')
            ok('wall comes forward when she stops', a < .05 and m > .75 and z < .1, f'{a:.2f} -> {m:.2f} (figure {f:.2f}) -> {z:.2f} after a click')
        async def women():
            p = await page('?beat=5.4&speed=2'); await p.wait_for_function(tick, timeout=60000); a = await p.evaluate('S.women'); await p.wait_for_timeout(9500); m = await p.evaluate('S.women'); ok('women gather in chapter 5', m > a + .2, f'{a:.2f} -> {m:.2f}')
        async def back():
            p = await page('?beat=1.2&speed=2')
            for _ in range(2): await p.wait_for_function(tick, timeout=60000); await p.keyboard.press('Space'); await p.wait_for_timeout(300)
            await p.wait_for_function(tick, timeout=60000); three = await p.evaluate(text); await p.keyboard.press('ArrowLeft'); await p.wait_for_timeout(200); two = await p.evaluate(text); await p.click('#corner'); await p.wait_for_timeout(200); one = await p.evaluate(text)
            ok('page corner turns back in chapter 1', one.startswith('I have never been') and two != three, f'"{one[:34]}" / "{two[:24]}"')
            for _ in range(3): await p.keyboard.press('Enter'); await p.wait_for_timeout(500)
            ok('and forward again', await p.evaluate('__game.at') == 4, 'at line ' + str(await p.evaluate('__game.at')))
        async def noback():
            p = await page('?beat=2.2&speed=2'); await p.wait_for_function(tick, timeout=60000); a = await p.evaluate(text); vis = await p.is_visible('#corner'); await p.keyboard.press('ArrowLeft'); await p.wait_for_timeout(200); ok('no way back in chapter 2', not vis and a == await p.evaluate(text))
        async def title():
            p = await page(''); vis = await p.is_visible('#open'); await p.keyboard.press('Tab'); 
            for _ in range(4):
                if await p.evaluate("document.activeElement.id") == 'open': break
                await p.keyboard.press('Tab')
            await p.keyboard.press('Enter'); await p.wait_for_timeout(700); ok('title opens from the keyboard', vis and not await p.is_visible('#open') and await p.evaluate('A.ctx.state') == 'running'); await p.keyboard.press('m'); await p.wait_for_timeout(300); ok('m mutes', await p.evaluate('A.master.gain.value') < .05)
            await p.evaluate("sessionStorage.setItem('yw_ch', 3)"); await p.reload(); await p.wait_for_function('window.__ready'); await p.click('#open'); await p.wait_for_function("window.__game.beat", timeout=30000); ok('refresh restarts the chapter', await p.evaluate('__game.beat') == '3.1', await p.evaluate('__game.beat'))
        async def calm():
            p = await page('?beat=5.4', reduced_motion='reduce'); i = await p.evaluate('boilI'); await p.wait_for_timeout(1500); ok('reduced motion stops the trembling', await p.evaluate('CALM && boilI') == i)
        two = asyncio.Semaphore(2)     # two pages at a time: more than that starves the animation on a busy computer
        async def turn(f):
            async with two: await f()
        await still(); await asyncio.gather(*(turn(f) for f in (women, back, noback, title, calm))); await b.close()
    print('PASS' if not bad else 'FAIL: ' + ', '.join(bad)); sys.exit(bool(bad))
asyncio.run(main())
