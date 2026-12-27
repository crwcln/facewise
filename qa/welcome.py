from flow import *
port=server()
with sync_playwright() as p:
    b=browser(p)
    for hour,tag in ((21,'pm'),(8,'am')):
        pg=page(b,390,720,2,hour=hour,extra=FAKE,timezone_id='America/New_York'); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(2600); pg.screenshot(path=Q+f'w{tag}.png'); print(pg.errs)
        if tag=='pm':
            pg.click('[data-act=sample]'); pg.wait_for_timeout(1600); pg.screenshot(path=Q+'wt.png'); pg.click('[data-act=begin]'); pg.wait_for_timeout(1500)
            while pg.query_selector('.pane:not(.out) [data-act=step]'): pg.click('.pane:not(.out) [data-act=step]'); pg.wait_for_timeout(1300)
            pg.wait_for_timeout(700); pg.screenshot(path=Q+'wd.png')
    b.close()
grid(['wpm','wam','wt','wd'],'gw2.png',4)
