# Fine jewellery used on the temple, waist, cuffs, hem and shoes.
def axes(n,up=(0,0,1)):
 n=V(n).normalized();u=V(up).cross(n).normalized();v=n.cross(u)
 return u,v,n
def irisgem(name,cen,r,bind,normal=(0,-1,0),up=(0,0,1),facets=4,stretch=1.21,edge=True):
 u,v,f=axes(normal,up);C=V(cen)
 if edge:
  pts=[C+(u*sin(t)+v*(cos(t)*stretch))*r*1.02 for t in np.arange(facets)*2*pi/facets]
  rows=[]
  for k,H in [(1.,-.32),(1.21,-.10),(1.20,.06),(.95,.16)]:
   rows.append([C+(p-C)*k+f*(r*H) for p in pts])
  grid(name+' • bezel',rows,silver,bind,w=max(.42,r*.115),ink=0,smooth=False)
 rows=[]
 colors=[]
 for j,(scale,h) in enumerate([(1.,.0),(.96,.16),(.48,.54),(.11,.64)]):
  rows.append([C+(u*sin(t)+v*(cos(t)*stretch))*r*scale+f*(h*r) for t in np.arange(facets)*2*pi/facets])
  for i in range(facets):
   c=[['7860a5','967bc2','a997d7','775799'],['f8f7ff','9686c8','d8c2f0','aaa3e7'],['fdffff','aea5e3','efeaff','eee5ff'],['e9dcff','d4d6ff','e8ddff','f9feff']][j][i%4]
   colors.append(rgb(c))
 return grid(name+' • amethyst',rows,np.array(colors),bind,w=.085*r,ink=2,smooth=False)
def jewel(name,cen,r,bind,f=(0,-1,0)):
 u,v,n=axes(f)
 o=oval(name,cen,(r,r,.61*r),tone('fffffe','d0c5f4','9483bf'),bind,n=16,res=9,axes=[u,v,n],w=1 if r>=4 else .64,ink=0)
 oval(name+' • light',V(cen)+(.21*v+.55*n-.26*u)*r,(r*.36,r*.31,r*.109),'ffffff',bind,n=8,res=6,axes=[u,v,n])
 return o
def braid(name,cen,R,bind,normal=(0,-1,0),angle=0,stretch=1.,fine=False):
 u,v,f=axes(normal);C=V(cen)
 seat=oval(name+' • socket',C-f*(R*.295),(R*.58*stretch,R*.58,R*.185),lilac,bind,n=22,res=12,axes=[u,v,f],w=R*.035,ink=2)
 # Six separate folds with alternating height, framed by dark piping.
 # tip coordinates in a radial plane
 guide=[(-.13,.17,.235,.087),(-.31,.37,.234,.134),(-.36,.607,.207,.135),(-.265,.776,.19,.136),(-.066,.861,.158,.14),(.156,.804,.103,.138),(.302,.652,.01,.137),(.327,.46,-.049,.136),(.213,.259,-.085,.124),(.105,.141,-.109,.063)]
 for i in range(6):
  theta=i*pi/3+angle
  pts=[]
  for x,y,z,b in guide:
   phi=theta+.86*(hypot(x,y)-.50)
   X0=x*cos(phi)+y*sin(phi);Y0=-x*sin(phi)+y*cos(phi)
   p=C+(u*X0*stretch+v*Y0+f*z)*R
   pts.append((*p,R*b*.89,R*b*.42))
  def colour(p,n,uv):
   a=n@np.asarray(f)
   b=sm(.8-a)+.24*np.cos(uv[:,1]*pi*2+.45)
   return np.array([255,253,255])-np.outer(b,[22,25,9])
  sweep(name+' • fold %d'%(i+1),pts,colour,bind,n=12 if fine else 18,axis=f,step=2 if fine else 4,w=R*.050+.24,ink=0)
 oval(name+' • seed',C+f*(R*.324),(R*.208,R*.218,R*.106),ivory,bind,n=14,res=9,axes=[u,v,f],w=.047*R+.21)
 return seat
def tassel(name,top,L,r,bind,normal=(0,-1,0),drift=(0,0,0),ink=0):
 u,v,f=axes(normal);C=V(top);rows=[];colors=[];P=V(drift);T=(P-V((0,0,L))).normalized()
 u=T.cross(f).normalized();v=T.cross(u)
 for t,b in spline([(0,.16),(.07,.32),(.18,.61),(.40,.79),(.78,.94),(.966,1.),(.996,.975),(1.,.06)],3):
  row=[]
  for a in np.arange(48)*pi/24:
   d=(u*cos(a)+v*sin(a));ripple=cos(8*a+.32*t)
   row.append(C+(P-V((0,0,L)))*float(t)+d*float(r*b*(1+.044*ripple)))
   dark=40*S((-ripple+.24)/1.28)+19*S((t-.89)/.11)+4*cos(12*a)
   colors.append([254-.8*dark,251-dark,255-.42*dark])
  rows.append(row)
 grid(name+' • fringe',rows,np.array(colors),bind,w=max(.69,r*.12),ink=ink)
 oval(name+' • ferrule',C+T*(.1*L),(r*.46,r*.46,r*.48),silver,bind,n=12,res=7,w=.77)
 for j in (0,2,4):
  a=math.pi*(.17+j*.17)
  pts=[]
  for t,b in [(0.16,.59),(.4,.80),(.96,1.)]:
   q=a+t*.13
   pts.append(C+(P-V((0,0,L)))*t+(u*cos(q)+v*sin(q))*b*r)
  cord(name+' • stitch',pts,max(.22,r*.037),'a794c4',bind,n=6,step=3)
def chainlinks(name,p,q,count,bind,R,normal=(0,-1,0)):
 C=V(p);E=V(q);D=E-C;T=D.normalized()
 x=T.cross(V(normal)).normalized();y=x.cross(T).normalized()
 for i in range(count):
  k=(i+.5)/count
  u=x if i%2==0 else (.71*x+.70*y)
  h=D.length/count*.588
  pts=[C+D*k+u*R*sin(t)+T*h*cos(t) for t in np.arange(8)*pi/4]
  cord(name+' • link %02d'%i,pts,max(.48,.32*R),silver,bind,n=8,loop=True,step=2,axis=T.cross(u),w=max(.31,R*.21))
group('04   Dragon  /  porcelain horns')
# Tapered faceted scutes on a common horn. Each transverse ring flows over the next.
for s,side in pair():
 horn=mir([(107,-2,550,23),(127,3,577,33),(139,15,600,32.2),(143,28,623,29.4),(130,43,650,20),(122,58,676,14),(124,71,697,10.8),(132,81,714,6.7),(141,86,728,.49)],s)
 def hornpoint(t):
  # smooth uniform derivative even at a scute edge
  return lerp(t,axisdata)
 p=spline(horn,18);axisdata=np.column_stack((np.linspace(0,1,len(p)),p))
 def section(t):
  x,y,z,r=hornpoint(t);T=V((-.033*s,.25,1)).normalized()
  U=T.cross(V((0,-1,0))).normalized();B=T.cross(U)
  return V((x,y,z)),r,U,B,T
 rows=[];colors=[];phases=np.array([0,.136,.246,.344,.456,.569,.666,.757,.841,.914,.965,1])
 for k,(low,high) in enumerate(zip(phases,phases[1:])):
  for j,(a,scale) in enumerate([(0,.963),(.11,1.019),(.24,1.058),(.57,1.046),(.81,1.027),(.964,1.02)]):
   row=[]
   for t in np.arange(54)*pi/27:
    g=k*math.pi*.5
    saw=(.5+cos(7*t+g)*.5)**1.5
    left=.186*((.5+.5*cos(7*t+g-pi*.5))**2.4-.36)
    right=.186*(saw-.36)
    f=max(0,min(.999,(a+((left if k else 0)*(1-a)+(right if k<10 else 0)*a))*(high-low)+low))
    C,r,U,B,T=section(f);direction=U*cos(t)+B*sin(t)
    row.append(C+direction*(r*scale*(1+.084*saw)))
    shadow=13*S((.46-sin(t))/.95)+7*(.5+.5*cos(7*t+g+1.2))+18*S((.42-f)/.3)
    if j==0:shadow+=69+19*saw
    elif j==1:shadow+=7*saw
    if j==4 or j==5:shadow+=9*saw
    shadow-=8*math.sin(a*pi)
    colors.append((255-.79*shadow,253-shadow,255-.30*shadow))
   rows.append(row)
 C,r,U,B,T=section(1)
 rows.append([C+(U*cos(t)+B*sin(t))*.32 for t in np.arange(54)*pi/27]);colors.extend([[241,232,254]]*54)
 grid('Horn • spiral relief'+side,rows,np.array(colors),'Head',w=2.14)
group('04   Dragon  /  hairpin')
F=V((.755,-.65,.038)).normalized()
# Small braid behind the porcelain clasp. Both are rigidly weighted to the head.
C=V((163,-45,560))
oval('Braid • knot',C-F*23,(37,40,31),ivory,'Head',n=32,res=22,axes=axes(F),w=1.4,ink=2)
u,v,f=axes(F)
for i in range(6):
 a=i*pi/3
 pts=[]
 for t in np.linspace(-.25,.75,6):
  w=a+.65*t
  pts.append(C-24*F+27*(u*cos(w)+v*sin(w))+F*float(t*28))
 cord('Braid • turn',pts,9.1,ivory,n=14,axis=F,w=.86,ink=2)
braid('Sixfold • hairpin',C,37.2,'Head',F,-.06,1.165)
p=C+V((4,-3,-34));q=p+V((-3,12,-45))
chainlinks('Pin',p,q,6,'Head',3.04,F)
jewel('Pin • opal',q,7.2,'Head',F)
tassel('Pin',q-V((0,0,6)),49,12,'Head',F,drift=(-.5,4.2,0))
# Keep this anchor separate from the animated tips of the locks.
for ob0 in parts:
 if ob0.name.startswith(('Sixfold • hairpin','Braid •','Pin •')):
  ob0['Seat']='Head / temple, no camera dependency'
