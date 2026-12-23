"""Every handwritten line must fit the four rows of its page, in the frame it is written in."""
import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
JS = """() => { const bad = [], t = $('text'); J.el.hidden = false; J.up = true; J.y = 0; let n = 0, most = 0; for (const [b, es] of Object.entries(STORY)) { const c = +b.split('.')[0], k = +b.split('.')[1]; if (c === 6 && k > 5) continue;
  const m = c < 5 ? [1010] : c === 5 ? [1010, 990, 812, 800] : [800, 756]; for (const w of m) for (const e of es) if (e.t) { t.className = w < 900 ? 'narrow' : ''; t.style.width = w + 'px'; layText(t, e.t); const r = new Set([...t.querySelectorAll('span')].filter(s => s.textContent.trim()).map(s => Math.round(s.getBoundingClientRect().bottom / 8))).size; n++; most = Math.max(most, r); if (r > 4) bad.push([b, w, r, t.textContent.slice(0, 40)]); } } return { n, most, bad }; }"""
async def main():
    port = serve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); p = await b.new_page(viewport=dict(width=1920, height=1080)); await p.goto(f'http://127.0.0.1:{port}/play/?beat=1.1'); await p.wait_for_function('window.__ready'); await p.evaluate("document.fonts.load('47px Hand')"); r = await p.evaluate(JS); await b.close(); print(r); assert r['most'] > 1, 'the page was hidden, nothing measured'; sys.exit(bool(r['bad']))
asyncio.run(main())
