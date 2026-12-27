from flow import *
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,720,2,extra=FAKE,timezone_id='America/New_York'); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(2300); pg.screenshot(path=Q+'e1.png'); pg.click('[data-act=sample]'); pg.wait_for_timeout(1300)
    pg.click('.tabs [data-to=ask]'); pg.wait_for_timeout(1300); pg.screenshot(path=Q+'e2.png'); pg.evaluate("document.querySelector('.pane:not(.out)').scrollTop=400"); pg.wait_for_timeout(200); pg.screenshot(path=Q+'e3.png')
    for i in range(4):
        pg.fill('#draft','What about sunscreen on a cloudy day, is it needed?'); pg.click('.compose button'); pg.wait_for_timeout(1500)
    pg.screenshot(path=Q+'e4.png'); print(pg.errs); b.close()
grid(['e1','e2','e3','e4'],'ge2.png',4)
