import subprocess, numpy as np, os
W,H=1080,1920; IN='xmas_base.mp4'; OUT='/home/claude/builders_arms_christmas_new_menu.mp4'
rng=np.random.default_rng(7); N=170
x=rng.uniform(0,W,N); y=rng.uniform(-H,H,N); r=rng.uniform(2.5,9,N); vy=r*0.9+rng.uniform(0.5,1.5,N); ph=rng.uniform(0,6.28,N); op=rng.uniform(0.45,0.95,N)
spr={}
def sprite(rad):
    k=int(rad*2.2)+1; g=np.mgrid[-k:k+1,-k:k+1].astype(np.float32); d=np.sqrt(g[0]**2+g[1]**2)
    return np.clip(1-(d/rad)**2,0,1)**1.5
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',IN,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-an','snow.tmp.mp4'],stdin=subprocess.PIPE)
t=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    yy=(y+vy*t)%(H+60)-30; xx=x+np.sin(ph+t*0.04)*18
    for i in range(N):
        rr=round(r[i]*2)/2
        if rr not in spr: spr[rr]=sprite(rr)
        s=spr[rr]; k=s.shape[0]//2; cx,cy=int(xx[i]),int(yy[i])
        x0,x1,y0,y1=cx-k,cx+k+1,cy-k,cy+k+1
        if x1<=0 or y1<=0 or x0>=W or y0>=H: continue
        sx0,sy0=max(0,-x0),max(0,-y0); x0c,y0c=max(0,x0),max(0,y0); x1c,y1c=min(W,x1),min(H,y1)
        a=s[sy0:sy0+(y1c-y0c),sx0:sx0+(x1c-x0c),None]*op[i]
        reg=f[y0c:y1c,x0c:x1c]; f[y0c:y1c,x0c:x1c]=reg+(255-reg)*a
    enc.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes()); t+=1
enc.stdin.close(); enc.wait(); os.replace('snow.tmp.mp4',OUT); print('frames',t)
