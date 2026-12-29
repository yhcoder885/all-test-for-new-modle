"""A continuous, relief-cut tail. A bent scale field is sampled inside the
arc-length parametrisation. Even the tiny scales at the tip are skinned."""
group('11   Dragon  /  imbricated tail')
tail_sections=[
(0,53,221,20,19),(0,67,218,24,21),(2,84,211,29,28),(12,109,192,39,44),
(27,134,169,50,56),(52,157,141,62,65),(84,181,113,69,69),(127,215,91,70,66),
(175,244,82,68,61),(220,270,85,63,57),(255,292,98,58,51),
(281,310,122,47,41),(294,327,151,31,28),(294,343,180,15,13),(281,359,205,.46,.45)]
class SectionCurve:
 # C2 cubic interpolation using distances between spine stations.
 def __init__(self,Q):
  q=np.array(Q,float)
  t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]
  self.t,self.q=t,q
  n=len(q)
  M=np.eye(n);B=np.zeros((n,q.shape[1]))
  for i in range(1,n-1):
   l=t[i]-t[i-1];r=t[i+1]-t[i]
   M[i,i-1]=l;M[i,i]=2*(l+r);M[i,i+1]=r
   B[i]=6*((q[i+1]-q[i])/r-(q[i]-q[i-1])/l)
  self.D=np.linalg.solve(M,B)
 def __call__(self,x):
  t,q,D=self.t,self.q,self.D
  i=np.clip(np.searchsorted(t,x)-1,0,len(t)-2)
  d=t[i+1]-t[i];a=((x-t[i])/d)[...,None];b=1-a;d=d[...,None]
  p=q[i]*b+q[i+1]*a+((b*b*b-b)*D[i]+(a*a*a-a)*D[i+1])*(d*d/6.)
  tangent=(q[i+1]-q[i])/d+((1-3*b*b)*D[i]+(3*a*a-1)*D[i+1])*(d/6.)
  return p,unit(tangent[...,:3])
tail_curve=SectionCurve(tail_sections)
tail_length=tail_curve.t[-1]
tail_stations=np.asarray([0,.115,.25,.399,.556,.70,.84,.934,1.])
points,_=tail_curve(tail_stations*tail_length)
tail_chain=[(10.,'Pelvis')]
for j in range(len(points)-1):
 a=bone('Tail.%02d'%(j+1),points[j,:3],points[j+1,:3],tail_chain[-1][1],(0,0,1),j>0)
 tail_chain.append(((tail_stations[j]*.53+tail_stations[j+1]*.47)*tail_length,a))
def tailfield():
 # Successive seams curve in opposite directions. Sampling at the seam
 # itself prevents the dark points from flickering with resolution.
 N=16;h=16;angles=np.arange(N*h)*2*pi/(N*h)
 borders=np.array([0,.046,.085,.125,.171,.223,.281,.342,.405,.467,.528,.587,.645,.703,.757,.808,.853,.895,.93,.958,.981,1])
 bands=len(borders)-1
 phi=N*angles
 metrics=[];shading=[];radiance=[]
 def seam(i):
  q=np.cos(phi+i*pi)
  if i==0 or i==bands:return np.full_like(q,borders[i])
  return borders[i]+(borders[i+1]-borders[i-1])*.5*(.26*q+.043*np.cos(phi*2)-.022+.035*np.cos(3*angles+i*.8))
 for i in range(bands):
  x=seam(i);y=seam(i+1)
  tooth=np.cos(phi+i*pi);crest=.5+.5*tooth
  for f in [0,.038,.108,.21,.34,.47,.59,.71,.84,.93,.977]:
   m=x+(y-x)*f
   metrics.append(m)
   # Gradual radial lift ending in a small hard lip; no flat decal.
   emphasis=.76+.24*np.cos(4*angles+.5*i)
   lift=sm(m*27)*sm((1.-m)*27)*(.62+np.sin(pi*f)*.61+1.72*sm((f-.25)/.67))*(.41+.59*crest)
   radiance.append(lift)
   edge=np.exp(-(f/.061)**2)
   cell=(1-crest)**7.3
   feather=2.1*np.cos(3*angles+i*.81)+2.8*np.cos(5*angles+.5*i)
   shading.append(3.6+feather+7.2*(1.-f)**2+edge*(23+79*cell)+18*cell*sm((.37-f)/.31)+8.2*(1.-crest)-5.4*sm((f-.48)/.41))
 metrics.append(np.ones_like(phi));radiance.append(np.zeros_like(phi));shading.append(4+np.sin(phi))
 dist=np.array(metrics)*tail_length
 assert np.all(np.diff(dist,axis=0)>0)
 base,T=tail_curve(dist)
 # Parallel frame through the upward curl, with the roll prevented
 # from flipping at the near-vertical portion of the centreline.
 guide=np.array([.516,-.857,0.])
 start=unit(np.stack([T[...,1],-T[...,0],np.zeros_like(dist)],axis=-1))
 m=sm((dist-151)/145)[...,None]
 a=start*(1.-m)+m*guide
 U=unit(a-T*np.sum(a*T,axis=-1,keepdims=True))
 B=np.cross(U,T)
 Q=np.cos(angles);H=np.sin(angles)
 # Q=1 points towards the outer, right silhouette. H=1 points dorsally.
 shift=np.array(radiance)*.359*sm((base[...,3]-3)/44)
 du=(base[...,3]+shift)*Q;dv=(base[...,4]+shift)*H
 P=base[...,:3]+U*du[...,None]+B*dv[...,None]
 N=U*Q[...,None]+B*H[...,None]
 pigment=np.array(shading)+10*sm((-.16-N[...,2])/.8)+22.2*sm((.12-N[...,2])/.95)
 pigment+=13*sm((119.-dist)/110)+8*sm((-N[...,0]+.71)/1.71)
 pigment+=10*sm((dist/tail_length-.53)/.55)-8*sm((N[...,2]+.27)/.92)
 pigment+=4.8*np.sin(4*angles+dist*.013)
 pigment+=8*sm((.14-N[...,2])/.28)*sm(N[...,0]+.6)
 pigment-=3.7*sm((N[...,1]+.36)/1.3)
 pigment+=8*sm((.04-N[...,2])/.09)+6*sm((-.46-N[...,2])/.15)
 pigment*=.87+.13*sm((base[...,3]-8.)/16)
 col=silk(pigment,(.80,1.,.275))
 # Reuse a millimetre palette of weight sets along the spine.
 quant=8;lookup=[chain(i/quant,tail_chain) for i in range(int(tail_length*quant)+2)]
 weights0=[lookup[i] for i in np.rint(dist.ravel()*quant).astype(int)]
 ob=grid('Tail • carved pearl scales',P,col,weights0,w=1.62,ink=2)
 attr(ob.data,'Arc length',dist.ravel()/tail_length)
 ob['Pattern']='16 x 21 alternating cusps, relief fitted to every row of the skin'
 return ob
tailmesh=tailfield()
# Padded root ferrule on the back of the bodice. The seat sinks into a
# narrow fixed attachment zone, the moving tail is clear of the lining.
oval('Mount • tail seat',(0,48.2,221),(27.17,12.6,25.43),ivory,'Pelvis',n=44,res=21,w=.96,ink=2)
stitch('Mount • tail seam',[(23.62*sin(t),54.6,221+21.1*cos(t)) for t in np.arange(64)*pi/32],1.63,silver,'Pelvis',loop=True,w=.52,ink=2)
