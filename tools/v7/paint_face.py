"""Repaint signed AliceChan face materials in their real UVs; never modify rig or eye shape."""
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image

TEX_SIZE=2048

def color(h):
    return np.array([int(h[i:i+2],16) for i in (0,2,4)],dtype=np.float32)/255

def s(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def mix(a,b,q):
    return a+np.asarray(q,dtype=np.float32)[...,None]*(b-a)

def png(where, a):
    Image.fromarray(np.rint(np.clip(a,0,1)*255).astype('uint8')).save(where,compress_level=8)

def pixels(image,sizing=None):
    if image.packed_file is None:
        raise ValueError(f'{image.name} must be packed in the Gate 2 source')
    im=Image.open(BytesIO(bytes(image.packed_file.data))).convert('RGBA')
    if sizing:im=im.resize(sizing,Image.Resampling.LANCZOS)
    return np.asarray(im,dtype=np.float32)/255.

def star(x,y,cx,cy,rx,ry):
    # Pinched four-point silhoutte with a crisp core and small soft surround.
    xx=np.abs((x-cx)/rx);yy=np.abs((y-cy)/ry)
    sig=np.sqrt(xx)+np.sqrt(yy)
    core=1-s((sig-.78)/.25)
    halo=np.exp(-2.9*(xx*xx+yy*yy))
    return core,halo

def oval(x,y,cx,cy,rx,ry,angle=0):
    xx=x-cx;yy=y-cy;c=np.cos(angle);t=np.sin(angle)
    r=np.hypot((c*xx+t*yy)/rx,(-t*xx+c*yy)/ry)
    return 1-s((r-.87)/.16)

def iris(im):
    original=pixels(im,(TEX_SIZE,TEX_SIZE))
    out=np.zeros_like(original)
    u=(np.arange(TEX_SIZE,dtype=np.float32)+.5)/TEX_SIZE
    v=1-u[:,None]
    for normal, uc in [('R',.25029),('L',.74971)]:
        cs=np.flatnonzero(np.abs(u-uc)<.123)
        x=(u[cs][None,:]-uc)/.1136;y=(v-.48791)/.255
        r=np.hypot(x,y);theta=np.arctan2(y,x)
        # Varied dark nights, not a bright radial magenta explosion.
        rgb=mix(color('1E1248'),color('3A2478'),s((.73-y)/1.26))
        rgb=rgb+np.zeros_like(x)[...,None]
        shade=s((y+.10+.12*x*x)/.82)
        rgb=mix(rgb,color('151031'),.58*shade)
        rgb=mix(rgb,color('524189'),.12*s((.18-y)/.46)*(1-s((r-.79)/.17)))
        # Warm crescent tilted gently under the pupil; its edge does not
        # cut across the iris as a flat yellow stripe.
        crescent=s((-y-.134+.16*x*x)/.48)
        gold=s((-y-.52)/.24)*(1-.47*s((np.abs(x)-.06)/.57))
        warm=mix(color('F4A261'),color('FFE89E'),gold)
        rgb=mix(rgb,mix(color('9B537A'),warm,.90),crescent*.94)
        starPool=np.exp(-((x/.36)**2+((y+.68)/.205)**2))
        rgb=mix(rgb,color('FFE89E'),.30*starPool*crescent)
        filaments=(np.sin(24*theta+6.4*r)+.46*np.sin(55*theta-10.5*r)+.32*np.sin(37*theta+2.4*r))/.1
        rgb=mix(rgb,color('FFF3C1'),.010*np.clip(filaments,0,6.9)*crescent*s((r-.40)/.29)*(1-s((r-.86)/.15)))
        rgb=mix(rgb,color('504080'),.20*s((.23-y)/.30)*s((y+.47)/.30)*(1-s((r-.81)/.16)))
        # Slightly converge both pupils in actual screen projection; the
        # duplicate painted islands have the same screen-U orientation.
        pupil_x=.040 if normal=='R' else -.040
        pr=np.hypot((x-pupil_x)/.309,(y+.013)/.389)
        pupil=(1-s((pr-.91)/.13))
        reflected=mix(color('201638'),color('4A345D'),s((.08-y)/.52)*.79)
        rgb=mix(rgb,reflected,pupil)
        rgb=mix(rgb,color('180E38'),s((r-.877)/.126)*.97)
        # Large crisp white reflection sits above-left in both unflipped eyes.
        main=oval(x,y,-.306,.411,.204,.143,-.35)
        rgb=mix(rgb,color('FFFFFF'),main)
        rgb=mix(rgb,color('F7EEFF'),oval(x,y,-.126,.248,.045,.046))
        for dx,dy,wx,wy in [(.51,-.42,.078,.055),(.65,-.31,.043,.035)]:
            rgb=mix(rgb,color('FFFAF8'),oval(x,y,dx,dy,wx,wy,-.29))
        for cx,cy,rx,ry,hue,core in [
            (.02,-.653,.178,.215,'FFE2A5','FFF6D3'),
            (.46,.325,.082,.104,'E8A75F','FFD792')]:
            shape,halo=star(x,y,cx,cy,rx,ry)
            rgb=mix(rgb,color(hue),.39*halo)
            rgb=mix(rgb,color(core),shape)
        # Keep Gate2 atlas alpha exactly at its transport resolution.
        out[:,cs,:3]=rgb
        out[:,cs,3]=original[:,cs,3]
    return out

def face_white(image, face):
    src=pixels(image,(1536,768));h,w=src.shape[:2]
    mesh=face.data;uv=mesh.uv_layers.active.data
    uv_world=np.asarray([[*uv[l].uv,(face.matrix_world@mesh.vertices[mesh.loops[l].vertex_index].co).z] 
                        for p in mesh.polygons if p.material_index==4 for l in p.loop_indices])
    a=np.linalg.lstsq(np.c_[uv_world[:,:2],np.ones(len(uv_world))],uv_world[:,2],rcond=None)[0]
    uu=(np.arange(w,dtype=np.float32)+.5)/w;vv=1-(np.arange(h,dtype=np.float32)[:,None]+.5)/h
    z=a[0]*uu[None,:]+a[1]*vv+a[2]
    # The raw native UV map must be calibrated to the *evaluated*
    # eyelid, not raw rest Z: the signed face armature folds its upper rim.
    # Blade reaches closest sclera underneath the outer wing at V=.51;
    # inner-to-crown samples increase to V=.57. No alpha is involved.
    island_u=np.where(uu[None,:]<.5,.25,.75)
    sidewall=s((np.abs(uu[None,:]-island_u)-.061)/.110)
    q=s((vv-(.38975-.014*sidewall))/.18225)
    rgb=mix(color('FFFFFF'),color('C8C6DC'),q)
    src[:,:,:3]=rgb
    return src,a.tolist()

def linework(image,role):
    src=pixels(image)
    h,w=src.shape[:2]
    x=(np.arange(w,dtype=np.float32)[None,:]+.5)/w
    y=(np.arange(h,dtype=np.float32)[:,None]+.5)/h
    if role==5:
        dst=mix(color('8A7895'),color('ADA0B8'),s((.52-y)/.19)+0*x)
        src[:,:,3]*=.89
    elif role==6:
        dst=mix(color('331B26'),color('5A3C54'),.29*s((.65-y)/.24)+0*x)
        src[:,:,3]*=.93
    else:
        crease=s((.345-y)/.119)
        center=np.exp(-(((x-np.where(x<.5,.247,.753))/.126)**2))
        lit=center*np.exp(-(((y-.415)/.049)**2))*(1-crease)
        dst=mix(color('331B26'),color('937BAC'),.225*lit)
        dst=mix(dst,color('AD807D'),.79*crease)
        src[:,:,3]*=1-.59*crease
    src[:,:,:3]=dst
    return src

def skin_lookup(o):
    mesh=o.data;mesh.calc_loop_triangles()
    ids=np.array([tuple(o.matrix_world@v.co) for v in mesh.vertices])
    uv=mesh.uv_layers.active.data
    ts=[t for t in mesh.loop_triangles if mesh.polygons[t.polygon_index].material_index==3]
    p=np.array([[ids[k] for k in t.vertices] for t in ts],np.float64)
    q=np.array([[tuple(uv[k].uv) for k in t.loops] for t in ts],np.float64)
    a=p[:,0];b=p[:,1]-a;c=p[:,2]-a
    den=b[:,0]*c[:,2]-b[:,2]*c[:,0];good=np.abs(den)>1.e-14
    def get(x,z):
        xx=x-a[:,0];zz=z-a[:,2]
        m=np.divide(xx*c[:,2]-zz*c[:,0],den,where=good,out=np.zeros(len(den)))
        n=np.divide(zz*b[:,0]-xx*b[:,2],den,where=good,out=np.zeros(len(den)))
        hit=np.flatnonzero(good&(m>=-1.e-7)&(n>=-1.e-7)&(m+n<=1+1.e-7))
        if not hit.size: raise ValueError(('Point outside native skin',x,z))
        k=hit[np.argmax((a[:,1]+m*b[:,1]+n*c[:,1])[hit])]
        return q[k,0]*(1-m[k]-n[k])+q[k,1]*m[k]+q[k,2]*n[k]
    return get

def skin(image,face):
    src=pixels(image);h,w=src.shape[:2]
    uu=(np.arange(w,dtype=np.float32)+.5)/w
    vv=1-(np.arange(h,dtype=np.float32)+.5)/h
    get=skin_lookup(face);features=[]
    def band(x,z,rx,rz,tint,strength):
        pp=get(x,z);ex=.0008;ez=min(.0008,rz*.56)
        J=np.stack(((get(x+ex,z)-get(x-ex,z))/(2*ex),(get(x,z+ez)-get(x,z-ez))/(2*ez)),axis=1)
        K=np.linalg.inv(J);lim=3.4*(np.abs(J)@np.array([rx,rz]));ix=np.flatnonzero(np.abs(uu-pp[0])<lim[0]);iy=np.flatnonzero(np.abs(vv-pp[1])<lim[1])
        X,Y=np.meshgrid(uu[ix]-pp[0],vv[iy]-pp[1]);Xr=(K[0,0]*X+K[0,1]*Y)/rx;Yr=(K[1,0]*X+K[1,1]*Y)/rz
        coeff=strength*np.exp(-.80*(Xr*Xr+Yr*Yr))
        src[iy[:,None],ix,:3]=mix(src[iy[:,None],ix,:3],color(tint),coeff)
        features.append({'surface_xz_m':[float(x),float(z)],'native_uv':pp.tolist(),'radius_m':[rx,rz],'tint':tint,'opacity':strength})
    for side in (-1,1):
        band(side*.0478,1.4165,.0156,.00325,'F8ADA7',.195)
        band(side*.0380,1.420,.0094,.00225,'F8B9AC',.101)
    # Trace the existing mouth contact line in the neutral basis; smile
    # geometry transports its paint, never rescale the native mouth.
    band(0.,1.38042,.0089,.00121,'E69FA4',.28)
    for f in np.linspace(-1,1,17):
        band(.0103*f,1.38225+.00052*abs(f)**1.55,.00105,.000405,'A2616C',.45+.055*abs(f))
    band(.0,1.38142,.0048,.00054,'FFCECA',.19)
    return src,features

def bake(face,scratch):
    scratch=Path(scratch);scratch.mkdir(parents=True,exist_ok=True)
    roles={i:next(n for n in face.data.materials[i].node_tree.nodes if n.type=='TEX_IMAGE' and n.image) for i in range(8)}
    repl={1:('V7_night_iris_RGBA_2K.png',iris(roles[1].image)),
          2:('V7_no_duplicated_glints.png',np.zeros((16,16,4),np.float32))}
    wh,fit=face_white(roles[4].image,face)
    st,features=skin(roles[3].image,face)
    repl[3]=('V7_high_blush_and_rose_lips.png',st)
    repl[4]=('V7_sclera_top_lid_shadow.png',wh)
    for i,filename in ((5,'V7_soft_silver_brow.png'),(6,'V7_warm_small_lash.png'),(7,'V7_warm_upper_lash.png')):
        repl[i]=(filename,linework(roles[i].image,i))
    rows=[]
    import bpy,hashlib
    for i,(filename,array) in repl.items():
        p=scratch/filename;png(p,array);n=roles[i];old=n.image.name
        n.image=bpy.data.images.load(str(p),check_existing=False)
        n.image.colorspace_settings.name='sRGB';n.image.pack()
        n.image.filepath='//'+filename
        rows.append({'material_index':i,'material':face.data.materials[i].name,'original':old,
          'new':filename,'native_texture_dimensions':list(n.image.size),'packed_sha256':hashlib.sha256(bytes(n.image.packed_file.data)).hexdigest(),
          'texture_bytes':p.stat().st_size})
    return {'repaint':rows,'skin_placement':features,'sclera_uv_fit_u_v_1_to_real_Z_m':fit,
       'iris_island_anatomical_R_L_u_center':[.25029,.74971],
       'iris_upper_left_white_real_diameter_fraction':.204,
       'legacy_highlight_policy':'Retain role2 mesh/morphs, replace its old overlay art with fully transparent data. New optic reflections are painted into the always physical role1 iris; role1 iris and role4 whites are never alpha-keyed to expression.'}
