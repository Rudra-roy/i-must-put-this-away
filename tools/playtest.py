"""Plays the whole game by script and checks it. python3 tools/playtest.py [speed]
Three runs: first time (she waits in 4.5), first time (she clicks in 4.5), and a second playthrough."""
import sys, asyncio, json
sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
STORY = json.load(open('site/play/story.json')); SPEED = sys.argv[1] if len(sys.argv) > 1 else '14'
async def play(b, port, name, q, second=False):
    cx = await b.new_context(viewport=dict(width=1280, height=720)); p = await cx.new_page(); err = []
    p.on('pageerror', lambda e: err.append('PAGEERROR ' + str(e)[:300])); p.on('console', lambda m: m.type in ('error', 'warning') and err.append(m.text[:140]))
    await p.add_init_script("window.__seen=[];" + ("localStorage.setItem('yw_second','1');" if second else ''))
    await p.goto(f'http://127.0.0.1:{port}/play/?speed={SPEED}&auto=350&{q}'); last, still = None, 0
    await p.evaluate("""() => { new MutationObserver(() => { const t = document.getElementById('live').textContent; if (t) __seen.push(t); }).observe(document.getElementById('live'), {childList: true, characterData: true, subtree: true}); }""")
    while True:
        await asyncio.sleep(1); s = await p.evaluate("window.__game ? [__game.beat, __game.at, !!window.__done] : ['',0,false]")
        if s[2]: break
        still = still + 1 if s == last else 0; last = s
        if still > 45: err.append(f'STUCK at {s}'); break
    seen = await p.evaluate('__seen'); beats = [x[0] for x in await p.evaluate('window.__beats || []')]; stored = await p.evaluate("localStorage.getItem('yw_second')")
    branch = 'clicked' if 'branch=click' in q else 'waited'; words = lambda tk: ''.join(t.get('s', '') for t in tk).strip(); want = []
    for bt in STORY:
        for e in STORY[bt]:
            if e.get('if') and e['if'] != branch: continue
            want.append('John: ' + e['text'] if 'j' in e else words(e['replay'] if second and e.get('replay') else e['t']))
    silent = [w for w in want if w not in seen]
    ok = beats == list(STORY) and not silent and not [e for e in err if 'PAGEERROR' in e or 'STUCK' in e] and stored == '1'
    print(('PASS ' if ok else 'FAIL ') + name, f'{len(beats)}/{len(STORY)} beats, {len(want) - len(silent)}/{len(want)} lines shown'); [print('   not shown:', x[:90]) for x in silent[:8]]; [print('  ', x) for x in sorted(set(err))[:12] if 'missing picture' not in x and '404' not in x]
    m = [x for x in set(err) if 'missing picture' in x]; m and print('   missing pictures:', len(m)); await cx.close(); return ok
async def main():
    port = serve()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        r = await asyncio.gather(play(b, port, 'first, waits', 'a=1'), play(b, port, 'first, clicks', 'branch=click'), play(b, port, 'second playthrough', 'a=2', True)); await b.close(); return all(r)
if __name__ == '__main__': sys.exit(0 if asyncio.run(main()) else 1)
