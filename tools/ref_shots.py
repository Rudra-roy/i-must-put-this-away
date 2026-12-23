import sys, asyncio; sys.path.insert(0, 'tools')
from shoot import serve
from playwright.async_api import async_playwright
DAY = "S.tint=[...GREY]; J.up=false; J.el.hidden=true; "
SH = { # name: (beat, js, wait ms)
 'hand_door': ('3.2', DAY + "hand(true)", 900), 'hand_floor': ('6.6', "prop('arm',{img:'john_hand',front:true,x:1150,y:856,s:1.25,r:-.06,a:1}); C.d=700; C.speed=0", 700),
 'woman_wall': ('4.6', DAY + "prop('jhand',{img:'woman_hand',layer:'wall',x:690,y:470,s:.8,a:.95})", 700),
 'strike': ('3.2', "S.tint=[...GREY]; J.el.hidden=false; J.up=true; J.y=0; document.getElementById('text').id='old'; const t=document.createElement('div'); t.id='text'; document.getElementById('old').style.display='none'; document.getElementById('old').after(t); const e=STORY['3.2'].find(e=>e.t&&e.t.some(x=>x.k)); layText(t,e.t).forEach(q=>{q.el?.classList.add('on'); q.strike?.classList.add('done')}); tickOn()", 900),
 'dots': ('3.2', "S.tint=[...GREY]; J.el.hidden=false; J.up=true; J.y=0; document.getElementById('text').style.display='none'; [[170,90],[330,200],[480,110],[610,260],[790,130],[960,220],[1050,90],[260,300]].forEach(([x,y],i)=>{const m=new Image(); m.src=IMG+`dot_${1+i}.webp`; m.style.left=x+'px'; m.style.top=y+'px'; document.getElementById('dots').append(m)})", 700),
 'shoes': ('3.2', DAY + "shoes(true)", 900), 'coat': ('3.2', DAY + "coat(true)", 1200), 'shadow': ('3.2', DAY + "shadow({x:560,y:60,s:.72,a:.72},0)", 700),
 'jennie': ('5.2', DAY + "S.tint=[...HARD]; prop('jennie',{img:'jennie_door',layer:'door',x:1540,y:160,s:.96,clip:[1588,0,230,752],a:1}); L_('door_open',1,0)", 700), 'hem': ('3.2', DAY + "hem(true)", 900),
 'key': ('5.2', DAY + "S.tint=[...HARD]; prop('key',{img:'key',layer:'outside',x:300,y:400,s:.55,a:1,r:.6})", 700),
 'plain': ('1.4', DAY + "S.tint=[...LATE]", 900), 'bars': ('5.2', DAY + "S.tint=[...HARD]; G.figBase=1; S.women=0; G.womenBase=0; G.creepOn=false; figure(1,0)", 900), 'creep': ('6.6', "C.d=1050; C.speed=0", 700)}
async def one(b, port, n, sem):
    async with sem:
        bt, js, ms = SH[n]; p = await b.new_page(viewport=dict(width=1920, height=1080)); p.on('pageerror', lambda e: print(n, 'ERR', str(e)[:200])); await p.goto(f'http://127.0.0.1:{port}/play/?beat={bt}'); await p.wait_for_function('window.__game.beat', timeout=60000); await p.wait_for_timeout(1500)
        await p.evaluate('() => {' + js + '}'); await p.wait_for_timeout(ms)
        await p.screenshot(path=f'build/ref/{n}.png'); await p.close(); print(n, end=' ')
async def main():
    port = serve(); sem = asyncio.Semaphore(4)
    async with async_playwright() as pw: b = await pw.chromium.launch(); await asyncio.gather(*[one(b, port, n, sem) for n in (sys.argv[1:] or SH)]); await b.close()
asyncio.run(main())
