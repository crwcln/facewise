import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE,Q
import cv2
port=server(); U=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as p:
    b=browser(p)
    for tag,w,h,d in (('wide',1280,800,1),('pane',720,900,1),('tiny',360,600,2)):
        pg=page(b,w,h,d,extra=FAKE,timezone_id='America/New_York',permissions=['camera']); pg.goto(U); pg.wait_for_timeout(1700); pg.screenshot(path=Q+tag+'1.png')
        pg.click('[data-act=start]'); pg.wait_for_timeout(1000); pg.click('[data-v=combo]'); pg.wait_for_timeout(1300); pg.click('[data-v=rarely]'); pg.wait_for_timeout(1300); pg.click('[data-v=shine]'); pg.wait_for_timeout(300); pg.screenshot(path=Q+tag+'2.png')
        pg.evaluate("localStorage.clear()"); pg.goto(U); pg.wait_for_timeout(900); pg.click('[data-act=sample]'); pg.wait_for_timeout(1700); pg.screenshot(path=Q+tag+'3.png')
        pg.click('[data-act=begin]'); pg.wait_for_timeout(2100); pg.screenshot(path=Q+tag+'4.png'); pg.click('.bar .go'); pg.wait_for_timeout(700)
        pg.click('.tabs [data-to=shelf]'); pg.wait_for_timeout(800); pg.screenshot(path=Q+tag+'5.png'); pg.click('.prod >> nth=0'); pg.wait_for_timeout(900); pg.screenshot(path=Q+tag+'6.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
        pg.click('.tabs [data-to=photos]'); pg.wait_for_timeout(600); pg.screenshot(path=Q+tag+'7.png'); pg.click('[data-act=photo]'); pg.wait_for_timeout(1500); pg.screenshot(path=Q+tag+'8.png')
        print(tag, pg.errs, pg.evaluate("document.documentElement.scrollWidth")); pg.context.close()
    b.close()
def grid(tag,cols,out):
    a=[cv2.imread(Q+f'{tag}{i}.png') for i in range(1,9)]; import numpy as np; H,W=a[0].shape[:2]; g=20; r=(8+cols-1)//cols; c=np.full((r*(H+g)+g,cols*(W+g)+g,3),190,np.uint8)
    for i,im in enumerate(a): y,x=divmod(i,cols); c[g+y*(H+g):g+y*(H+g)+H,g+x*(W+g):g+x*(W+g)+W]=im
    cv2.imwrite('/home/claude/facewise/qa/'+out,c)
grid('wide',2,'gw.png'); grid('pane',4,'gp.png'); grid('tiny',4,'gt.png')
