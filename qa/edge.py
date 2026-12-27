import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE,Q
import cv2, numpy as np
port=server(); U=f'http://127.0.0.1:{port}/index.html'
FACE="""async (days)=>{const mk=(skin,shine)=>new Promise(r=>{const c=document.createElement('canvas');c.width=900;c.height=1260;const g=c.getContext('2d');g.fillStyle='#DCE3DC';g.fillRect(0,0,900,1260);g.fillStyle='#6b4a3a';g.beginPath();g.ellipse(450,500,290,360,0,0,7);g.fill();g.fillStyle=skin;g.beginPath();g.ellipse(450,600,240,320,0,0,7);g.fill();g.fillRect(360,860,180,240);g.fillStyle='rgba(255,255,255,'+shine+')';g.beginPath();g.ellipse(450,400,130,60,0,0,7);g.fill();g.fillStyle='#4a332a';for(const x of[355,545]){g.beginPath();g.ellipse(x,580,26,14,0,0,7);g.fill()}g.strokeStyle='#a0604e';g.lineWidth=12;g.beginPath();g.arc(450,730,70,.3,2.84);g.stroke();c.toBlob(r,'image/jpeg',.9)});
 const db=await new Promise(r=>{const q=indexedDB.open('facewise',1);q.onupgradeneeded=()=>q.result.createObjectStore('photos',{keyPath:'id'});q.onsuccess=()=>r(q.result)});let i=0;for(const d of days){const b=await mk(i%2?'#d9a184':'#cf957a',i?.12:.45);await new Promise(r=>{const t=db.transaction('photos','readwrite');t.objectStore('photos').put({id:'x'+d,at:Date.now()-d*864e5,blob:b,notes:[]});t.oncomplete=r});i++}}"""
with sync_playwright() as p:
    b=browser(p); names=[]
    def shot(pg,n,ms=900): pg.wait_for_timeout(ms); pg.screenshot(path=Q+n+'.png'); names.append(n)
    # 1 no Claude, no camera, tapping real things on the shelf
    pg=page(b,extra="delete window.claude;navigator.mediaDevices.getUserMedia=()=>Promise.reject(Object.assign(new Error('no'),{name:'NotAllowedError'}))",timezone_id='America/New_York'); pg.goto(U); pg.wait_for_timeout(1700)
    pg.click('.v[data-k=cream] .hit',force=True); shot(pg,'e1',600); pg.click('#lamp',force=True); shot(pg,'e2',1100); pg.click('#lamp',force=True)
    pg.click('[data-act=start]'); pg.wait_for_timeout(900)
    for v in ('dry','often'): pg.click(f'[data-v={v}]'); pg.wait_for_timeout(1200)
    pg.reload(); pg.wait_for_timeout(1500); print('resumed at', pg.inner_text('.count'))
    pg.click('[data-v=redness]'); pg.click('[data-v=dry]'); pg.click('[data-act=qnext]'); pg.wait_for_timeout(900); pg.click('[data-v=no]'); pg.wait_for_timeout(1200); pg.click('[data-v=retinol]'); pg.click('[data-act=qnext]'); pg.wait_for_timeout(900); pg.click('[data-v=none]'); pg.click('[data-act=qnext]'); pg.wait_for_timeout(900); pg.click('[data-v="20"]'); pg.wait_for_timeout(1700)
    if pg.query_selector('[data-act=camOpen]'): pg.click('[data-act=camOpen]')
    shot(pg,'e3',900); print('intro/fallback:',pg.inner_text('.camtext h1'))
    cv2.imwrite('/tmp/face.jpg',np.full((1600,1200,3),(150,170,205),np.uint8)); pg.set_input_files('#snapfile','/tmp/face.jpg'); shot(pg,'e4',3200); pg.click('[data-act=byHand]'); pg.wait_for_timeout(500); pg.click('.finds .opt >> nth=1'); shot(pg,'e5',400)
    pg.click('[data-act=useNotes]'); shot(pg,'e6',2300); pg.click('.stack [data-to=today]'); shot(pg,'e7',1500); pg.click('.tabs [data-to=ask]'); pg.wait_for_timeout(500); pg.fill('#draft','What should I buy first?'); pg.click('.compose button'); shot(pg,'e8',900); print('ask off:',pg.inner_text('.fine')); print(pg.errs); pg.context.close()
    # 2 photo day note, then comparing photos
    pg=page(b,extra=FAKE,timezone_id='America/New_York'); pg.goto(U); pg.wait_for_timeout(900); pg.click('[data-act=sample]'); pg.wait_for_timeout(600); pg.evaluate("(()=>{const s=JSON.parse(localStorage['facewise.v1']);s.sample=false;s.log={};localStorage['facewise.v1']=JSON.stringify(s)})()"); pg.reload(); shot(pg,'e9',1900)
    pg.evaluate(FACE,[28,21,14,7]); pg.click('.tabs [data-to=photos]'); shot(pg,'e10',1200); pg.evaluate("(()=>{const r=document.querySelector('#cmp');r.value=28;r.dispatchEvent(new Event('input',{bubbles:true}))})()"); shot(pg,'e11',300); pg.evaluate("document.querySelector('.pane:not(.out)').scrollTop=9999"); shot(pg,'e12',300)
    pg.click('.tabs [data-to=today]'); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('.pane:not(.out)').scrollTop=9999"); pg.wait_for_timeout(200); pg.click('[data-act=you]'); shot(pg,'e13',900); print(pg.errs); b.close()
a=[cv2.imread(Q+n+'.png') for n in names]; H,W=a[0].shape[:2]; g=24; c=np.full((((len(a)+4)//5)*(H+g)+g,5*(W+g)+g,3),190,np.uint8)
for i,im in enumerate(a): y,x=divmod(i,5); c[g+y*(H+g):g+y*(H+g)+H,g+x*(W+g):g+x*(W+g)+W]=im
cv2.imwrite('/home/claude/facewise/qa/ge.png',c)
