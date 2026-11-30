"""Suzu V3: smooth crown sheet with a split fringe, sparse broad lengths, and curved side pony."""
import bpy,math,sys,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
sys.path.insert(0,os.environ['SUZU_RIBBON_LIB'])
from hair_mesh import ribbon,mesh,guide
s=bpy.context.scene; rig=s.objects['Suzu · Humanoid']
dg=bpy.context.evaluated_depsgraph_get()
def bvh(o):
 ev=o.evaluated_get(dg);m=ev.to_mesh()
 x=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]);ev.to_mesh_clear();return x
trees=[bvh(s.objects[n]) for n in ('Suzu · Face','Suzu · Body')]
pivot=Vector((0,.020,1.507))
def sample(phi,theta,offset):
 z=math.cos(theta);r=math.sin(theta);n=Vector((math.sin(phi)*r,-math.cos(phi)*r,z));o=pivot+.35*n
 h=[q for b in trees if (q:=b.ray_cast(o,-n,.48))[0] is not None]
 if not h:return pivot+Vector((.084*n.x,.094*n.y,.113*n.z))+n*offset
 q=min(h,key=lambda q:q[3])[0]
 return q+n*offset
C=bpy.data.collections.new('SUZU · V3 R98 wide sheet hair');s.collection.children.link(C)
mats=[]
for name,f in [('silver','silver'),('pearl','pearl'),('inner','inner')]:
 m=bpy.data.materials.new('R98 hair · '+name);m.use_nodes=True;nd=m.node_tree.nodes;l=m.node_tree.links
 tex=nd.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(D/'silver_tex'/(f+'.png')));tex.image.pack()
 b=nd.get('Principled BSDF');l.new(tex.outputs['Color'],b.inputs['Base Color']);l.new(tex.outputs['Color'],b.inputs['Emission Color'])
 b.inputs['Emission Strength'].default_value=.13;b.inputs['Roughness'].default_value=.88;b.inputs['Specular IOR Level'].default_value=.10
 mats.append(m)
def attach(o,i):
 o.data.materials[0]=mats[i];w=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone='J_Bip_C_Head';bpy.context.view_layer.update();o.matrix_world=w;o['suzu_stage_role']='hair'
 return o
# One continuous smooth crown, split into angular tips only where bang ends.
# Soft temple rounding belongs to the same sheet instead of lateral tubes.
knots=[(-1.78,1.64),(-1.51,1.88),(-1.35,1.40),(-1.04,1.69),(-.91,1.29),(-.69,1.55),(-.52,1.20),(-.38,1.44),(-.23,1.19),(.06,1.67),(.19,1.15),(.39,1.28),(.52,1.50),(.63,1.23),(.79,1.50),(.93,1.31),(1.10,1.67),(1.23,1.38),(1.42,1.92),(1.67,1.56),(1.79,1.66)]
def ease(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def edge(phi):
 if abs(phi)>1.79:return 1.65+.48*ease((abs(phi)-1.79)/1.35)
 for (a,z),(b,y) in zip(knots,knots[1:]):
  if a<=phi<=b:
   t=(phi-a)/(b-a)
   return z+(y-z)*(0.22*t+.78*ease(t))
 return 1.65
def sheet(name,inner):
 wide,depth=224,44
 vv=[tuple(sample(0,0,.0038 if inner else .0105))];uv=[(.5,0)];ff=[]
 for j in range(1,depth+1):
  t=j/depth
  for i in range(wide):
   a=-math.pi+math.tau*i/wide
   front=ease((1.57-abs(a))/.49)
   if inner:
    stop=.63+(1-front)*(.90+.49*ease((abs(a)-1.18)/1.5))
    lift=.0038-.0020*t
   else:
    stop=edge(a)
    lift=.0105-.0040*ease((t-.60)/.4)+.0033*math.sin(math.pi*t)*ease((1.70-abs(a))/.65)+.0022*math.sin(math.pi*t)**1.5*math.sin(3.3*a+.9*t)
   phi=a+.17*math.sin(math.pi*t)*math.cos(a*.91)
   q=sample(phi,t*stop,lift)
   vv.append(tuple(q));uv.append((.50+.43*math.sin(a*.87),t))
 for i in range(wide):
  next=(i+1)%wide
  ff.append((0,1+next,1+i))
  for j in range(depth-1):
   a=1+j*wide+i;b=1+j*wide+next;ff.append((a,b,b+wide,a+wide))
 ob=mesh(name,vv,[tuple(reversed(f)) for f in ff],uv,C,'crown',0)
 if not inner:
  solid=ob.modifiers.new('Hair-sheet edge thickness','SOLIDIFY');solid.thickness=.0011;solid.offset=-1
 return attach(ob,2 if inner else 0)
sheet('R98 · concealed hairline liner',True)
sheet('R98 · continuous silk crown with scalloped V fringe',False)
def broad(name,rows,direction,mat,role):
 o=ribbon(name,rows,direction,C,role,stations=68,sides=16,depth_balance=.57,crease=.025,wing=.055)
 return attach(o,mat)
# Explicit guide rails, nested and varied by 3D waves and endpoints.
for i,(u,w,z) in enumerate([(-1,.037,1.119),(-.77,.038,1.052),(-.46,.034,1.072),(-.17,.036,1.115),(.1,.040,1.041),(.39,.037,1.092),(.69,.040,1.051),(1,.037,1.105)]):
 a=sample(2.45*u+(.30 if u>0 else -.30),1.18,.007)
 d=.018*math.sin(i*2)
 b=(u*.076,.076+.011*math.cos(i),1.529)
 c=(u*.090+d,.120+.009*i/7,1.347)
 e=(u*.130-d,.094+.026*math.sin(i),1.211+.02*abs(u))
 f=(u*.171+.030*math.cos(i),.128+.022*math.sin(i*.91),z)
 broad(f'R98 · long silk panel {i+1}',[(*a,w*.29,.0013,0),(*b,w,.0031,13*u),(*c,w*.97,.0038,17*u),(*e,w*.79,.0028,25*u),(*f,.00015,.00007,31*u)],lambda t,p:(p.x*5,1,.15),i%3,'back_outer')
for h in (-1,1):
 for i in range(3):
  a=sample(h*(1.02+.21*i),1.01,.004+.001*i)
  broad(f'R98 · cheek sweep {h}/{i}',[(*a,.010,.0017,0),(h*(.083+.007*i),-.014+.013*i,1.510,.015-.002*i,.0027,14),(h*(.079+.015*i),-.024+.016*i,1.421,.014-.002*i,.0026,-9),(h*(.081+.017*i),.016+.008*i,1.352-.017*i,.00012,.00006,22)],(h*.72,-.67,.12),0 if i!=1 else 1,'side')
for j,(dy,w) in enumerate([(-.012,.019),(.004,.021),(.021,.015)]):
 broad(f'R98 · silk pony {j}',[(.078,.052+dy,1.569,.0023,.0011,0),(.112,.058+dy,1.583,w*.65,.0028,14),(.144,.068+dy,1.539,w,.0035,19),(.143,.059+dy,1.455,w*.95,.0031,22),(.173,.035+dy,1.382,w*.79,.0027,28),(.185,.062+dy,1.319,w*.51,.0021,29),(.160+.011*j,.046+dy,1.287+.015*j,.00015,.00009,31)],(.81,-.55,.30),j,'pony')
broad('R98 · rooted ahoge',[(-.024,.014,1.623,.0038,.0012,0),(-.037,.018,1.646,.0045,.0015,12),(-.034,.012,1.667,.0043,.0013,23),(-.019,.004,1.681,.0023,.0011,31),(.002,.008,1.681,.00018,.0001,42)],(0,-1,.27),1,'ahoge')
assert len(C.objects)==20
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'r98_hair_study.blend'),compress=True)
