"""Detached cloud sleeves with gathered tops, recessed cuffs, narrow
embroidery, split flutes and independent secondary bones."""
group('08   Dress  /  cloud sleeves')
def wrap_sleeve(s,a):
 # u starts on the front of the forearm. v travels from shoulder to wrist.
 b=bone('Sleeve 1'+a,(146*s,-1,249),(164*s,3,187),'Forearm'+a,(0,-1,0))
 b2=bone('Sleeve 2'+a,(164*s,3,187),(190*s,12,122),b,(0,-1,0),True)
 def sw(p):
  if p.z<270:return {'Forearm'+a:1}
  # Weight by distance along the hinge, not by global Z across the cuff.
  delta=(p-V((s*89,-6,315))).dot(V((s*.498,-.074,-.864)))
  return between(delta,-21,21,'Upper arm'+a,'Forearm'+a)
 def site(z,theta,extra,slant=0.):
  C,U,B,T,r,d=armsection(s,z)
  vec=U*sin(theta)-B*cos(theta)
  return C+U*((r+extra)*sin(theta))-B*((d+extra)*cos(theta))+T*slant,vec
 # Puff with compression at top elastic and a double bias casing below.
 profile=[(343,6.8),(341,6.05),(338,4.46),(335,4.0),(333,5.5),(330,6.4),(327,6.5),(324,4.4),(322,3.4),(320,3.1),(318,5.24),(316,6.44),(312,7.01),(308,6.1),(305,4.1),(303,3.18),(300,3.78),(296,4.7)]
 n=72
 shell=[];inside=[];colors=[]
 for z,r in spline(profile,2):
  row=[];inkrow=[];reverse=[]
  for i in range(n):
   th=2*pi*i/n
   near=S((z-335)/7)
   u=sin(12*th+.018*z);w=sin(th*7+.17*z)
   f=r+.59*w+.44*u+near*.88*sin(9*th+1.1)
   loc,vec=site(z,th,f,near*2.24*sin(12*th+1)+.73*sin(3*th+2.3))
   row.append(loc);reverse.append(loc-.93*vec)
   shade=8+18*S((.51-w)*1.42)*S(u+.67)+6*sin(.35*z)-5*sin(th)
   shade+=19*S((-cos(th)+.02)*.95)+14*S(-sin(th))
   shade+=34*exp(-((z-320)/2.02)**2)+25*exp(-((z-303)/1.64)**2)
   inkrow.append(silk(shade))
  shell.append(row);inside.append(reverse);colors.append(inkrow)
 ob=weave('Sleeve • gathers'+a,shell,inside,np.array(colors),sw,lilac,w=1.46,ink=1)
 for j in (0,18,30):
  stitch('Sleeve • piping'+a,shell[j],1.23 if j==0 else .89,silver,sw,n=7,loop=True,w=.49,ink=2)
 for i in range(12):
  point=shell[17][(6*i+1)%n]
  p,vec=site(321,(6*i+1)*pi/36,4.41)
  u=vec.cross(V((s*.5,0,-.87))).normalized();h=vec.cross(u)
  stone('Sleeve • lace stud'+a,p,u,h,vec,2.2,sw)
 # The trumpet flares unequally. A raised outside lip reveals the curved
 # fingertips from the side, a longer field on the rear supports the ruffle.
 N=96
 th,v=swatch(N,39)
 f=np.cos(th);l=np.sin(th)
 scallop=(1-np.cos(10*th+.44))*.5
 low=250.+6.1*l+3.1*np.sin(2*th-.81)+2.13*scallop-6.35*sm(-f+.11)
 low+=4.5*sm(f)*sm(.55-l)
 height=297+(low-297)*v
 # Stop tilting the last cuff edge before the elbow, avoiding creases in relief.
 weights=sm(v);C0=np.array(armsection(s,297)[0])
 flare=v**1.57
 # A near circular opening keeps the hand free in flexion.
 centerx=np.interp(height,armway[::-1,2],armway[::-1,0])+np.maximum(0,244-height)*.18
 centery=np.interp(height,armway[::-1,2],armway[::-1,1])-np.maximum(0,244-height)*.08
 bend=np.radians(27.-v*22)
 tilt=sm((1-v)/.85)
 # Larger flutes toward the seam, clearance preserved on the inside.
 w=np.sin(th*7+.8*np.cos(v*5+th*2))-.34*np.cos(14*th+.18)
 k=1.24+v*2.73
 rad=20.79+11.67*flare+4.1*sm(-f+.06)*v+1.15*np.sin(4*v*pi+th*3)+k*w
 rad+=4.46*sm(l)*flare
 rad-=5.3*sm(-l)*flare
 rad+=5.20*sm(f)*flare
 rad+=1.45*(1-v)**3
 def bellpoints(r):
  return np.stack([s*(centerx+np.cos(bend)*l*r+.014*f*r),centery-f*r*(.985+.095*v),height+tilt*(np.sin(bend)*l*r+.195*f*r)],axis=-1)
 P=bellpoints(rad)
 # The top seam dives under the smocked elastic.
 shadow=6.3+6.6*np.cos(th*5+v*1.7)+10*sm(-l)+10*sm(-f+.3)+18*sm(.22-w)
 shadow+=31*sm((v-.934)/.066)+7*sm((np.sin(4*th+v*2+.6)-.6)*4)
 shadow+=11*sm((v-.71)/.15)*np.cos(14*th+1.25)
 shadow+=16*np.exp(-((v-.86-.025*np.sin(11*th))/.019)**2)
 rev=silk(33.+13*sm(.32-w)+17*sm(.19-l)+6*np.sin(3*th-v))
 weave('Sleeve • open bell'+a,P,bellpoints(rad-1.06),silk(shadow),sw,rev,w=1.44,ink=0)
 stitch('Sleeve • wrist edge'+a,P[-1],.85,silver,sw,loop=True,w=.39,ink=2)
 for k in range(2):
  line=[]
  for i in range(N):
   theta=2*pi*i/N
   pos=sample_grid(P,i/(N-1),.831+.051*k+.041*sin(theta*6-.26))
   line.append(pos+V((s*sin(theta),-cos(theta),0))*.51)
  stitch('Sleeve • jacquard'+a,line,.68,'dac3eb',sw,n=6,loop=True)
 for i in range(0,N,8):
  theta=i*2*pi/N;f0=V((s*sin(theta),-cos(theta),0))
  c=sample_grid(P,i/(N-1),.699+.04*cos(3*theta))+f0*.95
  u,leaf_v,_=axes(f0)
  stone('Sleeve • leaf'+a,c,u,leaf_v*1.56,f0,3.08,sw,3)
 pos=sample_grid(P,.182,.62)
 normal=V((.8*s,-.59,.18)).normalized()
 braid('Knot • bell'+a,pos+normal*4.84,16.25,'Forearm'+a,normal,angle=s*.18,fine=True)
 def hanging(p):
  k=p.z+.212*(p.y+8.)
  return chain(k,[(131.,b2),(206.,b)])
 # A tucked, asymmetric hanging panel. There is an air gap between hand,
 # skirt and outside return even when viewed edge-on.
 u,v=swatch(52,39,us=np.linspace(0,1,52))
 phase=u*pi*4+.7*sin(3.2*s)+np.cos(7*v+1.18)*1.1
 groove=np.sin(phase)-.37*np.cos(2*phase)
 y0=-9+17*u
 x0=154-14*u-1.15*u*u
 z0=251.2-3.25*u
 v0=sm(v)
 x1=207-32.0*u+9.7*np.sin(8*u-.72)
 y1=-66+94*u+8.4*np.sin(4*pi*u+.22)
 z1=154-56*u+11.26*np.sin(11*u+1.11)
 x=x0+(x1-x0)*v+v0*6.*groove+12.*v0*sm(u*1.5)+7.8*np.sin(3.72*pi*v)*np.sin(pi*v)-10.82*np.sin(pi*v)
 y=y0+(y1-y0)*v+4.71*groove*v0+3.*np.sin(11*v+u*.3)
 z=z0+(z1-z0)*v+2.63*np.cos(u*19+.41)*sm((v-.83)/.17)
 pp=np.stack([s*x,y,z],axis=-1)
 shade=11+22*sm((.07-groove)*1.44)+9*np.cos(u*10+v*3)+15*sm(u*1.02)+21*sm((v-.9)/.063)
 shade+=14*sm((np.cos(v*17+u*2.4)-.38)*.87)+6*sm((np.cos(u*22+v*5)-.49)*2)
 weave('Sleeve • falling silk'+a,pp,pp+[s*-.95,-.54,0],silk(shade),hanging,silk(5+25*sm(-groove)+10*u+14*sm(v-.38)+7*np.cos(u*13+v*5)),w=1.65,ink=0,closed=False)
 stitch('Sleeve • falling edge'+a,pp[-1],.88,silver,hanging,w=.53,ink=2)
 for k in (0,1):
  edge0=[sample_grid(pp,t,.86+.035*k+.013*sin(35*t))+V((-.69*s,-.67,0)) for t in np.linspace(.01,.99,81)]
  stitch('Sleeve • lattice'+a,edge0,.73,'ddcaee',hanging,n=6)
 pp0=sample_grid(pp,.21,.722)
 nrm=V((-s*.68,-.74,.08)).normalized();u0,v0,_=axes(nrm)
 stone('Sleeve • cypress'+a,pp0+nrm*1.1,u0,v0*1.41,nrm,5.85,hanging,3)
 stone('Sleeve • stitch'+a,pp0+nrm*3.1,u0,v0*1.35,nrm,2.98,hanging,3)
for s,a in pair():wrap_sleeve(s,a)

def eased_bell(s,a):
 # Pose-space pattern correction. The edge of this split bell is pulled up
 # the forearm by its bias band as the hand is extended. All leaf inlays
 # and cords belong to the same cut, so they move with it.
 for o0 in parts:
  if not o0.name.endswith(a) and a+'.' not in o0.name:continue
  if not o0.name.startswith(('Sleeve • open bell','Sleeve • wrist edge','Sleeve • jacquard','Sleeve • leaf')):continue
  pts=vecs(o0.data).copy()
  x,y,z=pts.T.copy()
  f=sm((291.-z)/41)*sm((-y-11.)/31)
  pts+=np.outer(f,(-s*9.14,2.84,21.9))
  k0=addkey(o0,'Cuff • wrist clearance',pts)
  o0['Cuff hand']='Hand'+a
for s,a in pair():eased_bell(s,a)
