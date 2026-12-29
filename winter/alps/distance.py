"""两条远峰轮廓。极坐标射线穿过实测地形，逐点判遮挡。
距表盘最近的整片山脊和丘陵在 bed.py 构建。此处只负责山谷远处的空气和透过山隙的后景。"""
from valley import *
from bed import png,smooth
W,H=4096,208
A=np.arange(W,dtype=np.float32)*np.float32(np.pi*2/W)
def sweep(heights,a,dmin,dmax,mag,out,alpha):
    # 压缩到间隔不同的两组视差层。分辨率对应室内极窄视角的可见范围。
    d=np.linspace(dmin,dmax,448,dtype='float32')[:,None]
    ground=local(heights,np.sin(a)*d,np.cos(a)*d)
    step=np.gradient(d,axis=0)
    # 同一侧角点共享相同纹素，避免过零接缝。
    u=(np.roll(ground,-1,axis=1)-np.roll(ground,1,axis=1))*.5/((np.pi*2/W)*d)
    v=np.gradient(ground,axis=0)/step
    xSlope=u*np.cos(a)+v*np.sin(a)
    zSlope=-u*np.sin(a)+v*np.cos(a)
    slope=np.sqrt(u*u+v*v)
    direct=np.clip((.28114*xSlope+.879*zSlope+.3866)/np.sqrt(1.+slope**2),0.,1.)
    high=gaussian_filter(ground,[1.,.88],mode=('nearest','wrap'))
    low=gaussian_filter(ground,[5.,5.],mode=('nearest','wrap'))
    exposed=np.clip((high-low)*.021,-1.,1.)
    snow=smooth((.944-.39*exposed-slope)/.628)*smooth((ground-1124.)/1744.)
    sunFacing=(.248+.311*direct)*(.742+.253*exposed)
    gray=np.clip(.109+.189*exposed+.452*snow+sunFacing,.062,1.)
    # 保留每条射线首先看见的山坡。高度和浓度独立，双倍上采样后缩小消除极细轮廓抖动。
    y=(ground-623.+.06*(d-dmin))*(mag*27000./(d+27000.))
    y+=(1.781+.48*np.sin(7*A))*(d-dmin)/(dmax-dmin)
    y+=3.61*(1.+np.sin(A*6.+2.4))*.34
    # 径向分段压进玻璃边缘，按真实表面不同朝向照明。首条剖面要从视野下方进入。
    w=smooth((d-dmin)/(dmax-dmin)*2.97)
    y=(-3.447+2.668*np.cos(A*5.-1.36))*(1.-w)+w*y
    y+=np.clip(high-low,-12.,13.)*.015*smooth((d-dmin)/3978.)
    y=np.clip(y*.0302+.096,0.,1.)*2.*H
    result=np.zeros((2*H,W),dtype='u1')
    h=np.full((W,),-1,dtype='i4')
    x=np.arange(W)
    for k in range(len(d)):
        top=np.floor(y[k]).astype('i4')
        # 固定列上的后坡只填尚未被遮挡的像素。
        for j in range(min(H*2,int(np.max(top-h)))):
            active=(h<top)&(h<2*H-1)
            if not np.any(active):break
            cols=x[active]
            h[active]+=1
            result[h[active],cols]=(69.+184.*gray[k,cols]).astype('u1')
    alpha[:]=np.rint((result>0).reshape(H,2,W).mean(axis=1)*255.).astype("u1")
    out[:]=np.clip(np.rint(result.reshape(H,2,W).mean(axis=1)),0,255).astype('u1')
    print('远景剖面',dmin,dmax,'峰高度',(np.max(y,0)[::256]*17/H-2.72).round(1))
def make(src,dest):
    terrain=load(src)
    tex=np.zeros((H,W,4),dtype='u1')
    sweep(terrain,A-.268,13700.,23727.,.0076,tex[:,:,0],tex[:,:,2])
    sweep(terrain,A-.211,23670.,39514.,.0143,tex[:,:,1],tex[:,:,3])
    tex[:,:,3]=(tex[:,:,3]//2)+128
    png(Path(dest)/'horizon.png',tex)
if __name__=='__main__':make(sys.argv[1],ROOT/'assets/alps')
