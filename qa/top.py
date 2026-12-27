import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
import cv2,numpy as np
port=server(); ims=[]
with sync_playwright() as p:
    b=browser(p)
    for w,h in ((402,655),(402,760),(390,664),(375,553),(360,600),(430,740)):
        pg=page(b,w,h,1,hour=11); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(2600); q=f'/tmp/t{w}{h}'; pg.screenshot(path=q+'a.png')
        m=pg.evaluate("(()=>{const f=document.querySelector('#dw').getBoundingClientRect(),b=document.querySelector('#bub').getBoundingClientRect(),t=document.querySelector('#time').getBoundingClientRect();return{mirrorTop:Math.round(f.top),bubble:[Math.round(b.top),Math.round(b.right)],switchBottom:Math.round(t.bottom)}})()")
        pg.click('[data-act=sample]'); pg.wait_for_timeout(2500); pg.screenshot(path=q+'b.png'); m2=pg.evaluate("Math.round(document.querySelector('#dw').getBoundingClientRect().top)"); pg.click('[data-act=begin]'); pg.wait_for_timeout(1500); pg.click('.go'); pg.wait_for_timeout(1500); print(w,h,m,'today',m2,'after routine',pg.evaluate("Math.round(document.querySelector('#dw').getBoundingClientRect().top)"),pg.errs); ims+=[q+'a.png',q+'b.png']
    b.close()
c=np.full((780,12*300,3),200,np.uint8)
for i,f in enumerate(ims): a=cv2.imread(f); k=290/a.shape[1]; a=cv2.resize(a,None,fx=k,fy=k,interpolation=3); c[5:5+a.shape[0],i*300+5:i*300+295]=a
cv2.imwrite('qa/top.png',c[:560])
