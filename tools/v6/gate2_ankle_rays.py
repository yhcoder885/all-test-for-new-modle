"""Diagnostic for ankle-stockings showing through the real closed rear shoe wall."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gate2_sections import CANONICAL, garment_mesh, make_role_groups
from gate2_pose_audit import union

def main():
    import bpy
    from mathutils import Vector
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--out',required=True,type=Path);q.add_argument('--roles',type=Path)
    a=q.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath);sh=hashlib.sha256(src.read_bytes()).hexdigest()
    S=bpy.context.scene;S.frame_set(1);bpy.context.view_layer.update()
    d=bpy.context.evaluated_depsgraph_get()
    c=CANONICAL if not a.roles else {**CANONICAL,**json.loads(a.roles.read_text())}
    g=make_role_groups(bpy,d,c)
    output={}
    for lr,n in [('l',Vector((-1,0,0))),('r',Vector((1,0,0)))]:
        shoe=g['shoe_'+lr]
        sock=g['stocking_'+lr]
        closed_sh=[r for r in shoe if any(x in r[0]for x in ('welt','block heel','patent vamp','small patent leather'))]
        sn,doors=union({'outer_shoe':closed_sh})
        st,stock=union({'stocking':sock})
        # The open throat/upper leg is intentional, so test the region below and
        # behind that opening, and require the ray genuinely intersects the shoe
        # shell (we do not label rays from the visible leg above it as a failure).
        grid=.0007; total=0; leaks=[]
        for yi in range(88):
            y=-.069+grid*yi
            for zi in range(52):
                z=.026+grid*zi
                start=n*3+Vector((0,y,z));vs,_,j,ds=sn.ray_cast(start,-n,8)
                if vs is None:continue
                total+=1
                vt,_,i,dt=st.ray_cast(start,-n,8)
                if vt is not None and dt<ds-.00055:
                    leaks.append([round(y,6),round(z,6),round(float(ds-dt),7),doors[j][1]])
        leak_bbox=[[min(p[i]for p in leaks),max(p[i]for p in leaks)]for i in (0,1)] if leaks else None
        output[lr]={'true_anatomical_view':list(n),'evaluated_outer_shoe_objects':[x[0]for x in closed_sh],
                    'rays_that_hit_real_shoe_panel':total,
                    'frontmost_stocking_rays_behind_the_vamp_opening':len(leaks),
                    'stocking_outside_shoe_guard_plane_max_mm':1000*max((p[2]for p in leaks),default=0.),
                    'world_yz_bbox_of_outside_stocking_m':leak_bbox,'leak_samples_m':leaks}
    result={'sha256':sh,'frame':1,'back_wall_y_interval_m':[-.069,-.0081],
            'shoe_wall_z_interval_m':[.026,.0617], 'ray_pitch_m':.0007,'detection_margin_m':.00055,
            'notes':'Ray must intersect the actual shoe before it can count; normal stocking above the hollow collar and belt coverage on the forward instep are deliberately out of the tested band.',
            'views':output}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2)+'\n')
    print('GATE2_STOCKING',sh,{k:(v['frontmost_stocking_rays_behind_the_vamp_opening'],v['stocking_outside_shoe_guard_plane_max_mm'],
          v['world_yz_bbox_of_outside_stocking_m'])for k,v in output.items()},flush=True)
if __name__=='__main__':main()
