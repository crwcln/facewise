"""Turn the light passes into small tiles the page can tint: paint map, gloss, cap mask, shadow."""
import cv2, numpy as np, json, os, sys
from PIL import Image
D='out/b'; O='../site/img/b'; os.makedirs(O,exist_ok=True); meta=json.load(open(f'{D}/meta.json')); tot=0
dec=lambda s: np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); enc=lambda l: np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
NEU=float(dec(np.array(231/255.))); SH=(0xA8,0x7A,0x5C)
def rd(p):
    a=cv2.imread(p,-1).astype(np.float32); a/=65535. if a.max()>255 else 255.; a=a[...,[2,1,0,3]]; a[a[...,3]<.004]=0; return a
def split(w,k):
    """paint map M (multiplies the colour) and gloss O (laid over it), in the page's own colour space"""
    A=w[...,3]; W=dec(w[...,:3]); K=np.minimum(dec(k[...,:3]),W); d=np.maximum(W-K,0)/NEU
    c1,c2,cm=.8,.3,.55; o1,o2,om=enc(K+d*c1),enc(K+d*c2),enc(K+d*cm); s1,s2,sm=[float(enc(np.array(c))) for c in(c1,c2,cm)]
    m=np.maximum((o1-o2)/(s1-s2),0); q=o1-m*s1; neg=q<0; m=np.where(neg,o1/s1,m); q=np.maximum(q,0)
    al=q.max(-1); mm=m.max(-1); fx=np.clip((.20-mm)/.16,0,1); fx=fx*fx*(3-2*fx); al=np.clip(al+(1-al)*fx,0,1); al=np.where(A>0,al,0)
    M=np.clip(m/np.maximum(1-al,.02)[...,None],0,1); Ov=np.clip((om-(1-al)[...,None]*M*sm)/np.maximum(al,.004)[...,None],0,1)
    return M,Ov,al,A
def fill(rgb,a,it=3):
    """bleed colour past the edge so scaling never picks up black"""
    v=(a>.5).astype(np.float32); r=rgb*v[...,None]
    for _ in range(it):
        n=cv2.blur(r,(5,5)); w=cv2.blur(v,(5,5)); add=(v<.5)&(w>0); r[add]=(n/np.maximum(w,1e-4)[...,None])[add]; v=np.maximum(v,(w>0).astype(np.float32))
    return r
def tile(rgb,a): return np.dstack([rgb,a])
def shadow(s,A,b,ppu):
    sh=s[...,3]; m=cv2.resize(A,(sh.shape[1],sh.shape[0]),interpolation=cv2.INTER_AREA); hp=ppu/2; free=(m<.004).astype(np.float32); r=max(2,hp/22)
    num=cv2.GaussianBlur(sh*free,(0,0),r); den=cv2.GaussianBlur(free,(0,0),r); As=np.where(free>0,sh,num/np.maximum(den,1e-3)); hh=As.shape[0]; cut=max(0,int(hh-(b+.2)*hp)); ramp=int(.06*hp)+1
    As[:cut]=0; As[cut:cut+ramp]*=np.linspace(0,1,ramp)[:,None]; ex=int(.1*hp)+1; As*=np.minimum(1,np.minimum(np.arange(As.shape[1]),np.arange(As.shape[1])[::-1])/ex)[None,:]
    As=cv2.GaussianBlur(As,(0,0),1); As=np.clip((As-.118)/(1-.118),0,1)*1.12
    return cv2.resize(As,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_LINEAR)
def save(im,name,q):
    global tot
    im=(im.clip(0,1)*255+.5).astype(np.uint8); p=f'{O}/{name}.webp'; Image.fromarray(im).save(p,'WEBP',quality=q,method=6,exact=False); tot+=os.path.getsize(p); return os.path.getsize(p)
def small(im,f):
    p=im.copy(); p[...,:3]*=p[...,3:]; g=cv2.resize(p,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); g[...,:3]/=np.maximum(g[...,3:],1e-3); return g
def over(top,bot):
    a=top[...,3:]; b=bot[...,3:]; o=a+b*(1-a); return np.dstack([(top[...,:3]*a+bot[...,:3]*b*(1-a))/np.maximum(o,1e-4),o])
if __name__=='__main__':
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else meta):
        mt=meta[k]; mk=rd(f'{D}/{k}_m.png') if os.path.exists(f'{D}/{k}_m.png') else None; szs=[]
        for mode in('am','pm'):
            w,kk=rd(f'{D}/{k}_{mode}_bw.png'),rd(f'{D}/{k}_{mode}_bk.png'); H,Wd=w.shape[:2]; ppu=Wd/mt['w']; M,Ov,al,A=split(w,kk); cap=(mk[...,0]*(mk[...,3]>.01)) if mk is not None else np.zeros((H,Wd),np.float32)
            sh=shadow(rd(f'{D}/{k}_{mode}_s.png'),A,.17,ppu); shc=np.ones((H,Wd,3),np.float32)*np.array(SH)/255.
            rows=[np.hstack([tile(fill(M,A),A),tile(Ov,al)]),np.hstack([tile(np.zeros((H,Wd,3)),cap),tile(shc,sh)])]
            if mt['head']:
                hM,hO,hal,hA=split(rd(f'{D}/{k}_{mode}_hw.png'),rd(f'{D}/{k}_{mode}_hk.png')); rows.append(np.hstack([tile(fill(hM,hA),hA),tile(hO,hal)]))
            szs.append(save(np.vstack(rows),f'{k}_{mode}',86))
            if mode=='am':
                # one small closed bottle for lists
                if mt['head']:
                    bM,bO=tile(fill(M,A),A),tile(Ov,al); tM,tO=tile(fill(hM,hA),hA),tile(hO,hal)
                    if mt['under']: cM=over(bM,tM); vis=(1-A); cO=np.dstack([np.where((A>.5)[...,None],Ov,hO),np.where(A>.5,al,hal)]); cc=np.maximum(cap*A,hA*vis)
                    else: cM=over(tM,bM); cO=np.dstack([np.where((hA>.5)[...,None],hO,Ov),np.where(hA>.5,hal,al)]); cc=np.maximum(hA,cap*(1-hA))
                else: cM,cO,cc=tile(fill(M,A),A),tile(Ov,al),cap
                f=150/ppu; t=[small(q,f) for q in(cM,cO,tile(np.zeros((H,Wd,3)),cc),tile(shc,sh))]; szs.append(save(np.vstack([np.hstack(t[:2]),np.hstack(t[2:])]),f'{k}_s',84))
        print(k,szs)
    print('KB',tot//1024)
