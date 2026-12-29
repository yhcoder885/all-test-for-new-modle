"""Cut the high-low skirt, edge lace, side train and asymmetric waist chains."""
group('07   Dress  /  embroidery and train')
# Radial seam lines are kept down the length of each bias-cut panel.
# Cloth motion is driven by adjacent pairs of chains, shared by each
# patch of embroidery and the corresponding outer shell.
Npleat=12
def seam_name(i,j):return 'Hem %02d.%d'%(i%Npleat,j)
def skirt_weight(p):
 x,y,z=p
 base_weight=torso_weight(p)
 if z>=267:return base_weight
 a=(atan2(x,-y-6)*Npleat/(2*pi))%Npleat
 i=int(a);t=S(a-i)
 def on_line(j):
  if z>=218:return mixweights('Pelvis',seam_name(j,1),S((267-z)/49))
  if z>=144:return between(z,144,218,seam_name(j,2),seam_name(j,1))
  return between(z,57,144,seam_name(j,3),seam_name(j,2))
 return mixweights(on_line(i),on_line(i+1),t)
for i in range(Npleat):
 a=2*pi*i/Npleat;b='Pelvis'
 P=[(sin(a)*57,-7-49*cos(a),268),(sin(a)*92,-7-72*cos(a),203),(sin(a)*131,-7-100*cos(a),123),(sin(a)*159,-7-110*cos(a),37)]
 for j in range(3):
  b=bone(seam_name(i,j+1),P[j],P[j+1],b,(-cos(a),-sin(a),0),j>0)
def smoothed_interp(x,control):
 line=spline(control,7)
 return np.interp(x,*line.T)
def satin_uv(th,z,drop,extent=0):
 # Drape the bias seam from the brooch, then open into wider folds below it.
 xp=[-1,0,14,30,52,78,112,153,193,221,270]
 dr=drop
 R=np.interp(dr,xp,[50,50,54,61.1,71,82,96,114,134,150,174])
 fr=np.interp(dr,xp,[55,55,56,59,63.4,70.5,81,94,105,112,117])
 bk=np.interp(dr,xp,[38,38,43,50.5,56.5,63.2,69.1,75,83,89,99])
 L=sm((dr-4)/88);M=sm((dr-81)/157)
 a=th
 c=np.cos(a);s=np.sin(a)
 # placement of the crease train: exaggerated flutes at the sides, a quiet centre.
 fold=12.6*a+1.6*np.sin(2*a-.62)+1.11*np.cos(2.3*a+.6)*L+.28*np.sin(.05*dr+2*a)
 pleat=np.sin(fold)-.39*np.cos(fold*2-.6)+.106*np.sin(fold*3)
 panel=sm((np.abs(a)-.13)/1.12)
 ripple=(.21+.8*panel)*pleat*(1.13+1.4*L+6.7*M)
 ripple+=2.7*np.sin(6.*a+dr*.017)*L+1.4*np.cos(8*a-dr*.023)*L
 raised=5.0*np.exp(-((a+.83-.0035*dr)/.12)**2)*sm((dr-7)/50)
 bias=(2.6*np.cos(.175*dr+2.31*a+1.3*np.sin(2*a))-.85*np.sin(.266*dr+3.2*a))*sm(c)*sm(dr/29)*sm((133-dr)/60)
 ripple+=raised+bias
 R=R+3.62*sm((dr+8)/26)*sm((147-dr)/66)
 x=s*(R+extent+ripple)+1.2*np.sin(a*2.-.75)*L
 y=(bk-fr)*.5-c*((fr+bk)*.5+extent+ripple)
 y+=M*8*(1-np.abs(c))
 r0=np.sqrt(x*x+(y+7)**2)
 P=np.stack([s*r0,-7-c*r0,z],axis=-1)
 return P,pleat,panel,fold,ripple
def sample_grid(p,u,v):
 x=clamp(u)*(p.shape[1]-1);i=min(p.shape[1]-2,int(x));x-=i
 y=clamp(v)*(p.shape[0]-1);j=min(p.shape[0]-2,int(y));y-=j
 return V((p[j,i]*(1-x)+p[j,i+1]*x)*(1-y)+(p[j+1,i]*(1-x)+p[j+1,i+1]*x)*y)
def oncloth(p,u,v,gap=.62):
 c=sample_grid(p,u,v);vec=V((c.x,c.y+7,0)).normalized()
 return c+vec*gap
def stripthread(name,P,t,r,col,bind,step=1,ink=3,line=0,cycle=False):
 pts=[]
 for u,v in t:
  point=oncloth(P,u,v,gap=.50)
  if pts and (pts[-1]-point).length<.2:continue
  pts.append(point)
 if len(pts)<3:return
 if cycle and (pts[-1]-pts[0]).length<.2:pts.pop()
 return stitch(name,pts,r,col,bind,step=step,n=6,loop=cycle,w=line,ink=ink)
def outer_skirt():
 # The lower contour rises only at the wearer's right thigh.
 span=2.29
 g=[(-span,131),(-2,112),(-1.77,87),(-1.62,82),(-1.4,91),(-1.14,117),(-.97,143),(-.85,162),(-.74,174),(-.58,168),(-.38,149),(-.18,134),(.05,113),(.36,94),(.67,77),(.90,78),(1.22,91),(1.45,112),(1.65,116),(1.95,108),(span,133)]
 th,t=swatch(241,57,us=np.linspace(-span,span,241))
 bottom=smoothed_interp(th,g)
 floor=bottom+2.85*ply(18*th,.71)+1.09*np.cos(39*th-.3)
 rise=287.04+2.1*np.sin(3*th+.49)
 z=rise+(floor-rise)*t+.83*np.sin(66*th)*sm((t-.942)/.062)
 drop=287-z
 A=th.copy()
 # Low cut back edge opening admits the tail base.
 A+=np.sign(A)*(.25*sm((np.abs(A)-1.6)/.72))
 P,pleat,panel,fold,expansion=satin_uv(A,z,drop)
 # A long slanted crease under the waist chain and 3 shorter darts.
 crease=sm((.035-np.abs(A+.68-.36*t))/.07)
 glint=sm((.086-np.abs(A+.57-.36*t))/.081)
 rt=sm((t-.02)/.32)*sm((1.1-t)/.47)
 side=sm((np.abs(th)-.80)/.41)
 shadow=3.+4.8*(1-np.cos(6*th+.45))+6*sm((np.abs(A)-.35)/1.5)
 shadow+=panel*(21*sm((-.29-pleat)*1.57)+12*sm((-.84-pleat)*2.34))*sm(t*3)
 shadow+=20*crease*rt-7*glint*rt
 shadow+=12*sm((np.sin(7*A+t*5)-.85)*9.)*sm(t*3.5)*sm((1.-t)*5)
 shadow+=9*np.exp(-((z-236+17*np.sin(3*th))*.16)**2)*sm(np.cos(A))
 shadow+=6*np.cos(A*14+2*t)*sm(t*4)
 # Lilac edge facing, neat scallops and a double row of soft jacquard.
 shadow+=9*sm((.48-np.abs(1.45*np.sin(3.3*A+1.46*t)+.88-1.61*t))/.27)*sm((.35-.89*A)/.52)*sm((.92-t)/.28)
 shadow+=7*np.cos(th*49)*sm((t-.907)/.07)
 shadow+=20*sm((t-.967)*43)+23*np.exp(-((t-.912-.008*np.sin(th*36))/.008)**2)
 col=silk(shadow)
 rev=silk(34+17*sm(-pleat*.63+.34)+4*np.cos(6*th+2*t))
 ob=weave('Skirt • tulip wrap',P,radial(P,shrink=1.04),col,skirt_weight,rev,w=1.67,ink=0,closed=False)
 return ob,P
skirt,mainpanel=outer_skirt()
# Stitched lace is made with tapering scallop and lozenge paths woven
# directly into the material, following angular sections of the wrap.
def applylace(P):
 for j in range(2):
  uv=[]
  for u in np.linspace(.002,.998,305):
   v=.907-.025*j+.0085*cos(2*pi*u*37)
   uv.append((u,v))
  stripthread('Appliqué • lilac cord',P,uv,.88 if not j else .56,'decdf1' if not j else 'e3d4f3',skirt_weight)
 # Instead of fuzzy lace at low resolution, use a raised, alternating
 # rhombus with an inset drop. Each thread has a tapered return.
 for k in range(33):
  u=(k+.5)/33;D=.008 if k%3 else .0105
  tabs=[(u-D,.887),(u-.44*D,.872),(u,.858),(u+.52*D,.869),(u+D,.887),(u,.906)]
  stripthread('Appliqué • sprig %02d'%k,P,tabs,.75,'d8c2eb',skirt_weight,step=2,cycle=True)
  if k%2!=0:
   p=oncloth(P,u,.838)
   n=V((p.x,p.y+7,0)).normalized();a,b,_=axes(n)
   stone('Appliqué • lilac petal %02d'%k,p,a,b*1.15,n,2.12,skirt_weight,3)
 for k in range(15):
  u=(k+.5)/15
  if .345<u<.58:continue
  v=.745+.024*sin(4.83*k)
  a=oncloth(P,u,v);n=V((a.x,a.y+7,0)).normalized()
  x,y,_=axes(n)
  stone('Appliqué • medallion %02d'%k,a,x,y*1.44,n,4.32,skirt_weight,3)
  stone('Appliqué • inset %02d'%k,a+n*1.45,x,y*1.23,n,1.8,skirt_weight,3)
applylace(mainpanel)
def train(s,a):
 # A second panel diverges from the waist and finishes well below the dress.
 # The open back ends beside the tail instead of crossing through it.
 u,t=swatch(115,45,us=np.linspace(0,1,115))
 th=.94+1.455*u+.041*np.cos(t*8+4*u)
 th-=.039*np.sin(4*pi*t+.16)*sm(1-u*5)*t
 floor=61-33*np.sin(2.15*u)-8*np.sin(17*u+.6)+5*np.cos(35*u+1)+6*np.cos(9*u+.73*s)
 z=287-2.9*np.sin(5*u+.5)-t*(286.-floor)+1.4*np.cos(u*54+.37)*sm((t-.89)/.11)
 desc=287-z
 f=sm(desc/180)
 ext=5.6+5.5*sm(desc/80)+5*sm((desc-55)/114)+1.13*f
 wave=np.sin(u*29+.71*np.cos(6*t-.5*s))+.39*np.cos(u*55.8-1.16*t*s)
 ext+=f*(wave+1.13)*5.16
 P,w,q,fold,r=satin_uv(s*th,z,desc,ext)
 shelter=sm((th-1.35)/.63)
 # Keep each return tucking behind the skirt, with room for the hair above.
 rad=np.hypot(P[:,:,0],P[:,:,1]+7)
 rad+=10.6*np.sin(t*6.6*pi-2.3*u)*sm(t)*sm((.64-u)/.51)
 rad-=shelter*sm((desc-105)/130)*11
 P[:,:,0]=s*rad*np.sin(th);P[:,:,1]=-7.-rad*np.cos(th)
 shadow=8+8*sm(th-1.43)+10*sm(.42-w)+6*np.cos(t*10+2*u)
 shadow+=36*sm((.085-wave)/1)*sm((t-.14)/.61)+7.25*sm((.26+np.sin(u*58+4*t))/.81)*sm(t*2.)
 # Petite lozenges carried across the lower tiers of the train.
 carrier=(u*7+.16*np.sin(7*t)+.06)%1
 petal=np.abs(carrier-.5)*3.47+np.abs(t-.798-.028*np.cos(7*u)) * 20
 shadow+=17*sm((1.18-petal)/.3)*sm((petal-.37)/.29)+11*sm((.30-petal)/.17)
 shadow+=7.8*sm((wave-.2)/.32)*sm((-w+.32)/.7)*sm((t-.38)/.35)
 shadow+=9*sm((t-.936)/.054)+16*sm((.043-u)*45)-7*sm((wave-.43)/.64)
 rev=silk(45.+19*sm(-wave+.52)+13*np.sin(u*15))
 ob=weave('Train • long cascade'+a,P,radial(P,shrink=1.24),silk(shadow),skirt_weight,rev,w=1.96,ink=0,closed=False)
 for k in (0,1):
  stripthread('Train • passementerie'+a,P,[(x,.893+.009*cos(44*x)+k*.022) for x in np.linspace(0,1,137)],.95-.26*k,'d7bfea',skirt_weight)
 for i in range(11):
  uu=(i+.6)/11.3
  stripthread('Train • scroll'+a,P,[(uu+x,.853+y) for x,y in [(-.028,.03),(-.012,.013),(0,0),(.01,.014),(.027,.03)]],.67,'dac6ed',skirt_weight,step=2)
 return ob,P
trains={}
for s,a in pair():
 trains[a]=train(s,a)
# Sash wraps at the high waist, with a shaped V on its front edge.
def sash():
 th,t=swatch(104,14)
 hi=295.1+2.84*np.sin(th+.38)-3.2*np.cos(2*th)
 lo=274-4.3*np.sin(th+.85)-3.1*np.cos(2*th)
 z=hi+(lo-hi)*t
 r=52.5+.53*(295-z)+1.4*np.cos(2*pi*t)+.51*np.sin(11*th+5*t)
 P=np.stack((np.sin(th)*r,(-9+2*t)-np.cos(th)*(r*.88+2.4),z),axis=-1)
 return weave('Sash • pleated',P,radial(P,shrink=.95),silk(9+6*np.sin(12*th+4*t)+11*sm((t-.27)/.52)+15*sm((np.sin(t*8+th*2)-.48)/.45)),torso_weight,lilac,w=1.06,ink=2)
sashobj=sash()
def underskirt():
 # The two rear side seams stop at a U-shaped, bound opening. The fabric
 # beneath the opening falls in narrow gathered folds, well clear of heels.
 u,v=swatch(125,35,us=np.linspace(-1,1,125))
 A=pi+.680*u
 z0=177+99*sm((np.abs(u)-.62)/.332)
 z1=47+7.1*np.cos(u*17)+6*np.sin(25*u)+2.8*np.sin(41*u)+12*(u*u)
 z=(1-v)*z0+v*z1
 drop=287-z
 Af=np.where(A>pi,A-2*pi,A)
 P,pleat,_,_,r=satin_uv(Af,z,drop,5.8)
 q=16*np.cos(u*9*pi+1.8*v)+8.4*np.cos(u*4*pi+.72)
 radius=np.hypot(P[:,:,0],P[:,:,1]+7)+.43*q*sm((194-z)/90)*sm((.92-np.abs(u))/.36)
 center=sm((.74-np.abs(u))/.48)
 radius=radius*(1-center)+center*(50.+.114*(185-z)+.40*q*sm((145-z)/95))
 radius-=10.98*sm((.98-np.abs(u))/.27)*sm((196.-z)/36)*sm((z-60)/42)
 P[:,:,0]=np.sin(A)*radius;P[:,:,1]=-7-np.cos(A)*radius
 rev=silk(43+24*sm((pleat+.68)*.73)+12*sm(-q*.09))
 ob=weave('Skirt • tail opening',P,radial(P,shrink=1.21),silk(15+18*sm(.15-q*.08)+18*sm(-pleat)+6*np.sin(18*u+v)),skirt_weight,rev,w=1.63,ink=2,closed=False)
 stitch('Skirt • channel welting',P[0],1.16,silver,skirt_weight,w=.47,ink=2)
 for j in range(2):
  stripthread('Skirt • bell edging',P,[(u,.86+.056*j+.016*cos(u*101)) for u in np.linspace(0,1,121)],.60,'decbf2',skirt_weight)
 return ob,P
rearhem,backpanel=underskirt()
group('07   Dress  /  sash and châtelaine')
# Seats for the porcelain waist knots. The chain sits in front of the
# embroidered wrap and all four fobs can be animated independently.
for s,a in pair():
 C=V((54*s,-52.45,284.6))
 f=V((.39*s,-.92,.03)).normalized()
 braid('Knot • waist'+a,C,21.13,'Pelvis',f,.48*s,fine=True)
 # embroidered tabs directly under each buckle
 pl=[]
 for t in np.linspace(0,1,16):
  row=[]
  for q in np.linspace(-1,1,9):
   z=279.-t*(65+10*(1-abs(q)))
   x=54+11.5*t+(7.+3.8*t)*q
   y=-45.6-16.3*t+(.36*q+.061*q*q)*10+1.4*cos(8*t+3*q)-14.9*S((t-.24)/.82)
   row.append((s*x,y,z))
  pl.append(row)
 pl=np.array(pl)
 weave('Sash • ribbon'+a,pl,pl+[0,1.23,0],ivory,skirt_weight,lilac,w=1.28,ink=2,closed=False)
 if s<0:
  b=bone('Watch'+a,(-61,-59,271),(-76,-64,236),'Pelvis',(0,-1,0))
  chainlinks('Sash • side',(-61,-59,271),(-68,-67,254),3,b,2.6)
  jewel('Sash • small stone',(-68,-67,254),3.79,b)
  tassel('Sash • short',(-69,-67,252),24.9,5.75,b,drift=(-9,-11,0))
 else:
  b=bone('Watch'+a,(57,-62,270),(73,-73,168),'Pelvis',(0,-1,0))
  chainlinks('Sash • long',(57,-62,270),(61,-70,245),4,b,2.45)
  irisgem('Sash • hanging',(64,-77,232),8.1,b,stretch=1.28)
  chainlinks('Sash • long',(66,-81,222),(68,-85,211),2,b,2.27)
  jewel('Sash • pearl',(68,-87,208),4.5,b)
  tassel('Sash • tassel',(68,-87,204.6),43,9.64,b,drift=(4,-12,0))
# The chain follows the hip, catching light at alternating flat links.
curvebelt=[(-53,-57,274),(-46,-61,268),(-37,-64,261),(-19,-67,253),(1,-69,247),(20,-70.5,242),(32,-70,239),(45,-71,238),(60,-69,239),(74,-65,246),(78,-52.1,251)]
stitch('Sash • chain',curvebelt,1.42,silver,skirt_weight,step=4,w=.66,ink=0,n=8)
jewel('Sash • loop pin',curvebelt[-1],3.89,skirt_weight,(.50,-.865,0))
cord('Sash • post',[curvebelt[-1],(72.6,-45.7,251),(66.6,-37.1,251)],1.9,silver,skirt_weight,n=10)
for i,p in enumerate(spline(curvebelt,2)):
 if i%3==1:stone('Sash • link',V(p)+V((0,-1,0)),(1,0,0),(0,0,1),(0,-1,0),2.34,skirt_weight,2)
for i,(x,y,z) in enumerate([(20,-70.5,242),(45,-71,238)]):
 b=bone('Chatelaine %d'%i,(x,y,z),(x+3,y-12,z-42),'Pelvis',(0,-1,0))
 irisgem('Sash • stud %d'%i,(x,y-1,z),4.97,b,stretch=1.13)
 chainlinks('Sash • link %d'%i,(x,y-1,z-7),(x+1,y-5,z-17),2,b,2.1)
 tassel('Sash • pendant %d'%i,(x+1,y-5,z-14),30,6.28,b,drift=(1,-9,0))
# Dimensional spiral on the right hem. The brooch follows the gown bones.
u0=.624
center=sample_grid(mainpanel,u0,.866)
f=V((.277,-.89,.324)).normalized()
center+=f*10.3
oval('Knot • base pin',center-f*8.75,(3.8,4.9,6.6),silver,skirt_weight(center),n=16,res=8,axes=axes(f))
braid('Knot • hem',center,17.7,skirt_weight(center),f,.12,fine=True)
