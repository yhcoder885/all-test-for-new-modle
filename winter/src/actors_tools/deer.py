from geometry import *
from nets import *
from pathlib import Path
import scipy.interpolate
import time
t=time.time()
def info(*s):print(round(time.time()-t,2),*s,flush=True)
field=ImplicitShape([-1.014,-1.03,-.464],[1.39,1.091,.464],.0095)
# The back, abdomen and waist are modelled along a guided longitudinal ridge.
half=[[ -.814,-.001,.003,.007],[-.786,-.102,.119,.114],[-.754,-.155,.182,.161],[-.674,-.187,.249,.184],[-.536,-.199,.315,.203],[-.411,-.185,.303,.18],[-.306,-.17,.299,.17],[-.131,-.223,.303,.198],[.06,-.287,.321,.232],[.303,-.305,.349,.238],[.476,-.26,.375,.213],[.575,-.154,.345,.155],[.651,-.067,.278,.085],[.68,.12,.14,.01]]
def flanks(stations,blend,part):
 points=np.array(stations);x0=points[0,0];x1=points[-1,0]
 func=scipy.interpolate.PchipInterpolator(points[:,0],points[:,1:])
 def fn(X,Y,Z):
   knots=np.clip(X,x0,x1)
   lo,hi,rad=np.moveaxis(func(knots),-1,0)
   h=.5*(hi-lo)
   u=(Y-(lo+hi)*.5)/h
   side=rad*(1.-.094*np.clip(u,-1.,1.))
   return (np.sqrt(u*u+(Z/side)**2)-1)*np.minimum(h,rad)+np.abs(X-knots)
 field.field([x0,points[:,1].min(),-points[:,3].max()],[x1,points[:,2].max(),points[:,3].max()],blend,part,fn)
flanks(half,.063,0)
ball=field.ball;leg=field.limb
# shoulder blades, throat, ruff, neck and poll
leg([.425,.154,0],[.749,.622,0],.224,.123,.116,1)
ball([.579,.192,0],[.292,.148,.162],.085,1,.97)
ball([.524,.114,0],[.29,.133,.144],.097,1,1.35)
ball([.428,.229,0],[.217,.162,.173],.079,0,.58)
ball([.742,.638,0],[.156,.148,.123],.037,2,-.078)
ball([.838,.615,0],[.156,.141,.128],.067,2,-.394)
ball([.839,.568,0],[.122,.118,.132],.043,2,-.281)
ball([.955,.568,0],[.179,.093,.083],.042,2,-.465)
ball([.978,.493,0],[.144,.059,.076],.036,2,-.27)
ball([1.070,.499,0],[.085,.076,.082],.027,2,-.245)
# Subtle muscle separations around the lateral orbit, jaw and poll.
for s in [-1,1]:
 ball([.856,.681,.084*s],[.078,.041,.048],.017,2,-.446)
 ball([.774,.734,.067*s],[.046,.063,.049],.027,2,-.23)
 ball([.355,.067,.116*s],[.146,.236,.113],.048,0,.34)
 ball([-.498,.035,.115*s],[.203,.25,.136],.053,0,-.141)
roots=[[0,0,0],[.428,.121,0],[.742,.647,0],[-.688,.168,0]]
leg([-.688,.168,0],[-.867,.027,0],.078,.046,.028,3)
ball([-.839,.021,0],[.091,.057,.071],.043,3,.76)
# Four articulated chains: humerus/femur, forearm/shank, metapodial bone and hoof.
for s in [-1,1]:
 for front in [False,True]:
  b=len(roots)
  if front:
   A=[.426,.061,.139*s];B=[.32,-.287,.143*s];C=[.433,-.564,.137*s];D=[.41,-.814,.142*s]
   leg(A,B,.113,.069,.062,b)
   ball([.411,-.119,.154*s],[.116,.211,.085],.038,b,-.188)
   leg([.337,-.224,.154*s],[.422,-.481,.14*s],.08,.043,.047,b+1)
   leg(B,C,.064,.039,.027,b+1)
   ball(C,[.047,.067,.042],.012,b+1,.029)
  else:
   A=[-.522,.051,.132*s];B=[-.409,-.294,.124*s];C=[-.619,-.543,.137*s];D=[-.582,-.811,.143*s]
   leg(A,B,.151,.079,.056,b)
   ball([-.539,-.108,.134*s],[.191,.22,.121],.049,b,.297)
   ball([-.563,-.21,.141*s],[.145,.176,.103],.042,b,.778)
   leg([-.539,-.221,.136*s],[-.632,-.523,.13*s],.111,.043,.034,b+1)
   leg(B,C,.071,.042,.047,b+1)
   ball(C,[.052,.073,.047],.018,b+1,-.19)
  X,Y,Z=D
  leg(C,D,.032,.028,.018,b+2)
  ball([X-.013,Y-.004,Z],[.041,.046,.044],.019,b+2,-.468)
  leg([X,Y-.007,Z],[X+.021,Y-.067,Z],.037,.043,.017,b+3)
  for d in [-1,1]:
   ball([X+.047,Y-.091,Z+.026*d],[.066,.042,.026],.006,b+3,-.399)
   ball([X-.031,Y-.037,Z+.029*d],[.014,.021,.013],.012,b+3,-.293)
  roots.extend([A,B,C,D])
P,F=field.mesh();info('surface',len(P),len(F))
A=adjacency(len(P),F)
for k in range(6):P+=.38*(A@P-P)
N=normals(P,F)
# Fluting around the eye follows its local bony orbit.
X,Y,Z=P.T
def step(v):
 a=np.clip(v,0.,1.);return a*a*(3.-2*a)
def spot(x,y,z,a,b,c):
 return np.exp(-(((X-x)/a)**2+((Y-y)/b)**2+((np.abs(Z)-z)/c)**2))
def brow():
 eyes=spot(.856,.643,.126,.031,.025,.039)
 lip=spot(1.069,.462,.051,.067,.007,.052)
 nostril=spot(1.112,.524,.057,.018,.012,.022)
 return -.015*eyes-.009*lip-.016*nostril
P+=brow()[:,None]*N
weights=field.weigh(P,len(roots))
for k in range(13):weights+=.71*(A@weights-weights)
nn=np.argsort(-weights,axis=1)[:,:3];w=np.take_along_axis(weights,nn,axis=1);w/=w.sum(1)[:,None]
info('bind',len(roots))
N=normals(P,F)
cell=np.clip(np.sin((X+N[:,1])*.4*np.pi)*.01,0,.01)
# Natural markings, in sRGB. They remain pinned to rest coordinates when the animal banks and jumps.
shade=.76+.136*step((X+.69)*3)-.178*step((Y-.154)*4)+.141*np.cos((Y+.041)*11)
color=np.array([117.,82.,61.])[None]*shade[:,None]
def tone(rgb,f):
 global color
 q=np.clip(f,0,1)[:,None]
 color=color*(1-q)+np.array(rgb)[None]*q
tone([176.,139.,107.],step((X+.48)*4)*step((.26-X)*6)*step((Y+.184)*4)*.684)
tone([105,74,56],step((-.046-Y)*4))
tone([55.,42.,36.],step((-.186-Y)*8))
tone([43,34,30],step((-.51-Y)*16))
tone([208,178,147],step((-.724-Y+.021*np.sin(28*X))*14))
tone([48,39,34],step((-.862-Y-.285*(X-np.round((X-.45)/1.04)*1.04-.448))*72))
tone([223,198,160],step((-.617-X-.376*Y)*9)*step((Y+.329)*9))
tone([225,204,176],step((-.124-Y-.13*X)*18)*step((X+.371)*7)*step((.291-X)*11))
tone([225,206,174],step((X-.357+.147*Y)*4.1)*step((Y+.282)*4)*step((.769-X-.191*Y)*10))
tone([202,178,149],step((X+.66)*3.3)*step((-.137-Y)*12)*step((.542-X)*4.)*step((Y+.378)*18)*step((-.29-X)*12))
tone([167,131,86],spot(.699,.421,0,.14,.143,.281)*.714)
tone([93.,68.,49.],step((X-.644)*10)*step((Y-.484)*9))
tone([95,66,45],spot(.911,.581,.088,.14,.145,.114))
tone([158,117,89],spot(.931,.634,.002,.111,.094,.093)*.813)
tone([215,185,141],spot(.849,.645,.128,.049,.041,.075))
tone([49,34,29],spot(.856,.643,.128,.031,.023,.054)*1.44)
tone([216,195,163],spot(1.001,.451,.056,.134,.04,.094))
tone([51,36,32],spot(1.051,.462,.061,.091,.005,.055)*1.33)
tone([46,38,33],step((X-1.043+.415*(Y-.527))*14)*step((Y-.461)*57))
tone([27,21,19],spot(1.111,.519,.059,.027,.016,.022))
rng=np.random.default_rng(34721)
color+=rng.normal(size=(len(P),1))*3.72
# Convert meshoptimizer's compact indices back to the shared set of retained vertices.
assert N.shape==P.shape
info('texture',len(P),'units')
type0=[dict(type='pelt',pos=P,index=F,normal=N,uv=color[:,:2]/255,tar=[19660,6380,2480,732])]
levels=simplify(type0)[0]
used=np.unique(np.concatenate(levels))
index=np.zeros(len(P),dtype=int)
index[used]=np.arange(len(used))
Q=P[used];indices=[index[f] for f in levels]
info('LOD',len(used),[len(f) for f in levels])
L=ao(Q,indices[0],.098,N[used])
info('AO',L.min(),L.max())
out=dict(p=b64(Q,'int16',23900),n=b64(N[used],'int8',127),w=b64(w[used],'uint8',255),b=b64(nn[used],'uint8'),c=b64((color[used]*L[:,None]).clip(0,255),'uint8'),i=[b64(f) for f in indices],root=roots)
Path('actors_hinds.js').write_text('const winterTeam='+json.dumps(out,separators=(',',':'))+';')
