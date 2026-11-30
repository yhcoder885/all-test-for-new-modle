"""Suzu Gate 1: closed volumetric locks on the unchanged V5 model.

Use: blender -b --python sculpt_hair.py -- --input suzu_final.blend --out-dir path
No reference geometry is generated from a picture. Guides are authored in metres
in the original rest space (+Y front, -X character left).
"""
from pathlib import Path
from array import array
from collections import Counter
import argparse,bmesh,bpy,hashlib,json,math,os,struct,sys
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

V=Vector
SILVER=(230/255,226/255,245/255)  # #E6E2F5 high crest
SILVER_LOW=(221/255,215/255,238/255)  # #DDD7EE diffuse middle
ICE=(176/255,206/255,248/255)
SHADE=(181/255,174/255,210/255)  # #B5AED2 deepest grooves, 23.5
CEL_SHADOW=(192/255,185/255,216/255)  # #C0B9D8 visible cel shadow, 23.8
INK=(82/255,78/255,118/255)
HEAD='J_Bip_C_Head'
ID_COL='V6 Gate 1 | sculpted volumes'
V5_GLBSHA='3ba801c333f410dbf394c56fb202096e33b17605f4ff5e54f2ebfac573991926'
REPLACE=('V5 dovetailed crown','V5 Fringe ','V5 broken reflection','V5 waterfall sculpted',
         'V5 rear crown fillet','V5 left S pony lock','V5 whole curved ahoge','V5 bridging side curtain')
MOVING=('V5 relief-beveled gilt crescent','V5 crescent fitted mount','V5 satin bow','V5 silk bow ribbon')
CLIPS=('V5 faceted sapphire','V5 twin polished clip')
TRACK=[]
MAIN=0
COL=None
SKIN=None
HAIR=None
BASE=None
EDGE=None
RIG=None

def clamp(x):return max(0.,min(1.,x))
def ease(x):
    x=clamp(x);return x*x*(3-2*x)
def blend(a,b,u):return tuple(x*(1-u)+y*u for x,y in zip(a,b))
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def set_srgb_color(q):return (*[linear(clamp(c)) for c in q],1)

def geom_hash(o):
    h=hashlib.sha256(); m=o.data
    a=array('f',[0.]*(len(m.vertices)*3));m.vertices.foreach_get('co',a);h.update(a.tobytes())
    k=m.shape_keys
    if k:
        for s in k.key_blocks:
            h.update(s.name.encode())
            a=array('f',[0.]*(len(s.data)*3));s.data.foreach_get('co',a);h.update(a.tobytes())
    for p in m.polygons:h.update(struct.pack('<i',p.material_index)); h.update(array('i',p.vertices).tobytes())
    for vx in m.vertices:
        for w in vx.groups:h.update(struct.pack('<If',w.group,w.weight))
    h.update(bytes(str(tuple(x.name for x in m.materials if x)),'utf8'))
    return h.hexdigest()

def actions_hash():
    h=hashlib.sha256()
    for a in sorted(bpy.data.actions, key=lambda a:a.name):
        h.update(a.name.encode())
        for f in a.fcurves:
            h.update(f.data_path.encode());h.update(str(f.array_index).encode())
            for q in f.keyframe_points:
                h.update(struct.pack('<6f',*q.co,*q.handle_left,*q.handle_right));h.update(q.interpolation.encode())
    return h.hexdigest()

def rig_hash(r):
    h=hashlib.sha256()
    for b in r.data.bones:
        h.update(b.name.encode());h.update((b.parent.name if b.parent else '').encode())
        h.update(struct.pack('<16f',*[j for row in b.matrix_local for j in row]))
        h.update(struct.pack('<6f',*b.head_local,*b.tail_local))
    return h.hexdigest()

def material(name,shade=False,ink=False):
    m=bpy.data.materials.new(name);m.use_nodes=True; m.use_backface_culling=not ink
    if hasattr(m,'use_backface_culling_shadow'):m.use_backface_culling_shadow=not ink
    m.diffuse_color=set_srgb_color(INK if ink else SHADE if shade else SILVER)
    n=m.node_tree.nodes; links=m.node_tree.links
    p=n.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.70 if not ink else .96
    p.inputs['Specular IOR Level'].default_value=.17 if not ink else .0
    p.inputs['Coat Weight'].default_value=.015 if not ink else .0
    if ink:
        p.inputs['Base Color'].default_value=set_srgb_color(INK)
        p.inputs['Emission Color'].default_value=set_srgb_color(INK)
        p.inputs['Emission Strength'].default_value=.42
        # Blender's material culling flag alone is Eevee only. The intended
        # front of the inverted hull stays opaque, its back is transparent in
        # Cycles as well; glTF's equivalent is emitted as single-sided OPAQUE.
        g=n.new('ShaderNodeNewGeometry')
        tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(1,1,1,1)
        mix=n.new('ShaderNodeMixShader')
        links.new(g.outputs['Backfacing'],mix.inputs[0])
        links.new(p.outputs['BSDF'],mix.inputs[1])
        links.new(tr.outputs[0],mix.inputs[2])
        links.new(mix.outputs[0],n.get('Material Output').inputs['Surface'])
    else:
        c=n.new('ShaderNodeVertexColor'); c.layer_name='SuzuHairColor'
        links.new(c.outputs['Color'],p.inputs['Base Color'])
        # Clean two-stage lobe colors are computed in rest surface space
        # and stored on the actual blade vertices, not painted over a view.
        # Camera rays read these colors directly; secondary/lighting rays keep
        # a physical diffuse hair occluder rather than an emissive light rig.
        # glTF exports this exact camera-facing material as KHR_materials_unlit.
        lp=n.new('ShaderNodeLightPath')
        glow=n.new('ShaderNodeEmission')
        mix=n.new('ShaderNodeMixShader')
        links.new(c.outputs['Color'],glow.inputs['Color'])
        glow.inputs['Strength'].default_value=1.0
        links.new(lp.outputs['Is Camera Ray'],mix.inputs[0])
        links.new(p.outputs['BSDF'],mix.inputs[1])
        links.new(glow.outputs['Emission'],mix.inputs[2])
        links.new(mix.outputs[0],n.get('Material Output').inputs['Surface'])
    return m

def catmull(seq,t):
    p=(len(seq)-1)*clamp(t)
    i=min(len(seq)-2,int(p));u=p-i
    a,b,c,d=[seq[min(len(seq)-1,max(0,j))] for j in (i-1,i,i+1,i+2)]
    return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)

def weights(t,track,amplitude=.78):
    if not track or t<.21:return [(HEAD,1.)]
    group=min(1.,ease((t-.21)/.54)*amplitude)
    n=sorted([b.name for b in RIG.data.bones if b.name.startswith('J_Sec_Hair') and b.name.endswith(f'_{track:02d}')])
    if not n:return [(HEAD,1.)]
    j=(t-.21)/.79*(len(n)-1)
    lo=min(len(n)-1,int(j));hi=min(len(n)-1,lo+1);s=j-lo
    w={HEAD:1-group}
    for k,u in ((n[lo],group*(1-s)),(n[hi],group*s)):w[k]=w.get(k,0)+u
    return [(k,u) for k,u in w.items() if u>1e-6]

def armature(o,ts,track,amplitude=.78):
    # Retarget to the existing native chain without editing any bones or action.
    vg={}
    for i,t in enumerate(ts):
        for key,w in weights(t,track,amplitude):
            if key not in vg:vg[key]=o.vertex_groups.new(name=key)
            vg[key].add([i],w,'REPLACE')
    m=o.modifiers.new('Gate1 | existing hair chain','ARMATURE');m.object=RIG
    m.use_deform_preserve_volume=True

def mesh(name,vs,fs,cs,ts,mat,chain=0,amp=.78,closed=True,outline=0.):
    m=bpy.data.meshes.new(name+' | mesh')
    m.from_pydata(vs,[],fs);m.update()
    if closed:
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(name,m);COL.objects.link(o);m.materials.append(mat)
    for p in m.polygons:p.use_smooth=True
    if cs:
        a=m.color_attributes.new(name='SuzuHairColor',type='FLOAT_COLOR',domain='POINT')
        for s,c in zip(a.data,cs):
            lr,lg,lb,la=set_srgb_color(c)
            s.color=(lr,lg,lb,la)
        m.color_attributes.active_color=a
    armature(o,ts,chain,amp)
    if outline:
        m.update()
        vv=[tuple(v.co+v.normal*outline) for v in m.vertices]
        ff=[list(reversed(f.vertices)) for f in m.polygons]
        rim=mesh('V6 Ink | '+name[3:],vv,ff,None,ts,EDGE,chain,amp,False)
        rim.visible_shadow=False
        rim['hair_role']='outline';rim['measured_normal_offset_m']=outline
        rim['outlined_hair_piece']=name
    return o

def strand_color(t,cross,dorsal,tier,seed,mode):
    lower=ease((t-.585)/.415)
    if mode=='fringe':lower*=.30
    if mode=='ahoge':lower*=.10
    light_factor=ease((dorsal+.035-.10*math.sin(seed*.78))/.31)
    lit=blend(SILVER_LOW,SILVER,.52+.43*max(0.,dorsal))
    shaded=blend(SHADE,CEL_SHADOW,.73)
    base=blend(blend(shaded,lit,light_factor),blend((.566,.674,.847),ICE,light_factor),lower)
    if tier=='under':
        base=blend(blend(SHADE,CEL_SHADOW,.28+.35*light_factor),
                   blend((.61,.675,.853),ICE,.40),lower*.66)
    if tier=='wisps' or tier=='ear_detail':
        base=blend(base,CEL_SHADOW,.12)
    groove=ease((abs(cross)-.52)/.39)*(.35 if tier!='under' else .22)
    base=blend(base,blend(SHADE,(.568,.662,.871),lower),groove)
    if mode in ('fall','pony'):
        focus=.742+.040*cross+.024*cross*cross+.024*math.sin(seed*1.47)
        sheen=math.exp(-((t-focus)/(.047 if mode=='fall' else .055))**2)
    else:
        focus=.32+.06*cross+.018*math.sin(seed*1.3)
        sheen=math.exp(-((t-focus)/.105)**2)
    sheen*=max(0,dorsal)**.72*(1-.41*abs(cross))*(.78 if tier!='under' else .12)
    return blend(base,(.987,.976,.997),sheen)

def blade(name,coords,width,thick,normal,tier,seed,mode='fall',chain=0,wprof=(.58,.86,1,.95,1,.9,.60,.03),edge=0.,amp=.74,verts_n=40):
    centers=list(map(V,coords));n=16
    vs=[];cs=[];ts=[];fs=[]
    for i in range(verts_n):
        t=i/verts_n; c=catmull(centers,t)
        tangent=(catmull(centers,min(1,t+.003))-catmull(centers,max(0,t-.003))).normalized()
        nn=normal(t) if callable(normal) else V(normal)
        nn=(nn-tangent*nn.dot(tangent)).normalized()
        uu=nn.cross(tangent).normalized()
        wf=max(.017,float(catmull(wprof,t)))
        tf=(.52+.48*ease(t/.16))*(1-.74*ease((t-.85)/.15))
        for j in range(n):
            ang=2*math.pi*j/n;x=math.cos(ang);h=math.sin(ang)
            # Bevelled lenticular section: broad curved faces + tight sideways
            # corners, fuller convex ridge on the show side; no flat parabola.
            crown=(.51+.49*(1-abs(x)**.76))*(abs(h)**.78)*(1 if h>=0 else -.82)
            crown/=1.0
            nz=crown*thick*.5*tf
            cell=c+uu*(x*width*.5*wf)+nn*nz
            vs.append(tuple(cell));cs.append(strand_color(t,x,h,tier,seed,mode));ts.append(t)
        if i:
            for j in range(n):
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                fs.append((a,b,b+n,a+n))
    fs.append(tuple(reversed(range(n))))
    end=len(vs);vs.append(tuple(centers[-1]));cs.append(strand_color(1,0,1,tier,seed,mode));ts.append(1.)
    start=(verts_n-1)*n
    for j in range(n):fs.append((start+j,start+(j+1)%n,end))
    rim=0 if tier=='under' else (.00168 if tier=='main' else .00155 if tier=='wisps' else .00162)
    o=mesh(name,vs,fs,cs,ts,BASE if tier=='under' else HAIR,chain,amp,outline=rim)
    o['hair_role']=tier
    o['form']='closed bevelled lenticular ridge; no cards'
    o['closed_section_sides']=n
    o['nominal_thickness_m']=thick
    o['cross_section_max_width_m']=width
    # At the full belly h(+90°)-h(-90°) retains 91% of designed thickness.
    mx=max((V(vs[i*n+n//4])-V(vs[i*n+3*n//4])).length for i in range(verts_n))
    o['measured_cross_section_max_thickness_m']=mx
    TRACK.append(dict(name=name,tier=tier,thickness_m=mx,cross_section_n=n,root=coords[0],tip=coords[-1],
                      rig_chain=chain,outline_normal_offset_m=rim))
    return o

def dome():
    vs=[];cs=[];fs=[];K=120;N=26
    for n in range(N):
        t=(n+.45)/(N-1+.45)
        for k in range(K):
            a=math.tau*k/K
            sn=math.sin(a);co=math.cos(a)
            depth=1.10+1.13*ease((.98-co)/1.66)+.07*math.sin(6*a+.65)*ease((.7-co)/1.6)
            ph=t*depth
            fat=math.sin(ph)
            r=1+.017*math.cos(5*a+.78)*math.sin(ph)**1.75+.012*math.sin(8*a-.4)*math.sin(ph)**2
            x=.1085*sn*fat*r+.0025*(1-fat)
            # Fit the anti-gap core to the real, immutable Body occiput and
            # tuck the C outer-zone profile in by 7mm. Independent sculpted
            # S guides remain lateral/behind this core (not on its surface).
            back=max(0.,-co)
            y=.087*co*fat*r-.073*(back**.93)*(fat**.83)+.007*(back**.63)*fat
            z=1.486+.134*math.cos(ph)+.0066*max(0.,math.cos(ph))**3.7+.002*math.sin(2*a+.8)*fat*.8
            vs.append((x,y,z))
            dim=.12+.34*ease((t-.51)/.49)+.08*ease(-co)
            flow=.58+.27*math.cos(7*a+1.2*fat)+.10*math.sin(13*a)
            base=blend(blend(SILVER_LOW,SILVER,flow),SHADE,dim)
            stripe=.24*math.exp(-((ph-(.71+.041*math.cos(3*a)))/.10)**2)
            cs.append(blend(base,(.966,.949,1.),stripe))
            if n:
                fs.append(((n-1)*K+k,(n-1)*K+(k+1)%K,n*K+(k+1)%K,n*K+k))
    start=len(vs);vs.append((.0025,0,1.6266));cs.append(SILVER)
    for k in range(K):fs.append((start,k,(k+1)%K))
    # Hidden inside head, not a full sphere used as visible hair.
    low=len(vs);vs.append((.002,-.008,1.489));cs.append(SHADE)
    for k in range(K):fs.append((low,(N-1)*K+(k+1)%K,(N-1)*K+k))
    o=mesh('V6 Crown | fitted directional scalp with ear coverage',vs,fs,cs,[0.]*len(vs),BASE,outline=.00164)
    o['hair_role']='crown'

def waterfall():
    # 5 near-body structural curtains. This is an overlapping volume tier,
    # not the back sheet; its lower turns bend across depth as well as X.
    for i in range(-2,3):
        q=abs(i)
        zz=[1.083,1.061,1.112,1.080,1.108][i+2]
        p=[(.012*i,-.025,1.608),(.029*i,-.072,1.561),(.034*i,-.070-.006*q,1.432),
           (.049*i,-.105,1.344),(.061*i,-.121-.009*q,1.233),(.078*i,-.139+.006*q,zz+.064),
           (.068*i+.009*math.sin(i*2),-.128-.009*q,zz)]
        blade(f'V6 I | deep cool underwash {i+3}',p,.077 if q<=1 else .067,.0218,(.18*i,-1,.05),'under',i+2,
              chain=[9,10,11,12,14][i+2],wprof=(.53,.80,1,1,.96,.78,.53,.03),amp=.59)
    # The main swept back has eleven individually timed body and tip silhouettes.
    tips={-5:1.146,-4:1.123,-3:1.087,-2:1.060,-1:1.089,0:1.024,
          1:1.065,2:1.048,3:1.095,4:1.129,5:1.166}
    curl={-5:.015,-4:-.031,-3:.020,-2:.032,-1:-.019,0:.039,
          1:-.023,2:.032,3:-.027,4:.036,5:-.018}
    for i in range(-5,6):
        q=abs(i);sign=-1 if i<0 else 1
        w= .048 + .012*(1-q/5)+.004*math.sin(i*1.7)
        z=tips[i]
        y0=-.160+.009*q+.008*math.sin(i*1.22)
        archive=[9,9,10,10,11,11,12,12,13,14,14]
        p=[(.008*i-.002,-.035-.001*q,1.610+.0018*math.cos(i)),
           (.018*i-.002,-.124+.004*q+.004*math.sin(i*.9),1.565+.003*math.sin(i*1.2)),
           (.019*i+.006*math.sin(i*.8),-.154+.00120*q*q,1.466+.004*q),
           (.024*i+.007*math.cos(i*.9),-.143+.003*q,1.357+.005*q),
           (.032*i-.004*math.cos(i),-.151+.003*q,1.259+.003*q),
           (.041*i+.008*math.sin(i),y0-.019, z+.106),
           (.042*i+.006*math.sin(i+1)+curl[i]*.12,y0-.027+.008*(q%2), z+.052),
           (.038*i+.010*math.sin(i*.79+.7)+curl[i],y0+.005+(.015 if i%2==0 else -.006),z)]
        if i>=4:
            # Sweep-tested only these two outside locks brush the outside
            # of the right sleeve during the unchanged old dance.
            for key,offset in ((3,.012),(4,.046),(5,.031),(6,.020),(7,.012)):
                x,y,z0=p[key];p[key]=(x,y-offset,z0)
        if q>=4:
            w*=.87 if q==5 else .94
            for key in (5,6,7):
                x,y,z0=p[key]; p[key]=(x*(.93 if q==5 else .974),y,z0)
        shape=(.47,.89,1.,.97,.85,.72,.39,.021) if q>=4 else (.47,.89,1.,.97,1.,.98,.79,.025)
        blade(f'V6 II | waterfall main {i+6:02d}',p,w,.0209-.0007*(q%3),
              lambda t,i=i:V((.085*i,-1.,.15*(1-t))),'main',i+6,chain=archive[i+5],
              wprof=shape,edge=.00063 if q>=2 else .00034,amp=.66)
    # Visibly elevated shoulders and asymmetric breaks. Drawn from crown;
    # three secondary lengths sit above/between the eleven full lengths.
    for j,(i,z,yt) in enumerate([(-3.6,1.159,-.177),(-.72,1.116,-.193),(3.55,1.158,-.176)]):
        q=abs(i)
        p=[(.008*i,-.030,1.613),(.017*i,-.119+.004*q,1.574),(.021*i,-.152+.003*q,1.451),
           (.027*i,-.153+.003*q,1.353),(.037*i,yt-.009,1.267),(.048*i,yt-.016,z+.052),(.043*i+.017,yt+.005,z)]
        blade(f'V6 II | raised wave crest {j+1}',p,.032+(j%2)*.014,.016 if j==1 else .0178,
          (.14*i,-1,.11),'main',12+j,chain=[9,11,14][j],
          wprof=(.44,.72,.98,1,.92,.66,.43,.019),edge=.00053,amp=.64)

def bangs():
    # Six broad feathered silhouettes, not fine strands spread across the scalp.
    specs=[
      ((-.009,.031,1.613),(.003,.074,1.565),(.015,.088,1.524),(.013,.093,1.495),
       (.007,.092,1.470),(-.001,.089,1.442),.043,.0108),
      ((.014,.026,1.613),(.033,.066,1.574),(.043,.083,1.537),(.046,.083,1.502),(.055,.080,1.465),.033,.0102),
      ((.034,.018,1.608),(.061,.055,1.577),(.068,.072,1.547),(.072,.074,1.520),(.064,.073,1.488),.032,.0098),
      ((-.020,.022,1.616),(-.029,.070,1.568),(-.034,.086,1.532),(-.040,.084,1.502),(-.044,.078,1.468),.037,.0105),
      ((-.031,.018,1.612),(-.053,.061,1.575),(-.062,.077,1.543),(-.068,.076,1.517),(-.075,.068,1.477),.032,.0106),
      ((.050,.014,1.603),(.080,.035,1.569),(.094,.049,1.528),(.090,.060,1.489),(.078,.065,1.438),.030,.0104)]
    for i,s in enumerate(specs):
        pts=s[:-2];x=pts[2][0]
        shape=(.56,.88,1.,.92,.65,.40,.21,.014) if i==0 else (.56,.86,1.,.91,.79,.53,.27,.018)
        blade(f'V6 II | fringe petal {i+1:02d}',pts,s[-2],s[-1],(x*4,1,.04),'middle',i,'fringe',
              wprof=shape,edge=.00044 if i in (0,3,5) else 0)
    for j,side in enumerate((-1,1)):
        s=side;z=1.336 if s==-1 else 1.347
        pp=[(.047*s,.019,1.610),(.080*s,.030,1.575),(.103*s,.040,1.526),(.107*s,.046,1.471),
            (.106*s,.053,1.420),(.088*s,.062,1.381),(.064*s,.053,z)]
        blade(f'V6 II | sculpted temple cheek {j+1}',pp,.034,.0108,(.58*s,.96,.08),'middle',j+8,'fringe',
              wprof=(.58,.91,1.,.97,.85,.69,.33,.015),edge=.00058)
        # Filled side bridge rings start behind the pinna and continue down
        # into the shoulder hair rather than exposing a round scalp.
        pp=[(.039*s,-.013,1.607),(.080*s,-.029,1.574),(.105*s,-.035,1.536),
            (.112*s,-.038,1.473),(.108*s,-.047,1.419),(.120*s,-.068,1.315),
            (.154*s,-.105,1.234),(.149*s,-.136,1.163+.014*j)]
        if s>0:
            # Existing shoulder lift (near F233) crosses the forward tail of
            # this single right bridge. Let only its low, hidden portion turn
            # back early; the ear-pinna section and other locks are untouched.
            pp[4]=(.108,-.057,1.419)
            pp[5]=(.120,-.109,1.316)
            pp[6]=(.152,-.151,1.251)
            pp[7]=(.149,-.156,1.191)
        blade(f'V6 III | rounded pinna bridge {j+1}',pp,.057,.0167,(.95*s,-.38,.05),'main',22+j,
             chain=9 if s<0 else 14,edge=.00044,amp=.46)
    # Two contiguous, small pinna-following wisps. Not additional free flyaways:
    # both roots are buried, and the tails hug either edge of the left ear.
    ear_sweeps=[
      [(-.069,-.011,1.601),(-.095,-.016,1.563),(-.109,.004,1.524),(-.112,.007,1.489),(-.108,-.008,1.459),(-.103,-.024,1.444)],
      [(-.077,-.036,1.594),(-.103,-.032,1.558),(-.111,-.023,1.518),(-.114,-.018,1.489),(-.111,-.028,1.454)],
    ]
    for j,ear in enumerate(ear_sweeps):
        blade(f'V6 II | close left pinna wisp {j+1}',ear,.0115-j*.001,.0043,(-.97,.22,.04),
              'ear_detail',50+j,'fringe',wprof=(.63,.81,.94,1.,.97,.81,.56,.018),verts_n=32)
    # 6 accessory flyaways plus one signature forehead curl -> total 7.
    for j,(i,z,shift) in enumerate([(-4.85,1.11,.014),(-3.7,1.087,-.013),(-1.45,1.129,-.005),
                                   (1.8,1.135,.017),(3.85,1.109,.010),(5.0,1.150,-.017)]):
        sg=-1 if i<0 else 1
        pp=[(.007*i,-.032,1.611),(.016*i,-.074,1.557),(.023*i,-.097,1.455),
            (.028*i,-.129+shift,1.341),(.042*i,-.149+shift,1.241),(.046*i,-.166+shift,z+.058),
            (.043*i+.022*sg,-.165+shift,z+.025),(.043*i+.016*sg,-.142+shift,z)]
        blade(f'V6 III | free filigree {j+1}',pp,.0085+.0012*(j%3),.0048,(.10*i,-1,.10),'wisps',j+40,
            chain=[9,9,10,12,13,14][j],wprof=(.63,.79,.91,1.,.92,.80,.60,.019),edge=.00031,amp=.62)
    blade('V6 III | signature crown curl',[(.012,.007,1.610),(.021,.008,1.632),(.015,.007,1.655),
          (-.002,.004,1.672),(-.020,.004,1.678),(-.036,.001,1.672),(-.037,.0,1.665)],
          .0082,.0042,(.13,1,.045),'wisps',17,'ahoge',edge=.00036,wprof=(.87,1.,1.,.92,.77,.54,.41,.016),verts_n=45)

def pony():
    root=(-.108,-.049,1.551)
    # The trunk leaves the tie rear-upward, rising over its real root by 4 cm.
    # It then falls in a wide side sweep with several deliberately unequal ends.
    base=[root,(-.125,-.066,1.574),(-.144,-.086,1.587),(-.156,-.115,1.573),
          (-.166,-.132,1.526),(-.173,-.136,1.461),(-.184,-.147,1.401),
          (-.209,-.172,1.352),(-.243,-.171,1.311),(-.246,-.150,1.267),(-.221,-.126,1.243)]
    for j in range(8):
        a=(j-3.5)/3.5
        p=[]
        for m,c in enumerate(base):
            t=m/(len(base)-1.)
            pp=V(c)
            pp.x += a*.018*ease(t/.35)+.006*math.sin(j*1.5)*ease((t-.51)/.49)
            pp.y += a*.023*ease(t/.56)+.006*math.sin(j*1.2+m*.63)*ease(t/.41)
            pp.z += a*.008*ease(t/.40)+(.018*math.sin(j*1.27)+.008*(j%2))*ease((t-.5)/.5)
            p.append(tuple(pp))
        w=(.0185,.0225,.025,.030,.032,.025,.021,.016)[j]
        thick=(.014,.017,.019,.0208,.019,.017,.015,.014)[j]
        blade(f'V6 III | high pony overpass {j+1:02d}',p,w,thick,
              lambda t,a=a:V((-.8,-.46+.67*a,.32*(1-t))),'main',j+34,'pony',chain=9,
              wprof=(.55,.84,.99,1.,.99,.95,.69,.018),edge=.00052 if j in (0,1,6,7) else .0000,amp=.63)
    # Compact bundle collar fills the tie impression; the real bow sits outside it.
    blade('V6 root | pony tied bundle', [(-.093,-.037,1.549),root,(-.129,-.071,1.570),(-.136,-.075,1.572)],
          .043,.019,(-.64,-.31,.34),'under',35,'pony',wprof=(.72,.95,1,.94,.86,.7,.56,.030))
    return root

def upright_crescent(obj):
    # Circle–circle intersection creates a true moon crescent with tapered
    # tips and an open mouth, not a billboard or a filled solid gold disk.
    R,r,d=.014,.012455,.00662
    hit=(R*R-r*r+d*d)/(2*d)
    a=math.acos(hit/R); b=math.acos((hit-d)/r)
    p=[(R*math.cos(x),R*math.sin(x)) for x in
       (a+(math.tau-2*a)*j/50 for j in range(51))]
    p += [(d+r*math.cos(x),r*math.sin(x)) for x in
          (math.tau-b-(math.tau-2*b)*j/36 for j in range(1,36))]
    c=V((-.1415,-.0448,1.5791))
    # 26.7° outward on the frontal-three-quarter side; the left projection retains 89% width.
    u=V((.449,.894,0)).normalized();v=V((0,0,1));n=u.cross(v).normalized()
    im=obj.matrix_world.inverted(); q=len(p)
    vs=[tuple(im@(c+u*x+v*y+n*k*.00124)) for k in (-1,1) for x,y in p]
    fs=[list(reversed(range(q))),list(range(q,2*q))]
    fs.extend((i,(i+1)%q,(i+1)%q+q,i+q) for i in range(q))
    mats=[m for m in obj.data.materials if m]
    data=bpy.data.meshes.new('V6 25.4mm left-readable relieved moon')
    data.from_pydata(vs,[],fs)
    bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(data);bm.free()
    data.update();obj.data=data
    for mat in mats:data.materials.append(mat)
    g=obj.vertex_groups.get(HEAD)
    if g is None:g=obj.vertex_groups.new(name=HEAD)
    g.add(list(range(len(vs))),1.,'REPLACE')
    for b in obj.modifiers:
        if b.type=='BEVEL':
            b.width=.00055;b.segments=4
    obj['outer_nominal_diameter_m']=2*R
    obj['center_world_m']=list(c)
    obj['cast_in_real_moon_section']=True
    return list(c)

def retarget_existing(root):
    rot=Matrix.Rotation(math.radians(69),3,'Z')
    src=V((-.131,.025,1.550))
    dst=V((-.128,-.048,1.551))
    objs=list(bpy.context.scene.objects)
    names=[];crescent_center=None
    for o in objs:
        if o.type!='MESH' or not o.name.startswith(MOVING):continue
        im=o.matrix_world.inverted()
        if o.name.startswith('V5 relief-beveled gilt crescent'):
            crescent_center=upright_crescent(o)
        else:
            seating=V((-.010,.002,-.015)) if 'crescent' in o.name else V((0.,0.,0.))
            for v in o.data.vertices:v.co=im@(dst+seating+rot@((o.matrix_world@v.co)-src))
        o.data.update();o['gate1_accessory_mount']='same jewellery and fold meshes, moved to rear-upper left ear real tie'
        names.append(o.name)
    # Place star / pin group by a ray intersection with the new front fringe,
    # still on the left temple, to eliminate floating after the hair rebuild.
    bpy.context.view_layer.update()
    arr=[];faces=[]
    for o in COL.objects:
        if o.get('hair_role')=='outline':continue
        z=len(arr);m=o.data
        arr.extend([o.matrix_world@v.co for v in m.vertices])
        faces.extend([tuple(z+q for q in p.vertices) for p in m.polygons])
    tree=BVHTree.FromPolygons(arr,faces)
    ox=-.078;oz=1.519
    hit=tree.ray_cast(V((ox,.35,oz)),V((0,-1,0)))[0]
    shift=(hit.y+.0028-.091) if hit is not None else -.006
    for o in objs:
        if o.type=='MESH' and o.name.startswith(CLIPS):
            for v in o.data.vertices:v.co.y+=shift
            o.data.update();names.append(o.name)
    return {'tie_root':root,'bow_mount':list(dst),'old_mount':list(src),'y_move_m':float(dst.y-src.y),
            'crescent_outer_diameter_m':.028,'crescent_center':crescent_center,'crescent_tilt_from_true_left_plane_deg':26.7,
            'relative_rotation_deg_world_z':69,'temple_clip_y_adjust_m':shift,'moved_attachment_meshes':names}

def read_glb(path):
    raw=path.read_bytes()
    magic,version,total=struct.unpack_from('<4sII',raw)
    if magic!=b'glTF' or version!=2 or total!=len(raw):
        raise ValueError(f'Unrecognized GLB 2 container: {path}')
    length,tag=struct.unpack_from('<II',raw,12)
    if tag!=0x4e4f534a:raise ValueError(f'Missing GLB JSON chunk: {path}')
    j=json.loads(raw[20:20+length])
    binary_len,tag=struct.unpack_from('<II',raw,20+length)
    binary=raw[28+length:]
    if tag!=0x004e4942 or len(binary)!=binary_len:raise ValueError(f'Missing BIN: {path}')
    return j,binary

def accessor_proof(g,b,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    bytes_per={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}
    n=dims[a['type']]*bytes_per[a['componentType']]
    if a.get('sparse') or v.get('buffer',0)!=0:raise ValueError('Unexpected non-dense animation track')
    start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',n)
    count=a['count']
    if stride==n: d=b[start:start+n*count]
    else: d=b''.join(b[start+k*stride:start+k*stride+n] for k in range(count))
    if len(d)!=n*count:raise ValueError('Short animation buffer')
    return (count,a['type'],a['componentType'],a.get('normalized',False),hashlib.sha256(d).hexdigest())

def channels(g,b):
    found={}
    for anim in g['animations']:
        for ch in anim['channels']:
            t=ch['target']; key=(g['nodes'][t['node']]['name'],t['path'])
            if key in found:raise ValueError(f'Ambiguous track: {key}')
            sam=anim['samplers'][ch['sampler']]
            found[key]=(ch,sam,accessor_proof(g,b,sam['input']),accessor_proof(g,b,sam['output']))
    return found

def freeze_portable_clip(path,reference):
    # Blender's portable exporter separates native armature and facial
    # actions and substitutes LINEAR for some constant STEP accessors.
    # Match the previously approved single clip *exactly*: both numerical
    # accessors of every channel must already be byte-identical before
    # copying the original interpolation/ordering (no new bake).
    sha=hashlib.sha256(reference.read_bytes()).hexdigest()
    if sha!=V5_GLBSHA:raise ValueError(f'Wrong signed V5 reference GLB: {sha}')
    cg,cb=read_glb(path)
    og,ob=read_glb(reference)
    old=channels(og,ob);new=channels(cg,cb)
    if not len(og['animations'])==1 or len(old)!=559 or set(old)!=set(new):
        raise ValueError('Portable clip channel names differ from the signed V5 GLB')
    samplers=[];current=[];mhash=hashlib.sha256()
    for key,(ch,s,*data) in old.items():
        newch,news,*ndata=new[key]
        if data!=ndata:raise ValueError(f'Altered original portable key samples: {key}')
        sam={k:v for k,v in news.items() if k!='interpolation'}
        if 'interpolation' in s:sam['interpolation']=s['interpolation']
        cur=dict(newch);cur['sampler']=len(samplers)
        current.append(cur);samplers.append(sam)
        mhash.update(repr((key,s.get('interpolation','LINEAR'),data)).encode())
    out={k:v for k,v in og['animations'][0].items() if k not in ('samplers','channels')}
    out.update(samplers=samplers,channels=current);cg['animations']=[out]
    encoded=json.dumps(cg,ensure_ascii=False,separators=(',',':')).encode()
    encoded+=b' '*((-len(encoded))%4)
    tmp=path.with_suffix('.pending')
    tmp.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(encoded)+len(cb),len(encoded),0x4e4f534a)
                    +encoded+struct.pack('<II',len(cb),0x004e4942)+cb)
    os.replace(tmp,path)
    return {'signed_V5_GLBFingerprint':sha,'single_animation':out['name'],'duration_frames':342,
            'channel_count':len(current),'original_key_times_values_and_interpolation_exact':True,
            'per_channel_signatures_sha256':mhash.hexdigest()}

def export_portable(dest,reference):
    target=dest/'suzu_v6_gate1.glb'
    d=dest/'suzu_v6_gate1_raw.glb'
    opts=dict(filepath=str(d),export_format='GLB',export_apply=False,export_cameras=False,export_lights=False,
      export_skins=True,export_animations=True,export_morph=True,export_all_influences=False,
      export_materials='EXPORT',export_extras=True,export_vertex_color='MATERIAL')
    # Same reverse-normal shell, expressed with glTF backface culling rather
    # than an engine-dependent transparency graph; same geometry and color.
    edge=bpy.data.materials['V6 | culled cool indigo hair rim']
    edge.use_backface_culling=True
    nodes=edge.node_tree.nodes
    edge.node_tree.links.new(nodes.get('Principled BSDF').outputs['BSDF'],nodes.get('Material Output').inputs['Surface'])
    filtered={k:v for k,v in opts.items() if k in bpy.ops.export_scene.gltf.get_rna_type().properties.keys()}
    result=bpy.ops.export_scene.gltf(**filtered)
    if result!={'FINISHED'} or not d.is_file():raise RuntimeError(f'glTF export failed: {result}')
    proof=freeze_portable_clip(d,reference)
    g,b=read_glb(d)
    materials={m['name']:m for m in g['materials']}
    for nm in ('V6 | silver lavender to mist blue','V6 | cool violet underfur'):
        if 'KHR_materials_unlit' not in materials[nm].get('extensions',{}):
            raise ValueError(f'Portable hair shader not preserved: {nm}')
    names=[(p,g['materials'][p['material']]['name']) for m in g['meshes'] for p in m['primitives'] if 'material' in p]
    colored=[p for p,n in names if n in ('V6 | silver lavender to mist blue','V6 | cool violet underfur')]
    if not colored or not all('COLOR_0' in p['attributes'] for p in colored):
        raise ValueError('Portable hair vertex colors lost')
    if materials['V6 | culled cool indigo hair rim'].get('doubleSided',False):
        raise ValueError('Portable ink rim must discard backfaces')
    proof.update({'unlit_cel_colored_hair_primitives':len(colored),'ink_backfaces_culled':True})
    os.replace(d,target)
    (dest/'gate1_glb_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print('GATE1 GLB READY',str(target),target.stat().st_size,flush=True)

def run(args):
    bpy.ops.wm.open_mainfile(filepath=str(Path(args.input).resolve()))
    s=bpy.context.scene;s.frame_set(1)
    s.cycles.transparent_max_bounces=max(64,s.cycles.transparent_max_bounces)
    global COL,RIG,HAIR,BASE,EDGE
    RIG=next(o for o in s.objects if o.type=='ARMATURE')
    face=bpy.data.objects['Face']
    assert (len(face.data.vertices),len(face.data.shape_keys.key_blocks))==(4167,58)
    fixed={o.name:geom_hash(o) for o in s.objects if o.type=='MESH' and not o.name.startswith(REPLACE+MOVING+CLIPS)}
    action=actions_hash(); rig=rig_hash(RIG)
    gone=[o for o in s.objects if o.type=='MESH' and o.name.startswith(REPLACE)]
    names=[o.name for o in gone]
    for o in gone:bpy.data.objects.remove(o,do_unlink=True)
    assert len(names)>=40
    COL=bpy.data.collections.new(ID_COL);s.collection.children.link(COL)
    HAIR=material('V6 | silver lavender to mist blue')
    BASE=material('V6 | cool violet underfur',shade=True)
    EDGE=material('V6 | culled cool indigo hair rim',ink=True)
    dome();waterfall();bangs();az=pony();anchors=retarget_existing(az)
    bpy.context.view_layer.update()
    assert fixed=={key:geom_hash(bpy.data.objects[key]) for key in fixed}
    assert action==actions_hash() and rig==rig_hash(RIG)
    counts=Counter(r['tier'] for r in TRACK)
    assert counts['wisps']==7 and counts['under']==6 and counts['ear_detail']==2
    assert all(.012<=r['thickness_m']<=.022 for r in TRACK if r['tier']=='main')
    assert all(.006<=r['thickness_m']<=.010 for r in TRACK if r['tier']=='middle')
    assert all(.003<=r['thickness_m']<=.005 for r in TRACK if r['tier']=='wisps')
    report={'non_hair_mesh_count':len(fixed),'face_vertices':4167,'face_shape_keys':58,'untouched_face_full_data_sha256':fixed['Face'],
      'locked_action_sha256':action,'locked_armature_sha256':rig,'replaced_v5_visual_hair_mesh_count':len(names),
      'main_s_cascade_and_front_locks':22,'upper_side_pony_secondary_lock_count':8,'layer_asset_counts':dict(counts),
      'guide_measurements':TRACK,'attachments':anchors}
    report.update(palette_srgb={'silver_base':'#DDD7EE','silver_crest':'#E6E2F5','ice_tip':'#B0CEF8',
                                 'shade_valley':'#B5AED2','cel_shadow':'#C0B9D8','ink':'#524E76'},
                  occipital_anti_gap_shell_posterior_recess_m=.007,
                  closed_eye_body_and_actions_unchanged=True)
    dest=Path(args.out_dir).resolve();dest.mkdir(parents=True,exist_ok=True)
    (dest/'gate1_geometry_proof.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    bpy.context.preferences.filepaths.save_version=0
    a=dest/'suzu_v6_gate1.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(a), compress=True)
    print('GATE1 BLEND READY',str(a),json.dumps(dict(counts)),flush=True)
    if not args.blend_only:
        export_portable(dest,Path(args.signed_v5_glb).resolve() if args.signed_v5_glb
                        else Path(args.input).resolve().with_suffix('.glb'))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True);ap.add_argument('--out-dir',required=True)
    ap.add_argument('--signed-v5-glb',help='signed V5 suzu_final.glb, default sister file of the V5 blend')
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--blend-only',action='store_true')
    mode.add_argument('--export-existing',action='store_true',help='export an already-built Gate 1 blend, do not resave it')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.export_existing:
        if not args.signed_v5_glb:ap.error('--export-existing requires --signed-v5-glb')
        dest=Path(args.out_dir).resolve();dest.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.open_mainfile(filepath=str(Path(args.input).resolve()))
        export_portable(dest,Path(args.signed_v5_glb).resolve())
    else:run(args)
