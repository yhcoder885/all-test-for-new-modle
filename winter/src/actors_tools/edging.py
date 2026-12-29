from charts import sector,grow
from geometry import *
from scipy import ndimage as nd
def feather(parts,atlas,profile):
 hair=parts[-1];face=parts[0]
 P,N,U=hair['pos'],hair['normal'],hair['uv']
 sf=sector(face['pos'],face['index'])
 sh=sector(P,hair['index'],U,np.asarray(atlas))
 skin=nd.gaussian_filter(grow(sf),1.7)
 locks=nd.gaussian_filter(grow(sh),2.1)
 if profile==8:
  plus=np.where((sf<0)|(sh>=sf-.413),1.,0.)
  cover=(sf>0)&(sh>0)&(plus>.8);mask=cover.astype(float)
  dist=nd.distance_transform_edt(~cover)*.5
  xyz=face['pos']
  yy=xyz[:,1]*1000
  xx=np.arctan2(xyz[:,0],xyz[:,2]+.017)*100.
  sample=lambda f:nd.map_coordinates(f,[(yy+97)*2,xx*2+560],order=1,mode='nearest')
  edge=sample(dist)
  face['info'][:,0]*=1.-.392*np.exp(-.00874*edge**2)*np.clip((yy+33)/26,0,1)
 rng=np.random.default_rng(523+profile)
 pointShade=np.asarray(atlas)
 x,y=np.clip((U*1024).astype(int),0,1023).T
 texel=pointShade[1023-y,x]
 selected=(texel[:,3]>239)&(P[:,1]>.024)&(P[:,1]<.101)
 if profile==8:selected&=(texel[:,0]>55)&(texel[:,0]<124)
 candidates=np.flatnonzero(selected)
 if not len(candidates):candidates=np.flatnonzero(texel[:,3]>201)
 def sample(field,x,y):
  return nd.map_coordinates(field,[(y+97)*2-.5,x*2+559.5],order=1,mode='nearest')
 strokes=[]
 for s in [-1,1]:
  high=78 if s>0 else 38
  Y=np.arange(-4,high+3)
  edge=[]
  for yy in Y:
   x=np.arange(49.,123.,.5)
   if yy>39:x=np.arange(51.,108.,.5)
   if yy<10:x=np.arange(78.,111.,.5)
   if s<0:x=np.arange(67.,113.,.5)
   occ=sample(mask,s*x,np.full(len(x),yy))>.5
   last=x[~occ]
   edge.append(last.max() if len(last) else x.min())
  outline=nd.gaussian_filter1d(np.array(edge),1.126)
  def guide(y):return np.interp(y,Y,outline)
  for j,level in enumerate(np.linspace(3.,high-1.,22 if s>0 else 11)):
   y=level+rng.uniform(-2.,2.)
   side=(y<13)
   tilt=rng.uniform(.9,2.6)
   clump=rng.uniform(.54,1.45)
   shape=rng.normal(0,1.)
   bend=rng.uniform(-4.56,3.45)
   h=y+rng.uniform(13,27)
   x=guide(y)+rng.uniform(4.11,10.53)
   dx=guide(y)-rng.uniform(-.644,3.11)
   dy=y-rng.uniform(1.1,4.87)
   if y>61:
     h=y+rng.uniform(6.65,19.4)
     dy=y-rng.uniform(.217,5.17)
     x+=rng.uniform(3.36,8.46)
     dx-=rng.uniform(.366,4.25)
   if side:
     dy+=rng.uniform(-3.7,2.1)
     x+=rng.uniform(-2.11,7.1)
     dx=guide(y)-rng.uniform(1.,4.)
   for k,w in enumerate([1.,.496,.215,.137]):
    if k and k>1 and rng.uniform()<.22: continue
    a,b=rng.normal(0,[1.96,1.18])
    strokes.append([x*s,h,(dx+a)*s,dy+b-k*.69,clump*w,(bend-.84*k)*s,shape,.13*k,tilt])
  for j in range(8):
   x=rng.uniform(102,122)
   h=rng.uniform(17.14,39.)
   dx=rng.uniform(93.,105.8)
   y=rng.uniform(-25.,-3.0)
   bend=rng.uniform(-6.23,-1.79)
   for k,w in enumerate([1.,.321,.121]):
    strokes.append([s*x,h,s*(dx+rng.uniform(-1.3,2.28)),y-.71*k,rng.uniform(.773,1.79)*w,s*bend,rng.uniform(.36,.576),.18*k,1.7])
  if s==1:
   for j in range(14):
    x=rng.uniform(28.,41.)
    h=rng.uniform(72.,88.)
    dx=rng.uniform(19.,32.)
    y=rng.uniform(47.,63.)
    for k,r in enumerate([1.,.274,.134]):
     strokes.append([x,h,dx+k*1.1,y-k*1.84,r*rng.uniform(.73,1.49),rng.uniform(-1,4),rng.uniform(-.814,.414),.29*k,2.11])
 n=len(strokes)
 x0,y0,x1,y1,width,bend,theta,layer,tilt=np.array(strokes).T
 rgb=np.clip(rng.normal(.934,.096,n),.743,1.)
 zf=rng.uniform(.337,.814,n)
 colors=U[rng.choice(candidates,n)]
 def arc(t):
  px=x0+(x1-x0)*t+bend*np.sin(np.pi*t)+theta*.746*np.sin(8*t)
  py=y0+(y1-y0)*t+1.35*np.sin(5.43*t+theta)
  return px,py
 verts=[];ns=[];uv=[];info=[];idx=[]
 for j,t in enumerate(np.linspace(0,1,7)):
  x,y=arc(t);x2,y2=arc(t+.01)
  d=np.hypot(x2-x,y2-y)+.00001
  for r in [-1.,1.]:
   spread=.862+.14*np.sin(t*np.pi)-.825*t**1.49
   px=x+r*width*spread*(y-y2)/d
   py=y+r*width*spread*(x2-x)/d
   f=sample(skin,px,py);g=sample(locks,px,py)
   # Intermediate shaft starts under the bulk hair then slips over the temple.
   depth=np.clip(g-f,.03,7.93)
   nearest=sample(dist,px,py)
   depth*=np.exp(-.213*nearest)
   gap=.59+1.242*np.sin(t*np.pi)+layer-5.84*(1.-t)**4
   radius=f+depth+gap+.57*np.sin(4*t+theta)
   a=px*.01
   verts.append(np.column_stack([np.sin(a)*radius,py,np.cos(a)*radius-17])*.001)
   ns.append(norm(np.column_stack([np.sin(a)+r*.142,.93*(py*.008-.226),np.cos(a)+.448-r*.056])))
   uv.append(colors)
   info.append(np.clip(t*.975+.072*(rgb-.934),.005,.99))
  if j:
   a=(j-1)*2*n+np.arange(n)
   idx.extend([np.column_stack([a,a+2*n,a+n]),np.column_stack([a+n,a+2*n,a+3*n])])
 v=np.vstack(verts);nm=np.vstack(ns)
 meta=np.column_stack([np.concatenate(info),np.full(len(v),9),np.ones(len(v))])
 return dict(type='fuzz',pos=v,normal=nm,index=np.vstack(idx),uv=np.vstack(uv),tar=[468,49,0],info=meta,blink=np.zeros_like(v),joy=np.zeros_like(v))
