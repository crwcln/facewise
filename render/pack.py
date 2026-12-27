"""Finished renders to small WebP files, plus soft-focus copies of the room for close-ups."""
import cv2, numpy as np, glob, os
from PIL import Image
O='../site/img'; os.makedirs(O, exist_ok=True); tot=0
def put(im, name, q):
    global tot; p=f'{O}/{name}.webp'; im.save(p,'WEBP',quality=q,method=6); tot+=os.path.getsize(p)
for m in ('am','pm'):
    if not os.path.exists(f'out/bg_{m}.png'): continue
    a=cv2.imread(f'out/bg_{m}.png').astype(np.float32)/255; h,w=a.shape[:2]
    # the brightest light rolls off to warm white instead of clipping to yellow
    L=a@np.array([.0722,.7152,.2126],np.float32); t=np.clip((L-.90)/.09,0,1); t=(t*t*(3-2*t)*.8)[...,None]; a=a*(1-t)+np.array([.925,.968,1.0],np.float32)*t
    a=(np.clip(a,0,1)*255+.5).astype(np.uint8); put(Image.fromarray(a[...,::-1]), f'bg_{m}', 86)
    # focus falls off behind the shelf edge: sharp at the bottles' feet, soft on the wall
    s=a.astype(np.float32); b1=cv2.GaussianBlur(s,(0,0),4); b2=cv2.GaussianBlur(s,(0,0),10)
    v=3.8525-(np.arange(h)+.5)/h*4.9; t1=np.clip((v-.0)/.16,0,1)[:,None,None]; t2=np.clip((v-.12)/.5,0,1)[:,None,None]
    f=s*(1-t1)+b1*t1; f=f*(1-t2)+b2*t2; put(Image.fromarray(f.clip(0,255).astype(np.uint8)[...,::-1]), f'bf_{m}', 82)
for p in sorted(glob.glob('out/*_[ap]m.png')):
    n=os.path.basename(p)[:-4]
    if n.startswith(('bg_','_')): continue
    a=cv2.imread(p,-1)
    # keep the contact shadow, drop the wide haze around it
    haze=(np.abs(a[...,:3].astype(int)-np.array([0x5C,0x7A,0xA8])).max(-1)<9)&(a[...,3]<250); A=a[...,3].astype(np.float32); A[haze]=np.clip((A[haze]-30)/(255-30),0,1)*255*1.12; a[...,3]=np.clip(A,0,255).astype(np.uint8)
    put(Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGRA2RGBA)), n, 84)
print('total KB', tot//1024)
