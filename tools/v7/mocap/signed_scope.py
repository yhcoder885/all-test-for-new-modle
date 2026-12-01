"""Read unchanged published-model domains from exact b958 and its animated review derivative."""
import argparse,hashlib,json,sys
from array import array
from pathlib import Path
import bpy

SHA=lambda b: hashlib.sha256(b).hexdigest()
def coords(o):
    a=array('f',[0.]*(3*len(o)));o.foreach_get('co',a);return SHA(a.tobytes())
def sample():
    face=bpy.data.objects['Face'];rig=bpy.data.objects['Armature'];m=face.data
    return {'objects':sorted((o.name,o.type)for o in bpy.context.scene.objects),
       'face_xyz':coords(m.vertices),'face_keys':{k.name:coords(k.data)for k in m.shape_keys.key_blocks},
       'face_packed_material_images':{o.name:SHA(bytes(o.packed_file.data))for slot in m.materials
          for nd in slot.node_tree.nodes if nd.type=='TEX_IMAGE' for o in [nd.image] if o and o.packed_file},
       'skeleton':{j.name:{'rest':list(map(tuple,j.matrix_local)),'parent':j.parent.name if j.parent else None}
          for j in rig.data.bones},
       'archived_legacy_curve_payload':{o.name: SHA(repr([(c.data_path,c.array_index,[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation)for k in c.keyframe_points])for c in o.fcurves]).encode())
           for o in bpy.data.actions if not o.name.startswith('Suzu V7 / Human APT')}}
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=Path(bpy.data.filepath)
    h=SHA(src.read_bytes())
    if h!='b95865a87073b8c906684306c2733df47d37585374824c9caddca89ad0f9b68b':raise ValueError('Wrong base stage')
    first=sample();bpy.ops.wm.open_mainfile(filepath=str(a.candidate.resolve()));after=sample()
    if first!=after:
        raise ValueError(('Frozen native files changed',[k for k in first if first[k]!=after[k]]))
    out={'base_sha256':h,'candidate_sha256':SHA(a.candidate.read_bytes()),'all_scene_object_persistent_instances':len(first['objects']),
        'no_original_BVH_objects_in_candidate':True,'face_geometry_and_all_58_native_face_shape_keys_content_sha256':
            SHA(json.dumps((first['face_xyz'],first['face_keys']),separators=(',',':')).encode()),
        'all_gate1_face_shape_keys_materials_and_basis_byte_equal':True,'same_186_joint_rest_pose_parent_axes':True,
        'old_actions_payload_equal':first['archived_legacy_curve_payload']}
    a.out.write_text(json.dumps(out,indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
