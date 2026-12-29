"""Continuous quad cage for Pearl. Clean rings across shoulders, crotch, palm
and digit webs. Axes here are anatomical local frames, not projection axes."""
import bmesh
group('05   Foundation  /  continuous cage')
def bone(name,p,q,parent=None,roll=None,connect=False,deform=True):
 assert name not in bones,name
 assert (V(p)-V(q)).length>.01,name
 bones[name]=(V(p),V(q),parent,roll,connect,deform)
 return name
bones={}
bone('Master',(0,0,0),(0,0,62),deform=False)
bone('Center',(0,0,216),(0,0,251),'Master',deform=False)
bone('Pelvis',(0,0,226),(0,-3,279),'Center')
bone('Spine',(0,-3,279),(0,-7,329),'Pelvis',connect=True)
bone('Chest',(0,-7,329),(0,-10,380),'Spine',connect=True)
bone('Neck',(0,-10,380),(0,-13,410),'Chest',connect=True)
bone('Head',(0,-13,410),(0,-13,590),'Neck',connect=True)
bone('Face',(0,-138,430),(0,-138,470),'Head',deform=False)
torso_weight=vertical([(261,'Pelvis'),(294,'Spine'),(307,'Spine'),(345,'Chest'),(378,'Chest'),(395,'Neck'),(401,'Neck'),(422,'Head')])
# Circumferences are described independently at the front and back meridians.
# The four middle columns on each side become an open shoulder socket.
torso_profile=[
 (430,16,-29,7),(421,18,-30,9),(408,17,-29,9),(396,17.5,-29,9),(391,20,-30,11),
 (388,29,-32,13),(385,40,-34,15),(380,47,-37,18),(373,50,-39,21),(365,50,-42,23),
 (357,48,-44,24),(349,46,-46,25),(341,44,-46,26),(334,45,-45,26),(328,44,-44,26),
 (318,41,-42,25),(307,40,-42,26),(296,40,-43,28),(287,42,-43,31),(280,46,-44,33),
 (267,53,-46,38),(255,58,-47,42),(242,62,-47,45),(231,64,-46,45.5),(220,64,-43,44.8)]
def trunk(t,z):
 r,fr,bk=lerp(z,torso_profile[::-1])
 side=abs(sin(t))
 waist=exp(-((z-298)/38)**2)
 x=r*bevel(sin(t),.92+.08*waist)
 y=(fr+bk)*.5-(bk-fr)*.5*bevel(cos(t),.89+.1*waist)
 # Shoulder curvature and scapular relief.
 y-=S(cos(t))*1.8*exp(-((z-341)/19)**2)*sin(2*t)**2
 y+=S(-cos(t))*2.1*exp(-((z-355)/28)**2)*sin(2*t)**2
 if z<258:
  z-=S((258-z)/38)*8.7*abs(cos(t))**6
 if z>356:z-=S((z-356)/27)*S((400-z)/9)*1.3*side
 return V((x,y,z))
def boneweight(a,b,u):return between(u,0,1,a,b)
def mixweights(x,y,t):
 if isinstance(x,str):x={x:1.}
 if isinstance(y,str):y={y:1.}
 return {k:(1-t)*x.get(k,0)+t*y.get(k,0) for k in x.keys()|y.keys() if (1-t)*x.get(k,0)+t*y.get(k,0)>1e-5}
def trunkweight(p):
 if p.z>367 and abs(p.x)>22:
  return mixweights(torso_weight(p),'Collar'+('.L' if p.x>0 else '.R'),S((abs(p.x)-22)/24)*S((p.z-367)/12)*.68)
 return torso_weight(p)
# Guides shared by the skin, sleeves and rubber cuff facings. The tilt (degrees)
# inclines the cross section from vertical at the deltoid to horizontal at wrist.
arm_profile=[
 (53,-9,365,20.0,20,72),(59,-9,362,20.5,20.4,61),
 (65,-8.6,356,20.4,20,50),(71,-7.5,347,19,18.4,41),
 (76,-6.5,338,17.4,17.5,36),(81,-6,330,16.6,16.3,35),
 (85,-6,323,16.0,15.6,32),(87,-6,319,15.8,15.5,31),
 (89,-6,315,15.6,15.7,30),(91,-7.2,311,15.5,16.1,30),
 (93,-8.6,307,16.1,16.3,30),(96,-10.3,302,16.4,16.8,29),
 (100,-12.1,295,16.3,16.4,28),(105,-14.4,286,15.8,15.4,28),
 (111,-17,274,14.6,14.3,26.5),(116,-19,264,12.9,13.2,25),
 (120,-21,255,12.15,12.2,23),(122,-22.5,250,11.61,11.96,21),
 (123,-23.3,247,11.45,11.66,20),(124,-24,244,11.35,11.67,18)]
armway=spline(arm_profile,4)
def armsection(s,z):
 x,y,_,r,d,a=lerp(z,[(p[2],*p) for p in armway[::-1]])
 a=radians(a)
 U=V((s*cos(a),0,sin(a)))
 T=V((s*sin(a),-.25*S((329-z)/49),-cos(a))).normalized()
 B=U.cross(T)*s
 return V((x*s,y,z)),U,B,T,r,d
def armpoint(s,z,angle,extra=0):
 C,U,B,T,r,d=armsection(s,z)
 return C+U*(sin(angle)*(r+extra))-B*(cos(angle)*(d+extra))
def armweights(side,z):
 return chain(z,[(236,'Hand'+side),(258,'Forearm'+side),(297,'Forearm'+side),(333,'Upper arm'+side),(356,'Upper arm'+side),(370,'Collar'+side)])
leg_profile=[
 (208,34,-1,30,38),(198,34.5,-1.9,30.8,35),(184,35.5,-3,30.8,33),(168,36.8,-4.3,29.6,29.5),
 (158,37.3,-5,28,27.4),(150,38,-6.2,26,26),(144,38.6,-7.3,25.3,25.5),
 (139,39,-8,25.1,25.6),(134,39,-8.1,24.9,25.1),(129,39.1,-7.8,24.6,24.3),
 (123,39.4,-6.6,24.7,24),(115,39.6,-5,25,24.8),(106,40,-3.5,24.9,25.4),
 (97,40,-2,24,24.3),(86,40,-1.1,22.2,22.3),(76,40,-.8,20,20.8),(68,40,-.9,18.3,19.6),
 (63,40,-1,17.7,19.3),(58,40,-1.1,17.8,19.7),(53,40,-2,18.3,20.1)]
legway=spline(leg_profile,5)
def legpoint(s,z,t,offset=0):
 x,y,r,d=lerp(z,legway[::-1])
 if z>169:y+=S((z-169)/39)*4.7;d+=S((z-169)/39)*2.6
 knee=exp(-((z-140)/10)**2)
 ankle=exp(-((z-61)/5.5)**2)
 return V(((x+sin(t)*(r+offset+ankle*1.67*sin(t)**4))*s,y-cos(t)*(d+offset)-2.03*knee*S(cos(t))**4+1.4*S(-cos(t))*exp(-((z-105)/20)**2),z))
def legweights(side,z):
 return chain(z,[(52,'Foot'+side),(79,'Shin'+side),(118,'Shin'+side),(161,'Thigh'+side),(206,'Thigh'+side),(242,'Pelvis')])
class Cage:
 def __init__(self):
  self.points=[];self.faces=[];self.weights=[];self.sections=[]
 def vert(self,p,w,section='torso'):
  i=len(self.points);self.points.append(V(p));self.weights.append(w);self.sections.append(section)
  return i
 def ring(self,rows,bind,section='torso',previous=None):
  q=[self.vert(p,bind(p) if callable(bind) else bind,section) for p in rows]
  if previous is not None:self.zip(previous,q)
  return q
 def zip(self,last,q,skip=()):
  assert len(last)==len(q)
  for i in range(len(last)):
   if i not in skip:
    k=(i+1)%len(q)
    self.faces.append((last[i],last[k],q[k],q[i]))
 def cap(self,q,w=None,label='torso',uplift=(0,0,0)):
  # Fill a square lattice with positions interpolated from all four sides.
  L=len(q)//4;ids={}
  assert L*4==len(q)
  for i in range(L):
   ids[i,0]=q[i];ids[L,i]=q[L+i];ids[L-i,L]=q[2*L+i];ids[0,L-i]=q[3*L+i]
  def loc(i,j):return self.points[ids[i,j]]
  for i in range(1,L):
   for j in range(1,L):
    a,b=i/L,j/L
    p=loc(0,j).lerp(loc(L,j),a)+loc(i,0).lerp(loc(i,L),b)-loc(0,0).lerp(loc(L,0),a).lerp(loc(0,L).lerp(loc(L,L),a),b)
    ids[i,j]=self.vert(p+V(uplift)*(16*a*b*(1-a)*(1-b)),w or self.weights[q[0]],label)
  for i in range(L):
   for j in range(L):
    self.faces.append((ids[i,j],ids[i+1,j],ids[i+1,j+1],ids[i,j+1]))
 def finish(self):
  used=sorted(set(j for f in self.faces for j in f))
  mapping={i:k for k,i in enumerate(used)}
  self.points=[self.points[j] for j in used];self.weights=[self.weights[j] for j in used];self.sections=[self.sections[j] for j in used]
  self.faces=[[mapping[i] for i in f] for f in self.faces]
  # Orient one connected component, then paint from the reconciled normals.
  ob=mesh('Foundation • articulated quad cage',self.points,self.faces,'ffdfd4',self.weights,w=1.54,ink=1)
  m=ob.data;b=bmesh.new();b.from_mesh(m)
  bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
  assert all(e.is_manifold and e.is_contiguous for e in b.edges)
  assert all(len(f.verts)==4 for f in b.faces)
  assert len(b.verts)-len(b.edges)+len(b.faces)==2
  assert b.calc_volume(signed=True)>0
  b.to_mesh(m);b.free();m.update()
  p=vecs(m);n=normals(m)
  x,y,z=p.T
  h=sm((n[:,1]+.3)/1.2)*.78+.46*sm((-n[:,2]+.06)/.48)+.47*sm((n[:,1]+.3)/.39)
  c=np.array([255.,244.,236.])-np.outer(h,[3.4,19.5,18.5])
  # A matte sleeveless unitard colour is built into the torso in addition to
  # the fitted dress and pantalets. This makes edit-mode posing legible.
  leotard=np.array([bool(l=='torso' and q[2]<376 or l.startswith('leg') and q[2]>179) for l,q in zip(self.sections,p)],bool)
  c[leotard]=ivory(p,n,None)[leotard]
  # Rosy knuckles and small nail beds remain fixed on the dorsal side.
  for i,part in enumerate(self.sections):
   label=part[:-2];side=part[-2:]
   if label not in ('Index','Middle','Ring','Little','Thumb','hand'):continue
   C,U,B,T,_=hands[side]
   N=V(n[i]);warm=S(-N.dot(U))*.58
   c[i]-=np.array([0,8,7])*warm
   if label=='hand':continue
   a0,b0=bones[label+(' 2' if label=='Thumb' else ' 3')+side][:2]
   ray=(b0-a0).normalized();f=(V(p[i])-a0).dot(ray)/(b0-a0).length
   dorsal=(U-U.dot(ray)*ray).normalized()
   if .06<f<1 and N.dot(dorsal)>.34:
    c[i]=rgb('ffe0dd') if N.dot(dorsal)<.84 else rgb('fff3f0')
  tint(ob,c)
  panel_ids={s:i for i,s in enumerate(sorted(set(self.sections)))}
  attr(m,'Panel',np.array([panel_ids[q] for q in self.sections]))
  for face in m.polygons:face.use_smooth=True
  ob['Design']='Single connected all-quad skin, 5 digits on each extremity. Darker side is palm. Support loops at hinge lines.'
  log('body cage',len(p),len(m.polygons))
  # UV split lines follow the inside of limbs. Preserve continuous strips
  # across visible palms, tops of feet, collarbone and forearms.
  self.unwrap(ob)
  return ob
 def unwrap(self,ob):
  m=ob.data
  bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
  names={}
  for f in bm.faces:
   names[f.index]=self.sections[max(v.index for v in f.verts)]
  for e in bm.edges:
   f,g=e.link_faces
   a,b=names[f.index],names[g.index]
   A,B=[v.co for v in e.verts]
   if a!=b:e.seam=True;continue
   if a=='torso':
    e.seam=(abs(A.x)<.01 and abs(B.x)<.01 and min(A.y,B.y)>0) or (abs(A.z-430)<.01 and abs(B.z-430)<.01)
  # Use one longitude of each ring from socket to wrist or ankle.
  by_sec={}
  for v in bm.verts:by_sec.setdefault(self.sections[v.index],[]).append(v.index)
  for name,ids in by_sec.items():
   if name=='torso':continue
   first=min(ids);kind=name[:-2]
   if kind in ('leg','arm'):
    step=24 if kind=='leg' else 20;mer=20 if kind=='leg' else 15
    for i in range(first+mer,max(ids)-step+1,step):
     edge=bm.edges.get((bm.verts[i],bm.verts[i+step]))
     if edge:edge.seam=True
   else:
    # Split the distal surfaces along their narrow edges by sign of the
    # smooth local normal. Unwrap additionally cuts any closed islands.
    u=V((0,0,1)) if kind in ('foot','toe') else hands[name[-2:]][1]
    for i in ids:
     for edge in bm.verts[i].link_edges:
      f,g=edge.link_faces
      if f.normal.dot(u)*g.normal.dot(u)<=0:edge.seam=True
  bm.to_mesh(m);bm.free()
  bpy.context.view_layer.objects.active=ob;ob.select_set(True)
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
  bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002)
  bpy.ops.object.mode_set(mode='OBJECT')
  ob.select_set(False)
cage=Cage()
core=[]
for j,(z,*_) in enumerate(torso_profile):
 q=cage.ring([trunk(i*pi/16,z) for i in range(32)],trunkweight)
 if j:
  skip=[]
  
  # shoulder hole uses four columns and six bands, twenty boundary vertices
  if 6<j<=12:skip=[6,7,8,9,22,23,24,25]
  cage.zip(core[-1],q,skip)
 core.append(q)
cage.cap(core[0],'Head',uplift=(0,0,1.5))
# A median bridge connects front to back. Outer edges are shared by the thighs.
bridge=[core[-1][0]]
for y,z in [(-29,207),(-20,203),(-11,201),(0,200),(11,201),(21,202),(31,205)]:
 bridge.append(cage.vert((0,y,z),'Pelvis'))
bridge.append(core[-1][16])
def as_point(p,s):return V((p[0]*s,p[1],p[2]))
def digit(label,side,base_w,root,nail,W,H,T,length,radius,spread,section,curve=.48,split=.48,isToe=False,thumb=False):
 # W points to ulnar side, H to dorsum. Ray base starts in the web,
 # nail is not simulated by a sticker. Gently flatten its dorsal ridge.
 U=V(W).normalized();H=V(H).normalized();T=V(T).normalized()
 def path(a):
  return V(nail)+(T*a+U*spread*(a-.18*a*a)-H*(curve*.55*a*a))*length
 def tangent(a):
  return (T+U*spread*(1-.36*a)-H*(1.1*curve*a)).normalized()
 first=label+' 1'+side;second=label+' 2'+side;third=label+' 3'+side
 bone(first,path(0),path(split),base_w,U)
 if isToe or thumb:bone(second,path(split),path(1),first,U,True)
 else:
  bone(second,path(split),path(.753),first,U,True)
  bone(third,path(.753),path(1),second,U,True)
 def w(a):
  if a<.18:return between(a,0,.18,base_w,first)
  if a<.63 or isToe or thumb:return between(a,split-.12,split+.13,first,second)
  return between(a,.65,.85,second,third)
 last=root
 for a,b in [(.138,1.08),(.28,1.075),(split-.077,1.02),(split,.999),(split+.078,.966),(.668,.945),(.748,.913),(.81,.906),(.893,.855),(.958,.639),(.986,.39)]:
  c=path(a);D0=tangent(a)
  u=(U-U.dot(D0)*D0).normalized();h=(H-H.dot(D0)*D0-H.dot(u)*u).normalized()
  row=[]
  for k in range(8):
   t=k*pi/4
   # adaptive elliptical transition into the web and rounded terminal support
   x=-cos(t)*b*radius
   y=sin(t)*b*radius*(1.085+.28*S((.65-a)/.6)+(.04 if isToe else 0))
   y-=S(sin(t))*.10*radius*S((a-.68)/.16)
   y+=.048*radius*exp(-((a-split)/.045)**2)
   row.append(c+u*x+h*y)
  last=cage.ring(row,w(a),section,last)
 cage.cap(last,w(1),section,tangent(1)*(.018*length))
def digits(q,N,sec,side,bind):
 # Cross sections of the hand and foot repeat with 2 dorsal and 2 palmar
 # segments per ray. Each separating wall consists of two shared edges.
 m=len(q);web=[q[0]]
 for j in range(1,N):
  a,b=q[2*j+1],q[m-2*j-1]
  web.append(cage.vert((cage.points[a]+cage.points[b])*.5,bind,sec))
 web.append(q[2*N+2])
 for j in range(N):
  k=2*j
  yield [web[j],q[k+1],q[k+2],q[k+3],web[j+1],q[m-k-3],q[m-k-2],q[m-k-1]]
def palmrow(C,U,B,T,R,D,N=4,bow=1.2,web=0):
 row=[C-B*R*1.03]
 for i in range(2*N+1):
  u=i/N-1
  row.append(C+B*(R*u)+U*(D*(1-.48*u*u)-bow*u*u)+T*((.98-u*u)*web))
 row.append(C+B*(R*1.04))
 for i in reversed(range(2*N+1)):
  u=i/N-1
  row.append(C+B*(R*u)-U*(D*(1-.48*u*u)+bow*u*u)+T*((.98-u*u)*web))
 return row
hands={};digits_data={};feet={}
def forelimb(s,a):
 collar=bone('Collar'+a,(10*s,-9,378),(48*s,-9,368),'Chest')
 upper=bone('Upper arm'+a,(48*s,-9,368),(89*s,-6,315),collar,(0,-1,0),True)
 fore=bone('Forearm'+a,(89*s,-6,315),(123*s,-23.3,247),upper,(0,-1,0),True)
 sec='arm'+a
 # Boundary path from the anterior edge over the top to the axilla.
 path=[(9,6),(8,6),(7,6),(6,6),(6,7),(6,8),(6,9),(6,10),(7,10),(8,10),(9,10),(10,10),(11,10),(12,10),(12,9),(12,8),(12,7),(12,6),(11,6),(10,6)]
 prev=[core[j][s*i%32] for j,i in path]
 for j,(_,_,z,r,d,alpha) in enumerate(arm_profile):
  ring=[armpoint(s,z,i*pi/10) for i in range(20)]
  for k,p in enumerate(ring):
   sine=sin(pi*k/10)
   if j<3:
    p.z-=S(-sine)*3.2*(1-j/3)
    p.x+=s*S(-sine)*1.27*(1-j/3)
   p.y+=S(-cos(pi*k/10))*1.22*exp(-((z-315)/6.8)**2)
   p.y+=S(cos(pi*k/10))*.9*exp(-((z-314)/4.3)**2)
  weights0=armweights(a,z)
  prev=cage.ring(ring,weights0,sec,prev)
 C=V((123*s,-23.3,247));T=V((.237*s,-.217,-.965)).normalized()
 U=V((.942*s,-.18,.37));U=(U-T*U.dot(T)).normalized()
 B=U.cross(T)*s
 name=bone('Hand'+a,C,C+T*23,fore,B,True)
 hands[a]=(C,U,B,T,name)
 sec='hand'+a
 rows=[]
 for j,(t,r,d,f) in enumerate([(6.2,13.12,10.3,.1),(9.4,14.9,10.1,.4),(13.9,16.3,9.95,.78),(18.1,16.6,9.25,1.),(21,16.7,7.85,1.4),(23.5,16.65,6.6,1.62),(25.4,16.5,5.22,1.95)]):
  row=palmrow(C+T*t-U*(.0042*t*t),U,B,T,r,d,bow=f,web=3*S((t-17)/8))
  rr=cage.ring(row,armweights(a,C.z-t),sec)
  cage.zip(prev,rr,[0,19] if 1<j<=3 else [])
  prev=rr;rows.append(rr)
 w=name
 for j,q in enumerate(digits(prev,4,sec,a,w)):
  dname=['Index','Middle','Ring','Little'][j]
  p=C+T*(25.4+3*(1-((j-1.5)/2)**2))+B*((j-1.5)*8.25)-U*(2.65+1.86*((j-1.5)/2)**2)
  digit(dname,a,w,q,p,B,U,T,[19.7,22.3,20.4,15.4][j],[3.78,3.89,3.73,3.36][j],[-.088,-.013,.05,.134][j],dname+a,curve=.48+j*.09)
 # Thumb socket runs across the thenar eminence. Outer face is dorsal.
 q=[rows[1][0],rows[1][1],rows[2][1],rows[3][1],rows[3][0],rows[3][19],rows[2][19],rows[1][19]]
 center=C+T*13.15-B*18.69-U*.73
 tp=(T*.366-B*.926-U*.14).normalized()
 tw=T-T.dot(tp)*tp
 tu=U-tp.dot(U)*tp-tw.normalized()*tw.normalized().dot(U)
 first_thumb=len(cage.points)
 digit('Thumb',a,w,q,center,tw.normalized(),tu.normalized(),tp,17.6,4.56,.36,'Thumb'+a,curve=.76,split=.49,thumb=True)
 # Average the branch transition; the inside of a curled thumb is a saddle.
 cset=set(q+list(range(first_thumb,first_thumb+8)))
 for k in range(3):
  nbr={idx:[] for idx in cset}
  for fa in cage.faces:
   for i,v in enumerate(fa):
    if v in cset:nbr[v].extend([cage.points[fa[i-1]],cage.points[fa[(i+1)%4]]])
  for idx,ps in nbr.items():cage.points[idx]=cage.points[idx].lerp(sum(ps,V())/len(ps),.45)
def hindlimb(s,a):
 thigh=bone('Thigh'+a,(33*s,-1,230),(39*s,-8,139),'Pelvis',(0,-1,0))
 shin=bone('Shin'+a,(39*s,-8,139),(40*s,-1,60),thigh,(0,-1,0),True)
 foot=bone('Foot'+a,(40*s,-1,60),(40*s,-49,27),shin,(s,0,0),True)
 toe=bone('Ball'+a,(40*s,-49,27),(40*s,-77,23),foot,(s,0,0),True)
 sec='leg'+a
 prev=[core[-1][s*i%32] for i in range(17)]+bridge[-2:0:-1]
 for t1 in [.36,.72,1.]:
  ring=[]
  for j in range(24):
   p=cage.points[prev[j]]
   t=(j-2)*pi/12
   z=208-12*S(-sin(t))
   d=legpoint(s,z,t)
   if t1==.36:
    d=p.lerp(d,.36);d.z-=.14
   elif t1==.72:d=p.lerp(d,.56)
   ring.append(d)
  prev=cage.ring(ring,mixweights('Pelvis',thigh,.19+.54*t1),sec,prev)
 for z,*_ in leg_profile[1:]:
  def point(j):
   t=(j-2)*pi/12
   dz=8.95*S(-sin(t))*S((z-170)/28)
   return legpoint(s,z-dz,t)
  prev=cage.ring([point(j) for j in range(24)],legweights(a,z),sec,prev)
 # Unroll so that q[0] lies at the inner edge of the foot.
 prev=prev[-4:]+prev[:-4];sec='foot'+a
 for j,(yf,zf,yb,zb,rx) in enumerate([
   (-22.7,49.7,18.7,47,18.9),(-24.2,46.7,18.88,40.2,19.5),(-26.1,44.5,18.9,33,20.45),
   (-28.5,42.8,17.3,24.3,21.2),(-31.5,41.,13.,17.7,21.7),(-34.7,39.4,5.,13.8,22.),
   (-38.3,38.3,-7.8,12.5,22.7),(-40.2,37.5,-19.7,12.45,23.4),(-41.7,36.9,-31.,12.6,24.),(-42.44,36.1,-39,12.7,24.15)]):
  row=[];yc=(yf+yb)*.5
  for i in range(24):
   t=i*pi/12;c=cos(t);q=sin(t);u=bevel(q,.94-.19*S((j-3)/5))
   y=yc-(yb-yf)*q*.5
   z=(zf+zb)*.5+(zf-zb)*.5*u+2.44*S(c)*S(-q)*S((j-4)/3)
   row.append(V((s*(40-rx*bevel(c,.94-.11*S((j-1)/6))),y,z)))
  prev=cage.ring(row,between(-yc,38,58,foot,toe),sec,prev)
 C=V((40*s,-55,24.5));U=V((0,0,1));B=V((s,0,0));T=V((0,-1,0))
 for t,w,d in [(10.7,24,11.0),(7.5,23.5,9.9),(3,23.1,8.1),(0,22.8,6.38)]:
  row=palmrow(C-T*t,U,B,T,w,d,N=5,bow=1.24,web=1.6)
  # Big toe receives two extra millimetres of the metatarsal span.
  for p in row:
   p.x+=2.32*s*(1-((p.x*s-40)/23)**2)
  prev=cage.ring(row,between(55-t,38,58,foot,toe),sec,prev)
 for j,q in enumerate(digits(prev,5,sec,a,toe)):
  p=V((s*(40+[-17.44,-7.4,2.09,10.9,18.75][j]),-55.45,23-.65*abs(j-2)))
  digit('Toe '+str(j+1),a,toe,q,p,B,U,T,[19.6,18.7,16.8,13.9,11.2][j],[4.91,4.36,4.05,3.76,3.31][j],[.002,.034,.041,.047,.048][j],'toe'+a,curve=.13,isToe=True)
for s,a in pair():
 forelimb(s,a);hindlimb(s,a)
foundation=cage.finish()
def subdiv(ob,l=1):
 mod=ob.modifiers.new('Surface • limit','SUBSURF')
 mod.levels=l;mod.render_levels=l;mod.quality=4
 return mod
subdiv(foundation)
