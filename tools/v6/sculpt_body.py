"""Gate 2: keyed 3D tailoring, on exactly the locked Gate-1 asset.

+Y is front, -X is anatomical left. Units are metres in the original
T-pose skin space; the original armature and performances are read only.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, struct, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_hair import actions_hash, channels, geom_hash, read_glb, rig_hash

GATE1_BLEND='2187c1f32fadea9655a6faeebbac3d0a52d97560b727c4f5ef0f2a7c936f456d'
GATE1_GLB='9602ca2507ee2811d6393d22ed03c19e1d2323da606f6df9a6bd959eb704c05a'
ARTIFACT='suzu_v6_gate2'
V=Vector
TORSO=('Step 2A fitted short academy jacket','Step 2A antique gilt front seam',
       'Step 2A fitted gilt jacket hem','Step 2A inward tucked Oxford blouse',
       'Step 2A brass Oxford shank button','Step 2A folded high lapel',
       'Step 2A gilt lapel piping','Step 2A continuous tailored waist facing',
       'Step 2A internal high waist belt','Step 2A solid gilt astronomical brooch orbit')
DRAPE=('Step 2A crisp sixteen knife pleats','Step 2A split-gold skirt rail',
       'Step 2A softly scalloped ivory underskirt')
ARM=('Step 2A slim continuous sleeve','Step 2A tapered double-gilt cuff','V5 closed shoulder gusset')
LEG=('Step 2A second skin over-knee','Step 2A narrow gold stocking band','Step 2A hugged right garter belt',
     'Step 2A front garter connects','Step 2A fitted right gilt five-ray star',
     'Step 2A exposed neck, hands and legs warm hull','Body')
ORNAMENT=('V5 faceted sapphire','V5 twin polished clip','V5 relief-beveled gilt crescent')
SHOE=('Step 2A small patent leather Mary Jane','Step 2A rounded instep clasp','Step 2A fine brass shoe clasp',
      'V5 charcoal ankle-sock seam')

def clip(x):return max(0.,min(1.,x))
def ease(x):x=clip(x);return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t

def curve(knots,z):
    """Shape-preserving cubic profile; unlike in-plane scaling, varies by height."""
    if z<=knots[0][0]:return knots[0][1]
    if z>=knots[-1][0]:return knots[-1][1]
    x,y=zip(*knots);h=[q-p for p,q in zip(x,x[1:])]
    d=[(q-p)/k for p,q,k in zip(y,y[1:],h)]
    slopes=[d[0]]
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]<=0:slopes.append(0.);continue
        w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1]
        slopes.append((w1+w2)/(w1/d[i-1]+w2/d[i]))
    slopes.append(d[-1])
    i=next(i for i in range(len(x)-1) if x[i]<=z<x[i+1]);t=(z-x[i])/h[i]
    return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*slopes[i]+(-2*t**3+3*t*t)*y[i+1]+(t**3-t*t)*h[i]*slopes[i+1]

def eval_profile(rows,z):
    return tuple(curve(tuple((row[0],row[i]) for row in rows),z) for i in range(1,len(rows[0])))

# sx, sy front, sy back, posterior centre lead (mm). A common map covers
# actual jacket/quilt, lapel, seam, shirt, buttons, brooch and waist inset.
# The front chest is eased in 3D, with a different curve on the low back.
TORSO_PROFILE=(
  (.945,1.,1.,1.,0),(.965,.88,.95,.95,0),(.987,.80,.901,.898,-.4),
  (1.015,.790,.898,.805,5.0),(1.045,.799,.889,.803,6.7),
  (1.08,.856,.896,.837,5.6),(1.115,.936,.940,.899,2.1),
  (1.153,.978,1.022,.990,-1.0),(1.180,.995,1.113,1.054,-1.55),
  (1.215,1.,1.229,1.069,-1.05),(1.240,1.0,1.180,1.038,-.4),
  (1.272,1.0,1.034,1.012,0.),(1.305,1.,1.000,1.000,0.),(1.321,1.,1.,1.,0),
)
SKIRT_PROFILE=(
 (.676,1.006,.988),(.706,1.010,.986),(.732,1.023,.994),
 (.782,1.043,1.008),(.825,1.042,.991),(.862,1.022,.954),
 (.905,.988,.927),(.929,.949,.930),(.962,.883,.982),
 (.980,.853,1.030),(.993,.853,1.065),(1.012,.853,1.065),
)

def torso(p):
    sx,front,back,d=eval_profile(TORSO_PROFILE,p.z)
    y0=-.006
    sy=mix(back,front,ease(((p.y-y0)+.030)/.060))
    return V((p.x*sx,y0+(p.y-y0)*sy+d*.001,p.z))

def jacket_lift(p):
    q=torso(p)
    back=1-ease((p.y+.043)/.080)
    q.z+=.0227*ease((1.119-p.z)/.116)*(.12+.88*back)
    return q

def behind_facing(p):
    q=torso(p)
    back=ease((-.038-p.y)/.046)
    # The two overlapping basted seam surfaces separately share the local
    # relief over the actual posterior stitch rather than a blunt step.
    q.y+=back*curve(((.970,0),(.983,-.0022),(.993,-.0047),(1.004,-.0022),
                    (1.016,0),(1.025,.00145),(1.038,0)),p.z)
    return q

def drape(p):
    sx,sy=eval_profile(SKIRT_PROFILE,p.z)
    # Preserve the pleat offsets and copper rails as one tailored surface.
    # Only the topmost tucked posterior row is eased into the facing.
    y0=-.008
    rear_join=.0066*ease((p.z-.972)/.021)*ease((-.052-p.y)/.039)
    return V((p.x*sx,y0+(p.y-y0)*sy+.0066*ease((.92-p.z)/.19)+rear_join,p.z))

def leg(p):
    if not (.017<p.z<.725 and .018<abs(p.x)<.165):return p
    sign=1 if p.x>0 else -1
    sx,sy,cy=eval_profile((
        (.017,.65,.73,-.028),(.048,.68,.75,-.029),(.059,.70,.78,-.030),
        (.069,.818,.837,-.031),(.083,.943,.889,-.031),
        (.112,.963,.941,-.031),(.183,.976,.988,-.033),(.265,1.000,1.005,-.033),
        (.358,1.004,1.017,-.032),(.432,.990,1.003,-.024),(.486,.980,.968,-.017),
        (.532,.989,.980,-.010),(.585,1.005,1.005,-.004),(.652,1.012,1.029,-.003),
        (.699,1.,1.,-.004),(.725,1.,1.,-.004)
    ),p.z)
    c=sign*.078
    q=V((c+(p.x-c)*sx,cy+(p.y-cy)*sy,p.z))
    # A hidden, local seat underneath the calf and inside the rear counter.
    # The independent side rays isolate only 55.4--61.7 mm Z. Keep the exact
    # grown side silhouette above the shoe and the original sole clearance.
    skirted=ease((q.y+.055)/.009)*ease((-.015-q.y)/.010)
    opening=ease((p.z-.046)/.008)*ease((.071-p.z)/.008)
    dx=q.x-c
    q.x=c+math.copysign(max(0.,abs(dx)-.0032*skirted*opening),dx)
    return q

def change(o,fn):
    m=o.matrix_world;im=m.inverted()
    for k in o.data.vertices:
        q=m@k.co;re=fn(q)
        if re!=q:k.co=im@re
    o.data.update()

def sleeves(scene):
    info={}
    for lr in ('L','R'):
        name='Step 2A slim continuous sleeve '+lr
        o=scene.objects[name]; n=60
        assert len(o.data.vertices)==720, name
        # Native rest is a horizontal arm. Rings are true circumference slices
        # about that arm, not camera Y scaling after the shoulder is posed.
        centers=[]
        raw=[o.matrix_world@v.co for v in o.data.vertices]
        f=(1.,1.,1.004,1.004,1.002,1.0,1.013,1.056,1.117,1.231,1.248,1.)
        m=o.matrix_world.inverted()
        for k,h in enumerate(f):
            strip=raw[k*n:(k+1)*n]; center=sum(strip,V())/n;centers.append(center)
            for j,p in enumerate(strip):o.data.vertices[k*n+j].co=m@(center+(p-center)*h)
        o.data.update()
        hull=scene.objects.get(name+' / navy hull')
        if hull:
            assert len(hull.data.vertices)==len(raw)
            inv=hull.matrix_world.inverted()
            for i,v in enumerate(hull.data.vertices):
                p=hull.matrix_world@v.co;c=centers[i//n]
                v.co=inv@(c+(p-c)*f[i//n])
            hull.data.update()
        arm_stations=tuple(sorted((abs(c.x),f[i],c.y,c.z) for i,c in enumerate(centers)))
        cuffs=[q for q in scene.objects if q.name.startswith('Step 2A tapered double-gilt cuff '+lr)]
        for cuff in cuffs:
            def follow(p):
                k,cy,cz=eval_profile(arm_stations,abs(p.x))
                return V((p.x,cy+(p.y-cy)*k,cz+(p.z-cz)*k))
            change(cuff,follow)
        info[lr]={'mesh':name,'row_vertex_count':n,'radius_factor_per_station':f,
          'station_centres_in_rest_m':[list(c) for c in centers],
          'max_radial_increase_percent':24.8,'existing_gold_cuff_meshes':[x.name for x in cuffs]}

    # The detachable shadow gusset was a single over-dark material. Blend
    # its actual curved facing with the neighboring sleeve color, staying
    # within the original two navy grades, and feather the nearby fabric.
    mats=bpy.data.materials
    navy=mats.get('Step 2A front pass blue')
    for lr in ('L','R'):
        o=scene.objects.get('V5 closed shoulder gusset '+lr)
        if o and navy:
            o.data.materials[0]=navy
            for p in o.data.polygons:p.use_smooth=True
    return info

def jewelry(scene):
    # Shift the real blue gem and the two seated clips as one by 2mm forward
    # and 2mm laterally out; no edits to their materials, face or hair.
    for o in scene.objects:
        if o.type=='MESH' and o.name.startswith(ORNAMENT[:2]):
            change(o,lambda p:p+V((-.002,.002,0.)))
    o=next(o for o in scene.objects if o.name.startswith(ORNAMENT[2]))
    center=V(o.get('center_world_m',(-.1415,-.0448,1.5791)))
    m=Matrix.Rotation(math.radians(-9),3,'Z')
    # Widen the frontal projection; still predominantly faces anatomical left.
    change(o,lambda p:center+m@(p-center))
    o['gate2_visibility_only_z_yaw_delta_deg']=-9.
    return {'sapphire_translation_m':[-.002,.002,0.],'crescent_rotation_about_own_world_z_deg':-9.}

def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def object_lock(o):
    return geom_hash(o),tuple(x for row in o.matrix_world for x in row)

def srgb8(c):
    return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in c)+(1.,)

def patent_material(name,roughness):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=roughness
    p.inputs['Specular IOR Level'].default_value=.34
    c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name='SuzuShoeColor'
    e=nt.nodes.new('ShaderNodeEmission');e.inputs['Strength'].default_value=1.
    l=nt.nodes.new('ShaderNodeLightPath');x=nt.nodes.new('ShaderNodeMixShader')
    for src,dst in ((c.outputs['Color'],p.inputs['Base Color']),(c.outputs['Color'],e.inputs['Color']),
        (l.outputs['Is Camera Ray'],x.inputs[0]),(p.outputs[0],x.inputs[1]),(e.outputs[0],x.inputs[2]),
        (x.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])):
        nt.links.new(src,dst)
    return m

def shoe_mesh(col,rig,lr,name,vertices,faces,mat,colors=None,bevel=0.):
    mesh=bpy.data.meshes.new(name+' mesh')
    mesh.from_pydata(vertices,[],faces)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    assert not any(not e.is_manifold for e in bm.edges),name
    bm.to_mesh(mesh);bm.free();mesh.update()
    o=bpy.data.objects.new(name,mesh);col.objects.link(o);mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
    if colors:
        a=mesh.color_attributes.new(name='SuzuShoeColor',type='FLOAT_COLOR',domain='POINT')
        for d,c in zip(a.data,colors):d.color=srgb8(c)
        mesh.color_attributes.active_color=a
    g=o.vertex_groups.new(name='J_Bip_'+lr+'_Foot');g.add(list(range(len(vertices))),1.0,'REPLACE')
    if bevel:
        v=o.modifiers.new('Machined dress hardware edge','BEVEL');v.width=bevel;v.segments=3
    mod=o.modifiers.new('Original foot binding','ARMATURE');mod.object=rig
    return o

def ring_faces(rows,n,close=False,cap=False):
    fs=[]
    for i in range(rows if close else rows-1):
        j=(i+1)%rows
        fs.extend((i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k) for k in range(n))
    if cap:
        fs.append(tuple(reversed(range(n))));fs.append(tuple((rows-1)*n+k for k in range(n)))
    return fs

def last(a,s):
    c=math.cos(a);s0=math.sin(a)
    y=.041+.114*c
    toe=ease((y-.105)/.050)
    w=curve(((-.075,.031),(-.046,.033),(-.018,.033),(.015,.036),(.052,.043),
             (.083,.045),(.105,.046),(.132,.042),(.157,.032)),y)+.0021*toe
    y+=.00245*toe
    cx=s*(.077+.004*ease((y-.015)/.10))
    return cx+w*s0,y

def sole_under(y):
    return curve(((-.076,-.011),(-.051,-.014),(-.027,-.014),(-.014,-.010),(.011,-.004),
                  (.034,-.009),(.052,-.017),(.077,-.027),(.102,-.031),(.132,-.031),
                  (.149,-.030),(.156,-.028)),y)

def sole_top(y):return sole_under(y)+(.0075 if y<.045 else .007)

def shoes(scene,rig):
    for o in list(scene.objects):
        if o.type=='MESH' and o.name.startswith(SHOE):bpy.data.objects.remove(o,do_unlink=True)
    group=bpy.data.collections.new('V6 Gate 2 | built Mary Jane footwear')
    scene.collection.children.link(group)
    patent=patent_material('V6 Gate2 • cold navy patent and coherent gloss',.28)
    rubber=patent_material('V6 Gate2 • midnight sole and low heel',.61)
    gilt=bpy.data.materials['Step 2A heraldic antique thread']
    report={}
    for lr,sg in [('L',-1),('R',1)]:
        n=84
        aa=[math.tau*i/n for i in range(n)]
        def add(role,vs,fs,mat,colors=None,bevel=0.):
            return shoe_mesh(group,rig,lr,'V6 Gate2 Mary Jane '+lr+' | '+role,vs,fs,mat,colors,bevel)

        # Remove the old continuous flat bread sole. The single welt has
        # real curved underside and separate low heel/forefoot contacts.
        rows=[];cc=[]
        for scale,dy,dz,level in ((.969,.992,.0013,0),(.997,1.,.0000,0),(1.006,1.,.00155,0),
                                  (1.004,1.,-.0017,1),(1.,1.,.0,1),(.977,.996,.0007,1)):
            for a in aa:
                x,y=last(a,sg);cx=sg*.077
                y=.041+(y-.041)*dy
                z=(sole_top(y) if level else sole_under(y))+dz
                rows.append((cx+(x-cx)*scale,y,z))
                shade=.022+.015*math.sin(a)**2+.034*(level==1)
                cc.append((.036+shade,.049+shade,.094+1.25*shade))
        add('welt with real arch bridge',rows,ring_faces(6,n,cap=True),rubber,cc)

        hh=64;heel=[];cc=[]
        for sc,up in ((.91,0),(1.,.0026),(1.,.017),(.97,.022),(.90,.025)):
            for i in range(hh):
                a=i*math.tau/hh
                sy=math.copysign(abs(math.cos(a))**.66,math.cos(a))
                sx=math.copysign(abs(math.sin(a))**.66,math.sin(a))
                y=-.045+.0250*sc*sy
                z=-.0313+up
                heel.append((sg*.077+.0242*sc*sx,y,z))
                k=.019+.035*abs(sx)**2
                cc.append((.064+k,.074+k,.113+k))
        add('separate beveled 25mm low block heel',heel,ring_faces(5,hh,cap=True),rubber,cc)

        # The actual hollow collar wraps around the stocking and curves into
        # the rounded apron: not a solid shape filling the ankle opening.
        vamp=[];cc=[]
        ts=[0.,.045,.10,.18,.27,.37,.48,.60,.72,.83,.92,.976,1.]
        for t in ts+[-1.,-2.,-3.]:
            for a in aa:
                ox,oy=last(a,sg)
                fx=sg*.077+.0225*math.sin(a);fy=-.0178+.0445*math.cos(a)
                lip=curve(((-.072,.061),(-.053,.063),(-.027,.060),(-.005,.056),(.021,.048),(.030,.047)),fy)
                if t>=0:
                    x=mix(ox,fx,t);y=mix(oy,fy,t)
                    z=mix(sole_top(oy),lip,math.sin(t*math.pi*.5)**.88)
                    toe=ease((oy-.067)/.045)
                    z+=.0055*toe*math.sin(math.pi*t)**2
                    z+=.00262*ease((oy-.099)/.052)*ease(t/.17)*(1-ease((t-.65)/.35))
                    z+=.0011*math.sin(a)**2*math.sin(t*math.pi)
                else:
                    u=(-t-1)/2
                    x=fx-.0033*math.sin(a)
                    y=fy-.0030*math.cos(a)
                    z=mix(lip-.00155,sole_top(oy)+.0026,u)
                vamp.append((x,y,z))
                base=(.092,.125,.231)
                side=min(1,abs(math.sin(a))*1.7)
                tone=.15+.43*min(1,max(0.,t))
                if t<0:tone=.11
                soft=.21*math.exp(-((max(0.,t)-.34)/.25)**2)*ease((oy+.06)/.23)
                toe_glint=.80*math.exp(-((t-.34)/.085)**2)*ease((oy-.051)/.086)*(.30+.70*side)
                top_glint=.28*math.exp(-((t-.70)/.09)**2)*ease((oy+.03)/.14)*(.35+.65*side)
                k=min(1.,tone*.38+soft+toe_glint+top_glint) if t>=0 else .1
                cc.append(tuple(mix(q,w,k) for q,w in zip(base,(.40,.48,.68))))
        add('rounded open-throat patent vamp',vamp,ring_faces(len(ts)+3,n,close=True),patent,cc)

        strap=[];cc=[];st=31
        for top,dr in ((0,0),(0,1),(1,1),(1,0)):
            for i in range(st):
                q=-1.+2*i/(st-1)
                x=sg*.077+.033*q;y=.024+(.011 if dr else -.003)+.0069*q*sg
                z=.040+.0118*max(0.,1-q*q)**.78+.0025*top
                strap.append((x,y,z))
                k=.12+.20*max(0.,1-q*q)+.13*top
                cc.append((.098+k*.29,.130+k*.35,.226+k*.47))
        # Rows surround the strip section. Close its two independent end cross-sections.
        f=ring_faces(4,st,close=True)
        f=[face for face in f if len({q%st for q in face})>1 and (0 not in {q%st for q in face} or st-1 not in {q%st for q in face})]
        f+=(tuple(i*st for i in range(4)),tuple((i+1)*st-1 for i in range(4)))
        add('raised instep strap',strap,f,patent,cc)

        # The little brass ring is open through its thickness and has a
        # visible tongue and separate saddle rivet, both on the actual side.
        hw,hz=.0099,.00725; cen=V((sg*.1113,.0334,.0495))
        N=48
        vs=[]
        for face,outer in ((-1,1),(-1,0),(1,0),(1,1)):
            for i in range(N):
                a=math.tau*i/N
                u=math.copysign(abs(math.cos(a))**.43,math.cos(a))
                v=math.copysign(abs(math.sin(a))**.43,math.sin(a))
                dy=u*(hw if outer else hw-.00185);dz=v*(hz if outer else hz-.00165)
                vs.append(tuple(cen+V((sg*(.00115*face+.34*dz),dy,dz))))
        add('open miniature gilt buckle',vs,ring_faces(4,N,close=True),gilt,bevel=.0004)
        for name,delta,dim in [('fixed gilt tongue',(.0013,0,0),(.0011,.0053,.0010)),
                               ('side saddle gold rivet',(.0008,-.0148,-.00145),(.0017,.00215,.00205))]:
            cx=cen.x+sg*delta[0];cy=cen.y+delta[1];cz=cen.z+delta[2]
            d=dim
            pts=[(cx+i*d[0],cy+j*d[1],cz+k*d[2]) for i,j,k in
                 [(-1,-1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)]]
            add(name,pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(1,5,6,2),(0,3,7,4)],gilt,bevel=.00059)
        report[lr]={'separate_heel_height_m':.025,'heel_rear_y_m':-.070,
                    'toe_length_lasts_y_m':.15745,'actual_open_shoe_collar':True,
                    'arch_midpoint_y_m':.011,'arch_clearance_to_heel_floor_m':.0273,
                    'source_foot_bone':'J_Bip_'+lr+'_Foot','detailed_brass_instep_and_side':True,'toe_volume_local_rounding_m':.00262}
    return report

def neutral_review_pose(scene,rig):
    """Apply a real separate draped-arm pose; only called on an inspection copy."""
    scene.frame_set(1);bpy.context.view_layer.update()
    old={x.name:x.matrix_basis.copy() for x in rig.pose.bones}
    world_before={x.name:[list(r) for r in x.matrix] for x in rig.pose.bones
                  if any(k in x.name for k in ('UpperArm','LowerArm','_Hand')) and x.name.startswith('J_Bip_')}
    # Do not rewrite, bake, or retime any of the 342 native animation frames.
    # Pose the actual bones only in the additional non-delivery preview file.
    if rig.animation_data:
        for track in rig.animation_data.nla_tracks:track.mute=True
        rig.animation_data.action=None
    for n,val in old.items():rig.pose.bones[n].matrix_basis=val
    bpy.context.view_layer.update()
    arms={}
    def aim(owner,child,desired):
        mat=owner.matrix.copy();pivot=owner.head.copy()
        d=child.head-owner.head
        q=d.normalized().rotation_difference(V(desired).normalized())
        mat=q.to_matrix().to_4x4()@mat
        mat.translation=pivot
        owner.matrix=mat
        bpy.context.view_layer.update()
    for lr,sign in [('L',-1.),('R',1.)]:
        upper=rig.pose.bones['J_Bip_'+lr+'_UpperArm'];lower=rig.pose.bones['J_Bip_'+lr+'_LowerArm']
        hand=rig.pose.bones['J_Bip_'+lr+'_Hand'];middle=rig.pose.bones['J_Bip_'+lr+'_Middle1']
        aim(upper,lower,(sign*.181,.015,-1))
        aim(lower,hand,(sign*.308,.009,-1))
        aim(hand,middle,(sign*.421,.095,-1))
        arms[lr]={'shoulder':list(rig.matrix_world@upper.head),'elbow':list(rig.matrix_world@lower.head),
                  'wrist':list(rig.matrix_world@hand.head),'middle_root':list(rig.matrix_world@middle.head)}
    world_after={x.name:[list(r) for r in x.matrix] for x in rig.pose.bones if x.name in world_before}
    return {'only_for_static_review_not_in_native_342_frame_action':True,'pose_frame':1,'arms_world_m':arms,
            'arm_world_matrices_before_only':world_before,'arm_world_matrices_review_only':world_after,
            'reference_alphabox_height_pct_from_top_m':{'z_top':1.6828,'z_bottom':-.0318},
            'wrist_pct':{x:100*(1.6828-arms[x]['wrist'][2])/(1.6828+.0318) for x in arms}}

def write_portable_scene(tmp,reference,dest):
    # Restore the already-signed single portable clip without copying or
    # re-sampling any motion. The exporter must produce all original key
    # values AND timestamps exactly. This only restores interpolation markup,
    # clip name and order shared by both native actions in the portable clip.
    if filehash(reference)!=GATE1_GLB:raise ValueError('Gate 1 reference GLB is not the signed binary')
    old,ob=read_glb(reference);new,nb=read_glb(tmp)
    src=channels(old,ob);out=channels(new,nb)
    if set(src)!=set(out) or len(src)!=559 or len(old['animations'])!=1:
        raise ValueError('Native Gate 1 motion channels no longer have an exact match')
    ss=[];cc=[];h=hashlib.sha256()
    for key,(c,s,*samples) in src.items():
        nw,ns,*nsamples=out[key]
        if samples!=nsamples:raise ValueError(f'Gate 1 key values or times changed for {key}')
        channel=dict(nw);channel['sampler']=len(ss)
        sampler={k:v for k,v in ns.items() if k!='interpolation'}
        if 'interpolation' in s:sampler['interpolation']=s['interpolation']
        ss.append(sampler);cc.append(channel)
        h.update(repr((key,s.get('interpolation','LINEAR'),samples)).encode())
    anim={k:v for k,v in old['animations'][0].items() if k not in ('samplers','channels')}
    anim['samplers']=ss;anim['channels']=cc;new['animations']=[anim]
    if len(new['skins'])!=len(old['skins']) or len(new['skins'][0]['joints'])!=len(old['skins'][0]['joints']):
        raise ValueError('Gate 1 skin joints were discarded')
    for m in new['meshes']:
        if m.get('name','').startswith('V6 Gate2 Mary Jane') and not any(x in m['name'] for x in ('gilt','gold')):
            if any('COLOR_0' not in p['attributes'] for p in m['primitives']):
                raise ValueError('Patent or heel tonal colors missing from portable shoe')
    data=json.dumps(new,ensure_ascii=False,separators=(',',':')).encode()
    data+=b' '*((-len(data))%4)
    p=dest.with_suffix('.pending')
    p.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(nb),len(data),0x4e4f534a)
                  +data+struct.pack('<II',len(nb),0x004e4942)+nb)
    os.replace(p,dest)
    return {'reference_gate_1_glb_sha256':GATE1_GLB,'new_exact_glb_sha256':filehash(dest),
            'one_original_clip_name':anim['name'],'original_clip_channel_count':559,
            'original_clip_time_value_and_interpolation_preserved_bits_sha256':h.hexdigest(),
            'same_joint_count':len(new['skins'][0]['joints'])}

def export_gate2(where,reference):
    out=where/(ARTIFACT+'.glb');tmp=where/(ARTIFACT+'_unlocked_export.glb')
    # Blender shape models are already saved. Mesh-local inverted hair
    # outlines switch to standard glTF backface-culling, exactly like Gate 1.
    m=bpy.data.materials['V6 | culled cool indigo hair rim']
    m.use_backface_culling=True
    n=m.node_tree.nodes;m.node_tree.links.new(n.get('Principled BSDF').outputs['BSDF'],n.get('Material Output').inputs['Surface'])
    res=bpy.ops.export_scene.gltf(filepath=str(tmp),export_format='GLB',export_apply=False,
      export_cameras=False,export_lights=False,export_vertex_color='MATERIAL',
      export_skins=True,export_animations=True,export_morph=True,export_all_influences=False,
      export_materials='EXPORT',export_extras=True)
    if res!={'FINISHED'} or not tmp.exists():raise RuntimeError(f'Could not build Gate 2 portable scene: {res}')
    proof=write_portable_scene(tmp,reference,out)
    tmp.unlink()
    (where/'gate2_glb_proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
    print('GATE2 GLB',out,out.stat().st_size,proof['new_exact_glb_sha256'],flush=True)

def build(args):
    original=Path(args.input).resolve()
    if filehash(original)!=GATE1_BLEND:raise ValueError('Input is not the signed Gate 1 Blender asset')
    bpy.ops.wm.open_mainfile(filepath=str(original))
    s=bpy.context.scene;s.frame_set(1)
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    unchanged_body_head=[tuple(v.co) for v in s.objects['Body'].data.vertices if v.co.z>=.725]
    face=s.objects['Face'];assert (len(face.data.vertices),len(face.data.shape_keys.key_blocks))==(4167,58)
    act=actions_hash();skel=rig_hash(rig)
    exceptions=TORSO+DRAPE+ARM+LEG+ORNAMENT+SHOE
    locked={o.name:object_lock(o) for o in s.objects if o.type=='MESH' and not o.name.startswith(exceptions)}
    touched=[]
    for o in s.objects:
        if o.type!='MESH':continue
        if o.name.startswith(TORSO):
            q=jacket_lift if o.name.startswith(('Step 2A fitted short academy jacket','Step 2A antique gilt front seam',
                                               'Step 2A fitted gilt jacket hem')) else torso
            if o.name.startswith('Step 2A continuous tailored waist facing'):q=behind_facing
            change(o,q);touched.append(o.name)
        elif o.name.startswith(DRAPE):
            change(o,drape);touched.append(o.name)
        elif o.name.startswith(LEG):
            change(o,leg);touched.append(o.name)
    cuffs=sleeves(s);gems=jewelry(s)
    footwear={} if args.scout_keep_old_shoes else shoes(s,rig)
    bpy.context.view_layer.update()
    assert act==actions_hash() and skel==rig_hash(rig)
    assert unchanged_body_head==[tuple(v.co)for v in s.objects['Body'].data.vertices if v.co.z>=.725]
    for n,h in locked.items():assert object_lock(s.objects[n])==h,n
    report={'signed_input_sha256':GATE1_BLEND,'scout_keeps_old_shoes':args.scout_keep_old_shoes,'footwear':footwear,
            'locked_face_4167x58_geom_sha256':locked['Face'][0],
            'locked_native_action_sha256':act,'locked_rig_sha256':skel,
            'unchanged_body_vertices_above_z_.725':len(unchanged_body_head),'locked_meshes_count':len(locked),'locked_gate_1_hair_meshes':sum(n.startswith('V6 ') for n in locked),
            'tailored_meshes':touched,'cuffs':cuffs,'accessories':gems,
            'sculpt_profiles':{'torso':TORSO_PROFILE,'skirt':SKIRT_PROFILE}}
    where=Path(args.out_dir).resolve();where.mkdir(parents=True,exist_ok=True)
    (where/'gate2_sculpt_proof.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    bpy.context.preferences.filepaths.save_version=0
    p=where/(ARTIFACT+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    print('GATE2 SCOUT BLEND',p,filehash(p),flush=True)
    if args.review_pose:
        pose=neutral_review_pose(s,rig)
        for a in bpy.data.actions:a.use_fake_user=True
        view_path=where/(ARTIFACT+'_inspection.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(view_path),compress=True)
        pose['inspection_blend_sha256']=filehash(view_path);pose['native_blend_sha256']=filehash(p)
        (where/'gate2_neutral_pose.json').write_text(json.dumps(pose,indent=2,ensure_ascii=False)+'\n')
        print('GATE2 SEPARATE INSPECTION BLEND',view_path,pose['inspection_blend_sha256'],pose['wrist_pct'],flush=True)
    if not args.blend_only:
        # Reopen the signed native version, never export the inspection copy.
        bpy.ops.wm.open_mainfile(filepath=str(p))
        export_gate2(where,Path(args.reference_glb).resolve() if args.reference_glb else original.with_suffix('.glb'))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--input',required=True);a.add_argument('--out-dir',required=True)
    a.add_argument('--scout-keep-old-shoes',action='store_true')
    a.add_argument('--review-pose',action='store_true',help='also save a separate non-animation inspection blend')
    a.add_argument('--blend-only',action='store_true',help='skip the full compatible GLB export')
    a.add_argument('--reference-glb',help='signed Gate 1 GLB, defaults to sibling of input blend')
    build(a.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
