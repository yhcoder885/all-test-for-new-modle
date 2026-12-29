"""使用仅含游戏的临时 Chromium 配置。在默认上下文保留浏览器真实的前后台切换。
Playwright 自行创建的 page 默认启用始终聚焦，第二个 CDP 会话无法解除前一会话的覆盖。
"""
import os,sys,subprocess,tempfile,time,json
from contextlib import contextmanager
from pathlib import Path
from playwright.sync_api import sync_playwright
@contextmanager
def quiet_browser(p):
    with tempfile.TemporaryDirectory(prefix="snow-life-") as folder:
        flags=["--headless","--disable-sync","--disable-background-networking","--no-first-run","--no-default-browser-check","--no-sandbox","--disable-dev-shm-usage","--use-angle=gl-egl","--use-gl=angle","--ozone-platform=headless","--ignore-gpu-blocklist","--remote-debugging-address=127.0.0.1","--remote-debugging-port=0","--user-data-dir="+folder,"--window-size=850,565","about:blank"]
        proc=subprocess.Popen(['/usr/bin/chromium']+flags,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,env={**os.environ,'LIBGL_ALWAYS_SOFTWARE':'1','EGL_PLATFORM':'surfaceless','LP_NUM_THREADS':'2'})
        try:
            port_file=Path(folder)/"DevToolsActivePort"
            for i in range(350):
                if proc.poll() is not None: raise RuntimeError('浏览器未启动')
                if port_file.exists() and len(port_file.read_text().splitlines())>=2: break
                time.sleep(.05)
            port,path=port_file.read_text().splitlines()[:2]
            browser=p.chromium.connect_over_cdp("ws://127.0.0.1:"+str(int(port))+path, no_defaults=True)
            ctx=browser.contexts[0]
            ctx.set_offline(True)
            pg=ctx.pages[0] if ctx.pages else ctx.new_page()
            pg.set_viewport_size({'width':850,'height':478})
            try:
                yield ctx,pg
            finally:
                # 等待浏览器先把配置和网络元数据写完，再退出临时目录上下文。
                if browser.is_connected():
                    try:browser.new_browser_cdp_session().send("Browser.close")
                    except Exception:pass
                try:proc.wait(timeout=7)
                except subprocess.TimeoutExpired:pass
                browser.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(6)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()

def check(pg,game=True):
    c=pg.context.new_cdp_session(pg)
    pg.evaluate("""()=>{window.changes=[];for(const n of ['visibilitychange','freeze','resume'])document.addEventListener(n,()=>changes.push([n,document.visibilityState]));}""")
    state='''()=>({visible:document.visibilityState,events:window.changes,focused:document.hasFocus(),
            game:typeof keys==='undefined'?null:[!!keys.KeyW,joy.length(),pointers.size,audio?.state,contextGL.isContextLost(),t]})'''
    pg.bring_to_front()
    pg.keyboard.down('w')
    v=[pg.evaluate(state)]
    cover=pg.context.new_page()
    try:
        cover.bring_to_front()
        pg.wait_for_timeout(480)
        v.append(pg.evaluate(state))
        c.send("Page.setWebLifecycleState",dict(state="frozen"))
        pg.wait_for_timeout(400)
        c.send("Page.setWebLifecycleState",dict(state="active"))
    finally:
        pg.bring_to_front();cover.close()
    pg.wait_for_timeout(700)
    v.append(pg.evaluate(state))
    pg.keyboard.up('w')
    print('Lifecycle',v,flush=True)
    return v
if __name__=='__main__':
    with sync_playwright() as p,quiet_browser(p) as (ctx,pg):
        print(pg.evaluate('[innerWidth,innerHeight,!!document.createElement("canvas").getContext("webgl2")]'))
        check(pg,False)
