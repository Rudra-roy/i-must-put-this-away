"""Plays chapter 6 from the takeover and measures every line written on the wall against the bare plaster it is given."""
import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
JS = """() => { window.__w = []; const el = $('wallText'), f0 = openGap; let g = null; new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(p => setTimeout(() => { const s = [parseFloat(p.style.left) - 14, parseFloat(p.style.top) - 6]; const right = Math.max(...[...p.querySelectorAll('span')].filter(q => q.textContent.trim()).map(q => q.offsetLeft + q.offsetWidth)); const slot = SLOTS.find(q => q[0] === s[0] && q[1] === s[1]); __w.push([p.textContent.slice(0, 34), p.className, p.offsetHeight, slot ? slot[3] : null, p.offsetWidth, Math.round(right)]); }, 0)))).observe(el, { childList: true }); }"""
async def one(b, port, beat, shot):
    p = await b.new_page(viewport=dict(width=1920, height=1080)); await p.goto(f'http://127.0.0.1:{port}/play/?beat={beat}&auto=500&speed=4'); await p.wait_for_function('window.__ready'); await p.evaluate(JS)
    try: await p.wait_for_function(f"window.__done || +__game.beat.split('.')[1] > {beat.split('.')[1]}", timeout=70000)
    except Exception as e: print('stopped early', beat, str(e)[:80])
    await p.screenshot(path=f'build/shots/wall{shot}.png'); return await p.evaluate('__w')
async def main():
    port = serve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); R = await asyncio.gather(*[one(b, port, f'6.{k}', k) for k in (6, 7, 8, 9)]); await b.close()
    L = [x for r in R for x in r]; bad = [x for x in L if (x[3] and x[2] > x[3]) or x[5] > x[4] + 4]; print(len(L), 'wall lines'); [print(' ', x) for x in L]; print('TOO BIG:' if bad else 'all fit', bad or ''); sys.exit(bool(bad) or len(L) < 15)
asyncio.run(main())
