import asyncio
from playwright.async_api import async_playwright
W='/home/claude/work/gta'; P='/home/claude/work/p1'
F='file:///home/claude/work/node/node_modules/@fontsource'
CSS=f"""
@font-face{{font-family:Pac;src:url({F}/pacifico/files/pacifico-latin-400-normal.woff2)}}
@font-face{{font-family:Anton;src:url({F}/anton/files/anton-latin-400-normal.woff2)}}
@font-face{{font-family:Raj;font-weight:600;src:url({F}/rajdhani/files/rajdhani-latin-600-normal.woff2)}}
@font-face{{font-family:Raj;font-weight:700;src:url({F}/rajdhani/files/rajdhani-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;position:relative}}
.ab{{position:absolute}} .cx{{left:0;right:0;text-align:center}}
.grad{{background:linear-gradient(180deg,#FFD36B 0%,#FF8A5B 45%,#FF4F9A 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.gold{{background:linear-gradient(180deg,#FFF3B0 0%,#FFD34D 45%,#E8A21A 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.sh{{filter:drop-shadow(0 0 3px #000) drop-shadow(0 6px 0 rgba(0,0,0,.85)) drop-shadow(0 0 26px rgba(255,80,160,.55))}}
.shk{{filter:drop-shadow(3px 0 0 #000) drop-shadow(-3px 0 0 #000) drop-shadow(0 3px 0 #000) drop-shadow(0 -3px 0 #000) drop-shadow(0 8px 14px rgba(0,0,0,.6))}}
.raj{{font-family:Raj;font-weight:700}}
.sub{{font:700 52px/1.15 Raj;color:#fff;text-shadow:0 0 4px #000,0 0 4px #000,0 3px 6px #000}}
.y{{color:#FFD34D}} .p{{color:#FF6FB5}}
"""
O={}
O['load_title']="""
<div class="ab cx" style="top:735px"><div style="display:inline-block;background:rgba(10,6,30,.55);padding:26px 50px 34px;border-top:3px solid #FF6FB5;border-bottom:3px solid #FFB35C;backdrop-filter:blur(2px)">
<div class="raj" style="font-size:34px;letter-spacing:.55em;color:#fff;padding-left:.55em">WOLVERHAMPTON</div>
<div class="sh"><div class="grad" style="font:150px/1.25 Pac;margin-top:-6px">The Builder's</div></div>
<div class="sh"><div class="grad" style="font:150px/0.95 Anton;letter-spacing:.06em;margin-top:-10px">ARMS</div></div>
<div class="raj" style="font-size:32px;letter-spacing:.4em;color:#FFD34D;padding-left:.4em;margin-top:14px">MIXED GRILL EDITION</div></div></div>
<div class="ab" style="left:50px;top:1440px;width:700px;background:rgba(0,0,0,.6);border-left:5px solid #FFD34D;padding:16px 22px">
<div class="raj" style="font-size:30px;color:#fff;line-height:1.25"><span class="y">TIP:</span> The Mixed Grill is best shared.<br>Nobody ever shares it.</div></div>
<div class="ab raj" style="right:150px;top:1468px;font-size:30px;letter-spacing:.3em;color:#fff;text-shadow:0 2px 6px #000">LOADING</div>"""
O['spinner']="""<svg class=ab style="left:0;top:0" width=90 height=90 viewBox="0 0 90 90"><circle cx=45 cy=45 r=34 fill=none stroke="rgba(255,255,255,.25)" stroke-width=9 /><path d="M45 11 A34 34 0 0 1 79 45" fill=none stroke="#fff" stroke-width=9 stroke-linecap=round /></svg>"""
def phone(n):
    b1='<div style="align-self:flex-start;background:#2c2c3a;color:#fff;border-radius:22px 22px 22px 6px;padding:16px 20px;font:600 31px/1.2 Raj;max-width:290px">Mixed grill\'s on the fire. 🔥</div>'
    b2='<div style="align-self:flex-start;background:#2c2c3a;color:#fff;border-radius:22px 22px 22px 6px;padding:16px 20px;font:600 31px/1.2 Raj;max-width:290px">Get here. Now.</div>' if n>1 else ''
    return f"""<div class=ab style="left:600px;top:760px;width:400px;height:760px;border-radius:52px;background:#0d0d12;border:3px solid #3a3a48;box-shadow:0 20px 50px rgba(0,0,0,.7)">
<div style="position:absolute;inset:16px;border-radius:38px;overflow:hidden;background:linear-gradient(180deg,#1b1032,#3a1747 55%,#7a2a55)">
<div class=raj style="display:flex;justify-content:space-between;padding:16px 26px 0;color:#fff;font-size:24px"><span>18:30</span><span>▮▮▮ 5G</span></div>
<div style="display:flex;align-items:center;gap:14px;padding:22px 22px 18px;border-bottom:1px solid rgba(255,255,255,.15)">
<div style="width:62px;height:62px;border-radius:50%;background:#0B1A4A;border:2px solid #FFD34D;display:flex;align-items:center;justify-content:center"><img src="file://{P}/../menu2/a/B.png" style="width:40px"></div>
<div><div class=raj style="color:#fff;font-size:32px;line-height:1">THE KITCHEN</div><div class=raj style="color:#FF9CCB;font-size:22px">The Builder's Arms</div></div></div>
<div style="display:flex;flex-direction:column;gap:14px;padding:24px 18px">{b1}{b2}</div></div></div>"""
O['phone1']=phone(1); O['phone2']=phone(2)
O['mission']="""<div class="ab cx" style="top:720px">
<div class=raj style="font-size:40px;letter-spacing:.5em;color:#fff;padding-left:.5em;text-shadow:0 0 6px #000,0 3px 8px #000">NEW MISSION</div>
<div class=shk><div class=gold style="font:170px/1 Anton;letter-spacing:.02em;margin-top:8px">THE MIXED</div></div>
<div class=shk><div class=gold style="font:170px/1 Anton;letter-spacing:.02em">GRILL</div></div></div>"""
def sub(html,top=1240): return f'<div class="ab cx sub" style="top:{top}px;padding:0 70px">{html}</div>'
O['sub1']=sub('Get to <span class=y>The Builder\'s Arms</span>.')
O['sub2']=sub('<span class=p>Kitchen:</span> Every table in Wolverhampton<br>wants one of these.',1215)
O['hud']="""<svg class=ab style="left:46px;top:1340px" width=330 height=250 viewBox="0 0 330 250">
<defs><clipPath id=c><rect x=4 y=4 width=322 height=206 rx=18 /></clipPath></defs>
<rect x=0 y=0 width=330 height=214 rx=20 fill="rgba(0,0,0,.55)"/>
<g clip-path=url(#c)><rect x=4 y=4 width=322 height=206 fill="#1d2a3a" opacity=.92 />
<g stroke="#5d6f86" stroke-width=7 fill=none opacity=.9><path d="M-10 60 L340 40"/><path d="M-10 150 L340 170"/><path d="M80 -10 L60 230"/><path d="M220 -10 L250 230"/><path d="M-10 105 L340 110" stroke-width=4 /><path d="M150 -10 L160 230" stroke-width=4 /></g>
<rect x=95 y=70 width=45 height=30 fill="#2a3a4e"/><rect x=175 y=120 width=55 height=40 fill="#2a3a4e"/><rect x=20 y=170 width=40 height=30 fill="#2a3a4e"/>
<path d="M155 180 L158 108 L235 112 L245 60" stroke="#C04CFF" stroke-width=9 fill=none stroke-linejoin=round />
</g>
<circle cx=245 cy=55 r=21 fill="#0B1A4A" stroke="#FFD34D" stroke-width=4 /><text x=245 y=65 text-anchor=middle font-family="Anton" font-size=28 fill="#FFD34D">B</text>
<path d="M155 168 L145 192 L155 186 L165 192 Z" fill="#fff" stroke="#000" stroke-width=1.5 />
<rect x=0 y=224 width=200 height=12 rx=3 fill="rgba(0,0,0,.6)"/><rect x=2 y=226 width=170 height=8 rx=2 fill="#58c95b"/>
<rect x=208 y=224 width=122 height=12 rx=3 fill="rgba(0,0,0,.6)"/><rect x=210 y=226 width=95 height=8 rx=2 fill="#4aa3ff"/></svg>"""
def stars(k):
    s=''
    for i in range(5):
        x=1010-i*64
        on = i<k
        s+=f'<path transform="translate({x-30},235)" d="M30 2 L37 22 L58 22 L41 35 L47 56 L30 43 L13 56 L19 35 L2 22 L23 22 Z" fill="{"#fff" if on else "rgba(0,0,0,.35)"}" stroke="{"#000" if on else "rgba(255,255,255,.45)"}" stroke-width="3"/>'
    return f'<svg class=ab style="left:0;top:0" width=1080 height=320>{s}</svg>'
for k in range(6): O[f'stars{k}']=stars(k)
def pick(t):
    return f"""<div class=ab style="left:46px;top:300px;background:rgba(0,0,0,.72);border-left:6px solid #58c95b;padding:16px 26px 14px 22px">
<div class=raj style="font-size:24px;letter-spacing:.3em;color:#9be89d">PICKED UP</div><div class=raj style="font-size:46px;color:#fff;line-height:1.05">+ {t}</div></div>"""
for k,t in [('p_tikka','CHICKEN TIKKA'),('p_wings','LAMB CHOPS'),('p_fish','FISH'),('p_grill','THE FULL PLATTER')]: O[k]=pick(t)
O['cine']="""<div class="ab cx" style="top:1525px"><div class=sh><div class=grad style="font:118px/1.2 Pac">Served sizzling.</div></div></div>
<div class="ab cx raj" style="top:345px;font-size:32px;letter-spacing:.45em;color:#fff;padding-left:.45em;opacity:.9">THE BUILDER'S ARMS</div>"""
O['passed']="""<div class="ab cx" style="top:700px">
<div class=shk><div class=gold style="font:178px/1 Anton;letter-spacing:.01em">MISSION</div></div>
<div class=shk><div class=gold style="font:178px/1 Anton;letter-spacing:.01em">PASSED</div></div>
<div class=raj style="font-size:58px;color:#fff;letter-spacing:.12em;margin-top:18px;text-shadow:0 0 6px #000,0 3px 8px #000">RESPECT <span class=y>+</span></div></div>"""
O['prices']="""<div class="ab cx" style="top:1180px"><div style="display:inline-block;background:rgba(0,0,0,.62);padding:20px 40px;border-top:3px solid #FFD34D">
<div class=raj style="font-size:28px;letter-spacing:.35em;color:#FFD34D;padding-left:.35em">MIXED GRILL</div>
<div class=raj style="font-size:46px;color:#fff;line-height:1.25">Full Platter <span class=y>£23.95</span> · Medium <span class=y>£18.95</span></div></div></div>"""
O['end']="""<div class=ab style="inset:0;background:linear-gradient(180deg,rgba(10,6,30,.35),rgba(10,6,30,.78) 40%,rgba(10,6,30,.82) 60%,rgba(10,6,30,.4))"></div>
<div class="ab cx" style="top:560px">
<div class=raj style="font-size:36px;letter-spacing:.5em;color:#fff;padding-left:.5em">NOW PLAYING IN</div>
<div class=sh><div class=grad style="font:128px/1.3 Pac">Wolverhampton</div></div>
<img src="file:///home/claude/work/p1/plaque.png" style="width:640px;margin-top:30px;filter:drop-shadow(0 6px 18px rgba(0,0,0,.6))">
<div class=raj style="font-size:40px;letter-spacing:.3em;color:#FFD34D;padding-left:.3em;margin-top:44px">MIXED GRILLS · SIZZLERS · LIVE SPORT</div>
<div style="font:120px/1 Anton;color:#fff;letter-spacing:.04em;margin-top:40px;text-shadow:0 4px 0 #000">01902 352027</div>
<div class=raj style="font-size:40px;letter-spacing:.22em;color:#fff;margin-top:22px">36 DERRY ST · WV2 1EY</div></div>"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        for k,h in O.items():
            open(f'{W}/o_{k}.html','w').write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
            await pg.goto(f'file://{W}/o_{k}.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{W}/o_{k}.png',omit_background=True)
        await b.close()
asyncio.run(main())
