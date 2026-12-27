"""Swipes from a 5 x 12 grid on every screen and pop-up; prints what was under each finger that could not scroll."""
import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE
from collections import Counter
def run(w,h):
    port=server(); tot=0
    with sync_playwright() as p:
        b=browser(p); pg=page(b,w,h,1,extra=FAKE,permissions=['camera']); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(1500); c=pg.context.new_cdp_session(pg)
        S="(document.querySelector('.sheet .in')||document.querySelector('.pane:not(.out)'))"; J=lambda s:pg.evaluate(f"document.querySelector(`{s}`).click()")
        def test(name):
            nonlocal tot
            if pg.evaluate(f"{S}.scrollHeight-{S}.clientHeight")<30: print(f'  {name}: fits'); return
            bad=Counter()
            for i in range(9):
                for j in range(5):
                    x,y=w*(j+.5)/5,h*(i+.5)/9; pg.evaluate(f"{S}.scrollTop=0")
                    t=lambda k,yy:c.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[] if k=='touchEnd' else [dict(x=x,y=yy)]))
                    what=pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return (e.closest('.tabs,.bar,.compose,.grab,.scrim,.x,.kinds,.stick,.film,.cmp')||e).className||e.tagName}",[x,y])
                    t('touchStart',y)
                    for k in range(1,6): t('touchMove',y-k*12); pg.wait_for_timeout(8)
                    t('touchEnd',0); pg.wait_for_timeout(25)
                    if pg.evaluate(f"{S}.scrollTop")<3: bad[str(what)]+=1
                    if pg.evaluate("innerWidth")!=w: print('zoom')
            pg.evaluate(f"{S}.scrollTop=0"); tot+=sum(v for k,v in bad.items() if k not in('grab','scrim')); print(f'  {name}:',dict(bad) or 'ok')
        test('welcome'); J('[data-act=start]'); pg.wait_for_timeout(800)
        for q in range(7):
            test(f'q{q+1}'); J('.pane:not(.out) [data-act=pick]'); pg.wait_for_timeout(120)
            if pg.query_selector('.pane:not(.out) [data-act=qnext]'): J('.pane:not(.out) [data-act=qnext]')
            pg.wait_for_timeout(900)
        test('photo'); J('[data-act=camOpen]'); pg.wait_for_timeout(1200); test('camera'); J('[data-act=camSnap]'); pg.wait_for_timeout(900); test('review'); J('[data-act=lookNow]'); pg.wait_for_timeout(2400); test('notes'); J('[data-act=useNotes]'); pg.wait_for_timeout(1500); test('result')
        def go(t): J(f'.tabs [data-to={t}]'); pg.wait_for_timeout(900)
        def esc(): pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
        go('today'); test('today'); J('[data-act=you]'); pg.wait_for_timeout(700); test('settings'); esc(); J('[data-act=reminders]'); pg.wait_for_timeout(700); test('reminders'); esc()
        go('shelf'); test('shelf'); J('.prod'); pg.wait_for_timeout(700); test('product'); esc(); J('[data-act=browse]'); pg.wait_for_timeout(1000); test('browse'); J('#rows .prod'); pg.wait_for_timeout(700); test('browse product'); esc()
        go('photos'); test('photos'); go('ask'); test('ask'); J('.chip'); pg.wait_for_timeout(2500); test('chat'); go('today'); J('[data-act=begin]'); pg.wait_for_timeout(1000); test('routine')
        while pg.query_selector('.pane:not(.out) [data-act=step]'): J('.pane:not(.out) [data-act=step]'); pg.wait_for_timeout(700)
        test('done'); print('  view after:',pg.evaluate("document.querySelector('#app').dataset.view"),pg.errs); b.close()
    return tot
if __name__=='__main__':
    for z in sys.argv[1:] or ['390x720']: print(z); print('  stuck:',run(*map(int,z.split('x'))))
