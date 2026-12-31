"""48 kHz stereo effects stage for Hollow Weather.
Levels throughout are dBFS at the source before bus automation and mastering.
The angle parameter is -1 on the listener's left and +1 on the right.
"""
from pathlib import Path
import os, json, math, re, subprocess as sp
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy import signal as sig, ndimage
from functools import lru_cache
from shoot import ROOT, OUT, length

SR=48000
R=np.random.default_rng(3675179)
U=R.uniform
tau=2*np.pi

def at(t):
    return round(t*SR)
def tgrid(d):
    return np.arange(at(d),dtype='f')*(1/SR)
def db(n):
    return 10.0**(np.asarray(n,dtype='f')*.05)
def peak(a):
    return 20*np.log10(1.e-11+np.max(np.abs(a)))
def rms(a):
    return 10*np.log10(1.e-15+np.mean(a*a,dtype=np.float64))
def tone(f,t,ph=0):
    return np.sin(tau*f*t+ph)
def window(n):
    return .5-.5*np.cos(np.pi*np.linspace(0,1,n,dtype='f'))
def ramp(x,L,R):
    u=np.clip((x-L)/(R-L),0,1)
    return u*u*(3-2*u)
def cut(x,attack=.01,release=.06):
    y=x.copy()
    if attack:
        a=min(at(attack),len(y))
        y[:a]*=window(a).reshape(y[:a].shape[:1]+(1,)*(y.ndim-1))
    if release:
        a=min(at(release),len(y))
        if a:y[-a:]*=window(a)[::-1].reshape(y[-a:].shape[:1]+(1,)*(y.ndim-1))
    return y
@lru_cache(maxsize=96)
def sos(hz,hp,n):
    return sig.butter(n,hz,btype='highpass' if hp else 'lowpass',fs=SR,output='sos')
def band(x,low=0,high=0,n=2):
    if low: x=sig.sosfilt(sos(low,1,n),x,axis=0)
    if high: x=sig.sosfilt(sos(high,0,n),x,axis=0)
    return np.asarray(x,dtype='f')
def norm(x,target=-27,pk=False):
    return x*db(target-(peak(x) if pk else rms(x)))
def nse(d,lo=0,hi=0,ch=1,n=2):
    size=(at(d),2) if ch==2 else at(d)
    x=R.standard_normal(size,dtype='f')
    return norm(band(x,lo,hi,n),0)
def air(d,low,high,width=.65,order=2):
    side=nse(d,low,high,2,order)
    mid=nse(d,low,high,1,order)[:,None]
    return (width*side+math.sqrt(1-width*width)*mid)
def drift(d,hz,depth=5):
    # Band-limited variation in pressure and interaural balance.
    n=at(d)
    if hz<1.7:
        steps=max(3,int(hz*d*2.1+2))
        r=R.uniform(-1,1,steps)
        phase=np.linspace(0,steps-1.00001,n)
        i=phase.astype(int)
        return (r[i]+(r[i+1]-r[i])*ramp(phase-i,0,1)).astype('f')*depth
    m=math.ceil(d*370)
    raw=R.standard_normal(m+950)
    x=sig.sosfilt(sig.butter(3,min(160,hz),btype='lowpass',fs=370,output='sos'),raw)[950:]
    x=x/(np.std(x)+.00001)
    return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x*depth*.56).astype('f')
def interp(keys,x):
    return np.interp(x,*zip(*keys)).astype('f')
def stereo(x,pan=0,width=1.0,haas=True):
    moving=isinstance(pan,np.ndarray)
    p=np.clip(pan,-1.,1.)
    if x.ndim==1:
        l=x
        r=x
        if haas:
            # Interaural time difference up to 625 us. Keep the low end centered.
            if moving:
                k=np.arange(len(x))
                l=np.interp(k-30*np.maximum(0,p),k,x).astype('f')
                r=np.interp(k+30*np.minimum(0,p),k,x).astype('f')
            elif abs(p)>.046:
                n=round(abs(p)*30)
                delay=np.zeros_like(x)
                delay[n:]=x[:-n]
                if p<0:r=delay
                else:l=delay
        out=np.column_stack((l,r))
    else:
        out=x.copy()
        if width!=1:
            mid=.5*(out[:,0]+out[:,1])
            out=mid[:,None]+width*(out-mid[:,None])
    out[:,0]*=np.sqrt(1.-.92*p)
    out[:,1]*=np.sqrt(1.+.92*p)
    return out
@lru_cache(maxsize=9)
def load(name):
    cmd=['ffmpeg','-v','error','-threads','1','-i',str(ROOT/'sound'/(name+'.flac')),
         '-ar',str(SR),'-ac','2','-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),np.float32).reshape((-1,2))
def piece(name,start,end,rate=1,mono=False,lo=0,hi=0,reverse=False):
    a=load(name)[max(0,at(start)):at(end)]
    if len(a)<5:raise ValueError((name,start,end))
    if mono:a=.5*(a[:,0]+a[:,1])
    if reverse:a=a[::-1]
    if abs(rate-1)>.0001:
        # Polyphase windowed-sinc resampling, no octave aliasing.
        a=sig.resample_poly(a,500,round(500*rate),axis=0,window=('kaiser',9.0)).astype('f')
    return band(a,lo,hi)
def envelope(x,t,keys,linear=False):
    m=interp(keys,t)
    if not linear:m=db(m)
    return x*(m if x.ndim==1 else m[:,None])

class Stage:
    def __init__(self):
        self.N=at(length)
        self.buses={}
        self.sends={}
        self.cues=[]
    def place(self,start,x,level=None,pk=False,pan=0,width=1,bus='field',space=None,send=-12,
              fades=(.002,.012),label=None,automation=None):
        if level is not None:x=norm(x,level,pk)
        x=stereo(x,pan,width)
        if fades:x=cut(x,*fades)
        off=at(start)
        if automation:
            x=envelope(x,np.arange(len(x),dtype='f')/SR+start,automation)
        l=max(off,0);r=min(off+len(x),self.N)
        if r<=l:return
        x=x[l-off:r-off]
        if bus not in self.buses:self.buses[bus]=np.zeros((self.N,2),'f')
        self.buses[bus][l:r]+=x
        if space:
            if space not in self.sends:self.sends[space]=np.zeros((self.N,2),'f')
            self.sends[space][l:r]+=x*db(send)
        if label:self.cues.append((round(l/SR,4),round(r/SR,4),bus,label))
    def take(self,when,name,st,en,level,rate=1,mono=False,lo=0,hi=0,reverse=False,**kw):
        a=piece(name,st,en,rate,mono,lo,hi,reverse)
        self.place(when,a,level,**kw)
    def wind(self,keys,lo,hi,strength=2,rate=.8,pan=0,width=.63,bus='weather',order=2,**kw):
        t0,t1=keys[0][0],keys[-1][0]; d=t1-t0; t=tgrid(d)
        a=air(d,lo,hi,width,order)
        way=interp(keys,t+t0)+drift(d,rate,strength)+drift(d,rate*6,strength*.39)
        if isinstance(pan,list):pan=interp(pan,t+t0)
        self.place(t0,a*db(way)[:,None],pan=pan,fades=(.032,.083),bus=bus,**kw)
    def rooms(self):
        presets={
          # Predelay, mid-band RT60, low-band RT60, HF ceiling, early echoes (ms).
          'marsh':(.025,1.12,2.35,4900,[41,61,97,153,212,416]),
          'roof':(.083,3.7,5.03,4100,[111,181,293,342,523,681]),
          'dry':(.011,.31,.73,6300,[17,29,46,87]),
          'chasm':(.104,4.06,5.65,5850,[138,227,341,397,489,520,797]),
          'rock':(.051,2.21,3.41,5500,[68,92,144,199,341,533]),
          'deep':(.023,1.66,2.55,1870,[27,53,73,87,113,251]),
          'open':(.184,4.62,6.83,5200,[223,310,434,502,712,1017])}
        for name,dry in self.sends.items():
            delay,mid,low,hi,echoes=presets[name]
            active=np.flatnonzero(np.max(abs(dry),axis=1)>1.e-9)
            if not len(active):continue
            offset,stop=active[0],active[-1]+1
            t=tgrid(low)
            gate=ramp(t,delay,delay+.019)
            out=[]
            x=dry[offset:stop]
            for channel in range(2):
                pressure=(band(nse(low),94,620)*np.exp(-6.908*t/low)*2.1+
                          band(nse(low),330,hi)*np.exp(-6.908*t/mid)*.86+
                          band(nse(low),2600,hi*1.49)*np.exp(-9.1*t/mid))
                ir=pressure*gate
                ir=ir*(.69/np.sqrt(np.sum(ir*ir)))
                for i,ms in enumerate(echoes):
                    amp=(.391+.161*R.random())*U(.73,1)*(-1 if R.random()>.5 else 1)*(.866**i)
                    ir[at(ms*.001+U(-.004,.004))]+=amp
                near=x[:,channel]*.64+x[:,1-channel]*.36
                wet=sig.oaconvolve(near,ir)
                out.append(band(wet,66,hi))
            wet=np.column_stack(out)
            act=rms(x)
            wet=norm(wet,act+.16)
            self.place(offset/SR,wet,bus='reverb',fades=(.001,.05))
        self.sends.clear()
    def render(self,save=False):
        self.rooms()
        master=np.zeros((self.N,2),dtype='f')
        print('Buses   peak    rms',flush=True)
        for k,x in self.buses.items():
            x=band(x,25,20100)
            master+=x
            print(k,round(peak(x),2),round(rms(x),2))
            if save:write(OUT/'stems'/(k+'.wav'),x,True)
        log=OUT/'effects.csv'
        with log.open('w') as f:
            f.write('in,out,bus,cue\n')
            for row in sorted(self.cues):f.write(','.join(map(str,row))+'\n')
        return master

def write(dest,x,floatwav=False):
    dest=Path(dest)
    dest.parent.mkdir(exist_ok=True,parents=True)
    cc='pcm_f32le' if floatwav else 'pcm_s24le'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-',
         '-c:a',cc,'-threads','1',str(dest)]
    sp.run(cmd,input=np.asarray(x,dtype='f').tobytes(),check=True)
def measure(src):
    pr=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-i',str(src),'-map','0:a:0','-vn','-filter_threads','1',
               '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
    tail=pr.stderr.decode().rsplit('Summary:',1)[-1]
    return {k:float(re.search(regex,tail)[1]) for k,regex in
            [('lufs',r'\bI:\s+([0-9.-]+)'),('lra',r'LRA:\s+([0-9.-]+)'),('tp',r'Peak:\s+([0-9.-]+)')]}
def master(x,target=-16.78):
    x=band(x,24,18900)
    # Sound leads the first image and contracts with the final aperture.
    x=cut(x,.023,2.01)
    write(OUT/'rawmix.wav',x,True)
    ref=measure(OUT/'rawmix.wav')
    print('Unmastered',ref,flush=True)
    initial=target-ref["lufs"]
    f=OUT/'mix.wav'
    for iteration in range(3):
        y=x*db(initial)
        env=np.max(np.abs(y),axis=1)
        # Stereo-linked look-ahead limiter with two stages of release.
        anticip=ndimage.maximum_filter1d(env,size=at(.021),origin=-at(.004))
        smooth=ndimage.maximum_filter1d(env,size=at(.113),origin=at(.042))
        threshold=db(-2.45)
        g=np.minimum(1,threshold/(anticip+1e-8))
        g=np.minimum(g,.49+.51*np.minimum(1,threshold/(smooth+1.e-8)))
        g=sig.oaconvolve(g-1,np.hanning(262).astype('f')/130.5,'same')+1
        y*=g[:,None]
        write(f,y)
        q=measure(f)
        print('Print',iteration,q,'gain',round(initial,2),'reduction max',round(-peak(np.min(g)),2),flush=True)
        if abs(q['lufs']-target)<.19:break
        initial+=target-q['lufs']
    if q['tp']> -1.23:
        write(f,y*db(-1.5-q['tp']))
        q=measure(f)
    (OUT/'levels.json').write_text(json.dumps(q,indent=2))
    return f

