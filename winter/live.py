"""python live.py 雪夜来信.html 记录目录
首次使用不调整调度或场景。正常点击进入，看完主片，按键前进、拖动和返回。随后切换到独立巡检。
"""
from shoot import *
import statistics
from contextlib import ExitStack
from lifecycle import quiet_browser,check
f,out=sys.argv[1:3];out=Path(out);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p, ExitStack() as stack:
 if '--lifecycle' in sys.argv:
  ctx,coldpage=stack.enter_context(quiet_browser(p))
  b=None
 else:
  b=launch(p);coldpage=None
 start=time.perf_counter()
 pg=page(b,f,850,478,stop=False,pg=coldpage);pg.set_default_timeout(180000)
 def shotui(name):
  pg.screenshot(path=out/(name+'.jpg'),type='jpeg',quality=96,timeout=120000)
  print('screen',name,pg.evaluate('[mode,t,user.toArray(),cam.position.toArray(),ratio]'),flush=True)
 print('cold',round(time.perf_counter()-start,3),flush=True)
 # 仅读取浏览器回调时序、当前点位和缓冲尺寸
 pg.evaluate('''()=>{window.obs=[];function sample(ms){
  window.obs.push([ms,mode,t,view.width,view.height,lensRT.width,lensRT.height,performance.memory?.usedJSHeapSize,renderer.info.memory.textures]);
  if(!window.endObs)requestAnimationFrame(sample)
 }requestAnimationFrame(sample)}''')
 shotui('00-room')
 pg.wait_for_function('t>1.25')
 pg.locator('#start').click()
 for t0 in [1.75,4.2,9,13,16.9,21,25,27.9,31.75,37.8]:
  pg.wait_for_function('t>='+str(t0),timeout=280000)
  if pg.evaluate('mode!=="film"'):break
  if pg.evaluate('t')<t0+3:shotui('%02d-film'%int(t0))
 pg.wait_for_function('mode==="walk"',timeout=220000)
 pg.keyboard.down('w');pg.wait_for_function('user.z<10.1')
 pg.mouse.move(421,195);pg.mouse.down();pg.mouse.move(478,253,steps=3);pg.mouse.up()
 pg.keyboard.up('w')
 shotui('43-takeover')
 pg.keyboard.press('g');pg.wait_for_function('mode==="orbit" && cam.position.z>130')
 shotui('44-orbit')
 pg.keyboard.press('g')
 pg.wait_for_function('mode==="walk" && cam.position.z<11')
 pg.keyboard.press('m')
 shotui('45-map');pg.keyboard.press('Escape')
 pg.get_by_role('button',name='设置').click()
 pg.get_by_role('button',name='重映序幕').click()
 pg.keyboard.press('Space')
 pg.wait_for_function('paused')
 shotui('46-pause')
 pg.keyboard.press('Space')
 pg.wait_for_function('!paused&&t>.52')
 pg.get_by_role('button',name='跳过').click()
 pg.wait_for_function('mode==="walk"')
 shotui('47-skip')
 result=pg.evaluate('''()=>{window.endObs=true;return {obs,mode,audio:audio.state,tracks:Object.keys(buffers),players:people.length,gl:renderer.capabilities.isWebGL2,precision:renderer.capabilities.precision,texsize:renderer.capabilities.maxTextureSize}}''')
 (out/'live.json').write_text(json.dumps(result))
 samples=[a[0] for a in result.pop('obs') if a[1]=='film']
 ms=sorted((x-y) for x,y in zip(samples[1:],samples))
 print('RUN',result,'frames',len(samples),'p50/p95',statistics.median(ms),ms[int(len(ms)*.95)],flush=True)
 if '--lifecycle' in sys.argv:
  (out/'life.json').write_text(json.dumps(check(pg)))
  shotui('48-resume')
 # 完成玩家流程后再进入固定采样，沿用同一页，时钟与画面锁步
 pg.evaluate('''()=>{const old=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=fn=>fn.name==='tick'?0:old(fn)}''')
 pg.wait_for_timeout(1800)
 if '--live-only' not in sys.argv:
  exec(Path(__file__).with_name('probes.py').read_text())
 if b:b.close()
