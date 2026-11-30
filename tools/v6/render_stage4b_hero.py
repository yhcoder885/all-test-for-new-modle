"""Optically render the signed Suzu V6 character in a natural portfolio stance."""
from __future__ import annotations
import argparse,hashlib,json,math,os,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix,Quaternion,Vector
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here/'dance'),str(here)]
from build_starlight_step import Skeleton,Pose,M,azi,hinge_alignment,set_wrist,two_joint
from render_hair import aim,configure,span_camera,studio,save_json
from physical_capture_qa import mesh
from mathutils.bvhtree import BVHTree

SIG='6bb618ce8372daab8ddc7e0b908ec8d9822569be8f5281173ed066dbeaef6ad0'
SIG_GLB='c487e99304f3b11984d174fd52b34f91342eed2b574c74e167e94b232ba8e603'
P=Vector
X=P((1,0,0));Y=P((0,1,0));Z=P((0,0,1))
FACE={'Fcl_MTH_Up':.40,'Fcl_MTH_Fun':.18,'Fcl_BRW_Fun':.15}
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))) # Z up to glTF Y up

def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def root_pad(sk,s,ball,yaw,tip):
    q=Quaternion(X,math.radians(tip));az=azi(yaw);rot=az@q
    verts,sole=sk.footverts[s]
    spots=[q@v for v in sole];z=min(v.z for v in spots)
    near=[(v,math.exp(-(v.z-z)/.0009)) for v in spots if v.z-z<.007]
    a=az@(sum((v*w for v,w in near),P())/sum(w for v,w in near))
    down=min((rot@v).z for v in verts)
    return M(rot,P((ball[0]-a.x,ball[1]-a.y,-down)))@sk.rest[f'J_Bip_{s}_Foot']

def finger_pose(sk,p,s):
    # Separate neutral open curves, not motion replay or flat spread fingers.
    ns=('Thumb','Index','Middle','Ring','Little')
    values=((18,24,16),(12,18,12),(20,28,17),(31,38,24),(40,44,28)) if s=='R' else (
            (13,19,15),(10,18,12),(18,25,16),(27,33,19),(31,37,22))
    sign=1 if s=='R'else -1
    for ni,n in enumerate(ns):
        for j in (1,2,3):
            a,b,c=[f'J_Bip_{s}_{n}{i}'for i in (1,2,3)]
            if j==1:k,t=a,b
            else:k,t=b,c
            nm=[a,b,c][j-1];axis=(sk.rest[t].translation-sk.rest[k].translation)
            ax=axis.cross(P((sign*.12,-.69,-.74))if n=='Thumb'else -Z).normalized()
            frame=p.world(nm).to_quaternion()@sk.rest[nm].to_quaternion().inverted()
            bend=values[ni][j-1]
            fan=(1,-2,-1,0,3)[ni]*sign if j==1 else 0.
            q=Quaternion(Z,math.radians(fan))@Quaternion(ax,math.radians(bend))
            p.turn(nm,frame@q@frame.inverted())

def pose_native(scene,rig,mode):
    scene.frame_set(1);bpy.context.view_layer.update()
    original={b.name:rig.matrix_world@b.matrix for b in rig.pose.bones}
    hair_old={b.name:b.matrix.copy()for b in rig.pose.bones}
    sk=Skeleton(rig);p=Pose(sk);face=azi(-2.0 if mode=='neat' else 6.2)
    root=P((.041,-.014,-.003)) if mode=='neat'else P((.020,-.006,.000))
    p.o['Root']=M(face,root)@sk.rest['Root']
    p.anat('J_Bip_C_Hips',(1.4, -4.0,3.1),face)
    p.anat('J_Bip_C_Spine',(-1.8, 3.6,-2.7),face)
    p.anat('J_Bip_C_Chest',(1.2, 2.9,-2.7),face)
    p.anat('J_Bip_C_UpperChest',(-.65,-2.0,2.2),face)
    # A softly turned body can still meet the photo camera, as in the
    # concept. Keep a small true three-quarter offset to read the ear jewels.
    p.anat('J_Bip_C_Neck',(1.0,-1.1,3.0),face)
    p.anat('J_Bip_C_Head',(.9,-2.7,3.1),face)
    positions={'R':((.103,.151),6.5,0.),'L':((-.083,.058),-9.2,-13.)} if mode=='neat' else {
           'R':((.099,.151),6.5,0.),'L':((-.093,.072),-9.2,-10.5)}
    feet={}
    for side,(spot,heading,tilt) in positions.items():
        up,kn,fo=[f'J_Bip_{side}_{n}'for n in ('UpperLeg','LowerLeg','Foot')]
        foot=root_pad(sk,side,spot,heading,tilt)
        goal=foot.translation
        q=azi(heading)
        solution,mid,err=two_joint(sk,p,up,kn,fo,goal,
            q@P(((-1 if side=='L'else 1)*.07,1.,-.02)),.004)
        if abs(err)>.001:raise ValueError(f'{side} leg geometry clamp {err}')
        hinge_alignment(sk,p,up,(mid-p.at(up)).normalized(),q@X,48.)
        p.aim(kn,fo,goal);hinge_alignment(sk,p,kn,(goal-mid).normalized(),q@X,64.)
        p.o[fo]=foot;feet[side]={'physical_ground_zero':True,'ball_xy_m':spot,'forward_heading':heading,'toe_pitch_deg':tilt}
    center=p.world('J_Bip_C_Hips');warp=center@sk.rest['J_Bip_C_Hips'].inverted()
    for n in sk.skirt:
        if '_end_'in n:continue
        p.o[n]=warp@sk.rest[n]
    for n in sk.skirt:
        if '_end_' not in n:continue
        t=p.world(n)
        rr=sk.rest[n].translation
        r=P((rr.x,rr.y+.002,0.)).normalized()
        # Mild fabric clearance without the dance's centrifugal billow.
        p.o[n]=M(t.to_quaternion(),t.translation+face@(r*.021))
    for s in 'LR':
        sg=1 if s=='R'else -1
        up,el,wr,sho=[f'J_Bip_{s}_{n}'for n in ('UpperArm','LowerArm','Hand','Shoulder')]
        p.anat(sho,(1.6,sg*1.4,-.5*sg),face)
        # The right hand is a touch higher and forward; both visible beneath
        # the softly puffed sleeves, never stiffly extended nor pressed into skirt.
        local={'L':(-.251,.018,.830),'R':(.241,.075,.919)}[s]
        if mode=='open':local=(local[0]+sg*.022,local[1]+.019,local[2]+.033)
        solved,mid,err=two_joint(sk,p,up,el,wr,root+face@P(local),face@P((sg*.72,-.78,-.22)),.014)
        hand_dir=face@P(((.28 if s=='L'else .15)*sg,.035 if s=='L'else -.063,-1.))
        palm=face@P((-(.65 if s=='L'else .78)*sg,.30 if s=='L'else .14,.26))
        set_wrist(sk,p,s,solved,hand_dir,palm,(solved-mid).normalized())
        finger_pose(sk,p,s)
    h0=hair_old['J_Bip_C_Head'];c0=hair_old['J_Bip_C_UpperChest']
    lead=p.world('J_Bip_C_Head')@h0.inverted();back=p.world('J_Bip_C_UpperChest')@c0.inverted()
    for n,(depth,chain) in sk.hair.items():
        if not(9<=chain<=14):continue
        w=(.91,.62,.28,.15,.086,.043,.02)[depth-1]
        q1=lead@hair_old[n];q2=back@hair_old[n]
        p.o[n]=M(q2.to_quaternion().slerp(q1.to_quaternion(),w),q2.translation.lerp(q1.translation,w))
    # Presentation pose is in-memory only. The packed signed asset, its own
    # active animation and identifiers are never overwritten.
    rig.animation_data.action=None
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    fk=scene.objects['Face'].data.shape_keys
    fk.animation_data.action=None
    for tr in fk.animation_data.nla_tracks:tr.mute=True
    for k in fk.key_blocks:k.value=FACE.get(k.name,0.)
    for x in rig.pose.bones:x.matrix_basis.identity()
    for n,m in p.bake().items():
        rig.pose.bones[n].rotation_mode='QUATERNION';rig.pose.bones[n].matrix_basis=m
    bpy.context.view_layer.update()
    rw=rig.matrix_world.copy()
    actual={x.name:rw@x.matrix for x in rig.pose.bones}
    gdelta={n:list((C@actual[n]@original[n].inverted()@C.inverted()).transposed()[i][j]
                    for i in range(4)for j in range(4))for n in actual}
    return {'held_face':FACE,'pose':mode,'base_approved_Blender_frame':1,'signed_GLTF_sha256':SIG_GLB,
            'bone_deltas_gltf_column_major':gdelta,'feet':feet,
            'native_hero_joint_xyz_m':{n:list(m.translation)for n,m in actual.items() if n.startswith('J_Bip_')},
            'native_skin_geometry_not_modified':True}

def stage(scene,w,h):
    # Very light lavender-grey seamless plate as in the original concept.
    # Color is a compositor background; all model edges, lens projection,
    # floor/foot shadow and materials still come from Cycles.
    scene.render.film_transparent=True
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.0007))
    b=bpy.context.object;b.name='Photographic ground catch';b.is_shadow_catcher=True
    m=bpy.data.materials.new('Hero matte floor catch');m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.51,.54,.65,1.)
    p.inputs['Roughness'].default_value=1.;p.inputs['Specular IOR Level'].default_value=.06;b.data.materials.append(m)
    scene.world=bpy.data.worlds.new('Hero neutral photographic sky');scene.world.use_nodes=True
    b=scene.world.node_tree.nodes.get('Background')
    b.inputs['Color'].default_value=(.73,.78,.90,1.);b.inputs['Strength'].default_value=.51
    y=(np.arange(h,dtype=np.float32)+.5)[:,None]/h
    x=(np.arange(w,dtype=np.float32)+.5)[None,:]/w
    halo=np.exp(-(((x-.48)/.57)**2+((y-.61)/.68)**2))
    v=.20*(1-y)+.72*halo
    base=np.array((.838,.864,.916),dtype=np.float32)
    high=np.array((.973,.969,.983),dtype=np.float32)
    rgb=base[None,None,:]+(high-base)[None,None,:]*v[:,:,None]
    rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    pix=np.ones((h,w,4),dtype=np.float32);pix[:,:,:3]=rgb
    matte=bpy.data.images.new('Hero cool paper gradient',w,h,alpha=True,float_buffer=True)
    matte.pixels.foreach_set(pix.ravel());matte.update()
    scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear()
    a=nt.nodes.new('CompositorNodeRLayers');bg=nt.nodes.new('CompositorNodeImage');bg.image=matte
    o=nt.nodes.new('CompositorNodeAlphaOver');q=nt.nodes.new('CompositorNodeComposite')
    nt.links.new(bg.outputs['Image'],o.inputs[1]);nt.links.new(a.outputs['Image'],o.inputs[2])
    nt.links.new(o.outputs['Image'],q.inputs[0]);scene.render.use_compositing=True

def geometry_witness(scene):
    d=bpy.context.evaluated_depsgraph_get()
    cat={'hair':[],'clothes':[],'shoe_L':[],'shoe_R':[]}
    for o in scene.objects:
        if not o.type=='MESH' or o.hide_render:continue
        n=o.name
        if n.startswith('V6 Gate2 Mary Jane '):
            cat['shoe_'+n.split('Mary Jane ')[1][0]].append(o)
        elif n.startswith(('V6 I','V6 II','V6 Crown','V6 Ink')):
            cat['hair'].append(o)
        elif any(a in n for a in ('slim continuous sleeve','fitted short academy jacket','closed shoulder gusset')):
            cat['clothes'].append(o)
    def bv(o):
        v,f=mesh(o,d);lo=[min(p[i]for p in v)for i in range(3)];hi=[max(p[i]for p in v)for i in range(3)]
        return lo,hi,BVHTree.FromPolygons(v,f,all_triangles=True)
    out={k:[(o.name,*bv(o))for o in q]for k,q in cat.items()}
    def closed(a,b):
        pair=[]
        for s,l,h,v in out[a]:
            for t,n,p,w in out[b]:
                if any(h[i]<n[i] or p[i]<l[i]for i in range(3)):continue
                bits=v.overlap(w)
                if bits:pair.append((s,t,len(bits)))
        return pair
    return {'shoe_sole_min_m':{s:min(q[1][2]for q in out['shoe_'+s])for s in 'LR'},
            'actual_hair_and_jacket_shell_intersections':closed('hair','clothes'),
            'actual_opposed_shoe_intersections':closed('shoe_L','shoe_R')}

def run(q):
    src=Path(bpy.data.filepath);assert sha(src)==SIG,'Wrong signed Gate4 source'
    sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE')
    cp=pose_native(sc,rig,q.pose)
    cp['source_blend_sha256']=SIG;cp['mesh_witness']=geometry_witness(sc);cp['native_view_pose_saved_into_asset']=False
    mp=q.output.parent
    mp.mkdir(parents=True,exist_ok=True)
    save_json(mp/'hero_static_pose.json',cp)
    if q.pose_only:return
    studio(sc);w,h=map(int,q.size.split('x'));assert w*4==h*3
    configure(sc,w,h,'CYCLES',q.samples);stage(sc,w,h)
    sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=q.threshold;sc.cycles.adaptive_min_samples=min(16,q.samples)
    sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=3
    c=bpy.data.cameras.new('Suzu final portrait physical camera');c.type='ORTHO';c.clip_end=25.
    o=bpy.data.objects.new(c.name,c);sc.collection.objects.link(o);sc.camera=o
    az=math.radians(q.azimuth);el=math.radians(q.elevation)
    tgt=P((.022,0,.820))
    o.location=tgt+6*P((-math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))
    aim(o,tgt);span_camera(c,sc,q.span)
    sc.render.filepath=str(q.output.with_suffix('.pending.png').resolve())
    if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise ValueError('Cycles failure')
    os.replace(sc.render.filepath,q.output)
    r={'render':'Blender Cycles model and physically cast contact shadow; no figure composite',
       'size_px':[w,h],'raw_sha256':sha(q.output),'samples_limit':q.samples,
       'adaptive_noise_threshold':q.threshold,'known_hero_render_pose_sha256':sha(mp/'hero_static_pose.json'),
       'input_blend_sha256':SIG,'camera_azimuth_deg':q.azimuth,'camera_elevation_deg':q.elevation,
       'fixed_orthographic_height_m':q.span,'camera_target_m':list(tgt)}
    save_json(mp/'hero_capture.json',r)
    assert sha(src)==SIG
    print('HERO_OPTICAL_READY',q.output,r['raw_sha256'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--size',default='1800x2400');p.add_argument('--samples',type=int,default=96)
    p.add_argument('--threshold',type=float,default=.011);p.add_argument('--azimuth',type=float,default=16.0)
    p.add_argument('--elevation',type=float,default=2.5);p.add_argument('--span',type=float,default=1.800)
    p.add_argument('--pose',choices=['neat','open'],default='neat');p.add_argument('--pose-only',action='store_true')
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
