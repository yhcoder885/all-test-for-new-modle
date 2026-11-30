"""Verify Gate 2 leaves the accepted hair, Face, skeleton, and performance intact."""
import bpy,hashlib,json,struct,sys
from pathlib import Path

def pts(rows):
    h=hashlib.sha256()
    for r in rows:
        h.update(struct.pack('<'+'f'*len(r),*r))
    return h.hexdigest()

def face(o):
    keys=o.data.shape_keys.key_blocks
    assert len(o.data.vertices)==4167 and len(keys)==58
    h=hashlib.sha256()
    for k in keys:
        h.update(k.name.encode())
        for v in k.data: h.update(struct.pack('<fff',*v.co))
    assert h.hexdigest()=='8be47a3461dda30399516239c47277aba3cc2ee60f76e2919df11d518f6aea92'
    return h.hexdigest()

def mats(o):
    records=[]
    for m in o.data.materials:
        nodes=m.node_tree.nodes if m.use_nodes else []
        records.append([m.name, list(m.diffuse_color), m.use_backface_culling,
            sorted([n.bl_idname,n.name,
                    [str(s.default_value[:]) if hasattr(s.default_value,'__getitem__') else str(s.default_value)
                     for s in n.inputs if hasattr(s,'default_value')]]
                   for n in nodes)])
    return records

def channels():
    records={}
    for action in bpy.data.actions:
        rows=[]
        for c in action.fcurves:
            rows.append([c.data_path,c.array_index,c.extrapolation,
                [[list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation]
                 for k in c.keyframe_points]])
        records[action.name]=rows
    return records

def snap():
    s=bpy.context.scene;s.frame_set(1)
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    hair={o.name:[pts(v.co for v in o.data.vertices),pts(o.matrix_world),
            [list(p.vertices) for p in o.data.polygons],mats(o),
            [[g.group,round(g.weight,8)] for v in o.data.vertices for g in v.groups],
            [[a.name,pts(list(k.color) for k in a.data)] for a in o.data.color_attributes]]
          for o in s.objects if o.type=='MESH' and o.name.startswith(('V6 Crown','V6 I','V6 root','V5 satin bow','V5 silk bow ribbon'))}
    bones={b.name:[b.parent.name if b.parent else None,pts(b.matrix_local)] for b in rig.data.bones}
    return json.loads(json.dumps({'face':face(s.objects['Face']),'hair':hair,'bones':bones,
        'channels':hashlib.sha256(json.dumps(channels(),sort_keys=True).encode()).hexdigest()}))

mode,out=sys.argv[sys.argv.index('--')+1:]
p=Path(out)
a=snap()
if mode=='record':
    p.write_text(json.dumps(a,separators=(',',':')))
else:
    z=json.loads(p.read_text())
    for name in ('face','hair','bones','channels'):
        if a[name]!=z[name]:
            if isinstance(z[name],dict):
                print(name,'mismatches',[n for n in z[name] if z[name][n]!=a[name].get(n)][:20])
            raise AssertionError(name)
    print('Gate 2 protected lock OK:',len(a['hair']),'hair meshes, 4167 Face × 58 keys,',len(a['bones']),'bones and original actions')
