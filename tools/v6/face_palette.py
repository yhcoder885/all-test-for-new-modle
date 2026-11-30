"""Paint the original cap, whites, lashes, and brow UVs. No face geometry edits."""
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
from iris_atlas import color, lerp, png, smooth

SZ=2048

def tex(m):
    return next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE')

def pixels(image):
    assert image.packed_file
    return Image.open(BytesIO(image.packed_file.data)).convert('RGBA')

def shader_masks(d,roles):
    for mid,name,expand in ((6,'FaceEyelash',5),(7,'FaceEyeline',3),(5,'FaceBrow',1)):
        src=pixels(roles[mid]);w,h=src.size
        a=src.getchannel('A')
        matte=np.asarray(a.resize((SZ,SZ),Image.Resampling.LANCZOS),np.float32)/255.
        if expand>1:
            b=a.filter(ImageFilter.MaxFilter(expand))
            fat=np.asarray(b.resize((SZ,SZ),Image.Resampling.LANCZOS),np.float32)/255.
            matte=np.maximum(matte,(.63 if mid==6 else .55)*fat+(.37 if mid==6 else .45)*matte)
        y=(np.arange(SZ,dtype=np.float32)[:,None]+.5)/SZ
        uvx=(np.arange(SZ,dtype=np.float32)[None,:]+.5)/SZ
        if mid==5:
            rgb=lerp(color('57384E'),color('91607D'),smooth((y-.42)/.18)*.41+uvx*0)
            matte*=.865
        elif mid==6:
            rgb=lerp(color('2A1128'),color('693853'),(smooth((.63-y)/.24)*.29+uvx*0))
        else:
            # In the native alpha map the isolated high rows are the
            # double-lid; reserve deep mulberry for the actual lash line.
            crease=smooth((.34-y)/.135)
            rgb=lerp(color('2A1128'),color('9E647C'),crease*.87+uvx*0)
            matte*=1-.28*crease
        path=d/(name+'_UV_2K.png')
        png(path,np.dstack((rgb,matte)));yield mid,path

def xy_uv(ov,ids,coords):
    """View ray in +Y along the actual old triangulated Face skin UVs."""
    o=ov.data;o.calc_loop_triangles()
    I=np.asarray(ids)
    ts=[t for t in o.loop_triangles if o.polygons[t.polygon_index].material_index==3]
    v=np.array([[I[k] for k in t.vertices] for t in ts],dtype=np.float64)
    uv=np.array([[tuple(o.uv_layers.active.data[k].uv) for k in t.loops]for t in ts],dtype=np.float64)
    v0=v[:,0];e1=v[:,1]-v0;e2=v[:,2]-v0
    den=e1[:,0]*e2[:,2]-e1[:,2]*e2[:,0]
    def at(x,z):
        xx=x-v0[:,0];zz=z-v0[:,2];safe=np.abs(den)>1e-14
        a=np.divide(xx*e2[:,2]-zz*e2[:,0],den,out=np.zeros(len(den)),where=safe)
        b=np.divide(zz*e1[:,0]-xx*e1[:,2],den,out=np.zeros(len(den)),where=safe)
        hits=np.where(safe&(a>=-1e-7)&(b>=-1e-7)&(a+b<=1+1e-7))[0]
        if not len(hits):raise ValueError(f'Face atlas projection outside physical triangles {x}/{z}')
        j=int(hits[np.argmax((v0[:,1]+a*e1[:,1]+b*e2[:,1])[hits])])
        return (uv[j,0]*(1-a[j]-b[j])+uv[j,1]*a[j]+uv[j,2]*b[j])
    return at

def face_skin(d,role,v):
    # Color maps existing 3D surface points back through their own baked UVs.
    src=pixels(tex(role.data.materials[3]))
    a=np.asarray(src.resize((SZ,SZ),Image.Resampling.LANCZOS),np.float32)/255.
    at=xy_uv(role,v,None);XX=(np.arange(SZ,dtype=np.float32)+.5)/SZ
    patches=[]
    def add(x,z,rx,rz,tint,strength):
        u=at(x,z);eps=.0014;ez=min(eps,rz*.40)
        jac=np.stack([(at(x+eps,z)-at(x-eps,z))/(2*eps),(at(x,z+ez)-at(x,z-ez))/(2*ez)],axis=1)
        i=np.linalg.inv(jac)
        uvlimit=3*(np.abs(jac)@np.array([rx,rz]))
        X=np.where(np.abs(XX-u[0])<min(.30,uvlimit[0]))[0]
        Y=np.where(np.abs((1-XX)-u[1])<min(.30,uvlimit[1]))[0]
        U,V=np.meshgrid(XX[X]-u[0],1-XX[Y]-u[1])
        qx=(i[0,0]*U+i[0,1]*V)/rx
        qz=(i[1,0]*U+i[1,1]*V)/rz
        k=strength*np.exp(-(qx*qx+qz*qz)*.72)
        part=np.ix_(Y,X)
        a[part[0],part[1],:3]=lerp(a[part[0],part[1],:3],color(tint),k)
        patches.append({'rest_world_XZ_m':[x,z],'native_center_UV':u.tolist(),'radii_m':[rx,rz],
                        'srgb_color':tint,'alpha_max':strength})
    for sg in [-1,1]:
        add(sg*.055,1.407,.018,.0104,'F4A298',.34)
        add(sg*.062,1.463,.014,.0061,'F8BEAF',.164)
        add(sg*.011,1.3857,.0037,.0018,'B96773',.152)
    add(0.,1.41165,.0029,.00225,'FFF7ED',.67)
    add(0.,1.4092,.0024,.00148,'E9A2A2',.13)
    add(0.,1.38082,.0094,.0027,'F8ADB3',.195)
    add(0.,1.38172,.0041,.00088,'FFE8D8',.24)
    # Fine warm pigment kisses the real lower lip border; the corners arc
    # gently upward in this atlas, no nose or mouth key is ever modified.
    for f in np.linspace(-1.,1.,13):
        x=.0119*float(f)
        z=1.38238+.00047*abs(float(f))**1.73
        add(x,z,.00117,.00042,'8F4C54',.215+.05*abs(float(f)))
    p=d/'Face_00_SKIN_UV_2K.png';png(p,a)
    return p,patches

def whites(d,role):
    im=pixels(role)
    pix=np.asarray(im.resize((SZ,SZ),Image.Resampling.LANCZOS),np.float32)/255.
    signal=np.dot(pix[:,:,:3],np.array([.31,.62,.07],np.float32))
    w=smooth((.935-signal)/.43)
    c=lerp(color('FFFCFF'),color('B69CB9'),.68*w)
    p=d/'EyeWhite_UV_2K.png'
    png(p,np.dstack((c,pix[:,:,3])))
    return p

def paint(d, o, v):
    d=Path(d);mt=o.data.materials
    src={i:tex(mt[i]) for i in (3,4,5,6,7)}
    by={i:src[i].name for i in src}
    parts=list(shader_masks(d,src))
    parts.append((4,whites(d,src[4])))
    p,q=face_skin(d,o,v)
    parts.append((3,p))
    return [(i,b,by[i]) for i,b in parts],q
