"""Actually re-open the baked .blend and verify the scope and exact 600 playback samples."""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from retarget import MAP

def main():
    p=argparse.ArgumentParser();p.add_argument('--source-cache',type=Path,required=True);p.add_argument('--expected',type=Path,required=True)
    p.add_argument('--ledger',type=Path,required=True);p.add_argument('--endpoint',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    inp=Path(bpy.data.filepath);hs=hashlib.sha256(inp.read_bytes()).hexdigest()
    s=bpy.context.scene;r=bpy.data.objects['Armature'];fa=bpy.data.objects['Face']
    q=np.load(a.source_cache,allow_pickle=False);g=np.load(a.expected,allow_pickle=False)
    led=json.loads(a.ledger.read_text());end=json.loads(a.endpoint.read_text())
    assert led['asset_sha256']==end['bound_model_sha256']==hs
    assert (s.render.fps,s.render.fps_base,s.frame_start,s.frame_end)==(30,1.0,1,600)
    assert len(r.data.bones)==186 and len(fa.data.vertices)==4167 and len(fa.data.shape_keys.key_blocks)==58
    labs=list(g['target_joint_labels']);pose=g['target_heads_m']
    assert pose.shape[0]==601
    a1=r.animation_data.action;ar=[]
    for c in a1.fcurves:
        k=np.empty(2*len(c.keyframe_points),np.float32);c.keyframe_points.foreach_get('co',k)
        assert np.array_equal(k.reshape((-1,2))[:,0],np.arange(1,601)),c.data_path
        ar.append((c.data_path,c.array_index))
    assert not r.animation_data.use_nla
    Q_raw=q['r120'][::4];bone_names=list(q['bone_names'])
    respect=['Hips','Spine','Spine1','Spine3','Neck','Head']
    respect += [f'{side}{x}'for side in ('Left','Right') for x in ('Shoulder','Arm','ForeArm','Hand','Foot','ToeBase')]
    pas=[]
    ts=[]
    err=[]
    for i in range(600):
        s.frame_set(i+1);bpy.context.view_layer.update()
        p=np.array([tuple(r.pose.bones[l].head)for l in labs])
        ts.append(p[labs.index('J_Bip_C_Hips')]);err.append(float(np.linalg.norm(p-pose[i],axis=1).max()))
        for source in respect:
            b=MAP[source]
            q0=np.asarray(r.pose.bones[b].matrix.to_3x3(),np.float64)@np.asarray(r.data.bones[b].matrix_local.to_3x3(),np.float64).T
            rr=Q_raw[i,bone_names.index(source)]
            pas.append(np.max(np.abs(q0-rr)))
    z=np.array(ts)
    spans=np.ptp(z,axis=0);pfx=np.corrcoef(z[:,0],q['x120'][::4][:600,0,0])[0,1];pfy=np.corrcoef(z[:,1],q['x120'][::4][:600,0,1])[0,1]
    assert max(err)<3e-5,(max(err),err.index(max(err))+1)
    assert max(pas)<4e-5,(max(pas),pas.index(max(pas)))
    assert min(pfx,pfy)>.99999998
    # Authentic exclusive right-end geometry-free witness check. Its frame
    # from the same raw source is not keyed in the retained animation.
    rb=r.pose.bones['J_Bip_C_Hips'];r.animation_data.action=None
    for k,v in end['bones'].items():
        tar=r.pose.bones[k];tar.rotation_quaternion=v['quaternion']
        if 'location'in v:tar.location=v['location']
    bpy.context.view_layer.update()
    end_max=float(np.linalg.norm(np.array([tuple(r.pose.bones[l].head)for l in labs])-pose[-1],axis=1).max())
    assert end_max<3e-5,('Independently composed endpoint',end_max)
    info={'candidate_sha256':hs,'stored_action_fcurves_confirmed_exact_600':len(ar),
      'separate_20_second_end_pose_reproduced_error_m':end_max,
      'main_joint_world_head_max_error_to_expected_retarget_m':max(err),
      'actual_collar_shoulders_arms_wrists_torso_foot_rotations_raw_source_matrix_max_abs_error':max(pas),
      'scaled_body_hips_xy_trajectory_correlation_to_source':[float(pfx),float(pfy)],
      'native_actor_hips_measured_span_xyz_m':spans.tolist(),'native_joint_count':186,'native_face_vertices_and_shape_keys':[4167,58],
      'original_gate1_duration_unchanged':True,'not_full_motion_video_render':True}
    a.out.write_text(json.dumps(info,indent=2)+'\n')
    print(info,flush=True)
if __name__=='__main__':main()
