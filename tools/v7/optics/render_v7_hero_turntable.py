#!/usr/bin/env python3
"""Independent Gate 2B optics from the exact V7 production Blend. Do not save the source."""
from pathlib import Path
import argparse, hashlib, json, math, os, sys, time
import bpy
from mathutils import Matrix, Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view

LOCK='b95865a87073b8c906684306c2733df47d37585374824c9caddca89ad0f9b68b'
NATURAL={'Fcl_MTH_Up':.473,'Fcl_MTH_Fun':.17,'Fcl_BRW_Fun':.125,'Fcl_EYE_Joy':.075}
V7_IRIS='V7_night_iris_RGBA_2K.png'
STUDIO_NAME='SUZU | lavender seamless'
TINTS=('#EAE3F4','#F8F4FC','#FBF9FD','#EFE8F8')

def digest(path):
    with Path(path).open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def dump(path,record):
    temp=path.with_suffix('.writing')
    temp.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n');os.replace(temp,path)
def point(obj,p):
    obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
def rgb(h):
    t=[int(h[k:k+2],16)/255 for k in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in t)+(1.,)
def fingerprint_model():
    face=bpy.data.objects['Face'];rig=bpy.data.objects['Armature']
    imgs={}
    for name in (V7_IRIS,'V7_sclera_top_lid_shadow.png','V7_warm_upper_lash.png','V7_high_blush_and_rose_lips.png'):
        x=bpy.data.images.get(name)
        if x is None or not x.packed_file:raise ValueError(f'Missing approved packed V7 face component: {name}')
        imgs[name]=hashlib.sha256(x.packed_file.data).hexdigest()
    h=hashlib.sha256()
    for k in face.data.shape_keys.key_blocks:
        h.update(k.name.encode('utf-8'))
        import array
        f=array.array('f',[0.])*(3*len(k.data));k.data.foreach_get('co',f)
        h.update(f.tobytes())
    if len(rig.pose.bones)!=186 or len(face.data.vertices)!=4167 or len(face.data.shape_keys.key_blocks)!=58:
        raise ValueError('Wrong V7 face/rig topology')
    return dict(iris_and_eye_packed_sha256=imgs,face_all_native_keys_sha256=h.hexdigest(),
                native_face_shape_count=len(face.data.shape_keys.key_blocks),face_vertices=len(face.data.vertices),
                character_bones=len(rig.pose.bones))
def freeze_approved_presentation(s,baseline):
    s.frame_set(1)
    rig=bpy.data.objects['Armature'];face=bpy.data.objects['Face']
    actual=bpy.context.evaluated_depsgraph_get()
    input_action=rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None
    # Apply the approved Gate 1 standing rig bases. In the final dance Blend this
    # disables the action only in this process, never saving it back to production.
    if rig.animation_data:
        rig.animation_data.use_nla=False
        rig.animation_data.action=None
    if len(baseline['bones'])!=186 or set(baseline['bones'])!=set(rig.pose.bones.keys()):
        raise ValueError('Standing-pose skeleton mismatch')
    if baseline['model_hash']!=LOCK:raise ValueError('Wrong R30.5 approved presentation-pose fixture')
    rig.matrix_world=Matrix(baseline['rig_matrix'])
    for name,b in rig.pose.bones.items():
        s0=baseline['bones'][name]
        b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(s0['quaternion'])
        b.location=Vector(s0['location']);b.scale=Vector(s0['scale'])
    # All pose-only deformations zero outside the approved native natural smile.
    # No material/geometry or stored key coordinates are modified.
    for o in s.objects:
        if o.type!='MESH' or o.data.shape_keys is None:continue
        sk=o.data.shape_keys
        if sk.animation_data:
            sk.animation_data.use_nla=False
            sk.animation_data.action=None
        weights=NATURAL if o==face else {}
        if set(weights)-set(sk.key_blocks.keys()): raise ValueError('Missing V7 natural smile channels')
        for k in sk.key_blocks:
            if k!=sk.reference_key:k.value=float(weights.get(k.name,0.))
    bpy.context.view_layer.update()
    p={k.name:float(k.value) for k in face.data.shape_keys.key_blocks if k!=face.data.shape_keys.reference_key and abs(k.value)>1e-7}
    assert set(p)==set(NATURAL) and all(abs(p[k]-NATURAL[k])<1e-7 for k in p)
    return input_action,p

def configure(s,args,w,h):
    r=s.render;r.engine='CYCLES' if args.engine=='cycles' else 'BLENDER_EEVEE_NEXT'
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.pixel_aspect_x=1.;r.pixel_aspect_y=1.;r.film_transparent=False
    r.use_stamp=False;r.use_border=False;r.use_crop_to_border=False;r.use_sequencer=False;r.use_compositing=False
    r.use_motion_blur=False;r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    r.image_settings.compression=22;r.dither_intensity=.3
    s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
    s.cycles.device='CPU';s.cycles.samples=args.samples
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.cycles.transmission_bounces=2;s.cycles.transparent_max_bounces=40
    s.cycles.use_adaptive_sampling=args.samples>=24
    s.cycles.adaptive_threshold=.026
    s.cycles.use_denoising=args.denoise
    s.cycles.seed=62706
    s.cycles.use_animated_seed=False
    if hasattr(s,'eevee'):
        s.eevee.taa_render_samples=args.samples
    r.fps=30;r.fps_base=1.

def visible_bound(s):
    deps=bpy.context.evaluated_depsgraph_get();verts=[]
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        ev=o.evaluated_get(deps);verts.extend(ev.matrix_world@Vector(v) for v in ev.bound_box)
    if not verts:raise RuntimeError('No final V7 geometry visible')
    return verts,[(min(p[i] for p in verts),max(p[i] for p in verts)) for i in range(3)]

def light_stage(s,floor,aimz,matte=False):
    # Artwork begins with approved materials. The only additions are real broad
    # stage luminaires, a matte prepared seamless floor and a presentation camera.
    for o in s.objects:
        if o.type in ('LIGHT','CAMERA'):o.hide_render=True
    s.world=bpy.data.worlds.new('Daylight sweep fill');s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.51,.48,.61,1.);bg.inputs['Strength'].default_value=.39
    for label, xyz,energy,area,col in (
       ('window key',(-2.45,3.1,4.25),340,3.9,(1.,.956,.913)),
       ('neutral front bounce',(2.8,3.0,2.66),190,4.6,(.940,.952,1.)),
       ('hair separation',(-.9,-3.,3.65),275,3.65,(.910,.906,1.)),
       ('soft return',(3.2,-2.25,2.7),180,4.4,(.980,.929,1.)),
       ):
        l=bpy.data.lights.new(STUDIO_NAME+' '+label,'AREA');l.energy=energy;l.shape='DISK';l.size=area;l.color=col
        v=bpy.data.objects.new(l.name,l);s.collection.objects.link(v);v.location=xyz;point(v,(0.,0.,aimz))
    bpy.ops.mesh.primitive_plane_add(size=1.36 if matte else 280.,location=(0,0,floor))
    ground=bpy.context.object;ground.name=STUDIO_NAME
    if matte:
        # Native ground/contact pass rendered with the actual area-light penumbra.
        # There is no raster drop shadow and no interpolation of the character.
        ground.is_shadow_catcher=True
        ground.visible_glossy=False
        grey=bpy.data.materials.new('Neutral matte studio shadow receiver')
        grey.use_nodes=True
        grey.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.81,.81,.81,1.)
        grey.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
        ground.data.materials.append(grey)
        return ground
    m=bpy.data.materials.new('Lavender matte studio paper, photographic gradient')
    m.use_nodes=True
    g=m.node_tree;ns=g.nodes;ln=g.links;ns.clear()
    coord=ns.new('ShaderNodeTexCoord');sep=ns.new('ShaderNodeSeparateXYZ')
    ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
    for i,(f,h) in enumerate(zip((.0,.27,.66,1.),TINTS)):
        el=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(f)
        el.position=f;el.color=rgb(h)
    ln.new(coord.outputs['Window'],sep.inputs[0]);ln.new(sep.outputs['Y'],ramp.inputs[0])
    diffuse=ns.new('ShaderNodeBsdfDiffuse');diffuse.inputs['Color'].default_value=rgb('#ADA2BC')
    diffuse.inputs['Roughness'].default_value=.48
    em=ns.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1.
    ln.new(ramp.outputs['Color'],em.inputs['Color'])
    paper=ns.new('ShaderNodeMixShader');paper.inputs[0].default_value=.872
    ln.new(diffuse.outputs[0],paper.inputs[1]);ln.new(em.outputs[0],paper.inputs[2])
    lightpath=ns.new('ShaderNodeLightPath');mix=ns.new('ShaderNodeMixShader')
    ln.new(lightpath.outputs['Is Camera Ray'],mix.inputs[0]);ln.new(diffuse.outputs[0],mix.inputs[1])
    ln.new(paper.outputs[0],mix.inputs[2])
    out=ns.new('ShaderNodeOutputMaterial');ln.new(mix.outputs[0],out.inputs['Surface'])
    ground.data.materials.append(m)
    return ground

def optics(s,w,h,aabb,mode):
    cam=bpy.data.cameras.new('V7 production presentation lens');cam.type='ORTHO';cam.lens=68
    cam.sensor_fit='AUTO';cam.dof.use_dof=False;cam.clip_start=.025;cam.clip_end=235
    v=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(v);s.camera=v
    lo,hi=aabb[2]
    visible_h=hi-lo
    fit=visible_h*(1.105 if mode=='hero' else 1.104)
    cam.ortho_scale=fit*max(1,w/h)
    # Don't compose off-centre legs or away from both bright eyes.
    tgt=Vector((.000,-.008,(lo+hi)/2.+(.024 if mode=='hero' else -.001)))
    return v,tgt,fit
def place(s,camera,tgt,yaw,pitch,bounded,w,h):
    phase=math.radians(yaw);span=5.55
    camera.location=tgt+Vector((span*math.sin(phase),span*math.cos(phase),span*math.tan(math.radians(pitch))))
    point(camera,tgt);bpy.context.view_layer.update()
    xy=[world_to_camera_view(s,camera,p) for p in bounded]
    box=[min(p.x for p in xy),min(p.y for p in xy),max(p.x for p in xy),max(p.y for p in xy)]
    if not (.014<min(box[:2]) and max(box[2:])<.985):
        raise RuntimeError(f'Full figure left expected open framing: {box}')
    return dict(yaw_deg=yaw,pitch_deg=pitch,projected_model_box_px=[round(box[0]*w,2),round((1-box[3])*h,2),
          round(box[2]*w,2),round((1-box[1])*h,2)], camera_world=[list(v) for v in camera.matrix_world])
def renders(n):return [int(f) for f in n.split(',')] if n else list(range(360))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--expected-sha',required=True);p.add_argument('--rest',type=Path,required=True)
    p.add_argument('--mode',choices=('hero','turn'),default='hero');p.add_argument('--width',type=int);p.add_argument('--height',type=int)
    p.add_argument('--samples',type=int,default=12);p.add_argument('--engine',choices=('cycles','eevee'),default='cycles')
    p.add_argument('--matte',action='store_true',help='Native central RGBA beauty+physical contact; compose with documented uninterrupted studio paper.')
    p.add_argument('--denoise',action='store_true');p.add_argument('--angles',default=None,help='Orbit frame indices 0..359 inclusive. Default all 360.')
    p.add_argument('--yaw',type=float,default=-8.5);p.add_argument('--pitch',type=float,default=4.7)
    p.add_argument('--final',action='store_true',help='Require exact V7 animated asset and prove nonzero source action.')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath);h0=digest(src);mt=src.stat().st_mtime_ns
    if h0!=a.expected_sha:raise ValueError(f'Source blend SHA mismatch {h0} != {a.expected_sha}')
    if not a.final and h0!=LOCK:raise ValueError('A preview must have the exact R30.5 approval file')
    w=a.width or (1800 if a.mode=='hero' else 1920);h=a.height or (2400 if a.mode=='hero' else 1080)
    seq=renders(a.angles) if a.mode=='turn' else [0]
    if a.final and (w,h)!=((1800,2400) if a.mode=='hero' else (1920,1080)):
        raise RuntimeError('Final must have the specified native dimensions')
    if len(seq)!=len(set(seq)) or any(not 0<=x<360 for x in seq):raise ValueError('Unique 0..359 orbit frames only')
    s=bpy.context.scene
    approved_rest=json.loads(a.rest.read_text())
    fp=fingerprint_model()
    if 'v7_face_fingerprint' in approved_rest and fp!=approved_rest['v7_face_fingerprint']:
        raise ValueError('Final face geometry, textures or native expression data differs from R30.5')
    if a.final and 'v7_face_fingerprint' not in approved_rest:raise ValueError('Final requires locked V7 face fingerprint')
    prev,preset=freeze_approved_presentation(s,approved_rest)
    if a.final and (not prev or ('V7' not in prev) or h0==LOCK):
        raise ValueError('Final requires the delivered V7 animation Blend; no fallback to the static gate')
    configure(s,a,w,h)
    vertices,bounds=visible_bound(s)
    camera,tgt,fit=optics(s,w,h,bounds,a.mode)
    if a.matte:
        if a.engine!='cycles':raise ValueError('Physical alpha/shadow catcher needs Cycles.')
        s.render.film_transparent=True
        s.render.image_settings.color_mode='RGBA'
        s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
        s.cycles.glossy_bounces=1
        # Crop only empty side-background columns. The model always occupies
        # much less than this central window, at the intended 1080p pixel pitch.
        x0=(w*31//100)//8*8 if a.mode=='turn' else 0
        x1=w-x0
        if a.mode=='turn':
            s.render.use_border=True;s.render.use_crop_to_border=True
            s.render.border_min_x=x0/w;s.render.border_max_x=x1/w
            s.render.border_min_y=0.;s.render.border_max_y=1.
        # No environment bounce from a painted backdrop; the photographer's
        # separate camera plate is flat, and the true floor only casts alpha.
    else:x0,x1=0,w
    ground=light_stage(s,bounds[2][0]-.00032,tgt.z,a.matte)
    a.out.mkdir(parents=True,exist_ok=True)
    file=a.out/('hero_manifest.json' if a.mode=='hero' else 'turn_manifest.json')
    record=dict(final=a.final,mode=a.mode,renderer=s.render.engine,blender=bpy.app.version_string,
        source_name=src.name,source_sha256=h0,source_action_before_nonpersistent_still_pose=prev,
        verified_v7_face_fingerprint=fp,approved_pose_basis_sha256=approved_rest['model_hash'],pose_face_recipe=preset,
        camera_target_m=list(tgt),vertical_fov_m=fit,source_bounds_world=bounds,studio_paper_projected_tints_srgb=TINTS,
        ground_z_m=ground.location.z,width=w,height=h,samples=a.samples,use_denoise=a.denoise,
        physical_contact_rgba=a.matte,native_window_x=[x0,x1],
        frame_count_goal=1 if a.mode=='hero' else 360,frame_data={})
    if file.is_file():
        older=json.loads(file.read_text())
        key=lambda j:{k:v for k,v in j.items()if k!='frame_data'}
        if key(older)!=json.loads(json.dumps(key(record))):raise ValueError('Output is bound to another render configuration')
        record['frame_data']=older['frame_data']
    start=time.monotonic()
    for i in seq:
        actual=a.out/('suzu_hero_render.png' if a.mode=='hero' else f'f{i:03d}.png')
        term=str(i)
        if actual.is_file() and term in record['frame_data'] and digest(actual)==record['frame_data'][term]['sha256']:
            continue
        rec=place(s,camera,tgt,a.yaw if a.mode=='hero' else -float(i),a.pitch,vertices,w,h)
        if a.matte:
            bx0,_,bx1,_=rec['projected_model_box_px']
            if bx0<=x0+16 or bx1>=x1-16:
                raise RuntimeError('BBox would leave the actual optical window')
        tmp=actual.with_suffix('.pending.png');s.render.filepath=str(tmp.resolve())
        t=time.monotonic()
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise RuntimeError(actual)
        os.replace(tmp,actual)
        rec.update(filename=actual.name,sha256=digest(actual),render_s=round(time.monotonic()-t,3))
        record['frame_data'][term]=rec;dump(file,record)
        print(f'V7_OPTICAL_{a.mode.upper()} {i} {rec["render_s"]}s {actual.name}',flush=True)
    if src.stat().st_mtime_ns!=mt or digest(src)!=h0:raise RuntimeError('Production source mutated!')
    print('V7_TRACK_PROGRESS',len(record['frame_data']),len(seq),time.monotonic()-start,flush=True)
if __name__=='__main__':main()
