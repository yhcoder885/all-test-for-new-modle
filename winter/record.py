"""python record.py 雪夜来信.html 影片目录 [帧率] [宽] [高] [main,free,portrait]。定时推进而非实时。
Playwright 停浏览器调度的 tick。每格强制读回同一次页面的 WebGL 输出，无调试叠加，无插帧。"""
from shoot import *
f,out=sys.argv[1:3];out=Path(out);out.mkdir(parents=True,exist_ok=True)
rate,w,h=[int(s) for s in sys.argv[3:6]] if len(sys.argv)>3 else (6,768,432)
jobs=(sys.argv[6] if len(sys.argv)>6 else 'main,free').split(',')
def main(pg,folder,fps):
 d=out/folder;d.mkdir(exist_ok=True)
 pg.screenshot(path=d/'welcome.jpg',quality=96,timeout=120000)
 for i in range(fps*49):
  if i==2*fps:
   pg.locator('#start').click(timeout=120000)
  if i==44*fps+1:
   pg.keyboard.down('w')
   pg.mouse.move(w*.42,h*.45);pg.mouse.down()
  if 44*fps<i<47*fps:
   s=(i-44*fps)/(fps*3)
   pg.mouse.move(w*.42+74*s,h*.45+42*s)
  if i==round(46.5*fps):
   pg.keyboard.up('w');pg.mouse.up()
  if i==47*fps:
   pg.keyboard.press('g')
   pg.mouse.move(w*.45,h*.5);pg.mouse.down()
  if i>47*fps:
   s=(i-47*fps)/(2*fps)
   pg.mouse.move(w*.45+132*s,h*.5+20*s)
  st=i/fps if i<fps*2 else i/fps-2
  shot(pg,f't={st};draw(1/{fps})',d/('%04d.jpg'%i))
  if i in [fps*44+3,fps*47+3]:pg.screenshot(path=d/('ui%d.jpg'%i),quality=96,timeout=90000)
 pg.mouse.up()
 print(pg.evaluate('[mode,stamps.size,t,user.toArray(),cam.aspect,view.width,view.height]'),flush=True)
with sync_playwright() as p:
 b=launch(p)
 start_time=time.monotonic()
 pg=page(b,f,w,h)
 print('冷页',round(time.monotonic()-start_time,2),pg.evaluate('()=>[t,innerWidth,innerHeight,mode,!navigator.onLine,contextGL.getError()]'),flush=True)
 pg.set_default_timeout(75000)
 if (out/'main-fps').exists():rate=int((out/'main-fps').read_text())
 if 'main' in jobs:main(pg,'main',rate)
 if 'free' in jobs:
  if (out/'free-fps').exists():rate=int((out/'free-fps').read_text())
  d=out/'free';d.mkdir(exist_ok=True)
  pg.evaluate(Path(__file__).with_name('route.js').read_text())
  for i in range(rate*42):
   shot(pg,f'window.followRoute({i/rate},1/{rate})',d/('%04d.jpg'%i))
 if 'survey' in jobs:
  from survey import capture
  capture(pg,out/'survey')
 if 'portrait' in jobs:
  pg.close();w,h=360,800
  pg=page(b,f,w,h)
  main(pg,'portrait',rate)
 b.close()
