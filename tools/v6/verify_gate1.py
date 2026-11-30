"""Hash the protected mesh data, placements, rig, and native face keys."""
import hashlib,json,struct,sys,bpy
from pathlib import Path

def digest(coords):
    h=hashlib.sha256()
    for row in coords:
        h.update(struct.pack('<'+'f'*len(row),*row))
    return h.hexdigest()

def snapshot():
    sc=bpy.context.scene
    sc.frame_set(1)
    f=bpy.data.objects['Face']
    keys=f.data.shape_keys.key_blocks
    face=hashlib.sha256()
    for k in keys:
        face.update(k.name.encode())
        for v in k.data: face.update(struct.pack('<fff',*v.co))
    assert len(f.data.vertices)==4167 and len(keys)==58
    expected='8be47a3461dda30399516239c47277aba3cc2ee60f76e2919df11d518f6aea92'
    assert face.hexdigest()==expected, face.hexdigest()
    meshes={}
    for o in sc.objects:
        if o.type!='MESH' or not (o.name.startswith(('Step 2A','Body','Face')) or 'lower face silhouette' in o.name):
            continue
        meshes[o.name]=[
          digest([v.co for v in o.data.vertices]),digest(o.matrix_world),
          [m.name for m in o.data.materials],
          [list(p.vertices) for p in o.data.polygons],
        ]
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    bones=[b for b in rig.data.bones if 'hair' not in b.name.lower()]
    signature={'face':face.hexdigest(),'meshes':meshes,'rest':{b.name:digest(b.matrix_local) for b in bones},'poses':{}}
    for frame in (1,30,110,153,241,342):
        sc.frame_set(frame)
        signature['poses'][frame]={b.name:digest(rig.pose.bones[b.name].matrix_basis) for b in bones}
    return json.loads(json.dumps(signature))

mode,out=sys.argv[sys.argv.index('--')+1:]
out=Path(out)
s=snapshot()
if mode=='record':
    out.write_text(json.dumps(s,separators=(',',':')))
else:
    q=json.loads(out.read_text())
    assert s['face']==q['face']
    for field in ('meshes','rest','poses'):
        assert s[field]==q[field],(field,[k for k in q[field] if s[field].get(k)!=q[field][k]][:30])
    print('V6 Gate 1 protected assets verified:',len(s['meshes']),'meshes, 4167 Face vertices and 58 keys,',len(s['rest']),'non-hair bones across six frames.')
