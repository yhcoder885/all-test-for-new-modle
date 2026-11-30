"""Native V5 hero pose, in poster coordinates where positive Y is posterior."""
import math,json,sys
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pose_lib import qxyz,assign,turn_world,chain,sample_chain,solve_chain,studio,camera
s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');f=s.objects['Face'];P=r.pose.bones
for b in P:
 if not any(w in b.name for w in ("Thumb","Index","Middle","Ring","Little")):b.matrix_basis.identity()
bpy.context.view_layer.update()
legs={side:sample_chain(P,side,True) for side in ('L','R')}
arms={side:sample_chain(P,side,False) for side in ('L','R')}
# In the imported Alice scene +world Y faces the camera; poster +Y means rear.
def from_poster(p):return Vector((p[0],-p[1],p[2]))
h=P['J_Bip_C_Hips'];shift=Vector((.018,-.003,-.025))
assign(h,qxyz(y=-2.6,z=-6.1)@h.matrix.to_quaternion(),h.head+shift);bpy.context.view_layer.update()
dist={}
for side in ('L','R'):
 b=chain(P,side,True);a=legs[side][2].translation
 sg=-1 if side=='L' else 1
 step=Vector((.004 if side=='R' else .026,-.027 if side=='R' else .077,.001 if side=='R' else .006))
 tip=qxyz(x=4.8 if side=='R' else 0,z=sg*6.2)
 dist[side]=solve_chain(b,legs[side],a+step,from_poster((sg*.04,-1.,.025)),tip=tip)
for n,v in [('Spine',(-1,1.1,-1.0)),('Chest',(.6,1.4,.8)),('UpperChest',(.6,2.0,.9)),('Neck',(.2,.7,1.0)),('Head',(-.4,4.8,-1.6))]:
 b=P.get('J_Bip_C_'+n)
 if b:turn_world(b,*v)
qa={}
for side in ('L','R'):
 b=chain(P,side,False);sg=-1 if side=='L' else 1
 goal=Vector((sg*(.246 if side=='L' else .233),.049 if side=='L' else .067,.877 if side=='L' else .883))
 pole=Vector((sg*.31,1.0,-.07))
 assert pole.y>.50
 miss=solve_chain(b,arms[side],goal,from_poster(pole))
 turn_world(b[2],3.5,sg*5.5,sg*7.5)
 v0=b[0].head.copy();v1=b[1].head.copy();v2=b[2].head.copy();d=v2-v0;m=(v1-v0).dot(d)/d.length_squared
 posterior=-(v1-(v0+d*m)).y
 assert posterior>.006
 qa[side]={'posterior_elbow_of_chord_m':posterior,'target_error_m':miss}
for k in f.data.shape_keys.key_blocks:k.value={'MTH_Fun':.49,'MTH_Up':.28,'EYE_Fun':.18,'BRW_Fun':.12}.get(k.name.split('Fcl_')[-1],0)
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.parent.mkdir(exist_ok=True,parents=True)
studio(s)
camera(s,6.0,3.6,(0,.00,.805),1.818)
s.cycles.transparent_max_bounces=54;s.cycles.adaptive_threshold=.035
s.render.resolution_x=int(args[1]);s.render.resolution_y=int(args[2]);s.cycles.samples=int(args[3])
s.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)
Path('hero-v5-audit.json').write_text(json.dumps({'arms':qa,'legs_end_effector_m':dist},indent=2))
print('V5 POSTER POSTERIOR ELBOWS',qa,flush=True)
