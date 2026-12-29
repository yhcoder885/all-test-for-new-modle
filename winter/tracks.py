"""落脚和后退回看。W 键调用交付版步进，相机探针对同一批历史改变观察距离和俯角。"""
from labkit import offline
from shoot import shot
import sys,json,time
from pathlib import Path
f,out=sys.argv[1:3];out=Path(out);out.mkdir(exist_ok=True,parents=True)
with offline(f,810,456) as pg:
 def call(q):return pg.evaluate('()=>{'+q+'}')
 def snap(name,script):
  shot(pg,script,out/(name+'.jpg'))
 def inspect(tag,x,y,z,u,v,w,fov=62):
  snap(tag,'mode="inspect";frame(V(%s,%s,%s),V(%s,%s,%s),%s);focus.value=1.8;t+=.05;draw(.05)'%(x,y,z,u,v,w,fov))
 call('''mode='walk';t=47;sceneWeather=weatherBlend=0;user.set(2.854,1.65,15.213);yaw=.003;pitch=-.886;kneel=true;menu();draw(.021)''')
 pg.keyboard.down('w')
 for n in range(4):
  call('for(let j=0;j<8;j++){t+=.092;step(.092);rasterTracks(.092)}')
  snap('walk%d'%n,'t+=.095;draw(.095)')
 pg.keyboard.up('w')
 call('for(let j=0;j<12;j++){t+=.054;step(.054);rasterTracks(.054)}')
 u=call('return tracks.filter(v=>v.i===1&&v.pressure>.726).map(v=>[v.x,v.z,v.pressure,v.life])')
 print('输入和落点',u,flush=True)
 if len(u)<4:raise RuntimeError('检查线路阻挡或按键状态')
 x,z,_,_=u[3]
 for n,(y,d,angle) in enumerate([(.46,.19,62),(.162,.28,53),(.124,1.05,62),(.77,2.08,62),(1.2,4,57),(1.55,6,40),(1.55,12,20),(1.62,20,12),(.51,.39,64)]):
  inspect('heel%d'%n,x+.12,y,z+d,x,.044,z,angle)
 inspect('scuff',1.93,.387,14.45,2.913,.05,14.71)
 inspect('tree',1.41,.842,4.77,.44,.107,3.22)
 inspect('lamp',3.226,.187,13.476,3.439,.088,14.38,68)
 inspect('cafe',1.3,1.61,12.54,5.1,1.108,11.361,61)
 print('历史／资源',call('return [tracks.length,stampGrid.size,renderer.info.memory,contextGL.getError()]'),flush=True)
