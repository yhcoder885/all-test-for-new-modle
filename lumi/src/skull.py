group('02   Portrait  /  face and ears')
# Face latitudes. z, half-width, anterior Y, posterior Y, cheek hollowing.
# The independently shaped jaw/chin are interpolated once, before any camera is created.
latitude=spline([
 (399.65,3,-71,-65,0),(400.45,22,-89,-40,0),(402,37,-100,-22,0),
 (404.7,51,-109,3,0),(408,63,-115,22,0),(412,73,-121,40,0),
 (416.3,81,-125,55,0),(423,89,-129,73,0),(432,98,-131,89,.4),
 (440,104,-131.3,98,2.3),(445,108,-129.2,104,4),
 (450,113,-123.8,111,9),(456,119,-120.4,116,14),
 (466,125,-118.8,122,18),(483,130,-120.9,128,19),(502,133,-122.8,133,16),
 (524,135,-121,136,9),(554,136,-116,135,4),(594,129,-103,128,0),
 (633,109,-82,110,0),(657,83,-55,82,0),(671,51,-30,54,0),(677,23,-9,30,0),(678,2,8,12,0)],4)
assert np.all(np.diff(latitude[:,0])>0)
eyeplane=spline([(0,-119),(10,-116),(24,-111),(38,-103),(56,-90),(71,-79),(83,-65.7),(96,-51),(106,-34),(121,-8),(139,18)],8)
def anterior(x,z,row=None):
 r,a,b,h=row if row is not None else lerp(z,latitude)
 t=abs(x)/r;co=sqrt(max(0,1-t*t))
 # Wider lateral plane to carry the outer corners of the eyes in true profile.
 socket=h*S(t/.57)*(1+.23*S((t-.52)/.3))*S(co/.63)
 base=.5*(a+b-(b-a)*co)+.56*socket
 f=S((abs(x)-2)/29)*S((z-394)/39)*S((585-z)/82)*S(co/.53)
 y=np.interp(abs(x),eyeplane[:,0],eyeplane[:,1]) + (z-462)*.021 - 4.7*S((461-z)/35)-8.2*exp(-((z-425)/21)**2)*S((64-abs(x))/39)
 return base+(y-base)*f
rows=[]
for z,r,a,b,h in latitude:
 row=[]
 for t in np.arange(144)*2*pi/144:
  x=r*sin(t)
  y=anterior(x,z,(r,a,b,h)) if cos(t)>0 else .5*(a+b-(b-a)*cos(t))
  row.append((x,y,z))
 rows.append(row)
def complexion(p,n,u):
 x,y,z=p.T
 blush=np.exp(-((abs(x)-76)/23)**2-((z-437)/14)**2)
 shade=.91*sm((z-490)/50)+.82*sm((y+54)/75)+.28*sm((429-z)/30)*sm((y+125)/70)
 return np.array([255,245,239])-np.outer(blush,[1,11,17])-np.outer(shade,[5,25,23])
head=grid('Face • jaw and orbit',rows,complexion,'Head',w=1.97,ink=1)
head.data.materials[0]=skinmat
x,y,z=vecs(head.data).T
attr(head.data,'Warmth',np.exp(-((abs(x)-73)/27)**2-((z-439)/17)**2)*.8)
def surface_tree(o):return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
headtree=surface_tree(head)
def fy(x,z):
 hit=headtree.ray_cast((x,-320,z),(0,1,0))[0]
 if hit is None:raise ValueError(('missing face',x,z))
 return hit.y
X=295;Z=801
def cheek(i,j,gap=1.7):return (i-X,fy(i-X,Z-j)-gap,Z-j)
for s,side in pair():
 # thick raised helix, inset peach scapha and antihelix, continuously closed.
 guide=[(104,1,472,15,11),(122,9,473,25,12),(142,22,479,22.6,10.6),
 (161,36,485,15.5,8.2),(176,48,490,8.2,4.6),(189,59,495,.35,.24)]
 sweep('Ear • leaf'+side,mir(guide,s),skin,axis=(.51*s,-1,0),n=28,w=1.3,ink=1)
 sweep('Ear • concha'+side,mir([(124,-4,470,.1),(135,1,476,14.6,2.1),(148,10,483,12,1.6),(160,20,487,8.2,1.4),(179,44,492,.22)],s),tone('ffd8cd','f3a99e','ce8a86'),axis=(.54*s,-1,0),n=20,w=.36,ink=2)
 sweep('Ear • inner fold'+side,mir([(136,1,469,.1),(146,9,477,3.2),(155,16,482,3.4),(173,35,490,.1)],s),skin,n=12,ratio=.55,axis=(.47*s,-1,0))
