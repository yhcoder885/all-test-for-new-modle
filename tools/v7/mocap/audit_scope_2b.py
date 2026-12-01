"""Verify first 600 primary/face frames are signed H, local skirt-only changes, true endpoint."""
from pathlib import Path
from array import array
import argparse,hashlib,json,re,sys
import bpy,numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from actor_fingerprint import equivalent_content_sha256,APPROVED_H_CONTENT_SHA

H='8c334ce74cdd14cd9fb733323c8a28d7274934f6c3f781c8f08d97c81aaff553'
FPS=30
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def realarray(k):
    v=np.empty(3*len(k),np.float32);k.foreach_get('co',v);return hashlib.sha256(v.tobytes()).hexdigest()
def actor():
    return {key:bpy.data.objects[key]for key in ('Armature','Face','Body')}
def protected(a):
    head=a['Face'];rig=a['Armature']
    return dict(objects=sorted((ob.name,ob.type)for ob in bpy.context.scene.objects), 
      face_vectors=realarray(head.data.vertices),native_face_shapes={k.name:realarray(k.data)for k in head.data.shape_keys.key_blocks},
      signed_skeleton={k.name:(k.parent.name if k.parent else None,list(map(tuple,k.matrix_local)))for k in rig.data.bones},
      packed_images={im.name:hashlib.sha256(bytes(im.packed_file.data)).hexdigest()for im in bpy.data.images if im.packed_file})
def curves(a):
    actions={'Armature':a['Armature'].animation_data.action,
             **{nm:a[nm].data.shape_keys.animation_data.action for nm in ('Face','Body')}}
    b={}
    for nm,ac in actions.items():
        for c in ac.fcurves:
            ar=np.empty(2*len(c.keyframe_points),np.float32)
            c.keyframe_points.foreach_get('co',ar)
            b[nm,c.data_path,c.array_index]=ar.reshape((-1,2)).copy()
    return b
def main():
    p=argparse.ArgumentParser();p.add_argument('--final',type=Path,required=True);p.add_argument('--endpoint',type=Path,required=True)
    p.add_argument('--proof',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(bpy.data.filepath)
    if sha(src)!=H and equivalent_content_sha256()!=APPROVED_H_CONTENT_SHA:raise ValueError('Input should be locked H or bit-identical numerical rebuild')
    q=json.loads(a.proof.read_text());h=sha(a.final)
    if h!=q['suzu_blend_sha256']:raise ValueError('Final source hash mismatch')
    w=protected(actor());v=curves(actor())
    assert all(np.array_equal(x[:,0],np.arange(1,601))for x in v.values())
    bpy.ops.wm.open_mainfile(filepath=str(a.final.resolve()))
    x=protected(actor());u=curves(actor());s=bpy.context.scene
    assert list(x)==list(w) and x==w, 'Signed actor, face, rig or images changed'
    assert set(u)==set(v) and all(np.array_equal(x[:,0],np.arange(1,602))for x in u.values())
    assert (s.render.fps,s.render.fps_base,s.frame_start,s.frame_end,s.render.resolution_x,s.render.resolution_y)==(30,1.,1,600,1920,1080)
    changed={}
    end=json.loads(a.endpoint.read_text())
    for (part,path,k),t in u.items():
        original=v[(part,path,k)]
        fi=np.flatnonzero(t[:600,1]!=original[:,1])+1
        if part=='Armature':
            b,field=re.match(r'^pose\.bones\["([^"]+)"\]\.(\w+)$',path).groups()
            exp=end['bones'][b]['quaternion'if field=='rotation_quaternion'else field][k]
            if fi.size:
                if not re.fullmatch(r'J_Sec_[LR]_Skirt(?:Back|Front|Side)(?:_end)?_01',b):
                    raise ValueError(('Moved non-skirt completed H track',b))
                changed[b]=sorted(set(changed.get(b,[]))|set(fi.tolist()))
        else:
            name=re.match(r'^key_blocks\["([^"]+)"\]\.value$',path).group(1)
            exp=end['shape_keys'][part][name]
            if fi.size:raise ValueError(('Changed published Face or hidden Body key shape value in 1..600',part,name))
        if t[-1,1]!=np.float32(exp):raise ValueError(('Wrong true endpoint',part,path))
    assert changed and all(394<=i<=420 for j in changed.values()for i in j)
    files=[i.name for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file]
    ico=[o.name for o in bpy.data.objects if o.type=='MESH' and ('icosphere' in o.name.casefold() or 'icosphere'in o.data.name.casefold())]
    if files or ico:raise ValueError((files,ico))
    out={'exact_canonical_sha256':h,'action_paths_directly_checked':len(u),'actual_changed_existing_skirt_bones':changed,
        'non_skirt_600_sample_values_bit_identity_to_H':True,'actual_right_endpoint_matches_recorded_source_handoff_all_paths':True,
        'native_face_keys_including_basis':len(w['native_face_shapes']),'native_skeleton':len(w['signed_skeleton']),
        'scene_instances_retained':len(w['objects']),'unpacked':files,'icospheres':ico}
    a.out.write_text(json.dumps(out,indent=2)+'\n')
    print(sha(a.final),len(u),len(changed),'physical scope and endpoint PASS',flush=True)
if __name__=='__main__':main()
