"""Pumps, hand-beaded straps, shaped arch and ankle combs."""
group('09   Dress  /  shoes and garters')
def fit_shoe(s,a):
 # Local axes: the toe box points down -Y; the heel rests on the same
 # ground plane as the platform. Full shape is modelled below the sock.
 bind=lambda p:between(-p.y,37,60,'Foot'+a,'Ball'+a)
 def band(p):return legweights(a,p.z)
 def base_ring(theta):
  c=np.cos(theta);k=np.sin(theta)
  y=-31.4-58*np.sign(c)*np.abs(c)**.82
  w=26.1+5.93*sm((3.-y)/54)
  x=w*np.sign(k)*np.abs(k)**.64
  return x,y
 T=np.arange(96)*pi/48
 x,y=base_ring(T)
 rows=[]
 for z,r in [(0.,.937),(.64,.97),(1.85,.998),(4.5,1),(7.6,.997),(9.4,.991),(10.63,.956)]:
  X=(x*r+40)*s;Y=(y+31)*r-31
  # The outsole steps up into the arch. It meets a separate low heel.
  Z=np.full_like(x,z)+(1.-z/11.)*(7.4*sm((Y+36)/28))
  rows.append(np.stack([X,Y,Z],-1))
 def rimcol(p,n,uv):
  x,y,z=p.T
  return silk(35+34*sm((7.-z)/5)+32*sm((1.4-z)/1.2)+10*sm(n[:,1]+.35),(.93,1,.46))
 grid('Shoe • lilac platform'+a,rows,rimcol,bind,w=1.61)
 # Separate quarter heel, undercut just above the rubber pad.
 rows=[]
 for z,r in [(.02,.91),(.88,.957),(1.61,.965),(5,.983),(10.48,1),(11.22,.985)]:
  xx=23.45*np.sign(np.sin(T))*np.abs(np.sin(T))**.55
  yy=16.76*np.sign(np.cos(T))*np.abs(np.cos(T))**.69
  rows.append(np.stack([(40+xx*r)*s,7.62+yy*r,np.full_like(x,z)],-1))
 grid('Shoe • heel'+a,rows,tone('dfd3f3','b99bd1','776790'),bind,w=1.33,ink=0)
 stitch('Shoe • rubber'+a,rows[1],.8,'635283',bind,n=6,loop=True,w=.32)
 # The lining follows the last. The throat rises gently at the sides to let
 # the ankle flex without pushing the instep through the front opening.
 C=np.cos(T);H=np.sin(T)
 rings=[];back=[];colors=[]
 def station(z,w,d,yc,e,boost=0.,swell=0.):
  X=w*np.sign(H)*np.abs(H)**e
  Y=yc-d*np.sign(C)*np.abs(C)**min(1,e+.15)
  Y+=swell*sm((C+.03)/.77)*H*H
  Z=z+boost*sm((.98-C)/1.37)
  return np.stack([s*(40+X),Y,Z],-1)
 for j,(z,mx,my,cy,stp,e) in enumerate([
  (9.4,31.3,57.4,-31.3,0,.64),(11.1,31.8,57.8,-31.3,0,.64),(16.6,31.94,57.7,-31.3,0,.64),
  (23.4,31.9,56.95,-31.3,.2,.66),(28.14,31.5,55.5,-30.5,.77,.68),
  (32.2,31.42,53.4,-28.1,1.4,.69),(35.6,30.9,49.7,-24.3,2.6,.74),
  (38.6,29.9,43.8,-18.8,5.71,.78),(40.8,28.5,38.1,-13.8,9.77,.82),
  (42.7,26.9,33.9,-9.8,12.03,.89),(44.8,25.8,30.5,-6.76,14.6,.93),
  (46.,25.14,29.1,-5.2,15.7,.96),(46.76,25.11,28.74,-5.15,16.54,.99)]):
  width=mx-(4.7-1.97*sm((z-30)/14))*sm((.48-C)/.87)
  P=station(z,width,my,cy,e,stp)
  if j==0:P[:,:2]=np.stack([(40+x*.988)*s,(y+31)*.987-31],axis=1)
  rings.append(P)
  back.append(radial(P,(40*s,-7),1.73))
  shadow=3+3*np.cos(T*8+j*.17)+15*sm((.42-C)/.69)+10*sm((np.abs(H)-.79)*5)
  shadow+=21*sm((17.-z)/9)+23*sm((j-10)/2)+4*np.cos(T*2+.8)
  colors.append(silk(shadow))
 weave('Shoe • ivory upper'+a,rings,back,np.array(colors),bind,silk(31+np.asarray(colors)[:,:,2]*.017),w=1.35,ink=1)
 for i in (1,12):stitch('Shoe • piping'+a,rings[i],.86,silver,bind,n=7,loop=True,w=.41,ink=2)
 # Bow on the vamp. The downward jewel sits in a bezel.
 f=V((.026*s,-.793,.609)).normalized()
 braid('Knot • shoe'+a,(s*40,-72.29,43.82),13.73,'Ball'+a,f,angle=.38*s,stretch=1.03,fine=True)
 irisgem('Shoe • point'+a,(s*40,-88.8,25.34),2.97,'Ball'+a,(0,-.98,.17),stretch=1.31)
 # Strap with gathered lacy top and a second row of small raised beads.
 th,t=swatch(84,8)
 c=np.cos(th);q=np.sin(th)
 R=23.47+1.81*np.cos(13*th)*t*t
 z=62.7+6.1*t+1.44*np.sin(14*th+.53)*t+1.4*sm(-c)
 P=np.stack([s*(40+q*R),-1.34-c*(R+1.07),z],axis=-1)
 weave('Ankle • scalloped strap'+a,P,radial(P,(s*40,-1),1.67),silk(15+18*sm(np.sin(th*13)+t*.4)+6*np.cos(th*28+.1)),band,lilac,w=1.09,ink=1)
 stitch('Ankle • piping'+a,P[-1],.79,ivory,band,n=6,w=.4,ink=2,loop=True)
 for i in range(14):
  theta=pi*i/7
  f=V((s*sin(theta),-cos(theta),0))
  p=V(P[5,i*6])+f*1.0
  oval('Ankle • pearl'+a,p,1.78,silver,band,n=8,res=5,w=.42,ink=2)
 irisgem('Ankle • stone'+a,(40*s,-27.17,66.8),4.47,band,stretch=1.04)
 pts=[(s*40,-27.5,61.82),(s*40,-33.5,55.34),(s*40,-40.06,50.3),(s*40,-54.7,47.4),(s*40,-64.,46.9)]
 stitch('Shoe • T-bar'+a,pts,1.55,ivory,bind,n=8,step=4,w=.79,ink=1)
 irisgem('Shoe • T-bar jewel'+a,pts[1],3.2,bind,(0,-.91,.56),stretch=1.21)
 irisgem('Shoe • T-bar seed'+a,pts[2],2.2,bind,(0,-.82,.61),stretch=1.06)
 for j in (-1,1):
  pts=mir([(40+j*8,-60,42),(40+j*19,-48,46.5),(40+j*24.8,-32,49.2),(40+j*25.6,-14,53.6),(40+j*24.2,7,60)],s)
  stitch('Shoe • instep strap'+a,pts,2.17,silver,bind,n=9,step=5,w=.68,ink=2)
  for k,p in enumerate(spline(pts,3)):
   if k%2==0:
    oval('Shoe • bead'+a,p,2.39,ivory,bind,n=8,res=6,w=.45,ink=2)
 # Bow and miniature silk tassel outside each heel
 n=V((s,-.21,0)).normalized();pos=V((s*66.7,6.1,59.16))
 jewel('Heel • opal'+a,pos,4.34,band,n)
 for j in [-1,1]:
  pos1=pos+V((s*.36,6.43*j,3.77))
  oval('Heel • bow'+a,pos1,(5.43,6.01,2.66),ivory,band,n=12,res=8,axes=axes(n),w=.9,ink=2)
 tassel('Heel',pos+(2.17*n)-V((0,0,4.26)),32.9,7.32,bind,n,drift=(1.*s,-.29,0))
 # A band of filigree just above the ankle on the side of the raised hem.
 if s<0:
  for name,z0,wide in [('Anklet',98,5.7),('Garter',155,6.)]:
   P=[];I=[]
   for j in range(8):
    ring=[];inner=[]
    for i in range(96):
     u=i*pi/48
     z=z0+(j/7-.5)*(wide+2.6*sin(16*u+.4))+2.2*sin(7*u+.57)
     J=legpoint(s,z,u,2.76+.48*sin(16*u));D=legpoint(s,z,u,1.32)
     ring.append(J);inner.append(D)
    P.append(ring);I.append(inner)
   weave(name+' • ribbon'+a,P,I,ivory,band,lilac,w=1.14,ink=1)
   for j in (0,7):stitch(name+' • edging'+a,P[j],.65,lilac,band,loop=True,w=.33,ink=2)
   mid=legpoint(s,z0,0,5)
   irisgem(name+' • diamond'+a,mid,5.1,band,stretch=1.11)
   for j in [-1,1]:
    for k in [1,2,3]:
     ang=j*k*.324;C0=legpoint(s,z0,ang,4.37)
     f=V((s*sin(ang),-cos(ang),0))
     oval(name+' • seed'+a,C0,1.82,silver,band,n=9,res=6,w=.52,ink=2)
    f=V((s*sin(j*.87),-cos(j*.87),0))
    C0=legpoint(s,z0,j*.87,5.35)
    if name=='Anklet':braid('Knot • anklet'+str(j),C0,8.22,band,f,fine=True)
    else:jewel(name+' • button'+a,C0,3.81,band,f)
   if name=='Garter':
    cen=legpoint(s,z0,.71,7.21);dr=V((-2,-2,-8))
    chainlinks('Garter',cen,cen+dr,2,band,1.56)
    tassel('Garter',cen+dr,17,3.3,band,drift=(-2.4,-1.37,0),ink=2)
for s,a in pair():fit_shoe(s,a)
