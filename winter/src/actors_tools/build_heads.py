from dermis import diffusion_field,vellus
from edging import feather
from human import *
from geometry import *
from PIL import ImageFilter,ImageOps,ImageEnhance
from functools import lru_cache
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import map_coordinates
import sys
@lru_cache(maxsize=None)
def loadasset(k):return readasset(k)
def tex(path):
 if not path.endswith('.png'):path=assetpath(path)[0]
 return Image.open(io.BytesIO(z.read(path))).convert('RGBA')
def smooth(x):
 a=x.clip(0,1);return a*a*(3-2*a)
def expr():
 return target('eye-left-closure')+target('eye-right-closure'),target('mouth-corner-puller')*.5+target('mouth-upward-retraction')*.058+.11*(target('eyebrows-left-up')+target('eyebrows-right-up'))
BLINK,JOY=expr()
profiles=[
 ('young_caucasian_male','caucasian-male-young',.84,'short02','grey',8,.1045),
 ('young_caucasian_female','caucasian-female-young',.74,'short03','green',2,.103),
 ('young_asian_female','asian-female-young',.77,'ponytail01','brown',5,.105),
 ('young_african_female','african-female-young',.87,'afro01','brown',3,.104),
 ('middleage_caucasian_male','caucasian-male-young',.72,'short01','brownlight',9,.104),
 ('old_caucasian_male','caucasian-male-old',.67,'short02','blue',1,.103),
 ('young_caucasian_female2','caucasian-female-child',.698,'ponytail01','brown',2,.107),
 ('young_caucasian_male2','caucasian-male-child',.781,'short01','brownlight',1,.106),
 ('middleage_caucasian_female','caucasian-female-old',.366,'short03','blue',2,.105),
 ('middleage_african_female','african-female-young',.706,'bob02','brownlight',8,.104),
]
def bake_brows(out,cells,actor,face,coords,brows,mask,dark=False):
 # Project each brow through forehead topology into the diffuse map. No duplicate face cards.
 ids,loc=np.unique(face.reshape(-1,2),axis=0,return_inverse=True)[0].T
 points=actor[ids]; valid=(points[:,2]>1.)&(abs(points[:,0])<.686)
 xy=LinearNDInterpolator(points[valid,:2],coords[loc[valid]])(brows[:,:2])*[536,-1024]+[0,1024]
 source=np.array(mask)[:,:,3].astype(float)/255
 alpha=np.zeros((1024,536))
 u,f=cells
 for tri in f:
  p=xy[tri[:,0]];q=u[tri[:,1]]
  if np.any(~np.isfinite(p)):continue
  x0,y0=np.maximum(np.floor(p.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(p.max(0)).astype(int)+1,[536,1024])
  if x0>=x1 or y0>=y1:continue
  y,x=np.mgrid[y0:y1,x0:x1]
  uv=np.vstack((x.ravel()+.5,y.ravel()+.5,np.ones(x.size)))
  t=np.linalg.solve(np.column_stack((p,np.ones(3))).T,uv)
  ok=(t.min(0)>-.05)
  pix=q.T@t
  a=map_coordinates(source,[(1.-pix[1])*source.shape[0]-.5,pix[0]*source.shape[1]-.5],order=1)*ok
  np.maximum(alpha[y0:y1,x0:x1],a.reshape(y.shape),out=alpha[y0:y1,x0:x1])
 patch=np.array(out.crop((0,0,536,1024)))
 d=[25,18,15] if dark else [47,31,22]
 density=.89*alpha[:,:,None]**.8
 patch[:,:,:3]=np.clip(patch[:,:,:3]*(1-density)+d*density,0,255).astype(np.uint8)
 out.paste(Image.fromarray(patch),(0,0))
def wisps(hair,atlas,i):
 # Follow the crown curvature with tapered ribbons rooted in real, opaque hair texels.
 rng=np.random.default_rng(82704+i)
 pos=hair['pos'];uv=hair['uv'];N=hair['normal'];tri=hair['index']
 area=np.linalg.norm(np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]]),axis=1)
 p=rng.choice(len(tri),size=2600,replace=True,p=area/area.sum())
 face=tri[p]
 bc=rng.dirichlet([1.2,1.2,1.2],len(p))
 sample=lambda a:np.einsum('ij,ijk->ik',bc,a[face])
 base=sample(pos);tap=sample(uv);normal=norm(sample(N))
 chart=np.asarray(atlas)
 x,y=np.floor(tap*1024).astype(int).T
 col=chart[1023-y,x]
 skull=base-[0.,.012,-.019]
 radial=norm(skull)
 # Avoid the hair extending down inside the upper coat/collar.
 roots=(col[:,3]>186)&(base[:,1]>-.076)&(np.sum(normal*radial,axis=1)>.36)
 # Accept a larger share of edge and temple hairs than of crown hairs.
 if i==8:
  roots&=(base[:,1]>.083)|(base[:,2]<-.028)
 if i==5:
  # Avoid free flyaways at the trimmed sideburn and let the full crown carry the silver.
  roots&=(base[:,1]>.024)|(base[:,2]<-.039)
 roots&=rng.random(len(p))<np.where((base[:,1]<.062)&(base[:,2]>-.031),1.,.331)
 src=np.flatnonzero(roots)[:218 if i==3 else 98]
 n=len(src);base=base[src];radial=radial[src];tap=tap[src];normal=norm(.68*normal[src]+.32*radial)
 # The parting falls to the opposite side on a side-swept fringe.
 sx=np.sign(base[:,0]-(.021 if i in [1,3,8] else -.01))
 slope=smooth((base[:,1]-.026)/.067);frontal=smooth((base[:,2]-.012)/.054)
 fall=np.column_stack([(.41+.383*frontal)*sx,-1.+.449*slope,-.58-.517*slope+.531*frontal])
 fall+=rng.normal(0,.134,fall.shape)
 tangent=norm(fall-normal*np.sum(normal*fall,axis=1)[:,None])
 across=norm(np.cross(tangent,normal))
 reach=rng.uniform(.0048,.013,n) if i==3 else rng.uniform(.009,.027,n)
 lift=rng.uniform(.0012,.00433,n)
 curl=rng.normal(0,.00148,n)
 width=rng.uniform(.000236,.000483,n)
 p0=[];uv0=[];f=[];N0=[];shade=[];phase=[]
 for j in range(5):
  t=j/4;v=t*reach
  drift=np.sin(t*2.711)*lift-.00129-v*v*(4.68 if i!=3 else 3.92)
  N0.extend([norm(normal+tangent*(4*v)[:,None])]*2)
  axis=base+tangent*v[:,None]+normal*drift[:,None]+across*(curl*t*t)[:,None]
  if i==3:axis+=across*(.00284*np.sin(6.31*t+np.arange(n)*2.98))[:,None]
  for side in (-1,1):
   p0.append(axis+side*across*((1-t*.94)*width)[:,None])
   uv0.append(tap)
   shade.append(np.full(n,.51+.463*t))
  if j>0:
   v0=np.arange(n)+(j-1)*2*n
   f.extend([np.stack([v0,v0+n,v0+2*n],1),np.stack([v0+n,v0+3*n,v0+2*n],1)])
 p0=np.vstack(p0);uv0=np.vstack(uv0);N0=np.vstack(N0)
 info=np.column_stack([np.concatenate(shade),np.full(len(p0),8),np.ones(len(p0))])
 return dict(type='wisp',pos=p0,normal=N0,index=np.vstack(f),uv=uv0,tar=[0,0,0],info=info,
   blink=np.zeros_like(p0),joy=np.zeros_like(p0))

def frontal_locks(hair):
 # A softly broken hem on the café fringe. Emit small clusters along the
 # actual curved edge of the fitted cut, with layered narrower filaments.
 idx=hair['index'];points=hair['pos'];uv=hair['uv'];normal=hair['normal']
 surface=points*1000
 grid=np.linspace(-64.,34.,43)
 outline=[]
 cloud=surface[idx]
 for x in grid:
  # Intersections of a vertical section with all edges near the fringe.
  a=cloud.reshape(-1,3);b=np.roll(cloud,-1,axis=1).reshape(-1,3)
  chosen=(a[:,0]<=x)&(b[:,0]>=x)&(b[:,0]-a[:,0]>.006)
  a,b=a[chosen],b[chosen]
  edge=a+((x-a[:,0])/(b[:,0]-a[:,0]))[:,None]*(b-a)
  front=edge[(edge[:,2]>(.97*abs(x)+18 if x>20 else 41))&(edge[:,1]>-.1)]
  if len(front)<3:continue
  heel=front[np.argmin(front[:,1])]
  line=[x,heel[1],heel[2]]
  for lift in [8,17,25,42]:
   cover=front[:,2]-.52*abs(front[:,1]-(heel[1]+lift))
   line.append(max(cover.max(),heel[2]))
  outline.append(line)
 curve=np.asarray(outline)
 def sample(x,index):return np.interp(x,curve[:,0],curve[:,index])
 x0,x1=curve[0,0],curve[-1,0]
 rng=np.random.default_rng(8218)
 strands=[]
 for j,x in enumerate(np.linspace(x0+1.1,x1-4.7,25)):
  x+=rng.uniform(-2,2)
  width=rng.uniform(1.57,2.74)
  dip=rng.uniform(1.44,6.82)
  shift=4.+rng.uniform(.6,4.9)
  phase=rng.uniform(-1,1)
  for k,r in enumerate([1.,.461,.184]):
   tip=x+([.0,.76,-.46,.31][k])*width
   reach=dip+[.0,1.49,2.96][k]
   strands.append([tip,width*r,reach,shift+.567*k,phase,k])
 n=len(strands)
 attr=np.array(strands)
 x,width,reach,shift,phase,layer=attr.T
 rgb=rng.uniform(.933,1.08,n)
 anchor_x=np.clip(x+shift*.316,x0,x1)
 anchor_y=sample(anchor_x,1)+10.
 anchor_z=sample(anchor_x,4)
 anchors=np.column_stack([anchor_x,anchor_y,anchor_z])
 k=scipy.spatial.cKDTree(surface).query(anchors)[1]
 pos=[];tex=[];shade=[];normals=[];f=[]
 sections=9
 for j in range(sections+1):
  t=j/sections;fall=1.-t
  mid=x+shift*(1.12*fall**1.4+.087*np.sin(5.64*t+phase))-1.61*np.sin(4.07*fall)
  dy=24.*fall-reach*t**1.8
  edge=sample(mid,1)
  z=sample(mid,2)
  for i,(q,h) in enumerate(zip([8,17,25,42],[0.,8.,17.,25.])):
   z+=(sample(mid,3+i)-sample(mid,2+i))*np.clip((dy-h)/(q-h),0,1)
  z+=1.92*np.sin(2.913*t)-7.19*fall**3.7+layer*.317-.56*np.maximum(-dy,0)
  z+=.63*np.sin(6.81*t+phase)
  for side in [-1,0,1]:
   r=side*width*(1.117-.96*t**1.82)
   px=mid+r
   py=edge+dy+(sample(px,1)-edge)*(.97-.52*t)
   pz=z+.48*(sample(px,2)-sample(mid,2))+.306*(1-abs(side))
   pos.append(np.column_stack([px,py,pz])*.001)
   normals.append(norm(np.column_stack([px*.009+side*.16,.097-.362*t+.078*phase,np.ones(n)])))
   shade.append(rgb*(.984-.043*abs(side)-.036*fall))
   tex.append(uv[k])
  if j:
   for r in [0,1]:
    a=((j-1)*3+r)*n+np.arange(n)
    f.extend([np.column_stack([a,a+3*n,a+n]),np.column_stack([a+n,a+3*n,a+4*n])])
 v=np.vstack(pos);normal=np.vstack(normals)
 tags=np.column_stack([np.concatenate(shade),np.full(len(v),10),np.ones(len(v))])
 return dict(type='locks',pos=v,normal=normal,index=np.vstack(f),uv=np.vstack(tex),tar=[362,54,0],info=tags,
    blink=np.zeros_like(v),joy=np.zeros_like(v))

def head(i):
 skin,shape,r,hair,eye,brow,scale=profiles[i]
 b=B+target(shape)*r+(.528 if i==5 else .473 if i in (3,9) else .27)*JOY
 if i==8:b+=target("caucasian-female-young")*.539
 if i==4:b+=target('caucasian-male-old')*.245
 q=joint('l-eye',b)
 center=np.array([0.,q[1],q[2]-.66])
 collar=smooth((6.23-B[:,1])/.39)*smooth((B[:,1]-5.27)/.365)
 b[:,0]*=1.-.38*collar
 b[:,1]-=.30*collar
 b[:,2]=b[:,2]*(1.-.44*collar)+.44*collar*(q[2]-.987)
 if i==8:
  # Keep the submandibular contour continuous into the neck in a low 3/4 view.
  # Weight in model space so chart boundaries and the jaw move as one surface.
  x,y,zloc=((b-center)*scale).T
  side=np.abs(x)
  angle=smooth((.046-zloc)/.029)*smooth((zloc+.038)/.039)
  ease=np.exp(-((y+.109)/.027)**2)
  yjaw=smooth((-y-.069)/.033)*(1.-smooth((-y-.112)/.025))
  fold=yjaw*smooth((zloc-.036)/.045)
  b[:,0]+=np.sign(x)*((.00367*angle*ease-.00193*fold)*smooth((side-.013)/.026))/scale
  b[:,1]+=.00321*fold/scale
  b[:,2]+=(.0028*angle*ease-.0026*fold)/scale
 if i in (5,3,9):
  # Raise the mouth corners gently and relax the inner end of the brows. Keep the
  # mentolabial groove under the lower lip while rounding the jaw and tapering the neck.
  x,y,z=((b-center)*scale).T
  side=np.abs(x)
  lift=np.exp(-((side-.026)/.015)**2-((y+.066)/.019)**2)*smooth((z-.044)/.027)
  b[:,1]+=(.00282 if i==5 else .00169)*lift*(1.+2.41*x)/scale
  b[:,2]+=.00128*lift/scale
  if i==5:
   edge=smooth((-y-.078)/.038)*smooth((y+.164)/.038)*smooth((z+.012)/.046)
   jaw=smooth((-y-.061)/.034)*smooth((y+.151)/.052)*smooth((z+.009)/.048)
   b[:,1]+=edge*(.0087+.0021*smooth((side-.017)/.042))/scale
   b[:,0]*=1.-.037*jaw-.083*smooth((-y-.103)/.049)
   hyoid=smooth((-y-.091)/.029)*smooth((y+.168)/.032)*smooth((.069-z)/.027)*smooth((z+.012)/.039)
   b[:,2]-=.0063*hyoid/scale
   b[:,2]+=.00147*jaw*smooth((z-.072)/.019)/scale
   # Cold cheek lift. This changes cheeks and eyelids and leaves the irises in their sockets.
   b[:,2]+=.00177*np.exp(-((side-.043)/.021)**2-((y+.032)/.022)**2)*smooth((z-.031)/.04)/scale
 parts=[]
 atlas=Image.new('RGBA',(1024,1024),(122,81,56,255))
 def attach(kind,v,f,uv,tar,subrect,m=None,j=None,shade=None,factor=1):
  u,k,g,h=subrect
  p=(v-center)*scale
  assert abs(p[np.unique(f[:,:,0])]).max()<.2621
  n=bodyNormals if kind in ('face','neck') else normals(p,f[:,:,0])
  if shade is None:shade=np.full(len(p),1.)
  vtx,idx=np.unique(f.reshape(-1,2),axis=0,return_inverse=True)
  vi,ui=vtx.T
  uv1=np.clip(uv[ui],.001,.999)
  xy=np.stack([(u+g*uv1[:,0])/1024,1-(k+h*(1-uv1[:,1]))/1024],axis=1)
  idd={'face':0,'eye':1,'hair':2,'brow':3,'lash':4,'neck':5,'mouth':6,'socket':7}[kind]
  attrs=np.column_stack([shade[vi],np.full(len(vi),idd),np.full(len(vi),factor)])
  parts.append(dict(type=kind,pos=p[vi],normal=n[vi],index=idx.reshape(-1,3),uv=xy,tar=tar,info=attrs,
   blink=np.zeros_like(p[vi]) if m is None else m[vi]*scale,joy=np.zeros_like(p[vi]) if j is None else j[vi]*scale))
 def paste(im,x,y,w,h):
  atlas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
  return x,y,w,h
 f=G['body']; f=f[B[f[:,:,0],1].max(1)>5.8];uv=T[f[:,:,1]].mean(1)
 sel=(uv[:,0]>.63)&(uv[:,1]>.146)
 face=f[sel]
 s=tex('skins/'+skin);w,h=s.size
 x1=.637;x2=.999;y1=.146;y2=.825
 skinTex=s.crop(tuple(round(t) for t in [x1*w,(1-y2)*h,x2*w,(1-y1)*h]))
 skinTex=skinTex.filter(ImageFilter.UnsharpMask(radius=2.5,percent=47,threshold=3))
 uv0=(T-[x1,y1])/[x2-x1,y2-y1]
 v=(b-center)*scale
 bodyNormals=normals(b,f[:,:,0])
 # AO only evaluates surface vertices close to the head.
 vf,ret=np.unique(f[:,:,0],return_inverse=True)
 occ=np.ones(len(b));occ[vf]=ao(v[vf],ret.reshape(-1,3),.035)
 occ*=1-.32*smooth((.048-v[:,2])/.065)*smooth((.055-v[:,1])/.16)
 occ*=1-.14*smooth((v[:,1]-.033)/.068)
 attach('face',b,face,uv0,[1800,470,132],paste(skinTex,0,0,536,1024),BLINK,JOY,occ)
 neckTex=s.crop((int(.252*w),int(.023*h),int(.51*w),int(.133*h)))
 attach('neck',b,f[uv[:,1]>.83],(T-[.252,.867])/[.258,.11],[143,42,16],paste(neckTex,544,854,343,162),BLINK,JOY,occ)
 for ty,sel,col,tar in [('mouth',uv[:,1]<.146,(69,20,23,255),[24,0,0]),('socket',uv[:,0]<.155,(74,49,48,255),[60,0,0])]:
  x0={'mouth':906,'socket':969}[ty]
  if ty=='neck':
   sm=np.array(skinTex)
   col=tuple((np.mean(sm[480:536,238:290],axis=(0,1))*[.93,.89,.9,1.]).astype(int))
  stamp=Image.new('RGBA',(32,32),col)
  attach(ty,b,f[sel],T,tar,paste(stamp,x0,970,46,46),BLINK,JOY,occ)
 desc=[('eye','eyes/high-poly',f'eyes/materials/{eye}_eye.png',(544,500,242,242),[258,64,0]),
       ('lash','eyelashes/eyelashes01',None,(787,510,236,236),[58,0,0]),
       ('brow','eyebrows/eyebrow%03d'%brow,None,(548,752,472,96),[59,22,0]),
       ('hair','hair/'+hair,None,(544,0,480,494),[900,270,108])]
 for kind,model,img,rect,tar in desc:
  a=loadasset(model);v=fit(a,b);tri=a[2];uv=a[1]
  t=tex(img or model)
  m=np.zeros_like(v);j=np.zeros_like(v);shade=np.ones(len(v))
  if kind=='eye':
   # Duplicate layers in high poly eyes: retain the outer cornea, remap to actual limbus.
   test=uv[tri[:,:,1]].mean(1)
   tri=tri[(test[:,0]>.85)&(test[:,1]<.15)].copy()
   tri[:,:,1]=tri[:,:,0]
   dx=v[:,0]-np.sign(v[:,0])*(q[0]-.005)
   dy=v[:,1]-q[1]+.007
   uv=np.clip(np.stack([.294+2.21*dx,.293+2.21*dy],1),.024,.57)
   rgba=np.array(t)
   ux,uy=np.meshgrid(np.arange(t.width)/t.width,1.-np.arange(t.height)/t.height)
   radius=np.hypot(ux-.294,uy-.293)
   grey=rgba[:,:,:3].astype(float)
   darkness=1.-.462*(1.-smooth((radius-.065)/.059))
   darkness*=.36+.64*smooth((radius-.037)/.013)
   rgba[:,:,:3]=(grey*darkness[:,:,None]).astype('uint8')
   t=Image.fromarray(rgba)
   shade=1.-.492*smooth((abs(dx)-.038)/.109)-.194*smooth((abs(dy)-.016)/.089)
  if kind=='hair':
   if i in (1,8,9):
    # Push the part back from the eye on the near side, keep triangular locks at the temples.
    w=smooth(((v[:,2]-q[2])+.39)/.38)*smooth((.792-abs(v[:,0]))/.22)*smooth((q[1]+.921-v[:,1])/.541)
    v[:,1]+=w*(.214 if i!=9 else .253)
    v[:,1]-=.068*smooth((v[:,2]-q[2])/.21)*smooth((v[:,1]-q[1])/.36)
    v[:,2]-=w*.012
    front=smooth((v[:,2]-q[2]+.18)/.26)*smooth((.69-abs(v[:,0]))/.28)
    v[:,2]-=front*.002
    v[:,1]-=smooth((v[:,1]-q[1]-.451)/.24)*.031*front
   if i==8:
    x,y,zloc=((v-center)*scale).T
    front=smooth((zloc-.017)/.042)
    cheek=smooth((.072-np.abs(x))/.011)
    fringe=front*cheek*(1.-smooth((y-.028)/.044))
    chisel=.00227*np.sin(183*x-19*y)+.00164*np.sin(376*x+.7)
    v[:,1]+=(.0089*(1.-smooth((x-.011)/.043))+chisel)*fringe/scale
    # Trim the dome. Keep the volume over the swept side of the parting.
    crest=smooth((y-.041)/.062)
    ridge=front*cheek*smooth((y-.019)/.023)
    v[:,2]-=ridge*((1.-crest)*(.0016+.00112*np.cos(x*226+13*y))-.0026*crest)/scale
    v[:,1]+=crest*(.0020*np.cos(61*x+13*zloc)+.00287)/scale
    v[:,0]+=np.sin(92*zloc+11*y)*.0019*smooth((np.abs(x)-.048)/.05)/scale
   if i==3:
    # Distribute coils in the crown and lower sides, narrower at the ears.
    x,y,z=((v-q)+[q[0],0.,.66]).T
    angle=np.arctan2(x,z)
    bend=.039*np.sin(4*angle+.93*y)+.021*np.sin(7.41*y-5*angle)+.017*np.sin(angle*15)
    # The two continuous hair shells already form the volume. Remove detached sheets
    # and let the strands grow tangent to the deformed scalp at seeded surface points.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    index=tri[:,:,0]
    graph=coo_matrix((np.ones(len(index)*2),(np.tile(index[:,0],2),np.hstack([index[:,1],index[:,2]]))),shape=(len(v),len(v)))
    count,group=connected_components(graph,directed=False)
    tri=tri[np.bincount(group)[group[tri[:,0,0]]]>26]
    v[:,0]*=.946+bend
    v[:,1]-=.106*smooth((y-.66)/.74)
    v[:,2]+=.17*bend
    arr=np.array(t)
    arr[:,:,:3]=np.clip(arr[:,:,:3]*np.array([.934,.881,.768])+[34,23,17],0,255)
    t=Image.fromarray(arr)
   if i==9:
    # A layered bob curls over the temples, with an open diagonal fringe above both pupils.
    x,y,z=(v-[0.,q[1],q[2]-.66]).T
    region=smooth((z-.327)/.273)*smooth((.93-np.abs(x))/.18)
    arch=.259+.122*x+.086*np.cos(4.8*x)
    lift=np.logaddexp(0.,(arch-y)*10.7)/10.7
    v[:,1]+=lift*region
    v[:,2]-=.049*lift*region
    curl=smooth((.36-y)/.71)
    v[:,0]+=.023*np.sin(y*11+z*3)+curl*np.sign(x)*np.cos(5.6*y-.63)*.063
    v[:,1]-=curl*(.179*np.sin(3.11*z+1.37*x)+.062*np.sin(8.331*z+5.43*x))
    v[:,2]+=.081*curl*np.cos(2.15*y+1.77*x)
    temple=smooth((abs(x)-.526)/.22)*smooth((z-.11)/.31)*smooth((.025-y)/.21)
    v[:,1]+=temple*(.126*np.sin(12.3*z+7.17*x)-.058)
    v[:,2]+=.127*temple*np.sin(6.62*y+3.7*x)
    v[:,0]+=.09*np.sign(x)*temple*smooth((-y-.11)/.28)
    v[:,1]-=.134*np.sin(x*5.03+z*6.11)*smooth((z-.51)/.29)*smooth((y-.123)/.24)
    arr=np.array(t)
    arr[:,:,:3]=np.clip(arr[:,:,:3]*np.array([.301,.245,.221])+[11,8,7],0,255)
    t=Image.fromarray(arr)
   if i in (2,6):
    v[:,1]+=smooth((q[1]-v[:,1]-1.4)/1.2)*.172
    v[:,2]-=smooth((q[1]-v[:,1]-.7)/1.3)*.49
   # Cool highlights are preserved by the shader. Convert silver dye and separate parting.
   if i==4:
    arr=np.array(t)
    arr[:,:,:3]=(arr[:,:,:3]*np.array([.51,.473,.428])+18).astype('uint8')
    t=Image.fromarray(arr)
   if i in (6,8):
    arr=np.array(t)
    arr[:,:,:3]=(arr[:,:,:3]*np.array([.672,.591,.513]) + (29 if i==8 else 2)).astype('uint8')
    t=Image.fromarray(arr)
   if i==5:
    arr=np.array(t)
    grey=np.mean(arr[:,:,:3],axis=2,keepdims=True)
    arr[:,:,:3]=np.clip((.24*arr[:,:,:3]+.76*grey)*np.array([.949,.874,.827])+[54,51,47],0,255)
    v[:,1]+=.039*np.sin(7.697*v[:,0]+4.425*v[:,2])+.021*np.sin(19.66*v[:,0])
    # Grey hair going into a tight wool cap should flatten along the skin
    # at the temples. Tuck the very tip just under the hairline.
    local=(v-center)*scale
    x,y,zloc=local.T
    sink=smooth((np.abs(x)-.049)/.016)*smooth((zloc+.003)/.019)*smooth((.022-y)/.021)
    v[:,0]-=np.sign(x)*sink*(.0107/scale)
    t=Image.fromarray(arr)
   shade=1-.32*smooth(((q[1]-v[:,1])+.19)/1.33)
  if kind in ('brow','lash'):
   nearest=scipy.spatial.cKDTree(b[np.unique(face[:,:,0])]).query(v)[1]
   im=np.unique(face[:,:,0])[nearest]
   if kind=='lash':
    m=BLINK[im]
    v[:,2]-=.003
   else:
    j=JOY[im]
    v[:,1]=np.mean(v[:,1])+.92*(v[:,1]-np.mean(v[:,1]))
    if i in (3,5,9):
     inside=smooth((.442-np.abs(v[:,0]))/.287)
     delta=.055 if i==3 else .028 if i==9 else .013
     v[:,1]+=delta*inside-.013*(1.-inside)
     v[:,1]+=.0071*np.sin(v[:,0]*7.34+.33)
    points=b[np.unique(face[:,:,0])]
    points=points[(points[:,2]>q[2]-.511)&(abs(points[:,0])<.713)]
    zz=LinearNDInterpolator(points[:,:2],points[:,2])(v[:,:2])
    v[:,2]=np.where(np.isnan(zz),v[:,2],zz)+.0072
    bake_brows(atlas,(uv,tri),b,face,uv0,v,t,i in [2,3,4,9])
    continue
  attach(kind,v,tri,uv,tar,paste(t,*rect),m,j,shade)
 hairPart=parts[-1]
 if i==8:parts.append(feather(parts,atlas,i))
 parts.append(wisps(hairPart,atlas,i))
 if i==8:parts.append(frontal_locks(hairPart))
 parts.append(vellus(parts[0],i))
 info=np.vstack([diffusion_field(a) for a in parts])
 simp=simplify(parts)
 for item,s in zip(parts,simp):item['simplified']=s
 total=np.cumsum([0]+[len(item['pos']) for item in parts[:-1]])
 def arr(key):return np.concatenate([a[key] for a in parts])
 def idx(j):
  return np.concatenate([off+(q['index'] if not j else q['simplified'][j-1]) for off,q in zip(total,parts)]).astype('uint16')
 # Keep a compact sparse delta set for eyelids, cheeks and lips.
 def sparse(key):
  e=arr(key);sel=np.where(np.linalg.norm(e,axis=1)>.00012)[0]
  return [b64(sel),b64(e[sel],'int8',7500)]
 out=dict(scatter=b64(info,"int8",127),p=b64(arr('pos'),'int16',125000),n=b64(arr('normal'),'int8',127),u=b64(arr('uv'),'uint16',65535),a=b64(arr('info')[:,0],'uint8',255),k=b64(arr('info')[:,1],'uint8'),b=sparse('blink'),j=sparse('joy'),i=[b64(idx(level)) for level in range(4)],t=webimage(atlas if i<6 else atlas.resize((768,768),Image.Resampling.LANCZOS),90))
 print(i,len(arr('pos')),np.round([v.min(0),v.max(0)],2),[len(idx(level)) for level in range(4)],len(json.dumps(out)),flush=True)
 return out
if __name__=='__main__':
 for x in (map(int,sys.argv[1:]) if sys.argv[1:] else range(len(profiles))):
  P('face%d.json'%x).write_text(json.dumps(head(x),separators=(',',':')))
