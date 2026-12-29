"""分段实景测试。默认连续六帧只在最后同步一次，保留首帧进入各场景和相邻帧耗时。
不给单次调用等待驱动的时间冠以 FPS。末帧附原始 JPG 供复查，相邻样本保持相同的场景时间。
"""
from pathlib import Path
from labkit import offline
import sys,json,base64,os
f,target=sys.argv[1:3];out=Path(target);out.mkdir(parents=True,exist_ok=True)
w,h=[int(x)for x in sys.argv[3:5]]
tests=(sys.argv[5] if len(sys.argv)>5 else 'intro;f2.21;f4.29;f13.2;f17.41;f22.53;f28.22;f33.23;f41.76;0,1.59,6,0,.78,2.5,65').split(';')
reps=int(sys.argv[6]) if len(sys.argv)>6 else 6
def monitor(s):
    if os.getenv('SNOW_COMPARE'):
        s=s.replace('const ratio=eye.userData.focal*(mirror?.63:1)/max(.02,near);','const ratio=window.fullRim?1e6:eye.userData.focal*(mirror?.63:1)/max(.02,near);')
    s=s.replace('const scene = new T.Scene(),','window.timeMarks=[["setup",performance.now()]];const scene = new T.Scene(),')
    for src,name in [('const den = new T.Scene()', 'room'),('function shadows()', 'declarations'),('Promise.all(readyImages).then(','decode'),(' bindShore();','decoded'),(' await warmWinter();','prepare'),(' draw(0);winterReady=true;','display'),('last=performance.now();requestAnimationFrame(tick);','accept')]:
        if s.count(src)==1:s=s.replace(src,'window.timeMarks.push(["'+name+'",performance.now()]);\n'+src)
    return s
with offline(f,w,h,before=monitor) as pg:
    a=pg.evaluate('''()=>{renderer.info.autoReset=false;
    const gl=renderer.getContext();
    window.drain=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
    drain();return [timeMarks,performance.now(),view.width,view.height,ratio,gl.getError()]}''')
    (out/'first.json').write_text(json.dumps(a))
    print('冷启动',a,flush=True)
    records=[]
    if os.getenv('SNOW_INIT'):pg.evaluate('()=>{'+os.getenv('SNOW_INIT')+'}')
    for i,q in enumerate(tests):
        line,img=pg.evaluate(r'''async ([q,n])=>{
          let pts=[],seq=q.split(',').map(Number),film=q.startsWith('f'),intro=q==='intro';
          let t0=intro?0:film?+q.slice(1):seq[7]||44;
          function take(k){
             renderer.info.reset();t=t0+k/30;
             if(intro)mode='intro';
             else if(film)mode='film';
             else{mode='inspect';frame(V(...seq.slice(0,3)),V(...seq.slice(3,6)),seq[6]);focus.value=5}
             draw(1/30);
          }
          let t1=performance.now();take(-1);drain();
          let t2=performance.now();
          for(let k=0;k<n;k++){
            let before=performance.now();take(k);
            const {triangles,calls,points}=renderer.info.render;
            pts.push([Math.round((performance.now()-before)*10)/10,triangles,calls,points]);
          }
          drain();
          let t3=performance.now();
          return [{q,shots:n,cold:t2-t1,per:(t3-t2)/n,pts,heap:performance.memory.usedJSHeapSize,programs:renderer.info.programs.length,gl:renderer.getContext().getError()},view.toDataURL('image/jpeg',.965).split(',')[1]]
        }''',[q,reps])
        records.append(line)
        (out/('%03d.jpg'%i)).write_bytes(base64.b64decode(img))
        (out/'run.json').write_text(json.dumps(records))
        print('%-14s  首次 %4d ms 连续 %4d ms    %4dk面 %3d次   %3dMB GL%d'%(q[:14],line['cold'],line['per'],line['pts'][-1][1]//1000,line['pts'][-1][2],line['heap']/1e6,line['gl']),flush=True)
        if os.getenv('SNOW_COMPARE') and str(i) in os.getenv('SNOW_COMPARE').split(','):
            data=pg.evaluate(r'''()=>{
            const gl=renderer.getContext(),d=cam.position.distanceTo(V(0,17,0)),px=4*view.width*view.height;
            const ref=new Uint8Array(px),work=new Uint8Array(px),result=[];
            const catalog=rooms.map(m=>m.userData.furniture?.threshold.slice());
            for(let mode=0;mode<4;mode++){
               window.fullRim=mode===3;
               stoneScreens.settings.active=mode===0;
               if(mode===2)for(let m of rooms)m.userData.furniture?.threshold.fill(1e4);
               renderer.info.reset();
               const t=performance.now();
               // 四次提交隔着同一次 draw，锁定会在 composite 内逐次推进的近窗淡入。
               crossfade=1;reflectedWindow=currentWindow;
               composite(d);
               gl.readPixels(0,0,view.width,view.height,gl.RGBA,gl.UNSIGNED_BYTE,mode?work:ref);
               const dt=performance.now()-t;
               let change=0,sum=0,peak=0,mean=0;
               if(mode)for(let j=0;j<px;j+=4){
                 const rgb=Math.max(Math.abs(ref[j]-work[j]),Math.abs(ref[j+1]-work[j+1]),Math.abs(ref[j+2]-work[j+2]));
                 if(rgb>8)change++;if(rgb>0)sum++;peak=Math.max(peak,rgb);mean+=rgb;
               }
               result.push([mode,Math.round(dt),renderer.info.render.triangles,change,sum,peak,mean*4/px,mode===0||mode===3||mode===1&&peak>0?view.toDataURL().split(',')[1]:'']);
            }
            rooms.forEach((m,j)=>{if(catalog[j])m.userData.furniture.threshold.set(catalog[j])});
            window.fullRim=false;stoneScreens.settings.active=true;
            return result;
            }''')
            for r in data:
                png=r.pop()
                if png:(out/('%03d-%d.png'%(i,r[0]))).write_bytes(base64.b64decode(png))
            (out/('%03d-dif.json'%i)).write_text(json.dumps(data))
            print('   静帧对照',data,flush=True)
