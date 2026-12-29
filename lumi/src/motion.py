"""Two authored, loopable beats plus a secondary simulated performance.
All matrices are formed in the neutral skeleton's coordinate space. Bake to
plain pose channels so the result travels in the .blend without a script."""
import math,os,time,json
from mathutils import Quaternion, Vector, Matrix, Euler
import numpy as np
from pathlib import Path
import bpy
def animate_dragon():
 root=Path(__file__).resolve().parents[1]
 sc=bpy.context.scene
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 pb=rig.pose.bones;rest=rig.data.bones
 Vec=Vector
 q0=Quaternion((1,0,0,0))
 duration=336
 sc.frame_start=1;sc.frame_end=duration
 sc.render.fps=24;sc.render.fps_base=1.
 def S(x):
  if x<=0:return 0.
  if x>=1:return 1.
  return x*x*(3.-2*x)
 def ease(x):return S(x)
 def key(t,data):
  for (a,x),(b,y) in zip(data,data[1:]):
   if t<=b:return x+(y-x)*ease((t-a)/(b-a))
  return data[-1][1]
 def curve(t,*data):
  return key(t,[(data[i],data[i+1]) for i in range(0,len(data),2)])
 def peak(t,center,width):
  return math.exp(-((t-center)/width)**2)
 def r(x=0,y=0,z=0):
  return Euler((math.radians(x),math.radians(y),math.radians(z))).to_quaternion()
 def short(q):
  if q.w<0.:q.negate()
  return q
 def arc(a,b,t):return a.slerp(b,max(.0,min(1.,t)))
 # All angles relative to a bone's rest frame. A WorldPose carries only
 # rigid position and rotation; no scaling or vertex swapping is required.
 class Pose:
  def __init__(self):
   self.rel={};self.rot={};self.loc={};self.pos={};self.props={}
  def body(self,n):
   if n in self.rot:return self.rot[n]
   par=rest[n].parent
   self.rot[n]=(self.body(par.name) if par else q0)@self.rel.get(n,q0)
   return self.rot[n]
  def head(self,n):
   if n in self.pos:return self.pos[n]
   par=rest[n].parent;p=rest[n].head_local
   if par:p=self.head(par.name)+self.body(par.name)@(p-par.head_local)
   self.pos[n]=p+self.loc.get(n,Vec())
   return self.pos[n]
  def tail(self,n):
   return self.head(n)+self.body(n)@(rest[n].tail_local-rest[n].head_local)
  def put(self,n,q,world=False):
   if world and rest[n].parent:q=self.body(rest[n].parent.name).inverted()@q
   self.rel[n]=short(q.copy().normalized())
   self.rot.pop(n,None)
  def setprop(self,ctrl,name,v):
   self.props[ctrl,name]=v
 def blink(t,start,down,hold,up):
  if t<start:return 0.
  if t<=start+down:return ease((t-start)/down)
  return 1.-ease((t-start-down-hold)/up)
 # The fingers do not lead the wrist. The wrist does not lead the elbow.
 # A short head anticipation and a lead by the eyes precede the wave.
 def primary(frame):
  P=Pose();f=frame-1
  second=f>=168;t=f-168 if second else f
  w=math.pi*2*t/168
  ramp=S(t/12)*S((168-t)/14)
  inhale=.5-.5*math.cos(2*w+.26*math.sin(3*w))
  beat=math.sin(w+.15*math.sin(2*w))
  shift=1.68*beat+.44*math.sin(3*w)
  arcside=curve(t,0,0,17,0,30,1,48,.84,60,.92,78,0,111,0,124,-.6,148,0,168,0)
  glance=curve(t,0,0,13,0,15,.58,19,.47,35,.35,49,.39,54,-.07,76,.035,100,0,112,0,115,-.46,134,-.39,140,.043,151,0)
  nod=curve(t,0,0,20,.15,40,-.27,55,.32,73,.1,91,0,101,.7,107,1.19,120,-.22,135,0)
  soft=curve(t,0,0,63,0,86,.15,99,.13,119,0)
  brows=.035*math.sin(w*2)+.08*arcside
  ask=.14*arcside
  smile=soft
  blush=.09*soft
  voice=0
  breath=inhale
  close=blink(t,49.3,2.31,.67,4.27)+blink(t,132.61,2.16,.47,4.93)
  blinks=[close,blink(t,49.52,2.33,.7,4.47)+blink(t,132.46,2.23,.61,4.97)]
  joy=[0.,0.];squint=[.13*soft,.14*soft]
  lean=0.;reach=0.;elbow=0.;wrist=0.;swing=0.;gather=0.;salute=0.;bow=0.;flash=0.
  tw=0.
  if second:
   arcside=curve(t,0,0,8,-.09,24,-.88,39,.21,57,.33,71,.29,80,.22,96,.26,109,.02,126,-.24,144,.04,164,0)
   glance=curve(t,0,0,6,0,9,-.69,13,-.52,24,-.43,28,.2,32,.04,48,.06,63,.07,67,-.12,93,-.1,110,.0,122,-.17,135,.037,151,0)
   lean=curve(t,0,0,17,-.08,30,-.23,52,.68,73,1,90,.88,101,.63,111,.36,125,-.22,142,.0)
   reach=curve(t,0,0,22,0,30,-.04,39,.19,53,.93,60,1.,76,.963,89,.99,102,.87,123,.0)
   elbow=curve(t,0,0,27,0,36,.04,45,.44,57,1,70,.93,86,.96,98,.87,108,.48,117,.21,128,0)
   wrist=curve(t,0,0,33,0,43,.10,55,.88,62,1.,70,.99,91,.99,99,.91,111,.39,124,0)
   swing=curve(t,0,0,48,0,56,.18,62,-.86,70,.98,78,-.86,86,.72,94,-.23,104,.17,116,0)
   gather=curve(t,0,0,16,0,32,.36,43,.23,61,.01,89,.04,105,.41,123,.23,136,.16,153,0)
   flash=curve(t,0,0,56,0,64,.15,71,.89,78,1.,86,.57,96,0)
   salute=curve(t,0,0,28,0,50,.87,66,1,89,.91,109,.37,128,0)
   bow=curve(t,0,0,103,0,112,-.11,123,.91,128,1.,142,-.08,154,0)
   nod=curve(t,0,0,16,-.35,24,-1.2,31,.32,43,-.1,51,.29,62,-.5,69,.41,77,.27,84,-.4,98,0,110,-.24,126,1.11,143,-.32,156,0)
   smile=curve(t,0,0,20,.07,32,.19,45,.59,60,.78,74,.94,84,.90,97,.69,110,.46,123,.68,133,.61,151,.25,166,0)
   voice=curve(t,0,0,24,0,32,.07,38,.06,43,.42,49,.74,52,.68,57,.12,63,0,72,.03,78,.11,86,.06,95,.0,117,0,123,.24,130,.16,139,0)
   blush=curve(t,0,0,27,.03,52,.21,70,.42,83,.48,107,.19,135,.24,164,0)
   ask=curve(t,0,0,16,.53,25,.49,34,.06,64,.14,72,.39,85,.37,99,.13,132,0)
   brows=curve(t,0,0,16,.24,24,.29,32,-.14,45,.12,58,.18,76,.15,92,.02,110,-.09,121,-.05,134,.13,145,.03,160,0)
   # The wink has a slower cheek lead and a different recovery from a blink.
   normal=blink(t,26.,2.14,.47,4.81)+blink(t,145.,2.33,.55,4.55)
   wink=blink(t,66.0,4.9,9.05,7.63)
   happy=blink(t,116.5,5.8,7.3,7.04)
   blinks=[normal+happy,blink(t,26.22,2.18,.54,4.65)+wink+blink(t,116.28,5.7,7.27,7.66)+blink(t,145.09,2.43,.67,4.65)]
   joy=[curve(t,0,0,109,0,120,.94,134,.98,143,0),curve(t,0,0,57,0,68,.95,77,.99,91,0,110,0,122,.96,134,1,143,0)]
   squint=[.25*smile+.127*flash+.075*bow,.245*smile+.34*flash+.055*bow]
   tw=salute
  P.loc['Center']=Vec((shift+lean*2.51,.53*math.sin(2*w)-1.8*bow,-.66*inhale-.52*(beat**2)-2.56*bow-1.19*salute))
  P.put('Pelvis',r(.18*beat,.19*beat+.34*lean,-.28*beat-.54*lean))
  P.put('Spine',r(.17*breath-.58*bow,-.23*beat-.84*lean,.34*arcside))
  P.put('Chest',r(.53*breath-1.57*bow+.12*beat,.16*beat-.15*lean,.46*arcside-.41*salute))
  P.put('Neck',r(-.12*breath-.38*nod,.11*beat-.34*lean,.48*arcside))
  P.put('Head',r(-.71*nod+.26*breath-1.61*bow,.46*beat+1.09*arcside-2.91*lean-.45*flash,2.24*arcside+.39*beat))
  P.put('Silk crest',r(.92*breath+1.09*nod,-.89*beat+1.74*lean,1.04*arcside))
  for name,v in [('Gaze',glance),('Brow lift',brows),('Curious',ask),('Voice',voice),('Smile',smile),('Blush',blush)]:P.setprop('Face',name,v)
  for j,(s,a) in enumerate([(1,'.L'),(-1,'.R')]):
   for name,v in [('Blink',blinks[j]),('Joy',joy[j]),('Squint',squint[j])]:P.setprop('Face',name+a,max(0,min(1.,v)))
   P.setprop('IK Foot'+a,'Space',1.)
   P.put('Collar'+a,r(.21*breath,-s*(.69*breath+(2.13 if j==1 else .47)*salute),s*.18*beat))
   swing0=.65*math.sin(w*2+.28*s)*ramp
   P.put('Upper arm'+a,r(-.83*breath+.32*beat-.48*swing0+.14*s,-s*(.41*breath+.31*s*beat+1.5*salute),s*.26*swing0))
   P.put('Forearm'+a,r(-.45*breath-.79*swing0-.56*beat-3.71*salute,s*.33*swing0,-.19*s*beat))
   P.put('Hand'+a,r(.39*swing0,-s*.62*swing0,1.83*swing0))
   if j==1 and second:
    aa='Upper arm'+a;bb='Forearm'+a;cc='Hand'+a
    def aim(name,direction):
     return (rest[name].tail_local-rest[name].head_local).rotation_difference(Vec(direction))
    # A small outward arc brings the wrist around the cheek, not through it.
    up=aim(aa,(s*(54.3+6*math.sin(math.pi*reach)),-13.6-1.6*flash,-37.7-2.8*math.cos(2*w)))
    P.put(aa,arc(P.body(aa),up,reach),True)
    fore=aim(bb,(s*(51.8+1.55*swing),-48.2,31.7+5.4*flash))
    fore=Quaternion(Vec((s*51.8,-48.2,33.)).normalized(),.246)@fore
    base_turn=aim(cc,(s*(.26+.34*swing),-.33-.11*math.sin(5*w),.87))
    # Align the dorsal normal with the back of the palm for the greeting.
    T=Vec((s*.237,-.217,-.965)).normalized();U=Vec((s*.942,-.18,.37));U=(U-T*U.dot(T)).normalized()
    end=(base_turn@T).normalized();old=(base_turn@U).normalized()
    target=Vec((s*.083,1,.15));target=(target-end*target.dot(end)).normalized()
    spin=math.atan2(end.dot(old.cross(target)),old.dot(target))
    hand=Quaternion(end,spin)@base_turn
    P.put(bb,arc(P.body(bb),fore,elbow),True)
    P.put(cc,arc(P.body(cc),hand,wrist),True)
   grip=.038*(1.-math.cos(w*2))+(.15 if j==0 else .09)*gather
   if j==1:grip-=.19*wrist
   P.setprop('Hand'+a,'Curl',grip)
   P.setprop('Hand'+a,'Clearance',curve(t,0,0,29,0,44,.849,51,1.,100,1.,119,.659,130,0.) if j==1 and second else 0.)
   P.setprop('Hand'+a,'Fan',.1*breath+(.62*wrist if j==1 else .16*salute))
   for k,name in enumerate(('Index','Middle','Ring','Little','Thumb')):
    P.setprop('Hand'+a,name,.032*math.sin(2*w-.7*k+s*.66)*ramp+(.041*swing*math.cos(.92*k) if j==1 else .0))
   fp=math.sin(w*3+.19*s)*ramp
   P.put('Wing base'+a,r(.32*beat,-s*(.36*fp+.88*salute),s*.17*beat))
   P.put('Wing wrist'+a,r(-.37*fp,-s*(.57*fp+1.17*salute),s*(.29*beat+.52*salute)))
   P.put('Wing fan'+a,r(.39*fp,-s*(.76*fp-.30*beat+.74*tw),s*.81*fp))
  for i in range(8):
   q=math.sin(w*2-.46*i)*ramp+.23*math.sin(5*w-.63*i)*ramp
   amp=(.03,.17,.31,.49,.71,.99,1.27,1.74)[i]
   P.put('Tail.%02d'%(i+1),r(amp*(q+.49*tw),-amp*(.76*q+.66*tw),amp*(math.sin(1.0*w-.5*i)*ramp-.66*tw+.4*q)))
  P.settle=(t,second,elbow,reach,wrist,lean,bow,beat,inhale,salute)
  for j,(s,a) in enumerate([(1,'.L'),(-1,'.R')]):
   if j==1:
    lift=curve(t,0,0,23,0,37,.35,48,.91,63,1.,99,.96,112,.52,131,0.) if second else 0.
    P.put('Tendril.01'+a,r(4.2*lift,-11.8*lift,3.5*lift))
    P.put('Tendril.02'+a,r(-2.7*lift,-3.75*lift,2.2*lift))
   # Limit the inherited pitch of the heavy locks. This still allows
   # secondary simulation to move their individual distal sections.
   P.put('Lock.01'+a,arc(P.body('Head'),P.body('Chest'),.76),True)
   P.put('Lock.02'+a,arc(P.body('Chest'),q0,.72),True)
   foreQ=P.body('Forearm'+a)
   P.put('Sleeve 1'+a,arc(foreQ,q0,.86),True)
   P.put('Sleeve 2'+a,arc(foreQ,q0,.98),True)
  return P
 frames=[primary(i) for i in range(1,duration+2)]
 # Simulate both halves of the clip, including a neutral pre-roll.
 if (root/'src/secondary.py').exists() and not os.getenv('NO_SIM'):
  env={'frames':frames,'duration':duration,'rest':rest,'q0':q0,'root':root,'math':math,'np':np,'V':Vec,'Quaternion':Quaternion,'r':r,'S':S,'arc':arc}
  exec(compile((root/'src/secondary.py').read_text(),str(root/'src/secondary.py'),'exec'),env)
 # Bake using FCurve buffers; only genuinely animated channels receive curves.
 if not rig.animation_data:rig.animation_data_create()
 action=bpy.data.actions.new('Pearl • 01 Breathe  |  02 Greeting')
 rig.animation_data.action=action
 def write(ctrl,path,values):
  target=pb[ctrl];data=target.path_from_id()+path
  P=np.array(values,float).reshape(len(values),-1)
  for c,vals in enumerate(P.T):
   if np.ptp(vals)<1e-7:
    if path.startswith('['):target[path[2:-2]]=float(vals[0])
    continue
   fc=action.fcurves.new(data,index=c,action_group=ctrl)
   # Exact frames and short bake intervals avoid overshoot at eyelid closures.
   keep=np.r_[True,(np.abs(np.diff(vals,n=2))>3e-7),True]
   co=np.stack((np.arange(1,len(vals)+1)[keep],vals[keep]),axis=-1)
   fc.keyframe_points.add(len(co));fc.keyframe_points.foreach_set('co',co.astype('f').ravel())
   for k in fc.keyframe_points:k.interpolation='LINEAR'
   fc.update()
 for name in set().union(*(P.rel.keys() for P in frames)):
  q=rest[name].matrix_local.to_quaternion()
  qq=[short(q.inverted()@P.rel.get(name,q0)@q) for P in frames]
  for i in range(1,len(qq)):
   if qq[i].dot(qq[i-1])<0:qq[i].negate()
  write(name,'.rotation_quaternion',qq)
 for ctrl,prop in frames[0].props:
  write(ctrl,'["'+prop+'"]',[P.props[ctrl,prop] for P in frames])
 for name in frames[0].loc:
  q=rest[name].matrix_local.to_quaternion()
  write(name,'.location',[q.inverted()@P.loc[name] for P in frames])
 for label,f in [('A · 静候 / idle',1),('Blink',52),('Look aside',122),('B · 招手 / greeting',169),('Lead with eyes',183),('Open palm',226),('Wink',243),('Bow',295),('Loop end',337)]:sc.timeline_markers.new(label,frame=f)
 action.use_fake_user=True
 sc.frame_set(1);bpy.context.view_layer.update()
 print('BAKE',len(action.fcurves),'channels',sum(len(fc.keyframe_points) for fc in action.fcurves),'keys',flush=True)
 return action
dragon_action=animate_dragon()
if __name__=='__main__' and Path(__file__).name=='motion.py':
 exec((Path(__file__).parent/'finish.py').read_text(),globals())
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('MOTION_FILE','cache/Motion.blend')),compress=True)
