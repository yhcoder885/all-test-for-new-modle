"""Native-Alice UV double-eye artwork, literal 2048 x 2048 sRGB/straight alpha."""
import math, struct, zlib
from pathlib import Path
import numpy as np

SIZE=2048

def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3.-2.*x)

def color(hex):
    return np.array([int(hex[i:i+2],16)/255 for i in (0,2,4)],dtype=np.float32)

def lerp(a,b,t):
    return a+(b-a)*t[...,None]

def png(path,a):
    """Portable, stable true RGBA PNG (no Blender color-transform during bake)."""
    a=np.ascontiguousarray(np.clip(np.rint(a*255),0,255).astype(np.uint8) if a.dtype!=np.uint8 else a)
    assert a.ndim==3 and a.shape[2]==4
    h,w,_=a.shape
    payload=bytearray((w*4+1)*h)
    mv=memoryview(payload)
    for y in range(h):
        # Sub predictor: always byte-identical using the same zlib version.
        k=y*(w*4+1);payload[k]=1
        row=a[y]
        x=bytearray(row.tobytes());x[4:]=np.subtract(row[1:],row[:-1],dtype=np.uint8).tobytes()
        mv[k+1:k+1+w*4]=x
    def chunk(name,data):
        return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    b=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))
    b+=chunk(b'sRGB',bytes([0]))+chunk(b'IDAT',zlib.compress(payload,7))+chunk(b'IEND',b'')
    Path(path).write_bytes(b)

def iris_paint(x,y,seed=0):
    """Part-by-part painted design. x/y are native per-island UV coordinates."""
    r=np.sqrt(x*x+y*y)
    t=np.arctan2(y,x)
    k=smooth((y+.32)/.95)
    field=lerp(color('8256D8'),color('5B34B5'),k)
    field=lerp(field,color('2F1A62'),smooth((y-.18)/.61)*.44)
    # Radial crystal cuts with restrained broken rhythms, not stochastic noise.
    cuts=.46*np.sin(33*t+2.4*np.sin(t*7)+3.7*(.5-r)+seed)+.28*np.sin(57*t+1.8*np.sin(t*12))+.26*np.cos(78*t+12*r)
    flutes=smooth((cuts+.15)/.95)*smooth((r-.34)/.29)*(1-smooth((r-.89)/.10))
    field=lerp(field,color('B4A0FE'),flutes*(.23+.16*smooth(-y+.11)))
    faint_rings=(.50+.50*np.cos(60*(r+.018*np.cos(t*8))))**8
    field=lerp(field,color('B28CEE'),faint_rings*.092*smooth((r-.44)/.28)*(1-smooth((r-.91)/.07)))
    shadow=smooth((y-(.255+.17*x*x))/.31)
    deep=lerp(color('482475'),color('1E0C44'),smooth((y-.44)/.245))
    field=lerp(field,deep,shadow*.97)
    # Rose interface followed by genuine curved lower gold: center retains
    # dark pupil and the two sloping horns fringe its lower quadrants.
    base_minus=-y
    rose=smooth((base_minus-.132+.09*np.sin(t*2+.07))/.275)
    field=lerp(field,color('F4A27D'),rose*.53)
    moon=smooth((base_minus-.337+.38*np.abs(x)**2.15)/.346)
    hue=lerp(color('F9A649'),color('FFD54F'),smooth((base_minus-.32)/.35))
    sheen=(.18+.53*smooth((base_minus-.56)/.36)+.22*flutes)*(1-smooth((r-.942)/.055))
    hue=lerp(hue,color('FFF7C4'),np.clip(sheen,0,.88))
    field=lerp(field,hue,moon*.98)
    gold_band=np.exp(-((r-(.820+.044*np.cos(t*3.0)))/.047)**2)
    field=lerp(field,color('FFF3B2'),gold_band*moon*.23)
    # Near-black purple limb ring stays fine enough not to make a doll eye.
    ring=smooth((r-.938)/.058)
    field=lerp(field,lerp(color('1C0B42'),color('5C3C93'),smooth((-y-.17)/.85)),ring*.87)
    p=np.sqrt((x/.401)**2+((y-.011)/.450)**2)
    iris_inner=np.exp(-((p-1.015)/.073)**2)*(1-smooth((y-.13)/.46))
    field=lerp(field,color('C08CFC'),iris_inner*.34)
    pcol=lerp(color('2B1758'),color('623A99'),smooth((-y+.068)/.58)*.43+np.exp(-((x+.10)**2+(y+.16)**2)/.22)*.12)
    field=lerp(field,pcol,1-smooth((p-.946)/.090))
    alpha=np.clip((1.001-r)*342.,0.,1.)
    return np.dstack((field,alpha))

def highlights(x,y):
    h,w=x.shape
    a=np.zeros((h,w,4),dtype=np.float32)
    def over(hex,k):
        c=color(hex);k=np.clip(k,0,1)
        dst=a[:,:,3].copy();out=k+dst*(1-k)
        a[:,:,:3]=np.divide(c*k[...,None]+a[:,:,:3]*(dst*(1-k))[...,None],np.maximum(out,1e-12)[...,None])
        a[:,:,3]=out
    def ell(s,t,w,h,tilt=0,edge=.026):
        u=x-s;v=y-t;c=math.cos(tilt);q=math.sin(tilt)
        d=np.sqrt(((c*u-q*v)/w)**2+((q*u+c*v)/h)**2)
        return 1-smooth((d-(1-edge))/(2*edge))
    # Blue-violet reflected haze stays under the three optically separate sparks.
    over('F8E5FF',ell(-.294,.514,.216,.205,.28,.53)*.17)
    over('FFFFFF',ell(-.294,.501,.177,.164,.38,.067)*.99)
    over('FFE6FF',ell(-.376,.433,.058,.034,.29,.145)*.70)
    radx=(x-.378)/.226
    rady=(y-.302)/.268
    d=np.abs(radx)**.57+np.abs(rady)**.57
    over('FFD98E',(1-smooth((d-.63)/.57))*.34)
    over('FFE9AD',1-smooth((d-.96)/.086))
    slim=(np.abs(radx)/.62)**.56+(np.abs(rady)/.68)**.56
    over('FFFDF8',1-smooth((slim-.91)/.14))
    over('FFF1E2',ell(.527,-.475,.049,.057,.22,.15)*.88)
    # Few intentional points and four warm facets. Not a starry glitter wallpaper.
    for i,(cx,cy,r,v) in enumerate([(-.42,-.61,.026,.74),(-.25,-.817,.022,.68),(.055,-.71,.030,.83),
                                     (.239,-.83,.021,.64),(.416,-.658,.019,.61),(-.604,-.376,.020,.53),
                                     (.573,.052,.028,.59),(.10,.616,.014,.41)]):
        over('FFF7C4',ell(cx,cy,r*(1.33 if i%2==0 else .9),r,.3,.23)*v)
    return a

def bake(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    base=np.zeros((SIZE,SIZE,4),np.float32);hi=np.zeros_like(base)
    coords=(np.arange(SIZE,dtype=np.float32)+.5)/SIZE
    # These positions are sampled from the exact two Gate2 EyeIris UV
    # islands: U[.133264,.36731] / U[.63269,.866736]; V[.22624,.74958].
    # The center Y uses the native eye center, with no remap of Face UV loops.
    for u0,phase in ((.250244,0),(.749756,.12)):
        cols=np.where(np.abs(coords-u0)<.119)[0]
        rows=np.where(np.abs((1-coords)-.4880)<.267)[0]
        X,Y=np.meshgrid((coords[cols]-u0)/.1140,((1-coords[rows])-.4880)/.2561)
        region=np.ix_(rows,cols)
        h=highlights(X,Y)
        b=iris_paint(X,Y,phase)
        h[...,3]*=b[...,3]
        base[region]=b;hi[region]=h
    alpha=hi[:,:,3:4]
    combined=np.concatenate([base[:,:,:3]*(1-alpha)+hi[:,:,:3]*alpha,base[:,:,3:4]],axis=-1)
    png(out/'EyeIris_UV_2K.png',base)
    png(out/'EyeHighlight_UV_2K.png',hi)
    png(out/'EyeIris_complete_2K.png',combined)
    return out/'EyeIris_UV_2K.png',out/'EyeHighlight_UV_2K.png',out/'EyeIris_complete_2K.png'
