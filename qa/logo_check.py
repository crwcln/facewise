from flow import *
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,720,2,extra=FAKE,timezone_id='America/New_York',permissions=['camera']); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(1300); pg.screenshot(path=Q+'l0.png')
    pg.click('[data-act=start]'); pg.wait_for_timeout(1300)
    for s in ('[data-v=combo]','[data-v=sometimes]'): pg.click(s); pg.wait_for_timeout(1300)
    pg.click('[data-v=shine]'); pg.click('[data-act=qnext]'); pg.wait_for_timeout(1200); pg.click('[data-v=no]'); pg.wait_for_timeout(1300); pg.click('[data-v=none]'); pg.click('[data-act=qnext]'); pg.wait_for_timeout(1200); pg.click('[data-v=none]'); pg.click('[data-act=qnext]'); pg.wait_for_timeout(1300); pg.click('[data-v="30"]'); pg.wait_for_timeout(1700)
    pg.click('[data-act=camOpen]'); pg.wait_for_timeout(1200); pg.click('[data-act=camSnap]'); pg.wait_for_timeout(900); pg.click('[data-act=lookNow]'); pg.wait_for_timeout(800); pg.screenshot(path=Q+'l1.png'); pg.wait_for_timeout(1500); pg.click('[data-act=useNotes]'); pg.wait_for_timeout(2200); pg.screenshot(path=Q+'l2.png')
    pg.click('.stack [data-to=today]') if pg.query_selector('.stack [data-to=today]') else None; pg.wait_for_timeout(1200)
    pg.click('.tabs [data-to=ask]'); pg.wait_for_timeout(700); pg.click('.chip >> nth=0'); pg.wait_for_timeout(330); pg.screenshot(path=Q+'l3.png'); print(pg.errs); b.close()
grid(['l0','l1','l2','l3'],'gl.png',4)
