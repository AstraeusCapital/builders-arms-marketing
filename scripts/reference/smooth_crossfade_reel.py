import asyncio, subprocess, os
from playwright.async_api import async_playwright
W='/home/claude/work/tadka'; P='/home/claude/work/p1'
F='file:///home/claude/work/node/node_modules/@fontsource'
CSS=f"""@font-face{{font-family:Bebas;src:url({F}/bebas-neue/files/bebas-neue-latin-400-normal.woff2)}}
@font-face{{font-family:BC;font-weight:600;src:url({F}/barlow-condensed/files/barlow-condensed-latin-600-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;position:relative}}
.c{{position:absolute;left:60px;right:60px;text-align:center}}
.k{{font:600 34px BC;letter-spacing:.4em;color:#EBC25F;padding-left:.4em}}
.h{{font:130px/0.92 Bebas;color:#FFF6E2;letter-spacing:.02em;text-shadow:0 6px 30px rgba(0,0,0,.6)}}
.ln{{position:absolute;left:0;right:0;height:3px;background:#EBC25F}}"""
FR="<div class=ln style='top:517px'></div><div class=ln style='top:1330px'></div>"
FOOT=f"""<img src="file://{P}/plaque.png" style="position:absolute;left:340px;top:1450px;width:400px;filter:drop-shadow(0 4px 12px rgba(0,0,0,.6))">
<div class=c style="top:1580px;font:600 30px BC;letter-spacing:.3em;color:#FFF6E2;padding-left:.3em">36 DERRY ST · 01902 352027</div>"""
def cap(k,h,size=130): return f"{FR}<div class='c k' style='top:330px'>{k}</div><div class='c h' style='top:382px;font-size:{size}px'>{h}</div>{FOOT}"
T={'s1':cap("THE BUILDER'S ARMS KITCHEN","TADKA LAMB CHOPS",140),
   's2':cap('TADKA LAMB CHOPS','START WITH THE MASALA',116),
   's3':cap('TADKA LAMB CHOPS','PEPPERS GO IN'),
   's4':cap('TADKA LAMB CHOPS','THEN THE CHOPS'),
   's5':cap('TADKA LAMB CHOPS','TOSSED IN THE WOK'),
   's6':cap('TADKA LAMB CHOPS','FRESH CORIANDER'),
   's7':cap('TADKA LAMB CHOPS','STRAIGHT ONTO THE SIZZLER',100),
   's8':cap('TADKA LAMB CHOPS','COME HUNGRY'),
   'end':f"""<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,19,63,.80),rgba(3,30,140,.55) 50%,rgba(4,19,63,.85))"></div>
<div style="position:absolute;left:60px;right:60px;top:360px;bottom:420px;border:2px solid #EBC25F"></div><div style="position:absolute;left:72px;right:72px;top:372px;bottom:432px;border:1px solid rgba(235,194,95,.5)"></div>
<div style="position:absolute;left:0;right:0;top:360px;bottom:420px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;text-align:center">
<img src="file://{P}/plaque.png" style="width:600px;filter:drop-shadow(0 6px 18px rgba(0,0,0,.5))">
<div style="display:flex;align-items:center;gap:16px"><div style="width:110px;height:2px;background:#EBC25F"></div><div style="width:12px;height:12px;background:#EBC25F;transform:rotate(45deg)"></div><div style="width:110px;height:2px;background:#EBC25F"></div></div>
<div style="font:190px/0.88 Bebas;color:#FFF6E2;letter-spacing:.02em">TADKA<br>LAMB CHOPS</div>
<div class=k style="text-shadow:none">SPICY · 5 PIECES · ON THE SIZZLER</div>
<div style="font:84px/1 Bebas;color:#fff;letter-spacing:.05em;margin-top:14px">01902 352027</div>
<div style="font:600 32px BC;letter-spacing:.2em;color:#FFF6E2">36 DERRY ST · WOLVERHAMPTON · WV2 1EY</div></div>"""}
async def render():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        for k,h in T.items():
            open(f'{W}/{k}.html','w').write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
            await pg.goto(f'file://{W}/{k}.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'{W}/{k}.png',omit_background=True)
        await b.close()
asyncio.run(render())

# (scene, clip, start, duration, crop centre x in 960-wide space)
SC=[('s1',6,0.0,3.0,480),('s2',1,0.2,3.0,480),('s3',2,0.3,3.0,480),('s4',3,2.4,3.0,480),
    ('s5',4,8.0,3.0,480),('s6',5,0.6,3.0,480),('s7',6,2.0,3.0,480),('s8',7,2.0,3.0,480)]
END_D=3.8; X=0.5
GRADE='eq=contrast=1.06:saturation=1.12:gamma=0.98,colorbalance=rm=0.03:bm=-0.03'
def geo(lbl,c,cx):
    w0=3840 if c>=3 else 1920; h0=w0*9/16; s=w0/960
    cw=int(h0*4/3)//2*2; x=max(0,min(w0-cw,int(cx*s-cw/2)))
    bw=int(h0*9/16)//2*2; bx=max(0,min(w0-bw,int(cx*s-bw/2)))
    return (f"[{lbl}]split[a][b];[a]crop={bw}:{int(h0)}:{bx}:0,scale=1080:1920,gblur=sigma=34,eq=brightness=-0.28:saturation=0.9[bg];"
            f"[b]crop={cw}:{int(h0)}:{x}:0,scale=1080:810:flags=lanczos,{GRADE}[fg];[bg][fg]overlay=0:520")

args=['ffmpeg','-y','-loglevel','error']; parts=[]; durs=[]
for i,(n,c,ss,d,cx) in enumerate(SC):
    args+=['-ss',str(ss),'-t',str(d+X),'-i',f'{W}/c{c}.mov','-loop','1','-framerate','30','-t',str(d+X),'-i',f'{W}/{n}.png']
    parts.append(f"{geo(f'{2*i}:v',c,cx)},fps=30,setsar=1[v{i}];[{2*i+1}:v]format=rgba,fade=t=in:st=0.05:d=0.25:alpha=1[o{i}];"
                 f"[v{i}][o{i}]overlay=shortest=1,format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS[s{i}]")
    durs.append(d)
# end card: blurred clip underneath, centred title card fades in
k=len(SC)
args+=['-ss','2.8','-t',str(END_D+X),'-i',f'{W}/c7.mov','-loop','1','-framerate','30','-t',str(END_D+X),'-i',f'{W}/end.png']
parts.append(f"[{2*k}:v]crop=2160:2160:840:0,scale=1080:1920:flags=lanczos,gblur=sigma=26,eq=brightness=-0.1,fps=30,setsar=1[bg{k}];"
             f"[{2*k+1}:v]format=rgba,fade=t=in:st=0.1:d=0.45:alpha=1[oe];[bg{k}][oe]overlay=shortest=1,format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS[s{k}]")
durs.append(END_D)
# chain crossfades
cur='s0'; acc=durs[0]
for i in range(1,len(durs)):
    off=sum(durs[:i])-i*X
    parts.append(f"[{cur}][s{i}]xfade=transition=fade:duration={X}:offset={off:.3f}[x{i}]")
    cur=f'x{i}'
fc=';'.join(parts).replace('[s0]','[s0]')
OUT='/home/claude/builders_arms_tadka_lamb_chops_v4_smooth.mp4'
tmp=OUT[:-4]+'.tmp.mp4'
r=subprocess.run(args+['-filter_complex',fc,'-map',f'[{cur}]','-an','-c:v','libx264','-preset','medium','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-r','30','-movflags','+faststart',tmp],capture_output=True,text=True)
if r.returncode: print(r.stderr[-1500:]); raise SystemExit
os.replace(tmp,OUT)
print('dur',subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',OUT]).decode().strip())
