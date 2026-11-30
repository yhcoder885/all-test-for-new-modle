"""Exact Gate 2 framing; optional true native arm pose only in Blender working memory."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_hair import (SPAN_M,CENTER_Z_M,VIEWS,aim,configure,read_actor,save_json,sha,span_camera,studio)
from gate2_review_pose import apply_pose

def main():
    import bpy
    from mathutils import Vector
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--views',default='left,right,front,back')
    p.add_argument('--pose',help='Local rotation JSON, or embedded scene property; omitted uses the actual source frame')
    p.add_argument('--frame',type=int,default=1)
    p.add_argument('--samples',type=int,default=32)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    v=a.views.split(',')
    if len(set(v))!=len(v)or not v or not all(x in VIEWS and x!='top' for x in v):raise ValueError(a.views)
    src=Path(bpy.data.filepath);h=sha(src);t=src.stat().st_mtime_ns
    a.out.mkdir(parents=True,exist_ok=True);db=a.out/'render_manifest.json'
    s=bpy.context.scene;s.frame_set(a.frame);bpy.context.view_layer.update()
    native_pose=None if not a.pose else apply_pose(bpy,a.pose)
    geo=read_actor(s)
    neutral=studio(s);configure(s,608,1040,'CYCLES',a.samples)
    cd=bpy.data.cameras.new('Gate2 orthographic audit');cd.type='ORTHO';cd.clip_start=.01;cd.clip_end=30.
    co=bpy.data.objects.new(cd.name,cd);s.collection.objects.link(co);s.camera=co
    vspan,hspan=span_camera(cd,s,SPAN_M)
    manifest={'input_blend_name':src.name,'input_blend_sha256':h,'asset_tag':'V6',
      'blender_version':bpy.app.version_string, 'frame':s.frame_current,'geometry_unchanged_source_not_saved':True,
      'scene':geo,'studio':neutral,'engine':'CYCLES','samples_requested':a.samples,'gate2_native_review_pose':native_pose,
      'camera_contract':{'front_looks_from':'+Y','anatomical_left_looks_from':'-X','anatomical_right_looks_from':'+X','back_looks_from':'-Y',
           'horizontal_vertical_span_m':SPAN_M,'horizontal_frame_center_xyz_m':[0.,0.,CENTER_Z_M],'horizontal_size_px':[608,1040],
           'top_vertical_span_m':.61,'top_front_points_up':True,'whole_pose_held_across_views':True,
           'fit_is_fixed_not_recalculated_from_silhouette':True}, 'views':{}}
    if db.exists():
        prev=json.loads(db.read_text())
        if {k:q for k,q in prev.items() if k!='views'}!=json.loads(json.dumps({k:q for k,q in manifest.items()if k!='views'})):
            raise ValueError('Output already belongs to another native pose/asset. Use a new output folder.')
        manifest['views'].update(prev['views'])
    for view in v:
        nm,az,d=VIEWS[view]
        at=Vector((0.,0.,CENTER_Z_M));co.location=at+5*Vector(d);aim(co,at)
        pp=a.out/nm
        work=pp.with_suffix('.pending.png')
        s.render.filepath=str(work.resolve())
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise RuntimeError(view)
        os.replace(work,pp)
        manifest['views'][view]={'file':pp.name, 'sha256':sha(pp),'width_px':608,'height_px':1040,
          'projection':'ORTHOGRAPHIC','signed_anatomical_turn_deg':az,'axis_from_subject':d,'elevation_deg':0.,'body_comparison_scale':True,
          'view_vertical_span_m':vspan,'view_horizontal_span_m':hspan,'pixels_per_metre_xy':[608/hspan,1040/vspan],
          'ortho_scale_implementation_m':cd.ortho_scale,'camera_to_world_matrix_row_major':list(map(list,co.matrix_world))}
        save_json(db,manifest)
        print('BODY_CAPTURE',view,manifest['views'][view]['sha256'],flush=True)
    if t!=src.stat().st_mtime_ns or h!=sha(src):raise RuntimeError('Input is not frozen.')

if __name__=='__main__':main()
