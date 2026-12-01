#!/usr/bin/env python3
"""Apply the three native closed-lash keys to a SEPARATE working copy. Does not animate or publish."""
import argparse,sys
from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve();sys.path.insert(0,str(P.parent))
from closed_lash_geometry import KEYS,raw,sha
p=argparse.ArgumentParser();p.add_argument('--patch',type=Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(bpy.data.filepath)
assert sha(a.patch)==a.sha and a.out.resolve()!=src.resolve()
k=bpy.data.objects['Face'].data.shape_keys.key_blocks;v=np.load(a.patch)
assert np.array_equal(v['basisI'],raw(k['Basis'])), 'not the exact I-derived V7 Face'
for nm in KEYS:
 assert np.array_equal(v[nm+'__I'],raw(k[nm])), f'{nm} changed in target; do not overwrite'
for nm in KEYS:k[nm].data.foreach_set('co',np.ascontiguousarray(v[nm],dtype=np.float32).ravel())
bpy.data.objects['Face'].data.update()
bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True)
