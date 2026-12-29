import os
"""python shoot.py 文件.html 输出目录 宽 高 'intro;f5;f9;0,2,10,0,4,0,62' 每项为模式、影片时刻或相机位置/目标/视场角。"""
import sys,base64,time,json
from pathlib import Path
from playwright.sync_api import sync_playwright
def launch(p):
 return p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--use-angle=gl-egl','--use-gl=angle','--ozone-platform=headless','--ignore-gpu-blocklist','--disable-background-timer-throttling'],env={**os.environ,'LIBGL_ALWAYS_SOFTWARE':'1','EGL_PLATFORM':'surfaceless','LP_NUM_THREADS':'2'})
def page(b,f,w,h,stop=True,pg=None):
 if pg is None:pg=b.new_page(viewport=dict(width=int(w),height=int(h)),has_touch=int(w)<500,offline=True)
 else:
  pg.set_viewport_size(dict(width=int(w),height=int(h)))
  if int(w)<500:
   session=pg.context.new_cdp_session(pg)
   session.send("Emulation.setTouchEmulationEnabled",dict(enabled=True,maxTouchPoints=5))
 pg.on('console',lambda m: print(m.text[:2200],flush=True) if m.type in ['error','warning'] else None)
 script_errors=[]
 def show_error(e):
  script_errors.append(e);print(str(e)[:350],(e.stack or '')[:1700],flush=True)
 pg.on('pageerror',show_error)
 freeze='''{const ra=requestAnimationFrame;window.requestAnimationFrame=f=>f.name==="tick"?0:ra(f)}'''
 if os.getenv('SNOW_LOOP'):
  import loopload
  if stop:pg.add_init_script(freeze)
  loopload.load(pg,Path(f))
 else:
  if stop:pg.evaluate('()=>{'+freeze+'}')
  pg.set_content(Path(f).read_text(),timeout=300000)
 if script_errors:raise RuntimeError(str(script_errors[0])[:300])
 from playwright.sync_api import TimeoutError as BrowserTimeout
 since=time.monotonic()
 while time.monotonic()-since<300:
  try:
   pg.wait_for_function('document.querySelector("#load")?.hidden',timeout=6000)
   break
  except BrowserTimeout:
   if script_errors:raise RuntimeError(str(script_errors[0])[:300])
 else:raise RuntimeError('离线启动超时')
 print(pg.evaluate('''freeze=>{let gl=renderer.getContext();if(freeze)renderer.info.autoReset=false;return [gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL),renderer.info.memory,windows3D.slice(0,1).map(w=>w.center.toArray())]}''',stop),flush=True)
 return pg
def shot(pg,code,output):
 st=time.time()
 data,r=pg.evaluate('''code=>{renderer.info.reset();eval(code);let d=view.toDataURL("image/jpeg",.96);return [d,[cam.position.toArray(),renderer.info.render,mode,t,performance.memory.usedJSHeapSize]]}''',code)
 output.write_bytes(base64.b64decode(data.split(',')[1]))
 print(output,round(time.time()-st,3),r,flush=True)
if __name__=='__main__':
 f,out,w,h,seq=sys.argv[1:6];out=Path(out);out.mkdir(parents=True,exist_ok=True)
 with sync_playwright() as p:
  b=launch(p);pg=page(b,f,w,h)
  for i,q in enumerate(seq.split(';')):
   if q.startswith('!'):code=q[1:]
   elif q.startswith('f'):code='mode="film";t='+q[1:]+';draw(.05)'
   elif q=='intro':code='mode="intro";draw(0)'
   else:
    a=q.split(',')
    code='mode="inspect";t='+ (a[7] if len(a)>7 else '44')+';frame(V('+','.join(a[:3])+'),V('+','.join(a[3:6])+'),'+a[6]+');focus.value=5;draw(.05)'
   shot(pg,code,out/('%03d.jpg'%i))
  b.close()
