import subprocess, numpy as np, os, math
from PIL import Image
W,H,FPS=1080,1920,30
G='/home/claude/work/gta'
GRADE='eq=contrast=1.08:saturation=1.28:brightness=0.01,colorbalance=rs=-0.03:bs=0.09:rm=0.02:bm=0.03:rh=0.07:bh=-0.05'
def ov(name):
    a=np.asarray(Image.open(f'{G}/o_{name}.png').convert('RGBA')).astype(np.float32)/255
    ys,xs=np.where(a[...,3]>0.002); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return (a[y0:y1,x0:x1],y0,x0)
OV={n:ov(n) for n in ['load_title','phone1','phone2','mission','sub1','sub2','hud','stars0','stars1','stars2','stars3','stars4','stars5',
                      'p_tikka','p_wings','p_fish','p_grill','cine','passed','prices','end']}
SPIN=Image.open(f'{G}/o_spinner.png').convert('RGBA').crop((0,0,90,90))
def put(f,o,alpha=1.0,dx=0,dy=0):
    if alpha<=0: return f
    a,y0,x0=o; y0+=dy; x0+=dx; h,w=a.shape[:2]
    ya,yb=max(0,y0),min(H,y0+h); xa,xb=max(0,x0),min(W,x0+w)
    if ya>=yb or xa>=xb: return f
    s=a[ya-y0:yb-y0, xa-x0:xb-x0]; m=s[...,3:4]*alpha
    f[ya:yb,xa:xb]=f[ya:yb,xa:xb]*(1-m)+s[...,:3]*255*m
    return f
def ease(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def eout(t): t=min(1,max(0,t)); return 1-(1-t)**3
# vignette + neon edge glow
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H/2)/(H*0.62))**2)
VIG=np.clip(1-0.45*np.clip(r-0.55,0,1)**1.4,0,1)[...,None].astype(np.float32)
t=(yy/H)[...,None]
GLOW=(np.concatenate([np.ones_like(t)*255, 70+0*t, 160+0*t],2)*np.clip(0.16-t*0.5,0,1) + np.concatenate([110+0*t,40+0*t,255+0*t],2)*np.clip((t-0.78)*0.7,0,1)).astype(np.float32)
def look(f): return f*VIG+GLOW*(1-f/255)
def clip(src,ss,n,mode='v',cx=0.5,speed=1.0):
    if mode=='v':   # landscape -> full-bleed vertical crop
        vf=f"crop=ih*9/16:ih:(iw-ih*9/16)*{cx}:0,scale={W}:{H}:flags=lanczos"
    elif mode=='n': vf=f"scale={W}:{H}:flags=lanczos"            # already vertical
    else:           # cinematic band 1080x1100
        vf=f"scale=-2:1100:flags=lanczos,crop={W}:1100:(iw-{W})*{cx}:0,pad={W}:{H}:0:410:black"
    vf+=f",{GRADE},setpts=PTS/{speed},fps={FPS}"
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(ss),'-i',src,'-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    last=None
    for _ in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3: last=np.frombuffer(b,np.uint8).reshape(H,W,3)
        yield last.astype(np.float32)
    p.stdout.close(); p.wait()
def flash(f,i,n=5,s=0.75):
    if i<n: f=f+(255-f)*s*(1-i/n)
    return f
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart','-an',f'{G}/gta.tmp.mp4'],stdin=subprocess.PIPE)
def out(f): enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
HUD=lambda f,k: put(put(f,OV['hud']),OV[f'stars{k}'])

# S1 loading screen (3.8s)
art=Image.open(f'{G}/load_art.jpg').convert('RGB')
N=114
for i in range(N):
    s=1+0.05*i/N; im=art.resize((int(W*s),int(H*s)),Image.BICUBIC); x=(im.width-W)//2; y=(im.height-H)//2
    f=np.asarray(im.crop((x,y,x+W,y+H))).astype(np.float32)
    put(f,OV['load_title'],ease((i-6)/14))
    sp=np.asarray(SPIN.rotate(-i*12,resample=Image.BICUBIC)).astype(np.float32)/255
    put(f,(sp,1450,920),1)
    if i<8: f=f*(i/8)
    if i>N-6: f=f*((N-i)/6)
    out(f)
# S2 phone over the empty table (3.2s)
A='/mnt/user-data/attachments/9324171d-32a6-5ed7-8485-c6a9b3495b00/'
N=96; fr=clip(A+'74ed07c0-IMG_0532.mov',0.0,N,'v',0.45)
for i,f in enumerate(fr):
    f=look(f); f=HUD(f,0)
    dy=int(900*(1-eout((i-4)/14))); ph='phone1' if i<44 else 'phone2'
    if i>=44 and i<50: dy-=int(14*math.sin((i-44)/6*math.pi))
    put(f,OV[ph],1,0,dy)
    if i<6: f=f*(i/6)
    out(f)
# S3 mission start over wings in the tandoor (3.2s)
N=96; fr=clip(A+'51e3c8d1-IMG_0674.mov',1.0,N,'n')
for i,f in enumerate(fr):
    f=look(f); f=HUD(f,0)
    a=ease((i-3)/10)*(1-ease((i-66)/10)); sc=0
    put(f,OV['mission'],a)
    put(f,OV['sub1'],ease((i-16)/8))
    out(flash(f,i))
# S4 montage with pickups and rising wanted level
M=[('116e8aa3-IMG_0530.mov',2.0,51,'v',0.5,'p_tikka',1,None),
   ('51e3c8d1-IMG_0674.mov',6.5,51,'n',0.5,'p_wings',2,None),
   ('001d958b-IMG_0524.mov',0.5,60,'v',0.5,'p_fish',3,None),
   ('7efccd66-grills_sizzle_-_Copy.MOV',0.1,69,'b',0.35,'p_grill',5,'sub2')]
for src,ss,N,mode,cx,pk,k,sub in M:
    fr=clip(A+src,ss,N,mode,cx)
    for i,f in enumerate(fr):
        f=look(f)
        kk=k if (i>=12 or (i//3)%2==0) else k-1
        if k==5: kk=5 if (i//4)%2==0 or i>30 else (3 if i<12 else 4)
        f=HUD(f,kk)
        put(f,OV[pk],ease(i/6)*(1-ease((i-N+6)/6)),int(-420*(1-eout(i/8))))
        if sub: put(f,OV[sub],ease((i-6)/8))
        out(flash(f,i))
# S5 sizzler lands on the table, cinematic band (4.0s)
N=120; fr=clip(A+'74ed07c0-IMG_0532.mov',4.2,N,'b',0.62)
for i,f in enumerate(fr):
    f=look(f); put(f,OV['cine'],ease((i-24)/14)); out(flash(f,i,6,0.6))
# S6 mission passed over the grill on the flame, slowed (3.6s)
N=108; fr=clip(A+'001d958b-IMG_0524.mov',2.0,N,'v',0.5,0.6)
for i,f in enumerate(fr):
    f=look(f); d=ease(i/10)*0.55; g=f.mean(2,keepdims=True); f=(f*(1-d)+g*d)*(1-0.3*ease(i/10))
    a=ease((i-6)/8); s=int(30*(1-eout((i-6)/10)))
    put(f,OV['passed'],a,0,-s)
    out(flash(f,i,4,0.9))
# S7 end card on the loading art (3.6s)
N=108
for i in range(N):
    s=1.05-0.04*i/N; im=art.resize((int(W*s),int(H*s)),Image.BICUBIC); x=(im.width-W)//2; y=(im.height-H)//2
    f=np.asarray(im.crop((x,y,x+W,y+H))).astype(np.float32)
    put(f,OV['end'],ease(i/10))
    if i<6: f=f*(0.4+0.6*i/6)
    out(f)
enc.stdin.close(); enc.wait()
os.replace(f'{G}/gta.tmp.mp4','/home/claude/builders_arms_mission_mixed_grill.mp4')
print('done')
