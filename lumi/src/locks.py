group('03   Hair  /  fringe')
# Crown and the parting. One shared colour scale for the light and shadow
# surfaces at the front, rear and returns, with longitudinally varying strand glints.
def pearl(q,h,z,phase=0,depth=0,shade=0,t=0):
 side=sm((-h+.2)/1.15)
 lit=7.4+depth+shade+3.4*sm((575-z)/160)+4.2*sm((430-z)/210)+13*side
 lit+=7.4*q*q+11.5*q**8+2.1*np.sin(q*12+t*5+phase)
 lit+=9*np.exp(-((q-.38-.17*np.sin(4*t+phase))/.052)**2)
 lit+=5.3*np.exp(-((q+.64-.08*np.cos(t*6+phase))/.055)**2)
 lit+=2.6*np.cos(q*32+.9*np.sin(5*t+phase))
 lit-=6.2*np.exp(-((q+.18-.32*np.sin(t*7+phase))/.26)**2)
 lit-=13*np.exp(-((z-578-8*np.cos(phase+4*q)+np.sin(13*q)*3)/10.)**4)*sm((np.cos(q*15+phase)*.5+.6)*1.2)
 lit+=5*np.cos((z-370)*.032+phase)*sm((470-z)/116)
 lit-=6.6*np.exp(-((z-277-16*np.sin(phase+q*4))/7.)**2)
 # Ribbon shadow and a narrow secondary edge following the flow.
 a=phase+t*4+q*1.9
 inner=sm((abs(q+.12*np.sin(a))-.65)/.16)
 light=sm((h-.18)/.69)
 lit+=4.3*inner+3.3*sm((q+.11*np.cos(a*1.3)-.38)/.16)
 lit+=sm((541-z)/121)*(9.7*sm((np.sin(q*3.4+.76*np.sin(t*7+phase))-.42)/.23)+5*sm((.41-h)/.42))
 lit+=3*np.cos(q*17+t*7+phase)*inner
 lit-=5.5*sm((h-.55)/.38)
 lit-=6.9*sm((q+.04-.22*np.sin(phase+t*5))/.087)*sm((.17+.22*np.sin(phase+t*5)-q)/.05)*light
 lit-=9*sm((.21-np.abs(np.sin((z-278.)*.029+q*.61+phase*.42)))/.16)*sm((393-z)/66)*light
 return np.array([255.,253.,255.])-np.asarray(lit)[...,None]*np.array([.82,1.,.27])
crown=[]
n=144
for j in range(61):
 row=[]
 for i in range(n):
  angle=2*pi*i/n
  # Wavy nape drops behind ears; forehead trimmed above the eyebrows.
  d=1.22+.92*S((.80-cos(angle))/.88)+.38*S(-cos(angle))
  u=.008+(d-.008)*j/60
  a=149+1.55*cos(15*angle+.54*sin(1.8*u))*sin(u)
  row.append((a*sin(u)*sin(angle),18-159*sin(u)*cos(angle),538+150*cos(u)))
 crown.append(row)
for f in [.984,.91,.70,.47,.2,.013]:
 crown.append([(x*f,y*f+13*(1-f),z*f+537*(1-f)) for x,y,z in crown[60]])
def capcolor(p,n,u):
 x,y,z=p.T
 t=np.arctan2(x,18-y)
 v=7+4*np.cos(t*13+.7*np.sin(2.2*u[:,1]))+8*sm((618-z)/130)+11*sm((575-z)/115)
 return np.array([254.,251.,255.])-v[:,None]*[.8,1,.32]
cap=grid('Crown • fitted hairline',crown,capcolor,w=2.39)
def bang(name,guide,r=17,ink=2,width=1.06,pressure=.0034,artwork=False,phase=0.,depth=0):
 rows=[];pigment=[];mix=[];uv=[]
 ctr=spline(guide,5)
 # Use a monotone height parameter all the way to the last section.
 for i in range(len(ctr)-1,0,-1):
  ctr[i-1,0]=min(ctr[i-1,0],ctr[i,0]-.065)
 n=64;ang=np.arange(n)*2*pi/n;f=np.sin(ang);d=np.cos(ang)
 for j,(yp,l,rr,h) in enumerate(ctr):
  z=Z-yp;xc=.5*(l+rr)-X;ww=max(.06,.5*(rr-l));x=xc+ww*f;t=j/(len(ctr)-1)
  thickness=min(r,ww*.82)
  y=h+thickness*(1-d)+pressure*(x*x-xc**2)
  rows.append(np.stack((x,y,np.full(n,z)),1))
  c=pearl(f,d,z,phase,depth,np.maximum(0,1-d)*1.9,t)
  pigment.extend(c)
  if artwork:
   front=sm((d+.07)/.47)*sm(t/.05)
   if artwork=='core':front*=sm((323-yp)/23)*sm((d-.27)/.58)
   elif artwork=='side':
    front*=sm((297-yp)/24)*sm((abs(x)-42)/14)*sm((96-abs(x))/13)*sm((d-.38)/.48)
   elif artwork=='temple':
    front*=sm((yp-166)/47)*sm((118-abs(x))/10)*sm((326-yp)/27)
   mix.extend(front)
   uv.extend(np.stack((X+x,np.full(n,yp)),1))
 o=grid(name,rows,np.array(pigment),w=width,ink=ink)
 if artwork:printing(o,uv,mix)
 return o
bang('Fringe • upper mantle',[(114,288,304,-7),(124,253,345,-63),(145,223,374,-104),(182,194,404,-137),(213,182,412,-146),(233,185,407,-144),(257,201,383,-123),(264,234,342,-114)],31,2,.92,.0035,False,0,2)
bang('Fringe • centre',[(133,287.3,290,-97),(146,263,318,-134),(170,245,331,-156),(194,239,334,-174),(235,238,335,-187),(262,240,335,-189),(292,248,332,-183),(312,260,328,-174),(325,274,322,-159),(334,293,316,-150),(338.7,309,317,-145),(339,315.4,316.1,-144)],20,3,.56,.0038,'core')
bang('Fringe • split',[(265,242,248,-166),(291,247,271,-177),(315,258,285,-167),(333,270,290,-152),(341,278,285,-145),(341.5,278.1,279,-143)],8,3,.94,.003,False,2.)
bang('Fringe • inside point',[(291,270,277,-175),(312,270,295,-172),(330,281,297,-158),(339,295,301,-146),(340,301,302,-145)],7,3,.8,.0025,False,1.)
bang('Fringe • east',[(149,305,309,-123),(158,308,338,-137),(184,317,364,-156),(223,331,380,-166),(257,336,390,-164),(286,346,394,-153),(304,361,394,-145),(315,372,394,-134),(319,390.5,391.1,-121)],18,2,.97,.004,'side',1)
bang('Fringe • west',[(150,272,279,-120),(163,239,270,-139),(184,217,258,-157),(221,207,245,-164),(260,206,239,-161),(295,199,225,-149),(309,198,216,-141),(320,201,211,-126),(324,204,205,-117)],15,2,1,.004,'side',2)
bang('Fringe • notch.L',[(214,338,341,-152),(262,335,351,-151),(293,347,362,-139),(308,363,369,-124),(315,372,373,-118)],9,2,.89,.004)
bang('Fringe • notch.R',[(228,232,235,-151),(274,217,233,-150),(293,214,224,-144),(310,216,221,-126),(322,219.5,220,-116)],7,2,.81,.003)
# The temporal plane sits behind the eye plane; the fringe root seats into the cap.
bang('Temple • cheek.L',[(160,361,363,-88),(186,369,405,-103),(216,379,424,-101),(244,389,434,-91),(283,394,436,-74),(316,393,431,-62),(341,387,422,-71),(358,380,403,-74),(369,371,392,-72),(373,365,377,-69),(373,364.8,365.6,-68)],22,2,1.25,.0041,False,1)
bang('Temple • cheek.R',[(154,226,228,-83),(177,198,221,-102),(204,178,216,-106),(244,154,211,-100),(282,147,193,-80),(314,148,193,-69),(342,161,201,-72),(360,176,208,-72),(371,200,216,-69),(374,218.2,219,-63)],22,2,1.24,.004,False,3)
bang('Temple • edge.R',[(242,163,165,-72),(286,143,156,-67),(322,137,147,-53),(352,140,148,-57),(366,148,153,-56),(371,155,155.6,-48)],6,1,1.1,.003)
# A raised, folded cowlick. Cross section narrows toward the turned-over tip.
def ahoge(pi_,n,u):
 q=np.cos(2*pi*u[:,0]);d=np.sin(2*pi*u[:,0])
 return pearl(q,d,pi_[:,2],1.8,0,17*sm((pi_[:,1]+80)/54)*sm((744-pi_[:,2])/15),u[:,1])
sweep('Forelock • question mark',[(-2,-84,655,3,2),(-10,-86,674,7,5),(-19,-84,688,13,8),(-19,-79,704,13.2,9),(-9,-71,724,11.7,9),(9,-59,738,9.8,8),(27,-44,739,8.3,6.7),(40,-35,731,6.1,5),(44,-31,721,3.9,3.1),(42,-30,714,.49,.4)],ahoge,axis=(.48,-1,.12),n=28,step=6,w=2.39)
# Hair ribbons use a smoothly transported local frame; all tubes are capped at both ends.
def hairbind(side):return vertical([(98,'Lock.04'+side),(190,'Lock.03'+side),(296,'Lock.02'+side),(391,'Lock.01'+side),(495,'Head')])
def lock(name,ps,s=1,axis=(0,1,0),bind='Head',phase=0,depth=0,n=40,step=6,ratio=.53,twist=0,ink=2,w=1.3,bow=.16,mirror=True):
 if mirror:ps=mir(ps,s)
 pts=spline([p if len(p)==5 else (*p,p[3]*ratio) for p in ps],step)
 last=None;rows=[];colors=[]
 theta=np.arange(n)*2*pi/n;f=np.cos(theta);h=np.sin(theta)
 for j,r in enumerate(pts):
  p=V(r[:3]);a=max(.075,r[3]);b=max(.064,r[4]);v=j/(len(pts)-1)
  T=V(pts[min(len(pts)-1,j+1),:3]-pts[max(0,j-1),:3]).normalized()
  A=V(axis(v) if callable(axis) else axis)
  if mirror:A.x*=s
  U=T.cross(A)
  if U.length<.14 and last:U=last-T*last.dot(T)
  if U.length<.002:U=T.orthogonal()
  U.normalize()
  if last and U.dot(last)<0:U=-U
  last=U
  U=Quaternion(T,s*(twist(v) if callable(twist) else twist*v))@U
  B=T.cross(U)
  rows.append(np.asarray(p)+np.outer(a*f,np.asarray(U))+np.outer(b*h*(1+.045*np.cos(5*theta+v*6))+a*bow*(.3-f*f),np.asarray(B)))
  colors.extend(pearl(f,h,r[2],phase,depth,1.5*np.cos(11*theta+phase+v*4),v))
 return grid(name,rows,np.array(colors),bind,w=w,ink=ink)
for s,side in pair():
 lock('Temple • comb line'+side,[(44,-83,648,1),(69,-109,616,14),(84,-112,568,19),(92,-110,531,17),(99,-100,504,11),(102,-90,488,.13)],s,axis=(-.5,1,0),ratio=.68,w=1.02,phase=.65)
 lock('Temple • fold'+side,[(62,-85,644,2),(100,-87,605,11),(121,-79,558,19),(127,-62,511,21),(121,-52,464,19),(111,-62,434,13),(95,-64,421,.12)],s,axis=(-.66,1,0),ratio=.58,w=1.04,phase=1.2)
 lock('Temple • sword'+side,[(127,-47,542,2),(132,-61,498,9),(132,-64,461,11),(116,-69,438,7),(105,-67,423,4),(88,-66,420,.12)],s,axis=(-.7,1,0),w=1.05,phase=2.4)
 lock('Temple • wingtip'+side,[(93,-28,629,1),(122,-22,592,19),(141,-12,554,17),(159,-19,520,15),(180,6,500,10),(202,29,493,5.6),(222,47,498,.14)],s,axis=(-.47,1,.22),ratio=.60,w=1.69,ink=0,phase=3)
 lock('Temple • feather'+side,[(102,-9,597,1.2),(144,2,558,7.3),(156,3,527,9.2),(176,18,501,7.4),(194,43,493,.14)],s,axis=(-.35,1,0),ratio=.53,w=.95)
 lock('Temple • arc'+side,[(95,11,637,.1),(134,7,601,5.6),(167,8,566,5),(189,23,531,4.4),(189,32,510,2.6),(179,36,501,.12)],s,axis=(-.6,1,.2),ratio=.66,w=1.45,ink=0)
 # Narrow secondary forks intercept the silhouette, independent of the viewing direction.
 lock('Temple • filament'+side,[(83,-92,614,.1),(108,-98,581,4),(120,-93,535,4),(130,-70,489,3.6),(126,-71,450,2.9),(109,-67,434,.13)],s,axis=(-.71,1,0),ratio=.41,w=.74,ink=3)
 lock('Cheek • curl'+side,[(115,-28,556,9),(131,-24,495,22),(131,-30,446,25),(123,-34,411,21),(98,-55,384,19),(87,-78,359,16),(94,-86,337,12),(106,-86,330,7),(113,-90,330,.13)],s,axis=lambda t:(-.69-.32*sin(pi*t),1,.18),bind=hairbind(side),phase=2.1,twist=lambda t:.41*sin(2*pi*t),ratio=.7,w=1.52,ink=1)
 lock('Cheek • cleft'+side,[(143,-25,482,2),(142,-27,451,12),(130,-47,408,12),(107,-69,386,11),(105,-77,370,8),(114,-78,364,3),(124,-72,366,.11)],s,axis=(-.82,1,0),ratio=.59,w=1.3,bind=hairbind(side))
 lock('Cheek • return'+side,[(126,-37,448,1),(111,-57,405,6),(86,-76,380,6),(77,-91,353,4),(84,-90,332,2),(95,-91,325,.13)],s,axis=(-.32,1,0),ratio=.63,w=1.1,ink=2,bind=hairbind(side))
 lock('Nape • root'+side,[(109,29,583,7),(126,28,517,26),(125,28,473,28),(128,18,429,32),(118,9,405,28),(120,4,382,20),(137,8,371,11),(145,12,375,.2)],s,ratio=.78,axis=(-.88,1.,0),phase=2.,depth=14,bind=hairbind(side))
