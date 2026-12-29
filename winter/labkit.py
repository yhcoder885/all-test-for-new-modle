"""基于 Playwright 的单文件离线测试台。可选注入计数器，输出单次分镜各通道、模型和材质负载。"""
from pathlib import Path
import time,sys,json,os,base64,re,contextlib
from shoot import launch
from playwright.sync_api import sync_playwright
@contextlib.contextmanager
def offline(f,w=704,h=396,debug=True,freeze=True,init='',dpr=1,before=None):
    start=time.monotonic()
    with sync_playwright() as p:
        b=launch(p)
        page=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=dpr,has_touch=w<500,offline=True)
        page.on('console',lambda m:print(m.type, m.text[:1100],flush=True) if m.type in ('warning','error') or m.text.startswith('CAL:') else None)
        page.on('pageerror',lambda e: print('JS ERROR',str(e)[:350],e.stack[:2000],flush=True))
        page.add_init_script("""window.addEventListener('error',e=>{if(e.message)window.testFailure=e.message});window.addEventListener('unhandledrejection',e=>{window.testFailure=String(e.reason)})""")
        if freeze:page.add_init_script('''{const ra=requestAnimationFrame;window.requestAnimationFrame=f=>f.name==="tick"?0:ra(f)}''')
        if init:page.add_init_script(init)
        f=Path(f)
        code=f.read_text(encoding='utf8')
        if before:code=before(code)
        if debug:
            program=code[code.index('// 世界坐标'):]
            marks=['const scene = new','const snow = ','let ground,','const townHouses =','const treeWire=','const lakeRT =','const den =','function shadows()','const lensScene =','Promise.all(readyImages)','draw(0);\n  $("load").hidden','$("load").hidden = true']
            for m in marks:
                if program.count(m)==1:
                    code=code.replace(m,'console.log("CAL:",'+json.dumps(m[:20])+',Math.round(performance.now()));\n'+m,1)
        if os.getenv("SNOW_LOOP"):
            import loopload
            loopload.load(page,code)
        else:
            target='https://globe.test/'
            page.route('**/*',lambda route:route.fulfill(status=200,body=code,content_type='text/html; charset=utf-8') if route.request.url==target else route.abort())
            page.goto(target,timeout=300000,wait_until='domcontentloaded')
        page.wait_for_function('window.testFailure||document.querySelector("#load")?.hidden',timeout=270000)
        err=page.evaluate('()=>window.testFailure')
        if err:raise ValueError(err[:400])
        if debug:
            print('首帧秒',round(time.monotonic()-start,2),page.evaluate('''()=>{let gl=renderer.getContext();return [gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL),renderer.info.memory,renderer.info.programs.length]}'''),flush=True)
        try: yield page
        finally:b.close()
def code_for(q):
    if q.startswith('!'):return q[1:]
    if q.startswith('f'):return 'mode="film";t='+q[1:]+';draw(.05)'
    if q=='intro':return 'mode="intro";draw(0)'
    a=q.split(',')
    return 'mode="inspect";t='+ (a[7] if len(a)>7 else '44')+';frame(V('+','.join(a[:3])+'),V('+','.join(a[3:6])+'),'+a[6]+');focus.value=5;draw(.05)'
def profile(pg,f,out,seq,reps=1,barrier=True):
    program=Path(f).read_text().split('// 世界坐标',1)[1]
    ids=sorted(set(re.findall(r'^(?:(?:const|let|var) |  )\s*(\w+)\s*=',program,re.M)))
    ids=[v for v in ids if v.isidentifier() and v not in ['window','event','location','document','top','parent']]
    js='''()=>{let trace=window.trace={names:new Map(),passes:[],sync:%s},nm=trace.names;
    for(let name of %s){try{let o=eval(name);if(o&&typeof o==="object")nm.set(o,name)}catch{}}
    for(let p of people)nm.set(p.g,'people');
    let r=renderer,gl=r.getContext(), render=r.render, draw=r.renderBufferDirect;
    r.info.autoReset=false;
    let pass;
    r.render=function(sc,camera){
      let prev=pass;
      let rt=this.getRenderTarget();
      pass={n:(nm.get(sc)||'scene')+' / '+(nm.get(camera)||camera.id),rt:rt?[rt.width,rt.height]:[view.width,view.height],groups:{},started:performance.now(),tri:r.info.render.triangles,dc:r.info.render.calls};
      trace.passes.push(pass);
      render.apply(this,arguments);
      pass.submit=performance.now()-pass.started;
      if(trace.sync){
        const typ=gl.getParameter(gl.IMPLEMENTATION_COLOR_READ_TYPE),fmt=gl.getParameter(gl.IMPLEMENTATION_COLOR_READ_FORMAT);
        let buf=typ===gl.UNSIGNED_BYTE?new Uint8Array(4):typ===gl.FLOAT?new Float32Array(4):new Uint16Array(4);
        gl.readPixels(0,0,1,1,fmt,typ,buf);
      }
      pass.ms=performance.now()-pass.started;
      pass.tri=r.info.render.triangles-pass.tri;pass.dc=r.info.render.calls-pass.dc;
      pass=prev;
    };
    r.renderBufferDirect=function(ca,sc,geo,mat,obj){
      let tri=r.info.render.triangles;
      draw.apply(this,arguments);
      let o=obj,host='';while(o){if(nm.has(o)){host=nm.get(o);break}o=o.parent;}
      let gn=nm.get(geo)||geo.type||geo.id;
      let key=[host,gn, nm.get(mat)||mat.type,ca===sun.shadow.camera?'SHADOW':''].join('/');
      let dst=pass.groups[key]||(pass.groups[key]={draw:0,tri:0,inst:0,sample:[obj.id,geo.id,mat.id]});
      dst.tri+=r.info.render.triangles-tri;dst.draw++;dst.inst+=obj.isInstancedMesh?obj.count:1;
    };
    }'''%('true' if barrier else 'false',json.dumps(ids))
    pg.evaluate(js)
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    ff=[]
    for i,q in enumerate(seq):
        code=code_for(q)
        for rep in range(reps):
            st=time.monotonic()
            res,jpg=pg.evaluate("""([code,keep])=>{renderer.info.reset();trace.passes.length=0;
            let st=performance.now();eval(code);
            let ms=performance.now()-st;
            let img=keep?view.toDataURL('image/jpeg',.961).split(',')[1]:'';
            return [{ms,wall:performance.now()-st,p:trace.passes,stats:renderer.info.render,heap:performance.memory.usedJSHeapSize,objects:renderer.info.memory,prog:renderer.info.programs.length,cam:[...cam.position.toArray(),...cam.quaternion.toArray(),cam.fov],ratio,mode,t},img]}""",[code,rep==reps-1])
            res.update(code=q,rep=rep,sec=round(time.monotonic()-st,3))
            if jpg:(out/('%03d.jpg'%i)).write_bytes(base64.b64decode(jpg))
            print(i,rep,q[:35],round(res['ms']),res['sec'],res['stats']['triangles'], '  '.join('%s %dms %dk %dc'%(b['n'],b['ms'],b['tri']/1000,b['dc']) for b in res['p']),flush=True)
            ff.append(res)
            (out/'frames.json').write_text(json.dumps(ff))
if __name__=='__main__':
    f,out,w,h,seq=sys.argv[1:6]
    with offline(f,int(w),int(h)) as pg:profile(pg,f,out,seq.split(';'),int(sys.argv[6]) if len(sys.argv)>6 else 1)
