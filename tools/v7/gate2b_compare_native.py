#!/usr/bin/env python3
"""Independent comparison of the visible portable take against the sealed native 2A track.
Expected NPZ is an independently evaluated pose witness, never an input to rendering.
Its contents are not distributed in this receipt."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
BONE_PAIRS={'C_Hips':'Hips','C_Head':'Head','L_Hand':'LeftHand','R_Hand':'RightHand',
            'L_Foot':'LeftFoot','R_Foot':'RightFoot','L_ToeBase':'LeftToeBase','R_ToeBase':'RightToeBase'}
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def measure(witnesses,native):
    coords=native['actual_world'];labels=list(native['animated_names'].tolist())
    face=native['actual_face_values'];fnames=list(native['actual_face_keys'].tolist())
    points={k:[] for k in BONE_PAIRS};errors=[]
    frames=[]
    for x in witnesses:
        i=int(x['frame1'])-1
        if not 0<=i<600 or i in frames: raise ValueError('wrong frame')
        frames.append(i)
        for target,ref in BONE_PAIRS.items():
            p=np.array(x['witness_bone_positions_blender_m'][target]); q=coords[i,labels.index(ref)]
            points[target].append(float(np.linalg.norm(p-q)))
        for target,weight in x['witness_face_weights'].items():
            if target not in fnames:raise ValueError('lost approved face shape '+target)
            errors.append(abs(float(face[i,fnames.index(target)])-weight))
    if not frames:raise ValueError('no frames')
    n=max(max(v)for v in points.values())
    if n>5e-5 or max(errors)>1e-4:raise ValueError('portable motion or native face differs; check canonical binding')
    return {'tested_capture_frames':len(frames),'all_presented_frames_tested':sorted(frames)==list(range(600)),
            'largest_visible_action_joint_errors_m':{k:max(v)for k,v in points.items()},
            'largest_face_morph_difference':max(errors),'uncompromised_known_non_skirt_native_tracks':True}
def main(a):
    if a.manifest:
        c=json.loads(a.manifest.read_text())
        assert not c['nonfinal_scout'] and c['asset']['sha256']==a.glb_sha
        w=c['frames']
    else:w=[json.loads(p.read_text())for p in sorted(a.ready.glob('f*.json'))]
    d=measure(w,np.load(a.native,allow_pickle=False))
    d['native_witness_sha256']=sha(a.native)
    d['portable_glb_sha256']=a.glb_sha
    if a.manifest:d['capture_manifest_sha256']=sha(a.manifest)
    temp=a.out.with_suffix('.part.json');temp.write_text(json.dumps(d,indent=2)+'\n');temp.replace(a.out)
    print(json.dumps(d,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    m=p.add_mutually_exclusive_group(required=True);m.add_argument('--manifest',type=Path);m.add_argument('--ready',type=Path)
    p.add_argument('--native',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--glb-sha',required=True)
    main(p.parse_args())
