"""Blender head/eye captures at a locked real-world crown-to-chin scale."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import os
import sys
from pathlib import Path

FACE_PX=(420,450)
MACRO_PX=(512,512)
MACRO_SCALE=4.0
MACRO_CENTER_WORLD_XYZ_M=(.053,0.,1.447)
CROWN_WORLD_Z_M=1.628064
CHIN_WORLD_Z_M=1.348797
PORTRAIT_ANCHORS_Y=(95,345)
EXPRESSIONS={
 'natural':{},
 'natural_smile':{'Fcl_MTH_Up':.35,'Fcl_MTH_Fun':.20},
 'open_smile':{'Fcl_MTH_Joy':1.0},
 'joy':{'Fcl_EYE_Joy':1.0},
 'surprised':{'Fcl_ALL_Surprised':1.0},
 'close':{'Fcl_EYE_Close':1.0},
}
AXES={'front':(0.,1.,0.),'left_3q':(-2**-.5,2**-.5,0.),'left':(-1.,0.,0.),'right3q':(2**-.5,2**-.5,0.)}
CAPTURES={'neutral_front':('natural','front'),'neutral_left_3q':('natural','left_3q'),'neutral_left':('natural','left'),
 'neutral_right_3q':('natural','right3q'),'natural_smile':('natural_smile','front'),'open_smile':('open_smile','front'),'joy':('joy','front'),
 'surprised':('surprised','front'),'close':('close','front'),'joy_left_3q':('joy','left_3q'),
 'close_left_3q':('close','left_3q'),'close_right_3q':('close','right3q'),
 'macro_eye':('natural','front'),'macro_close':('close','front'),'macro_joy':('joy','front')}
DEFAULT_CAPTURES='neutral_front,macro_eye,neutral_left_3q,neutral_left,natural_smile,open_smile,joy,surprised,close,joy_left_3q,close_left_3q,macro_close,macro_joy'

def fixed_camera():
    span=CROWN_WORLD_Z_M-CHIN_WORLD_Z_M
    ppm=(PORTRAIT_ANCHORS_Y[1]-PORTRAIT_ANCHORS_Y[0])/span
    h_world=FACE_PX[1]/ppm
    center_z=CROWN_WORLD_Z_M-(FACE_PX[1]/2-PORTRAIT_ANCHORS_Y[0])/ppm
    return center_z,h_world,ppm

def fixed_macro():
    ppm=fixed_camera()[2]*MACRO_SCALE
    return MACRO_CENTER_WORLD_XYZ_M,MACRO_PX[1]/ppm,ppm

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while v:=f.read(1<<20):h.update(v)
    return h.hexdigest()

def set_expression(bpy,weights):
    face=bpy.data.objects['Face']; k=face.data.shape_keys
    # Pose selects the original model keys. The old pose controller and file
    # remain unchanged on disk; no eye hiding or shader replacement is allowed.
    if k.animation_data:
        k.animation_data.use_nla=False
        k.animation_data.action=None
    for p in k.key_blocks:
        if p!=k.reference_key:p.value=float(weights.get(p.name,0.0))
    bpy.context.view_layer.update()
    out={p.name:float(p.value)for p in k.key_blocks if abs(p.value)>.0000001 and p!=k.reference_key}
    if set(out)!=set(weights) or any(abs(out[k]-v)>1e-7 for k,v in weights.items()):
        raise ValueError(f'Morph fixture overridden by a native driver: got {out}, wanted {weights}')
    return out

def actual_anchor_geometry(bpy):
    dg=bpy.context.evaluated_depsgraph_get()
    names={'main_hair_crown_ink':'V6 Ink | Crown | fitted directional scalp with ear coverage',
       'chin_outline':'V5 warm lower face silhouette'}
    out={}
    for role,name in names.items():
        x=bpy.data.objects.get(name)
        if x:
            e=x.evaluated_get(dg);m=e.to_mesh()
            try:
                pts=[e.matrix_world@v.co for v in m.vertices]
                z=max(v.z for v in pts)if role.startswith('main')else min(v.z for v in pts)
                out[role]={'object':name,'raw_world_z_m':float(z)}
            finally:e.to_mesh_clear()
    return out

def main():
    import bpy
    from mathutils import Vector
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from render_hair import aim, configure, save_json, span_camera, studio
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--captures',default=DEFAULT_CAPTURES)
    p.add_argument('--samples',type=int,default=32)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]); keys=a.captures.split(',')
    if not keys or len(keys)!=len(set(keys))or not set(keys)<=set(CAPTURES):raise ValueError(keys)
    src=Path(bpy.data.filepath);hs=sha(src); mt=src.stat().st_mtime_ns
    root=bpy.context.scene;root.frame_set(1);bpy.context.view_layer.update()
    set_expression(bpy,{})
    anchor=actual_anchor_geometry(bpy); c,span,ppm=fixed_camera()
    for role,v in anchor.items():
        expected=CROWN_WORLD_Z_M if role.startswith('main')else CHIN_WORLD_Z_M
        if abs(v['raw_world_z_m']-expected)>.002:
            raise ValueError('Gate2 locked hair/face anchors moved: '+str(anchor))
    w,h=FACE_PX;config=studio(root);configure(root,w,h,'CYCLES',a.samples)
    cdata=bpy.data.cameras.new('Gate3 locked face camera');cdata.type='ORTHO';cdata.clip_start=.01;cdata.clip_end=20.
    obj=bpy.data.objects.new(cdata.name,cdata);root.collection.objects.link(obj);root.camera=obj
    measured,hm=span_camera(cdata,root,span)
    p0=Vector((0.,0.,c))
    mx,ms,mp=fixed_macro()
    pm=Vector(mx)
    a.out.mkdir(parents=True,exist_ok=True);manifest_file=a.out/'face_render_manifest.json'
    ledger={'asset_name':src.name,'input_blend_sha256':hs,'frame':1,
       'renderer':'Cycles','samples':a.samples,'blender_version':bpy.app.version_string,'studio':config,
       'preserved_source_bytes_without_saving':True,'geometry_anchors_actual':anchor,
       'camera_lock':{'pixel_size':FACE_PX,'world_center_xyz_m':[0.,0.,c],'world_span_m_vertical':measured,
          'world_span_m_horizontal':hm,'px_per_m_xy':[w/hm,h/measured],'anchors_y':PORTRAIT_ANCHORS_Y,
          'anchors_world_z_m':[CROWN_WORLD_Z_M,CHIN_WORLD_Z_M],'hair_crown_reference_excludes_signature_flyaway':True,
          'centerline_not_from_eye_pupils':True,'height_locked_from_approved_Gate2_world_axes':True},
         'macro_camera_lock':{'is_new_true_native_orthographic_camera_optics_no_resampling':True,'pixel_size':MACRO_PX,
              'world_center_xyz_m':mx,'world_span_m_vertical':ms,'px_per_m':mp,'multiplier_vs_portrait':MACRO_SCALE},
         'captures':{}}
    if manifest_file.exists():
        old=json.loads(manifest_file.read_text())
        if {k:v for k,v in old.items()if k!='captures'}!=json.loads(json.dumps({k:v for k,v in ledger.items()if k!='captures'})):
            raise ValueError('Output binds a different input/render preset; choose a new folder.')
        ledger['captures'].update(old['captures'])
    for key in keys:
        expres,view=CAPTURES[key]
        cv=set_expression(bpy,EXPRESSIONS[expres]);d=AXES[view]
        ism=key.startswith('macro_')
        sw,sh=MACRO_PX if ism else FACE_PX
        configure(root,sw,sh,'CYCLES',a.samples)
        vv,hh=span_camera(cdata,root,ms if ism else span)
        p2=pm if ism else p0
        obj.location=p2+5*Vector(d);aim(obj,p2)
        fp=a.out/(key+'.png');tmp=fp.with_suffix('.pending.png');root.render.filepath=str(tmp.resolve())
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise RuntimeError(key)
        os.replace(tmp,fp)
        ledger['captures'][key]={'filename':fp.name,'sha256':sha(fp),'native_active_morphs':cv,
             'cardinal_axis_from_subject':list(d),'projection':'ORTHOGRAPHIC','camera_to_world_matrix':list(map(list,obj.matrix_world)),
             'camera_mode':'independent_native_macro' if ism else 'locked_face_board',
             'output_px_wh':[sw,sh],'world_vertical_span_m':vv,'world_horizontal_span_m':hh,'px_per_m_xy':[sw/hh,sh/vv]}
        if key=='natural_smile':
            ledger['captures'][key]['requested_native_morph_weights']=EXPRESSIONS[expres]
        save_json(manifest_file,ledger)
        print('FACE_CAPTURE',key,ledger['captures'][key]['sha256'],flush=True)
    if src.stat().st_mtime_ns!=mt or sha(src)!=hs:raise RuntimeError('The source file changed during audit.')

if __name__=='__main__':main()
