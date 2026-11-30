"""Suzu Stage 1 proportion and facial-geometry working mesh."""
import bpy, bisect, json, math, os
from pathlib import Path
from mathutils import Vector
stage=Path(__file__).resolve().parent
rig=bpy.data.objects['Suzu · Humanoid']; face=bpy.data.objects['Suzu · Face']; body=bpy.data.objects['Suzu · Body']
bones={b.name:b.head_local.copy() for b in rig.data.bones}
ks=face.data.shape_keys.key_blocks
keys=[k.name for k in ks]
assert len(keys)==58 and len(bones)==154
weights=lambda o:tuple(tuple((w.group,w.weight) for w in v.groups) for v in o.data.vertices)
unchanged=weights(body),weights(face)
marks=[(0,0),(.082,.080),(.462,.495),(.837,.885),(.878,.925),(.9255,.984),(1.0475,1.091),(1.1505,1.193),(1.245,1.278),(1.2795,1.315),(1.324,1.378),(1.6,1.62)]
old_z=[a for a,b in marks]
sec=[(v-u)/(b-a) for (a,u),(b,v) in zip(marks,marks[1:])]
slopes=[sec[0],*[2/(1/a+1/b) for a,b in zip(sec,sec[1:])],sec[-1]]
def height(z):
    i=max(0,min(len(sec)-1,bisect.bisect_right(old_z,z)-1))
    a,u=marks[i];b,v=marks[i+1];d=b-a;t=(z-a)/d
    if t<=0:return u+slopes[i]*(z-a)
    if t>=1:return v+slopes[i+1]*(z-b)
    return u+(v-u)*(3*t*t-2*t*t*t)+d*t*(1-t)*(slopes[i]*(1-t)-slopes[i+1]*t)
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def bell(z,m,s):return math.exp(-.5*((z-m)/s)**2)
def map_body(p):
    x,y,z=p;head=smooth((z-1.290)/.057)
    x*=1-.214*head;y=.019+(y-.019)*(1-.098*head)
    ctr=.077 if x>=0 else -.077
    taper=min(.172,.155*bell(z,.105,.044)+.115*(1-smooth(z/.075))+.045*bell(z,.27,.12))
    if z<.65:
        x=ctr+(x-ctr)*(1-taper);cy=.023*bell(z,.073,.089);y=cy+(y-cy)*(1-taper)
    return Vector((x,y,height(z)))
def arm(l):
    a,e,h=[bones[f'J_Bip_{l}_{n}'] for n in ('UpperArm','LowerArm','Hand')]
    s=1 if l=='L' else -1
    u=Vector((s*.103,a.y,1.278));v=u+Vector((s*.111,e.y-a.y,-.188));w=v+Vector((s*.109,h.y-e.y,-.192))
    return a,e,h,u,v,w,(h-a).normalized()
arms={l:arm(l) for l in ('L','R')}
def arm_map(p,l):
    a,e,h,u,v,w,d=arms[l]
    t=(p-a).dot(d);k=(e-a).dot(d);m=(h-a).length
    if t>m:return w+(p-h)*.80
    if t<=k:r=max(0,t)/k;ctx=a.lerp(e,r);target=u.lerp(v,r)
    else:r=(t-k)/(m-k);ctx=e.lerp(h,r);target=v.lerp(w,r)
    scale=1-.16*smooth(t/.10)-.04*smooth((t-m+.045)/.045)
    return target+(p-ctx)*scale
def arm_type(n):
    return any(t in n for t in ('UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little'))
for v in body.data.vertices:
    p=v.co.copy();x=p.x;side='L' if x>=0 else 'R'
    score=sum(g.weight for g in v.groups if (n:=body.vertex_groups[g.group].name).startswith('J_Bip_'+side+'_') and arm_type(n) or 'Twist' in n and side in n.split('_') and p.z>.84)
    v.co=map_body(p).lerp(arm_map(p,side),smooth(max(score,smooth((abs(x)-.17)/.069) if p.z>.80 else 0)))
roles=[set() for _ in face.data.vertices]
for f in face.data.polygons:
    n=face.data.materials[f.material_index].name.split('•')[1].strip()
    for i in f.vertices:roles[i].add(n)
flat=[map_body(k.co) for k in ks[0].data]
def span(points,axis):return max(p[axis] for p in points)-min(p[axis] for p in points)
def mid(points,axis):return .5*(max(p[axis] for p in points)+min(p[axis] for p in points))
piv={}
for sign in (-1,1):
    eye=[p for n,p in enumerate(flat) if sign*p.x>0 and 'iris' in roles[n]]
    piv[sign]=(mid(eye,0),mid(eye,2))
def expression_map(v,i):
    p=map_body(v);x,y,z=p; a=abs(x);sgn=-1 if flat[i].x<0 else 1
    cx,cz=piv[sgn]
    x0,y0,z0=flat[i]
    role=roles[i]
    eye=bell(x0,cx,.020)*bell(z0,cz,.023)*smooth((-y0-.027)/.026)
    full=bool(role & {'iris','highlight','white','line'}) and z0>cz-.038 
    if full:eye=1.
    x+=(x-cx)*.273*eye
    z+=((z-cz)*.275-.0045)*eye
    if 'white' in role and 'skin' not in role:
        outer=smooth((abs(x0)-abs(cx)-.008)/.012)
        lower=smooth((cz+.008-z0)/.022)
        q=outer*(.52+.48*lower)
        x-=sgn*.0047*q; y+=.0042*q; z+=.0022*q
    if 'line' in role and 'skin' not in role and z0>cz:
        s=bell(abs(x0),abs(cx)+.015,.011)*bell(z0,cz+.013,.012)
        z+=.0023*s; y-=.0011*s
    if 'skin' in role:
        jaw=bell(z0,1.407,.023)*smooth((abs(x0)-.008)/.025)*smooth((-y0-.018)/.039)
        x*=1+.075*jaw
        z+=.0027*bell(abs(x0),0,.018)*bell(z0,1.378,.013)*smooth((-y0-.021)/.033)
        front=smooth((-y0-.028)/.034)
        cheek=bell(abs(x0),.036,.024)*bell(z0,1.446,.022)*front
        y-=.0026*cheek;x+=sgn*.0011*cheek
    mouth=bell(z0,1.407,.012)*smooth((-y0-.041)/.019)*bell(a,0,.041)
    if 'mouth' in role:mouth=max(.83,mouth)
    z+=(.002-.0042*bell(a,0,.011))*mouth
    return x,y,z
for key in ks:
    for i,v in enumerate(key.data): v.co=expression_map(v.co,i)
for v,k in zip(face.data.vertices,ks[0].data):v.co=k.co
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
for b in rig.data.edit_bones:b.use_connect=False
for b in rig.data.edit_bones:
    side='L' if '_L_' in b.name else 'R' if '_R_' in b.name else None
    if side and (arm_type(b.name) or 'Twist' in b.name and b.head.z>.83):
        transform=lambda p:arm_map(p,side)
    else:transform=map_body
    b.head=transform(b.head);b.tail=transform(b.tail)
bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
assert [k.name for k in ks]==keys and (weights(body),weights(face))==unchanged
crown=max(v.co.z for v in body.data.vertices)
chin=min(v.co.z for v in face.data.vertices)
eyestats={}
for s in (-1,1):
    ids=[n for n,p in enumerate(flat) if p.x*s>0 and 'iris' in roles[n]]
    eyestats[s]=[span([ks[0].data[i].co for i in ids],k)/span([flat[i] for i in ids],k) for k in (0,2)]
assert all(1.25<x<1.30 for pp in eyestats.values() for x in pp)
assert abs(crown-1.62)<.001 and abs(chin-1.380)<.003
report={'height':crown,'chin':chin,'heads':crown/(crown-chin),'native_key_blocks':len(ks),'bone_count':len(bones),'iris_xy_after_vs_new_body_baseline':eyestats,'pose_angle':math.degrees(math.atan2(.220,.380))}
rig['suzu_v3_proportion_report']=json.dumps(report)
(stage/'stage1_body_face.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(stage/'stage1_body_face.blend'),compress=True)
