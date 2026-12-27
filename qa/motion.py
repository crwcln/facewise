import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE,Q
import cv2, numpy as np, time
port=server(); U=f'http://127.0.0.1:{port}/index.html'
def strip(pg,cdp,act,n,step,out,rate=.1):
    cdp.send('Animation.setPlaybackRate',{'playbackRate':rate}); act(); fr=[]; t0=time.time()
    for i in range(n):
        d=t0+i*step/rate/1000-time.time()
        if d>0: pg.wait_for_timeout(d*1000)
        fr.append(cv2.imdecode(np.frombuffer(pg.screenshot(),np.uint8),1))
    cdp.send('Animation.setPlaybackRate',{'playbackRate':1}); pg.wait_for_timeout(1500)
    g=np.full((fr[0].shape[0],8,3),90,np.uint8); r=[]
    for f in fr: r+=[f,g]
    cv2.imwrite('/home/claude/facewise/qa/'+out,np.hstack(r))
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,720,1,extra=FAKE,timezone_id='America/New_York',permissions=['camera']); cdp=pg.context.new_cdp_session(pg); cdp.send('Animation.enable'); pg.goto(U); pg.wait_for_timeout(1500)
    pg.click('[data-act=sample]'); pg.wait_for_timeout(1600)
    strip(pg,cdp,lambda:pg.click('#time'),6,190,'m1.png'); pg.click('#time'); pg.wait_for_timeout(1200)
    strip(pg,cdp,lambda:pg.click('[data-act=begin]'),7,170,'m2.png')
    strip(pg,cdp,lambda:pg.click('.pane:not(.out) [data-act=step]'),7,140,'m3.png')
    pg.click('.bar .go'); pg.wait_for_timeout(1300); pg.click('.tabs [data-to=photos]'); pg.wait_for_timeout(500); pg.click('.tabs [data-to=today]'); pg.wait_for_timeout(1000)
    strip(pg,cdp,lambda:pg.evaluate("document.querySelector('#mirror').click()"),7,130,'m4.png')
    print(pg.errs); b.close()
