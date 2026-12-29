"""python3 stills.py 雪夜来信.html 输出目录。提取实际 1280×720 画面并检查竖屏视场。"""
from shoot import *
f,out=sys.argv[1:3];out=Path(out);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=launch(p);pg=page(b,f,1280,720)
 pg.evaluate('chosenQuality="high";resize()')
 shot(pg,'t=1.81;draw(.08)',out/'room.jpg')
 pg.locator('#start').click(timeout=120000)
 for name,t0 in [('globe',.92),('cross',2.32),('train',4.29),('ice',13.2),('cafe',17.41),('letter',22.53),('tower',28.22),('flight',33.23),('square',42)]:
  shot(pg,f't={t0};draw(.095)',out/(name+'.jpg'))
 pg.set_viewport_size(dict(width=412,height=915))
 pg.wait_for_function('view.width===412 && view.height===915')
 for name,t0 in [('phone',.25),('latte',18.67),('sky',34.2),('arrival',42)]:
  shot(pg,f'mode="film";t={t0};draw(.09)',out/(name+'.jpg'))
 b.close()
