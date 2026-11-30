"""Paint-free hero photography from the locked Phase C rig. This script never saves the input .blend."""
from __future__ import annotations
import argparse,sys,math,json
from pathlib import Path
from mathutils import Matrix, Quaternion, Vector
import bpy

P='J_Bip_'
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
D2R=math.pi/180

def qxyz(x=0.,y=0.,z=0.):
    return Quaternion(Z,D2R*z)@Quaternion(Y,D2R*y)@Quaternion(X,D2R*x)

def mat_at(q,p):
    m=q.normalized().to_matrix().to_4x4();m.translation=p;return m

def projected(v,a):
    return v-a*v.dot(a)

def solve(a,c,l0,l1,pole):
    d=c-a;ell=d.length;e=d.normalized()
    d=max(abs(l0-l1)+.0002,min(l0+l1-.001,ell))
    n=projected(pole,e)
    if n.length<1.e-6:n=projected(V((0,-1,0)),e)
    u=(d*d+l0*l0-l1*l1)/(2*d)
    h=math.sqrt(max(0.,l0*l0-u*u))
    return a+e*u+n.normalized()*h,a+e*d

def assign(pb,q,at=None):
    pb.matrix=mat_at(q,at if at is not None else pb.head)

def turn_world(pb,x=0.,y=0.,z=0.):
    set_at=pb.head.copy()
    assign(pb,qxyz(x,y,z)@pb.matrix.to_quaternion(),set_at)
    bpy.context.view_layer.update()

def chain(p,side,legs):
    suffix=('UpperLeg','LowerLeg','Foot','ToeBase') if legs else ('UpperArm','LowerArm','Hand')
    return [p[P+side+'_'+n] for n in suffix]

def sample_chain(p,side,legs):
    b=chain(p,side,legs)
    return [o.matrix.copy() for o in b]

def solve_chain(b,source,target,pole,tip=None):
    q0=[Q.to_quaternion() for Q in source]
    old0,old1,old2=[Q.translation.copy() for Q in source[:3]]
    dist0=(old1-old0).length;dist1=(old2-old1).length
    a=b[0].head.copy()
    m,c=solve(a,target,dist0,dist1,pole)
    q=q0[0];r=(old1-old0).normalized().rotation_difference((m-a).normalized())
    assign(b[0],r@q,a);bpy.context.view_layer.update()
    lhead=b[1].head.copy()
    r=(old2-old1).normalized().rotation_difference((c-lhead).normalized())
    assign(b[1],r@q0[1],lhead);bpy.context.view_layer.update()
    w=b[2].head.copy()
    if tip is None:assign(b[2],r@q0[2],w)
    else:assign(b[2],tip@q0[2],w)
    bpy.context.view_layer.update()
    if len(b)>3 and tip:
        assign(b[3],tip@q0[3],b[3].head)
        bpy.context.view_layer.update()
    return (w-target).length

def turn_into_palm(p,s,desired):
    hand=p[P+s+'_Hand']; elbow=p[P+s+'_LowerArm']
    wi=hand.head.copy();arm=(wi-elbow.head).normalized()
    I=p[P+s+'_Index1'].head-wi; L=p[P+s+'_Little1'].head-wi
    n=projected(I.cross(L),arm).normalized()
    f=projected(desired,arm).normalized()
    if n.dot(f)<0:n=-n
    d=math.atan2(arm.dot(n.cross(f)),n.dot(f))
    d=max(-.58,min(.58,d))*.73
    assign(hand,Quaternion(arm,d)@hand.matrix.to_quaternion(),wi)
    bpy.context.view_layer.update()
    # Each phalanx bends toward the palm plane on its own measured joint.
    # Four degrees looks relaxed at poster scale without changing the hand shape.
    toward=Quaternion(arm,d)@n
    if s=='L':toward=-toward
    for j,stem in enumerate(('Index','Middle','Ring','Little')):
        for k in (1,2):
            b=p[P+s+'_'+stem+str(k)]
            tail=p[P+s+'_'+stem+str(k+1)].head
            dr=(tail-b.head).normalized();ax=dr.cross(toward)
            if ax.length<1.e-5:continue
            amount=(1.5+1.15*j if k==1 else 3.2+1.12*j)
            assign(b,Quaternion(ax.normalized(),D2R*amount)@b.matrix.to_quaternion(),b.head.copy())
            bpy.context.view_layer.update()

def rgb(h):
    def lin(a):return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
    return tuple(lin(int(h[i:i+2],16)/255.) for i in (0,2,4))+(1.,)

def studio(sc):
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0
    r=sc.render;r.engine='CYCLES';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.film_transparent=False;r.resolution_percentage=100
    sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.transparent_max_bounces=56
    sc.cycles.adaptive_threshold=.021
    for ob in sc.objects:
        if ob.type=='LIGHT':ob.hide_render=True
    w=sc.world or bpy.data.worlds.new('Pearl studio world');sc.world=w;w.use_nodes=True
    wb=w.node_tree.nodes.get('Background')
    wb.inputs['Color'].default_value=(.55,.62,.74,1.)
    wb.inputs['Strength'].default_value=.485
    def lamp(name,xyz,watts,size,color,look=(0,0,.90),shape='DISK',size_y=None):
        d=bpy.data.lights.new(name,'AREA');d.energy=watts;d.shape=shape;d.size=size;d.color=color
        if size_y and shape=='RECTANGLE':d.size_y=size_y
        o=bpy.data.objects.new(name,d);sc.collection.objects.link(o)
        o.location=(xyz[0],-xyz[1],xyz[2]);o.rotation_euler=(V(look)-o.location).to_track_quat('-Z','Y').to_euler()
    lamp('Porcelain key · large rectangular softbox',(-1.4,-2.8,3.10),118,2.05,(1.,.962,.925),shape='RECTANGLE',size_y=2.55)
    lamp('Cream eye light',(1.35,-2.5,1.86),65,1.45,(.93,.961,1.0))
    lamp('Silver-lavender strip',(1.35,1.22,2.42),101,1.02,(.90,.94,1.),shape='RECTANGLE',size_y=2.60)
    lamp('Quiet warm bounce',(-.42,.88,2.7),49,2.0,(1.,.97,.94))
    d=V((-.38,-.72,.58)).normalized()
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for node in m.node_tree.nodes:
            if 'key direction' in (node.name+' '+node.label).lower() and getattr(node,'operation','')=='DOT_PRODUCT':
                node.inputs[1].default_value=d
    plane=bpy.data.meshes.new('Seamless studio floor')
    plane.from_pydata([(-120,-120,-.0340),(120,-120,-.0340),(120,120,-.0340),(-120,120,-.0340)],[],[(0,1,2,3)])
    plane.update();floor=bpy.data.objects.new('Pearl seamless with real contact shadows',plane);sc.collection.objects.link(floor)
    mat=bpy.data.materials.new('Pearl-to-ice clean paper');mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links.new;n.clear()
    tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l(tex.outputs['Window'],sep.inputs[0])
    paper=n.new('ShaderNodeMixRGB');paper.inputs[1].default_value=rgb('E9EDF5');paper.inputs[2].default_value=rgb('F1F2F6');l(sep.outputs['Y'],paper.inputs[0])
    glow=n.new('ShaderNodeEmission');glow.inputs['Strength'].default_value=1.;l(paper.outputs[0],glow.inputs['Color'])
    diff=n.new('ShaderNodeBsdfDiffuse');diff.inputs['Color'].default_value=rgb('B5BBD1');diff.inputs['Roughness'].default_value=.69
    pos=n.new('ShaderNodeNewGeometry')
    delta=n.new('ShaderNodeVectorMath');delta.operation='SUBTRACT';l(pos.outputs['Position'],delta.inputs[0]);delta.inputs[1].default_value=(.015,.04,-.001)
    shaped=n.new('ShaderNodeVectorMath');shaped.operation='MULTIPLY';l(delta.outputs['Vector'],shaped.inputs[0]);shaped.inputs[1].default_value=(3.26,3.58,0.)
    dl=n.new('ShaderNodeVectorMath');dl.operation='LENGTH';l(shaped.outputs['Vector'],dl.inputs[0])
    shadow=n.new('ShaderNodeMapRange');shadow.clamp=True;shadow.interpolation_type='SMOOTHERSTEP'
    shadow.inputs['From Min'].default_value=.49;shadow.inputs['From Max'].default_value=1.42
    shadow.inputs['To Min'].default_value=.68;shadow.inputs['To Max'].default_value=0.;l(dl.outputs['Value'],shadow.inputs['Value'])
    oval=n.new('ShaderNodeEmission');oval.inputs['Color'].default_value=rgb('BDC3D8')
    cast=n.new('ShaderNodeMixShader');cast.inputs[0].default_value=.23;l(oval.outputs[0],cast.inputs[1]);l(diff.outputs[0],cast.inputs[2])
    mix=n.new('ShaderNodeMixShader');l(shadow.outputs['Result'],mix.inputs[0]);l(glow.outputs[0],mix.inputs[1]);l(cast.outputs[0],mix.inputs[2])
    eye=n.new('ShaderNodeLightPath');seam=n.new('ShaderNodeMixShader');l(eye.outputs['Is Camera Ray'],seam.inputs[0])
    l(diff.outputs[0],seam.inputs[1]);l(mix.outputs[0],seam.inputs[2])
    mo=n.new('ShaderNodeOutputMaterial');l(seam.outputs[0],mo.inputs['Surface'])
    floor.data.materials.append(mat)
    return floor

def camera(sc,az,elev,target,scale):
    if sc.camera and sc.camera.name=='Suzu hero · editorial lens':
        o=sc.camera;d=o.data
    else:
        d=bpy.data.cameras.new('Suzu hero · editorial lens');o=bpy.data.objects.new(d.name,d);sc.collection.objects.link(o);sc.camera=o
    d.type='ORTHO';d.ortho_scale=scale;d.clip_start=.02;d.clip_end=320
    az,elev=[a*D2R for a in (az,elev)];t=V(target)
    dir=V((-math.sin(az)*math.cos(elev),math.cos(az)*math.cos(elev),math.sin(elev)))
    o.location=t+dir*4.05;o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
    return o

