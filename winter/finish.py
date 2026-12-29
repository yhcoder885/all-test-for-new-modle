"""从冷页点击开始，自然结束后接管，不在影片中驱动摄像机；最后按已记录的坐标复查近枝。"""
from shoot import *
f,out=sys.argv[1:3];out=Path(out);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=launch(p);st=time.time()
 pg=page(b,f,704,396,stop=False)
 pg.set_default_timeout(360000)
 print('cold',time.time()-st,flush=True)
 pg.evaluate('''()=>{window.samples=[];function observe(ms){
  samples.push([ms,mode,t,ratio,cam.position.toArray()]);
  if(mode!=='walk')requestAnimationFrame(observe)
 } requestAnimationFrame(observe)}''')
 pg.wait_for_function('t>=1')
 pg.locator('#start').click()
 pg.wait_for_function('mode==="walk"')
 pg.keyboard.down('w')
 pg.wait_for_function('user.z<10.05')
 pg.keyboard.up('w')
 pg.screenshot(path=out/'takeover.jpg',quality=96)
 pg.keyboard.press('g')
 pg.wait_for_function('mode==="orbit"&&cam.position.z>135')
 pg.screenshot(path=out/'globe.jpg',quality=96)
 data=pg.evaluate('''()=>({samples,mode,controls:user.toArray(),gl:renderer.capabilities.isWebGL2,tex:renderer.info.memory.textures,music:audio?.state,clips:Object.keys(buffers),slots:stamps.size})''')
 (out/'session.json').write_text(json.dumps(data))
 print(len(data.pop('samples')),data,flush=True)
 pg.evaluate('''()=>{const old=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=fn=>fn.name==='tick'?0:old(fn)}''')
 pg.wait_for_timeout(2100)
 pg.evaluate(Path(__file__).with_name('route.js').read_text())
 for i in list(range(81,101)):
  shot(pg,f'window.followRoute({i}/6,1/6)',out/(f'{i:04d}.jpg'))
 b.close()
