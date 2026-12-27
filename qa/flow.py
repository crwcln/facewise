import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
import cv2, numpy as np
Q='/home/claude/facewise/qa/shots/'; os.makedirs(Q,exist_ok=True)
FAKE="""(()=>{const s=async(input,o={})=>{await new Promise(r=>setTimeout(r,500));const t='Yes, but keep them apart. Shave first, moisturize, and save the niacinamide for another night if your skin feels raw. If it stings, skip it until the next day.';if(o.onText){for(let i=20;i<t.length;i+=30){o.onText({text:t.slice(0,i),delta:''});await new Promise(r=>setTimeout(r,60))}o.onText({text:t,delta:''})}window.__asked=input;return{text:t,truncated:false}};
s.json=async(p,o)=>{window.__img=o.images.map(b=>[b.type,b.size]);await new Promise(r=>setTimeout(r,1400));return{usable:true,notes:[{topic:'shine',where:'nose and forehead',text:'Light catches your nose and the middle of your forehead.'},{topic:'dry',where:'cheeks',text:'A few flaky spots near the corners of your mouth.'}],doctor:false}};
s.limits=async()=>({maxPromptBytes:262144,images:{maxCount:4,maxInputBytes:2e7,mediaTypes:['image/jpeg']}});
window.claude={use:async n=>n==='sample'?s:n==='downloads'?{save:async r=>{window.__file=r;return{status:'saved'}}}:null}})()"""
def grid(names,out,cols=4):
    a=[cv2.imread(Q+n+'.png') for n in names]; H=max(i.shape[0] for i in a); W=a[0].shape[1]; g=24; rows=(len(a)+cols-1)//cols
    c=np.full((rows*(H+g)+g,cols*(W+g)+g,3),200,np.uint8)
    for i,im in enumerate(a): r,k=divmod(i,cols); c[g+r*(H+g):g+r*(H+g)+im.shape[0], g+k*(W+g):g+k*(W+g)+W]=im
    cv2.imwrite('/home/claude/facewise/qa/'+out,c)
if __name__=='__main__':
    w,h=(int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '390x720').split('x')); port=server()
    with sync_playwright() as p:
        b=browser(p); pg=page(b,w,h,2,extra=FAKE,timezone_id='America/New_York',permissions=['camera']); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(1800)
        n=[0]; names=[]
        def shot(t,ms=1100): pg.wait_for_timeout(ms); names.append(t); pg.screenshot(path=Q+t+'.png')
        def tap(s): pg.click(s)
        tap('[data-act=start]'); shot('q1'); tap('[data-v=combo]'); shot('q2',1500); tap('[data-v=sometimes]'); shot('q3',1500); tap('[data-v=shine]'); tap('[data-v=tone]'); pg.wait_for_timeout(200); shot('q3b',200); tap('[data-act=qnext]'); shot('q4',1500); tap('[data-v=some]'); shot('q5',1500); tap('[data-v=fragrance]'); tap('[data-act=qnext]'); shot('q6',1300); tap('[data-v=cream]'); tap('[data-v=sun]'); shot('q6b',1000); tap('[data-act=qnext]'); shot('q7',1400); tap('[data-v="40"]')
        shot('p1',1700); tap('[data-act=camOpen]'); shot('p2',1500); tap('[data-act=camSnap]'); shot('p3',900); tap('[data-act=lookNow]'); shot('p4',700); shot('p5',1800); tap('[data-act=useNotes]'); shot('r1',2300)
        tap('.stack [data-to=shelf]'); shot('s1',900); pg.click('.prod >> nth=1'); shot('s2',900); pg.evaluate("document.querySelector('.sheet .in').scrollTop=9999"); shot('s3',300)
        if pg.query_selector('[data-act=swap]'): pg.click('[data-act=swap] >> nth=0'); shot('s4',900)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(600); tap('.tabs [data-to=photos]'); shot('f1',700); tap('.tabs [data-to=ask]'); shot('a1',700); pg.click('.chip >> nth=0'); shot('a2',2200)
        tap('.tabs [data-to=today]'); shot('t1',1500); pg.evaluate("document.querySelector('.pane:not(.out)').scrollTop=9999"); shot('t2',300); pg.evaluate("document.querySelector('.pane:not(.out)').scrollTop=0")
        tap('[data-act=begin]'); shot('w1',2300); tap('[data-act=step]'); shot('w2',1900); tap('[data-act=step]'); shot('w3',1900)
        while pg.query_selector('.pane:not(.out) [data-act=step]'): tap('.pane:not(.out) [data-act=step]'); pg.wait_for_timeout(1500)
        shot('w4',900); tap('.pane:not(.out) [data-to=today]'); pg.wait_for_timeout(900); tap('#time'); shot('m1',1700)
        if pg.query_selector('[data-act=shaveToday]'): tap('[data-act=shaveToday]'); shot('m2',1300)
        tap('[data-act=begin]'); shot('m3',2300); tap('[data-act=step]'); shot('m4',1900)
        tap('.bar .go'); pg.wait_for_timeout(700); pg.click('[data-act=reminders]'); shot('n1',800); pg.click('[data-act=ics]'); pg.wait_for_timeout(300); shot('n2',200)
        print(pg.evaluate("window.__file&&window.__file.data")); print(pg.evaluate("window.__img")); print(pg.errs); b.close()
    grid(names[:10],'g1.png',5); grid(names[10:20],'g2.png',5); grid(names[20:30],'g3.png',5); grid(names[30:],'g4.png',5); print(names)
