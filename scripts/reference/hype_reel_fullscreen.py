import asyncio, subprocess, numpy as np, os, math
from PIL import Image, ImageOps, ImageFilter
from playwright.async_api import async_playwright
W,H,FPS=1080,1920,30
D='/home/claude/work/dec4'; P='/home/claude/work/p1'
A='/mnt/user-data/attachments/9324171d-32a6-5ed7-8485-c6a9b3495b00/'
F='file:///home/claude/work/node/node_modules/@fontsource'
CSS=f"""@font-face{{font-family:Anton;src:url({F}/anton/files/anton-latin-400-normal.woff2)}}
@font-face{{font-family:Raj;font-weight:700;src:url({F}/rajdhani/files/rajdhani-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;position:relative}}
.ab{{position:absolute;left:0;right:0;text-align:center}}
.h{{font:132px/1 Anton;color:#fff;letter-spacing:.005em;text-shadow:0 6px 0 rgba(0,0,0,.55),0 0 40px rgba(0,0,0,.5)}}
.hl{{display:inline-block;background:#F0B429;color:#0B1A4A;padding:4px 30px 0;transform:rotate(-2deg);text-shadow:none;box-shadow:0 10px 0 rgba(0,0,0,.35)}}
.k{{font:700 40px Raj;letter-spacing:.32em;color:#F0B429;padding-left:.32em;text-shadow:0 2px 8px #000,0 0 3px #000}}
.s{{font:700 40px/1.3 Raj;color:#fff;letter-spacing:.06em;text-shadow:0 2px 8px #000,0 0 3px #000}}"""
L={}
def h(name,top,txt,size=158,hl=False):
    inner=f"<span class=hl>{txt}</span>" if hl else txt
    L[name]=f"<div class='ab h' style='top:{top}px;font-size:{size}px'>{inner}</div>"
def k(name,top,txt): L[name]=f"<div class='ab k' style='top:{top}px'>{txt}</div>"
def s(name,top,txt): L[name]=f"<div class='ab s' style='top:{top}px;padding:0 70px'>{txt}</div>"
L['grad']="<div style='position:absolute;left:0;right:0;top:0;height:700px;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.25) 60%,rgba(0,0,0,0))'></div>"
h('a1',300,'YOU LOT',150); h('a2',460,'WENT MAD',150); h('a3',630,'FOR THESE',150,hl=True)
k('b0',215,"THE ONE EVERYONE'S ORDERING"); h('b1',275,'SALT &amp; PEPPER',118); h('b2',415,'CHICKEN',120,hl=True)
k('c0',215,'THE SALT &amp; PEPPER RANGE'); h('c1',275,'CHICKEN · PRAWNS',104); h('c2',405,'MUSHROOM',112,hl=True)
h('d1',640,'VEGGIES?',170); h('d2',830,'WE GOT YOU.',150,hl=True)
k('e0',215,'THE VEGGIE FAVOURITE'); h('e1',275,'MAHARAJA',124); h('e2',415,'MUSHROOMS',120,hl=True)
k('f0',215,'STRAIGHT OFF THE SIZZLER'); h('f1',275,'VEG MIXED',124); h('f2',415,'GRILL',124,hl=True)
s('f3',1700,'Onion bhaji · Gobi Manchurian · Paneer tikka · Soya chilli')
k('g0',215,'AND FOR THE TABLE'); h('g1',275,'CHEESY CHILLI',118); h('g2',415,'CHIPS',120,hl=True)
L['end']=f"""<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(4,19,63,.55),rgba(0,0,0,.88) 75%)"></div>
<div class=ab style="top:330px"><div class=k>NEW MENU · OUT NOW</div>
<div class=h style="margin-top:34px;font-size:150px">COME SEE</div>
<div class=h style="font-size:150px;margin-top:6px"><span class=hl>WHAT THE HYPE'S</span></div>
<div class=h style="font-size:150px;margin-top:10px">ABOUT</div>
<img src="file://{P}/plaque.png" style="width:560px;margin-top:70px;filter:drop-shadow(0 6px 18px rgba(0,0,0,.6))">
<div style="font:110px/1 Anton;color:#fff;margin-top:50px;letter-spacing:.04em">01902 352027</div>
<div class=s style="letter-spacing:.2em;margin-top:18px">36 DERRY ST · WOLVERHAMPTON</div></div>"""
async def render():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':W,'height':H})
        for n,x in L.items():
            open(f'{D}/o_{n}.html','w').write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{x}</body></html>")
            await pg.goto(f'file://{D}/o_{n}.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'{D}/o_{n}.png',omit_background=True)
        await b.close()
asyncio.run(render())
def ov(n):
    a=np.asarray(Image.open(f'{D}/o_{n}.png').convert('RGBA')).astype(np.float32)/255
    ys,xs=np.where(a[...,3]>0.002); return (a[ys.min():ys.max()+1,xs.min():xs.max()+1],ys.min(),xs.min())
OV={n:ov(n) for n in L}
def put(f,o,al=1.0,dy=0):
    if al<=0: return
    a,y0,x0=o; y0+=dy; hh,ww=a.shape[:2]; ya,yb=max(0,y0),min(H,y0+hh)
    if ya>=yb: return
    s_=a[ya-y0:yb-y0]; m=s_[...,3:4]*min(1,al); f[ya:yb,x0:x0+ww]=f[ya:yb,x0:x0+ww]*(1-m)+s_[...,:3]*255*m
def backout(t):
    t=min(1,max(0,t)); c=1.9; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def pop(f,name,i,start):
    t=(i-start)/6
    if t<0: return
    put(f,OV[name],min(1,t*2),int(60*(1-backout(t))))
def grade(im):
    a=im.astype(np.float32); a=(a-128)*1.1+136; g=a.mean(2,keepdims=True); a=g+(a-g)*1.18; a[...,0]*=1.03; a[...,2]*=0.97; return a
# sources
def photo(src,cx0,cx1,cy,z0,z1,n):
    im=ImageOps.exif_transpose(Image.open(A+src)).convert('RGB'); iw,ih=im.size
    for i in range(n):
        t=i/max(1,n-1); e=t*t*(3-2*t); z=z0+(z1-z0)*e
        h_=ih*z; w_=h_*9/16; cx=iw*(cx0+(cx1-cx0)*e); x=min(max(0,cx-w_/2),iw-w_); y=min(max(0,ih*cy-h_/2),ih-h_)
        yield grade(np.asarray(im.transform((W,H),Image.EXTENT,(x,y,x+w_,y+h_),Image.BICUBIC)))
def panel(src,cx,cy,side,z0,z1,n,top=600):
    im=ImageOps.exif_transpose(Image.open(A+src)).convert('RGB'); iw,ih=im.size
    sd=min(ih,iw)*side
    bh=ih; bw=bh*9/16; bx=min(max(0,iw*cx-bw/2),iw-bw)
    bg=np.asarray(im.transform((W//4,H//4),Image.EXTENT,(bx,0,bx+bw,bh),Image.BICUBIC).filter(ImageFilter.GaussianBlur(10)).resize((W,H),Image.BICUBIC)).astype(np.float32)*0.42
    PH=1100; m=np.ones((PH,1,1),np.float32); fe=110
    m[:fe,0,0]=np.linspace(0,1,fe); m[-fe:,0,0]=np.linspace(1,0,fe)
    for i in range(n):
        t=i/max(1,n-1); z=z0+(z1-z0)*t; w_=sd*z; h_=w_*PH/W
        x=min(max(0,iw*cx-w_/2),iw-w_); y=min(max(0,ih*cy-h_/2),ih-h_)
        pnl=grade(np.asarray(im.transform((W,PH),Image.EXTENT,(x,y,x+w_,y+h_),Image.BICUBIC)).astype(np.float32))
        f=bg.copy(); f[top:top+PH]=f[top:top+PH]*(1-m)+pnl*m
        yield f
def video(src,ss,n,crop,z0=1.0,z1=1.08,speed=1.0):
    vf=f"{crop},scale={W}:{H}:flags=lanczos,setpts=PTS/{speed},fps={FPS}"
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(ss),'-i',src,'-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    last=None
    for i in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3: last=np.frombuffer(b,np.uint8).reshape(H,W,3)
        z=z0+(z1-z0)*i/max(1,n-1)
        if z!=1.0:
            cw,ch=W/z,H/z; im=Image.fromarray(last).crop(((W-cw)/2,(H-ch)/2,(W+cw)/2,(H+ch)/2)).resize((W,H),Image.BILINEAR); fr=np.asarray(im)
        else: fr=last
        yield grade(fr)
    p.stdout.close(); p.wait()
VEG=f'{D}/veg.mp4'; VCROP='crop=634:1128:43:76'
MG='/home/claude/work/dec3/n3.mov'; WIDE='crop=ih*9/16:ih:(iw-ih*9/16)/2:0'
rng=np.random.default_rng(3); GR=[rng.normal(0,6,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1) for _ in range(5)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=np.clip(1-0.4*np.clip(np.sqrt(((xx-W/2)/(W*.7))**2+((yy-H/2)/(H*.7))**2)-0.5,0,1)**1.3,0,1)[...,None]
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',f'{D}/h.tmp.mp4'],stdin=subprocess.PIPE)
fi=0
def out(f,i,flash=True,shake=True):
    global fi
    if flash and i<3: f=f+(255-f)*0.8*(1-i/3)
    if shake and i<5:
        dx=int((5-i)*6*(1 if i%2 else -1)); f=np.roll(f,dx,1)
    f=f*(0.75+0.25*VIG); fi+=1
    enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
# S0 hook: 4 fast cuts, text builds
SAP1='d86c5ebe-image.jpg'; SAP2='02e8438a-image.jpg'; MAH='75e12741-image.jpg'; CHIPS='1d7d4602-image.jpg'
cuts=[video(MG,0.3,18,WIDE,1.0,1.06),photo(SAP1,0.45,0.5,0.55,1.0,0.92,18),video(VEG,1.0,18,VCROP,1.0,1.06),photo(MAH,0.47,0.47,0.7,0.7,0.62,24)]
g=0
for c in cuts:
    for i,f in enumerate(c):
        put(f,OV['grad']); pop(f,'a1',g,0); pop(f,'a2',g,18); pop(f,'a3',g,36); out(f,i); g+=1
def scene(gen,lines,grad=False):
    for i,f in enumerate(gen):
        if grad: put(f,OV['grad'])
        for nm,st in lines: pop(f,nm,i,st)
        out(f,i)
scene(panel(SAP1,0.48,0.6,0.72,1.0,0.9,120),[('b0',4),('b1',8),('b2',16)])
scene(panel(SAP2,0.47,0.66,0.66,1.0,0.9,96),[('c0',2),('c1',6),('c2',16)])
# veggie stinger: dark blurred maharaja
im=ImageOps.exif_transpose(Image.open(A+MAH)).convert('RGB'); iw,ih=im.size; hh=ih*0.5; ww=hh*9/16
bg=np.asarray(im.transform((W,H),Image.EXTENT,(iw*0.47-ww/2,ih*0.72-hh/2,iw*0.47+ww/2,ih*0.72+hh/2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(28))).astype(np.float32)*0.45
for i in range(40):
    f=bg.copy(); pop(f,'d1',i,0); pop(f,'d2',i,14); out(f,i,shake=(i<5))
scene(panel(MAH,0.48,0.74,0.56,1.0,0.9,110),[('e0',4),('e1',8),('e2',16)])
scene(video(VEG,0.0,126,VCROP,1.0,1.06),[('f0',4),('f1',8),('f2',16),('f3',30)],grad=True)
scene(panel(CHIPS,0.51,0.64,0.62,1.0,0.9,96),[('g0',2),('g1',6),('g2',14)])
# end card over blurred veg grill smoke
for i,f in enumerate(video(VEG,3.0,120,VCROP,1.1,1.1,0.8)):
    f=np.asarray(Image.fromarray(np.clip(f,0,255).astype(np.uint8)).resize((W//6,H//6)).resize((W,H),Image.BICUBIC)).astype(np.float32)
    put(f,OV['end'],min(1,i/8),int(40*(1-backout(i/10)))); out(f,i,shake=False)
enc.stdin.close(); enc.wait(); os.replace(f'{D}/h.tmp.mp4','/home/claude/builders_arms_you_lot_went_mad_v2.mp4'); print('frames',fi,fi/FPS)
