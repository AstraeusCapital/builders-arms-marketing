import asyncio, subprocess, numpy as np, os
from PIL import Image
from playwright.async_api import async_playwright
W,H,FPS=1080,1920,30
D='/home/claude/work/fight'; P='/home/claude/work/p1'
F='file:///home/claude/work/node/node_modules/@fontsource'
REC='/mnt/user-data/uploads/ScreenRecording_11-26-2026_11-10-07_1.mp4'
A='/mnt/user-data/attachments/9324171d-32a6-5ed7-8485-c6a9b3495b00/'
CSS=f"""@font-face{{font-family:Anton;src:url({F}/anton/files/anton-latin-400-normal.woff2)}}
@font-face{{font-family:Raj;font-weight:700;src:url({F}/rajdhani/files/rajdhani-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;position:relative}}
.ab{{position:absolute}} .cx{{left:0;right:0;text-align:center}}
.k{{font:700 36px Raj;letter-spacing:.42em;color:#E8262B;padding-left:.42em}}
.h{{font:128px/0.95 Anton;color:#fff;letter-spacing:.01em;text-shadow:0 6px 0 rgba(0,0,0,.6)}}
.r{{color:#E8262B}} .g{{color:#F0B429}}"""
def top(k,h,size=128): return f"<div class='ab cx k' style='top:205px'>{k}</div><div class='ab cx h' style='top:252px;font-size:{size}px'>{h}</div>"
BOT=f"""<div class=ab style="left:0;right:0;top:1510px;height:4px;background:#E8262B"></div>
<img src="file://{P}/plaque.png" class=ab style="left:350px;top:1550px;width:380px">
<div class="ab cx" style="top:1680px;font:700 30px Raj;letter-spacing:.32em;color:#fff;padding-left:.32em">LIVE AT THE BUILDER'S ARMS</div>
<div class=ab style="left:0;right:0;top:406px;height:4px;background:#E8262B"></div>"""
T={'t0':"""<div class="ab cx" style="top:760px"><div class=k style="color:#fff;font-size:58px">THE BUILDER'S ARMS</div><div class=k style="margin-top:22px;font-size:58px">PRESENTS</div></div>""",
 't1':top('15 YEARS IN THE MAKING','THE BIGGEST FIGHT',120)+BOT,
 't2':top('IN THIS CORNER','TYSON <span class=r>FURY</span>',140)+BOT,
 't3':top('AND IN THIS CORNER','ANTHONY <span class=r>JOSHUA</span>',118)+BOT,
 't4':top('ALL-BRITISH HEAVYWEIGHT CLASH','BATTLE OF BRITAIN',118)+BOT,
 't5':top('LIVE ON THE BIG SCREENS','FRIDAY <span class=r>11 DEC</span>',140)+BOT,
 't6':top('EARLY HOURS OF SAT 12 DEC','RING WALKS ~1AM',140)+BOT,
 't7':top('THE FULL ATMOSPHERE','BIG SCREENS. BIG SOUND.',100)+BOT,
 't8':top('FIGHT NIGHT FUEL','SIZZLING GRILLS',140)+BOT,
 't9':top("THE BUILDER'S ARMS",'CURRIES. GRILLS. PINTS.',100)+BOT,
 'end':f"""<div class=ab style="inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(120,0,0,.55),rgba(0,0,0,.92) 70%)"></div>
<div class="ab cx" style="top:300px">
<div class=k style="color:#fff">LIVE AT THE BUILDER'S ARMS</div>
<div style="font:250px/0.9 Anton;color:#fff;margin-top:30px;text-shadow:0 8px 0 rgba(0,0,0,.7)">FURY</div>
<div style="font:110px/1 Anton;color:#E8262B;margin:6px 0">VS</div>
<div style="font:250px/0.9 Anton;color:#fff;text-shadow:0 8px 0 rgba(0,0,0,.7)">AJ</div>
<div style="font:72px/1 Anton;color:#F0B429;margin-top:46px;letter-spacing:.03em">FRIDAY 11 DECEMBER</div>
<div style="font:700 36px Raj;color:#fff;letter-spacing:.2em;margin-top:16px;line-height:1.35">RING WALKS AROUND 1AM<br>BIG SCREENS · FULL SOUND</div>
<div style="display:inline-block;margin-top:50px;background:#E8262B;color:#fff;font:84px/1 Anton;padding:22px 50px 18px;letter-spacing:.04em">BOOK YOUR TABLE</div>
<div style="font:96px/1 Anton;color:#fff;margin-top:36px;letter-spacing:.05em">01902 352027</div>
<div style="font:700 34px Raj;color:#fff;letter-spacing:.24em;margin-top:18px">36 DERRY ST · WOLVERHAMPTON · WV2 1EY</div>
<img src="file://{P}/plaque.png" style="width:420px;margin-top:40px"></div>"""}
async def render():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':W,'height':H})
        for k,h in T.items():
            open(f'{D}/{k}.html','w').write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
            await pg.goto(f'file://{D}/{k}.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{D}/{k}.png',omit_background=True)
        await b.close()
asyncio.run(render())
def ov(n):
    a=np.asarray(Image.open(f'{D}/{n}.png').convert('RGBA')).astype(np.float32)/255
    ys,xs=np.where(a[...,3]>0.002); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return (a[y0:y1,x0:x1],y0,x0)
OV={k:ov(k) for k in T}
def put(f,o,al=1.0,dy=0):
    if al<=0: return f
    a,y0,x0=o; y0+=dy; h,w=a.shape[:2]; ya,yb=max(0,y0),min(H,y0+h)
    if ya>=yb: return f
    s=a[ya-y0:yb-y0]; m=s[...,3:4]*al; f[ya:yb,x0:x0+w]=f[ya:yb,x0:x0+w]*(1-m)+s[...,:3]*255*m; return f
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
GRADE='eq=contrast=1.12:saturation=1.08,colorbalance=rs=0.05:bs=-0.02:rh=0.03'
def clip(src,ss,n,pre='',cx=0.5):
    vf=f"{pre}scale=-2:1100:flags=lanczos,crop={W}:1100:(iw-{W})*{cx}:0,pad={W}:{H}:0:410:black,{GRADE},fps={FPS}"
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(ss),'-i',src,'-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    last=None
    for _ in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3: last=np.frombuffer(b,np.uint8).reshape(H,W,3)
        yield last.astype(np.float32)
    p.stdout.close(); p.wait()
rng=np.random.default_rng(1); GRAIN=[rng.normal(0,7,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1) for _ in range(6)]
yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
REDGLOW=(np.array([200,10,20],np.float32)*(np.clip(0.22-yy,0,1)*1.2+np.clip(yy-0.8,0,1)*1.0)).astype(np.float32)
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-an',f'{D}/f.tmp.mp4'],stdin=subprocess.PIPE)
fi=0
def out(f):
    global fi; f=f+REDGLOW*(1-f/255)+GRAIN[fi%6]; fi+=1
    enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
# intro card
N=54
for i in range(N):
    f=np.zeros((H,W,3),np.float32); put(f,OV['t0'],ease((i-4)/10)*(1-ease((i-46)/8))); out(f)
RP='crop=2346:1320:260:0,'
SC=[('t1',REC,3.3,50,RP,0.5),('t2',REC,18.4,48,RP,0.5),('t3',REC,24.8,48,RP,0.45),('t4',REC,12.2,48,RP,0.5),
    ('t5',REC,15.3,48,RP,0.5),('t6',REC,33.4,48,RP,0.55),('t7',REC,39.4,48,RP,0.5),
    ('t8',A+'001d958b-IMG_0524.mov',0.3,54,'',0.5),('t9',A+'7efccd66-grills_sizzle_-_Copy.MOV',0.1,54,'',0.35)]
for t,src,ss,N,pre,cx in SC:
    for i,f in enumerate(clip(src,ss,N,pre,cx)):
        put(f,OV[t],ease(i/5),int(-40*(1-ease(i/6))))
        if i<4: f=f+(255-f)*0.85*(1-i/4)
        out(f)
# end poster over a blurred, darkened fight frame
bg=next(clip(REC,40.0,1,RP)); bgi=Image.fromarray(bg.astype(np.uint8)).resize((W//4,H//4)).resize((W,H),Image.BICUBIC)
bg=np.asarray(bgi).astype(np.float32)*0.55
N=135
for i in range(N):
    f=bg.copy(); put(f,OV['end'],ease(i/8),int(30*(1-ease(i/10))))
    if i<4: f=f+(255-f)*0.85*(1-i/4)
    out(f)
enc.stdin.close(); enc.wait(); os.replace(f'{D}/f.tmp.mp4','/home/claude/builders_arms_fury_vs_aj_promo.mp4'); print('frames',fi,fi/FPS)
