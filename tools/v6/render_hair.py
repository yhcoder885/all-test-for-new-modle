"""Blender background runner: exact axis orthographics for hair Gate 1, without saving the model."""
from __future__ import annotations
import argparse, hashlib, json, math, os, sys
from pathlib import Path
import bpy
from mathutils import Vector

VIEWS = {
    'left': ('left_90.png', 90, (-1., 0., 0.)),
    'back': ('back_180.png', 180, (0., -1., 0.)),
    'right': ('right_90.png', -90, (1., 0., 0.)),
    'front': ('front_0.png', 0, (0., 1., 0.)),
    'left_3q': ('left_3q_45.png', 45, (-2**-.5, 2**-.5, 0.)),
    'right_3q': ('right_3q_45.png', -45, (2**-.5, 2**-.5, 0.)),
    'top': ('top_nadir.png', None, (0., 0., 1.)),
}
SPAN_M = 1.88
CENTER_Z_M = .835
TOP_SPAN_M = .61
DEFAULT_SIZE = (608, 1040)

def sha(path):
    h=hashlib.sha256()
    with open(path, 'rb') as f:
        for q in iter(lambda:f.read(1<<20),b''):h.update(q)
    return h.hexdigest()

def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def studio(scene):
    # Same four neutral softboxes in world space for all views and for both revisions.
    # No replacement shader, mesh, pose or per-view light/exposure adjustment.
    specs = ((-3., 4., 5., 425., 5.), (3., 3.2, 3.6, 245., 4.5),
             (2.2, -4., 4.7, 435., 5.), (-3., -3.3, 3.5, 245., 4.5))
    hidden = []
    for x in tuple(scene.objects):
        if x.type == 'LIGHT' and not x.hide_render:
            x.hide_render = True; hidden.append(x.name)
    for i, (x, y, z, power, size) in enumerate(specs):
        d = bpy.data.lights.new(f'AuditSoftbox{i}', 'AREA')
        d.energy = power; d.shape = 'DISK'; d.size = size
        o = bpy.data.objects.new(d.name, d); scene.collection.objects.link(o); o.location = (x,y,z)
        aim(o, (0.,0.,1.12))
    if scene.world is None:
        scene.world = bpy.data.worlds.new('AuditWorld')
    return {'softboxes_xyz_W_diameter_m': specs, 'other_lights_hidden_in_audit_memory_only': hidden,
            'fixed_view_transform': 'Standard', 'exposure': 0.0, 'gamma': 1.0}

def configure(scene, w, h, engine, samples):
    r = scene.render
    r.engine = ('BLENDER_EEVEE' if engine=='BLENDER_EEVEE_NEXT' and bpy.app.version < (4,2,0) else engine); r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.film_transparent = True; r.use_border = False; r.use_crop_to_border = False
    r.use_compositing = False; r.use_sequencer = False; r.use_file_extension = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
    r.image_settings.compression = 28; r.dither_intensity = 0.0
    if hasattr(r,'use_motion_blur'): r.use_motion_blur = False
    v = scene.view_settings;v.view_transform = 'Standard';v.look = 'None';v.exposure = 0.0;v.gamma = 1.0
    if engine == 'CYCLES':
        scene.cycles.samples = samples;scene.cycles.use_denoising = False  # Portable even on Blender builds without OpenImageDenoise.
    elif hasattr(scene, 'eevee'):
        for n in ('taa_render_samples', 'taa_samples'):
            if hasattr(scene.eevee,n):setattr(scene.eevee,n,samples)

def span_camera(camera, scene, vertical_span):
    def measure():
        cs = camera.view_frame(scene=scene)
        return max(v.y for v in cs)-min(v.y for v in cs), max(v.x for v in cs)-min(v.x for v in cs)
    camera.sensor_fit='AUTO';camera.ortho_scale=vertical_span
    measured,_=measure();camera.ortho_scale*=vertical_span/measured
    v,h=measure()
    if abs(v-vertical_span)>.000002:
        raise RuntimeError(f'Invalid orthographic vertical span: {v} wanted {vertical_span}')
    return float(v),float(h)

def read_actor(scene):
    dg=bpy.context.evaluated_depsgraph_get(); meshes=[];bounds=[]
    for o in scene.objects:
        if o.type in ('MESH','CURVE','SURFACE','FONT') and not o.hide_render:
            q=o.evaluated_get(dg)
            if not getattr(q,'bound_box',None):continue
            pts=[q.matrix_world@Vector(v) for v in q.bound_box]
            bounds+=pts;meshes.append(o.name)
    if not meshes:raise RuntimeError('No renderable model objects')
    bounds=[[min(p[k] for p in bounds) for k in range(3)], [max(p[k] for p in bounds) for k in range(3)]]
    return {'evaluated_renderable_geometry_count':len(meshes),'full_model_world_aabb_xyz_m':bounds,'pose_frame':scene.frame_current}

def save_json(path, record):
    nxt=path.with_suffix('.pending.json');nxt.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n');os.replace(nxt,path)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--out',type=Path,required=True); a.add_argument('--tag',default='V6')
    a.add_argument('--views',default=','.join(VIEWS), help='comma-separated: '+','.join(VIEWS))
    a.add_argument('--frame',type=int,default=1);a.add_argument('--size',default='608x1040');a.add_argument('--samples',type=int,default=48)
    a.add_argument('--engine',choices=('BLENDER_EEVEE_NEXT','CYCLES'),default='BLENDER_EEVEE_NEXT')
    q=a.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []);w,h=map(int,q.size.lower().split('x'))
    if not (160<=w<=2048 and 320<=h<=3072 and h>=w and q.samples>0):raise ValueError(q.size)
    keys=q.views.split(',');assert len(keys)==len(set(keys)) and all(k in VIEWS for k in keys),q.views
    src=Path(bpy.data.filepath);assert src.is_file(); sh=sha(src); mt=src.stat().st_mtime_ns
    q.out.mkdir(parents=True,exist_ok=True)
    path=q.out/'render_manifest.json';scene=bpy.context.scene
    scene.frame_set(q.frame)
    for layer in scene.view_layers:layer.update()
    geom=read_actor(scene)
    zlo,zhi=geom['full_model_world_aabb_xyz_m'][0][2],geom['full_model_world_aabb_xyz_m'][1][2]
    if not (-.105-.004<zlo<.14 and 1.4<zhi<1.775+.004):
        raise RuntimeError(f'The fixed world-frame crops or has wrong units: Z evaluated [{zlo:.5f},{zhi:.5f}]; audit uses .835 ± .940 m. Inspect, do not auto-fit or massage.')
    setup=studio(scene)
    cam=bpy.data.cameras.new('Gate1AuditOrthographic');cam.type='ORTHO';cam.clip_start=.01;cam.clip_end=30.;cam.dof.use_dof=False
    o=bpy.data.objects.new(cam.name,cam);scene.collection.objects.link(o);scene.camera=o
    meta={'input_blend_name':src.name,'input_blend_sha256':sh,'asset_tag':q.tag,'blender_version':bpy.app.version_string,
          'frame':q.frame,'geometry_unchanged_source_not_saved':True,'scene':geom,'studio':setup,'engine':q.engine,'samples_requested':q.samples,
          'camera_contract':{'front_looks_from':'+Y','anatomical_left_looks_from':'-X','anatomical_right_looks_from':'+X','back_looks_from':'-Y',
             'horizontal_vertical_span_m':SPAN_M,'horizontal_frame_center_xyz_m':[0.,0.,CENTER_Z_M],'horizontal_size_px':[w,h],
             'top_vertical_span_m':TOP_SPAN_M,'top_front_points_up':True,'whole_pose_held_across_views':True,
             'fit_is_fixed_not_recalculated_from_silhouette':True}, 'views':{}}
    if path.exists():
        old=json.loads(path.read_text()); base={k:v for k,v in old.items() if k!='views'}
        if base!=json.loads(json.dumps({k:v for k,v in meta.items() if k!='views'})):
            raise RuntimeError('This output directory already contains a different model or camera lock; choose a new --out.')
        meta['views'].update(old['views'])
    for k in keys:
        nm,theta,vec=VIEWS[k];d=Vector(vec)
        if k=='top':
            configure(scene,w,w,q.engine,q.samples);o.location=(0.,0.,5.);o.rotation_euler=(0.,0.,0.);vs,hs=span_camera(cam,scene,TOP_SPAN_M)
        else:
            configure(scene,w,h,q.engine,q.samples);orientation=Vector((0.,0.,CENTER_Z_M));o.location=orientation+d*5.;aim(o,orientation)
            vs,hs=span_camera(cam,scene,SPAN_M)
        scene.render.filepath=str((q.out/(nm.removesuffix('.png')+'.pending.png')).resolve())
        status=bpy.ops.render.render(write_still=True)
        if status!={'FINISHED'}:raise RuntimeError(status)
        fp=q.out/nm;os.replace(scene.render.filepath,fp)
        rr=scene.render; fw,fh=rr.resolution_x,rr.resolution_y
        meta['views'][k]={'file':nm,'sha256':sha(fp),'width_px':fw,'height_px':fh,'projection':'ORTHOGRAPHIC',
             'signed_anatomical_turn_deg':theta,'axis_from_subject':list(vec),'elevation_deg':90 if k=='top' else 0,
             'view_vertical_span_m':vs,'view_horizontal_span_m':hs,'pixels_per_metre_xy':[fw/hs,fh/vs],
             'ortho_scale_implementation_m':cam.ortho_scale,'body_comparison_scale':k!='top',
             'camera_to_world_matrix_row_major':[list(r) for r in o.matrix_world]}
        save_json(path, meta)
        print('AUDIT_CAPTURE',k,nm,meta['views'][k]['sha256'],round(fh/vs,4),q.tag,flush=True)
    if src.stat().st_mtime_ns!=mt or sha(src)!=sh:raise RuntimeError('Source mutated during rendering; invalidate this output.')
if __name__=='__main__':main()
