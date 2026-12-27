from flow import *
port=server()
with sync_playwright() as p:
    b=browser(p)
    for hour,tag in ((21,'pm'),(8,'am')):
        pg=page(b,390,720,2,hour=hour,extra=FAKE,timezone_id='America/New_York',permissions=['camera']); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(2300); pg.screenshot(path=Q+f'd{tag}.png'); print(tag,pg.errs)
        if tag=='pm':
            pg.click('[data-act=sample]'); pg.wait_for_timeout(1700); pg.screenshot(path=Q+'dt.png')
            pg.click('.tabs [data-to=ask]'); pg.wait_for_timeout(1100); pg.screenshot(path=Q+'da.png'); pg.click('.chip >> nth=0'); pg.wait_for_timeout(330); pg.screenshot(path=Q+'da2.png'); pg.wait_for_timeout(1500)
            pg.click('.tabs [data-to=photos]'); pg.wait_for_timeout(900); pg.screenshot(path=Q+'df.png'); pg.click('[data-act=photo]'); pg.wait_for_timeout(1300); pg.screenshot(path=Q+'dp.png')
            pg.click('[data-act=camOpen]'); pg.wait_for_timeout(1300); pg.click('[data-act=camSnap]'); pg.wait_for_timeout(900); pg.click('[data-act=lookNow]'); pg.wait_for_timeout(900); pg.screenshot(path=Q+'dl.png'); pg.wait_for_timeout(1300); pg.click('[data-act=photoClose]') if pg.query_selector('[data-act=photoClose]') else None; pg.wait_for_timeout(900)
            pg.click('.tabs [data-to=today]'); pg.wait_for_timeout(1200); pg.click('[data-act=begin]'); pg.wait_for_timeout(1600)
            while pg.query_selector('.pane:not(.out) [data-act=step]'): pg.click('.pane:not(.out) [data-act=step]'); pg.wait_for_timeout(1300)
            pg.wait_for_timeout(1000); pg.screenshot(path=Q+'dd.png'); print(pg.errs)
    b.close()
grid(['dpm','dam','dt','dd','da','da2','df','dp','dl'],'gd.png',5)
