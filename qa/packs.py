import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
from flow import FAKE,grid,Q
import cv2,numpy as np
# invented test bottle: white body on a near-white, slightly uneven backdrop, and one on a busy backdrop
def bottle(bg):
    i=bg.copy(); cv2.rectangle(i,(330,420),(670,1080),(243,240,236),-1,cv2.LINE_AA); cv2.rectangle(i,(330,600),(670,860),(90,150,60),-1); cv2.rectangle(i,(400,300),(600,420),(60,60,200),-1); cv2.rectangle(i,(330,420),(670,1080),(205,200,196),4,cv2.LINE_AA); cv2.putText(i,'TEST',(400,760),0,2.6,(255,255,255),9,cv2.LINE_AA); return i
g=np.linspace(255,247,1200)[:,None,None]*np.ones((1200,1000,3)); cv2.imwrite('/tmp/p1.jpg',bottle(g.astype(np.uint8)))
cv2.imwrite('/tmp/p2.jpg',bottle(cv2.resize(np.random.default_rng(1).integers(0,255,(30,25,3),np.uint8),(1000,1200),interpolation=0)))
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,390,720,2,extra=FAKE); u=f'http://127.0.0.1:{port}/index.html'; pg.goto(u); pg.wait_for_timeout(1800); pg.click('[data-act=sample]'); pg.wait_for_timeout(1500)
    pg.click('.tabs [data-to=shelf]'); pg.wait_for_timeout(900); pg.click('.prod >> nth=0'); pg.wait_for_timeout(900); pg.set_input_files('#packfile','/tmp/p1.jpg'); pg.wait_for_timeout(1800); pg.screenshot(path=Q+'k0.png'); pg.evaluate("document.querySelector('#packmsg').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300); pg.screenshot(path=Q+'k1.png'); print(pg.inner_text('#packmsg'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(700); pg.click('.prod >> nth=1'); pg.wait_for_timeout(800); pg.set_input_files('#packfile','/tmp/p2.jpg'); pg.wait_for_timeout(1500); print(pg.inner_text('#packmsg')); pg.keyboard.press('Escape'); pg.wait_for_timeout(700); pg.screenshot(path=Q+'k2.png')
    pg.click('.tabs [data-to=today]'); pg.wait_for_timeout(1900); pg.screenshot(path=Q+'k3.png'); pg.click('#time'); pg.wait_for_timeout(1500); pg.click('#time'); pg.wait_for_timeout(1500); pg.click('[data-act=begin]'); pg.wait_for_timeout(2200); pg.screenshot(path=Q+'k4.png')
    pg.reload(); pg.wait_for_timeout(2500); print('kept after reload:',pg.evaluate("document.querySelectorAll('.v[data-s=photo]').length")); pg.click('.tabs [data-to=shelf]'); pg.wait_for_timeout(900); pg.click('.prod >> nth=0'); pg.wait_for_timeout(800); pg.click('[data-act=packDrop]'); pg.wait_for_timeout(900); print('after remove:',pg.inner_text('#packmsg')[:40]); pg.set_input_files('#packfile','/home/claude/facewise/README.md'); pg.wait_for_timeout(600); print(pg.inner_text('#packmsg')); print(pg.errs); b.close()
grid(['k%d'%i for i in range(5)],'gk.png',5)
