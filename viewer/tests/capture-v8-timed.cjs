/** Deterministic timed capture of genuine HTML + WebGL draws. No synthetic tween images. */
const assert=require('node:assert/strict');
const { chromium }=require('playwright');
const { mkdirSync,writeFileSync,createReadStream,rmSync }=require('node:fs');
const { createHash }=require('node:crypto');
const { join }=require('node:path');
const { spawnSync }=require('node:child_process');
const d=process.env.SUZU_QA, url=process.env.SUZU_VIEW_URL,origin=new URL(url).origin;
const raw=join(d,'real_browser_rasters');mkdirSync(raw,{recursive:true});
const issues=[],witness=[];
const out=join(d,'viewer_interaction_timed_native.mp4');
async function digest(file){const h=createHash('sha256');for await(const b of createReadStream(file))h.update(b);return h.digest('hex');}
const fps=30;
(async ()=>{
  const checksum=await digest(process.env.SUZU_ASSET);
  assert.equal(checksum,process.env.SUZU_EXPECTED_SHA||checksum);
  const b=await chromium.launch({headless:true,executablePath:process.env.SUZU_CHROME,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking','--disable-dev-shm-usage','--no-first-run','--disable-extensions']});
  try {
    const c=await b.newContext({viewport:{width:1120,height:924},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'});
    const p=await c.newPage();p.setDefaultTimeout(120000);
    p.on('console',e=>{if(['error','warning'].includes(e.type()))issues.push(['console',e.text()]);});
    p.on('pageerror',e=>issues.push(['page',e.message]));
    p.on('requestfailed',r=>issues.push(['request',r.url(),r.failure()?.errorText]));
    p.on('response',x=>{if(x.status()>=400)issues.push(['http',x.url(),x.status()]);});
    await c.route('**/*',i=>{if(new URL(i.request().url()).origin===origin)return i.continue();issues.push(['external',i.request().url()]);return i.abort();});
    await p.clock.install();
    await p.goto(url+'?check');
    await p.waitForFunction(()=>window.suzuViewer?.getState().ready===true||document.querySelector('.ready').dataset.state==='err');
    assert.ok(await p.evaluate(()=>Boolean(window.suzuViewer)),JSON.stringify(issues));
    const S=()=>p.evaluate(()=>suzuViewer.getState());
    assert.equal((await S()).authorFabric,true);
    const click=selector=>p.locator(selector).click({force:true});
    // Prewarm exactly the three same signed atlas clips. No geometry is generated here.
    for(const id of ['run','run-stop','idle']) {
      await click('[data-action="'+id+'"]');
      await p.waitForFunction(id=>suzuViewer.getState().id===id&&!suzuViewer.getState().blendLeft,id);
    }
    const cdp=await c.newCDPSession(p);
    await cdp.send('Page.enable');
    await p.clock.pauseAt(new Date(await p.evaluate(()=>Date.now()+300)));
    let n=0, t=0;
    async function draw(seconds,label){
      const frames=Math.round(fps*seconds);
      for(let j=0;j<frames;j++,n++) {
        const end=Math.round((n+1)*1000/fps);
        await p.clock.runFor(end-t);t=end;
        const z=await p.evaluate(()=>{const x=suzuViewer.getState();return {id:x.id,t:x.time,mps:x.speedMps,blend:x.blendLeft,playing:x.playing,face:x.expression,view:x.view,hud:document.querySelector('#root-speed').textContent};});
        const {data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:91,fromSurface:true,captureBeyondViewport:false});
        assert.ok(data.length>10000);
        writeFileSync(join(raw,'f'+String(n).padStart(4,'0')+'.jpg'),Buffer.from(data,'base64'));
        witness.push({outputFrame:n,stage:label,virtualMs:t,...z});
        if(n%30===0)console.log('actual frame',n,label,z);
      }
    }
    await draw(.30,'Idle');
    await click('[data-action="run"]');
    await draw(1.30,'Run');
    await click('[data-action="run-stop"]');
    await draw(2.50,'Run Stop');
    await click('[data-view="face"]');
    await click('[data-expression="wink"]');
    // At least 15 distinct real captures while the face pause remains enacted by the UI.
    await draw(.60,'Wink');
    assert.ok(witness.some(x=>x.stage==='Run'&&x.id==='run'&&x.playing&&x.mps>=1.5));
    assert.ok(witness.some(x=>x.stage==='Run Stop'&&x.id==='run-stop'&&x.mps<.085&&x.t>2.08));
    assert.ok(witness.some(x=>x.stage==='Run'&&x.id==='run'&&x.blend>0)&&witness.some(x=>x.stage==='Run Stop'&&x.id==='run-stop'&&x.blend>0));
    const face=await S();assert.equal(face.expressionMode,'manual');assert.equal(face.morphWeights.EYE_Joy_L,1);
    assert.deepEqual(issues,[]);
    const ff=spawnSync('ffmpeg',['-hide_banner','-v','error','-y','-threads','1','-framerate',String(fps),'-i',join(raw,'f%04d.jpg'),'-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos','-an','-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],{encoding:'utf8'});
    assert.equal(ff.status,0,ff.stderr);
    const fp=spawnSync('ffprobe',['-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames,duration,r_frame_rate,width,height','-of','json',out],{encoding:'utf8'});
    assert.equal(fp.status,0,fp.stderr);
    const media=JSON.parse(fp.stdout).streams[0];assert.equal(Number(media.nb_read_frames),n);
    assert.equal(media.r_frame_rate,'30/1');assert.ok(Math.abs(Number(media.duration)-n/fps)<.001);
    writeFileSync(join(d,'viewer_interaction_timed_report.json'),JSON.stringify({
      source:process.env.SUZU_QA_KIND||'final',assetSha256:checksum,mp4Sha256:await digest(out),
      format:'Deterministic timed captures of the actual offline viewer in Chromium. Each output frame is a distinct capture event at a 30 Hz virtual-clock step, including true UI clicks; never CFR-upsampled from fewer captures. Viewer speed is not a real-time-hardware benchmark.',
      authoritativeFabric:true,errors:issues,outputMedia:media,frameInputs:witness,face:face.morphWeights
    },null,2)+'\n');
    rmSync(raw,{recursive:true,force:true});
    console.log('genuine timed browser renders',n,out);
  } finally {await b.close();}
})().catch(e=>{console.error(e,issues);process.exitCode=1});
