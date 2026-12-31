"""Synthesize contacts, moving grains, weather pressure and air bubbles."""
from acoustics import *

def hit(d,start,end,grit=.28,attack=.017,decay=4.,pulse=1.):
    # Irregular pressure transient with the pitched component buried in noise.
    t=tgrid(d)
    k=(start-end)*.087*(1-np.exp(-t/.087))
    a=tone(1,end*t+k+.016*drift(d,16,1))
    x=nse(d,max(26,end-.44*start),1.47*start,1,3)
    y=nse(d,110,2500)*np.exp(-t*9)
    contour=ramp(t,0,attack)*np.exp(-decay*t/d)
    return (pulse*a*.39+.61*x+grit*y)*contour

def ring(t,hz,decay,detune=0,ph=0):
    return tone(hz,t+detune*t*t,ph)*np.exp(-t/decay)

def heel(seed,weight):
    rng=np.random.default_rng(seed)
    t=tgrid(.34)
    q=.9+.2*rng.random()
    x=.78*ring(t,(87+9*weight)*q,.058)+.44*ring(t,168*q,.044)+.13*ring(t,391*q,.019)
    x+=.24*nse(.34,50,210)*np.exp(-21*t)+.081*nse(.34,640,3700)*np.exp(-88*t)
    return x*ramp(t,0,.003)

def plank_stress(d,lo=125):
    a=np.zeros(at(d),'f')
    t=tgrid(.055)
    u=U(.1,.47)
    while u<1.:
        f=lo*(1.+.73*np.sin(u*3)+.1*U(-1,1)+.62*u)
        e=np.exp(-t*(108+U(-33,26)))
        ir=(tone(f,t)+.63*tone(2.81*f,t)+.13*tone(4.38*f,t))*e
        at1=at(u*d)
        seg=a[at1:at1+len(ir)]
        seg+=ir[:len(seg)]*U(.13,1)
        u+=U(.005,.017)+.036*(u-.72)**2
    return a*ramp(tgrid(d),0,d*.61)*ramp(tgrid(d),d,d*.73)

def splinter(d,rate=17):
    x=np.zeros(at(d),'f')
    for _ in range(int(rate*d)):
        i=int(U()*len(x))
        t=tgrid(U(.006,.083))
        f=U(330,3600)
        w=ring(t,f,U(.0013,.0067),U(.011,.04))+.73*ring(t,2.21*f,.0016)
        a=x[i:i+len(w)]
        a+=w[:len(a)]*U(.4,1)**3
    return band(x,130)

def droplets(d,count,under=False,close=1,grit=False):
    """Random sizes and bubble compression. Duration follows the bubble radius."""
    n=at(d)
    buf=np.zeros((n,2),'f')
    if under:
        rlo,rhi=.00074,.0051
    else:
        rlo,rhi=.00043,.00147
    for i in range(count):
        k=U(0,1)
        ray=rlo*(rhi/rlo)**(k**1.23)
        f=3.268/ray
        a=1/(.00184+ray*U(3.62,8.31))
        if under:a*=3.52
        t=tgrid(min(.16,5.1/a))
        phase=f*t+f*U(.018,.085)*t*(1.-np.exp(-t*a))
        hit=(.89*tone(1,phase)+.227*tone(1.88,phase))*np.exp(-t*a)
        hit+=R.standard_normal(len(t),dtype='f')*np.exp(-t*a*(5.1 if under else 2.2))*(.48 if under else 1.23)
        if under:
            flutter=R.standard_normal(len(t),dtype='f')
            flutter=(np.roll(flutter,1)+2*flutter+np.roll(flutter,-1))*.3841
            hit=hit*.63+.63*flutter*np.exp(-t*a*.783)
        if grit:hit*=.78*np.exp(-t*841)
        res=hit*(.08+.91*k)*(.36+.64*U(0,1)**3)*ramp(t,0,.00016 if not under else .0013)
        p=U(-1,1)*close
        start=int(n*U(.001,.99))
        s=buf[start:start+len(hit)]
        s[:,0]+=res[:len(s)]*np.sqrt(1-p)
        s[:,1]+=res[:len(s)]*np.sqrt(1+p)
    return buf

def sand(d,n=6000):
    # Distributed dry impacts, mostly sub-5 ms, collected into moving patches.
    x=np.zeros((at(d),2),'f')
    k=R.integers(0,len(x),n)
    amp=R.uniform(-1,1,n)**5
    pan=R.uniform(-.98,.98,n)
    x[k,0]=amp*np.sqrt(1-pan)
    x[k,1]=amp*np.sqrt(1+pan)
    x=band(x,1700,15200)
    for freq,q in [(2355,4.7),(3891,6),(5782,6),(6181,9),(8790,5)]:
        b,a=sig.iirpeak(freq,q,SR)
        x+=sig.lfilter(b,a,x,axis=0).astype('f')*.89
    return x*db(drift(d,7.9,12))[:,None]

def whip(d,lo,hi,dir=1):
    t=tgrid(d);u=t/d
    a=nse(d,lo,hi)
    x=ramp(u,.03,.53)*ramp(u,1,.595)
    x*=db(drift(d,11,4))
    angle=np.tanh((u-.54)*5.17)*dir
    return stereo(a*x,angle)

def bedroll(d,strength=1.0):
    t=tgrid(d)
    base=nse(d,30,78)
    base+=.63*nse(d,60,158)
    base+=.031*nse(d,169,667)
    return base*db(strength*(drift(d,.86,3)+drift(d,3.7,2.8)))

def rush(d,tilt=1):
    # Airborne crest, top end collapses ahead of the thud.
    t=tgrid(d)
    u=t/d
    sub=air(d,38,314,.21)
    layer=air(d,160,1100,.67)
    veil=air(d,670,4100,.71)
    hiss=air(d,1750,13500,.91)
    p=ramp(u,.01,.49)*ramp(u,1,.62)
    q=ramp(u,.25,.65)*ramp(u,1,.819)
    a=(sub*.7+.32*layer)*p[:,None]+(.23*veil+.13*tilt*hiss)*q[:,None]
    return a*db(drift(d,4.65,2.92))[:,None]

def steel(d,base):
    t=tgrid(d)
    x=np.zeros(len(t),'f')
    for f,m,g in [(1,1,.31),(1.52,.24,.18),(2.79,.42,.44),(4.11,.05,.16),(7.21,.08,.29),(10.1,.05,.23)]:
        x+=m*ring(t,base*f,d*g,U(-.00043,.000054),U(-2,2))
    return x*ramp(t,0,.0021)

def grains(d):
    a=air(d,1920,13200,.9,3)
    t=tgrid(d)
    sweep=ramp(t,0,d*.37)*ramp(t,d,d*.58)
    return a*(sweep*db(drift(d,9,8)))[:,None]

