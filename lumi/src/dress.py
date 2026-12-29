"""Garment block: fitted lining, halter, boned bodice, high collar and closure.
All clothing has two independent surfaces connected along the hems. The first
surface is the side a tailor lays face up. U follows the grain around the body."""
group('06   Dress  /  lining and bodice')
def unit(v):
 return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def swatch(n,l,us=None,vs=None):
 return np.meshgrid(np.arange(n)*2*pi/n if us is None else us,np.linspace(0,1,l) if vs is None else vs)
def weave(name,face,inner,color,bind,lining=None,w=1.2,ink=0,closed=True):
 a=np.asarray(face,dtype=float);L,N,_=a.shape
 if np.isscalar(inner):
  u=(np.roll(a,-1,axis=1)-np.roll(a,1,axis=1)) if closed else np.gradient(a,axis=1)
  v=np.gradient(a,axis=0)
  b=a+unit(np.cross(u,v))*inner
 else:b=np.asarray(inner)
 both=np.concatenate((a,b[::-1]))
 u,v=np.meshgrid(np.arange(N)/(N-int(closed)),np.linspace(0,1,L))
 pattern=np.stack((u,v),axis=-1)
 uv=np.concatenate([pattern,pattern[::-1]])
 f=[]
 if closed:
  for j in range(L*2):f+=strip(j*N,(j+1)%(L*2)*N,N)
 else:
  for j in range(L*2):f+=strip(j*N,(j+1)%(L*2)*N,N,False)
  for i in (0,N-1):
   for j in range(L-1):
    t=j*N+i;q=(2*L-j-1)*N+i
    f.append((t,t+N,q-N,q) if i==0 else (t,q,q-N,t+N))
 if isinstance(bind,list) and len(bind)==L*N:
  bind=bind+[bind[(L-1-j)*N+i] for j in range(L) for i in range(N)]
 def paint(p,n,uv):
  def resolve(c):
   if isinstance(c,str):return np.broadcast_to(rgb(c),p.shape)
   if callable(c):return c(p,n,uv)
   arr=np.asarray(c).reshape(L,N,3);return np.concatenate([arr,arr[::-1]]).reshape(-1,3)
  C=resolve(color)
  if lining is not None:C=np.vstack((C[:L*N],resolve(lining)[L*N:]))
  return C
 ob=mesh(name,both,f,paint,bind,uv,w=w,ink=ink)
 m=ob.data;tex=m.uv_layers.active;vals=np.empty((len(m.loops),2),'f');tex.data.foreach_get('uv',vals.ravel())
 ids=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ids)
 if closed:vals[(ids%N==0)&(np.arange(len(ids))//4%N==N-1),0]=1
 # Front and reverse sides in distinct UV tiles. A small allowance is left
 # between them to bake a texture without bleeding across the seam.
 loops=ids//N;end=loops>=L
 vals[:,1]*=.479;vals[:,1]+=.01;vals[end,1]+=.503
 tex.data.foreach_set('uv',vals.ravel())
 attr(m,'Weave',np.column_stack((uv.reshape(-1,2),np.repeat((np.arange(2*L)>=L).astype(float),N))),'FLOAT_VECTOR')
 ob['cut rows']=L;ob['cut columns']=N
 return ob
def silk(shadow,bias=(.82,1,.28),paper=(255,252,255)):
 return np.clip(np.array(paper)-np.asarray(shadow)[...,None]*np.array(bias),0,255)
def radial(P,pivot=(0,-7),shrink=1):
 D=P.copy();D[...,:2]-=pivot;D[...,2]=0
 return P-unit(D)*shrink
def down(name,rings,bind,paint=ivory,n=72,ink=0,w=1.,depth=.86):
 x,v=swatch(n,len(rings));h,a,b,y=np.array(rings).T
 P=np.stack((np.sin(x)*a[:,None],y[:,None]-b[:,None]*np.cos(x),np.broadcast_to(h[:,None],x.shape)),axis=-1)
 return weave(name,P,radial(P,(0,y.mean()),depth),paint,bind,lilac,w,ink)
def stone(name,p,u,v,n,r,bind,ink=2):
 C=V(p);vs=[];colors=[]
 for mul,h in [(1,0),(1,.38),(.09,1.)]:
  vs.append([C+(V(u)*sin(a)+V(v)*cos(a))*mul*r+V(n)*r*.32*h for a in np.arange(4)*pi/2])
 return grid(name,vs,tone('fefcff','d6bee7','b2a3d7'),bind,w=.38,ink=ink,smooth=False)
def port(o):
 a=BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
 def cast(x,z,y=-400,ofs=0):
  pt=a.ray_cast((x,y,z),(0.,1.,0.))[0]
  assert pt is not None,(o.name,x,z)
  return pt-V((0,ofs,0))
 return cast
def ply(p,r):
 return np.sin(p)*r+np.cos(2*p)*r*.21+np.sin(3*p)*r*.085
# A continuous fitted layer under the skirt, with the leg bridge stitched
# into the body. Derive the lining from the subdivision surface to avoid
# intersecting hidden trousers. Shorter than the raised side of the overskirt.
def undergarment():
 # Copy just the middle section of the base cage, preserving every weight.
 # Copying the loops keeps the lower edge of each leg intact.
 keep=[i for i,p in enumerate(cage.points) if (cage.sections[i]=='torso' and p.z<275) or (cage.sections[i].startswith('leg') and p.z>163)]
 kset=set(keep)
 faces=[f for f in cage.faces if all(i in kset for i in f)]
 used=sorted(set(i for f in faces for i in f));m={j:i for i,j in enumerate(used)}
 fs=[[m[i] for i in f] for f in faces]
 M=foundation.data
 points=np.array([M.vertices[j].co for j in used]);norm=np.array([M.vertices[j].normal for j in used])
 outward=points+norm*1.84
 inward=points+norm*.98
 L=len(used)
 # Reconcile winding from the source cage
 fs=[[m[i] for i in f.vertices] for f in M.polygons if all(i in m for i in f.vertices)]
 edges=set()
 for f in fs:
  for a,b in zip(f,f[1:]+f[:1]):
   if (b,a) in edges:edges.remove((b,a))
   else:edges.add((a,b))
 fs+=[[i+L for i in reversed(f)] for f in fs]
 for a,b in sorted(edges):fs.append([b,a,L+a,L+b])
 w=[cage.weights[j] for j in used]*2
 def paint(p,n,uv):
  x,y,z=p.T;sign=np.sign(x)
  a=np.arctan2(np.abs(x)-36,-y)
  seam=sm((178-z)/7)
  return silk(9+9*np.cos(a*8)+seam*(12+9*np.sin(a*20))+19*sm(.4+n[:,1]))
 ln=mesh('Lining • culotte',np.vstack((outward,inward)),fs,paint,w,w=.68,ink=3,flip=False)
 subdiv(ln)
 return ln
lining=undergarment()
# White silk is broken into quiet light areas and restrained hard fold shadows.
def bodice():
 n=112;th,t=swatch(n,43)
 a=np.abs(np.arctan2(np.sin(th),np.cos(th)))
 # Square halter line with an inset, two high seams, and the low armscye.
 neckline=np.interp(a,[0,.20,.49,.68,.82,.99,1.16,1.36,1.63,1.94,2.24,2.58,pi],[354,358,365,367,361,345,334,329,328,331,341,350,352])
 z=neckline*(1-t)+(277.2-2.2*np.cos(th))*t
 _,r,fr,bk=np.array(torso_profile[::-1]).T
 rad=np.interp(z,_,r);y0=np.interp(z,_,fr);y1=np.interp(z,_,bk)
 sine=np.sin(th);cosine=np.cos(th);q=sm(cosine)
 f=z-338+.38*np.abs(rad*sine)
 wrinkle=1.25*np.exp(-((f-1)/2.2)**2)*sm((a-.2)/.77)
 boning=.7*np.cos(17*a+np.sin(4*t))*.5
 loosen=4.9+1.15*np.sin(t*5.)+.85*np.sin(t*14)+boning+wrinkle
 side=sm((a-.80)/.47)*sm((2.57-a)/.62)*sm((z-313)/16)
 X0=(rad+loosen-2.04*side)*np.sign(sine)*np.abs(sine)**.93
 front=(4+.68*np.cos(15*t+3*a)+.67*np.sin(th*16+1.6*t))*(.24+.76*q)
 Y0=(y0+y1)*.5-((y1-y0)*.5+loosen+front)*np.sign(cosine)*np.abs(cosine)**.91
 p=np.stack([X0,Y0,z],axis=-1)
 shadow=4.2+14*sm(.25-cosine)+4*np.sin(7*th+1.5*t)
 shadow+=18*sm((np.sin(.34*f+1.4*a)-.79)/.19)*sm((a-.25)/.66)*sm(1.05-a)
 shadow+=9*sm((np.sin(.15*z+np.sin(a*4))-.25)/.63)+5.6*np.sin(7*th+1.4*t)
 shadow+=7*(1-np.cos(9*th-3*t))*sm((t-.65)/.4)
 shadow+=15*np.exp(-((a-.81-.08*np.sin(t*5))/.03)**2)+np.exp(-((t-.035)/.041)**2)*17
 return weave('Bodice • bias satin',p,radial(p,shrink=1.1),silk(shadow),torso_weight,lilac,w=1.44,ink=1),p
top,top_p=bodice()
fronttop=port(top)
# Bias piping and fine dotted vine across the décolleté.
cord('Bodice • bias binding',top_p[0,::2],1.17,silver,torso_weight,n=8,axis=(0,0,1),loop=True,step=2,w=.47,ink=2)
for s,a in pair():
 pts=[]
 for t in np.linspace(0,1,18):
  i=int(round(t*12))%112
  p=V(top_p[0,s*i])+V((s*.5,-.53,-1.5))
  if i%2==0 and i not in pts:
   oval('Halter • dewdrop'+a,p,(1.67,1.6,1.46),ivory,torso_weight,n=8,res=5,w=.31,ink=2)
   pts.append(i)
 # The sewn triangular silk flap travels over the clavicle from the throat.
 guides=[(0,20,-36.4,-26.5,390,394),(2,27,-40,-23,382,387),(8,30,-43,-26,376,378),(14,32,-45.8,-31,370,367),(18,34,-49,-36.8,365,359),(19,35,-49,-40,361,356)]
 rows=[]
 for x0,x1,y0,y1,z0,z1 in spline(guides,3):
  row=[]
  for v in np.linspace(0,1,11):
   row.append((s*(x0*(1-v)+x1*v),y0+(y1-y0)*v-2.75*sin(pi*v)-2.3-6.45*v,z0+(z1-z0)*v))
  rows.append(row)
 p=np.array(rows)
 weave('Halter • silk wing'+a,p,p+np.array([0,1.17,0]),ivory,torso_weight,lilac,w=1.13,ink=2,closed=False)
 cord('Halter • scallop'+a,p[::2,0],.92,silver,torso_weight,n=8,axis=(0,-1,0),w=.38,ink=2,step=2)
 # Lilac appliqué, placed on the silk instead of the skin.
 for i,j in [(3,6),(6,7),(9,8),(12,8)]:
  u=V((s,0,0));v=V((0,0,1));f=V((0,-1,0))
  stone('Halter • flower'+a,V(p[i,j])+f*.71,u,v,f,2.02 if j!=7 else 2.96,torso_weight)
 # Soft sweeping line from side to waist beneath the sash.
 pts=[]
 for x,z in [(49,339),(47,329),(44,323),(40,316),(42,302),(43,292)]:
  try:pts.append(fronttop(s*x,z,ofs=.26))
  except AssertionError:pass
 if len(pts)>2:cord('Bodice • princess seam'+a,pts,.62,'cab8e3',torso_weight,n=7,step=3,axis=(1,0,0))
def collar():
 th,t=swatch(96,12)
 x=np.sin(th);y=-np.cos(th)
 z=395.8+1.05*np.cos(16*th)-t*(9.6+4.4*np.cos(2*th))
 width=24.+t*(10+3*np.sin(th*3)**2)+.6*np.sin(th*12+t)
 p=np.stack([x*width,y*(width-1.4)-10,z],axis=-1)
 # Opening at nape is denoted by the twin stitch lines and two round studs.
 weave('Collar • standing',p,radial(p,(0,-10),1.1),silk(20+8*np.cos(th*12+t)-6*np.cos(th)+12*np.cos(t*2*pi)),torso_weight,lilac,w=1.3,ink=2)
 for i in [0,-1]:
  cord('Collar • cord',p[i,::3],1.15,ivory,torso_weight,loop=True,n=8,step=3,axis=(0,0,1),w=.36,ink=2)
 for s,a in pair():
  for j in range(5):
   C=V((s*(4+j*4.48),-39+j*.86,384+j*2.1))
   stone('Collar • petal'+a,C,(1,0,0),(0,0,1),(0,-1,0),2.1+.6*(j%2),torso_weight)
  irisgem('Collar • clover'+a,(s*5.3,-42,382.5),4.13,torso_weight,stretch=1.05)
  irisgem('Collar • peak'+a,(s*2.88,-42,387.9),2.17,torso_weight)
 irisgem('Collar • keystone',(0,-46,379),5.24,torso_weight,stretch=1.13)
 irisgem('Collar • pendant',(0,-47.,370.),4.1,torso_weight,stretch=1.38)
collar()
for i,(z,r) in enumerate([(352,4.1),(343.5,5.12),(332.2,3.62),(321.6,6.74),(306,4.89)]):
 C=fronttop(0,z,ofs=2.36)
 irisgem('Bodice • clasp %d'%(i+1),C,r,torso_weight,stretch=1.05 if i==3 else 1.1)
 if i in (1,3):
  for s,a in pair():
   stone('Bodice • lancet'+a,fronttop(s*r*1.28,z,ofs=.96),(1,0,0),(0,0,1),(0,-1,0),r*.56,torso_weight)
 if i==4:oval('Bodice • point',C+V((0,0,-7.4)),(1.8,1.3,2.85),silver,torso_weight,n=10,res=7,w=.59,ink=2)
cord('Bodice • busk',[fronttop(0,z,ofs=.48) for z in range(301,354,5)],.76,'b8a1d6',torso_weight,axis=(0,1,0),step=2,n=8)
