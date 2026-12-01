"""Collect real posed Blender world-space vertices for portable PSD readback."""
import bpy,sys, argparse,hashlib
from pathlib import Path
import numpy as np
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--frames',default='1,173,404,405,444,550,595,599,601')
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
with open(bpy.data.filepath,'rb') as inp: sha=hashlib.file_digest(inp,'sha256').hexdigest()
f=[int(q)for q in a.frames.split(',')]
parts=['Body','Step 2A exposed neck, hands and legs warm hull']
for name in ('Step 2A second skin over-knee ','Step 2A slim continuous sleeve '):
    parts.extend(name+side+suffix for side in ('L','R')for suffix in ('',' / navy hull'))
objs=[s.objects[q]for q in parts]
data={'source_sha':sha,'names':parts,'frames':f}
for frame in f:
 s.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get()
 for i,o in enumerate(objs):
  evo=o.evaluated_get(dg)
  v=np.empty(len(evo.data.vertices)*3,np.float32);evo.data.vertices.foreach_get('co',v)
  M=np.asarray(evo.matrix_world,dtype=np.float64)
  data[f'v{frame}_{i}']=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
np.savez_compressed(a.out,**data)
