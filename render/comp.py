"""Preview: put bottles on the shelf the way the page will."""
import cv2, numpy as np, json, sys
meta=json.load(open('out/meta.json')); P=130
def comp(bgf, mode, items, out, crop=(-2.0,2.0)):
    bg=cv2.imread(bgf).astype(np.float32); s=P/(bg.shape[1]/8.2); bg=cv2.resize(bg,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR); H,W=bg.shape[:2]
    v0=1.42*np.cos(np.radians(9))-2.45
    ws=[meta[k]['w']-.34 for k in items]; gap=.10; tot=sum(ws)+gap*(len(items)-1); x=-tot/2-.02
    for k,w in zip(items,ws):
        m=meta[k]; cx=x+w/2; x+=w+gap
        fs=[f'out/{k}_{mode}.png']
        if m['head']: fs = fs+[f'out/{k}-top_{mode}.png'] if k in('cream','treat') else [f'out/{k}-top_{mode}.png']+fs
        for f in fs:
            a=cv2.imread(f,-1).astype(np.float32); A=a[...,3:]/255; h,wd=a.shape[:2]
            L=int(round((cx+4.1)*P-wd/2)); B=int(round(H-((-.047-v0)*P)+m['b']*P)); T=B-h
            r=bg[T:B,L:L+wd]; bg[T:B,L:L+wd]=a[...,:3]*A+r*(1-A)
    l,r=int((crop[0]+4.1)*P),int((crop[1]+4.1)*P); cv2.imwrite(out,bg[:,l:r].astype(np.uint8))
if __name__=='__main__':
    comp('../qa/bg_pm.png','pm',['wash','treat','cream'],'../qa/c_pm.png'); comp('../qa/bg_am.png','am',['rinse','cream','sun'],'../qa/c_am.png')
    comp('../qa/bg_pm.png','pm',['wash','shave','balm'],'../qa/c_pm2.png'); a=[cv2.imread(f'../qa/{n}.png') for n in('c_pm','c_am','c_pm2')]; cv2.imwrite('../qa/c.png',np.hstack(a))
