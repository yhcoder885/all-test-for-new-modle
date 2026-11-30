"""Retarget the approved V2 silk cascade and independently stacked front ribbons."""
import bpy,math,os
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
R=Path(os.environ.get('SUZU_REPO','/workspace/scratch/f060b5601755/suzu_v3_work'))
s=bpy.context.scene
rig=s.objects['Suzu · Humanoid']
body=s.objects['Suzu · Body']
face=s.objects['Suzu · Face']
for o in list(s.objects):
 if o.get('suzu_stage_role') in ('hair','fine hairline mesh') and 'concealed hairline liner' not in o.name:
  bpy.data.objects.remove(o,do_unlink=True)
liner=next(o for o in s.objects if 'concealed hairline liner' in o.name)
liner.name='R10 · recessed scalp support'
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
pts=[(body.matrix_world@v.co) for v in body.data.vertices]
tree=BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in body.data.polygons])
p=Vector((0,.023,1.507))
def scalp(phi,theta,margin):
 n=Vector((math.sin(theta)*math.sin(phi),-math.sin(theta)*math.cos(phi),math.cos(theta)))
 h=tree.ray_cast(p+n*.35,-n,.47)[0]
 return (h if h is not None else p+Vector((.083*n.x,.095*n.y,.112*n.z)))+n*margin
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
with bpy.data.libraries.load(str(R/'assets/suzu_v2_phaseB.blend'),link=False) as (src,dst):
 names=[n for n in src.collections if n.startswith(('H02','H03','H04','H05','H06')) or n=='SUZU_HAIR_BACK']
 dst.collections=names
assert len(dst.collections)==6
coll=bpy.data.collections.new('SUZU · R10 four-layer silk');s.collection.children.link(coll)
for c in dst.collections:coll.children.link(c)
bpy.context.view_layer.update()
def scale(p0):
 x,y,z=p0
 k=smooth((z-1.20)/.19)
 zz=z+.032+.001*math.sin(9*x)
 zz=zz+(1.380+(z-1.324)*.875-zz)*smooth((z-1.27)/.16)
 return Vector((x*(1-.18*k),.020+(y-.020)*(1-.18*k),zz))
def corner_uv(o):
 a=o.data.uv_layers.active.data
 uv=[None]*len(o.data.vertices)
 for i,l in enumerate(o.data.loops):
  if uv[l.vertex_index] is None:uv[l.vertex_index]=a[i].uv.copy()
 return uv
backi=0
for c in dst.collections:
 for o in sorted(c.objects,key=lambda a:a.name):
  if o.type!='MESH':continue
  old=o.matrix_world.copy()
  uv=corner_uv(o)
  pts=[old@v.co for v in o.data.vertices]
  is_back=c.name=='SUZU_HAIR_BACK'
  main=o.name.startswith('Suzu Back MID')
  if main:
   backi+=1
   rings=24
   startz=max(x.z for x in pts);endy=min(x.z for x in pts)
  for i,v in enumerate(o.data.vertices):
   q=scale(pts[i])
   u,t=uv[i]
   if main and t<.48:
    k=(backi-4.5)/3.5
    phi=math.pi+.99*k
    ang=.10+1.47*(t/.48)**.66
    core=scalp(phi,ang,.0088+.0019*(backi%3))
    j=(i//rings)*rings
    avg=sum(pts[h].x for h in range(j,min(len(pts),j+rings)))/rings
    width=.006+.025*smooth(t/.21)-.006*smooth((t-.33)/.15)
    across=(u-.5)*2
    th=-math.cos(math.tau*(i%rings)/rings)
    target=core+Vector((width*across,.0023*(1-across*across)+.0016*th,.012*(1-abs(across))*smooth(t/.19)))
    # Blend to the original designer's exact lower-silk trajectory and banking.
    factor=1-smooth((t-.24)/.24)
    q=q.lerp(target,factor)
   elif c.name.startswith(('H02','H03','H04')):
    # Existing V2 center/temple gestures; expose a small eyebrow air lane.
    if abs(q.x)>.027 and abs(q.x)<.065:
     q.z+=.0074*smooth((q.z-1.442)/.024)*(1-smooth((q.z-1.50)/.035))
    q.y-=.0029*math.sin(math.pi*t)
   v.co=q
  o.parent=rig;o.parent_type='BONE';o.parent_bone='J_Bip_C_Head';bpy.context.view_layer.update();o.matrix_world=Matrix.Identity(4)
  o['suzu_stage_role']='hair'
# Re-author three V2 wisps into surface-conforming, separately pointed
# underlocking ribbons for the part. These replace objects, not add a cap.
import sys
sys.path.insert(0,str(R/'tools/v2_phaseB/head'))
from hair_mesh import ribbon
front=next(c for c in dst.collections if c.name.startswith('H03'))
for j,(name,rows) in enumerate([
 ('Air 02', [(-.024,.010,1.622,.0021,.0012,-16),(-.024,-.029,1.627,.010,.0024,-8),(-.022,-.060,1.608,.0126,.0032,3),(-.017,-.080,1.570,.0128,.0035,13),(-.016,-.090,1.532,.0091,.0027,22),(-.004,-.095,1.496,.00012,.00007,28)]),
 ('Air 03',[(.024,.010,1.617,.002,.0008,8),(.029,-.025,1.626,.010,.0024,12),(.030,-.059,1.605,.0131,.0031,17),(.029,-.078,1.565,.0141,.0036,20),(.023,-.093,1.530,.011,.0026,26),(.033,-.086,1.495,.00014,.00008,33)]),
 ('Air 04',[(-.045,.014,1.613,.002,.0009,-9),(-.066,-.019,1.615,.011,.0024,-14),(-.072,-.043,1.583,.0123,.0035,-19),(-.074,-.058,1.551,.0131,.0034,-25),(-.077,-.055,1.506,.009,.0021,-28),(-.082,-.042,1.445,.00012,.00006,-32)])
]):
 old=next(o for o in front.objects if o.name.startswith(name))
 mat=old.data.materials[0];bpy.data.objects.remove(old,do_unlink=True)
 o=ribbon('R10 · part filler '+str(j+1),[(x,y+.0075*math.sin(math.pi*k/(len(rows)-1)),z,w,h,r) for k,(x,y,z,w,h,r) in enumerate(rows)],lambda t,p:(p.x*4,-1,.48*(1-t)),front,'fine',.07*j,stations=65,sides=22,crease=.095,wing=.13)
 o.data.materials[0]=mat;o['suzu_stage_role']='hair'
 o.parent=rig;o.parent_type='BONE';o.parent_bone='J_Bip_C_Head';bpy.context.view_layer.update();o.matrix_world=Matrix.Identity(4)
# Rebuild the mid layer directly from the approved V2 control rails.
# Take the original waterfall taper below the nape and continue each whole
# section to its own measured root, instead of splicing vertex envelopes.
from build_back import MID, shell_y
back=next(c for c in dst.collections if c.name=='SUZU_HAIR_BACK')
old_mains=[o for o in back.objects if o.name.startswith('Suzu Back MID')]
base_mat=old_mains[0].data.materials[0]
for o in old_mains:bpy.data.objects.remove(o,do_unlink=True)
for j,(name,v2) in enumerate(MID):
 u=(j-3.5)/3.5
 pan=math.pi+1.24*u
 a=scalp(pan,.093+.023*(j%3),.0068)
 b=scalp(pan,.35,.0098)
 c=scalp(pan,.67,.0114)
 e=scalp(pan,1.04,.0131)
 f=scalp(pan,1.35,.0134)
 # The upper-back leaves meet each other with a narrow overlap and strong
 # shared root direction, then preserve the original varied lower waves.
 rows=[(*a,.002,.00065,0),(*b,.0125,.0018,7*u),(*c,.022,.0027,10*u),
       (*e,.029,.0034,12*u),(*f,.032,.0033,15*u)]
 for z,x,w,y in reversed(v2):
  if z>1.458:continue
  point=scale((x,shell_y(x,z)+y,z))
  rows.append((*point,w*(.95+.04*abs(u)),min(.0048,.11*w),21*u+4*math.sin(z*7+j)))
 o=ribbon('R10 · full-length silk leaf '+name,rows,lambda t,p:(p.x*5,1,.52*(1-t)) ,
     back,'back_mid',.13*j,stations=110,sides=24,crease=.10,wing=.16)
 o.data.materials[0]=base_mat;o['suzu_stage_role']='hair'
 o.parent=rig;o.parent_type='BONE';o.parent_bone='J_Bip_C_Head';bpy.context.view_layer.update();o.matrix_world=Matrix.Identity(4)
# Keep the liner below the part; its remaining slivers read as matching hair.
m=base_mat.copy();m.name='R10 · low-gloss silver backing'
liner.data.materials[0]=m
for v in liner.data.vertices:
 if v.co.y<-.015 and abs(v.co.x)<.065:
  w=smooth((-.015-v.co.y)/.035)
  v.co.y+=.0024*w;v.co.z+=.0085*w
# Small outline-only face refinement, without changing the approved armature.
keys=face.data.shape_keys.key_blocks
bb=[x.co.copy() for x in keys[0].data]
for key in keys:
 for i,v in enumerate(key.data):
  x,y,z=bb[i]
  if y<-.035 and 1.39<z<1.441 and .020<abs(x)<.070:
   a=smooth((abs(x)-.020)/.021)*(1-smooth((abs(x)-.059)/.011))
   a*=math.sin(math.pi*(z-1.39)/.051)
   v.co.x*=1+.05*a
  v.co.z+=.00145*math.exp(-((z-1.383)/.009)**2-(x/.016)**2)*smooth((-y-.035)/.028)
for v,k in zip(face.data.vertices,keys[0].data):v.co=k.co
bpy.context.view_layer.update()
assert backi==8
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'r10_silk_study.blend'),compress=True)
print('Retained three rear layers, eight remapped crown-to-tip main leaves, 18 independent front elements',flush=True)
