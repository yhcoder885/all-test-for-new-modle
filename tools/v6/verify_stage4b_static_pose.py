"""Evaluate the actual static portrait/turntable pose without saving the model."""
from __future__ import annotations
import argparse,json,math,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_stage4b_hero import SIG,sha,pose_native,geometry_witness
from capture_dance_pose_qa import category,native_polys_by_limb,shell,cluster_shells
from physical_capture_qa import mesh

def run(dest):
    src=Path(bpy.data.filepath);assert sha(src)==SIG
    sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE')
    face=sc.objects['Face'];assert len(rig.data.bones)==186 and len(face.data.vertices)==4167 and len(face.data.shape_keys.key_blocks)==58
    pose_native(sc,rig,'neat')
    oa=category(sc.objects);dg=bpy.context.evaluated_depsgraph_get()
    body=bpy.data.objects['Body'];geo=mesh(body,dg);groups=native_polys_by_limb(body)
    parts={n:[shell((n,geo),ix)]for n,ix in groups.items()}
    shapes={n:[shell((o.name,mesh(o,dg))) for o in v]for n,v in oa.items() if not n.startswith('shoe')}
    probe=[('legs_vs_dress','legs','skirt',None),('hands_vs_dress','hands','skirt',None),
        ('hands_vs_outer_jacket','hands','jacket',None),('legs_vs_stocking_L_below_opening','legs','stocking_L',
                max(x[1][2][1]for x in shapes['stocking_L'])-.032),
        ('legs_vs_stocking_R_below_opening','legs','stocking_R',
                max(x[1][2][1]for x in shapes['stocking_R'])-.032)]
    checks={label:cluster_shells(parts[actor],shapes[fabric],ceiling)[1]for label,actor,fabric,ceiling in probe}
    scope=geometry_witness(sc);assert sha(src)==SIG
    wrists={s:tuple(rig.matrix_world@rig.pose.bones['J_Bip_'+s+'_Hand'].head)for s in 'LR'}
    cuff_bounds=[]
    for t in checks['hands_vs_outer_jacket']:
        assert t['other'].startswith('Step 2A slim continuous sleeve '),t
        b=[sum(x)/2 for x in t['xyz_bounds_m']]
        d0=min(math.dist(w,b)for w in wrists.values())
        assert d0<.028,(t,d0)
        cuff_bounds.append(d0)
    d={'source_sha256':SIG,'geometry':scope,'exposed_actual_triangle_contacts':checks,
       'normal_skin_cuff_only_center_distances_m':cuff_bounds}
    dest.write_text(json.dumps(d,indent=2)+'\n')
    assert not [q for name,a in checks.items() for q in a if name!='hands_vs_outer_jacket'],checks
    assert not scope['actual_hair_and_jacket_shell_intersections'] and not scope['actual_opposed_shoe_intersections']
    print(d,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output)
