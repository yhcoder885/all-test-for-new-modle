"""Add only the true excluded right endpoint to the approved 600-frame actor."""
from pathlib import Path
import argparse,hashlib,json,os,re,sys
import bpy
import numpy as np

APPROVED_H='8c334ce74cdd14cd9fb733323c8a28d7274934f6c3f781c8f08d97c81aaff553'
CREDIT='e5db4d56e73291db9db95111ce27aa1b5176eada5e1e35f2187ae77cc576b7a2'
DANCE='Suzu V7 | Optical Mocap Dance'
ENDPOINT_SEMANTIC_SHA='38eb7805a541c42d91b34ba11e0838c894f833f8d22f0fae8367beac1ffb6334'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_keys(a,end,fingerprint):
    current=list(a.fcurves)
    if not current:raise RuntimeError(a.name)
    for c in current:
        ks=c.keyframe_points;vals=np.empty(2*len(ks),np.float32);ks.foreach_get('co',vals)
        if not np.array_equal(vals.reshape((-1,2))[:,0],np.arange(1,601)):
            raise ValueError((a.name,c.data_path,len(ks)))
        fingerprint.update(vals.tobytes())
        v=end(c)
        k=ks.insert(601.0,value=float(v),options={'FAST'});k.interpolation='LINEAR'
        c.update()
        read=np.empty(2*len(ks),np.float32);ks.foreach_get('co',read)
        if not np.array_equal(read[:-2],vals):raise ValueError('Preservation of source 600 samples failed')
    a.use_frame_range=True;a.frame_start=1;a.frame_end=601
    return len(current)

def main():
    p=argparse.ArgumentParser();p.add_argument('--endpoint',type=Path,required=True);p.add_argument('--scope',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath);selected=sha(src)
    ep=json.loads(a.endpoint.read_text());scope=json.loads(a.scope.read_text())
    ep_equiv=hashlib.sha256(json.dumps({k:v for k,v in ep.items() if k!='bound_model_sha256'},sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if not (scope['source_approved_h_sha256']==APPROVED_H and
            ep['bound_model_sha256']==scope.get('observed_h_equivalent_container_sha256',APPROVED_H) and
            ep_equiv==ENDPOINT_SEMANTIC_SHA and selected==scope['canonical_candidate_sha256']
            and ep['independent_source_index0']==7920):raise ValueError('Mismatched source, tweak proof or exact endpoint')
    if a.out.resolve()==src.resolve():raise ValueError('Use separate canonical production output')
    s=bpy.context.scene;rig=bpy.data.objects['Armature'];F=bpy.data.objects['Face'];B=bpy.data.objects['Body']
    assert all(len(x.data.shape_keys.key_blocks)==n for x,n in ((F,58),(B,3)))
    assert len(rig.data.bones)==186 and (s.frame_start,s.frame_end,s.render.fps)==(1,600,30)
    h=hashlib.sha256()
    body_action=rig.animation_data.action
    if not body_action:raise RuntimeError('No actual retarget action')
    def read_bone(c):
        ix=re.match(r'^pose\.bones\["([^"]+)"\]\.(location|rotation_quaternion)$',c.data_path)
        if not ix:raise ValueError((c.data_path,c.array_index))
        n,k=ix.groups()
        return ep['bones'][n]['quaternion' if k=='rotation_quaternion'else k][c.array_index]
    count={'Armature':check_keys(body_action,read_bone,h)}
    body_action.name=DANCE
    for obj in (F,B):
        k=obj.data.shape_keys
        def ev(c):
            m=re.match(r'^key_blocks\["([^"]+)"\]\.value$',c.data_path)
            if not m:raise ValueError(c.data_path)
            return ep['shape_keys'][obj.name][m.group(1)]
        ac=k.animation_data.action
        count[obj.name]=check_keys(ac,ev,h)
        ac.name=DANCE+' / '+obj.name
        k.animation_data.use_nla=False
    rig.animation_data.use_nla=False
    # An inclusive documentary endpoint is present for the interpolated
    # portable 20.000s action. Actual render remains exactly 600 images.
    assert s.frame_end==600
    s['suzu_v7_native_true_source_bvh_sha256']=CREDIT
    s['suzu_v7_course_start_seconds']=46.0;s['suzu_v7_course_stop_seconds_exclusive']=66.0
    s['suzu_v7_render_frames_1_based_inclusive']='1..600'
    s['suzu_v7_animation_endpoint_available_at_frame']=601
    s['suzu_v7_studio_profile']='Neutral diffuse pale lavender white, preserve contact shadows.'
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.fps=30;s.render.fps_base=1.
    s.frame_set(1);bpy.context.view_layer.update()
    a.out.parent.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
    tmp=a.out.with_name(a.out.stem+'.pending.blend')
    if bpy.ops.wm.save_as_mainfile(filepath=str(tmp.resolve()),compress=True)!={'FINISHED'}:raise RuntimeError('No canonical asset')
    os.replace(tmp,a.out)
    q={'suzu_blend_sha256':sha(a.out),'native_bytes':a.out.stat().st_size,
       'signed_2a_actor_sha256':APPROVED_H,'refined_12_existing_native_skirt_bones':scope['changed_native_skirt_bone_count'],
       'skirt_only_frame_adjustment':scope['only_sample_span_1_based'],'track_name':DANCE,
       'native_timeline':{'action_keys_inclusive':[1,601],'samples':601,'playback_images_inclusive':[1,600],
         'fps':30,'duration_s':20.0,'right_endpoint_original_bvh_index0':7920},
       'numeric_1_to_600_frame_track_channel_fingerprint_blend':h.hexdigest(),
       'count_of_retained_native_animation_paths':count,
       'actual_blender_scene_render_no_source_bvh_republication':True}
    a.proof.write_text(json.dumps(q,indent=2)+'\n')
    print('Canonical 2B Blender',a.out,q,flush=True)
if __name__=='__main__':main()
