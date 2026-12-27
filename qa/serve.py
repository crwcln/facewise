"""Open the page in a phone-sized browser with the brand fonts served locally."""
from playwright.sync_api import sync_playwright
import re, os, sys, http.server, threading, functools
ROOT=os.environ.get('ROOT','/home/claude/facewise/site'); F='/home/claude/facewise/fonts/'
CSS="""@font-face{font-family:'Bricolage Grotesque';font-weight:200 800;font-stretch:75%% 100%%;src:url(https://fonts.gstatic.com/bric.woff2) format('woff2')}@font-face{font-family:Figtree;font-weight:300 900;src:url(https://fonts.gstatic.com/fig.woff2) format('woff2')}""".replace('%%','%')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def server():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT)); threading.Thread(target=s.serve_forever,daemon=True).start(); return s.server_address[1]
def route(r):
    u=r.request.url
    if 'fonts.googleapis' in u: return r.fulfill(status=200,content_type='text/css',body=CSS,headers={'access-control-allow-origin':'*'})
    if 'bric' in u: return r.fulfill(status=200,content_type='font/woff2',body=open(F+'fontsource-variable-bricolage-grotesque-6.0.0/package/files/bricolage-grotesque-latin-standard-normal.woff2','rb').read(),headers={'access-control-allow-origin':'*'})
    if 'fig' in u: return r.fulfill(status=200,content_type='font/woff2',body=open(F+'fontsource-variable-figtree-6.0.0/package/files/figtree-latin-wght-normal.woff2','rb').read(),headers={'access-control-allow-origin':'*'})
    return r.abort()
def browser(p): return p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
def page(b,w=390,h=720,dpr=2,hour=21,extra=None,**k):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=w<800,is_mobile=w<800,**k); c.route(re.compile('fonts\\.'),route); pg=c.new_page(); pg.errs=[]
    pg.on('pageerror',lambda e:pg.errs.append('ERR '+str(e))); pg.on('console',lambda m:pg.errs.append(m.type+' '+m.text) if m.type in('error','warning') else None)
    pg.clock.install(time='2026-12-26T%02d:41:00'%hour); pg.clock.resume()
    if extra: pg.add_init_script(extra)
    return pg
