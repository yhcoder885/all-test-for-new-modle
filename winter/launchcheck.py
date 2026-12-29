"""栈桥互动从地图抵达后的站位开始，按 E 点火。记录同一时钟的侧后、板面与低机位，复测再次点燃。"""
from labkit import offline
from shoot import shot
from pathlib import Path
import time,sys
f,out=sys.argv[1:3]
out=Path(out);out.mkdir(parents=True,exist_ok=True)
with offline(f,820,460) as pg:
 def call(q):return pg.evaluate('()=>{'+q+'}')
 def snap(name,q):shot(pg,q,out/(name+'.jpg'))
 snap('init','t=47;arrive(point("ice"));draw(.02)')
 print(call('return [nearPlace?.id,user.toArray(),cam.position.toArray(),safe(user.x,user.z),contextGL.getError()]'),flush=True)
 assert call('return nearPlace?.id')=='ice'
 pg.keyboard.press('e')
 assert call('return events.lantern')==47
 def interval(age):
  return 'for(let j=0;j<50&&t<47+%s-.062;j++){t+=.05;flyLanterns(t)} t=47+%s;'%(age,age)
 for i,a in enumerate([.14,.47,.864,1.264,1.656,1.872,2.244,2.71,3.44,4,4.92]):
  snap('take%02d'%i,interval(a)+'draw(.055)')
  if i==1:
   pg.keyboard.press('e');assert call('return events.lantern')==47
  if i==3 or i==7:
   snap('back%d'%i,"mode='inspect';frame(V(-12.48,1.034,1.513),V(-11.482,1.197,2.618),54);focus.value=1.227;draw(0)")
   snap('down%d'%i,"mode='inspect';frame(V(-13.68,.193,1.962),V(-11.47,1.089,2.75),63);focus.value=2.67;draw(0)")
   call('mode="walk";step(0);')
  if i==8:
   call('pitch=.34')
 print(call('return floating.filter(x=>x.g.visible).map(o=>[o.since,o.g.position.toArray(),o.warmth.value])'),flush=True)
 call('pitch=-.143;step(0);prompts()')
 pg.keyboard.press('e')
 assert call('return events.lantern')>51
 snap('second','t+=1.12;draw(.073)')
 snap('tie','mode="inspect";frame(V(-10.56,.53,1.702),V(-10.527,.216,1.162),46);focus.value=.57;draw(.052)')
 snap('knot','frame(V(-10.571,.829,.739),V(-11.204,.812,1.033),54);focus.value=.72;draw(.052)')
 snap('bank','frame(V(-16.868,.51,-4.935),V(-17.564,.263,-5.911),53);focus.value=1.24;draw(.052)')
 snap('bank2','frame(V(-9.46,.39,-1.09),V(-9.71,.21,-2.733),72);focus.value=1.633;draw(.052)')
 print(call('return [stamps.has("ice"),contextGL.getError(),renderer.info.memory]'),flush=True)
