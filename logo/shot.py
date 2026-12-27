import sys; sys.path.insert(0,'/home/claude/facewise/qa')
import serve; serve.ROOT='/home/claude/facewise/logo'
from serve import *
port=server()
with sync_playwright() as p:
    b=browser(p); pg=page(b,int(sys.argv[3]) if len(sys.argv)>3 else 1040,int(sys.argv[4]) if len(sys.argv)>4 else 480,2); pg.goto(f'http://127.0.0.1:{port}/{sys.argv[1]}'); pg.wait_for_timeout(500); pg.screenshot(path=sys.argv[2]); b.close()
