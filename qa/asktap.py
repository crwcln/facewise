import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,660,1,extra=FAKE); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(1500); c=pg.context.new_cdp_session(pg); pg.click('[data-act=sample]'); pg.wait_for_timeout(1200)
    pg.evaluate("addEventListener('click',e=>(window.C??=[]).push([e.isTrusted,e.target.className||e.target.tagName,e.target.closest('[data-act]')?.dataset.act]),true)")
    for tab in ('ask','today','shelf'):
        pg.evaluate(f"document.querySelector('.tabs [data-to={tab}]').click()"); pg.wait_for_timeout(900); pg.evaluate("window.C=[]")
        for i in range(9):
            for j in range(5):
                x,y=390*(j+.5)/5,660*(i+.5)/9; t=lambda k,yy:c.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[] if k=='touchEnd' else [dict(x=x,y=yy)]))
                t('touchStart',y)
                for k in range(1,6): t('touchMove',y-k*12); pg.wait_for_timeout(8)
                t('touchEnd',0); pg.wait_for_timeout(120); C=pg.evaluate("window.C.splice(0)")
                if C: print(tab,int(x),int(y),C,pg.evaluate("[document.querySelector('#app').dataset.view,JSON.parse(localStorage['facewise.v1']).chat.length]"))
    # real taps still work
    pg.evaluate("document.querySelector('.tabs [data-to=today]').click()"); pg.wait_for_timeout(900)
    for q in ('.tabs [data-to=shelf]','.tabs [data-to=ask]'):
        r=pg.evaluate("q=>{const r=document.querySelector(q).getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}",q); pg.touchscreen.tap(*r); pg.wait_for_timeout(800); print('tap',q,'->',pg.evaluate("document.querySelector('#app').dataset.view"))
    pg.touchscreen.tap(*r); print(pg.errs); b.close()
