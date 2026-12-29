"""Functional tests on a freshly reopened Blender file. No data is baked back."""
import bpy,os,numpy as np,json,math
from mathutils import Matrix,Vector,Quaternion
from pathlib import Path
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
os.environ.pop('SHOTS',None)
exec((base/'src/draw.py').read_text())
PC=arm.pose.bones
if arm.animation_data:arm.animation_data.action=None
def tick():
 arm.update_tag();bpy.context.view_layer.update()
def getposed():
 tick();return arm.evaluated_get(dg).pose.bones
def pos(p):
 p.update();return p.v.copy()
def pose_test():
 result={}
 for b in PC:
  if b.name.startswith('IK '):b['Space']=0.
 pc=getposed()
 names=[q+a for a in ('.L','.R') for q in ('Upper arm','Forearm','Hand','Thigh','Shin','Foot')]
 rest={k:pc[k].matrix.copy() for k in names}
 for b in PC:
  if b.name.startswith('IK '):b['Space']=1.
 pc=getposed();ik={}
 for k in names:
  old=rest[k];new=pc[k].matrix.copy()
  ang=math.degrees(new.to_quaternion().rotation_difference(old.to_quaternion()).angle)
  ik[k]={'deviation_mm':(new.translation-old.translation).length,'angle_deg':min(ang,360-ang)}
 result['ik']=ik
 for b in PC:
  if b.name.startswith('IK '):b['Space']=0.
 pc=getposed()
 pin=[p for p in model if p.obj.name.startswith(('Sixfold • hairpin','Braid • ','Pin •'))]
 fixed=[p for p in model if p.obj.name.startswith(('Fringe','Temple','Forelock','Crown • fitted'))]
 before={p:pos(p) for p in pin+fixed}
 init=pc['Head'].matrix.copy()
 data=[]
 for val in [(.18,-.37,.24),(-.1,.8,.47),(0,0,0)]:
  PC['Head'].rotation_quaternion=Quaternion((1.,*val)).normalized()
  pose=getposed();diff=pose['Head'].matrix @ init.inverted()
  def deviation(p):
   pred=before[p] @ np.array(diff.to_3x3()).T+np.array(diff.translation)
   return float(np.max(np.linalg.norm(pos(p)-pred,axis=1)))
  data.append({'pin_mm':max(deviation(p) for p in pin),'bangs_mm':max(deviation(p) for p in fixed)})
 result['rotation']=data
 # Keep the pose fixed, then change the actual Blender camera. Include every
 # evaluated vertex; ordering by object keeps the comparison independent of rendering.
 from hashlib import sha256
 def digest():
  tick();h=sha256()
  for p in model:h.update(pos(p).tobytes())
  return h.hexdigest()
 d=digest();result['camera_hashes']=[d]
 for triad in [(2.,.4,.24),(.35,-.8,1.3),(1.6,.45,4.3)]:
  sc.camera.rotation_euler=triad
  result['camera_hashes'].append(digest())
 assert len(set(result['camera_hashes']))==1
 for k in ['Face','Hand.L','Hand.R']:
  for item in PC[k].keys():
   if type(PC[k][item])==float:PC[k][item]=0.
 tick()
 return result
def expression_test():
 global model
 model=[p for p in model if p.obj.users_collection[0].name.startswith(('02','03','04'))]
 face=PC['Face'];props=[k for k in face.keys() if isinstance(face[k],float)]
 def placed(o):return o.evaluated_get(dg).data
 def bv(o):return BVHTree.FromObject(o,dg,deform=True)
 skull=next(p.obj for p in model if p.obj.name.startswith('Face •'))
 b=bv(skull)
 facts={}
 for i,vals in enumerate([{}, {'Smile':.7,'Squint.L':.23,'Squint.R':.16,'Blush':.31},{'Smile':.9,'Voice':.83,'Squint.L':.54,'Squint.R':.37,'Blush':.42,'Curious':.29},{'Blink.R':.52,'Blink.L':.5},{'Blink.R':1.,'Blink.L':1.},{'Blink.R':1.,'Joy.R':.95,'Gaze':.39,'Smile':.84,'Squint.L':.28,'Curious':.39,'Blush':.52},{'Blink.R':1.,'Blink.L':1.,'Joy.R':1.,'Joy.L':1.,'Smile':.87,'Voice':.93,'Blush':.48},{'Curious':.86,'Brow lift':.27,'Gaze':-.76,'Voice':.27}]):
  for key in props:face[key]=float(vals.get(key,0))
  tick()
  faults={};hits={}
  for p in model:
   p.update();o=p.obj
   if not o.data.shape_keys:continue
   m=placed(o);t=bv(o)
   cross=t.overlap(b)
   if cross:hits[o.name]=len(cross)
   H=[(u,v) for u,v in t.overlap(t) if u<v and not set(m.polygons[u].vertices).intersection(m.polygons[v].vertices)]
   if H:faults[o.name]=len(H)
  facts[i]={'self':faults,'skin':hits}
  still('emotion%d'%i,0,0,470,285,395,3)
  if i in (1,3,5,6):still('etilt%d'%i,68,-14,465,321,408,2)
  print('face',i,facts[i],flush=True)
 return facts
data=pose_test()
print('toggle',data['ik'],data['rotation'],flush=True)
data['expressions']=expression_test()
data['bad_drivers']=[]
for target in [arm,*bpy.data.shape_keys,*(m.node_tree for m in bpy.data.materials if m.use_nodes)]:
 if target.animation_data:
  for dr in target.animation_data.drivers:
   if not dr.driver.is_valid:data['bad_drivers'].append([target.name,dr.data_path])
(base/'qa'/'posecheck.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
