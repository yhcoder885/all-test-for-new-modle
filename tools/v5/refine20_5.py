"""Refine sock contact, drape and proportions without changing the approved Face."""
import math
def plush(p,c,scale):
 return c+(p-c)*scale
for o in list(S.objects):
 if o.type!='MESH' or o==F:continue
 n=o.name
 if n.startswith(('Step 2A folded sapphire silk bow','Step 2A swallowtail','Step 2A gold neck ribbon','Step 2A paired gold neck')):
  for v in o.data.vertices:v.co=plush(v.co,V((0,.084,1.279)),1.42)
 hair=n.startswith(('V5 bridging side curtain','V5 left S pony lock','V5 waterfall sculpted lock'))
 if hair or n.startswith(('V5 relief-beveled','V5 crescent fitted mount')):
  for v in o.data.vertices:
   p=v.co
   if n.startswith('V5 left S pony lock'):
    tail=ss((1.551-p.z)/.26)
    try:i=int(n.split('lock ')[1].split()[0])
    except ValueError:i=2
    p.z-=tail*(.120+.033*math.sin(i*1.26));p.x-=.009*tail*math.sin(i*1.04)
   elif n.startswith('V5 bridging side curtain'):
    t=ss((1.540-p.z)/.19);p.z-=.168*t;p.x*=1+.25*t;p.y+=.050*t
   elif n.startswith('V5 waterfall sculpted lock'):
    t=ss((1.5-p.z)/.42);p.x*=1+.23*t;p.y+=.046*t
   else:p.y+=.010;p.z+=.004
 def lower(z):
  return z+.045*(z-.889)*(1-ss((z-.824)/.065))
 if n=='Body' or n.startswith(('Step 2A second skin over-knee','Step 2A narrow gold stocking','Step 2A small patent','Step 2A rounded instep','Step 2A fine brass shoe','Step 2A hugged right','Step 2A front garter','Step 2A fitted right')):
  for v in o.data.vertices:
   p=v.co
   if p.z>=.887:continue
   c=.07715 if p.x>=0 else -.07715
   p.x=c+(p.x-c)*(1-.047*math.exp(-((p.z-.129)/.066)**2))
   p.z=lower(p.z)
# Skeleton remains 186 bones. Only the leg-chain rest endpoints follow the elongation.
bpy.ops.object.select_all(action='DESELECT');R.select_set(True);bpy.context.view_layer.objects.active=R;bpy.ops.object.mode_set(mode='EDIT')
for b in R.data.edit_bones:
 if b.head.z>.890:continue
 if not any(v in b.name for v in ('Leg','Foot','Toe')):continue
 b.use_connect=False
 b.head.z=lower(b.head.z);b.tail.z=lower(b.tail.z)
bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
