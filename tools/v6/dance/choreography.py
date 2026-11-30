"""Authored 15-second Starlight Step score, in real metres/seconds.

Body-facing coordinates +Y front, -X anatomical left. These curves are artist
control points, not animation produced by moving static meshes or a camera.
"""
from __future__ import annotations
import bisect, math

FPS=30
SAMPLES=450
NAME='Suzu V6 | Starlight Step'
FACE_NAME='Suzu V6 | Starlight Step • native expressions'
TAU=2*math.pi
BEAT=60/110.0
PHRASES=(('Ignition',0.0,3.5),('Constellation steps',3.5,7.5),('Petal turn',7.5,11.5),('Star signature',11.5,15.0))
# Camera/audit suggestions: native Blender 1-based, see actual geometry study.
HERO=(1,27,45,78,122,146,184,224,248,274,310,439)

def clamp(a,lo=0.,hi=1.):return max(lo,min(hi,a))
def s(x):
    u=clamp(x);return u*u*(3-2*u)
def q(x):
    u=clamp(x);return u**3*(10+u*(-15+6*u))
def mix(a,b,u):return a+(b-a)*u
def pulse(t,c,w):
    u=abs(t-c)/w
    return .5*(1+math.cos(math.pi*u)) if u<1 else 0.

def table(rows,t):
    """Monotone cubic Hermite with coordinated, finite tangents at every cue."""
    ts=[r[0]for r in rows]
    if t<=ts[0]:return rows[0][1:]
    if t>=ts[-1]:return rows[-1][1:]
    j=bisect.bisect_right(ts,t)-1;h=ts[j+1]-ts[j];u=(t-ts[j])/h
    def m(k,a):
        if k==0 or k==len(rows)-1:return 0.
        l,r=ts[k]-ts[k-1],ts[k+1]-ts[k]
        dy=(rows[k][a]-rows[k-1][a])/l;dz=(rows[k+1][a]-rows[k][a])/r
        return 0. if dy*dz<=0 else (3*(l+r))/((2*r+l)/dy+(r+2*l)/dz)
    return tuple((2*u**3-3*u*u+1)*rows[j][a]+(u**3-2*u*u+u)*h*m(j,a)+
                 (-2*u**3+3*u*u)*rows[j+1][a]+(u**3-u*u)*h*m(j+1,a)
                 for a in range(1,len(rows[0])))

YAW=((0,-5),(.62,4),(1.18,-4),(1.72,7),(2.48,-10),(3.25,3),
     (3.50,-8),(4.16,14),(4.75,7),(5.22,-10),(5.83,-17),(6.36,6),(6.93,12),(7.52,-17),
     (7.66,0),(8.08,42),(8.53,94),(8.99,171),(9.36,222),(9.83,280),(10.33,329),
     (10.88,360),(11.24,366),(11.54,360),(12.15,375),(12.74,353),(13.39,365),
     (13.92,355),(14.44,365),(15,365))
# Root moves intentionally with weight and turns; never global orbit-only.
BODY=((0,-.047,.005,.002),(.30,-.081,.012,-.031),(.83,-.075,.018,-.024),
      (1.14,-.018,.009,.006),(1.36,.064,.019,.000),(1.76,.075,.012,-.031),
      (2.02,.044,.019,-.018),(2.32,-.079,.015,-.028),(2.61,-.092,.010,-.037),
      (2.97,-.074,.010,-.017),(3.29,-.025,.014,.006),(3.65,-.041,.0,-.006),
      (4.03,.058,.009,.016),(4.22,.126,.024,.020),(4.56,.164,.015,.016),
      (4.91,.185,.018,.019),(5.22,.157,.010,.015),(5.64,-.035,-.010,-.012),
      (5.91,-.142,-.024,-.044),(6.20,-.142,-.018,-.027),(6.44,-.097,.011,.010),(6.65,-.045,.02,.017),
      (7.18,-.047,.008,.017),(7.54,-.070,-.014,.014),(7.97,-.067,.005,.021),
      (8.42,-.018,.037,.023),(8.86,.015,.039,.012),(9.23,.020,-.006,.013),
      (9.49,-.045,-.060,.018),(9.80,-.071,-.088,.016),(10.20,-.043,-.053,.013),(10.74,-.045,-.020,.011),
      (11.19,-.023,-.021,.024),(11.63,-.019,-.004,.016),(12.14,-.019,.005,.018),
      (12.58,.027,.009,.015),(13.10,.041,.016,.023),(13.48,.022,.010,.017),
      (14.03,.002,-.005,.009),(14.42,.072,.014,.001),(15,.076,.018,.007))
SPOT=((0,-2),(.65,4),(1.25,-7),(1.87,1),(2.30,8),(2.98,-4),(3.48,3),
      (4.06,-5),(4.9,4),(5.63,11),(6.43,-8),(7.0,-6),(7.55,10),(7.81,-11),
      (8.13,-32),(8.49,-53),(8.79,-51),(9.06,1),(9.25,48),(9.53,51),
      (10.02,42),(10.49,22),(10.90,1),(11.30,-6),(11.58,2),(12.1,-5),
      (12.7,3),(13.28,0),(13.82,6),(14.35,-3),(15,-3))
HEADBANK=((0,4),(.50,-8),(1.05,-3),(1.53,10),(2.02,8),(2.6,-6),(3.13,-5),
          (3.7,3),(4.25,-9),(4.80,-5),(5.32,7),(5.92,4),(6.52,-4),
          (7.2,6),(7.60,-4),(8.25,-5),(8.82,-3),(9.2,4),(10.25,-4),
          (10.78,4),(11.23,8),(11.72,-5),(12.30,7),(12.86,-5),(13.44,4),(14.21,-12),(15,-12))

RIGHT=((0,.240,.100,1.095),(.32,.262,.120,1.195),(.73,.211,.160,1.403),
       (1.14,.182,.157,1.427),(1.44,.245,.134,1.250),(1.76,.393,.103,1.115),
       (2.10,.364,.119,1.037),(2.48,.198,.214,1.184),(2.82,.152,.225,1.265),
       (3.17,.214,.200,1.324),(3.50,.323,.094,1.276),(3.89,.412,.112,1.371),
       (4.18,.341,.131,1.500),(4.52,.244,.158,1.433),(4.97,.183,.218,1.238),
       (5.44,.318,.193,1.166),(5.83,.371,.098,1.015),(6.23,.405,.116,1.185),
       (6.63,.290,.091,1.313),(7.09,.215,.152,1.282),(7.5,.152,.216,1.268),
       (7.86,.107,.214,1.261),(8.45,.129,.208,1.247),(8.96,.167,.196,1.268),
       (9.36,.258,.170,1.302),(9.84,.414,.147,1.353),(10.20,.424,.129,1.545),
       (10.65,.350,.127,1.509),(11.04,.286,.131,1.337),(11.5,.197,.142,1.124),
       (11.95,.276,.086,1.107),(12.25,.308,.145,1.249),(12.62,.252,.210,1.319),
       (13.03,.326,.123,1.255),(13.42,.350,.084,1.128),(13.78,.286,.178,1.202),
       (14.06,.204,.175,1.362),(14.37,.178,.138,1.430),(15.0,.181,.135,1.430))
LEFT=((0,.355,.038,1.044),(.45,.397,.063,1.018),(.93,.402,.103,1.011),
      (1.39,.401,.132,1.177),(1.81,.248,.152,1.367),(2.14,.185,.154,1.421),
      (2.47,.217,.189,1.351),(2.82,.445,.155,1.164),(3.16,.374,.113,1.062),
      (3.5,.259,.094,1.136),(3.98,.262,.154,1.120),(4.39,.273,.186,1.238),
      (4.8,.388,.092,1.317),(5.13,.427,.119,1.412),(5.48,.383,.146,1.565),
      (5.85,.467,.139,1.616),(6.15,.390,.154,1.515),(6.52,.323,.109,1.160),
      (6.93,.340,.118,1.302),(7.27,.285,.175,1.351),(7.56,.162,.202,1.313),
      (7.97,.106,.223,1.284),(8.49,.116,.218,1.277),(8.97,.139,.203,1.287),
      (9.40,.193,.190,1.335),(9.93,.313,.158,1.353),(10.40,.408,.078,1.160),
      (10.84,.353,.096,1.293),(11.18,.300,.080,1.160),(11.5,.237,.101,1.082),
      (11.94,.214,.198,1.285),(12.30,.270,.131,1.434),(12.63,.304,.092,1.338),
      (13.06,.257,.126,1.164),(13.39,.208,.192,1.229),(13.79,.266,.143,1.327),
      (14.12,.354,.115,1.105),(14.42,.276,.125,.983),(15,.263,.136,.984))

# Each entry: swing start/end, exact abutment (X Y), yaw when planted, lift,
# and named support (toe taps deliberately keep the heel elevated).
STEPS={
'L':(
  (1.26,1.73,(-.184,.148),-18,.051,'tap'),
  (1.93,2.32,(-.143,.105),-9,.048,'plant'),
  (4.21,4.74,(.065,.127),8,.056,'tap'),
  (5.05,5.66,(-.221,.121),-9,.062,'plant'),
  (7.045,7.45,(-.143,.111),-10,.033,'plant'),
  (8.26,8.83,(.082,.003),128,.040,'pivot'),
  (9.57,10.14,(-.129,.145),279,.042,'pivot'),
  (10.53,10.92,(-.152,.112),355,.039,'plant'),
  (12.67,13.08,(-.166,.222),365,.058,'tap'),
  (13.21,13.58,(-.106,.122),357,.055,'plant'),
  (14.43,14.72,(-.155,.230),345,.044,'tap'),
 ),
'R':(
  (.40,.81,(.142,.186),20,.042,'tap'),
  (.91,1.21,(.102,.108),5,.037,'plant'),
  (2.41,2.81,(.163,.171),20,.046,'tap'),
  (2.98,3.30,(.116,.111),9,.033,'plant'),
  (3.49,4.06,(.268,.129),11,.067,'plant'),
  (5.86,6.43,(.053,.109),-1,.062,'plant'),
  (6.61,7.02,(.146,.147),11,.050,'plant'),
  (7.67,8.18,(-.012,.252),74,.052,'pivot'),
  (8.91,9.46,(-.155,-.185),200,.051,'pivot'),
  (10.155,10.52,(.135,.081),317,.032,'pivot'),
  (11.00,11.43,(.102,.104),366,.041,'plant'),
  (11.69,12.08,(.158,.222),374,.061,'tap'),
  (12.20,12.60,(.111,.113),365,.057,'plant'),
  (13.64,14.00,(.121,.157),374,.041,'tap'),
  (14.06,14.42,(.104,.109),370,.049,'plant'),
 )}
START={'L':((-.103,.116),-8),'R':((.102,.125),8)}

def heading(t):return table(YAW,t)[0]

def plant_pose(t,position,angle,kind,landing):
    if kind=='tap':return (position[0],position[1],0.,angle,-17.,True,'toe tap')
    spin=s((t-7.43)/.23)*(1-s((t-10.99)/.28))
    follow=clamp(heading(t)-angle,-45.,62.)
    dy=angle+spin*follow*.88
    roll=-(4.6+2.3*pulse(t,landing+.17,.21))*spin
    return (position[0],position[1],0.,dy,roll,True,'ball pivot' if spin>.04 else 'sole plant')

def foot(side,t):
    p,angle=START[side];kind='plant'
    end=0.
    for a,b,d,da,height,mode in STEPS[side]:
        if t<a:return plant_pose(t,p,angle,kind,end)
        if t<b:
            u=clamp((t-a)/(b-a));v=q(u)
            ra=plant_pose(a,p,angle,kind,end)
            rb=plant_pose(b,d,da,mode,b)
            z=height*(math.sin(math.pi*u)**2)
            sy=1 if side=='R' else -1
            swoop=math.sin(math.pi*u)**2
            # Right turn step intentionally arcs around the support heel,
            # rather than crossing over it at the exact rear-view peak.
            skirt_step=(-.115 if side=='R' and abs(a-8.91)<.01 else
                        .096 if side=='R' and abs(a-10.155)<.01 else
                        -.028 if side=='L' and abs(a-9.57)<.01 else .018)
            arc_y=(-.033 if side=='L' and abs(a-8.26)<.01 else
                   .054 if side=='L' and abs(a-9.57)<.01 else +.016)
            x=mix(p[0],d[0],v)+sy*skirt_step*swoop
            yy=mix(p[1],d[1],v)+arc_y*swoop
            # Follow the exact real heading/heel state at both support
            # boundaries. Endpoint derivatives emerge from the old/new stance
            # weighted Hermites, avoiding a single-frame planted twist.
            e=.008
            ddl=(plant_pose(a+e,p,angle,kind,end)[3]-plant_pose(a-e,p,angle,kind,end)[3])/(2*e)
            ddr=(plant_pose(b+e,d,da,mode,b)[3]-plant_pose(b-e,d,da,mode,b)[3])/(2*e)
            turn=mix(ra[3],rb[3],v)+(b-a)*(ddl*u*(1-u)**3-ddr*(1-u)*u**3)
            roll=mix(ra[4],rb[4],v)-(13.0+7.0*height/.07)*swoop
            return (x,yy,z,turn,roll,False,'swing')
        p,angle,kind,end=d,da,mode,b
    return plant_pose(t,p,angle,kind,end)

def torso(t):
    x,y,z=table(BODY,t)
    beat=TAU*t/BEAT
    e=1-s((t-14.37)/.5)
    z-=.014*(.50-.50*math.cos(beat-.25))*e+.006*pulse(t,4.14,.18)
    z+=.009*pulse(t,7.63,.21)+.009*pulse(t,10.40,.32)
    y+=.006*math.sin(beat*.5+.2)*e
    bank=8.7*math.sin(beat*.5-.32)*e + 5.1*pulse(t,12.20,.44)+5.0*pulse(t,14.68,1.02)
    pitch=2.5+3.5*math.sin(beat*.5+.15)*e-3.6*pulse(t,8.81,.61)
    sway=math.sin((t+.08)*TAU/1.69)
    twist=11.0*sway*(.31+.69*s((t-3.45)/.50)*(1-s((t-7.32)/.3)))
    return (x,y,z,heading(t),bank,pitch,twist,table(SPOT,t)[0],table(HEADBANK,t)[0])

def hands(side,t):
    u,y,z=table(RIGHT if side=='R' else LEFT,t)
    sign=1 if side=='R' else -1
    bend=.5+.5*math.sin(t*4.0+sign*.7)
    path=(sign*u,y,z)
    # Directed overlap comes via distal wrist and individual knuckles.
    star=sum(pulse(t,c,w) for c,w in ([(1.14,.42),(2.8,.41),(14.6,.81)] if side=='R'else[(2.13,.41),(6.9,.51),(12.28,.42)]))
    star=clamp(star)
    spread=s((u-.228)/.158)
    raised=s((z-1.00)/.487)
    direction=(sign*mix(.42,.92,spread),.15+.08*bend,mix(-1.05,.95,raised)+.32*star)
    normal=(sign*mix(-.63,-.08,max(raised,spread)),mix(.24,.96,max(raised,spread)),.185*math.sin(t*1.7+sign))
    return path,direction,normal,star

# Hand poses measured around actual knuckle hinge directions. Each cue holds
# a resolved silhouette then eases into the next; L/R don't hit the same note.
FINGER_POSES={
 'orchid':((24,28,20,-4),(9,16,11,-2),(35,45,24,-5),(40,52,26,3),(14,24,12,4)),
 'point':((32,31,19,-4),(5,5,4,-3),(36,59,34,-4),(49,64,34,0),(54,61,33,2)),
 'petal':((21,25,17,-2),(13,22,12,0),(24,32,16,-1),(32,40,20,1),(39,44,26,5)),
 'tuck':((38,33,24,-4),(41,58,29,-1),(47,65,32,-4),(52,66,31,3),(53,65,28,6)),
 'v_sign':((32,28,23,-5),(5,7,5,9),(9,11,7,-7),(55,71,31,3),(58,72,31,7)),
 'soft_close':((27,31,17,-3),(29,50,19,-2),(34,52,24,-3),(39,56,25,3),(41,57,29,4)),
}
FINGER_CUES={
 'L':((0,'petal'),(.81,'orchid'),(1.43,'soft_close'),(1.90,'point'),(2.31,'orchid'),(3.40,'tuck'),
      (4.00,'petal'),(4.75,'v_sign'),(5.02,'petal'),(5.81,'point'),(6.39,'orchid'),(6.97,'point'),
      (7.61,'soft_close'),(8.70,'soft_close'),(9.19,'orchid'),(9.91,'petal'),(10.37,'orchid'),
      (11.14,'tuck'),(11.92,'petal'),(12.29,'point'),(12.80,'v_sign'),(13.54,'soft_close'),(14.20,'tuck'),(15,'orchid')),
 'R':((0,'soft_close'),(.69,'point'),(1.12,'orchid'),(1.83,'petal'),(2.43,'tuck'),(2.99,'orchid'),
      (3.85,'point'),(4.30,'petal'),(4.85,'orchid'),(5.67,'soft_close'),(6.17,'tuck'),(6.94,'v_sign'),
      (7.56,'soft_close'),(8.52,'soft_close'),(9.18,'orchid'),(9.74,'petal'),(10.31,'point'),
      (10.73,'orchid'),(11.34,'tuck'),(11.95,'orchid'),(12.56,'point'),(13.02,'petal'),(13.75,'soft_close'),
      (14.38,'v_sign'),(15,'v_sign')),
}

def gesture(side,t):
    cues=FINGER_CUES[side]
    j=max(0,min(len(cues)-2,bisect.bisect_right([v[0]for v in cues],t)-1))
    a,x=cues[j];b,y=cues[j+1]
    u=q((t-a)/(b-a))
    return tuple(tuple(mix(n,m,u)for n,m in zip(v,w))for v,w in zip(FINGER_POSES[x],FINGER_POSES[y]))

def expression(t):
    e={
      'Fcl_MTH_Up':.34+.030*math.sin(t*2.7)+.07*pulse(t,14.55,.65),
      'Fcl_MTH_Fun':.16+.042*math.sin(t*2.2+.8),
      'Fcl_MTH_Joy':sum(pulse(t,c,w)*a for c,w,a in [(1.08,.56,.62),(2.63,.61,.54),(4.17,.38,.30),
          (6.66,.47,.32),(10.48,.62,.55),(12.19,.40,.36),(14.54,.73,.37)]),
      'Fcl_BRW_Fun':.16+.15*pulse(t,1.17,.54)+.18*pulse(t,14.52,.63),
    }
    full=max(pulse(t,c,w)for c,w in ((.54,.126),(1.91,.120),(3.23,.125),(5.91,.122),
                                    (7.52,.122),(9.19,.135),(11.16,.131),(12.78,.118),(14.03,.117)))
    e['Fcl_EYE_Close']=full
    e['Fcl_EYE_Close_L']=pulse(t,6.34,.225)*(1-full)*.96
    e['Fcl_EYE_Joy_L']=pulse(t,4.86,.295)*(1-full)*.93
    e['Fcl_EYE_Joy']=pulse(t,14.63,.38)*(1-full)*.30
    e['Fcl_MTH_Fun']*=1-.66*e['Fcl_MTH_Joy']
    e['Fcl_MTH_Up']*=1-.72*e['Fcl_MTH_Joy']
    return e
