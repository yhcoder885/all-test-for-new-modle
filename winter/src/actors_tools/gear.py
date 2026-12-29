from human import *
from geometry import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation as Rot
def fields(a):
 v=fit(a); f=a[2][:,:,0]
 return connected_components(coo_matrix((np.ones(f.size),(f.reshape(-1),f[:,[1,2,0]].ravel())),shape=(len(v),len(v))),directed=False)[1]
# 0 body 1/2 shoulders 3/4 elbows 5/6 wrists 7/8 thighs 9/10 knees 11/12 ankles
def bone(name):
 k=name.split('.')[0]; n=1 if name.endswith('.L') else 0
 if k.startswith('upperarm'):return 1+n
 if k.startswith('lowerarm'):return 3+n
 if k.startswith(('wrist','finger','metacarpal')):return 5+n
 if k.startswith('upperleg'):return 7+n
 if k.startswith('lowerleg'):return 9+n
 if k.startswith(('foot','toe')):return 11+n
 return 0
BW=np.zeros((len(B),13))
for name in W:BW[:,bone(name)]+=weights(name)
def fittedWeights(a):
 d=a[3]
 return np.einsum('ijk,ij->ik',BW[d[:,:3].astype(int)],d[:,3:6])
def vec(a):
 return a/np.linalg.norm(a)
def rotateTo(u,v):
 a=vec(u);b=vec(v)
 cr=np.cross(a,b);t=np.clip(a.dot(b),-1,1)
 return np.eye(3) if np.linalg.norm(cr)<1e-7 else Rot.from_rotvec(vec(cr)*np.arccos(t)).as_matrix()
def centers():
 return [np.array([0.,.487,.12])]+[joint(pre+k) for k in ['shoulder','elbow','hand','upper-leg','knee','ankle'] for pre in ['r-','l-']]
def smoother(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)
def invpose():
 c=centers()
 # bone origins of the in-game model, metres relative to the pelvis.
 anchors=np.array([[0.,0.,0.]]+[[s*x,y,0.] for x,y in [(.194,.443),(.194,.163),(.194,-.082),(.103,-.012),(.103,-.383),(.103,-.743)] for s in [-1,1]])
 mats=[np.diag([.105,.093,.099])]+[np.eye(3) for _ in range(12)]
 for j,s in [(1,'r'),(2,'l')]:
  r=np.eye(3)
  for idx,dist,w in [(j,.28,.099),(j+2,.245,.097),(j+4,0.,.103),(j+6,.371,.09),(j+8,.36,.089),(j+10,0.,.099)]:
   if idx==j+6 or idx==j+10:r=np.eye(3)
   if idx==j+4:
    dy=joint(s+'-finger-3-2')-c[idx]
    r=rotateTo(r@dy,[0,-1,0])@r
    # orient the radial side of the hand toward the thumb
    thumb=r@(joint(s+'-finger-2-1')-joint(s+'-finger-5-1'))
    r=Rot.from_rotvec([0.,-np.arctan2(thumb[0],thumb[2]),0.]).as_matrix()@r
    mats[idx]=np.diag([.115,.098,.102])@r
   elif idx!=j+10:
    dy=c[idx+2]-c[idx]
    r=rotateTo(r@dy,[0,-1,0])@r
    mats[idx]=np.diag([w,dist/np.linalg.norm(dy),w])@r
   else:mats[idx]=np.diag([.096,.0855,.106])
 return np.array(c),anchors,np.array(mats)

def bodybind(v,w):
 c,bind,mats=invpose()
 b=np.einsum('ijk,njk->nji',mats.transpose(1,0,2),v[:,None]-c[None])+bind
 return np.einsum('njk,nj->nk',b,w)

def weighted(w):
 w=np.maximum(0,w)
 ix=np.argsort(-w,axis=1)[:,:3]
 val=np.take_along_axis(w,ix,axis=1);val/=np.maximum(1e-8,val.sum(1)[:,None])
 new=np.zeros_like(w)
 np.put_along_axis(new,ix,val,axis=1)
 return new
def hands(style=1):
 # Cut only the distal forearm, hand and finger topology. The cuffs overlap the forearm by ~3cm.
 c,bind,mats=invpose()
 mask=np.zeros(len(B),dtype=bool)
 v=B.copy();w=np.zeros((len(B),13))
 grip=np.zeros_like(v)
 for j,d in [(5,-1),(6,1)]:
  sep='r' if d<0 else 'l'
  rel=(B-c[j])@mats[j].T
  vis=((B[:,0]*d)>3.51)&(B[:,2]>1.05)&(B[:,1]<2.96)&(rel[:,1]<.041)
  vis&=(np.linalg.norm(rel[:,[0,2]],axis=1)<.13)
  mask|=vis
  # The sleeve follows the elbow, the palm follows the carpal. Blend over the wrist.
  fixed=smoother((rel[vis,1]+.026)/.039)
  w[vis,j]=1.-fixed
  w[vis,j-2]=fixed
  # Weighted phalanx rotations follow the MCP, PIP and DIP centres of each digit.
  def close(very):
   result=rel.copy()
   for h in range(1,6):
    face='L' if d>0 else 'R'
    chains=[weights('finger%d-%d.%s'%(h,n,face)) for n in range(1,4)]
    joints=[mats[j]@(joint(sep+'-finger-%d-%d'%(h,n))-c[j]) for n in range(1,4)]
    r=np.eye(3);shift=np.zeros(3)
    for k,o in enumerate(joints):
     if h==1:
      delta=Rot.from_rotvec(np.array([[.131,.117,.125][k],-.022*d,.069*d])*(1 if very else .25)).as_matrix()
     else:
      curl=.068*(h-2)
      angle=([.653+curl,1.143,.564] if very else [.146+curl*.661,.199+curl*.38,.109])[k]
      lateral=([0.,0.,.235,.075,-.109,-.208][h])*(.937 if k==0 else .184)
      if h==5 and k==0 and very and d>0 and style==0:angle+=.338
      delta=Rot.from_rotvec([lateral,0,-angle*d]).as_matrix()
     shift+=r@(o-delta@o)
     r=r@delta
     result+=((rel@r.T+shift)-rel)*chains[k][:,None]
   return result
  f=close(False); alt=close(True)
  if style==0 and d>0:
   # Seat the interphalangeal flexion around the elliptical ceramic loop. Thumb on top,
   # two central digits inside, fourth and fifth supported under the lower arch.
   q=Rot.from_euler('ZXY',[-.036,-1.5054,-.0482])
   center=np.array([.1223,.0669,-.093])
   points=q.apply(alt)+center
   for h,(dx,dy,dz) in enumerate([(0.,.0027,.001),(.001,-.015,-.003),(0.,.001,-.003),(.002,-.009,-.002),(0.,.008,-.016)],1):
    chains=[weights('finger%d-%d.L'%(h,n)) for n in range(1,4)]
    progress=chains[0]*.568+chains[1]*.963+chains[2]
    points+=progress[:,None]*np.array([dx,dy,dz])
   u=points[:,0]-.073;dycup=points[:,1]-.063
   phase=np.arctan2(dycup/1.12,u/.928)
   nearest=np.column_stack([.073+.031*.928*np.cos(phase),.063+.031*1.12*np.sin(phase),np.zeros(len(u))])
   dP=points-nearest
   length=np.linalg.norm(dP,axis=1)
   points+=np.maximum(0,.00673-length)[:,None]*dP/np.maximum(length,.0002)[:,None]
   alt=q.inv().apply(points-center)
  grip[vis]=alt[vis]-f[vis]
  # Close the hidden forearm aperture inside the cuff while keeping the carpal full.
  taper=.773*smoother((f[vis,1]+.002)/.029)
  hand=f[vis].copy()
  hand[:,[0,2]]*=1.-taper[:,None]
  v[vis]=hand+bind[j]
 f=G['body'];f=f[mask[f[:,:,0]].all(1)]
 return v,f,w,grip

def palmAtlas(atlas):
 # The two dorsal UV islands are mirrored copies of one another. Use the same full
 # resolution skin for each. Bake a dull pink nail plate and a narrow pale free edge.
 from PIL import ImageFilter
 path=assetpath("skins/middleage_caucasian_female")[0]
 source=Image.open(io.BytesIO(z.read(path))).convert('RGB')
 region=np.array(source.crop((1153,1628,1579,2038)).filter(ImageFilter.UnsharpMask(2.,59,3)),dtype=float)
 q,p=np.mgrid[0:region.shape[0],0:region.shape[1]]
 u=(p+1153.5)/2048;v=1-(q+1628.5)/2048.
 alpha=np.ones(u.shape)
 for x,y,a,b,t in [(.5865,.0566,.00463,.00531,2.289),(.6227,.0191,.00371,.00499,-.453),
                    (.6791,.01623,.00339,.00447,.123),(.71037,.0452,.00334,.00455,.628),(.71569,.08058,.0028,.00399,1.141)]:
  # The longitudinal axis points away from the cuticle.
  c=np.cos(t);d=np.sin(t)
  half=((u-x)*c+(v-y)*d)/a
  axis=((u-x)*d-(v-y)*c)/b
  shape=np.power((half*(1+.074*axis))**4+(axis+.141*half**2)**4,.25)
  # The fit is local. Outside this window the quadratic extension can create a
  # second, very thin island far from the nail, on the back of the hand.
  mask=(np.abs(axis)<1.92)&(np.abs(half)<1.97)
  plate=(1.-smoother((shape-.798)/.23))*mask
  rim=smoother((axis+.163*half*half-.517)/.292)
  luna=1.-smoother((np.hypot(half*.621,(axis+1.28))-.476)/.153)
  crease=mask*smoother((shape-.92)/.136)*(1.-smoother((shape-1.055)/.196))
  tone=np.array([187.,127.,114.])+(rim+.28*luna)[:,:,None]*[38.,62.,53.]
  tone+=.141*(region-region.mean())
  region=region*(1.-plate[:,:,None])+tone*plate[:,:,None]
  region*=1.-.166*crease[:,:,None]
  alpha*=1.-.734*plate
 out=np.dstack([region,255*alpha]).clip(0,255).astype('uint8')
 tex=Image.fromarray(out).resize((512,512),Image.Resampling.LANCZOS)
 atlas.paste(tex,(1024,512))
 uv=T.copy()
 left=uv[:,0]<.564
 uv[left,0]=1.12441-uv[left,0];uv[left,1]-=.000485
 local=(uv*2048-[1153,10])/[426,410]
 # The wrist uses a small separate arm chart. Its transition is beneath the knitted cuff.
 local[T[:,1]>.6]=[.301,.4]
 return np.clip(local,[.008,.008],[.992,.992])*[1/3,.5]+[2/3,0]
def fabricTexture(name):
 path=assetpath('clothes/'+name)
 def read(s):return Image.open(io.BytesIO(z.read(next(f for f in path if s in f)))).convert('RGB')
 im=read('diffuse')
 # Preserve woven folds and panels. Remap the colour in linear light per garment at run time.
 x=np.array(im,dtype=np.float32)/255
 if name=='male_casualsuit05':
  shade=np.array(read('_ao'),dtype=np.float32)/255
  x*=.22+.78*shade
 if name=='shoes03':
  x=((.042+x)*2.244).clip(0,1)
 else:x=(.012+x*1.524).clip(0,1)
 return Image.fromarray((x*255).astype(np.uint8))
def roundSole(v,f,w,uv):
 # A crease-sensitive pass of Loop subdivision, preserving stitched UV charts and the footprint contour.
 def split(q):
  edge=np.vstack([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]])
  edges,m=np.unique(np.sort(edge,axis=1),axis=0,return_inverse=True)
  return edges,m.ravel(),np.concatenate([q[:,2],q[:,0],q[:,1]])
 def interior(x):
  if x.ndim==1:return interior(x[:,None]).ravel()
  count=np.bincount(edges.ravel(),minlength=len(x))
  accum=np.zeros_like(x)
  for j in [0,1]:np.add.at(accum,edges[:,j],x[edges[:,1-j]])
  smoothed=accum/np.maximum(1,count[:,None])-x
  blend=.343-.218*smoother((-v[:,1]-.797)/.021)
  smoothed*=(count>=4)[:,None]*blend[:,None]
  if x is v:
   limit=.0021/np.maximum(.0021,np.linalg.norm(smoothed,axis=1))
   smoothed*=limit[:,None]
  mid=x[edges].mean(1)
  opp=np.zeros_like(mid)
  np.add.at(opp,slots,x[third])
  dx=(opp*.5-mid)
  dx[np.bincount(slots)!=2]=0.
  dx*=((.25-.128*smoother((-v[edges,1].mean(1)-.797)/.021)))[:,None]
  if x is v:dx*=(.0018/np.maximum(.0018,np.linalg.norm(dx,axis=1)))[:,None]
  return np.vstack([x+smoothed,mid+dx])
 edges,slots,third=split(f[:,:,0])
 edgeUV,slotsUV,_=split(f[:,:,1])
 outV=interior(v);outW=weighted(interior(w))
 outT=np.vstack([uv,uv[edgeUV].mean(1)])
 u,q,r=f.transpose(1,0,2)
 uq,qr,ru=np.column_stack([slots+len(v),slotsUV+len(uv)]).reshape(3,-1,2)
 f0=np.vstack([np.stack(tri,axis=1) for tri in [(u,uq,ru),(uq,q,qr),(qr,r,ru),(uq,qr,ru)]])
 return outV,f0,outW,outT
def fastening(v,patch,weights):
 # Find the triangle directly under each eyelet and lace point. Bind using the same
 # barycentric weights as the leather surface, including at the ankle flexion.
 tri=patch[:,:,0]
 tri=tri[(v[tri,2]>.016).all(axis=1)]
 a,b,c=v[tri].transpose(1,0,2)
 bx,by,bz=(b-a).T;cx,cy,cz=(c-a).T
 den=bx*cy-by*cx
 inv=np.where(abs(den)>1e-11,1/(den+1.e-22),0.)
 def patchPoint(x,y,dz):
  u=((x-a[:,0])*cy-(y-a[:,1])*cx)*inv
  w=((y-a[:,1])*bx-(x-a[:,0])*by)*inv
  mask=(u>=-.00001)&(w>=-.00001)&(u+w<1.00001)&(abs(den)>1e-11)
  z=a[:,2]+u*bz+w*cz
  if not mask.any():
   near=np.argmin((a[:,0]-x)**2+(a[:,1]-y)**2)
   return [x,y,a[near,2]+dz],weights[tri[near,0]]
  ix=np.argmax(np.where(mask,z,-1.))
  k,h=max(0.,u[ix]),max(0.,w[ix])
  return [x,y,z[ix]+dz],np.array([1.-k-h,k,h])@weights[tri[ix]]
 points=[];faces=[];joints=[];regions=[]
 def stroke(path,width,mat,loop=False):
  knot=[]; mass=[]
  for x,y,dz in path:
   p,w=patchPoint(x,y,dz)
   knot.append(p);mass.append(w)
  p=np.array(knot)
  if loop:d=norm(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
  else:d=norm(np.gradient(p,axis=0))
  s=norm(np.cross(d,np.array([0.,0.,1.])))
  t=norm(np.cross(d,s))
  div=5
  first=len(points)
  for j in range(len(knot)):
   for k in range(div):
    phi=k*2*np.pi/div
    points.append(p[j]+width*(np.cos(phi)*s[j]+np.sin(phi)*t[j]))
    joints.append(mass[j])
    if not j and not loop:continue
    q=(j-1)%len(knot)
    l=(k+1)%div
    a0=first+j*div+k;a1=first+j*div+l
    b0=first+q*div+k;b1=first+q*div+l
    faces.extend([(b0,b1,a0),(b1,a1,a0)])
    regions.extend([mat,mat])
 for d in [-1,1]:
  def cord(x,h,z=0.):
   m=.103+.006*smoother((np.array(h)-.021)/.042)
   return (x+d*m,-.743+h,z)
  for side in [-1,1]:
   for y in [.033,.049,.065,.081]:
    eye=[cord(side*.021+.00396*np.cos(q),y+.0041*np.sin(q),.0011) for q in np.arange(9)*(2*np.pi/9)]
    stroke(eye,.00093,8,True)
    span=np.linspace(0.,1.,8)
    path=[cord(side*.021*(1.-2.*u),y-.016*u,.00196+.00142*(1.+side)*np.sin(np.pi*u)+.0011*np.sin(np.pi*u)) for u in span]
    stroke(path,.00168,7)
   tie=[cord(x*side,h,.0035+.0014*side) for x,h in [(.021,.081),(.011,.084),(.003,.082),(-.009,.078),(-.017,.074),(-.021,.077),(-.012,.083),(-.003,.084),(.001,.081)]]
   stroke(tie,.00166,7)
 pts=np.array(points);f=np.array(faces)
 return pts,np.stack([f,np.zeros_like(f)],axis=2),np.array(joints),np.array(regions)

def makeBody(style):
 parts=[]
 kit='male_casualsuit05' if style==0 else 'male_casualsuit01'
 atlas=Image.new('RGBA',(1536,1024),'#473432')
 atlas.paste(fabricTexture(kit).resize((1024,1024),Image.Resampling.LANCZOS),(0,0))
 atlas.paste(fabricTexture('shoes03').resize((512,512),Image.Resampling.LANCZOS),(1024,0))
 def pack(v,f,w,uv,regions,targets,grip=None):
  occ=np.ones(len(v))
  vf,ix=np.unique(f[:,:,0],return_inverse=True)
  extent=.038 if grip is not None else .084 if uv is not None else .031
  occ[vf]=ao(v[vf],ix.reshape(-1,3),extent)
  n=normals(v,f[:,:,0])
  closed=np.zeros((len(v),4))
  if grip is None:grip=np.zeros_like(v)
  else:
   # A moving normal and ambient occlusion field for the closed hand. Creases and
   # shadows between the fingers rotate with the knuckles when a prop is gripped.
   points=v+grip
   closed[vf,:3]=normals(points[vf],ix.reshape(-1,3))
   closed[vf,3]=ao(points[vf],ix.reshape(-1,3),.041)
   if style==0:
    # Cup handle and body cast additional contact shadow on the bare right hand.
    q=Rot.from_euler('ZXY',[-.036,-1.5054,-.0482])
    x,y,zp=(q.apply(points[vf]-[.194,-.082,0.])+[.1223,.0669,-.093]).T
    dt=np.hypot(np.hypot((x-.073)/.928,(y-.063)/1.12)-.031,zp)-.006
    dc=np.hypot(np.maximum(0.,np.hypot(x,zp)-(.055+.078*y)),np.maximum(0.,np.abs(y-.061)-.057))
    closed[vf,3]*=1.-.387*(1.-smoother(np.minimum(dt,dc)/.016))

  packed=np.concatenate((f,np.broadcast_to(regions[:,None,None],(*f.shape[:2],1))),axis=2)
  vtx,ret=np.unique(packed.reshape(-1,3),axis=0,return_inverse=True)
  vi,ti,ci=vtx.T
  coords=uv[ti] if uv is not None else np.tile([.823,.234],(len(vi),1))
  index=np.argsort(-w,axis=1)[:,:3]
  weights=np.take_along_axis(w,index,axis=1)[vi]
  parts.append(dict(type='cloth',pos=v[vi],index=ret.reshape(-1,3),uv=coords,normal=n[vi],tar=targets,region=ci,occ=occ[vi],bones=index[vi],weights=weights,grip=grip[vi],fold=closed[vi]))
 a=readasset('clothes/'+kit)
 xyz=fit(a);w=fittedWeights(a)
 f=a[2].copy();uv=a[1].copy()
 if style==0:
  groups=fields(a)[f[:,0,0]]
  regions=np.where(groups==3,2,np.where(groups==0,5,1))
  lower=fields(a)==3
 else:
  # Texture islands split trousers and jacket at the belt. Use the actual chart and not a world height cut.
  mid=uv[f[:,:,1]].mean(1)
  regions=np.where((mid[:,0]>.352)&(mid[:,0]<.71),2,1)
  lower=np.zeros(len(xyz),bool);lower[np.unique(f[regions==2,:,0])]=True
 # cuff follows the forearm, boot top holds the trouser hem to the shin.
 w[:,3:5]+=w[:,5:7];w[:,5:7]=0
 w[:,9:11]+=w[:,11:13];w[:,11:13]=0
 w=weighted(w)
 v=bodybind(xyz,w)
 # Narrow excess ankle fabric to tuck it underneath the boot.
 for sign in [-1,1]:
  idx=(v[:,0]*sign>0)&(v[:,1]<-.475)
  t=.041*smoother((-v[idx,1]-.475)/.173)
  v[idx,0]=v[idx,0]*(1-t)+.103*sign*t
  v[idx,2]*=1-t
 # Preserve a fitted waist while leaving room for a warm lining.
 v[:,2]*=1+.11*smoother((v[:,1]+.076)/.321)
 if style==1:
  # Add lining and windproof loft in the cuffs and shoulders and extend the hem over the waistband.
  body=~lower
  sleeves=(w[:,1:5].sum(1)>.23)
  hem=body&~sleeves
  v[hem,1]-=.045*smoother((.245-v[hem,1])/.128)
  v[hem,2]*=1.118
  v[hem,0]*=1.046
  v[sleeves,0]=1.193*(v[sleeves,0]-.194*np.sign(v[sleeves,0]))+.194*np.sign(v[sleeves,0])
  v[sleeves,2]*=1.16
  v[sleeves,1]-=.019*smoother((.073-v[sleeves,1])/.142)
 # Gather the weatherproof shell inside the knitted cuff. Measure the
 # elliptic radius in the forearm's rest frame, in metres.
 for j,d in [(3,-1),(4,1)]:
  part=(w[:,j]>.59)&(v[:,1]<.061)
  x,y,z=(v[part]-[.194*d,.163,0]).T
  r=np.hypot(x,z/.89)
  amount=smoother((-.135-y)/.059)
  radius=1.-amount*(1.-np.minimum(1.,.0402/np.maximum(.001,r)))
  v[part,0]=.194*d+x*radius
  v[part,2]=z*radius
  v[part,1]+=.017*smoother((-y-.226)/.049)
 # Denim legs must reach the top of the actual boot.
 hem=v[:,1]<-.54
 v[hem,1]-=.009*smoother((-v[hem,1]-.54)/.143)
 # A second fold gathers against the rear collar of the boot, while the toe seam stays clear.
 for side in [-1,1]:
  part=hem&(v[:,0]*side>0.)
  x,y,z=(v[part]-[side*.103,-.743,0.]).T
  ang=np.arctan2(x,z)
  amount=smoother((.123-y)/.088)
  v[part,1]+=amount*(.015*np.cos(ang)+.0016*np.sin(3*ang)+.003)
  dr=.097*amount*np.sin(112*(y+.014*np.sin(ang*3)))+.045*amount*np.sin(8*ang)
  v[part,0]+=x*dr
  v[part,2]+=z*dr
  # The lower trouser leg gathers inside the boot shaft instead of crossing its rear lip.
  u=v[part,0]-side*.109;t=v[part,2]+.004
  folds=smoother((.156-y)/.061)
  taper=np.clip(1./np.maximum(.001,np.hypot(u/.03,t/.035)),0.,.725)
  v[part,0]+=folds*u*(taper-1.)
  v[part,2]+=folds*t*(taper-1.)
  v[part,1]+=.032*smoother((.08-y)/.073)
  bend=.377*smoother((.039-y)/.059)
  w[part]*=1.-bend[:,None]
  w[part,(12 if side>0 else 11)]+=bend
  w=weighted(w)
 uv[:,0]*=2/3
 pack(v,f,w,uv,regions,[3280,994,308])
 a=readasset('clothes/shoes03');u=fit(a);w=fittedWeights(a)
 f=a[2].copy();uv=a[1].copy()
 w[:]=0
 for j,d in [(11,-1),(12,1)]:
  sel=u[:,0]*d>0
  t=smoother((u[sel,1]+7.37)/.615)
  w[sel,j]=1-t;w[sel,j-2]=t
 v=bodybind(u,w);uv[:,0]=2/3+uv[:,0]/3;uv[:,1]=.5+.5*uv[:,1]
 for d in [-1,1]:
  sel=v[:,0]*d>0
  v[sel,0]-=.006*d
  v[sel,2]-=.021
  # Tuck sock geometry beneath the heavy cloth, leaving tongue and laces intact.
  belt=.42*smoother((v[sel,1]+.712)/.045)
  v[sel,0]=v[sel,0]*(1.-belt)+belt*.103*d
  v[sel,2]=v[sel,2]*(1.-belt)
 
 # Replace the four flat lace segments with the crossed braid fitted in bootFinish.
 # Convert the low shoe into a winter boot. Start every quarter at the existing aperture
 # boundary and stitch it backwards to keep winding and shared normals continuous.
 f=f[fields(a)[f[:,0,0]]%6==5]
 tri=f[:,:,0];edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
 _,inv,counts=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True)
 aperture=edges[counts[inv.ravel()]==1]
 ids=aperture[:,0]; remap={old:j for j,old in enumerate(ids)}
 assert len(remap)==len(ids)
 row=v[ids]
 side=np.sign(row[:,0])
 x,y,z=(row-np.stack([side*.103,side*0-.743,side*0],1)).T
 b0=w[ids].copy()
 b1=np.zeros_like(b0);b1[np.arange(len(side)),(side>0)*1+9]=1.
 count=len(f)
 # Each section rises from the exact opening of the sole, narrows at the ankle, then
 # flares and folds into a padded welt at the shin. The seam keeps its tangent through flexion.
 phi=np.arctan2((x+.005*side)/.039,(z+.008)/.052)
 for h,r,guide,dy in [(.002,1.028,.0,.99),(.006,1.035,.051,.954),(.008,.997,.091,.913),(.011,.965,.12,.868),
                       (.015,1.007,.187,.779),(.026,.965,.366,.567),(.048,.944,.709,.264),(.063,.965,.893,.228),
                       (.078,.989,1.,.16),(.081,.947,1.,.136),(.083,1.034,1.,.11),(.089,1.07,1.,.097),
                       (.101,1.063,1.,.057),(.106,1.012,1.,.051),(.107,.922,1.,.047),(.105,.851,1.,.041),
                       (.091,.796,1.,.038),(.063,.817,.837,.093)]:
  v01=smoother(h/.059)
  ripple=.00194*np.sin(4*phi+1.35+h*19.)+.00139*np.cos(6*phi-3.71*h)
  xx=(1.-v01)*x+v01*(.006*side+(.047+ripple)*np.sin(phi))
  zz=(1.-v01)*z+v01*(-.004+(.052+ripple)*np.cos(phi))
  q=np.column_stack([side*.103+r*xx,-.743+h+dy*y+v01*(.0032*np.cos(phi)-.0027*np.sin(phi*3)),zz*r])
  index=np.arange(len(ids))+len(v)
  rows=[]
  for j,(_,e) in enumerate(aperture):
   n=remap[e]
   rows.extend([(ids[n],ids[j],index[j]),(index[j],index[n],ids[n])])
  f=np.vstack([f,np.stack([np.array(rows),np.zeros((len(rows),3),int)],axis=2)])
  v=np.vstack([v,q]);w=np.vstack([w,b0*(1-guide)+b1*guide]);ids=index
 region=np.where(np.arange(len(f))<count,3,6)
 v,f,w,uv=roundSole(v,f,w,uv)
 pack(v,f,w,uv,np.tile(region,4),[1330,258,74])
 shoe,tri,joints,mat=fastening(v,f[np.tile(region,4)==6],w)
 pack(shoe,tri,joints,None,mat,[335,23,6])
 v,f,w,grip=hands(style)
 pack(v,f,w,palmAtlas(atlas),np.full(len(f),4),[779,133,40],grip)
 simp=simplify(parts)
 for item,s in zip(parts,simp):item['simplified']=s
 total=np.cumsum([0]+[len(item['pos']) for item in parts[:-1]])
 def arr(key):return np.concatenate([a[key] for a in parts])
 def idx(j):
  return np.concatenate([off+(q['index'] if not j else q['simplified'][j-1]) for off,q in zip(total,parts)]).astype('uint16')
 def sparse(key):
  e=arr(key);sel=np.where(np.linalg.norm(e,axis=1)>.00012)[0]
  return [b64(sel),b64(e[sel],'int8',1230)]
 sel=np.flatnonzero(arr('region')==4)
 fold=[b64(sel),b64(arr('fold')[sel],'int8',127)]
 out=dict(c=fold,p=b64(arr('pos'),'int16',30000),n=b64(arr('normal'),'int8',127),u=b64(arr('uv'),'uint16',65535),a=b64(arr('occ'),'uint8',255),k=b64(arr('region'),'uint8'),g=sparse('grip'),w=b64(arr('weights'),'uint8',255),b=b64(arr('bones'),'uint8'),i=[b64(idx(level)) for level in range(4)],t=webimage(atlas,85))
 print(style,len(arr('pos')),np.round([arr('pos').min(0),arr('pos').max(0)],4),[len(idx(level)) for level in range(4)],len(json.dumps(out)),flush=True)
 return out
