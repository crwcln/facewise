import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,660,1,extra=FAKE); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(1500); c=pg.context.new_cdp_session(pg); pg.click('[data-act=sample]'); pg.wait_for_timeout(1500)
    pg.evaluate("window.C=[];for(const k of['pointerdown','pointermove','pointerup','pointercancel','click'])addEventListener(k,e=>C.push(k+':'+(e.target.closest?.('[data-to]')?.dataset.to||e.target.className)+(e.defaultPrevented?'!':'')),true)")
    def swipe():
        t=lambda k,yy:c.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[] if k=='touchEnd' else [dict(x=300,y=yy)]))
        t('touchStart',620); [ (t('touchMove',620-k*12),pg.wait_for_timeout(8)) for k in range(1,6)]; t('touchEnd',0)
    miss=0
    for n in range(24):
        to=['shelf','ask','photos','today'][n%4]; sw=n%3==0
        if sw: swipe(); pg.wait_for_timeout([90,300,700][n//3%3])
        r=pg.evaluate("q=>{const r=document.querySelector(`.tabs [data-to=${q}]`).getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}",to); pg.evaluate("C.length=0"); pg.touchscreen.tap(*r); pg.wait_for_timeout(500); v=pg.evaluate("document.querySelector('#app').dataset.view")
        if v!=to: miss+=1; print(n,'swiped first' if sw else 'plain',to,'got',v,pg.evaluate("C"))
    print('missed',miss,'of 24',pg.errs); b.close()
