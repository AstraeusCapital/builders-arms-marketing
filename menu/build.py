import asyncio, sys, os
TAB=os.environ.get('STYLE')=='tab'
def H(t): return f'<span class="hx">{t}</span>' if TAB else t
from data import *
W='/home/claude/work/menu2'
F=f'file://{W}/node/node_modules/@fontsource'
NAVY='#0B1A4A'; GOLD='#D9A227'; CREAM='#FBF6EA'

CH='<svg class="ch" viewBox="0 0 24 24"><path d="M15.4 6.6c3.6.9 5.7 4 4.7 7.6-1.2 4.2-6 7-13.1 7-1.5 0-3-.2-4-.6 5-.6 8.100-3 9-7 .6-2.600 1.200-5.700 3.400-7z" fill="#D8232A"/><path d="M14.900 7.100c.3-1.700 1.200-3 2.700-3.800l1 1.500c-1 .6-1.600 1.500-1.800 2.700z" fill="#2E7D32"/></svg>'

def tags(t):
    out=''
    for c in 'GDN':
        if c in t: out+=f'<i class="b">{c}</i>'
    out+=CH*t.count('*')
    return f'<span class="tg">{out}</span>' if out else ''

def item(n,p,d='',t='',cls=''):
    ds=f'<div class="ds">{d}</div>' if d else ''
    return f'<div class="it {cls}"><div class="row"><span class="nm">{n}{tags(t)}</span><span class="dots"></span><span class="pr">£{p}</span></div>{ds}</div>'

def sec(title,items,cls='',note=''):
    nt=f'<div class="note">{note}</div>' if note else ''
    return f'<section class="sec {cls}"><h2>{H(title)}</h2>{nt}{"".join(item(*i) for i in items)}</section>'

def header():
    return f'<header><img src="file://{W}/a/logo.png"><div class="fm"><span>FOOD MENU</span></div></header>'

LEG=f'<div class="leg"><span><i class="b">G</i>Gluten</span><span><i class="b">D</i>Dairy</span><span><i class="b">N</i>Nuts</span><span>{CH}Spicy</span></div>'
NOTE='<div class="fn"><b>PLEASE NOTE:</b> All our food may contain traces of nuts. Please inform us of any food allergies before ordering.<br>All our food is freshly prepared by our chefs, so please allow a little extra time during busy periods. We appreciate your patience.</div>'
def footer(addr=False):
    a='<div class="addr">01902 352027 &nbsp;·&nbsp; 36 DERRY ST, WOLVERHAMPTON WV2 1EY</div>' if addr else ''
    return f'<footer>{LEG}{NOTE}{a}</footer>'

def spice(cls=''):
    lv=[('Mild',0),('Medium',0),('Madras',2),('Vindaloo',3)]
    return f'<div class="spice {cls}"><div class="st">Choose your spice level</div><div class="lv">'+''.join(f'<span class="pill">{n}{CH*c}</span>' for n,c in lv)+'</div></div>'

def grills():
    out=''
    for name,sizes,inc in GRILLS:
        out+=f'<div class="gr"><div class="gn"><span>{name}</span></div><div class="gp">'+''.join(f'<div><b>£{p}</b><em>{l}</em></div>' for p,l in sizes)+f'</div><div class="gi">{inc}</div></div>'
    return f'''<div class="grills"><div class="arch" style="background-image:url(file://{W}/a/platter.jpg)"></div>
<div class="gbody"><h2>Sizzling Grills</h2>{out}<div class="gf">Medium serves 2 · Large and Full Platter serve 3.<br>All grills are served with fresh salad, mint sauce and chilli sauce.</div></div></div>'''

def mains():
    rows=''
    for n,c,l,p,d,t in MAINS:
        rows+=f'<div class="mr"><div class="ml"><div class="nm">{n}{tags(t)}</div><div class="ds">{d}</div></div><span class="pr">£{c}</span><span class="pr">£{l}</span><span class="pr">£{p}</span></div>'
    return f'<section class="sec mains"><div class="mh"><h2>{H("Non Veg Mains")}</h2><span>Chicken</span><span>Lamb</span><span>Prawn</span></div>{rows}</section>'

P1=f'<div class="page cover"><img src="file://{W}/a/cover.jpg"></div>'
P2=f'''<div class="page"><div class="frame"></div>{header()}
<div class="cols2"><div class="c">{sec("Non Veg Starters",NONVEG_STARTERS)}{sec("Veg Starters",VEG_STARTERS)}<div class="trio"><div style="background-image:url(file://{W}/a/prawn.jpg);background-position:35% 55%"></div><div style="background-image:url(file://{W}/a/flat.jpg);background-size:330%;background-position:2% 12%"></div><div style="background-image:url(file://{W}/a/chops.jpg);background-position:60% 55%"></div></div></div>
<div class="c">{grills()}{sec("Indo Chinese",INDO,"tight")}</div></div>
{footer()}</div>'''
P3=f'''<div class="page"><div class="frame"></div>{header()}
{mains()}
<div class="spwrap"><div class="rnd" style="background-image:url(file://{W}/a/curry.jpg)"></div>{spice()}</div>
<div class="recs"><div class="rt"><i></i><h2>The Builder’s Recommendations</h2><i></i></div>
<div class="rc"><div>{"".join(item(*i) for i in RECS_L)}</div><div>{"".join(item(*i) for i in RECS_R)}</div></div></div>
{footer()}</div>'''
P4=f'''<div class="page"><div class="frame"></div>{header()}
<section class="sec vegm"><div class="vh"><h2>{H("Veg Mains")}</h2>{spice("mini")}</div>
<div class="cols2 even"><div class="c">{"".join(item(*i) for i in VEG_L)}</div><div class="c">{"".join(item(*i) for i in VEG_R)}</div></div></section>
<div class="sr wide"><h3>Special Requests</h3><span>Our chefs are highly experienced and passionate about cooking. If there is a dish you enjoy that isn’t on our menu, please speak to a member of staff. We will always do our best to prepare it for you.</span></div>
<div class="cols3"><div class="c">{sec("Biryani",BIRYANI,"tight",note="All biryani served with curry sauce or raita.")}{sec("Wraps",WRAPS,"tight",note="Naan wrap with your choice of filling, fresh salad, mayo and ketchup.")}{sec("Kids Menu",KIDS,"tight",note="Served with chips.")}</div>
<div class="c">{sec("Rice",RICE,"tight")}{sec("Chips",CHIPS,"tight")}
<div class="feat" style="background-image:url(file://{W}/a/flat.jpg)"></div></div>
<div class="c">{sec("Naan &amp; Roti",NAAN,"tight")}{sec("Extras",EXTRAS,"tight")}</div></div>
{footer(True)}</div>'''

CSS=f'''
@font-face{{font-family:J;font-weight:400;src:url({F}/jost/files/jost-latin-400-normal.woff2)}}
@font-face{{font-family:J;font-weight:500;src:url({F}/jost/files/jost-latin-500-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url({F}/jost/files/jost-latin-600-normal.woff2)}}
@font-face{{font-family:P;font-weight:600;src:url({F}/playfair-display/files/playfair-display-latin-600-normal.woff2)}}
@font-face{{font-family:P;font-weight:600;font-style:italic;src:url({F}/playfair-display/files/playfair-display-latin-600-italic.woff2)}}
@font-face{{font-family:P;font-weight:700;src:url({F}/playfair-display/files/playfair-display-latin-700-normal.woff2)}}
@page{{size:210mm 297mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}} .page>*{{flex-shrink:0}}
html,body{{background:#777;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{position:relative;width:210mm;height:297mm;overflow:hidden;background:{CREAM};color:{NAVY};font-family:J,sans-serif;padding:9.5mm 12mm 0;page-break-after:always;display:flex;flex-direction:column}}
.page.cover{{padding:0}} .cover img{{width:100%;height:100%;display:block}}
.frame{{position:absolute;inset:5mm;border:.35mm solid {GOLD};pointer-events:none}}
header{{display:flex;align-items:center;justify-content:space-between;padding-bottom:3mm;border-bottom:.5mm solid {NAVY};position:relative;margin-bottom:3.8mm}}
header:after{{content:"";position:absolute;left:0;right:0;bottom:-1.3mm;height:.25mm;background:{GOLD}}}
header img{{height:15mm;display:block}}
.fm span{{font-weight:500;font-size:11pt;letter-spacing:.42em;color:{NAVY}}}
h2{{font-family:P,serif;font-weight:700;font-size:19pt;line-height:1;color:{NAVY};display:flex;align-items:center;gap:3mm;margin-bottom:2.6mm}}
.sec>h2:after{{content:"";flex:1;height:.3mm;background:linear-gradient(90deg,{GOLD},rgba(217,162,39,0))}}
.sec{{margin-bottom:3.8mm}}
.note{{font-size:7.6pt;margin:-1.2mm 0 1.8mm;opacity:.8;font-style:italic}}
.it{{margin-bottom:1.3mm}}
.row{{display:flex;align-items:baseline;gap:1.5mm}}
.nm{{font-weight:500;font-size:11pt;line-height:1.15;white-space:nowrap}}
.dots{{flex:1;border-bottom:.3mm dotted rgba(11,26,74,.35);transform:translateY(-1mm);min-width:4mm}}
.pr{{font-weight:500;font-size:10.5pt;white-space:nowrap}}
.ds{{font-size:7.9pt;line-height:1.28;color:#2A3766;margin-top:.5mm;padding-right:15mm}}
.tg{{display:inline-flex;align-items:center;gap:.8mm;margin-left:1.6mm;vertical-align:middle;position:relative;top:-.4mm}}
.b{{display:inline-flex;align-items:center;justify-content:center;width:3.5mm;height:3.5mm;border-radius:50%;border:.28mm solid {GOLD};font:600 6.2pt J;font-style:normal;color:{NAVY};background:#FFF6DB;line-height:1}}
.ch{{width:4.300mm;height:4.300mm;display:inline-block;vertical-align:middle}}
.cols2{{display:flex;gap:9mm}} .cols2>.c{{flex:1;min-width:0}} .cols2>.c:first-child{{flex:1.08}}
.cols2.even>.c:first-child{{flex:1}} .cols2.even{{gap:10mm;flex:none}}
.tight .it{{margin-bottom:.5mm}} .tight .nm{{font-size:9.9pt}} .tight .pr{{font-size:9.8pt}} .tight .ds{{padding-right:0;font-size:7.3pt}}
/* grills */
.grills{{margin-bottom:5mm}}
.arch{{height:56mm;border-radius:42mm 42mm 0 0;background-size:112%;background-position:50% 50%;border:.5mm solid {GOLD};border-bottom:none}}
.gbody{{background:linear-gradient(180deg,#12308F 0%,{NAVY} 70%,#060F30 100%);color:#fff;padding:3mm 5mm 2.6mm;border:.5mm solid {GOLD};border-top:none;text-align:center}}
.gbody h2{{color:#fff;justify-content:center;font-size:21pt;font-style:italic;font-weight:600;margin-bottom:3mm}}
.gr{{border:.3mm solid rgba(217,162,39,.85);padding:2.8mm 2mm 1.6mm;margin-bottom:3.4mm;position:relative}}
.gn{{position:absolute;left:0;right:0;top:-2.300mm}} .gn span{{background:#102A80;padding:0 3mm;font:600 10.5pt J;letter-spacing:.12em;text-transform:uppercase;color:{GOLD}}}
.gr:nth-child(3) .gn span{{background:#0E2470}} .gr:nth-child(4) .gn span{{background:#0C1D58}}
.gp{{display:flex;justify-content:space-around}} .gp b{{display:block;font:600 17pt J}} .gp em{{display:block;font-style:normal;font-size:8.3pt;opacity:.92;margin-top:-.4mm}}
.gi{{font-size:7.300pt;margin-top:1.4mm;opacity:.9}}
.gf{{font-size:7.2pt;line-height:1.4;opacity:.9;border-top:.25mm solid rgba(255,255,255,.3);padding-top:2mm}}
.trio{{display:flex;gap:2mm;height:19mm;margin-top:-1mm}} .trio div{{flex:1;background-size:cover;border:.4mm solid {GOLD};border-radius:1.5mm}}
/* mains */
.mh{{display:grid;grid-template-columns:1fr 17mm 17mm 17mm;align-items:end;margin-bottom:2.2mm;border-bottom:.3mm solid {GOLD};padding-bottom:1.6mm}}
.mh h2{{margin:0}} .mh span{{font:600 8.6pt J;text-align:right;letter-spacing:.06em;text-transform:uppercase}}
.mr{{display:grid;grid-template-columns:1fr 17mm 17mm 17mm;align-items:start;padding:.3mm 0;border-bottom:.2mm solid rgba(11,26,74,.1)}}
.mr .pr{{text-align:right;padding-top:.2mm}} .mr .ds{{padding-right:4mm;margin-top:.2mm;font-size:7.7pt}}
.mains{{margin-bottom:3mm}}
.spwrap{{display:flex;align-items:center;gap:4mm;margin-bottom:2.4mm}}
.rnd{{width:13mm;height:13mm;border-radius:50%;background-size:cover;background-position:60% 60%;border:.5mm solid {GOLD};flex:none}}
.spice{{flex:1;display:flex;align-items:center;justify-content:space-between;gap:4mm;border:.3mm solid {GOLD};border-radius:10mm;padding:2mm 3mm 2mm 5mm;background:#FFF6DB}}
.st{{font-family:P;font-style:italic;font-weight:600;font-size:12.5pt;white-space:nowrap}}
.lv{{display:flex;gap:2mm}} .pill{{display:inline-flex;align-items:center;gap:.6mm;border:.3mm solid {NAVY};border-radius:6mm;padding:.9mm 3.4mm;font:500 9.2pt J;background:#fff;white-space:nowrap}}
.pill .ch{{width:3.8mm;height:3.8mm}}
.spice.mini{{flex:none;padding:1.3mm 2mm 1.3mm 4mm;gap:3mm}} .mini .st{{font-size:10.5pt}} .mini .pill{{font-size:8.2pt;padding:.6mm 2.6mm}}
.recs{{background:linear-gradient(180deg,#0E2266 0%,{NAVY} 55%,#060F30 100%);color:#fff;margin:0 -5mm;padding:3.6mm 9mm 2mm;border-top:.6mm solid {GOLD};border-bottom:.6mm solid {GOLD}}}
.rt{{display:flex;align-items:center;gap:5mm;margin-bottom:2.6mm}} .rt i{{flex:1;height:.3mm;background:{GOLD}}} .rt h2{{color:#fff;margin:0;font-style:italic;font-weight:600;font-size:19pt}}
.rc{{display:flex;gap:11mm}} .rc>div{{flex:1;min-width:0}}
.recs .ds{{color:#D5DBF2;padding-right:4mm}} .recs .it{{margin-bottom:1.3mm}} .recs .dots{{border-color:rgba(255,255,255,.35)}} .recs .b{{color:{NAVY}}} .recs .nm{{white-space:normal}}
/* page 4 */
.vh{{display:flex;align-items:center;justify-content:space-between;margin-bottom:2.6mm;gap:6mm}} .vh h2{{margin:0;flex:1}} .vh h2:after{{content:"";flex:1;height:.3mm;background:linear-gradient(90deg,{GOLD},rgba(217,162,39,0))}}
.vegm .ds{{padding-right:2mm}} .vegm{{margin-bottom:1.8mm}} .vegm .it{{margin-bottom:1.4mm}}
.band{{height:9.5mm;margin:0 0 2.6mm;background-size:cover;background-position:50% 47%;border:.4mm solid {GOLD};border-radius:1.5mm}}
.cols3{{display:grid;grid-template-columns:1fr 1fr 1.12fr;gap:8mm}} .cols3 .sec{{margin-bottom:2.2mm}} .cols3 h2{{font-size:15.5pt;margin-bottom:1.5mm}}
.sr{{border:.3mm solid {GOLD};background:#FFF6DB;border-radius:2mm;padding:2.600mm 3mm;font-size:7.5pt;line-height:1.38;text-align:center}} .sr h3{{font:italic 600 11.5pt P;color:#B8860B;margin-bottom:1mm}}
footer{{margin:auto -12mm 0;padding:1.5mm 12mm 7mm;text-align:center}}
.leg{{display:flex;justify-content:center;gap:8mm;font:500 8.6pt J;margin-bottom:1.5mm}} .leg span{{display:inline-flex;align-items:center;gap:1.4mm}} .leg .b{{width:4mm;height:4mm;font-size:7pt}}
.fn{{font-size:6.6pt;line-height:1.4;opacity:.92}}
.sr.wide{{display:flex;align-items:center;gap:5mm;text-align:left;margin-bottom:2.2mm;padding:1.4mm 4mm}} .sr.wide h3{{margin:0;white-space:nowrap;font-size:12.5pt}} .sr.wide span{{font-size:7.4pt;line-height:1.35}}
.feat{{aspect-ratio:1.36;background-size:cover;background-position:50% 50%;border:.5mm solid {GOLD};border-radius:2mm;margin-top:1mm}}
.nm small{{font-size:.7em;font-weight:400;opacity:.85;margin-left:.3mm}}
.hx{{background:{NAVY};color:#fff;font-size:.8em;font-weight:600;letter-spacing:.03em;padding:1.1mm 4.5mm 1.5mm 3.2mm;border-left:1.8mm solid {GOLD};border-radius:0 5mm 5mm 0;white-space:nowrap}}
.addr{{font:500 9.2pt J;letter-spacing:.3em;margin-top:1.8mm}}
'''
MOCK=os.environ.get('MOCK')
if MOCK:
    P1=f'''<div class="page cover"><img src="file://{W}/a/cover_clean.jpg">
<div class="cv" style="top:201.6mm;font:500 14.2pt J;letter-spacing:.34em;padding-left:.34em;color:#fff">DESI PUB</div>
<div class="cv" style="top:222mm"><span class="cvr"><i></i><b></b><i></i></span></div>
<div class="cv" style="top:230mm;font:italic 600 14.5pt P;color:#F0B429">Authentic Indian food, sizzling grills &amp; cold pints</div>
</div>'''
    P4=P4.replace('<footer>',f'<div class="qrb"><img src="file://{W}/a/qr.png"><div>LEAVE US<br>A REVIEW<small>Scan with your phone camera</small></div></div><footer>',1)
    CSS+=f'''
.cover{{display:block}} .cv{{position:absolute;left:0;right:0;text-align:center}}
.cvr{{display:inline-flex;align-items:center;gap:3mm}} .cvr i{{width:22mm;height:.3mm;background:#F0B429}} .cvr b{{width:2.4mm;height:2.4mm;background:#F0B429;transform:rotate(45deg)}}
.cvn{{display:inline-block;border:.4mm solid #F0B429;color:#F0B429;font:600 10.5pt J;letter-spacing:.4em;padding:1.6mm 5mm 1.6mm 6.400mm;border-radius:10mm}}
.page:last-child footer{{padding-left:50mm}} .page:last-child .addr{{letter-spacing:.22em}}
.qrb{{position:absolute;left:11mm;bottom:7.5mm;display:flex;align-items:center;gap:2.2mm;text-align:left}}
.qrb img{{width:17mm;height:17mm;display:block;border:.35mm solid {GOLD};border-radius:1mm;background:#fff}}
.qrb div{{font:600 7.4pt J;letter-spacing:.14em;line-height:1.3;color:{NAVY}}} .qrb small{{display:block;font:400 5.8pt J;letter-spacing:0;margin-top:.6mm;width:17mm;line-height:1.2}}
'''
DARK=os.environ.get('DARK')
if DARK:
    GD='#F0B429'; CR='#F6EEDC'; BG='#000D33'
    P1=f'''<div class="page cover"><div class="cf1"></div><div class="cf2"></div>
<img class="cb" src="file://{W}/a/B.png">
<div class="cv" style="top:71mm;font:500 12.5pt J;letter-spacing:.42em;padding-left:.42em;color:#fff">THE BUILDER’S ARMS</div>
<div class="carch2"></div><div class="carch" style="background-image:url(file://{W}/a/flat.jpg)"></div>
<div class="cv" style="top:205mm;font:italic 600 62pt/1 P;color:#fff">Food Menu</div>
<div class="cv" style="top:234mm"><span class="cvr"><i></i><b></b><i></i></span></div>
<div class="cv" style="top:241mm;font:500 13pt J;letter-spacing:.4em;padding-left:.4em;color:#fff">DINE &amp; DRINK</div>
<div class="cv" style="top:253mm;font:500 9.6pt J;letter-spacing:.34em;padding-left:.34em;color:{GD}">SIZZLING GRILLS &nbsp;·&nbsp; CURRIES &nbsp;·&nbsp; BIRYANI</div>
<div class="cv" style="top:277mm;font:500 8.4pt J;letter-spacing:.3em;padding-left:.3em;color:{GD}">01902 352027 &nbsp;·&nbsp; 36 DERRY ST, WOLVERHAMPTON WV2 1EY</div></div>'''
    CSS+=f'''
.page{{background:{BG} url(file://{W}/a/bgtex.jpg) center/cover;color:{CR}}}
.cover{{display:block}} .cv{{position:absolute;left:0;right:0;text-align:center}}
.cf1{{position:absolute;inset:6mm;border:.4mm solid {GD}}} .cf2{{position:absolute;inset:8.2mm;border:.2mm solid rgba(240,180,41,.6)}}
.cover img.cb{{position:absolute;left:50%;top:17mm;width:50mm;height:auto;transform:translateX(-50%)}}
.carch{{position:absolute;left:44mm;top:84mm;width:122mm;height:113mm;border-radius:61mm 61mm 0 0;background-size:cover;background-position:46% 50%;border:.6mm solid {GD}}}
.carch2{{position:absolute;left:40.5mm;top:80.5mm;width:129mm;height:120mm;border-radius:64.5mm 64.5mm 0 0;border:.25mm solid rgba(240,180,41,.7)}}
.cvr{{display:inline-flex;align-items:center;gap:3mm}} .cvr i{{width:24mm;height:.3mm;background:{GD}}} .cvr b{{width:2.4mm;height:2.4mm;background:{GD};transform:rotate(45deg)}}
.frame{{border-color:{GD}}}
header{{border-bottom-color:{GD}}} header:after{{background:rgba(240,180,41,.55)}} .fm span{{color:{GD}}}
h2{{color:{GD};font-style:italic;font-weight:600}}
.nm{{color:#FFF9EA}} .pr{{color:#F6C955}} .ds{{color:#B7C1E6}} .note{{color:#B7C1E6;opacity:1}}
.dots{{border-bottom-color:rgba(240,180,41,.38)}}
.b{{background:transparent;color:{GD};border-color:{GD}}}
.ch path:first-child{{fill:#FF5346}} .ch path:last-child{{fill:#8BD46A}}
.gbody{{background:#0A1C5E}} .gn span,.gr:nth-child(3) .gn span,.gr:nth-child(4) .gn span{{background:#0A1C5E;color:{GD}}} .gbody h2{{color:#fff}} .gp b{{color:#fff}}
.mh{{border-bottom-color:{GD}}} .mh span{{color:{GD}}} .mr{{border-bottom-color:rgba(255,255,255,.1)}}
.spice{{background:rgba(240,180,41,.09)}} .st{{color:{GD}}} .pill{{background:transparent;border-color:rgba(246,238,220,.75);color:{CR}}}
.recs{{background:#0A1C5E;border:.5mm solid {GD};margin:0;padding:3.6mm 4.5mm 2mm}} .rc{{gap:7mm}} .recs .ds{{color:#C5CDEC}} .rt h2{{color:#fff}} .recs .b{{color:{GD}}}
.sr{{background:rgba(240,180,41,.09);color:{CR}}} .sr h3{{color:{GD}}}
.leg,.fn{{color:{CR}}} .addr{{color:{GD}}} .qrb div{{color:{CR}}}
'''
if TAB:
    CSS+=f'''
.hx{{padding:.7mm 4.5mm 1.1mm 3.2mm}}
.mh .hx{{font:600 15.2pt P;text-transform:none;letter-spacing:.03em;text-align:left;padding:.9mm 4.5mm 1.3mm 3.2mm}}
.sec>h2{{margin-bottom:2.1mm}} .cols3 h2{{margin-bottom:1mm}} .cols3 .sec{{margin-bottom:1.7mm}} .cols3 .hx{{padding:.5mm 4mm .9mm 3mm}}
'''
HTML=f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{P1}{P2}{P3}{P4}</body></html>'
OUT='out_dark' if DARK else 'out_mock' if MOCK else ('out_tab' if TAB else 'out')
open(f'{W}/menu.html','w').write(HTML)

async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto(f'file://{W}/menu.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(800)
        # overflow check: content bottom vs footer top per page
        res=await pg.evaluate("""()=>[...document.querySelectorAll('.page')].map((p,i)=>{const f=p.querySelector('footer');if(!f)return null;const ft=f.getBoundingClientRect().top;let mx=0;[...p.children].forEach(c=>{if(c!==f&&!c.classList.contains('frame')){[...c.querySelectorAll('*')].forEach(e=>{mx=Math.max(mx,e.getBoundingClientRect().bottom)})}});const pr=p.getBoundingClientRect();return {page:i+1,gap:Math.round(ft-mx),footBottom:Math.round(pr.bottom-f.getBoundingClientRect().bottom),sw:p.scrollWidth-p.clientWidth}})""")
        print(res)
        await pg.pdf(path=f'{W}/{OUT}.pdf',width='210mm',height='297mm',print_background=True,prefer_css_page_size=True)
        await b.close()
asyncio.run(main())
