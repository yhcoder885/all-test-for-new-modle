#!/usr/bin/env python3
"""Final performance of the effects. Run this once, in order, for reproducible variations."""
from foley import *
import argparse
m=Stage()
p=m.place
take=m.take
wind=m.wind

def march():
    # Each entry comes from the local camera's heel-strike curve.
    steps=[.29,.78,1.26,1.72,2.14,2.53,3.06,3.53,3.94,4.38,4.80,5.33,
           5.78,6.17,6.62,7.09,7.59,8.02,8.40,8.88,9.37,9.82,10.25,10.64,11.16,11.64,12.05,12.49]
    events=[.283,2.438,3.542,7.698,4.106,12.318,9.261,2.974,1.253,5.018,9.831,6.24,10.91,2.44,
            3.547,7.694,9.279,1.264,4.106,9.831,5.018,.284,2.973,7.695,12.318,3.545,2.438,9.261]
    for i,(when,k) in enumerate(zip(steps,events)):
        feet=.22*(-1)**i+U(-.043,.036)
        fade=interp([(0,1.3),(1.4,1.4),(4,-2.7),(7,-.8),(8,-4.3),(9,-4.6),(11,-1.4),(12.5,-8.1)],when)
        pitch=U(.815,1.125)
        before=.069
        z=piece('foots',k-before,k+U(.203,.299),pitch,True,63,12800)
        p(when-before/pitch,z,U(-16.3,-12.3)+fade,True,feet,bus='contact',space='marsh',send=-14,
          fades=(.007,.062),label='wet tread')
        p(when-.004,heel(i,.7*feet),U(-20,-15.9)+fade,True,feet*.49,
          bus='contact',space='marsh',send=-15,label='plank deflection')
        if i%5 in (0,1,4):
            p(when+.022,grains(U(.136,.287)),U(-50,-42)+fade,pan=feet,bus='contact',width=.24)
        if i in [0,4,7,16,19,22,25]:
            p(when+U(.016,.051),droplets(.26,int(U(17,45))),U(-49,-41)+fade,
              pan=feet,width=.35,bus='contact')
    for t,d,f,lev,pan in [(.84,.37,98,-25,-.25),(3.08,.312,154,-29,.29),
                          (7.2,.731,126,-29,-.29),(11.52,.47,88,-33,.14),(12.46,.483,133,-26,.26)]:
        p(t,plank_stress(d,f),lev,True,pan,bus='contact',space='marsh',send=-12,label='joist gives')
    take(1.31,'foots',.98,2.09,-23,.871,True,91,6100,pk=True,pan=.34,bus='contact',
         space='marsh',send=-13,label='water rolls over end of board',fades=(.14,.076))

def squall():
    # Close rain, leeward side of the trunk and the delayed return off the cliffs.
    take(-.12,'storm',0,21,-30.6,1,False,66,17800,bus='weather',width=.91,fades=(.12,.72),
         automation=[(0,-5),(.79,-1),(2.7,.7),(3.35,2),(4.2,-1.4),(5.9,3.1),(7.7,1.1),
                     (8.2,-2),(9.7,-4.6),(10.9,-1.3),(12.75,-5.3),(14.6,-2.4),(19,-.51),(20.7,-5.6)],label='heavy rain around the lens')
    take(-.68,'storm',7.1,19.89,-33.8,.733,False,190,9200,reverse=True,bus='weather',width=1.04,
         automation=[(0,-.2),(2.1,3.1),(3.01,1.6),(4,0),(6.73,2.2),(8.2,-5),(10.3,-2),(12.3,-4),(16.4,-16)],fades=(.31,.76))
    for a,d,g,pn in [(0,3.3,-41,.47),(2.21,5.6,-43,-.56),(7.1,4.21,-39,.21),
                      (11.1,3.49,-44,-.3),(14.21,6.4,-42,.5)]:
        p(a,band(droplets(d,int(d*59)),0,10360),g-3.5,pan=pn,width=.6,bus='weather',fades=(.07,.44),
          space='marsh',send=-19,label='leaf and pool strikes')
    wind([(-.7,-44),(1.23,-37),(2.31,-30),(2.93,-26),(3.93,-33),(5.51,-25),
          (6.31,-31),(7.6,-33),(9.1,-36),(10.44,-29),(12.3,-34),(13.8,-39),
          (15.78,-31),(17.46,-23.8),(19.83,-29),(21.23,-48)],36,138,2.3,.93,
          pan=[(0,-.17),(2.31,.29),(3.43,-.29),(5.88,.12),(7.8,.03),(11.21,-.31),(18,.18),(21,0)],
          width=.25,label='rolling gust')
    wind([(0,-45),(2.32,-38),(2.73,-29.5),(3.88,-39),(5.31,-32),(6.18,-34),(8.51,-42),
          (9.8,-45),(10.79,-35),(11.86,-37),(12.91,-49),(16.6,-39),(18.29,-29),(20.4,-32),(21.02,-56)],
          117,550,3,.54,pan=[(0,.5),(3.8,-.47),(5.29,.49),(8.43,-.45),(17.87,.41),(21,-.46)],width=.67,label='wind in the field')
    wind([(1.68,-61),(2.78,-38),(3.71,-35),(4.59,-41),(5.53,-33),(6.9,-39),(7.71,-37),
          (9.1,-44),(10.03,-40),(10.83,-37),(11.63,-53)],665,2570,3.9,.92,
          pan=[(1,.77),(3.7,-.71),(5.33,.52),(7.92,-.45),(9,.54),(10,-.41),(11,-.7)],width=.78,label='wind passes the tree')
    for when,d,side,w in [(2.37,.91,-.8,-36),(3.24,.83,.66,-43),(4.86,.88,-.71,-37),
                          (6.22,.61,.56,-37),(7.7,.94,-.88,-38),
                          (8.21,.79,.91,-32),(8.56,.49,-.76,-35),(9.27,1.17,-.78,-32),
                          (10.3,.61,.81,-36),(17.21,.47,-.91,-38),(19.1,.87,-.88,-39)]:
        p(when,whip(d,374,2250,side),w,bus='rustle',label='wind in wet grass')
        p(when+.07,grains(d*.864),w+U(-3,1),pan=side*.6,width=.37,bus='rustle')
        p(when+.12,splinter(d*.71,42),w+7,True,side*.41,bus='rustle')
    take(8.19,'sands',.91,3.16,-41,.86,True,787,8370,pan=.37,bus='rustle',
         fades=(.23,.53),label='passing under leaves')
    p(5.171,plank_stress(.934,69),-26,True,-.18,bus='rustle',space='marsh',send=-10,
      label='trunk pitches in a gust')
    p(10.51,bedroll(3.22),-29.8,bus='mass',fades=(1.4,1.14),space='roof',send=-11,label='stone pressure builds')
    # Thunder is a cluster of differently distant pressure events, never a score.
    take(13.98,'storm',0,3.64,-28,.585,False,31,1025,bus='mass',pan=-.34,space='roof',
         send=-11,fades=(.05,1.1),label='reflected storm')
    for start,vol,f,d,pan in [(14.357,-12.64,183,.64,-.29),(14.593,-11.8,116,1.7,-.16),
                               (15.17,-12.9,79,2.7,.14),(15.71,-15.8,94,2.8,.29),(17.161,-17.8,67,3.4,.31)]:
        p(start,hit(d,f,31,.14,U(.037,.175),3.69),vol,True,pan,bus='mass',space='roof',send=-9,
          label='thunder travels along the opening')
    wind([(14.11,-54),(14.41,-34),(14.89,-31),(16.44,-28.7),(16.82,-30),(17.13,-25.6),(18.61,-30),(20.71,-47)],
          30,69,2.9,1.41,width=.18,bus='mass')
    take(15.7,'ocean',4.31,11.22,-30.5,1.17,False,186,9900,bus='weather',pan=-.32,
         space='roof',send=-13,fades=(1.7,.73),label='waterfall overhead')
    wind([(16.15,-47),(17.09,-37),(18.03,-31),(19.7,-30),(20.46,-27),(20.977,-35),(21.125,-72)],
          970,15600,1.96,1.29,width=.88,pan=[(16,-.66),(19.38,-.43),(21,.63)],label='leaving the rain')
    p(20.42,whip(.67,239,1740,.91),-35,bus='rustle',label='leaf caught at the edge of the roof')
    march()


def saltation():
    # J-cut of a few dry grains on top of the last drops from the rift.
    wind([(20.57,-62),(21.22,-43),(22.5,-42),(23.77,-47),(25.4,-37),(26.7,-41),(27.7,-37),
          (28.91,-33),(30.31,-39),(32.33,-54),(34.3,-51),(36.9,-40),(39.4,-31),(41.18,-25),(42.11,-51)],
          107,437,2.21,.73,pan=[(21,.32),(24,-.12),(27,.33),(29,.12),(36,-.36),(38,-.19),(41,.39)],
          width=.49,label='interior air')
    wind([(20.69,-53),(21.08,-49),(21.64,-38),(22.4,-34),(22.9,-46),(23.18,-34),(24.01,-49),
          (26.03,-43),(27.16,-47),(28.4,-42),(29.5,-45),(31.23,-52),(33,-61)],
          665,6910,2.1,1.8,width=.73,pan=[(21,.67),(22.21,-.67),(23.03,-.51),
          (24,.49),(25.66,-.46),(28,.51),(29,-.33),(31,.44)],label='sand sliding along the lip')
    p(20.78,sand(3.7,15250),-47,pan=-.48,bus='contact',fades=(.31,.44),label='grains make contact')
    take(21.12,'sands',5.62,6.878,-21.4,.935,True,380,14400,pk=True,pan=.33,space='dry',
         bus='contact',send=-12,label='heel imprint eroding',fades=(.19,.25))
    take(22.61,'sands',12.29,13.78,-21.9,1.012,True,275,15000,pk=True,pan=-.28,
         bus='contact',space='dry',send=-11,label='sandy slope shifts',fades=(.14,.21))
    steps=[24.20,24.83,25.54,26.18,26.89,27.52,28.34,30.2,31.2]
    for i,(when,k) in enumerate(zip(steps,[7.71,9.72,8.76,6.1,10.07,7.71,9.72,6.1,8.76])):
        pan=.15*(-1)**i
        rate=U(.7,1.05)
        lev=[-16,-17,-13,-16,-15,-14,-16.8,-21.8,-25.6][i]
        space='dry' if i<4 else 'chasm'
        take(when-.11/rate,'sands',k-.11,k+.28,lev,rate,True,52,13900,pk=True,pan=pan,
             bus='contact',space=space,send=-9 if i<5 else -4.7,fades=(.04,.08),label='sand compression')
        p(when-.01,hit(.311,U(150,233),63,.42,.0042,8.13),lev-4.3,True,pan,bus='contact',
          space=space,send=-7,label='impact through sand')
        sc=U(.249,.572)
        scuff=grains(sc)
        skit=sand(sc,1177)
        slide=[2.21,-1,7,1.1,-2.7,3.61,2.3,6.6,.31][i]
        p(when+(.02 if i%2 else -.019),scuff,lev-25-slide,pan=pan,width=.36,bus='contact',space=space,send=-13)
        p(when+(.134 if i%3 else -.056),skit,lev-29-slide*.53,pan=pan*2,width=.43,bus='contact',fades=(.053,.16))
    wind([(24.83,-64),(25.99,-49.2),(27.66,-33.61),(28.81,-33),(29.53,-27.6),
          (30.29,-32.66),(31.01,-31.1),(32.67,-45),(34.71,-54),(35.65,-40),(38.21,-38),(39.47,-30),
          (40.87,-23),(41.33,-28),(42.47,-36)],30,89,2.2,1.4,width=.223,order=3,
          bus='mass',space='chasm',send=-14,label='the expanding vault')
    p(26.72,steel(2.91,113),-31,True,.54,bus='contact',space='chasm',send=-1.7,
      label='contact with a buried iron hinge')
    p(28.4,bedroll(3.9,.81),-29.2,bus='mass',space='chasm',send=-6.73,fades=(1.71,1.51),
      label='air turning above the vault')
    take(29.34,'ocean',.81,3.5,-43.3,.86,False,73,481,reverse=True,bus='field',pan=.41,width=.51,space='chasm',
         send=-9.7,fades=(1.19,1.31),label='distant stone')
    p(30.81,splinter(.74,31),-38,True,.54,bus='contact',space='chasm',send=-.61,label='grit falling')
    # No movement for a moment. The first bird is heard beyond the next shot.
    take(33.63,'flight',.05,1.96,-29.5,.977,True,140,9700,pk=True,pan=.47,
         bus='flock',space='chasm',send=-1.36,label='far first crow')
    take(35.11,'flight',1.96,3.971,-22.7,1,True,87,13000,pk=True,pan=-.46,
         bus='flock',space='chasm',send=-8.3,label='alarm')
    take(35.99,'flight',3.81,5.97,-23,.848,True,150,11000,pk=True,pan=.46,
         bus='flock',space='chasm',send=-6.2,label='answer from the opening')
    for i,(tm,pn,rate,vol) in enumerate([(35.287,.42,1.18,-17.5),(35.8,-.43,.87,-17.3),
                                       (36.63,.11,1,-13.9),(37.77,-.69,1.27,-18.2)]):
        z=piece('wings',.141,.141+min(4.19,(39.4-tm)*rate),rate,i==2,60,16000)
        u=tgrid(len(z)/SR)
        a=ramp(u,0,1.134)
        p(tm,z,vol,True,pan=pn*(1.01-1.71*a) if i!=2 else .813-1.67*a,
          bus='flock',space='chasm',send=-7.8-i,fades=(.059,.41),label='flock lift')
    for tm,d,side,lev in [(35.53,.51,.88,-38),(36.48,.553,.86,-32),(36.97,.42,-.61,-36),
                          (37.18,.61,-.97,-29),(37.8,.417,.78,-33),(38.1,.58,-.95,-28),(38.45,.41,.94,-33)]:
        p(tm,whip(d,82,713,side),lev-1.25,bus='flock',space='chasm',send=-12,label='close wing')
        p(tm+.023,whip(d*.81,709,5100,side),lev-6.12,bus='flock')
    # Warm sand and the incoming ocean enter from the same side of the head.
    take(38.66,'sands',10.443,11.96,-22,.61,False,180,9200,pan=.32,pk=True,bus='weather',
         space='chasm',send=-11,fades=(.17,.366),label='abrasive blast')
    wind([(38.51,-57),(39.11,-39),(39.62,-35.7),(40.17,-31),(40.58,-25.3),(41.7,-22),(42.07,-44)],
          208,1390,2.8,1.49,pan=[(38.5,.63),(40.36,.35),(41.16,-.64),(41.61,.12)],width=.74,
          label='dust front')
    wind([(39.24,-58),(39.67,-42.1),(40.23,-31.2),(40.44,-33.6),(41.44,-28.7),(42.014,-43.5)],
          1200,11040,3.19,2.5,width=.88,label='whipping grit')
    z=sand(2.51,23147)
    p(39.596,z,-34,pan=.36,bus='contact',fades=(1.073,.354),label='close grains against the lens')
    p(40.13,rush(1.787,.82),-25.46,bus='weather',width=.74)
    p(40.497,hit(1.78,99,43,.291,.1,3.74),-11.4,True,.21,bus='mass',space='chasm',send=-13,
      label='leading edge buffets the camera')
    p(41.77,whip(.54,42,780,-.9),-26,bus='weather',label='turn through the veil')


def ocean():
    # Heels are aligned to the body minima on the two upward runs.
    t=tgrid(2);phase=12.82*t-1.4+.26*np.sin(t*4.)
    step1=t[sig.find_peaks(-np.sin(phase))[0]]+42
    t=tgrid(4.7)
    phase=9.14*(1.726*t-.105*t*t+.081*np.sin(1.85*t))+.25*np.sin(3.5*t)
    step2=t[sig.find_peaks(-np.sin(phase))[0]]+44
    for i,when in enumerate([42.037,*step1,*step2]):
        a=-.19+.38*(i%2)
        k=[.285,1.262,3.546,4.106,9.821,7.69,6.24,5.02,3.55,12.32,2.439,2.98,9.26,7.69,2.44,4.11][i%16]
        gain=float(interp([(42,-11.2),(43,-11.19),(44.61,-13.4),(45.27,-15),(47.5,-21),(48.55,-29)],when))
        rate=U(.78,.96)
        take(when-.063/rate,'foots',k-.063,k+.271,gain,rate,True,76,11900,pk=True,bus='contact',
             pan=a,space='rock',send=-12,fades=(.014,.06),label='wet stone tread')
        p(when-.004,hit(.192,U(166,223),68,.16,.005,6.1),gain-1.4,True,a,bus='contact',space='rock',send=-15)
        if when<44.59:
            p(when+.01,droplets(.33,190),gain-24,pan=a,width=.69,bus='contact',
              space='rock',send=-14,fades=(.021,.164))
    for i,(a,d,f) in enumerate([(42.219,.386,171),(43.53,.64,101),(44.66,.93,126)]):
        p(a,plank_stress(d,f),-27.8,True,-.73,bus='contact',space='rock',send=-12,label='rope under load')
        p(a+.132,steel(d+.27,208),-30,True,-.74,bus='contact',space='rock',send=-13,label='railing')
    take(40.759,'ocean',0,18.74,-25.7,.909,False,28,17000,bus='water',width=1,
         fades=(.82,.568),automation=[(41.81,-.15),(42.23,1),(43.28,-2),(44.3,-1),
                 (46.2,1.1),(47.67,-1.1),(48.39,-.5),(50.65,-4.7),(51.6,-1),
                 (52.59,2.7),(53.93,2.3),(55.5,4.3),(56.79,5.1),(58.05,.4),
                 (58.4,-3),(58.55,-24.1),(58.72,-90)],label='ocean around the steps')
    take(41.944,'ocean',13.4,16.42,-29,1.15,False,367,15500,pan=.26,width=.87,bus='water',
         fades=(.26,.47),label='froth on the stones')
    p(42.388,rush(1.17),-28,bus='water',pan=-.44,width=.92)
    p(43.16,rush(1.03),-26.8,bus='water',pan=.27,space='rock',send=-13)
    take(42.96,'storm',13,20.8,-33,.76,False,841,16800,width=1,bus='weather',
         fades=(.84,1.12),label='rain at the iron rail')
    wind([(41.91,-61),(42.8,-33),(43.94,-37),(45.11,-34),(46.41,-32.2),(48.01,-34.1),
          (49.12,-30.1),(50.31,-34),(52.66,-28.6),(54.32,-27.5),(56.56,-30),(58.39,-25.85),(58.63,-56)],
          164,839,3.2,1.76,pan=[(42,.36),(44.6,-.48),(47.78,.41),(49.3,-.18),(51.1,-.37),(53,.41),
          (54.89,-.21),(58.10,.32)],width=.76,label='headwind at the top')
    wind([(41.6,-42),(42.7,-29.9),(43.83,-35),(46.82,-38),(48.86,-28.13),(50.379,-31.16),
          (51.89,-26.2),(53.31,-22.8),(54.22,-26.1),(55.28,-20.7),(56.93,-26),(57.51,-21),(58.54,-24),(58.87,-41)],
          32,115,2.97,1.12,width=.31,order=3,bus='mass',label='wave below the ledge')
    # A distant diaphragm fog signal, bent and reflected by the wind.
    d=2.88;t=tgrid(d)
    delay=.004*t+.0071*np.sin(.81*t)+.00058*drift(d,1.8,.79)
    ph=t+delay
    a=(.64*tone(94.,ph)+tone(187.83,ph)+.44*tone(282.8,ph+.041)+.16*tone(377.4,ph)+.076*tone(474.28,ph))
    a+=nse(d,133,355)*.43+nse(d,310,1175)*.11
    a*=ramp(t,0,.54)*ramp(t,2.4,1.36)*db(drift(d,2.1,1.33))
    p(45.291,a,-28.3,pan=.24,bus='signal',space='rock',send=-4.67,label='one distant fog signal')
    take(45.36,'ocean',4.93,10.53,-35.3,.83,False,689,3364,True,bus='water',width=.86,pan=-.38,
         fades=(.641,.32),label='wind pulls the spindrift off the crest')
    take(48.137,'submersion',.05,4.62,-29.2,.7,False,33,117,False,bus='mass',width=.48,
         fades=(.74,1.86),label='underwash')
    p(48.43,bedroll(6.8),-26.29,bus='mass',space='rock',send=-12,fades=(2.38,1.14),label='long pressure build')
    take(49.317,'ocean',4.11,10.12,-26.6,.76,False,65,8450,pan=-.34,bus='water',width=.94,
         fades=(1.14,.59),label='crest starts to fold')
    # Not one sheet of white noise. Impacts separated by the height of the structure.
    for i,(when,d,level,side) in enumerate([(49.72,1.36,-21.5,.53),(51.22,1.81,-16.67,.34),
                              (52.84,2.41,-13.1,-.26),(54.39,1.47,-16.2,.17),
                              (55.12,2.23,-12.8,-.49),(56.1,1.67,-12.13,.48),
                              (56.6,1.33,-11.7,-.15),(57.5,1.24,-11.,.41),(58.16,1.33,-8.3,-.18)]):
        p(when-.156,hit(d,127,37,.071,U(.04,.171),4.45),level,True,side*.62,
          bus='mass',space='rock' if i<=5 else 'deep',send=-11,label='rock impact')
        len0=min(d,58.603-when+.312)
        p(when-.33,rush(len0,1.07),level-11.31,pan=side,width=.89,bus='water',
          space='rock' if i<5 else None,send=-15,fades=(.037,.119),label='crest detaches')
        if i>2:
            p(when-.17,droplets(min(.916,len0*.63),432),level-24,pan=side,width=.7,bus='water',
              fades=(.132,.137),label='shattered plumes')
    take(53.721,'ocean',6.3,11.13,-24.5,1.08,False,124,13600,False,bus='water',width=1.17,
         fades=(.28,.24),label='tower in whitewater')
    p(54.23,steel(3.1,167),-31.43,True,-.21,bus='signal',space='rock',send=-8.22,label='iron resonator')
    p(56.193,splinter(.68,67),-24.58,True,-.26,bus='signal',space='rock',send=-13,label='lantern room')
    # The last airborne high frequencies are physically cut off by aerated water.
    p(57.667,rush(.889,2.11),-21.9,width=1.02,bus='water',fades=(.096,.11),label='surface breaks at the ears')
    wind([(57.31,-43),(57.91,-30),(58.13,-25.36),(58.4,-24.2),(58.47,-42.6),(58.61,-72)],
          720,18063,1.27,4.7,width=.94,bus='water',label='hiss collapses')


def submerge():
    # First impact reaches the hydrophone while the lens is still in spindrift.
    take(58.241,'submersion',0,10.6,-24.55,.986,False,25,2310,pan=.04,width=.76,bus='under',
         space='deep',send=-11,fades=(.021,1.26),label='submerged impact')
    p(58.413,hit(2.37,107,32,.048,.024,4.3),-11,True,bus='mass',space='deep',send=-13,label='pressure pulse')
    wind([(58.303,-54),(58.45,-25.7),(58.94,-24.4),(59.21,-27),(59.8,-26.4),(60.2,-29.1),(61.17,-44.2),
          (62.28,-45.4),(64.5,-47.3),(66.24,-41.7),(67.21,-40.8),(68.53,-34.4),(68.872,-58)],
          74,291,3.79,2.11,width=.43,pan=[(58.3,.19),(59.4,-.49),(60.45,.33),(61.1,-.09),(64.5,-.04),
          (66,.12),(67,-.04),(68.88,.09)],bus='under',order=3,label='pressure at the ears')
    wind([(58.484,-38),(58.77,-31.1),(59.12,-30.7),(59.79,-34.4),(60.21,-37.8),(60.95,-57.6)],
           198,1058,3.51,3.6,width=.67,bus='under',label='entrained roar')
    wind([(59.8,-39),(60.99,-31.5),(61.76,-35.7),(63.65,-39),(65.9,-42.1),(67.38,-40.9),(68.74,-48.3),(69.12,-60)],
           29,86,1.79,1.54,width=.233,bus='under',label='distant breakers through the lakebed')
    for a,d,n,level,pan in [(58.498,.65,391,-30.8,-.37),(58.72,1.21,510,-28,.17),(59.24,1.7,737,-31,-.55),
                 (59.93,.77,291,-29.91,.31),(60.44,.8,158,-34.41,-.25),(60.71,.88,38,-41,.37),
                 (61.41,.324,17,-43,-.59),(62.34,.76,27,-38,.48),(62.9,.433,9,-40.7,.34),
                 (64.19,.413,16,-43.3,-.16),(64.74,.873,11,-39.6,-.57),(65.39,.31,5,-43.1,-.29),
                 (66.13,.52,7,-41,.49),(66.86,.71,23,-42,-.31),(67.67,.49,19,-43,.38),
                 (68.01,.78,33,-40.3,-.33),(68.31,.52,131,-32.12,.15)]:
        a0=droplets(d,n,True,.72)
        a0=band(a0,157,2310 if a<61.31 else 3100,3)
        p(a,a0,level-(6.67 if a<61.1 else 4.35),pan=pan,bus='under',space='deep',send=-14,
          fades=(min(.143,d*.16),min(.315,d*.31)),label='compressible bubbles')
    take(58.19,'undertow',.79,6.59,-26.68,.761,False,60,1654,width=.84,
         bus='under',space='deep',send=-13.6,automation=[(58.2,-1),(59.1,1),(60.25,.7),(61.2,-.5),
         (62.64,-1.5),(64.29,1.24),(66.01,-2.72)],fades=(.33,1.83),label='water passing the hydrophone')
    take(60.75,'undertow',6.6,10.93,-35.68,.672,False,127,1473,width=.66,pan=.31,
         bus='under',space='deep',send=-8.97,fades=(1.51,1.73),label='air escapes the submerged walk')
    take(65.1,'undertow',6.96,10.73,-34.8,.874,False,63,1554,reverse=True,
         pan=-.27,width=.72,bus='under',fades=(1.44,.63),label='small cavities above the wire')
    # The same board that groaned on land now resonates through water.
    p(61.267,band(plank_stress(1.172,83),0,1089),-27.21,True,.37,bus='under',space='deep',send=-6.8,
      label='submerged timber')
    take(62.23,'foots',2.31,2.91,-29.31,.427,True,29,789,True,pk=True,pan=-.27,
         bus='under',space='deep',send=-4,label='board twists')
    p(63.16,steel(1.87,87.51),-36.44,True,-.46,bus='under',space='deep',send=-4.8,label='lost wire in water')
    take(64.01,'submersion',4.91,9.62,-36.61,1.13,False,69,1954,bus='under',width=.84,pan=-.18,
         fades=(.47,.54),space='deep',send=-7.85,label='isolated bubbles')
    p(66.413,band(plank_stress(1.609,104),27,860),-34.7,True,.25,bus='under',space='deep',send=-2.4,
      label='load in the cable')
    p(67.63,band(rush(1.201),0,467),-34.51,pan=-.11,width=.27,bus='under',label='approaching the surface')

def air_again():
    # There are two openings. The left ear clears just after the right.
    for time,side,rate in [(68.571,.55,1.19),(68.646,-.71,.872)]:
        z=piece('foots',.183,.94,rate,True,404,11100)
        p(time,z,-16.79,True,side,bus='water',space='open',send=-22,
          fades=(.036,.29),label='water clears the ears')
        p(time+.04,droplets(.71,390),-37.86,pan=side,width=.53,bus='water',
          space='open',send=-19,fades=(.052,.296),label='water runs off')
    take(68.39,'ocean',12.96,16.896,-31.42,1.13,False,119,16300,pan=.093,width=.919,bus='water',
         space='open',send=-13,fades=(.35,1.61),label='first air')
    take(68.66,'foots',.912,2.38,-19.64,.868,False,373,16300,pan=-.134,pk=True,bus='water',
         space='open',send=-16,fades=(.39,.32),label='ripples in front of the lens')
    wind([(68.423,-66),(68.72,-41),(69.29,-36.77),(71.66,-43),(74.09,-42),(75.86,-39),(78.3,-54)],
          303,3350,1.7,.55,width=.87,bus='weather',space='open',send=-14.9,label='the far falls')
    wind([(68.52,-61),(69.21,-44),(70.32,-39.2),(71.29,-40.6),(73,-45.2),(74.31,-41),
          (76.81,-39.7),(78.4,-49.2)],87,318,1.99,.56,width=.672,bus='weather',label='open air in the arch')
    wind([(68.46,-61),(70.14,-38.1),(71.21,-38.6),(72.7,-42.36),(74.31,-36.6),(76.8,-37.1),(78.316,-56)],
          27,87,1.31,.38,width=.237,bus='mass',label='air column')
    take(70.143,'ocean',14.1,18.893,-37.19,.596,False,243,5920,reverse=True,pan=.56,bus='water',width=.84,
         space='open',send=-16.73,fades=(.88,1.11),label='the small wave at the post')
    for t,d,n,pan,v in [(69.31,.76,31,.54,-42.4),(70.13,1.122,21,-.52,-44.1),(71.01,.51,8,.73,-46.5),
                        (72.83,.61,13,-.41,-46.86),(74.06,.93,7,-.38,-47.14),(75.71,.53,12,.21,-47.91)]:
        p(t,band(droplets(d,n),350,11700),v,pan=pan,width=.412,bus='water',space='open',
          send=-11,fades=(.04,.16),label='water drips from wood')
    p(71.363,plank_stress(1.17,62),-31,True,-.43,bus='contact',space='open',send=-8.1,
      label='timber takes the weight of a small wave')
    take(68.314,'undertow',7.133,10.941,-34.88,.926,False,230,10510,pan=.33,
         width=.77,bus='water',space='open',send=-14.7,fades=(.524,1.27),label='thin wash across the surface')
    # Only a mechanical tap against an insulator, heard once in the quiet.
    p(73.422,steel(2.34,331.6),-36.35,True,-.23,bus='contact',space='open',send=-3.2,
      label='light contact at the insulator')
    p(73.405,band(splinter(.27,54),0,4610),-40.,True,-.31,bus='contact',space='open',send=-6)
    take(73.67,'storm',6.93,12.34,-44.62,.99,False,376,6390,reverse=True,
         width=.917,pan=-.41,bus='weather',space='open',send=-13,fades=(1.39,1.53),label='far spray from the cavern')


def programme_shape(raw):
    comp=[(0,0),(3,-.25),(11,.39),(16,-.59),(20.62,-.74),(21.13,1.96),(24.46,2.48),
          (29,.58),(30.8,1.8),(33.68,.89),(38.13,.16),(40.28,-.92),(42.06,-.18),(44.84,.18),
          (48.319,-.19),(52.1,-.51),(55.64,-1.54),(58.21,-1.74),(58.87,-.65),(60.6,-.18),
          (63.91,1.65),(67.91,1.67),(69.03,.53),(70.69,2.14),(76.2,2.94),(78,2.88)]
    return envelope(raw,tgrid(length),comp)

def programme(stems=False):
    OUT.mkdir(exist_ok=True,parents=True)
    for act in (squall,saltation,ocean,submerge,air_again):
        print('Perform',act.__name__,flush=True)
        act()
    raw=m.render(stems)
    raw=programme_shape(raw)
    for start in range(0,length,3):
        seg=raw[at(start):at(start+3)]
        print(f'{start:2d}s    {peak(seg):6.2f}    {rms(seg):6.2f}',flush=True)
    return master(raw)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--stems',action='store_true',help='Export premaster buses as 24-bit stereo')
    programme(args.parse_args().stems)
