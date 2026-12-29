group('03   Hair  /  flowing backs')
# Rear guide sections listed as (Z, X, Y, half width, thickness).
# Variable tilt bends the profile into a shallow sheet instead of a round extrusion.
def sheetlock(name,guide,side,depth=0,phase=0,w=1.05,tilt=0,ink=2,reverse=False,arc=.0028,n=56):
 ctr=spline(guide,5)
 rows=[];colors=[]
 for i in range(1,len(ctr)):ctr[i,0]=min(ctr[i,0],ctr[i-1,0]-.1)
 angle=np.arange(n)*2*pi/n;u=np.cos(angle);d=np.sin(angle)
 for j,(z,x,y,ww,b) in enumerate(ctr):
  t=j/(len(ctr)-1)
  if reverse and name.startswith(('Silk','Down')):
   z+=S((480-z)/210)*(7*sin((z-230)*.02+phase)+5);x+=S((440-z)/160)*8*sin(t*4+phase);y+=S((440-z)/160)*6*cos(t*7+phase)
  if not reverse and name.startswith(('Silk • inner waterfall','Silk • long curl')):
   z+=15.33*S((295-z)/70)
  ww=max(.06,ww);b=max(.04,b)
  k=(tilt(t) if callable(tilt) else tilt)
  f=1 if not reverse else -1
  a=ww*u;h=b*d*(1+.057*np.cos(6*angle+.7*t))+ww*(.12-.22*u*u)
  X=x+cos(k)*a+sin(k)*h
  Y=y-sin(k)*a+cos(k)*h-arc*(X**2-x**2)*S((z-421)/113)
  rows.append(np.stack((X*f,Y,np.full(n,z)),axis=1))
  colors.extend(pearl(u,d,z,phase,depth,1.8*np.sin(14*angle+phase+t*3),t))
 # A line follows the convex side of each sheet, not its projection. Two
 # fine ridges taper in opposite directions to describe the strand flow.
 if name.startswith(('Silk • long curl','Silk • wind','Silk • turn','Falls • whorl','Falls • cheek panel','Falls • central drape','Crown • outer panel','Silk • inner waterfall','Silk • cheek fall','Silk • tips')):
  profile=np.asarray(rows);count=len(profile)
  for k in [0,1,2]:
   start=round((.21+.076*sin(phase+k*1.52))*count)
   end=round((.84+.099*cos(phase+k*2.41))*count)
   if k==1:start+=2
   if k==2 and not name.startswith(('Falls','Silk • long','Crown')):continue
   ii=np.arange(start,end+1)
   t=(ii-start)/(end-start)
   a=phase+1.17*reverse
   loc=(.55 if k==0 else -.71 if k==1 else .018)+.18*np.sin(3.70*t+a+2.33*k)+.075*np.cos(7.2*t-4.5*a)
   ang=np.arccos(np.clip(loc,-.97,.97))*n/(2*pi)
   ix=ang.astype('i');f=(ang-ix)[:,None]
   xyz=profile[ii,ix]*(1.-f)+profile[ii,ix+1]*f
   radius=(.62 if k==0 else .53 if k==1 else 1.09)*(.024+.976*(np.sin(pi*t)**.77))
   dye='d1bfe8' if k==0 else 'd8c7eb' if k==1 else 'ffffff'
   stitch('Comb • '+str(k)+' '+name,xyz,radius,dye,hairbind(side),n=6)
 return grid(name,rows,np.array(colors),hairbind(side),w=w,ink=ink)
# Underlayers start at the occiput and leave space for the shoulder and tail.
for s,a in pair():
 def rear(n,g,**kw):return sheetlock(n+a,g,a,reverse=s<0,**kw)
 rear('Down • nape',[(605,61,104,14,12),(541,64,128,67,34),(484,66,130,71,37),(424,69,146,74,36),(364,78,151,79,33),(322,84,159,71,31),(289,99,171,52,25),(261,108,162,31,19),(234,87,153,18,13),(225,65,153,1,.5)],depth=14,phase=1.3,tilt=.24,w=.9)
 rear('Down • shoulder',[(582,117,63,11,8),(507,131,58,38,35),(438,140,73,44,42),(397,151,90,48,36),(357,168,118,43,32),(308,171,122,39,36),(253,179,124,46,33),(209,191,118,43,28),(167,195,97,22,13),(147,170,95,11,9),(144,153,92,.25,.3)],depth=12,tilt=lambda t:1.27-.36*t,arc=.00085,phase=2.4)
 rear('Down • shadow',[(479,116,91,8,5),(417,124,105,36,28),(365,139,138,48,36),(314,154,151,56,35),(277,153,157,54,29),(225,149,161,38,25),(203,157,157,20,13),(185,180,139,5,3),(184,187,134,.25,.2)],depth=9,tilt=.35,phase=5.1)
 # The head's broad crown curls descend with a lifted, forked end.
 rear('Crown • outer panel',[(680,28,45,2,1),(663,58,83,33,14),(626,95,114,42,15),(571,118,121,39,16),(512,126,111,36,18),(463,148,121,31,18),(425,176,137,24,16),(406,185,157,13,10),(390,176,166,7,6),(388,166,163,.16,.08)],tilt=lambda t:.28+.42*t,depth=2,phase=1.2,arc=.0018)
 rear('Silk • inner waterfall',[(605,39,138,9,6),(552,53,158,37,22),(475,46,173,52,24),(412,41,181,55,23),(375,28,190,45,21),(331,39,190,41,19),(294,60,186,38,19),(260,68,190,31,15),(223,53,187,25,13),(212,29,178,15,9),(211,17,173,.21,.15)],depth=10,phase=4.2)
 rear('Silk • long curl',[(487,108,125,5,2),(453,113,152,29,18),(409,133,171,40,20),(366,134,180,39,22),(327,110,194,38,19),(288,102,206,36,18),(256,126,211,30,16),(217,139,206,24,12),(192,124,195,16,8),(185,101,185,5,2),(184,94,183,.1,.1)],depth=4,tilt=.29,phase=1.1*s)
 rear('Silk • wind',[(449,116,117,2,2),(396,153,160,28,17),(347,182,176,32,23),(298,203,194,37,20),(267,219,191,37,16),(238,206,183,35,17),(207,183,169,31,16),(180,177,148,21,15),(155,193,127,15,9),(151,212,116,7,4),(150,219,112,.26,.22)],depth=1,tilt=.53,w=1.21,phase=3.8)
 rear('Silk • turn',[(424,117,124,2,1),(362,159,144,23,12),(298,185,157,34,20),(258,169,144,35,17),(224,156,118,31,19),(181,167,108,34,16),(150,193,98,31,18),(127,191,94,16,8),(117,169,96,9,4),(116,155,98,.2,.2)],depth=5,tilt=.93,phase=.35)
 rear('Silk • tips',[(343,148,122,3,2),(301,190,146,21,11),(258,231,137,27,14),(229,235,123,27,12),(202,219,101,22,13),(179,228,82,17,9),(170,252,69,10,6),(169,264,67,.17,.15)],depth=1,tilt=1.15,phase=1.6,w=1.48)
 rear('Silk • cheek fall',[(566,104,31,1,1),(510,137,35,19,13),(451,154,41,28,18),(408,166,66,30,23),(366,153,81,27,20),(326,155,102,25,19),(291,180,101,24,12),(267,186,91,15,9),(240,172,84,10,6),(234,159,73,.25,.15)],depth=6,tilt=1.93,arc=.0,phase=4.14,w=1.55)
 # Looped tufts frame negative space seen through the sides.
 def swirl(key,g,**kw):return lock(key+a,g,s,bind=hairbind(a),**kw)
 swirl('Breeze • arc',[(120,39,571,.13),(145,59,505,10),(151,75,469,13),(184,94,440,12),(219,119,417,11),(227,137,390,8),(212,141,366,7),(186,136,362,5),(178,131,373,.16)],phase=1.8,ratio=.61,axis=(-.75,.98,.19),w=1.73,ink=0,n=20)
 swirl('Breeze • tip',[(138,42,473,.13),(159,61,446,4),(189,88,423,5),(203,104,402,5),(196,113,385,3),(181,117,378,.12)],phase=.66,ratio=.72,w=1.1,n=16)
 swirl('Breeze • side arc',[(114,67,539,.1),(151,124,473,12),(168,180,431,14),(182,230,392,14),(202,259,341,14),(207,243,318,12),(195,212,308,9),(181,190,329,1)],axis=(-1,.25,0),ratio=.72,phase=4.6,n=24,w=1.5,ink=0)
 swirl('Breeze • hem flick',[(190,153,357,.18),(199,168,309,13),(244,144,278,18),(263,98,246,19),(257,72,215,13),(231,66,202,8),(215,63,217,.3)],axis=(-.56,1,0),w=1.66,ratio=.59,phase=2.5,n=24,ink=0)
 swirl('Breeze • curl out',[(181,129,313,.19),(217,132,265,12),(220,114,226,19),(223,103,204,17),(246,95,183,13),(272,79,182,8),(289,67,196,.14)],axis=(-.58,.89,.16),w=1.68,phase=5.,n=28,ink=0)
 swirl('Breeze • curl thread',[(199,128,268,.12),(215,131,239,5),(209,120,210,8),(211,106,174,7),(231,101,152,4),(253,93,153,.09)],ratio=.52,phase=2.6,w=1.04,n=20)
 swirl('Breeze • feather',[(95,99,402,.1),(111,166,361,9),(106,197,328,11),(87,212,298,10),(94,225,266,8),(116,230,259,5),(134,225,268,.25)],axis=(.6,-1,.19),ratio=.52,phase=3,n=20)
 # Secondary hooks with returning tips are separate from the full-width panels.
 swirl('Fall • hook',[(103,187,430,.15),(144,202,392,20),(150,207,351,22),(128,220,321,20),(92,228,313,16),(78,227,321,8),(71,227,335,.18)],axis=(.19,-1,.17),ratio=.54,twist=.28,n=28,w=1.27)
 swirl('Fall • lower return',[(77,163,377,.13),(76,187,327,15),(101,209,292,15),(112,217,254,16),(93,209,223,12),(70,201,215,7),(56,195,224,.17)],axis=(.58,-1,0),ratio=.46,phase=3.67,n=28,w=1.3)
 swirl('Fall • lateral billow',[(155,139,425,.16),(151,167,391,13),(156,206,353,28),(177,239,320,26),(192,264,278,21),(181,254,246,16),(166,218,234,13),(146,202,250,7),(143,199,264,.22)],axis=(-1,-.18,0),ratio=.57,phase=4,n=32,w=1.78,ink=0)
# Whorl. The two sides have different sizes and curl directions, as on the rear drawing.
sheetlock('Falls • whorl.L',[(682,13,45,3,1),(656,31,107,44,16),(601,40,153,61,20),(543,48,180,65,20),(483,50,194,63,20),(436,33,204,52,18),(396,10,217,37,16),(372,-10,227,29,15),(349,-49,238,15,8),(344,-79,239,4,3),(343,-87,238,.21,.13)],'.L',phase=1,w=1.36,ink=3)
sheetlock('Falls • whorl.R',[(685,-7,37,4,1),(660,-28,101,35,16),(600,-55,156,59,18),(531,-65,187,57,20),(465,-64,193,53,18),(425,-71,194,46,16),(386,-87,194,36,14),(353,-110,202,31,15),(324,-111,204,22,12),(313,-94,211,12,6),(312,-86,214,.14,.1)],'.R',phase=3,w=1.46,ink=3)
for s,a in pair():
 sheetlock('Falls • cheek panel'+a,[(659,48,85,2,1),(606,85,134,30,14),(540,103,167,38,17),(492,100,182,34,18),(444,118,187,34,17),(411,147,193,28,15),(374,156,201,19,12),(346,146,215,13,7),(340,129,220,4,3),(339,120,218,.13,.12)],a,phase=1.4*s,w=1.07,reverse=s<0,arc=.0022,tilt=.25)
 sheetlock('Falls • silken strand'+a,[(591,86,142,1,1),(549,104,157,8,4),(486,115,165,11,5),(447,136,181,12,6),(411,163,187,9,5),(382,169,200,8,5),(356,163,216,4,2),(352,153,221,.3,.12)],a,phase=2.64*s,w=.88,reverse=s<0,arc=.0024,tilt=.14,n=22)
 sheetlock('Falls • central drape'+a,[(479,24,179,3,2),(420,29,199,34,16),(375,42,219,33,16),(347,58,228,32,16),(316,59,233,29,14),(284,44,225,23,11),(253,47,218,15,7),(241,63,210,7,4),(240,75,210,.18,.13)],a,phase=3.15*s,depth=1,w=1.05,reverse=s<0,arc=.0018)
lock('Falls • tailpiece',[(18,189,418,2),(-3,211,359,24),(-8,232,315,25),(7,240,276,19),(4,237,247,12),(-14,233,236,6),(-26,226,238,.21)],axis=(0,-1,0),phase=1.62,ratio=.48,w=1.08,bind=hairbind('.R'))
# A few slim countercurves interrupt the broad masses. Their crests carry
# small specular slivers, and the very ends sweep away from the larger lock.
sheetlock('Filigree • S.L',[(640,70,116,1,.6),(575,77,174,6,5),(524,80,192,9,5),(464,78,209,8,4),(429,70,217,6,3),(390,50,228,4,2),(373,36,234,2,1),(366,24,237,.11,.06)],'.L',phase=1.85,w=.85,ink=3,n=24,tilt=.1,depth=-3)
sheetlock('Filigree • crown.R',[(677,-15,62,.21,.15),(642,-34,127,5,3),(599,-38,171,8,5),(531,-36,208,9,5),(474,-32,221,8,5),(428,-21,228,6,3),(394,1,234,4,2),(376,23,238,1.5,1),(371,34,237,.15,.1)],'.R',phase=2.5,w=.92,ink=3,n=28,depth=-5)
sheetlock('Filigree • slip.R',[(555,-94,170,.3,.25),(499,-117,185,9,5),(439,-125,195,9,4),(410,-142,206,8,4),(382,-151,213,5,2),(353,-144,222,3,2),(348,-136,224,.15,.09)],'.R',phase=4.4,w=.87,ink=3,n=24)
sheetlock('Filigree • part.L',[(446,17,201,.2,.16),(410,4,223,7,3),(372,-20,243,9,5),(344,-52,250,8,4),(328,-61,251,6,3),(301,-54,245,4,2),(283,-43,244,2,1),(272,-41,243,.09,.06)],'.L',phase=.3,w=.82,ink=3,n=28)
for s,side in pair():
 lock('Filigree • lower hook'+side,[(106,177,403,.11),(141,206,364,6),(160,224,322,7),(143,233,289,5),(120,233,280,4),(102,235,290,.12)],s,phase=1.74*s,axis=(0,1,.12),ratio=.48,w=.97,ink=2,n=20,bind=hairbind(side))
 lock('Filigree • lateral return'+side,[(176,142,329,.11),(194,165,280,8),(185,157,240,12),(165,139,204,12),(167,116,162,8),(185,97,147,5),(200,93,149,.12)],s,phase=4.87*s,axis=(-.77,1,.4),ratio=.62,w=1.16,ink=2,n=26,bind=hairbind(side))
 lock('Filigree • side light'+side,[(107,4,558,.11),(135,13,484,9),(167,26,439,9),(183,53,392,7),(171,66,359,6),(153,62,337,3),(149,59,322,.13)],s,phase=.47*s,axis=(1,.2,-.1),ratio=.52,w=1.12,ink=2,n=20,bind=hairbind(side))
