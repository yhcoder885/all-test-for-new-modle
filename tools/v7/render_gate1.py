"""True Blender camera optics for whole-face / body and anatomy-matched render. No asset mutation."""
from pathlib import Path
from hashlib import sha256
import argparse,json,os,sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from expressions import PRESETS

# Crown and chin are locked geometry from the original Gate2 actor.
Z_CROWN=1.628064; Z_CHIN=1.348797; PPM=250/(Z_CROWN-Z_CHIN)
C_Z=Z_CROWN-130/PPM
FRONT=(0,1,0);LEFT3=(-2**-.5,2**-.5,0);RIGHT3=(2**-.5,2**-.5,0)
PORTRAIT=(420,450,450/PPM,(0,0,C_Z),FRONT)
HALF=(512,680,.826,(0,0,1.298),FRONT)
FULL=(560,808,1.83,(0,0,.850),FRONT)
L_MACRO=(512,512,512/(4*PPM),(-.043,0,1.444),FRONT)
R_MACRO=(512,512,512/(4*PPM),(.043,0,1.444),FRONT)
VIEWS={'natural_face':('natural',PORTRAIT),'neutral_face':('neutral',PORTRAIT),
       'natural_half':('natural',HALF),'natural_full':('natural',FULL),
       'eye_anatomical_L':('natural',L_MACRO),'eye_anatomical_R':('natural',R_MACRO),
       **{k+'_face':(k,PORTRAIT) for k in ('open','healing','surprise','wink','closed')},
       **{k+'_left3':(k,PORTRAIT[:4]+(LEFT3,))for k in ('healing','wink','closed')},
       'wink_macro_L':('wink',L_MACRO),'closed_macro_L':('closed',L_MACRO),
       'closed_macro_R':('closed',R_MACRO)}

def expression(face,which):
    ks=face.data.shape_keys
    if ks.animation_data:
        ks.animation_data.use_nla=False
        ks.animation_data.action=None
    weights=PRESETS[which]
    for k in ks.key_blocks:
        if k!=ks.reference_key:k.value=weights.get(k.name,0.)
    bpy.context.view_layer.update()
    really={k.name:k.value for k in ks.key_blocks if k!=ks.reference_key and abs(k.value)>1e-8}
    if set(really)!=set(weights) or any(abs(really[k]-weights[k])>1e-6 for k in weights):
        raise ValueError((which,really,weights))
    return weights

def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(s):
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
    for i,(x,y,z,power,diameter) in enumerate(((-3.,4.,5.,425.,5.),(3.,3.2,3.6,245.,4.5),
             (2.2,-4.,4.7,435.,5.),(-3.,-3.3,3.5,245.,4.5))):
        d=bpy.data.lights.new(f'Gate1 fixed box {i}','AREA')
        d.energy=power;d.shape='DISK';d.size=diameter
        o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(x,y,z);aim(o,(0,0,1.12))

def configure(s,w,h,num):
    r=s.render;r.engine='CYCLES';r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.0;r.film_transparent=True;r.use_border=False;r.use_crop_to_border=False
    r.use_compositing=False;r.use_sequencer=False;r.use_file_extension=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='8'
    r.image_settings.compression=29;r.dither_intensity=0.0
    if hasattr(r,'use_motion_blur'):r.use_motion_blur=False
    v=s.view_settings;v.view_transform='Standard';v.look='None';v.exposure=0.;v.gamma=1.
    s.cycles.samples=num;s.cycles.use_denoising=False

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--views',default='natural_face,natural_half,natural_full,eye_anatomical_L,eye_anatomical_R')
    p.add_argument('--samples',type=int,default=36)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    cases=a.views.split(',')
    if len(set(cases))!=len(cases) or any(k not in VIEWS for k in cases):p.error(str(cases))
    a.out.mkdir(parents=True,exist_ok=True)
    source=Path(bpy.data.filepath)
    pre=sha256(source.read_bytes()).hexdigest()
    s=bpy.context.scene;s.frame_set(1);light(s)
    d=bpy.data.cameras.new('V7 fixed true perspective-distance optic');d.type='ORTHO';d.clip_start=.01;d.clip_end=20.
    c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);s.camera=c
    face=bpy.data.objects['Face'];reports={}
    for k in cases:
        name,(w,h,span,xyz,ang)=VIEWS[k]
        weights=expression(face,name)
        configure(s,w,h,a.samples)
        d.ortho_scale=span*max(1.,w/h)
        planes=d.view_frame(scene=s)
        vm=max(v.y for v in planes)-min(v.y for v in planes)
        if abs(vm-span)>2e-6:raise ValueError((k,vm,span))
        center=Vector(xyz);c.location=center+5*Vector(ang);aim(c,center)
        final=a.out/(k+'.png');tmp=a.out/(k+'.pending.png')
        s.render.filepath=str(tmp.resolve())
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise RuntimeError(k)
        os.replace(tmp,final)
        reports[k]={'path':final.name,'sha256':sha256(final.read_bytes()).hexdigest(),'optical_px':[w,h],
                    'vertical_world_span_m':vm,'center_m':xyz,'look_from':ang,'expression':weights}
        log=a.out/('render_'+cases[0]+'.json')
        data={'source_blend':source.name,'sha256':pre,'samples':a.samples,'frame':1,'engine':'CYCLES, Standard view',
              'same fixed softboxes across views and revisions':True,'captures':reports}
        log.write_text(json.dumps(data,indent=2)+'\n')
        print('TRUE VIEW READY',final,reports[k]['sha256'],flush=True)
    if sha256(source.read_bytes()).hexdigest()!=pre:raise RuntimeError('Render changed source bytes')

if __name__=='__main__':main()
