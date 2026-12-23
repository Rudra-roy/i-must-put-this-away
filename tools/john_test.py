"""Every line John speaks must be heard to its end in the game, with its caption on screen. Real time, five beats at once: python3 tools/john_test.py [--slow]
--slow: every picture and sound takes 20 seconds to arrive, as the real site can when its cache is empty."""
import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
BEATS = {'1.2': 1, '1.3': 1, '1.6': 1, '2.3': 1, '2.5': 1, '3.2': 1, '3.3': 1, '3.4': 1, '4.3': 1, '4.4': 2, '5.1': 1, '6.7': 2, '6.8': 1}
JS = """() => { window.__v = []; const f = sfx; sfx = async (n, o) => { const v = await f(n, o); if (v && n.startsWith('vo/john')) { const r = { n, dur: v.dur, t0: performance.now(), cap: '' }; __v.push(r); setTimeout(() => r.cap = $('slip').classList.contains('on') ? $('slip').textContent : '', v.dur * 1000 - 150); const st = v.stop; v.stop = (...a) => { r.stop ??= (performance.now() - r.t0) / 1000; return st.apply(v, a); }; } return v; }; }"""
SLOW = '--slow' in sys.argv
if SLOW: BEATS = {k: BEATS[k] for k in ('1.2', '2.3', '3.2', '6.7', '6.8')}
async def late(route): await asyncio.sleep(20); await route.continue_()
async def main():
    port = serve(); port = port if isinstance(port, int) else port[1]; sem = asyncio.Semaphore(5); bad = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        async def one(beat, n):
            async with sem:
                p = await b.new_page(viewport=dict(width=960, height=540)); SLOW and await p.route('**/assets/**', late); await p.goto(f'http://127.0.0.1:{port}/play/?beat={beat}&auto=300', timeout=90000); await p.wait_for_function('window.__ready', timeout=150000); await p.evaluate('soundOn()'); await p.evaluate(JS)
                try: await p.wait_for_function(f'__v.length >= {n} && performance.now() - __v[{n - 1}].t0 > __v[{n - 1}].dur * 1000 + 100', timeout=150000)
                except Exception as e: print('FAIL', beat, 'not heard', str(e)[:80], flush=True); await p.close(); return 1
                r = (await p.evaluate('__v'))[:n]; await p.close(); f = 0
                for v in r: ok = v['cap'] and (v.get('stop') is None or v['stop'] > v['dur'] - .1); f += not ok; print('ok  ' if ok else 'FAIL', beat, v['n'][3:], f"{v['dur']:.2f}s", 'stopped %.2f' % v['stop'] if v.get('stop') else '', '|', v['cap'], flush=True)
                return f
        bad = sum(await asyncio.gather(*(one(*i) for i in BEATS.items()))); await b.close()
    print('John:', 'PASS' if not bad else f'{bad} FAILED'); sys.exit(bool(bad))
asyncio.run(main())
