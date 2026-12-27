"""Dewey's layers to small WebP files."""
import cv2, numpy as np, os, json
from PIL import Image
D='out/dewey'; O='../site/img'; tot=0
def load(n):
    a=cv2.imread(f'{D}/{n}.png',-1); a[a[...,3]<4]=0; return a
def rs(a,w,h):
    """resize without dark edges: colour travels with its alpha"""
    f=a.astype(np.float32); f[...,:3]*=f[...,3:]/255; k=w/a.shape[1]; g=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    g[...,:3]/=np.maximum(g[...,3:]/255,1e-3); return g.clip(0,255).astype(np.uint8)
def put(a,name,q=86,w=None):
    global tot
    if w: a=rs(a,w,round(a.shape[0]*w/a.shape[1]))
    im=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA))
    p=f'{O}/{name}.webp'; im.save(p,'WEBP',quality=q,method=6); tot+=os.path.getsize(p); return im.size
for m in('am','pm'):
    print(put(load(f'w-face_{m}'),f'dw-face_{m}'))
    for e in('open','shut','happy'): put(load(f'w-{e}_{m}'),f'dw-{e}_{m}',84)
for n in('body','armU','armD','open','shut','happy'): print(n,put(load(f'{n}_am'),f'dy-{n}',84,560))
h=load('head'); ys,xs=np.where(h[...,3]>10); h=h[ys.min():ys.max()+1,xs.min():xs.max()+1]; print('head',put(h,'dw-head',88,168))
# logo files: see-through, and an app icon
s=1024; k=900/max(h.shape[:2]); g=rs(h,round(h.shape[1]*k),round(h.shape[0]*k)); c=np.zeros((s,s,4),np.uint8); y=(s-g.shape[0])//2; x=(s-g.shape[1])//2; c[y:y+g.shape[0],x:x+g.shape[1]]=g; cv2.imwrite('../logo/facewise-logo.png',c)
k=690/max(h.shape[:2]); g=rs(h,round(h.shape[1]*k),round(h.shape[0]*k)).astype(np.float32); bg=np.zeros((s,s,3),np.float32); yy=np.linspace(0,1,s)[:,None,None]; bg[:]=np.array([227,238,255])*(1-yy)+np.array([203,221,255])*yy
y=(s-g.shape[0])//2; x=(s-g.shape[1])//2; A=np.zeros((s,s),np.float32); A[y:y+g.shape[0],x:x+g.shape[1]]=g[...,3]/255
sh=cv2.GaussianBlur(np.roll(A,34,0),(0,0),34)[...,None]*.26; bg=bg*(1-sh)+np.array([110,140,205],np.float32)*sh
r=bg[y:y+g.shape[0],x:x+g.shape[1]]; a=g[...,3:]/255; bg[y:y+g.shape[0],x:x+g.shape[1]]=g[...,:3]*a+r*(1-a); cv2.imwrite('../logo/facewise-icon.png',bg.clip(0,255).astype(np.uint8))
print('KB',tot//1024)
