import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE,grid,Q
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,720,2,extra=FAKE); pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_timeout(1800); pg.click('[data-act=sample]'); pg.wait_for_timeout(2200); pg.screenshot(path=Q+'b0.png')
    # tap through the gap onto a bottle
    r=pg.evaluate("(()=>{const r=document.querySelector('.v[data-k=wash] .hit').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"); pg.touchscreen.tap(*r); pg.wait_for_timeout(1200); print('tap opens sheet:',bool(pg.query_selector('.sheet'))); pg.screenshot(path=Q+'b1.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
    pg.click('.tabs [data-to=shelf]'); pg.wait_for_timeout(1200); pg.screenshot(path=Q+'b2.png'); pg.click('[data-act=browse]'); pg.wait_for_timeout(1500); pg.screenshot(path=Q+'b3.png')
    pg.fill('#find','la mer'); pg.wait_for_timeout(1000); pg.screenshot(path=Q+'b4.png'); pg.click('#rows .prod >> nth=1'); pg.wait_for_timeout(1300); pg.screenshot(path=Q+'b5.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
    pg.fill('#find','kate spade'); pg.wait_for_timeout(500); print(pg.inner_text('#found')); pg.fill('#find','bubble'); pg.wait_for_timeout(1000); pg.screenshot(path=Q+'b6.png')
    pg.click('#rows .prod >> nth=0'); pg.wait_for_timeout(900); pg.click('.sheet [data-act=swap]'); pg.wait_for_timeout(1000); pg.screenshot(path=Q+'b7.png'); print(pg.errs); b.close()
grid(['b%d'%i for i in range(8)],'gb.png',4)
