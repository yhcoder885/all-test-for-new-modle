"""V5 head-only hair rebuild. Face basis, morphs, and original rig stay unmodified."""
import bpy,bmesh,math,struct,hashlib,json,collections
from mathutils import Vector
from pathlib import Path
D=Path.cwd();S=bpy.context.scene;F=S.objects['Face'];R=next(o for o in S.objects if o.type=='ARMATURE');H=S.objects['Hair']
def face_digest():
 h=hashlib.sha256()
 for k in F.data.shape_keys.key_blocks:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
lock=json.load(open(D/'lock.json'))['sha256']; assert face_digest()==lock
V=Vector
def lin(h):
 v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4 for a in v)+(1,)
def emission(n,h,ink=False):
 m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;N.clear();L=m.node_tree.links
 e=N.new('ShaderNodeEmission');e.inputs[0].default_value=lin(h);o=N.new('ShaderNodeOutputMaterial')
 if ink:
  m.use_backface_culling=True;m['v5_hull_rgb']=lin(h)
  a=N.new('ShaderNodeNewGeometry'); tt=N.new('ShaderNodeBsdfTransparent'); mix=N.new('ShaderNodeMixShader')
  L.new(a.outputs['Backfacing'],mix.inputs[0]);L.new(e.outputs[0],mix.inputs[1]);L.new(tt.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],o.inputs[0])
 else:L.new(e.outputs[0],o.inputs[0])
 return m
def skinmesh(n,vs,fs,mat,weight='J_Bip_C_Head'):
 m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update()
 o=bpy.data.objects.new(n,m);S.collection.objects.link(o);m.materials.append(mat)
 for p in m.polygons:p.use_smooth=True
 g=o.vertex_groups.new(name=weight);g.add(list(range(len(vs))),1.,'REPLACE')
 a=o.modifiers.new('Native Alice head binding','ARMATURE');a.object=R
 return o
ink=emission('V5 · cold violet inverted-hull lines','524E76',True)
faceink=emission('V5 · warm jaw-boundary lines','6E4242',True)
caps=[emission('V5 · lavender strand '+n,c) for n,c in [('silk','D9D3E8'),('ice','E5E0F1'),('shadow','C6BDD9')]]
# Rebuild the native hair separately from the locked face. Weld for grouping only.
p=[H.matrix_world@v.co for v in H.data.vertices];mp={};P=list(range(len(p)))
def find(i):
 while P[i]!=i:P[i]=P[P[i]];i=P[i]
 return i
def link(i,k):
 i=find(i);k=find(k)
 if i!=k:P[k]=i
for e in H.data.edges:link(*e.vertices)
for i,v in enumerate(p):
 key=tuple(round(q,5) for q in v)
 if key in mp:link(i,mp[key])
 else:mp[key]=i
group=collections.defaultdict(list)
for i in range(len(p)):group[find(i)].append(i)
removed=set(); right=set(); left=set(); ahoge=set()
for ids in group.values():
 q=[p[i] for i in ids];zmin=min(v.z for v in q);zmax=max(v.z for v in q);ymax=max(v.y for v in q);xavg=sum(v.x for v in q)/len(q)
 tags=collections.Counter(H.vertex_groups[g.group].name for i in ids for g in H.data.vertices[i].groups if g.weight>.42)
 which=next((k for k,v in tags.most_common(4) if k.endswith(('_18','_19'))),None)
 if zmin>1.545 and zmax>1.640:ahoge.update(ids)
 if which and zmin<1.18:
  if xavg>0:removed.update(ids)
  else:left.update(ids)
 elif zmin>1.385 and zmax<1.631 and ymax>.040:
  removed.update(ids)
bm=bmesh.new();bm.from_mesh(H.data)
I=H.matrix_world.inverted()
for b in bm.verts:
 if b.index in ahoge:
  v=p[b.index].copy();v.x*=.80;v.z=1.606+(v.z-1.606)*.78;b.co=I@v
 if b.index in left:
  v=p[b.index].copy();t=max(0,min(1,(1.589-v.z)/.56))
  v.x-=.022*math.sin(t*2*math.pi)*math.sin(math.pi*t);v.y+=.016*math.sin(math.pi*t)
  b.co=I@v
bmesh.ops.delete(bm,geom=[b for b in bm.verts if b.index in removed],context='VERTS');bm.to_mesh(H.data);bm.free()
# A closed, concentric root surface. It is inset from the visible strand ribbon edges.
verts=[];faces=[];A=64;B=17
for j in range(B+1):
 u=.025+1.31*j/B
 for i in range(A):
  a=2*math.pi*i/A
  verts.append((.104*math.sin(u)*math.cos(a),.004+(.060 if math.sin(a)>0 else .083)*math.sin(u)*math.sin(a),1.521+.090*math.cos(u)))
for j in range(B):
 for i in range(A):
  q=j*A+i;k=j*A+(i+1)%A;faces.append((q,k,k+A,q+A))
skinmesh('V5 dovetailed crown underlay',verts,faces,caps[0])
def cat(K,t):
 n=len(K)-1;a=min(n-1,int(t*n));u=t*n-a
 p0,p1,p2,p3=[V(K[min(n,max(0,j))]) for j in (a-1,a,a+1,a+2)]
 return .5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u*u*u)
def ribbon(n,K,w,mat,depth=.0038,tip=.065):
 N=42;M=10;vs=[];outs=[];fs=[]
 for i in range(N+1):
  t=i/N;a=cat(K,t);d=cat(K,min(1,t+.007))-cat(K,max(0,t-.007))
  side=V((-d.z,0,d.x)).normalized()
  broad=(.45+.63*math.sin(math.pi*min(1,t/.93)))*(1-t**3.5)
  width=w*max(tip,broad);th=depth*max(.10,math.sin(math.pi*min(.99,(.13+.86*t))))
  q=V((0,1,0))
  for j in range(M):
   h=2*math.pi*j/M;u=side*math.cos(h)*width+q*math.sin(h)*th;vs.append(a+u)
   outs.append(a+u+(side*math.cos(h)+q*math.sin(h))*.00167)
 for i in range(N):
  for j in range(M):
   a=i*M+j;b=i*M+(j+1)%M;fs.append((a,b,b+M,a+M))
 fs.extend([tuple(range(M-1,-1,-1)),tuple(N*M+j for j in range(M))])
 o=skinmesh(n,vs,[tuple(reversed(f)) for f in fs], mat[0] if isinstance(mat,list) else mat)
 if isinstance(mat,list):
  for c in mat[1:]:o.data.materials.append(c)
  for poly in o.data.polygons:poly.material_index=min(len(mat)-1,int(poly.index/(M*N)*len(mat)))
 skinmesh(n+' / cold contour',outs,fs,ink)
K=[
('01 centre V',[(.004,.014,1.609),(.007,.064,1.574),(-.006,.088,1.523),(-.021,.091,1.445)],.023,1),
('02 inner right sweep',[(.023,.012,1.610),(.037,.057,1.581),(.038,.080,1.529),(.024,.091,1.489)],.019,0),
('03 inner left sweep',[(-.021,.021,1.609),(-.030,.059,1.580),(-.044,.077,1.535),(-.060,.075,1.507)],.020,0),
('04 right temple feather',[(.047,.018,1.602),(.065,.053,1.576),(.081,.065,1.526),(.074,.073,1.477)],.020,2),
('05 left temple feather',[(-.046,.015,1.600),(-.061,.047,1.576),(-.078,.060,1.531),(-.087,.059,1.474)],.022,1),
('06 right cheek leaf',[(.066,.010,1.590),(.089,.035,1.544),(.098,.051,1.474),(.087,.059,1.410),(.067,.069,1.365)],.016,0),
('07 left cheek leaf',[(-.063,.009,1.590),(-.089,.033,1.549),(-.105,.049,1.475),(-.099,.054,1.415),(-.081,.061,1.367)],.018,0),
('08 root return',[(.011,.007,1.612),(-.019,.031,1.602),(-.045,.048,1.580),(-.063,.070,1.551)],.015,1)]
K += [
('09 centre right fine infill',[(.013,.026,1.603),(.021,.065,1.572),(.015,.086,1.537),(.004,.086,1.495)],.010,0),
('10 centre left fine infill',[(-.008,.023,1.606),(-.010,.061,1.574),(-.022,.086,1.530),(-.036,.089,1.490)],.011,2),
('11 right short air',[(.034,.015,1.606),(.046,.053,1.581),(.056,.076,1.540),(.054,.081,1.512)],.012,0),
('12 left inner side sweep',[(-.032,.015,1.603),(-.048,.051,1.578),(-.061,.074,1.542),(-.065,.079,1.497)],.012,0),
('13 right floating tip',[(.067,.018,1.590),(.082,.046,1.566),(.090,.055,1.519),(.088,.061,1.462)],.010,1),
('14 inner long pivot',[(-.031,.040,1.593),(-.036,.063,1.562),(-.041,.078,1.525),(-.047,.086,1.490)],.010,1)]
for n,k,d,m in K:ribbon('V5 Fringe '+n,k,d,caps[m])
# Silver broken sheen follows the strand orientation. Low mass avoids white wax plates.
shine=emission('V5 · silver angel glints','F7F3FB')
for j,(name,k,w,m) in enumerate(K[:6]):
 for seg in range(2):
  t=.36+(.026*j)+.04*seg
  a=cat(k,t);d=cat(k,t+.009)-cat(k,t-.009);axis=V((-d.z,0,d.x)).normalized()
  xx=(-.15+.39*seg)*w;ww=w*(.18 if seg else .25); y=a.y+.00425
  start=V((a.x,y,a.z))+axis*xx
  vv=[start-axis*ww+V((0,0,.0008)),start-axis*(ww*.9)+V((0,0,-.0011)),start+axis*ww+V((0,0,-.0008)),start+axis*(ww*.92)+V((0,0,.00145))]
  skinmesh('V5 broken reflection '+str(j)+' '+str(seg),vv,[(0,1,2,3)],shine)
# Short native-like independent curved forelock, not part of the scalp measurement.
# The original Alice ahoge was retained; no duplicate is created.
# Jewellery is true 3D artwork fitted over the left temple and tied pony.
gold=emission('V5 gilt ✧ antique warm gold','CB9C4D');edge=emission('V5 gilt ✧ cool chamfer','855D31');gem=emission('V5 carved sapphire','4A53A9');rim=emission('V5 navy ribbon cloth','283253')
def badge(n,p,points,outer,back=.002,mat2=None):
 v=[(p[0]+x,p[1],p[2]+z) for x,z in points]+[(p[0]+x,p[1]-back,p[2]+z) for x,z in points]
 l=len(points);f=[tuple(range(l)),tuple(range(2*l-1,l-1,-1))]+[(i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l)]
 return skinmesh(n,v,f,outer)
def crescent(p):
 n=37;vs=[];faces=[];out=.016;off=.008;ir=.014
 ix=(out*out-ir*ir+off*off)/(2*off); ay=math.acos(ix/out); ai=math.acos((ix-off)/ir)
 for i in range(n):
  u=i/(n-1);a=ay+(2*math.pi-2*ay)*u;b=ai+(2*math.pi-2*ai)*u
  for x,z in [(out*math.cos(a),out*math.sin(a)),(off+ir*math.cos(b),ir*math.sin(b))]:
   vs.append((p[0]+x,p[1],p[2]+z))
 for i in range(n-1):
  a=i*2;faces.append((a,a+1,a+3,a+2))
 skinmesh('V5 gilt crescent with open inner arc',vs,faces,gold)
crescent((-.107,.043,1.569))
def star(r):
 return [((r if i%2==0 else r*.32)*math.cos(2*math.pi*i/8),(r if i%2==0 else r*.32)*math.sin(2*math.pi*i/8)) for i in range(8)]
badge('V5 geometric star gold bezel',(-.073,.071,1.515),star(.0103),gold,.0021)
badge('V5 geometric sapphire star',(-.073,.0735,1.515),star(.0075),gem,.0011)
for i,z in enumerate((1.512,1.517)):
 badge('V5 star clip pin '+str(i),(-.087,.066,z),[(-.009,-.0008),(.009,-.0008),(.009,.0008),(-.009,.0008)],gold,.001)
badge('V5 left pony bow left pleat',(-.120,.012,1.543),[(0,0),(-.035,.014),(-.031,-.010),(0,-.004)],rim,.003)
badge('V5 left pony bow right pleat',(-.120,.012,1.543),[(0,0),(.020,.013),(.016,-.012),(0,-.004)],rim,.003)
badge('V5 left pony descending ribbon',(-.120,.016,1.543),[(-.006,-.002),(-.028,-.046),(-.022,-.067),(-.013,-.047),(.002,-.012)],rim,.002)
# Curve the real ribbon around the tie, so it does not read as razor-thin black bars in profile.
for ob in S.objects:
 if not ob.name.startswith('V5 left pony'):continue
 for q in ob.data.vertices:
  q.co.y+=.31*(q.co.x+.120)+.005*math.sin((q.co.z-1.486)*31)
# Independent warm shell from the existing head silhouette, not the Face vertex data.
ids=set();pf=[]
for pol in F.data.polygons:
 ma=F.data.materials[pol.material_index].name
 if 'Face_00_SKIN' in ma:
  k=tuple(pol.vertices)
  # Jaw and cheeks only; never shell the eyes or top hairline.
  if all((F.matrix_world@F.data.vertices[i].co).z<1.500 for i in k):pf.append(k);ids.update(k)
d={k:i for i,k in enumerate(sorted(ids))};pv=[]
for k in sorted(ids):
 v=F.data.vertices[k];p=F.matrix_world@v.co
 n=(F.matrix_world.to_3x3()@v.normal).normalized();pv.append(p+n*.00114)
if pf:skinmesh('V5 warm lower face silhouette',pv,[tuple(d[i] for i in reversed(p)) for p in pf],faceink)
exec(compile(Path(__file__).with_name('polish19.py').read_text(encoding='utf-8'),'polish19.py','exec'),globals())
assert face_digest()==lock
F['v5_face_geometry_exact']=True
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'v5-styled.blend'),compress=True)
print('FACE EXACT',face_digest(),'native hair vertices replaced',len(removed),flush=True)
