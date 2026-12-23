"""Lines John interrupts: her recorded voice must reach its last word before the notebook goes, and must then stop."""
import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
JS = """() => { window.__v = []; const f = sfx; sfx = async (n, o) => { const v = await f(n, o); if (v && n.startsWith('vo/')) { const r = { n, dur: v.dur, t0: performance.now() }; __v.push(r); const st = v.stop; v.stop = (...a) => { r.stop ??= (performance.now() - r.t0) / 1000; return st.apply(v, a); }; } return v; }; }"""
async def one(b, port, beat, vid):
    p = await b.new_page(viewport=dict(width=1280, height=720)); await p.add_init_script("Object.defineProperty(window, '__ready', { get() { return this.__r; }, set(v) { this.__r = v; soundOn(); (" + JS + ")(); } });"); await p.goto(f'http://127.0.0.1:{port}/play/?beat={beat}&auto=300'); await p.wait_for_function('window.__ready'); await p.wait_for_function(f"__v.some(v => v.n === 'vo/{vid}' && v.stop)", timeout=90000); r = await p.evaluate(f"__v.find(v => v.n === 'vo/{vid}')"); ok = -.35 < r['stop'] - r['dur'] < .3; print('ok  ' if ok else 'FAIL', vid, f"line {r['dur']:.2f}s, taken away at {r['stop']:.2f}s"); return ok
async def main():
    port = serve()
    async with async_playwright() as pw: b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); R = await asyncio.gather(one(b, port, '1.6', 'c1_031'), one(b, port, '2.5', 'c2_025'), one(b, port, '3.4', 'c3_014'), one(b, port, '4.4', 'c4_012')); await b.close(); sys.exit(not all(R))
asyncio.run(main())
