"""V5 final-detail fit; preserve every native Face point and use the native secondary rig."""
import bpy,math,hashlib,struct,json
from pathlib import Path
D=Path.cwd();S=bpy.context.scene;F=S.objects['Face'];R=next(o for o in S.objects if o.type=='ARMATURE')
def s(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def hashface():
 h=hashlib.sha256()
 for k in F.data.shape_keys.key_blocks:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
lock=json.load(open('lock.json'))['sha256']
assert hashface()==lock and len(R.data.bones)==186
names=[b.name for b in R.data.bones]
sec=[b for b in R.data.bones if b.name.startswith('J_Sec_Hair') and abs(b.head_local.x)>.017 and b.head_local.z<1.50]
skirts=[b for b in R.data.bones if 'Skirt' in b.name and b.name.startswith('J_Sec')]
groups=set()
def get(o,n):return o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
for o in S.objects:
 if o.type!='MESH' or o==F:continue
 n=o.name
 if n.startswith(('V5 waterfall sculpted lock','V5 left S pony lock','V5 bridging side curtain')) and sec:
  root=get(o,'J_Bip_C_Head')
  for q in o.data.vertices:
   p=q.co;bias=s((1.463-p.z)/.32)
   if n.startswith('V5 waterfall'):
    p.x+=.0033*math.sin(p.z*26+p.x*19)*s((1.27-p.z)/.20)
    p.y+=.0031*s((1.485-p.z)/.28)*(1-s((1.20-p.z)/.12))
   if n.startswith('V5 bridging side curtain'):
    v=s((1.505-p.z)/.12)*(1-s((1.326-p.z)/.10));p.y-=.009*v
   if bias>.018:
    b=min(sec,key=lambda i: (i.head_local.x-p.x)**2+.30*(i.head_local.y-p.y)**2+.35*(i.head_local.z-p.z)**2)
    root.add([q.index],1-.35*bias,'REPLACE');get(o,b.name).add([q.index],.35*bias,'REPLACE');groups.add(b.name)
 if n.startswith(('Step 2A crisp sixteen','Step 2A softly scalloped','Step 2A split-gold skirt')) and skirts:
  root=get(o,'J_Bip_C_Hips')
  for q in o.data.vertices:
   p=q.co;w=.20*s((.907-p.z)/.213)
   if w<.002:continue
   b=min(skirts,key=lambda i:(i.head_local.x-p.x)**2+(i.head_local.y-p.y)**2+.25*(i.head_local.z-p.z)**2)
   root.add([q.index],1-w,'REPLACE');get(o,b.name).add([q.index],w,'REPLACE');groups.add(b.name)
 if any(k in n for k in ('second skin over-knee','small patent leather')):
  for q in o.data.vertices:
   p=q.co
   if .037<p.z<.118 and p.y<.004:
    p.y+=.0028*math.exp(-((p.z-.073)/.026)**2)*s((.004-p.y)/.060)
# Lift the already authorized cool lower hair pigment and tighten the two dark cloth bands.
for m in bpy.data.materials:
 if not m.use_nodes:continue
 e=next((q for q in m.node_tree.nodes if q.type=='EMISSION' and not q.inputs[0].is_linked),None)
 if not e:continue
 c=e.inputs[0].default_value[:]
 if 'V5 satin rear palette' in m.name:
  try:d=int(m.name.split('palette ')[1].split('.')[0])
  except ValueError:continue
  w=s((d-11)/6)*.50
  blue=(.457,.614,.940,1)
  e.inputs[0].default_value=tuple(a*(1-w)+b*w for a,b in zip(c,blue))
 if m.name in ('Step 2A shade','Step 2A front pass blue','Step 2A midnight stocking shadow'):
  e.inputs[0].default_value=(min(1,c[0]*1.06),min(1,c[1]*1.07),min(1,c[2]*1.085),1)
(D/'secondary.json').write_text(json.dumps(sorted(groups),indent=2))
assert hashface()==lock
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'v5-final-neutral.blend'),compress=True)
print('FINAL NO FACE EDIT',lock,'native spring bones',len(groups),flush=True)
