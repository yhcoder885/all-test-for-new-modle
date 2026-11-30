"""V5 Step 2A: independently cut academy garments over the untouched Alice face/rig."""
import bpy,bmesh,math,struct,hashlib,json
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
D=Path.cwd();S=bpy.context.scene;F=S.objects['Face'];body=S.objects['Body'];R=next(o for o in S.objects if o.type=='ARMATURE');V=Vector
def ss(x):
 a=max(0,min(1,x));return a*a*(3-2*a)
def lock():
 h=hashlib.sha256()
 for k in F.data.shape_keys.key_blocks:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
lock0=json.load(open('lock.json'))['sha256'];assert lock()==lock0 and len(R.data.bones)==186
def col(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in a)+(1,)
def mat(n,h,metal=0.,rough=.51):
 m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();out=N.new('ShaderNodeOutputMaterial')
 if metal:
  a=N.new('ShaderNodeBsdfPrincipled');a.inputs['Base Color'].default_value=col(h);a.inputs['Metallic'].default_value=metal;a.inputs['Roughness'].default_value=rough
  a.inputs['Emission Color'].default_value=col(h);a.inputs['Emission Strength'].default_value=.22
 else:a=N.new('ShaderNodeEmission');a.inputs[0].default_value=col(h)
 L.new(a.outputs[0],out.inputs[0]);return m
navy=mat('Step 2A academy twilight','232B48')
navyl=mat('Step 2A front pass blue','303B62')
navyd=mat('Step 2A shade','18213C')
navysm=mat('Step 2A structural edge','111929')
white=mat('Step 2A ivory Oxford','F5F0E7')
whites=mat('Step 2A ivory fold','D8D3CF')
gold=mat('Step 2A heraldic antique thread','D4AF5A',.47,.42)
goldlight=mat('Step 2A brass star facet','E8C575',.58,.31)
sock=mat('Step 2A midnight stocking','252D49')
sockshade=mat('Step 2A midnight stocking shadow','18213B')
shoe=mat('Step 2A patent upper','303857',.38,.30)
sholed=mat('Step 2A leather lining','232B46')
def bone(n):return R.data.bones[n].head_local.copy()
def torso(p):
 z=p.z
 if z<1.055:
  t=ss((z-.942)/.134);return [('J_Bip_C_Hips',1-t),('J_Bip_C_Spine',t)]
 t=ss((z-1.069)/.198);return [('J_Bip_C_Spine',1-t),('J_Bip_C_UpperChest',t)]
def rigid(n):return lambda p:[(n,1.)]
def mesh(n,vs,fs,mats,weight=torso,indices=None):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o)
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):
  p.use_smooth=True
  if indices is not None:p.material_index=min(len(mats)-1,indices[i])
 groups={}
 for i,p in enumerate(vs):
  for n,v in weight(V(p)):
   if v<=1.e-7:continue
   if n not in R.data.bones:n='J_Bip_C_Chest' if n=='J_Bip_C_UpperChest' else 'J_Bip_C_Hips'
   if n not in groups:groups[n]=o.vertex_groups.new(name=n)
   groups[n].add([i],v,'REPLACE')
 a=o.modifiers.new('Alice native fit weights','ARMATURE');a.object=R;a.use_deform_preserve_volume=True
 return o
def tube(n,points,r,m,w=torso):
 pts=[V(p) for p in points];vs=[];fs=[];N=8
 for i,a in enumerate(pts):
  d=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
  u=d.cross(V((0,0,1)))
  if u.length<1.e-5:u=d.cross(V((0,1,0)))
  u.normalize();v=d.cross(u)
  for j in range(N):z=2*math.pi*j/N;vs.append(a+r*(math.cos(z)*u+math.sin(z)*v))
 for i in range(len(pts)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,b+N,a+N))
 return mesh(n,vs,fs,[m],w)
def band(n,rings,matlist,weights=torso,N=96,idx=None):
 vs=[];fs=[];ids=[]
 for j,fn in enumerate(rings):
  for i in range(N):vs.append(fn(math.tau*i/N))
 for j in range(len(rings)-1):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N));ids.append(0 if idx is None else idx(j,i))
 return mesh(n,vs,fs,matlist,weights,ids)
# Only original garments are removed. Keep the licensed skin and hair-line submeshes.
basev=[body.matrix_world@v.co for v in body.data.vertices]
skin_faces=[tuple(p.vertices) for p in body.data.polygons if 'Body_00_SKIN' in body.data.materials[p.material_index].name]
bvh=BVHTree.FromPolygons(basev,skin_faces,all_triangles=False)
b=bmesh.new();b.from_mesh(body.data)
def obscured(f):
 n=body.data.materials[f.material_index].name
 if 'HairBack_00' in n:return False
 if 'Body_00_SKIN' not in n:return True
 v=f.calc_center_median()
 # Underwear is fully covered by the new shell. Keep all exposed neck, hands and legs.
 return (.698<v.z<1.266 and abs(v.x)<.163) or (.0<v.z<.093 and abs(v.x)>.029)
bmesh.ops.delete(b,geom=[f for f in b.faces if obscured(f)],context='FACES')
b.to_mesh(body.data);b.free();body.data.update()
# Follow the review by moving only hair geometry and ornaments, never a Face vertex.
for o in list(S.objects):
 if o.type!='MESH':continue
 n=o.name
 pony=n.startswith('V5 left S pony lock')
 pin=n.startswith(('V5 faceted sapphire','V5 twin polished clip'))
 tied=n.startswith(('V5 relief-beveled','V5 crescent fitted','V5 satin bow','V5 silk bow'))
 side=n.startswith('V5 bridging side curtain')
 waterfall=n.startswith('V5 waterfall sculpted lock') and 'cold contour' not in n
 if not any((pony,pin,tied,side,waterfall)):continue
 for v in o.data.vertices:
  p=v.co
  if pony:p.y-=.027*(.77+.23*ss((p.z-1.37)/.19))
  if tied:p.y-=.027
  if pin:
   z=1.522
   if 'sapphire' in n:p.x=-.077+(p.x+.077)*1.25;p.z=z+(p.z-z)*1.25
   p.y+=.002
  if side:
   t=ss((1.562-p.z)/.122)*(1-ss((1.400-p.z)/.065));p.y-=.023*t;p.x*=1-.032*t
  if waterfall:
   # Gently accent the real vertical folds, keeping edges and crown stable.
   pass

# Jacket: one continuous panel with a tailored open yoke and an inset ivory front.
profile=[(1.003,.112,.125,.082),(1.024,.111,.126,.085),(1.080,.103,.121,.086),(1.130,.112,.117,.088),(1.181,.126,.126,.089),(1.222,.124,.118,.084),(1.258,.114,.094,.078),(1.280,.107,.072,.070),(1.307,.050,.052,.053)]
vs=[];fs=[];iside=[];N=94
for z,w,yf,yb in profile:
 open_at=.18+.26*ss((z-1.090)/.198)
 for i in range(N+1):
  t=open_at+(math.tau-2*open_at)*i/N
  xx=w*math.sin(t);yy=-.014+(yf if math.cos(t)>=0 else yb)*math.cos(t)
  hem=ss((math.cos(t)-.57)/.38)*.018 if z<1.040 else 0.
  vs.append((xx,yy,z+hem))
for j in range(len(profile)-1):
 for i in range(N):
  a=j*(N+1)+i;fs.append((a,a+1,a+N+2,a+N+1))
  iside.append(1 if i<19 or i>N-19 else (2 if 31<i<65 else 0))
mesh('Step 2A fitted short academy jacket',vs,fs,[navy,navyl,navyd],torso,iside)
for end in (0,N):
 tube('Step 2A antique gilt front seam '+str(end),[vs[j*(N+1)+end] for j in range(len(profile))],.00195,gold)
tube('Step 2A fitted gilt jacket hem',[vs[i] for i in range(N+1)],.0013,gold)
# Shirt is constrained inside lapel gap. A real standing collar is closed in the round.
vv=[];ff=[]
for j,(z,y,w) in enumerate([(1.044,.103,.040),(1.067,.108,.047),(1.124,.116,.052),(1.187,.116,.054),(1.241,.095,.047),(1.276,.066,.034),(1.314,.042,.030),(1.318,.036,.023)]):
 for i in range(9):
  x=(i/4-1)*w;vv.append((x,y-.006*(i/4-1)**2,z))
for j in range(7):
 for i in range(8):
  a=j*9+i;ff.append((a,a+1,a+10,a+9))
mesh('Step 2A inward tucked Oxford blouse',vv,ff,[white])
br=[]
for z,r,c in [(1.286,.044,-.015),(1.301,.042,-.016),(1.316,.037,-.015),(1.318,.036,-.016)]:
 br.append(lambda t,z=z,r=r,c=c:(r*math.sin(t),c+.052*math.cos(t),z))
band('Step 2A white raised neck stand',br,[white,whites],torso,72,lambda j,i:1 if 17<i<54 else 0)
for z,y in ((1.104,.120),(1.126,.123),(1.150,.124),(1.173,.125),(1.195,.123),(1.216,.118)):
 p=[(.0028*math.cos(i*math.tau/24),y,z+.0028*math.sin(i*math.tau/24)) for i in range(25)]
 tube('Step 2A brass Oxford shank button '+str(z),p,.00068,gold)
# The folded lapels preserve one clean open area over each star chest.
for q in (-1,1):
 pts=[(q*.036,.044,1.302),(q*.087,.061,1.273),(q*.067,.093,1.240),(q*.079,.108,1.216),(q*.045,.128,1.159),(q*.035,.131,1.184),(q*.022,.072,1.277)]
 ctr=sum((V(p) for p in pts),V())/len(pts);ctr.y+=.005
 mesh('Step 2A folded high lapel '+str(q),pts+[ctr],[(i,(i+1)%7,7) for i in range(7)],[navyl,navy],torso,[0,0,1,0,0,1,1])
 tube('Step 2A gilt lapel piping '+str(q),pts[:5],.00178,gold)

# Full sleeves in T-rest deliver predictable wrist and elbow fitting after the rest pose.
for side in ('L','R'):
 bn=[f'J_Bip_{side}_{u}' for u in ('UpperArm','LowerArm','Hand')]
 A,E,W=map(bone,bn);sg=1 if A.x>=0 else -1
 def armweights(p,A=A,E=E,W=W,bn=bn):
  t=max(0,min(1,(abs(p.x)-abs(A.x))/(abs(W.x)-abs(A.x))))
  y=ss((t-.38)/.22);return [(bn[0],1-y),(bn[1],y)]
 sr=[]
 for t,ry,rz in [(-.09,.027,.027),(-.04,.038,.034),(.02,.041,.037),(.10,.039,.035),(.21,.034,.031),(.33,.032,.030),(.45,.031,.028),(.56,.030,.027),(.69,.029,.026),(.79,.029,.026),(.91,.026,.023),(.985,.021,.021)]:
  x=A.lerp(W,t);x.z-=.005*(1-ss(t/.23))
  def srfit(a,x=x,ry=ry,rz=rz,t=t,A=A,sg=sg):
   ease=1+.185*ss((t-.54)/.21)*(1-ss((t-.83)/.145))
   p=V((x.x,x.y+ry*ease*math.cos(a),x.z+rz*ease*math.sin(a)))
   if t<.42:
    q=Quaternion((0,1,0),math.radians(sg*72))
    v=A+q@(p-A); xx=abs(v.x)
    mix=ss((v.z-1.194)/.027)*(1-ss((t-.26)/.12))
    if v.z>=1.224 and t<.35:mix=1.
    if xx>.104:
     target=.104+.0224*math.tanh((xx-.104)/.0224)
     v.x=sg*(xx+(target-xx)*mix)
    top=1.317-.42*max(0,abs(v.x)-.034)
    if v.z>top:v.z-=max(0,v.z-top)*mix*.88
    p=A+q.inverted()@(v-A)
   return p
  sr.append(srfit)
 band('Step 2A slim continuous sleeve '+side,sr,[navy,navyl,navyd],armweights,60,lambda j,i:1 if i<15 or i>50 else (2 if 22<i<47 else 0))
 for t in (.938,.976):
  x=A.lerp(W,t)
  p=[(x.x,x.y+.0265*math.cos(math.tau*j/48),x.z+.0230*math.sin(math.tau*j/48)) for j in range(49)]
  tube('Step 2A tapered double-gilt cuff '+side+' '+str(t),p,.0014,gold,armweights)
# Tailored blade pleats in 16 discrete folds, not a flat cylinder.
skirt_table=[(.993,.107,.088,0),(.970,.123,.095,.002),(.924,.149,.110,.005),(.865,.176,.131,.008),(.799,.201,.147,.010),(.738,.226,.160,.012),(.706,.237,.166,.013)]
def skirt(z,x,y,a,t):
 phase=(t/math.tau*16)%1
 blade=(1-abs(phase-.38)/(.38 if phase<.38 else .62))
 fac=1+a*blade/max(.11,x)
 return (x*math.sin(t)*fac,-.008+y*math.cos(t)*fac,z)
band('Step 2A crisp sixteen knife pleats',[lambda t,z=z,x=x,y=y,a=a:skirt(z,x,y,a,t) for z,x,y,a in skirt_table],[navy,navyl,navyd],rigid('J_Bip_C_Hips'),192,
 lambda j,i:(1 if i%12<4 else 2 if i%12>9 else 0))
for z,x,y in [( .714,.235,.165),(.729,.230,.162)]:
 p=[skirt(z,x+.002,y+.002,.012,math.tau*i/192) for i in range(193)]
 tube('Step 2A split-gold skirt rail '+str(z),p,.00128,gold,rigid('J_Bip_C_Hips'))
band('Step 2A softly scalloped ivory underskirt',[
 lambda a:(.224*math.sin(a),-.008+.159*math.cos(a),.729),
 lambda a:((.230+.006*math.cos(24*a))*math.sin(a),-.008+(.165+.006*math.cos(24*a))*math.cos(a),.690+.006*math.cos(24*a))
 ],[white,whites],rigid('J_Bip_C_Hips'),192,lambda j,i:0 if i%8<6 else 1)
band('Step 2A continuous tailored waist facing',
 [lambda a,z=z,x=x,y=y:(x*math.sin(a),-.009+y*math.cos(a),z) for z,x,y in [
 (.965,.120,.106),(.986,.115,.116),(1.011,.110,.121),(1.037,.108,.120),(1.057,.105,.118)]],
 [navy,navyd],torso,96,lambda j,i:0 if i<27 or i>68 else 1)
band('Step 2A internal high waist belt',[lambda a:(.110*math.sin(a),-.009+.086*math.cos(a),.996),lambda a:(.119*math.sin(a),-.009+.090*math.cos(a),.962)],[navysm],rigid('J_Bip_C_Hips'),96)

# Stocking fit uses rays on the untouched native skin rather than hand-fitted tubes.
for side in ('L','R'):
 U,E,A=[bone(f'J_Bip_{side}_{n}') for n in ('UpperLeg','LowerLeg','Foot')]
 sign=1 if A.x>=0 else -1
 own=[f for f in skin_faces if all(basev[j].x*sign>.003 for j in f)]
 legtree=BVHTree.FromPolygons(basev,own,all_triangles=False)
 def c(z,E=E,A=A,U=U):
  a,b=(A,E) if z<E.z else (E,U);q=max(0,min(1,(z-a.z)/(b.z-a.z)));m=a.lerp(b,q);m.z=z;return m
 def leg(p,U=U,E=E,A=A,side=side):
  q=ss((p.z-(E.z-.060))/.133);return [(f'J_Bip_{side}_LowerLeg',1-q),(f'J_Bip_{side}_UpperLeg',q)]
 def sleevepoint(z,a,drop=.0028):
  cc=c(z);out=V((math.sin(a),math.cos(a),0))
  x,*_=legtree.ray_cast(cc+out*.082,-out,.083)
  if x is not None and (x-cc).dot(out)>.013 and sign*x.x>.005:return tuple(x+drop*out)
  rr=.036+.013*ss((z-.18)/.42);return tuple(cc+out*(rr+drop))
 zz=[.068+i*(.605-.068)/34 for i in range(35)]
 band('Step 2A second skin over-knee '+side,[lambda a,z=z:sleevepoint(z,a) for z in zz],[sock,sockshade],leg,64,lambda j,i:1 if 19<i<45 else 0)
 p=[sleevepoint(.606,math.tau*i/80,.0042) for i in range(81)]
 tube('Step 2A narrow gold stocking band '+side,p,.00112,gold,leg)
 center=A.x
 sockFoot=rigid(f'J_Bip_{side}_Foot')
 # Oval last and upper include toe shell, slim Mary Jane strap and undersole.
 base=[(.008,.039,.101,.044),(.019,.041,.106,.043),(.037,.042,.104,.043),(.057,.037,.092,.043),(.077,.029,.066,.021),(.090,.021,.034,-.015)]
 band('Step 2A small patent leather Mary Jane '+side,[lambda a,z=z,x=x,y=y,c0=c0:(center+x*math.sin(a),c0+y*math.cos(a),z) for z,x,y,c0 in base],[shoe,sholed],sockFoot,64,lambda j,i:1 if j==0 else 0)
 pts=[(center+.038*(i/21*2-1),.071,.061+.013*math.sin(math.pi*i/21)) for i in range(22)]
 tube('Step 2A rounded instep clasp '+side,pts,.0045,sholed,sockFoot)
 t=V((center+(.026 if side=='R' else -.026),.076,.074))
 tube('Step 2A fine brass shoe clasp '+side,[t+V((x,0,z)) for x,z in [(-.006,-.004),(-.006,.0045),(.006,.0045),(.006,-.004),(-.006,-.004)]],.00115,gold,sockFoot)
 if side=='R':
  band('Step 2A hugged right garter belt',[lambda a:sleevepoint(.654,a,.00150),lambda a:sleevepoint(.666,a,.00155)],
       [navy,navyl],leg,88,lambda j,i:1 if i<12 or i>74 else 0)
  pts=[];ff=[]
  for j in range(10):
   z=.605+(.660-.605)*j/9
   a=sleevepoint(z,0,.0031)
   pts.extend([(a[0]-.0037,a[1]+.00070,z),(a[0]+.0037,a[1]+.00070,z)])
   if j:ff.append((2*j-2,2*j-1,2*j+1,2*j))
  mesh('Step 2A front garter connects the stocking',pts,ff,[navy],leg)
  q=sleevepoint(.660,0,.0042);w=.0077
  r=[(q[0]+(w if i%2==0 else w*.43)*math.sin(i*math.pi/5),q[1]+.0017,q[2]+(w if i%2==0 else w*.43)*math.cos(i*math.pi/5)) for i in range(10)]
  mesh('Step 2A fitted right gilt five-ray star',r,[tuple(range(10))],[goldlight],leg)
# Full metal chest orrery and voluminous ribbon, with hidden sockets.
P=V((-.064,.128,1.184))
for k in range(3):
 p=[]
 for i in range(65):
  x=math.tau*i/64;u=.0205*math.cos(x);v=(.019 if k==0 else .0092)*math.sin(x);ang=k*math.pi/3
  p.append(P+V((u*math.cos(ang)-v*math.sin(ang),.0019*k,u*math.sin(ang)+v*math.cos(ang))))
 tube('Step 2A solid gilt astronomical brooch orbit '+str(k),p,.00135,gold)
B=V((0,.083,1.279))
for sg in (-1,1):
 rings=[]
 for i in range(27):
  t=i/26;a=B+V((sg*.033*t,.011*math.sin(math.pi*t),.001+math.sin(math.pi*t)*.006))
  r=.002+.013*math.sin(math.pi*t)**.82
  rings.append(lambda x,a=a,r=r:(a.x,a.y+.0042*math.cos(x),a.z+r*math.sin(x)))
 band('Step 2A folded sapphire silk bow loop '+str(sg),rings,[navy,navyl],torso,18,lambda j,i:int(i<5))
 pp=[B+V((sg*.004,.003,0)),B+V((sg*.014,.016,-.028)),B+V((sg*.024,.019,-.053)),B+V((sg*.017,.019,-.049)),B+V((sg*.009,.015,-.054))]
 mesh('Step 2A swallowtail neck ribbon '+str(sg),pp,[(0,1,2,3,4)],[navy])
 tube('Step 2A gold neck ribbon border '+str(sg),pp[2:5],.00128,gold)
 def sstar(center,r,ma):
  pts=[center+V(((r if i%2==0 else r*.40)*math.sin(i*math.pi/4),0,(r if i%2==0 else r*.40)*math.cos(i*math.pi/4))) for i in range(8)]
  mesh('Step 2A paired gold neck stars',pts,[tuple(range(8))],[ma])
sstar(B+V((0,.011,0)),.007,goldlight);sstar(B+V((0,.029,-.036)),.005,gold)
exec(compile(Path(__file__).with_name('refine20_5.py').read_text(encoding='utf-8'),'refine20_5.py','exec'),globals())
assert lock()==lock0
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'v5-step2a.blend'),compress=True)
print('STEP2A head lock exact',lock(),flush=True)
