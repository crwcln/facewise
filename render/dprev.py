import cv2,numpy as np
O='/home/claude/facewise/render/out/dewey/'
def over(bg,f):
    a=cv2.imread(O+f+'.png',-1).astype(np.float32); A=a[...,3:]/255; return a[...,:3]*A+bg*(1-A)
def comp(mode,layers):
    h,w=cv2.imread(O+'body_am.png').shape[:2]; bg=np.full((h,w,3),(226,236,255) if mode=='am' else (214,230,253),np.float32)
    for l in layers: bg=over(bg,f'{l}_{mode}')
    return bg
if __name__=='__main__':
    r=np.hstack([comp('am',('armU','armD','body','open')),comp('am',('armU','armD','body','happy')),comp('pm',('armD','body','shut')),comp('pm',('armU','armD','body','open'))])
    cv2.imwrite('/home/claude/facewise/qa/dw.png',r.astype(np.uint8))
    hd=cv2.imread(O+'head.png',-1).astype(np.float32); H=hd.shape[0]; row=np.full((H,H+700,3),(227,237,255),np.float32); A=hd[...,3:]/255; row[:,:H]=hd[...,:3]*A+row[:,:H]*(1-A); x=H+20
    for s in (192,128,96,72,44):
        t=cv2.resize(hd,(s,s),interpolation=cv2.INTER_AREA); a=t[...,3:]/255; row[40:40+s,x:x+s]=t[...,:3]*a+row[40:40+s,x:x+s]*(1-a); x+=s+24
    cv2.imwrite('/home/claude/facewise/qa/dh.png',row.astype(np.uint8))
