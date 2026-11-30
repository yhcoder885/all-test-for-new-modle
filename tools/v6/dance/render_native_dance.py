"""A real Blender render of requested dance frames; never resaves the model."""
from __future__ import annotations
import argparse,hashlib,os,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_hair import aim,configure,save_json,span_camera,studio

VIEWS={'front':(0,1,0),'left_3q':(-2**-.5,2**-.5,0),'left':(-1,0,0),'back':(0,-1,0)}

def ids(text):
    o=[]
    for s in text.split(','):
        if ':' not in s:o.append(int(s))
        else:
            r=s.split(':');a,b=map(int,r[:2]);step=int(r[2]) if len(r)>2 else 1
            o.extend(range(a,b+1,step))
    if len(set(o))!=len(o) or not o or not all(1<=i<=450 for i in o):raise ValueError(text)
    return o

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def backdrop(scene,w,h):
    # Reception/visibility stage only, no alteration of rig, materials or actions.
    m=bpy.data.materials.new('Review stage | pearl lavender');m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.29,.34,.49,1.);p.inputs['Roughness'].default_value=.96
    p.inputs['Specular IOR Level'].default_value=.14
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.00085))
    plane=bpy.context.object;plane.name='Review stage floor at −0.85mm';plane.data.materials.append(m)
    plane.is_shadow_catcher=True
    if scene.world:
        scene.world=bpy.data.worlds.new('Review soft background')
    scene.world.use_nodes=True
    b=scene.world.node_tree.nodes.get('Background')
    b.inputs['Color'].default_value=(.66,.68,.78,1.)
    b.inputs['Strength'].default_value=.43
    # Physical rendered shadow catcher over a fixed satin-blue graphic.
    # Direct floor specular and a horizontal horizon cannot appear.
    y=(np.arange(h,dtype=np.float32)+.5)[:,None]/h
    x=(np.arange(w,dtype=np.float32)+.5)[None,:]/w
    bright=.55*np.exp(-(((x-.48)/.53)**2+((y-.35)/.52)**2))+.45*(1-y**.77)
    cold=np.array((.360,.431,.593),dtype=np.float32);pale=np.array((.774,.803,.886),dtype=np.float32)
    rgb=cold[None,None,:]+(pale-cold)[None,None,:]*bright[:,:,None]
    lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    pixels=np.ones((h,w,4),dtype=np.float32);pixels[:,:,:3]=lin
    image=bpy.data.images.new('Seamless starlit academy studio',w,h,alpha=True,float_buffer=True)
    image.pixels.foreach_set(pixels.ravel());image.update()
    scene.use_nodes=True;tree=scene.node_tree;tree.nodes.clear()
    render=tree.nodes.new('CompositorNodeRLayers');canvas=tree.nodes.new('CompositorNodeImage');canvas.image=image
    blend=tree.nodes.new('CompositorNodeAlphaOver');out=tree.nodes.new('CompositorNodeComposite')
    tree.links.new(canvas.outputs['Image'],blend.inputs[1]);tree.links.new(render.outputs['Image'],blend.inputs[2]);tree.links.new(blend.outputs[0],out.inputs[0])
    scene.render.use_compositing=True

def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',required=True,type=Path);ap.add_argument('--views',default='front')
    ap.add_argument('--frames',default='1:450');ap.add_argument('--size',default='960x540')
    ap.add_argument('--samples',type=int,default=8);ap.add_argument('--stage',action='store_true')
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    from choreography import NAME  # same module folder
    f=Path(bpy.data.filepath);h=sha(f)
    s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE')
    if rig.animation_data.action.name!=NAME or (s.frame_start,s.frame_end,s.render.fps)!=(1,450,30):
        raise ValueError('Not the exact 15s Starlight Step timeline')
    w,y=map(int,a.size.split('x')); studio(s)
    configure(s,w,y,'CYCLES',a.samples)
    if a.stage:backdrop(s,w,y)
    s.cycles.use_denoising=False
    s.render.use_persistent_data=True
    cam=bpy.data.cameras.new('Starlight Step forensic fixed camera');cam.type='ORTHO';cam.lens=50;cam.clip_end=40
    obj=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(obj);s.camera=obj
    vspan,hspan=span_camera(cam,s,1.975)
    target=Vector((.015,0,.834));fr=ids(a.frames);views=a.views.split(',')
    a.out.mkdir(parents=True,exist_ok=True)
    manifest=a.out/'render_manifest.json'
    stat={'input_blend_sha256':h,'label':NAME,'samples':a.samples,
       'canvas_wh':[w,y],'whole_fixed_3D_field_m':[hspan,vspan],'root_camera_center_xyz_m':list(target),
       'native_fps':30,'capture_angles':{},'pool_frames':fr,'frame_hashes':{},
       'camera_framing_is_constant_times_and_views':True,
       'continuous_graphic_stage_and_physical_shadow_catcher':a.stage,
       'mesh_plane_floor_z_m':(-.00085 if a.stage else None)}
    for label in views:
        d=Vector(VIEWS[label]);obj.location=target+5*d+Vector((0,0,.105 if a.stage else 0.))
        aim(obj,target);bpy.context.view_layer.update()
        where=a.out/label;where.mkdir(exist_ok=True)
        stat['capture_angles'][label]=list(map(list,obj.matrix_world))
        stat['frame_hashes'][label]={}
        for n in fr:
            fp=where/f'{n-1:04d}.png';temp=fp.with_suffix('.pending.png')
            s.frame_set(n);s.render.filepath=str(temp.resolve())
            r=bpy.ops.render.render(write_still=True)
            if r!={'FINISHED'}:raise RuntimeError(r)
            os.replace(temp,fp)
            stat['frame_hashes'][label][str(n)]=sha(fp)
            save_json(manifest,stat)
            print('DANCE_CAPTURE',label,n,flush=True)
    assert sha(f)==h
if __name__=='__main__':run()
