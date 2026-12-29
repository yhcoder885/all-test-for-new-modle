"""python3 mix.py game.html record.log main 10 mix-main.m4a
按逐帧导出的真实相机位置重建声场。在线性 Web Audio 离线上下文重新运行交付页的音乐、
空间混音、挽铃与事件函数，不依赖逐格取帧时已被放慢的墙钟，声音为重演。
"""
from pathlib import Path
import json,sys,subprocess,base64,ast,math
from shoot import launch,sync_playwright
root=Path(__file__).resolve().parent
def make(entry,log,section,fps,output):
    s=Path(entry).read_text()
    def pick(a,b,src=s):
        i=src.index(a);return src[i:src.index(b,i+len(a))]
    f=(root/'src/base.in').read_text()
    shots={}
    for line in Path(log).read_text().splitlines():
        if '/'+section+'/' not in line or not line.startswith(tuple(['lab/','./','/'])) and '.jpg ' not in line:continue
        try:
            name,dt,pose=line.split(' ',2)
            rec=ast.literal_eval(pose)
            index=int(Path(name).stem)
            shots[index]=[rec[0],rec[2],rec[3]]
        except Exception:continue
    seconds=49 if section=='main' else 42
    assert list(shots)==list(range(fps*seconds)), (len(shots),fps*seconds)
    js=pick('const T = THREE,','function createRenderer(',f)
    js+=pick('const railPoint =','function animate(t)')
    js+=pick('let airOffset=','function skyPass(').replace("audio.state!=='running'",'false').replace('node.start();','node.start(nowAudio);')
    js+=pick('const midnightChime=','function swingClappers(')
    js+=pick('function sound(id,','document.onvisibilitychange').replace('s.start(0,','s.start(nowAudio,')
    js=js.replace('audio.currentTime','nowAudio')
    route=pick('const marks=[', 'let lastPos,initial=true;', (root/'route.js').read_text())
    js+=route
    js+=r"""
    const cam=new T.PerspectiveCamera(52,16/9,.045,1620),cars=[new T.Object3D()],sleigh=new T.Object3D();
    const current={center:V(4.873,1.578,12.915)};
    const audio=new OfflineAudioContext(2,seconds*44100,44100),master=audio.createGain(),buffers={},channels={};
    let paused=false,masterVol=.85,fxVol=1,musicVol=.74,weatherBlend=1,currentWindow=null,trainOffset=0,mode,t=0;
    let events={tree:-500,whistle:null},score=null,bell=false,nowAudio=0,steps=0,stride=0;
    for(const [name,uri] of Object.entries(media)){
        const raw=atob(uri.split(',')[1]),b=new Uint8Array(raw.length);
        for(let i=0;i<b.length;i++)b[i]=raw.charCodeAt(i);
        buffers[name]=await audio.decodeAudioData(b.buffer);
    }
    master.gain.value=0;master.gain.linearRampToValueAtTime(masterVol,.084);
    master.gain.setValueAtTime(masterVol,seconds-.37);master.gain.linearRampToValueAtTime(0,seconds);
    const dynamics=audio.createDynamicsCompressor();
    dynamics.threshold.value=-10;dynamics.ratio.value=4;dynamics.attack.value=.008;
    master.connect(dynamics).connect(audio.destination);
    for(let id of ['fx0','fx3','train','fire','skates'])channels[id]=sound(id,0,0,true);
    if(section==='free')music(47);else alignAir(2-1/fps,0,26,0);
    let prev;
    for(let k=0;k<record.length;k++){
       let [pos,state,clock]=record[k];
       nowAudio=k/fps;t=clock;mode=state;
       cam.position.set(...pos);
       if(section==='main'){
         if(k===2*fps)music(0);
         if(t>3.599&&t<8.3)cam.lookAt(railPoint(angleAt(t)+.042,33,1.64));
         else if(t>=8.3&&t<15.8)cam.lookAt(-17,1,0);
         else if(t>=15.8&&t<20.85)cam.lookAt(5.69,1.27,12.91);
         else if(t>=20.85&&t<23.46)cam.lookAt(4.24,1.31,17.42);
         else if(t>=30.6&&t<36.98)cam.lookAt(flightPose(t).p.addScaledVector(flightPose(t).d,5.9));
         else cam.lookAt(0,5.67,0);
       }else{
         let i=marks.findIndex(f=>f[0]>nowAudio),a=marks[i-1],b=marks[i];
         let f=(nowAudio-a[0])/(b[0]-a[0]),v=smooth(f)*.45+.55*f;
         cam.rotation.set(mix(a[5],b[5],v),mix(a[4],b[4],v),0,'YXZ');
       }
       cars[0].position.copy(railPoint(angleAt(t),33,0));
       sleigh.position.copy(flightPose(t).p);
       currentWindow=cam.position.distanceTo(current.center)<4.1?current:null;
       if(mode==='walk'&&prev){
         let dx=prev.distanceTo(cam.position);
         if(dx>.012&&dx<.79){
           stride+=dx*4.49;
           if(stride>pi*(steps+.27)){
             const stone=abs(cam.position.x)<1.5;
             sound("fx1",.478,0,false,(stone?1.23:.89)+rand()*.205,stone?["highpass",368,.141]:null);
             steps++;
           }
         }
       }
       prev=cam.position.clone();
       if(mode!=='intro')brassJingle(t);
       mixAudio(cam.position.distanceTo(V(0,17,0)));
    }
    const mixdown=await audio.startRendering(),L=mixdown.getChannelData(0),R=mixdown.getChannelData(1);
    let peak=0,rms=0,mono=0;
    for(let j=0;j<L.length;j++){peak=max(peak,abs(L[j]),abs(R[j]));rms+=L[j]*L[j]+R[j]*R[j];mono+=(L[j]+R[j])**2}
    const pcm=new Int16Array(2*L.length),level=min(.849/max(.0001,peak),1.62);
    for(let i=0;i<L.length;i++){pcm[2*i]=L[i]*32767*level;pcm[2*i+1]=R[i]*32767*level}
    const bytes=new Uint8Array(pcm.buffer);
    let pieces=[];
    for(let i=0;i<bytes.length;i+=24576)pieces.push(btoa(String.fromCharCode(...bytes.subarray(i,i+24576))));
    return {peak:peak*level,rmsDb:10*Math.log10(level*level*rms/(2*L.length)),monoDb:10*Math.log10(level*level*mono/(4*L.length)),contact:midnightChime,attack:chimeAttack(),steps,bytes:pieces.join('')};
    """
    with sync_playwright() as p:
        b=launch(p);pg=b.new_page(offline=True)
        pg.set_content('<meta charset=utf-8><script>!'+(root/'assets/three.min.js').read_text()+'</script><script>'+(root/'assets/sounds.js').read_text()+'</script>')
        result=pg.evaluate('async({record,seconds,fps,section})=>{'+js+'}',dict(section=section,record=list(shots.values()),seconds=seconds,fps=fps))
        b.close()
    data=base64.b64decode(result.pop('bytes'))
    assert len(data)==seconds*44100*4
    print(section,result,flush=True)
    Path(output).with_suffix('.json').write_text(json.dumps(result))
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','s16le','-ar','44100','-ac','2','-i','pipe:','-c:a','aac','-b:a','196k','-y',str(output)],input=data,check=True)
if __name__=='__main__':make(*sys.argv[1:4],int(sys.argv[4]),sys.argv[5])
