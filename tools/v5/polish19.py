"""V5 hair, contour and full-volume ornament refinement; called by hair_and_ornaments."""
# This module deliberately operates on independently authored meshes, never on Face.
import math
from mathutils import Vector
ink_new=ink
ice=[]
for i in range(18):
 t=i/17
 stops=[(211,203,231),(201,195,225),(181,205,247)]
 a,b=(stops[0],stops[1]) if t<.54 else (stops[1],stops[2]);u=t/.54 if t<.54 else (t-.54)/.46
 rgbv=''.join(f'{round(x+(y-x)*u):02X}' for x,y in zip(a,b))
 ice.append(emission('V5 satin rear palette '+str(i),rgbv))
# Full waterfall, gently curved in both depth and the camera plane.
for j in range(9):
 u=(j-4)/4
 side=-1 if u<0 else 1
 k=[(.047*u,-.025,1.607-.012*abs(u)),(.088*u,-.088,1.552),(.115*u+.006,-.116,1.436),(.143*u-.008,-.134,1.295),(.138*u+.029*side,-.118,1.177-.058*(1-abs(u))),(.153*u+.033*side,-.076,1.075+.045*abs(u))]
 ribbon('V5 waterfall sculpted lock '+str(j+1),k,.021+.004*(1-abs(u)),ice,.008)
# Root fillets on either side and the central upper wave.
for j,u in enumerate((-.86,-.48,-.12,.23,.62,.89)):
 k=[(.047*u,-.023,1.609),(.077*u,-.068,1.578),(.094*u,-.089,1.508),(.111*u,-.098,1.419+abs(u)*.024)]
 ribbon('V5 rear crown fillet '+str(j+1),k,.022,ice[:7],.007)
for j in range(5):
 q=(j-2)/2
 k=[(-.105-.006*q,.008+.007*q,1.566+.008*q),(-.139-.009*q,-.002+.009*q,1.585+.008*q),(-.173-.012*q,-.023+.013*q,1.526),(-.167-.017*q,-.052+.012*q,1.438),(-.191-.018*q,-.045+.013*q,1.361),(-.218-.024*q,-.034+.010*q,1.292+.016*q)]
 ribbon('V5 left S pony lock '+str(j+1),k,.013+.004*(1-abs(q)),ice,.0062)
ribbon('V5 whole curved ahoge',[(.002,.014,1.610),(.014,.007,1.639),(.034,.000,1.657),(.054,-.003,1.654),(.059,.001,1.639)],.0052,caps[1],.0029,.035)
# Two new nested curtains connect front roots to long hair, with tips rather than flat rims.
for j,u in enumerate((-1,1)):
 k=[(.066*u,.010,1.592),(.103*u,.004,1.543),(.115*u,-.007,1.476),(.124*u,-.020,1.397),(.112*u,-.024,1.358)]
 ribbon('V5 bridging side curtain '+str(j),k,.019,caps[0],.007)

def lit(name,h,metal=0,rough=.5):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 p.inputs['Base Color'].default_value=lin(h);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=lin(h);p.inputs['Emission Strength'].default_value=.14
 return m
gilt=lit('V5 cast moon • pale gold','DCAD55',.61,.30);gilt2=lit('V5 cast moon • antique side','AF7B37',.60,.41)
sapphire=lit('V5 sapphire cut • navy','3248AD',.36,.28);alt=lit('V5 sapphire cut • royal blue','5877DF',.40,.29)
navy=lit('V5 midnight satin • ribbon','353D64',.19,.46);dark=emission('V5 ribbon indigo ink','19213F',True)
# Crescent is a closed chamfered shell, plus two shaded materials.
n=46;r=.0127;d=.0078;ri=.0108
ix=(r*r-ri*ri+d*d)/(2*d);ao=math.acos(ix/r);ai=math.acos((ix-d)/ri)
loc=Vector((-.129,.056,1.590));verts=[];fac=[]
for layer in (0,1):
 for i in range(n):
  t=.008+.984*i/(n-1);a=ao+(2*math.pi-2*ao)*t;b=ai+(2*math.pi-2*ai)*t
  for x,z in ((r*math.cos(a),r*math.sin(a)),(d+ri*math.cos(b),ri*math.sin(b))):
   verts.append(loc+Vector((x,.0027*(1-2*layer)+.40*x,z)))
for i in range(n-1):
 a=2*i;b=a+2;fac.extend(((a,b,b+1,a+1),(2*n+a,2*n+a+1,2*n+b+1,2*n+b),(a,a+2*n,b+2*n,b),(a+1,b+1,b+1+2*n,a+1+2*n)))
fac.extend(((0,1,2*n+1,2*n),(2*n-2,4*n-2,4*n-1,2*n-1)))
o=skinmesh('V5 relief-beveled gilt crescent',verts,fac,gilt);o.data.materials.append(gilt2)
for i,f in enumerate(o.data.polygons):
 if i%4>=2:f.material_index=1
b=o.modifiers.new('Fine jewelry bevel','BEVEL');b.width=.00046;b.segments=3;b.affect='EDGES'
ribbon('V5 crescent fitted mount',[(-.129,.051,1.590),(-.132,.035,1.584),(-.136,.015,1.577)],.0046,gilt2,.0020)

loc=Vector((-.077,.087,1.522));ss=.0091
ring=[Vector(((ss if i%2==0 else ss*.40)*math.cos(i*math.pi/4),0,(ss if i%2==0 else ss*.40)*math.sin(i*math.pi/4))) for i in range(8)]
verts=[loc+r for r in ring]+[loc+r*.78+Vector((0,.0014,0)) for r in ring]+[loc+r*.78+Vector((0,.0025,0)) for r in ring]+[loc+Vector((0,.0047,0))]
o=skinmesh('V5 faceted sapphire with solid gilt seat',verts,
 [(i,(i+1)%8,(i+1)%8+8,8+i) for i in range(8)]+[(16+i,16+(i+1)%8,24) for i in range(8)]+[(8+i,8+(i+1)%8,16+(i+1)%8,16+i) for i in range(8)]+[tuple(range(7,-1,-1))],gilt)
o.data.materials.append(sapphire);o.data.materials.append(alt)
for i,f in enumerate(o.data.polygons):
 if 8<=i<24:f.material_index=1+i%2;f.use_smooth=False
for i,z in enumerate((1.517,1.523)):
 badge('V5 twin polished clip '+str(i),(-.091,.084,z),[(-.010,-.0008),(.011,-.0008),(.011,.001),(-.010,.001)],gilt,.0017)
# Structured satin loops are genuine closed surfaces with 34 longitudinal crease rows.
for sign in (-1,1):
 N=34;M=16;vs=[];fs=[];vs_outline=[]
 for i in range(N+1):
  t=i/N;a=Vector((-.127+sign*.035*t,.038+.012*math.sin(math.pi*t)+sign*.009*t,1.553+.008*math.sin(math.pi*t)))
  w=.003+.0122*math.sin(math.pi*t)**.78;th=.0016+.0050*math.sin(math.pi*t)**.75
  for j in range(M):
   z=2*math.pi*j/M;q=Vector((0,th*math.cos(z),w*math.sin(z)*(1+.11*math.sin(t*13))))
   vs.append(a+q);vs_outline.append(a+q+Vector((0,.0006*math.cos(z),.00065*math.sin(z))))
 for i in range(N):
  for j in range(M):
   a=i*M+j;b=i*M+(j+1)%M;fs.append((a,a+M,b+M,b) if sign>0 else (a,b,b+M,a+M))
 fs.extend([tuple(range(M-1,-1,-1)),tuple(N*M+j for j in range(M))])
 skinmesh('V5 satin bow loop '+str(sign),vs,fs,navy)
 skinmesh('V5 satin bow loop outline '+str(sign),vs_outline,[tuple(reversed(f)) for f in fs],dark)
k=[(-.127,.049,1.553),(-.129,.053,1.550),(-.128,.051,1.545)]
ribbon('V5 satin bow centre folded knot',k,.0068,navy,.0055)
ribbon('V5 silk bow ribbon A',[(-.127,.041,1.550),(-.138,.051,1.530),(-.147,.056,1.499),(-.154,.060,1.473)],.0091,navy,.0025)
ribbon('V5 silk bow ribbon B',[(-.126,.048,1.549),(-.126,.058,1.524),(-.130,.058,1.500),(-.134,.060,1.483)],.0080,navy,.0022)
# The elegant replacement displaces the stock flat drape and preliminary accessories.
for ob in list(S.objects):
 n=ob.name
 if n=='Hair' or n.startswith(('V5 gilt crescent with','V5 geometric','V5 star clip pin','V5 left pony bow','V5 left pony descending','Icosphere')):
  bpy.data.objects.remove(ob,do_unlink=True)
