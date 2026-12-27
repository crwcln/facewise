"""The site as a normal host serves it: no Claude, plus slow or missing files."""
import sys; sys.path.insert(0,'/home/claude/facewise/qa')
from serve import *
port=server()
with sync_playwright() as p:
    b=browser(p)
    for name,block in (('all files',None),('no products.json','products.json'),('no app.js','app.js'),('no match.js','match.js'),('no packs.js','packs.js')):
        pg=page(b,390,720,1,hour=11)
        if block: pg.route('**/'+block,lambda r:r.fulfill(status=404,body='<html>404'))
        pg.goto(f'http://127.0.0.1:{port}/index.html'); out=[]
        for t in (1500,5000): pg.wait_for_timeout(t); out.append(pg.evaluate("[document.querySelector('#stage').classList.contains('ready'),(document.querySelector('.pane h1')||{}).textContent||'NO TEXT',document.querySelector('#app').dataset.time]"))
        print(name,out,pg.errs[:2])
    b.close()
