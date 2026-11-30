"""Compare native Blender Face keys, rejecting non-ocular geometry deltas."""
import bpy,sys,hashlib,json,struct
from collections import defaultdict
from pathlib import Path

def mesh_sha(o):
    h=hashlib.sha256()
    for v in o.data.vertices: h.update(struct.pack('<fff',*v.co))
    for f in o.data.polygons:
        h.update(struct.pack('<i',f.material_index))
        for i in f.vertices: h.update(struct.pack('<i',i))
        h.update(b'\xff')
    for m in o.matrix_world: h.update(struct.pack('<ffff',*m))
    return h.hexdigest()

def snapshot():
    s=bpy.context.scene;s.frame_set(1)
    f=s.objects['Face']
    section=defaultdict(set)
    k=f.data.shape_keys.key_blocks
    assert len(f.data.vertices)==4167 and len(k)==58
    for poly in f.data.polygons:
        name=f.data.materials[poly.material_index].name.split('_00_')[-2].split('_')[-1]
        for i in poly.vertices: section[i].add(name.lower())
    allow=[]
    for i,p in enumerate(k[0].data):
        x,y,z=p.co;t=section[i]
        if any(n.startswith('ey') or 'faceeye' in n or 'facebrow' in n for n in t) and not 'facemouth' in t:
            allow.append(i)
        elif 'face' in t and .0130<=abs(x)<=.0890 and y>=.022 and 1.408<=z<=1.500:
            allow.append(i)
    return {
       'key_names':[p.name for p in k],
       'key_coords':[[list(v.co) for v in p.data] for p in k],
       'allowed_reference':allow,
       'face_topology':[list(p.vertices) for p in f.data.polygons],
       'dressed_hair':{o.name:mesh_sha(o) for o in s.objects if o.type=='MESH' and o!=f and
          o.name.startswith(('Step 2A','V6 ','V5 ','Body'))},
    }

mode,name=sys.argv[sys.argv.index('--')+1:];out=Path(name)
current=snapshot()
if mode=='record':
    out.write_text(json.dumps(current,separators=(',',':')))
    print('Gate3 signoff reference permitted bounding mask',len(current['allowed_reference']))
else:
    baseline=json.loads(out.read_text())
    for k in ('key_names','face_topology','dressed_hair'):assert current[k]==baseline[k],k
    allow=set(baseline['allowed_reference']);changed=set();forbidden=set()
    for a,b in zip(baseline['key_coords'],current['key_coords']):
        for i,(x,y) in enumerate(zip(a,b)):
            if x!=y:
                changed.add(i)
                if i not in allow: forbidden.add(i)
    assert not forbidden,sorted(forbidden)
    print('Gate3 all 58 keys / 4167 vertices:',len(changed),'moved within conservatively bounded eye regions; outside exact 0')
