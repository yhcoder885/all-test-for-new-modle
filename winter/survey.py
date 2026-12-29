"""交付物机位复核。独立运行或在 record.py 末尾追加 survey 共用渲染器。
使用运行时相机、材质与物件，不改画面或进行后期处理。角色相机只供近场诊断。
"""
from pathlib import Path
from shoot import shot,page,launch
from playwright.sync_api import sync_playwright
import sys,json,base64,traceback,math
root=Path(__file__).resolve().parent
def capture(pg,d):
    d=Path(d);d.mkdir(exist_ok=True,parents=True)
    def view(name,fn):
        try:shot(pg,fn,d/(name+'.jpg'))
        except Exception as err:
            print('SURVEY ERR',name,str(err)[:260],flush=True)
    def eye(name,p,at,fov=54,before='',after=''):
        vec=lambda q:'V('+','.join(map(str,q))+')'
        view(name,before+';mode="inspect";t+=.04;frame('+vec(p)+','+vec(at)+','+str(fov)+');focus.value=cam.position.distanceTo('+vec(at)+');draw(.04);'+after)
    print('programs:',pg.evaluate('''()=>[renderer.info.programs.length,renderer.info.programs.filter(p=>p.diagnostics&&!p.diagnostics.runnable).map(p=>p.name),contextGL.getError()]'''),flush=True)
    pg.evaluate('()=>{clearInput();airOffset=airShift=0;resize();sceneWeather=weatherBlend=1;t=44;mode="inspect"}')
    try:
        pg.keyboard.down('w')
        # 这里主动派发独立的 pagehide/pageshow，不模拟 document.hidden，更不替代真机测试。
        v=pg.evaluate('''async()=>{
          const read=()=>[!!keys.KeyW,pointers.size,joy.length(),audio?.state,contextGL.isContextLost()];
          const state=[read()];
          for(const name of ['pagehide','pageshow']){
            window.dispatchEvent(new PageTransitionEvent(name,{persisted:true}));
            await new Promise(r=>setTimeout(r,280));state.push(read());
          }
          return state;
        }''')
        print('simulated pagehide/pageshow',v,flush=True)
        (d/'pages.json').write_text(json.dumps(v))
    except Exception as e: print('page event err',str(e)[:135])
    finally: pg.keyboard.up('w')
    try:
        delta=pg.evaluate('''()=>{
          mode='film';t=22.53;draw(.04);
          const gl=contextGL,d=cam.position.distanceTo(V(0,17,0));
          const v=[],buf=new Uint8Array(view.width*view.height*4),ref=buf.slice();
          try{
            for(const active of [true,false]){
              renderer.info.reset();stoneScreens.settings.active=active;
              crossfade=1;reflectedWindow=currentWindow;composite(d);
              gl.readPixels(0,0,view.width,view.height,gl.RGBA,gl.UNSIGNED_BYTE,active?ref:buf);
              v.push(renderer.info.render.triangles);
            }
            let maxDiff=0,diff=0,pixels=0;
            for(let i=0;i<buf.length;i+=4){
              let m=0;
              for(let k=i;k<i+3;k++)m=Math.max(m,Math.abs(buf[k]-ref[k]));
              maxDiff=Math.max(maxDiff,m);diff+=+(m>0);pixels+=+(m>8);
            }
            return {triangles:v,maxDiff,diff,pixels,gl:gl.getError()};
          }finally{stoneScreens.settings.active=true;mode="inspect";t=44}
        }''')
        print('visibility test',delta,flush=True)
        (d/'visibility.json').write_text(json.dumps(delta))
    except Exception as e:print('visibility test err',str(e)[:175])
    pg.evaluate((root/'src/actors_tools/watch.js').read_text())
    poses=[('glance',15.4,.49),('sip',17.86,.96),('cuff',17.56,1.118),('step',11.5,1.1),('seated',6.5,.74),('runner',33,.68),('harness',33,1.5),('temple',13,1.4),('skate',12.12,.44)]
    for job,start,du in poses:
        try:
            for k,u in enumerate([0,du]):
                row=pg.evaluate('q=>castFrame(...q)',[job,k,start+u,u,.07,.974])
                data=row.pop('jpg')
            (d/('actor-'+job+'.jpg')).write_bytes(base64.b64decode(data.split(',')[1]))
            (d/('actor-'+job+'.json')).write_text(json.dumps(row))
            print('actor',job,row['camera'],flush=True)
        except Exception as e:print(str(e)[:155],flush=True)
    eye('valley',(0,3.21,39),(0,4,50),51)
    eye('station',(0,1.66,22),(0,3.1,47),44)
    eye('snowline',(8.9,10.67,-18.8),(18.74,15.37,-42.31),41)
    eye('tower',(10.11,13.6,-13.71),(7.86,11.37,-6.1),54)
    eye('iron',(-8.32,.325,34.22),(-6.76,.21,33.38),43)
    eye('bank',(-19.19,.191,4.15),(-20.55,.255,5.68),57)
    eye('pier',(-14.32,.27,2.8),(-11.27,.317,1.55),51)
    eye('wax',(-58.41,21.89,45.9),(-64.3,19.2,22),49)
    eye('grate',(-124,17,86),(-341,-39,-383),16)
    eye('seal',(-31.43,31.21,87.13),(-32.47,-10.87,66.35),40)
    eye('base',(0,-6.8,92),(0,-3,32),25)
    for i,x,y,z,u,v in [(0,.44,1.34,-5.45,0,.83),(1,1.36,.67,-4.77,1.64,.43),(2,-.41,.51,-4.59,-.33,.47),(4,-.78,.89,-5.27,-1.4,.49),(7,-.194,2.3,-6.65,-1.9,.81),(8,.165,1.24,-4.87,.84,.75),(9,-.71,2.06,-6.51,1.09,1.06),(12,.081,.95,-4.96,.3,.91),(13,.91,1.3,-5.19,0,1.1)]:
        view('yard%02d'%i,'{mode="inspect";t+=.1;const g=townHouses[%d].g;const local=(x,y,z)=>V(x,y,z).applyMatrix4(g.matrixWorld);frame(local(%f,%f,%f),local(%f,%f,-3.11),63);focus.value=1.93;draw(.05)}'%(i,x,y,z,u,v))
    # 抽帧复核两种环境光。中性空间诊断关闭镜头和后期。
    for i,m in enumerate([1,0,1]):
        eye('light%d'%i,(3.74,1.51,12.24),(5.94,1.35,12.54),58,'cafeSwitch=!!%s;cafePower.value=%s'%(m,m))
    eye('neutral',(3.74,1.51,12.24),(5.94,1.35,12.54),58,'','{let c=sun.color.clone();sun.color.set(0xffffff);renderer.setRenderTarget(null);renderer.clear();renderer.render(scene,cam);sun.color.copy(c)}')
    for i,(x,y,z) in enumerate([(1,1.4,10.87),(2.6,1.8,12.2),(3.4,1.51,12.02),(4.15,1.24,13.26),(4.3,.67,12.25)]):
        eye('glass%d'%i,(x,y,z),(5.75,1.39,12.85 if i else 10.87),64)
    for i,(x,z) in enumerate([(.08,7),(.08,4.8),(.08,3.34),(.43,4.01),(-14.8,5.1),(-13.51,6.59),(-13.36,7.4)]):
        eye('fir%d'%i,(x,1.39,z),(0 if i<4 else -13.31,1.8,0 if i<4 else 9.15))
    eye('lamp',(3.226,.187,13.476),(3.439,.088,14.38),60)
    if (d.parent/'compact-survey').is_file():return
    pg.evaluate('''()=>{mode="walk";clearInput();velocity.set(0,0,0);yaw=pitch=0;user.set(2.854,1.65,15.213);keys.KeyW=1;sceneWeather=weatherBlend=0;
      for(let i=0;i<36;i++){t+=.092;step(.092);rasterTracks(.092)}
      clearInput();pitch=-.84;yaw=pi;draw(.1);}''')
    marks=pg.evaluate('tracks.filter(v=>v.i===1&&v.pressure>.72).map(v=>[v.x,v.z])')
    if marks:
        x,z=marks[-min(len(marks),4)]
        for n,(y,dx,angle) in enumerate([(.46,.19,62),(.162,.28,53),(.124,1.05,62),(.77,2.08,62),(1.2,4,57),(1.55,6,40),(1.55,12,20),(1.62,20,12),(.51,.39,64)]):
            eye('heel%d'%n,(x+.12,y,z+dx),(x,.044,z),angle)
    pg.evaluate('()=>{sceneWeather=weatherBlend=1;mode="walk";overview()}')
    for i in range(17):
        a=i if i<=8 else 16-i
        view('orbit%02d'%i,'orbit.a='+str(a*math.pi/4)+';orbit.b='+str(.181 if i<9 else .62)+';t+=.39;draw(.1)')
    for i,c in enumerate(['orbit.a=1.34;orbit.b=.074;orbit.r=102','orbit.a=-1.3;orbit.b=.041;orbit.r=99','orbit.a=0;zoom(1.79);pan(-33,21)','zoom(.37,346,183)','zoom(.49)','zoom(.042)','zoom(400)']):
        view('zoom%d'%i,c+';t+=.1;draw(.1)')
    pg.evaluate('()=>{mode="walk";arrive(point("tree"));detailTour()}')
    for i,x in enumerate([.1,3.27,4.42,6.7,9.78,10.78,10.87,11.06,11.36,11.8,12.2,12.81,13.75,15,17.96,18.03]):
        view('detail%02d'%i,'t=detailStart+'+str(x)+';draw(.05)')
    print('survey complete',pg.evaluate('[mode,contextGL.getError(),stampGrid.size,renderer.info.memory]'),flush=True)
if __name__=='__main__':
    with sync_playwright() as p:
        b=launch(p)
        try:capture(page(b,sys.argv[1],896,504),Path(sys.argv[2]))
        finally:b.close()
