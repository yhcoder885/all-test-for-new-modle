"""Bridge the shoulder seams and ankle cuffs across the authorized posed range."""
import bpy,math
from pathlib import Path
from mathutils import Vector as V
S=bpy.context.scene;R=next(o for o in S.objects if o.type=='ARMATURE')
def add(n,ring,mat,bind):
 N=56;vs=[];fs=[];gs={}
 for f in ring:
  for i in range(N):vs.append(f(i*math.tau/N))
 for j in range(len(ring)-1):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 for j,v in enumerate(vs):
  for n,w in bind(v):
   if w<1e-6:continue
   if n not in gs:gs[n]=o.vertex_groups.new(name=n)
   gs[n].add([j],w,'REPLACE')
 m=o.modifiers.new('V5 fitted secondary seam weight','ARMATURE');m.object=R;m.use_deform_preserve_volume=True
def ss(v):v=min(1,max(0,v));return v*v*(3-2*v)
for side in ('L','R'):
 upper=f'J_Bip_{side}_UpperArm';a=R.data.bones[upper].head_local;sg=1 if a.x>=0 else -1
 rr=[]
 for t,ry,rz in [(-.062,.027,.025),(-.027,.038,.029),(.015,.041,.035),(.036,.038,.034),(.066,.034,.031),(.094,.029,.029)]:
  rr.append(lambda z,t=t,ry=ry,rz=rz:(a.x+sg*t,a.y+.006+ry*math.cos(z),a.z-.003+rz*math.sin(z)))
 def arm(p):
  d=ss((abs(p[0])-abs(a.x)+.043)/.064)
  return [('J_Bip_C_UpperChest' if 'J_Bip_C_UpperChest' in R.data.bones else 'J_Bip_C_Chest',1-d),(upper,d)]
 add('V5 closed shoulder gusset '+side,rr,bpy.data.materials['Step 2A academy twilight'],arm)
 foot=f'J_Bip_{side}_Foot';leg=f'J_Bip_{side}_LowerLeg';p=R.data.bones[foot].head_local
 rr=[]
 for z,rx,ry,y in [(.008,.032,.048,.018),(.022,.030,.041,.007),(.037,.028,.036,-.010),(.055,.0265,.032,-.022),(.076,.029,.035,-.024),(.093,.030,.038,-.026)]:
  rr.append(lambda t,z=z,rx=rx,ry=ry,y=y:(p.x+rx*math.sin(t),y+ry*math.cos(t),z))
 def bb(v):
  j=ss((v[2]-.031)/.058)
  return [(foot,1-j),(leg,j)]
 add('V5 charcoal ankle-sock seam '+side,rr,bpy.data.materials['Step 2A midnight stocking'],bb)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'v5-final-fit.blend'),compress=True)
