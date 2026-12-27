import cv2,numpy as np,json
D='/home/claude/facewise/render/out/b/'; m=json.load(open(D+'meta.json')); row=[]; H=330
for k in m:
    w=cv2.imread(D+f'{k}_am_bw.png',-1).astype(np.float32)/257; bg=np.full((H,w.shape[1],3),(226,236,255),np.float32)
    def put(a):
        A=a[...,3:]/255; y=H-a.shape[0]; bg[y:]=a[...,:3]*A+bg[y:]*(1-A)
    if m[k]['head']:
        h=cv2.imread(D+f'{k}_am_hw.png',-1).astype(np.float32)/257
        (put(h),put(w)) if m[k]['under'] else (put(w),put(h))
    else: put(w)
    bg=np.ascontiguousarray(bg.clip(0,255).astype(np.uint8)); cv2.putText(bg,k,(8,20),0,.5,(90,66,112),1,cv2.LINE_AA); row.append(bg)
a=np.hstack(row[:8]); b=np.hstack(row[8:]); W=max(a.shape[1],b.shape[1]); f=lambda x: np.hstack([x,np.full((H,W-x.shape[1],3),(226,236,255),np.uint8)]); cv2.imwrite('/home/claude/facewise/qa/shapes.png',np.vstack([f(a),f(b)]))
