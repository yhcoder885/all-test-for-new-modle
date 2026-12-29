"""A continuous two-sided patagium with integral, raised digital rays.
No coincident cards, alpha sorting, or visibility/angle drivers."""
group('10   Dragon  /  patagium')
wing_parts={}
wing_sections=[
 (23,43,336),(41,45,331),(69,48,322),(95,49,319),(122,46,322),(139,38,326),(152,30,332),(161,25,345),(169,23,366),(173,23,372),(179,24,371),(192,26,366),(207,32,358),(222,38,349),(236,49,340),(251,63,327),(262,79,316),(273,100,301),(282,122,286),(288,149,273),(291,171,255)]
wing_path=spline(wing_sections,12)
wing_cusps=[(23,321,4),(100,289,10),(150,281,16),(198,269.8,34),(291,253,0)]
def wingbounds(x):
 y=np.interp(x,wing_path[:,0],wing_path[:,1]);z=np.interp(x,wing_path[:,0],wing_path[:,2])
 lower=np.zeros_like(x)
 for j in range(len(wing_cusps)-1):
  x0,b,r=wing_cusps[j];x1,c,_=wing_cusps[j+1]
  v=np.clip((x-x0)/(x1-x0),0,1)
  f=b+(c-b)*v+r*np.maximum(0,np.sin(pi*v))**(.68 if j else 1.7)
  if j==3:f+=5.74*np.sin(2*pi*v)
  lower=np.where((x>=x0)&(x<=x1),f,lower)
 return y,z,np.minimum(z-1.2,lower)
def wing(s,a):
 root=bone('Wing base'+a,(s*23,43,330),(s*109,48,315),'Chest',(0,-1,0))
 mid=bone('Wing wrist'+a,(s*109,48,315),(s*172,23,369),root,(0,-1,0),True)
 out=bone('Wing fan'+a,(s*172,23,369),(s*291,171,254),mid,(0,-1,0),True)
 def bind(p):
  return chain(abs(p.x),[(26,'Chest'),(55,root),(82,root),(129,mid),(156,mid),(203,out)])
 u,v=swatch(207,44,us=np.unique(np.r_[np.linspace(23,291,203),[100.,150.,172.,198.]]))
 x=u
 y,zt,zb=wingbounds(x)
 z=zt+(zb-zt)*v
 # Sine-warp supports the camber of each finger web. Compute the actual
 # signed distances to the three rays on both skins of the same surface.
 fold=[]
 for ex,ez,d in [(100,289,-9.),(150,281,-8.),(198,269.8,3.8)]:
  t=np.clip((369-z)/(369-ez),0.,1.)
  dx=x-(173+(ex-173)*t+np.sin(t*pi)*d)
  fold.append(dx)
 D0=np.min(np.abs(fold),axis=0)
 cap=sm((371-z)/13.)
 ridge=np.exp(-(D0/2.25)**2)*cap
 camber=sm(D0/20.)*np.sin(v*pi)*sm((x-70)/50)
 y+=.247*(zt-z)*sm((x-150)/34) +3.7*camber-1.4*v+1.37*np.sin(.048*x)*np.sin(v*pi)
 shade=29+11*sm((182-x)/57)+7*np.sin(.074*x+2*v)+17*sm((.51-v)/.39)
 shade+=17*sm((13.-(zt-z))/9)+17*np.exp(-((D0-3.42)/1.67)**2)*cap
 shade-=sm((1.78-D0)/1.27)*49*cap+5*sm((v-.55)/.5)
 shade+=6*np.cos(((x-173)/(373-z+.45))*6)*sm((360-z)/13.)
 shade+=14*sm((.2-v)/.072)
 shade-=16.7*np.exp(-((x-194-.34*(369.-z))/3.8)**2)*sm((374-z)/50)
 shade+=2.8*np.sin(14*v+.1*x)*camber
 C=silk(shade,(.821,1,.36))
 B=silk(shade+6.7,(.808,1,.32))
 depth=1.46+ridge*1.83+(1-v)**6*1.52+.41*sm((138.-x)/55.)
 p=np.stack([s*x,y-depth,z],-1);q=np.stack([s*x,y+depth,z],-1)
 web=weave('Wing • embossed web'+a,p,q,C,bind,B,w=2.15,ink=0,closed=False)
 wing_parts[a]=web
 # Thick structural spar with a curved leading edge tapering to a point.
 ridge=[]
 for x,y,z in wing_sections:
  r=np.interp(x,[23,54,106,141,165,175,201,235,260,277,287,291],[7.,8.8,7.6,6.5,6.15,8.3,6.35,5.6,4.6,3.2,2.4,.88])
  ridge.append((s*x,y,z-.68,r,r*.97))
 def sparcol(p,n,uv):
  d=n[:,2]
  return silk(6+8*sm((411-p[:,2])/120)+18*sm(-d+.11)+13*sm((-.15-d)*4)-8*sm(d))
 line=spline(ridge,4)
 stitch('Wing • radius'+a,line[:,:3],line[:,3]*(.37+.63*sm((np.abs(np.abs(line[:,0])-173.)-1.)/11.)),sparcol,bind,n=18,step=1,w=1.69,ink=0)
 # Articulated boot seated on the back of the bodice.
 oval('Mount • wing socket'+a,(s*23,35.,331),(10.2,8.43,11.7),silver,'Chest',n=24,res=16,w=1.11,ink=2)
 # Rounded false thumb, joining the leading edge at the wrist.
 sweep('Wing • carpal spur'+a,mir([(181,24,365,6.1),(172,23,370,7.9),(165,22,375,6.54),(159.1,22,380.7,3.44),(156.6,22,382.,.39)],s),ivory,bind,n=16,step=4,axis=(0,-1,0),ratio=.89,w=1.46)
 oval('Wing • knuckle'+a,(s*178,22,371),(6.25,6.18,6.72),ivory,bind,n=16,res=10,w=.75,ink=2)
for s,a in pair():wing(s,a)
