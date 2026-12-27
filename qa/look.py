from serve import *
import sys
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,1300,int(sys.argv[3]) if len(sys.argv)>3 else 860,1.5); pg.goto(f'http://127.0.0.1:{port}/_t.html?{sys.argv[1]}'); pg.wait_for_function("document.title==='ok'",timeout=60000); pg.wait_for_timeout(200); pg.screenshot(path='/home/claude/facewise/qa/'+sys.argv[2]); print(pg.errs); b.close()
