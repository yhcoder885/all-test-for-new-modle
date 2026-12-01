"""Read the staged exact files, not WIP; crosscheck actual transport, optics and invariants."""
from pathlib import Path
import argparse,gzip,hashlib,json,struct
from PIL import Image

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def demand(ok,why):
    if not ok:raise ValueError(why)
def run(stage):
    p=stage/'previews/v7_gate1'
    b=load(p/'face_scope_and_uv.json')
    v=load(p/'portable_proof.json')
    r=load(p/'blender_camera_and_pose_proof.json')
    g=load(p/'gate2_comparator_cameras.json')
    generated_blend=sha(stage/'assets/suzu_v7_gate1.blend')
    generated_glb=sha(stage/'assets/suzu_v7_gate1.glb')
    demand(generated_blend==b['output_blend_sha256']==v['source_blend_sha256']==r['sha256'],'Different Blend bytes in render/export proof')
    demand(generated_glb==v['glb_sha256'],'Different GLB bytes')
    demand(b['signed_gate2_sha256']==g['sha256'],'Wrong runtime Gate2 comparator')
    p0=stage/'assets/suzu_v7_gate1.glb';raw=p0.read_bytes()
    magic,ver,length,s,typ=struct.unpack_from('<4sIIII',raw)
    demand((magic,ver,length,typ)==(b'glTF',2,len(raw),0x4e4f534a),'Invalid actual GLB')
    glb=json.loads(raw[20:20+s])
    demand(len(glb['animations'])==1 and len(glb['animations'][0]['channels'])==559,'Native old animation changed')
    demand(len(glb['skins'][0]['joints'])==186,'Native skeleton')
    face=next(o for o in glb['meshes']if len(o.get('extras',{}).get('targetNames',[]))==57)
    demand(['Basis']+face['extras']['targetNames']==b['native_shape_key_names'],'Native 58 keys')
    demand(len(b['native_geometry_scope_arrays'])==59 and all(x['outside_allowed_changed']==0 for x in b['native_geometry_scope_arrays']),'Face vertex scope')
    demand(b['all_geometry_material_binding_armature_native_action_digest_before']==b['all_geometry_material_binding_armature_native_action_digest_after'],'Protected geometry digest')
    rr=b['iris_geometry']
    demand(rr['iris_vertex_count']==212 and all(max(abs(i-1.055)for i in x['expansion_ratio'])<.00002 for x in rr['both_iris'].values()),'Iris cap geometry increment')
    roi_name={'L':'eye_screen_right_512','R':'eye_screen_left_512'}
    for axis,stem in roi_name.items():
        f=p/(stem+'.png')
        demand(Image.open(f).size==(512,512),'Actual native 512 image dimensions')
        info=r['captures']['eye_anatomical_'+axis]
        demand(sha(f)==info['sha256'] and info['optical_px']==[512,512],'Macro bytes did not come from the original camera')
        w=info['center_m'][0]
        demand((w<0)==(axis=='L'),'Swapped/mirrored eye')
    for img in ('whole_face_and_body_audit','whole_face_and_body_audit_grid'):
        demand(Image.open(p/(img+'.png')).size==(2055,727),'Whole face multiscale board missing')
    demand(Image.open(p/'same_side_eye_and_5expr.png').size==(2166,1520),'Missing dedicated comparison board')
    source_iris=p/'iris_uv_2k.png'
    demand(Image.open(source_iris).size==(2048,2048) and sha(source_iris)==next(x['packed_sha256']for x in b['repaint']if x['material_index']==1),'Missing exact packed 2K iris texture')
    poses=load(stage/'tools/v7/pose_presets.json')['poses']
    for e in ('natural','open','healing','surprise','wink','closed'):
        demand(r['captures'][e+'_face']['expression']==poses[e],f'Actual {e} camera used different preset')
    demand(.22<=poses['open']['Fcl_EYE_Joy']<=.32,'Raise lower lid in true open smile')
    demand(all(not any('Hide' in k for k in pose)for pose in poses.values()),'No visibility-hiding expression')
    historical=load(p/'historical_closure_35um.json')
    demand(historical['source_sha256']==generated_blend,'Wrong source in historical hole-raster report')
    witnesses=[v for x in historical['true_41_by_41_grid_centered_exact_prior_witness'].values() for v in x.values()]
    demand(len(witnesses)==10 and sum(v['rays'] for v in witnesses)==16810 and all(v['first_actual_eye_surface_count']==0 for v in witnesses),'Historical close or wink optics failed')
    if (p/'stage_independent_results.json').is_file():
        independent=load(p/'stage_independent_results.json')
        demand(independent['tested_source_sha256']==generated_blend,'Different independent test subject')
        demand(all(i['opaque_eye_surface_leaks']==0 for i in independent['closed_geometry_checks'].values()),'Independent physical closure rejected')
    ledger=p/'native_face_vertex_scope.json.gz'
    if ledger.is_file():
        obj=json.loads(gzip.decompress(ledger.read_bytes()))
        demand(obj['output_blend_sha256']==generated_blend and obj['geometry_array_digest']==b['native_geometry_scope_arrays'],'Source exact shape audit ledger')
    return {'result':'verified portable and presentation bundle; this is not reviewer approval',
      'blend_sha256':generated_blend,'glb_sha256':generated_glb,'whole_and_grid':[2055,727],
      'same_side_and_5_expression_tiles':[2166,1520],'anatomical_eyes_camera_size':[512,512],
      'independent_results_checked':(p/'stage_independent_results.json').is_file()}
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('stage',type=Path)
    q=cli.parse_args()
    print(json.dumps(run(q.stage),indent=2))
if __name__=='__main__':main()
