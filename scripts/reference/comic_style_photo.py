import cv2, numpy as np
from PIL import Image, ImageOps
def toon(path, strength=1.0):
    im=np.asarray(ImageOps.exif_transpose(Image.open(path)).convert('RGB'))
    bgr=cv2.cvtColor(im,cv2.COLOR_RGB2BGR)
    h,w=bgr.shape[:2]; s=1400/max(h,w); bgr=cv2.resize(bgr,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
    # painterly smoothing
    sm=bgr.copy()
    for _ in range(3): sm=cv2.bilateralFilter(sm,9,40,7)
    sm=cv2.edgePreservingFilter(sm,flags=1,sigma_s=40,sigma_r=0.35)
    # colour quantise (k-means in Lab)
    lab=cv2.cvtColor(sm,cv2.COLOR_BGR2LAB).reshape(-1,3).astype(np.float32)
    K=22; _,lbl,cen=cv2.kmeans(lab,K,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,12,1.0),2,cv2.KMEANS_PP_CENTERS)
    q=cen[lbl.flatten()].reshape(sm.shape).astype(np.uint8); q=cv2.cvtColor(q,cv2.COLOR_LAB2BGR)
    q=cv2.addWeighted(q,0.7,sm,0.3,0)
    # ink lines
    g=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY); g=cv2.medianBlur(g,7)
    e=cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY,13,7)
    inv=(255-e); n,lab_,st,_=cv2.connectedComponentsWithStats(inv,8)
    keep=np.zeros(n,bool); keep[1:]=st[1:,cv2.CC_STAT_AREA]>=60
    inv=np.where(keep[lab_],255,0).astype(np.uint8); e=255-inv
    e=cv2.GaussianBlur(e,(3,3),0).astype(np.float32)/255
    out=q.astype(np.float32)*(0.35+0.65*e[...,None])
    # punchy colour
    hsv=cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[...,1]=np.clip(hsv[...,1]*1.35,0,255); hsv[...,2]=np.clip((hsv[...,2]-128)*1.12+132,0,255)
    out=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2RGB)
    return Image.fromarray(out)
if __name__=='__main__':
    import sys
    for n in ['sign','mixy','fire','skew','wings','smoke','table']:
        toon(f'src/{n}.jpg').save(f'src/t_{n}.jpg',quality=92)
