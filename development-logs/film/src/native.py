import os,sys,shutil,hashlib,json,time,subprocess,atexit
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parents[1]
os.chdir(here)
app=here.parent/'ASTRA'
dist=app/'frontend/dist'
dest=here/'work/native'
data=here/'work/M16 + M17'
data.mkdir(exist_ok=True)
raw=app/'research/real-m39'
for f in json.loads((raw/'frames.json').read_text()):
    src=raw/(str(f['index'])+'.fit')
    assert hashlib.sha256(src.read_bytes()).hexdigest()==f['sha256']
    target=data/('Light_'+str(f['index'])+'.fit')
    if not target.exists():shutil.copyfile(src,target)
import socket
with socket.socket() as chk:
    chk.bind(('127.0.0.1',0))
    webport=chk.getsockname()[1]
engine=subprocess.Popen([str(app/'backend/.venv/Scripts/python.exe'),'-X','utf8','-u','-c','from pathlib import Path;import sys,server;server.ALLOWED.add("http://127.0.0.1:"+sys.argv[3]);s=server.make_server([Path(sys.argv[1])],port=0,database=Path(sys.argv[2]));print(s.server_port);s.serve_forever()',str(data),str(here/'work/studio.db'),str(webport)],stdout=subprocess.PIPE,stderr=open('work/backend.log','a'),cwd=app/'backend')
atexit.register(engine.terminate)
port=int(engine.stdout.readline())
print('local',port)
pw=sync_playwright().start()
browser=pw.chromium.launch(headless=True,args=['--enable-unsafe-swiftshader','--disable-background-timer-throttling'])
p=browser.new_page(viewport=dict(width=1920,height=1080),device_scale_factor=1,locale='zh-CN')
p.on('pageerror',lambda e: print('ERROR',str(e)[:300]))
p.on('console',lambda msg:print('warning',msg.text[:400]) if msg.type=='error' else None)
def route(r):
    path=r.request.url.split(':5173/')[1].split('?')[0]
    if not path:
        html=(dist/'index.html').read_text().replace('<head>',f'<head><meta name="astra-port" content="{port}">')
        r.fulfill(body=html,content_type='text/html')
    elif (dist/path).is_file() and (dist/path).resolve().is_relative_to(dist):
        r.fulfill(path=dist/path)
    else:r.fulfill(status=404,body='')
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
class Static(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(dist),**kw)
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path=='/':
            html=(dist/'index.html').read_text().replace('<head>',f'<head><meta name="astra-port" content="{port}">').encode()
            self.send_response(200);self.send_header('Content-type','text/html; charset=utf-8');self.end_headers();self.wfile.write(html)
        else:super().do_GET()
web=ThreadingHTTPServer(('127.0.0.1',webport),Static)
Thread(target=web.serve_forever,daemon=True).start()
p.goto(f'http://127.0.0.1:{webport}/')
p.set_default_timeout(5000)
L=p.locator; T=p.get_by_test_id; wait=p.wait_for_timeout
pos={}
def info():
    print(L('body').inner_text()[:1100])
    print([x for x in L('[data-testid]:visible').evaluate_all('els=>els.map(e=>e.dataset.testid)') if not x.startswith('filmstrip')][:70])
def snap(name,delay=200,report=False):
    wait(delay)
    p.screenshot(path=dest/(name+'.png'),timeout=15000)
    pos[name]=L('button:visible, input:visible, [data-testid]:visible, canvas:visible, [role="slider"]:visible').evaluate_all(r"""els=>els.map(e=>{let {x,y,width:w,height:h}=e.getBoundingClientRect();return [e.dataset.testid||e.title||e.innerText.split('\n')[0]||e.className,x,y,w,h]})""")
    (dest/'geo.json').write_text(json.dumps(pos,ensure_ascii=False))
    print(name)
    if report:info()
def hit(t):T(t).first.click()
def move(x=650,y=430):p.mouse.move(x,y)
def start():
    T('launch-authorized-import-btn').wait_for(timeout=25000)
    snap('launch',480)
    hit('launch-authorized-import-btn')
    L('.canvas-el').wait_for(timeout=20000)
    move()
    snap('inspect',4500,True)
if __name__=='__main__':
    start()
    if p.get_by_text('分析亮场质量',exact=False).count():
        p.get_by_text('分析亮场质量',exact=False).first.click()
        snap('analysing',380)
        snap('analysis',6500,True)
    move(550,528)
    p.mouse.wheel(0,-1150)
    wait(1700)
    snap("starsoff",800)
    hit('rail-toggle-stars')
    move(535,530)
    snap('stars',850,True)
    p.keyboard.down("z")
    snap("loupe",600)
    p.keyboard.up("z")
    hit('rail-toggle-stars')
    L('.top-stage-tab').nth(1).click()
    wait(600)
    p.get_by_text('仅亮场',exact=True).first.click()
    wait(700)
    hit('m5-preset-nebula')
    snap('plan',1300,True)
    if T('ack-all-pipeline-warnings-btn').count():hit('ack-all-pipeline-warnings-btn')
    wait(520);snap('prepared',100,True)
    if T('run-one-click-pipeline-btn').is_enabled():
        snap('ready',380)
        hit('run-one-click-pipeline-btn')
        for i in range(150):
            wait(1000)
            if T('m5-goto-refine-btn').count() or L('.dev-tab-bar').count():break
            if i in (0,2,6,12,22,35,65,110):snap('progress'+str(i),0,i in (12,35))
        snap('complete',800,True)
        if T('m5-goto-refine-btn').count():hit('m5-goto-refine-btn')
        snap('tone',2000,True)
        if T('dev-tab-detail').count():
            hit('dev-tab-detail')
            snap('detail',600,True)
            if T('detail-roi-toggle').count():
                hit('detail-roi-toggle')
                snap('roi',7500,True)
    browser.close()
    pw.stop()





