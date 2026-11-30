"""Bake a real 342-frame performance on the original 186-bone Alice rig."""
import bpy,sys,math,json,hashlib,struct
from pathlib import Path
from mathutils import Vector as V,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pose_lib import chain,sample_chain,solve_chain,assign,qxyz,turn_world
D=Path.cwd();S=bpy.context.scene;F=S.objects['Face'];R=next(o for o in S.objects if o.type=='ARMATURE');P=R.pose.bones
keys=F.data.shape_keys.key_blocks
def mark():
 h=hashlib.sha256()
 for k in keys:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
target=json.load(open('lock.json'))['sha256'];assert mark()==target
def sm(a,b,t):
 t=max(0,min(1,(t-a)/(b-a)));return t*t*(3-2*t)
def pulse(a,b,c,d,t):return sm(a,b,t)*(1-sm(c,d,t))
def bend(n,radphase):
 b=P.get('J_Bip_C_'+n)
 if b:b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion((1,0,0),radphase)
seconds=json.load(open('secondary.json'))
selected=['J_Bip_'+h+'_'+n for h in ('L','R') for n in ('UpperArm','LowerArm','Hand')]
selected+=[k for k in ('J_Bip_C_Hips','J_Bip_C_Spine','J_Bip_C_Chest','J_Bip_C_UpperChest','J_Bip_C_Neck','J_Bip_C_Head') if k in P]
selected=list(dict.fromkeys(selected+seconds))
for n in selected:P[n].rotation_mode='QUATERNION'
S.render.fps=30;S.frame_start=1;S.frame_end=342
poses=[(1.14,1.62,2.37,2.68,{'MTH_Fun':.51,'MTH_Up':.30,'EYE_Fun':.12}),
 (2.74,3.18,3.82,4.12,{'MTH_Joy':.77,'BRW_Joy':.33,'EYE_Fun':.30}),
 (4.14,4.52,5.18,5.46,{'MTH_Fun':.63,'EYE_Joy':.91,'EYE_Close':.08}),
 (5.52,5.83,6.36,6.72,{'MTH_O':.74,'EYE_Surprised':.55,'BRW_Surprised':.27})]
minP=1.;reach=0.
for i in range(342):
 t=i/30
 for b in P:b.matrix_basis.identity()
 bpy.context.view_layer.update()
 refs={h:sample_chain(P,h,False) for h in ('L','R')}
 torso=P['J_Bip_C_Hips'];yaw=0
 # The foot stance stays planted; the turn starts in the spine.
 yaw=14*pulse(9.14,10.2,11.38,12.,t)
 breath=math.sin(t*math.tau/4.4)
 bend('Chest',math.radians(1.15)*breath)
 bpy.context.view_layer.update()
 for n,x,y,z in [('Spine',0,1.22*breath,yaw*.38),('UpperChest',.25*breath,0,yaw*.54),('Neck',-.4,1.15*breath,yaw*.14),('Head',.15,2.4*math.sin(t*.9),yaw*.21)]:
  if P.get('J_Bip_C_'+n):turn_world(P['J_Bip_C_'+n],x,y,z)
 wave=pulse(6.56,7.46,8.82,9.63,t)
 for h in ('L','R'):
  b=chain(P,h,False);sg=-1 if h=='L' else 1
  natural=V((sg*(.243+.002*breath),.050,.870+.0022*breath))
  alt=V((sg*(.300+.037*math.sin(t*10.8)),.124+.008*math.sin(t*10.8),1.476+.022*math.cos(t*10.8)))
  w=wave if h=='R' else 0.
  tar=natural.lerp(alt,w)
  # Positive posterior in shot coordinates maps to Alice world minus Y.
  pole=V((sg*.33,-1.,-.077))
  err=solve_chain(b,refs[h],tar,pole)
  a=b[0].head.copy();c=b[1].head.copy();d=b[2].head.copy();v=d-a
  post=-(c-a-v*((c-a).dot(v)/v.length_squared)).y
  assert post>.002,(i,h,post)
  minP=min(minP,post);reach=max(reach,err)
  turn_world(b[2],1.1+5*w,sg*(4.5+10*w*math.sin(t*10.8)),sg*5*w)
 for j,n in enumerate(seconds):
  b=P.get(n)
  if not b:continue
  a=math.radians(.25+.38*wave+.83*abs(yaw)/14)
  b.rotation_quaternion=Quaternion((0,0,1),a*math.sin(t*4.5+j*.39))
 for n in selected:
  b=P[n];b.keyframe_insert('rotation_quaternion',frame=i+1,group=n);b.keyframe_insert('location',frame=i+1,group=n)
 state={}
 for p,q,r,u,vals in poses:
  f=pulse(p,q,r,u,t)
  for k,v in vals.items():state[k]=max(state.get(k,0),f*v)
 blink=max(pulse(a,a+.063,a+.112,a+.20,t) for a in (.72,2.56,4.0,6.29,9.6,10.85))
 state['EYE_Close']=max(state.get('EYE_Close',0),blink)
 for k in keys[1:]:
  k.value=state.get(k.name.split('Fcl_')[-1],0.0);k.keyframe_insert('value',frame=i+1,group='Alice native expressions')
assert mark()==target
S.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'v5-performance.blend'),compress=True)
json.dump({'frames':342,'fps':30,'min_elbow_posterior_m':minP,'max_target_error_m':reach,'native_shape_sha256':target},open('v5-motion-audit.json','w'),indent=2)
print('V5 PERFORMANCE BAKED',minP,reach,flush=True)
