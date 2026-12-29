group('02   Portrait  /  expression')
control('Gaze',-1,1);control('Blush');control('Smile');control('Voice');control('Brow lift',-1,1);control('Curious')
def expression(o,fn,side,extra=True):
 # The curves are kept in contact with the same facial surface during closure.
 b='Blink'+side;j='Joy'+side;q='Squint'+side
 keymap={'b':b,'j':j,'q':q}
 neutral=vecs(o.data).astype(float)
 E=np.array(fn(1,0,0)).reshape(-1,3)
 J=np.array(fn(1,1,0)).reshape(-1,3)
 N=np.array(fn(0,0,1)).reshape(-1,3)
 addkey(o,b,E,'b',{'b':b})
 addkey(o,j,neutral+J-E,'b*j',{'b':b,'j':j})
 addkey(o,q,N,'q*(1-b)',{'b':b,'q':q})
 # Nonlinear depth correction sampled at the midpoint of the blink trajectory.
 H=np.array(fn(.5,0,0)).reshape(-1,3)
 K=np.array(fn(.5,1,0)).reshape(-1,3)
 addkey(o,'Glide',neutral+H-.5*(neutral+E),'4*b*(1-b)',{'b':b})
 addkey(o,'Glide joy',neutral+K-H-.5*(J-E),'4*b*(1-b)*j',{'b':b,'j':j})
 if extra:
  T=np.array(fn(0,0,.5)).reshape(-1,3)
  addkey(o,'Cheek roll',neutral+T-.5*(neutral+N),'4*q*(1-q)*(1-b)',{'b':b,'q':q})
 return o
for s,side in pair():
 for k in ['Blink','Joy','Squint']:control(k+side)
 # Horizontal section controls from the open eye silhouette on the A sheet.
 # x measured in image pixels away from the centre. Entries are top/lower lid and eye rim.
 if s>0:
  curve=[(28,328.4,328.5,328.65),(34,322.4,328.2,333),(42,318.8,327.3,349.5),(49,316.6,326,360.7),(56,315.3,325,363),(65,314.2,324.8,364),(73,314,325,363.8),(80,314.1,325.3,361.4),(87,315.3,325.6,356.5),(93,316.8,326.5,347.1),(97,318.7,327.5,337.8),(102,322,326.5,328.2),(106,323.5,323.8,324)]
 else:
  curve=[(26,334,334.2,334.3),(32,326,331,342.9),(39,321,329,358.4),(47,318.8,327.6,364.7),(55,317,326.4,366.3),(63,316,326,365.5),(71,316,326.5,362.8),(79,316.5,327.7,358.1),(86,318.6,329.3,351.8),(92,320.7,330.1,344.1),(96,322,330.2,340.6),(100,324.8,328.5,329.7),(103,325.8,326,326.1)]
 controls=spline(curve,5)
 def bounds(x):
  return lerp(x,controls)
 def eyelid(x,b,j,q):
  a,h,v=bounds(x)
  t=(x-29)/70;u=max(0,4*t*(1-t))
  y=343.7+8.7*u-2.9*t-j*(3.3+17.1*u)+1.55*(s<0)
  # closing upper lid rolls down, cheek lifts the bottom edge and the outer corner
  center=h-1.55*q*max(0,t)*u
  rim=y+2.1
  upper=(1-b)*center+b*rim
  lower=upper+(1-b)*(v-h)*(1-.33*q)+b*.3
  thick=(1-b)*(h-a)+b*(2.4+4.4*max(0,1-(t-.48)**2*3.55))
  return upper,lower,max(.1,thick)
 def surf(which,b,j,q):
  pts=[]
  lash=which=='lash'
  count=53 if lash else 52
  for i in range(count):
   f=i/(count-1)
   x=curve[0][0]+f*(curve[-1][0]-curve[0][0]) if lash else (30.8 if s<0 else 32)+f*(65.8 if s<0 else 65.)
   u,d,w=eyelid(x,b,j,q);a,h,v=bounds(x)
   if lash:
    taper=.018+.982*S(min(f,1-f)*11.4)
    y0=u-w*taper;y1=u+.53*taper
   else:
    y0=u-1.1;y1=d-(b*.85)
   strip=[]
   n=6 if lash else 11
   for k in range(n*2):
    r=min(k,2*n-1-k)/(n-1)
    y=y0*(1-r)+y1*r
    gap=(3.10 if lash else 1.82)+(.55 if lash else .77)*sin(pi*r)*sin(pi*f)-(.54 if k>=n else 0)
    if not lash:gap-=.56*b
    strip.append(cheek(X+s*x,y,gap))
   pts.append(strip)
  return pts
 for typ in ('window','lash'):
  lash=typ=='lash'
  rows=surf(typ,0,0,0);arr=np.array(rows).reshape(-1,3)
  col='362941' if lash else 'fffafa'
  obj=grid(('Lash arch' if lash else 'Eye window')+side,rows,col,cap_strip=True)
  pix=np.stack([arr[:,0]+X,Z-arr[:,2]],1)
  x=np.abs(arr[:,0])
  if lash:
   # Mix a little aubergine into the edge so that the taper stays dark throughout a blink.
   f=(x-curve[0][0])/(curve[-1][0]-curve[0][0])
   a=sm((f-.06)/.13)*sm((.975-f)/.06)*.94
   printing(obj,pix,a)
  else:
   a=sm((x-30)/4)*sm((98-x)/7)
   printing(obj,pix,a,eyesmat[side])
   travel=np.zeros((len(pix),3),'f')
   travel[:,0]=-.00586*sm((x-32)/16)*sm((92-x)/16)
   attr(obj.data,'Eye travel',travel,'FLOAT_VECTOR')
  expression(obj,lambda b,j,q:surf(typ,b,j,q),side)
 # Curved, tapered lash ends and foil-thin lid crease.
 for k,(x0,x1,depth,offset,rad) in enumerate([(79,85,6.8,0,1.34),(72.5,75.8,6.2,0,1.1),(91,95,-14,1,2.05)]):
  def eyelash(b,j,q):
   rows=[]
   for t in np.linspace(0,1,12):
    x=x0+(x1-x0)*(t if k<2 else 1-t)
    u,d,w=eyelid(x,b,j,q)
    y=(u-w*.64-depth*(.73*t+.27*t*t)) if k<2 else (u-3+(4-depth)*t*(1-.57*b))
    r=(.016+rad*(1-t**1.56))*(1 if k<2 else 1-.33*b)
    row=[]
    for a in np.arange(10)*pi/5:
     row.append(cheek(X+s*(x+r*cos(a)),y+r*.16*cos(a),3.38+.46*r*sin(a)))
    rows.append(row)
   return rows
  o=grid('Lash accent %d'%k+side,eyelash(0,0,0),'35283e' if k<2 else '693e42')
  expression(o,eyelash,side,False)
 def brow(kind,amount):
  rows=[]
  for t in np.linspace(0,1,29):
   x=30+53*t;y=289+1.7*t-5.9*sin(t*pi)
   if kind=='raise':y-=amount*10
   if kind=='question':y-=amount*(14*(1-t)-7*t)
   if kind=='smile':y-=amount*5*sin(pi*t)
   r=.044+1.4*(sin(t*pi)**.71)
   rows.append([cheek(X+s*x,y+r*cos(a),1.83+.37*r*sin(a)) for a in np.arange(10)*pi/5])
  return rows
 o=grid('Brow'+side,brow('',0),'c6b4d6')
 for key,term,mode,f in [('Lift','Brow lift','raise',1),('Down','Brow lift','raise',-1),('Puzzled','Curious','question',1 if s>0 else -.6),('Soft','Smile','smile',1)]:
  addkey(o,key,brow(mode,f),'max(-a,0)' if key=='Down' else 'max(0,a)',{'a':term})
 sweep('Lid crease'+side,[(*cheek(X+s*x,312-4.2*sin((x-35)*pi/46),1.52),r) for x,r in [(34,.06),(43,1),(55,1.12),(68,.75),(75,.06)]],'efc4bb',axis=(0,-1,0),n=10,ratio=.42)
# A small resting mouth, a curved smile and a visible inner mouth with tongue.
def lip(smile,voice):
 rows=[]
 for t in np.linspace(-1,1,49):
  x=(2.66+11.1*smile+2.5*voice)*t
  y=382.4+(1.13-6*smile-2*voice)*t*t+smile*1.25-voice*1.16
  r=.046+(.76+.28*smile)*(1-t*t)**.53
  rows.append([cheek(X+x,y+r*cos(a),1.62+.27*sin(a)) for a in np.arange(10)*pi/5])
 return rows
o=grid('Mouth • cupid',lip(0,0),'e99998')
addkey(o,'Smile',lip(1,0),'v',{'v':'Smile'})
addkey(o,'Phoneme',lip(0,1),'v',{'v':'Voice'})
def oral(v,tongue):
 rows=[]
 for f in np.linspace(-1,1,37):
  x=f*(.5+v*(10.3 if tongue else 13.8))
  u=382.5+v*(5.7-2*f*f if tongue else -1.1-1.9*f*f)
  r=.03+(1-f*f)**.7*(.07+v*(2.37 if tongue else 7.2))
  row=[]
  for j in range(16):
   t=min(j,15-j)/7
   row.append(cheek(X+x,u+(r*t if tongue else r*t*1.53),1.45+v*(1.67 if tongue else .96)-.22*(j>=8)))
  rows.append(row)
 return rows
for t in [0,1]:
 o=grid('Mouth • '+('tongue' if t else 'velum'),oral(0,t),'ff999c' if t else '9d5060',cap_strip=True)
 addkey(o,'Phoneme',oral(1,t),'v',{'v':'Voice'})
if os.getenv('FACE'):
 manual(json.loads(os.environ['FACE']))
# Slide the opening over a fixed iris. An XY transform of the camera never
# enters this graph. Position is evaluated AFTER the lid shape keys but
# BEFORE armature deformation. This leaves the eye colour at true scale.
def iris_window_group():
 tree=D.node_groups.new('Eye • fixed iris, gliding lids','GeometryNodeTree')
 for d in ('INPUT','OUTPUT'):tree.interface.new_socket(name='Geometry',in_out=d,socket_type='NodeSocketGeometry')
 def node(typ,x,y):
  n=tree.nodes.new(typ);n.location=(x,y);return n
 begin=node('NodeGroupInput',-840,260);end=node('NodeGroupOutput',550,170)
 pos=node('GeometryNodeInputPosition',-820,-29);scale=node('ShaderNodeVectorMath',-630,-25);scale.operation='MULTIPLY'
 scale.inputs[1].default_value=(1./1774.,0.,1./887.)
 tree.links.new(pos.outputs['Position'],scale.inputs[0])
 add=node('ShaderNodeVectorMath',-370,-25);add.operation='ADD'
 tree.links.new(scale.outputs[0],add.inputs[0]);add.inputs[1].default_value=(295./1774,0.,86./887.)
 split=node('ShaderNodeSeparateXYZ',-187,-25);tree.links.new(add.outputs[0],split.inputs[0])
 join=node('ShaderNodeCombineXYZ',5,-25);tree.links.new(split.outputs['X'],join.inputs['X']);tree.links.new(split.outputs['Z'],join.inputs['Y'])
 store=node('GeometryNodeStoreNamedAttribute',272,213);store.domain='POINT';store.data_type='FLOAT_VECTOR'
 store.inputs['Name'].default_value='ArtUV'
 tree.links.new(begin.outputs[0],store.inputs['Geometry']);tree.links.new(join.outputs[0],store.inputs['Value']);tree.links.new(store.outputs[0],end.inputs[0])
 return tree
lids_tree=iris_window_group()
for ob0 in parts:
 if ob0.name.startswith('Eye window'):
  ob0.modifiers.new('Glide • lid before rig','NODES').node_group=lids_tree
