"""Swipes up with a real touch gesture from several heights on every screen, and says where nothing scrolled."""
import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE
def run(w=390,h=720):
    port=server(); bad=[]
    with sync_playwright() as p:
        b=browser(p); pg=page(b,w,h,1,extra=FAKE,permissions=['camera']); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(2000); c=pg.context.new_cdp_session(pg)
        S="(document.querySelector('.sheet .in')||document.querySelector('.pane:not(.out)'))"
        def swipe(x,y):
            t=lambda k,yy:c.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[] if k=='touchEnd' else [dict(x=x,y=yy)]))
            t('touchStart',y)
            for i in range(1,9): t('touchMove',max(2,y-i*14)); pg.wait_for_timeout(16)
            t('touchEnd',0)
        def test(name):
            room=pg.evaluate(f"{S}.scrollHeight-{S}.clientHeight")
            if room<8: print(f'{name:10} fits, nothing to scroll'); return
            for fy in (.15,.3,.45,.6,.75,.85):
                pg.evaluate(f"{S}.scrollTop=0"); swipe(w*.5,h*fy); pg.wait_for_timeout(120)
                ok=pg.evaluate(f"{S}.scrollTop")>3
                if not ok: bad.append((name,fy))
            pg.evaluate(f"{S}.scrollTop=0"); print(f'{name:10} room {room:5}  dead at', [f for n,f in bad if n==name])
        test('welcome'); pg.click('[data-act=start]'); pg.wait_for_timeout(900)
        for q in range(7):
            test(f'q{q+1}'); pg.evaluate("document.querySelector('.pane:not(.out) [data-act=pick]').click()"); pg.wait_for_timeout(150)
            if pg.query_selector('.pane:not(.out) [data-act=qnext]'): pg.evaluate("document.querySelector('.pane:not(.out) [data-act=qnext]').click()")
            pg.wait_for_timeout(1100)
        test('photo'); pg.evaluate("document.querySelector('[data-act=photoSkip]').click()"); pg.wait_for_timeout(1800); test('result')
        go=lambda t:(pg.evaluate(f"document.querySelector('.tabs [data-to={t}]').click()"),pg.wait_for_timeout(1000))
        go('today'); test('today'); go('shelf'); test('shelf'); pg.evaluate("document.querySelector('.prod').click()"); pg.wait_for_timeout(800); test('sheet'); pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
        if pg.query_selector('[data-act=browse]'): pg.evaluate("document.querySelector('[data-act=browse]').click()"); pg.wait_for_timeout(1200); test('browse')
        go('photos'); test('photos'); go('ask'); test('ask'); go('today'); pg.evaluate("document.querySelector('[data-act=begin]').click()"); pg.wait_for_timeout(1200); test('ritual'); print('errors',pg.errs); b.close()
    return bad
if __name__=='__main__':
    a=(sys.argv[1] if len(sys.argv)>1 else '390x720').split('x'); print('DEAD:',run(int(a[0]),int(a[1])))
