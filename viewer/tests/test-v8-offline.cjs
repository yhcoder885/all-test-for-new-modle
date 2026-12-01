/** Test the shipped HTTP launcher and real WebGL UI. No browser actions are mocked. */
const assert=require('node:assert/strict');
const { chromium }=require('playwright');
const { createReadStream, mkdirSync, statSync, writeFileSync, existsSync }=require('node:fs');
const { createHash }=require('node:crypto');
const { join }=require('node:path');
const dest=process.env.SUZU_QA, url=process.env.SUZU_VIEW_URL, source=process.env.SUZU_ASSET;
const clipPlan=[
 ['dance',20],['idle',8.5],['cheer',146/30],['bow',204/30],['walk',4],['walk-stop',2.5],
 ['walk-to-run',2],['run',72/30],['run-to-walk',2],['run-stop',2.5],
];
const traveling=new Set(['walk','walk-stop','walk-to-run','run','run-to-walk','run-stop']);
const chain=['idle','walk','walk-to-run','run','run-stop','cheer','bow','idle'];
const canonical={
 smile:{MTH_Up:.473,MTH_Fun:.17,BRW_Fun:.125,EYE_Joy:.075},
 laugh:{MTH_Joy:.79,MTH_A:.07,MTH_Up:.38,EYE_Joy:.3,BRW_Joy:.36,MTH_SkinFung:.095},
 joy:{EYE_Joy:1,MTH_Up:.58,MTH_Fun:.395,BRW_Joy:.19,MTH_SkinFung:.092},
 wink:{EYE_Joy_L:1,BRW_Joy:.24,MTH_Up:.50,MTH_Fun:.44},
 closed:{EYE_Close:1,BRW_Fun:.14,MTH_Up:.43,MTH_Fun:.18},
 surprise:{MTH_O:.46,MTH_U:.29,BRW_Surprised:.415,MTH_Small:.66,EYE_Joy:.042},
};
const close=(a,b,eps=.00002)=>assert.ok(Math.abs(a-b)<=eps,a+' != '+b);
const witness={errors:{console:[],page:[],request:[],http:[],external:[]},complete:false,
 actions:{},expressions:{},cameras:{},lights:[],modes:[],rates:[],demo:[],images:[],localRequests:[]};
const here=new URL(url).origin;
async function digest(p) { const h=createHash('sha256');for await(const b of createReadStream(p))h.update(b);return h.digest('hex'); }
async function run() {
  mkdirSync(dest,{recursive:true});
  assert.ok(existsSync(source));witness.asset={bytes:statSync(source).size,sha256:await digest(source),kind:process.env.SUZU_QA_KIND||'final'};
  if(process.env.SUZU_EXPECTED_SHA)assert.equal(witness.asset.sha256,process.env.SUZU_EXPECTED_SHA);
  const opts={headless:true,args:['--disable-background-networking','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-extensions','--disable-dev-shm-usage','--no-first-run','--js-flags=--max-old-space-size=1744']};
  if(process.env.SUZU_CHROME)opts.executablePath=process.env.SUZU_CHROME;
  const browser=await chromium.launch(opts);
  witness.chromium=browser.version();
  try {
    const c=await browser.newContext({viewport:{width:1440,height:960},deviceScaleFactor:1,serviceWorkers:'block',reducedMotion:'reduce'});
    const p=await c.newPage();p.setDefaultTimeout(110000);
    p.on('console',m=>{if(['warning','error'].includes(m.type()))witness.errors.console.push({type:m.type(),text:m.text()});});
    p.on('pageerror',e=>witness.errors.page.push(e.message));
    p.on('requestfailed',r=>witness.errors.request.push([r.url(),r.failure()?.errorText]));
    p.on('response',r=>{if(r.status()>=400)witness.errors.http.push([r.url(),r.status()]);});
    await c.route('**/*',r=>{
      const u=new URL(r.request().url());
      if(u.origin!==here){witness.errors.external.push(u.href);return r.abort();}
      witness.localRequests.push(u.pathname);return r.continue();
    });
    const time=performance.now();
    await p.goto(url+'?check');
    await p.waitForFunction(()=>typeof window.suzuViewer==='object'||document.querySelector('.ready').dataset.state==='err');
    assert.ok(await p.evaluate(()=>Boolean(window.suzuViewer)),JSON.stringify(witness.errors));
    const state=()=>p.evaluate(()=>window.suzuViewer.getState());
    const raf=()=>p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    const seq=await state();
    witness.wallToReadyMs=performance.now()-time;witness.firstActualRenderMs=seq.firstPaintMs;
    witness.initial={totalClips:Object.keys(seq.animationChannels).length,allBoneSlots:seq.boneCount,
      authoredFaceMorphs:seq.morphTargetCount,authorFabric:seq.authorFabric,assetToParseAndFirstClothMs:seq.assetReadyMs,fadeSeconds:seq.fadeSeconds,clipName:seq.clipName};
    assert.equal(witness.initial.totalClips,10);
    assert.equal(witness.initial.authorFabric,true);
    assert.equal(witness.initial.allBoneSlots,186);assert.equal(witness.initial.authoredFaceMorphs,57);
    assert.equal(seq.clipName,'Suzu V8 | Dance_20s'); close(seq.fadeSeconds,.22,.000000001);
    assert.equal(await p.locator('[data-action]').count(),10);
    const check=async (file,clip,status)=>{
      await raf();
      const path=join(dest,file);await p.screenshot({path,fullPage:true});
      witness.images.push({file,clip,status,sha256:await digest(path)});
    };
    async function pause() { if ((await state()).playing) await p.locator('#play').click();assert.equal((await state()).playing,false); }
    const seek=async n=>{
      await p.locator('#timeline').evaluate((e,v)=>{
        e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));
      },n);
      await raf();
    };
    const readyClip=async id=>p.waitForFunction(i=>{
      const s=window.suzuViewer.getState();return s.id===i&&s.blendLeft===0;
    },id);
    await check('viewer_v8_01_opening.png','dance','original 20 s track title; exact main viewer page');
    for (const [id,duration] of clipPlan) {
      await p.locator('[data-action="'+id+'"]').click();await readyClip(id);await pause();
      await seek(0);const zero=await state();
      await seek(duration*.56);const mid=await state();
      assert.equal(mid.id,id);close(mid.duration,duration);
      assert.equal(await p.locator('[data-action="'+id+'"]').getAttribute('aria-pressed'),'true');
      close(mid.time,duration*.56,.011);assert.deepEqual(Object.keys(mid.layers),[id]);
      const displacement=Math.hypot(mid.rawAnimatedHips[0]-zero.rawAnimatedHips[0],mid.rawAnimatedHips[2]-zero.rawAnimatedHips[2]);
      if(traveling.has(id)){
        assert.ok(displacement>.13,id+' lost actual root travel '+displacement);
        assert.ok(Math.abs(mid.actualRootNDC[0])<.16&&Math.abs(mid.actualRootNDC[1])<.42,id+' escaped frame');
        close(mid.ground.majorMeters,1);assert.ok(Math.hypot(...mid.ground.translation)>.12,id+' grid did not follow actual travel');
      }
      if(id==='run') await check('viewer_v8_02_run.png',id,'centered actor with true traveled grid');
      if(id==='run-stop') await check('viewer_v8_03_brake.png',id,'original accelerated braking, cropped only by 3D camera');
      await seek(duration);const end=await state();close(end.time,duration,.00003);
      witness.actions[id]={duration:mid.duration,track:mid.clipName,realWorldMidDisplacement:displacement,grid:mid.ground,framedRootNDC:mid.actualRootNDC,
        terminalSamplePreserved:true,channels:mid.animationChannels[id]};
      console.log('actual clip passed',id,mid.duration);
    }
    // Round 35.5: exact source slopes remain visible when paused/scrubbed.
    const runValues=[];
    for(const [id,points] of [['run',[.44]],['walk-to-run',[0.,1.,1.5]],['run-stop',[.44,2.10,2.5]]]){
      await p.locator('[data-action="'+id+'"]').click();await readyClip(id);await pause();
      const r=[];for(const t of points){await seek(t);const y=await state();
        assert.ok(!y.playing);r.push({t,sourceMps:y.speedMps,nodeText:await p.locator('#root-speed').textContent()});
      }
      witness.sourceGroundSpeed??={};witness.sourceGroundSpeed[id]=r;
      if(id==='run'){
        assert.ok(Math.abs(r[0].sourceMps-1.719775)<.006,JSON.stringify(r));
        assert.equal(r[0].nodeText,'1.72');
        await p.locator('[data-speed="2"]').click();close((await state()).speedMps,r[0].sourceMps,1e-6);
        await p.locator('[data-speed="1"]').click();
        await check('viewer_v8_09_paused_source_speed.png','run','R35.5: source velocity at 0.44 s independent of pause/playback rate');
      }else if(id==='walk-to-run')assert.ok(r[2].sourceMps > r[0].sourceMps+1.1,JSON.stringify(r));
      else assert.ok(r[0].sourceMps>2.4&&r[2].sourceMps<.085,JSON.stringify(r));
    }
    // Actual click. Pause during a fade, verify clock freeze and normalized weights,
    // then restart and verify no residual action influences.
    await p.evaluate(()=>{
      window.__fadeWitness=new Promise(resolve=>{
        let n=0;
        function observe() {
          const s=window.suzuViewer.getState();
          if(s.id==='walk'&&s.blendLeft>0) {
            // Real DOM click freezes at the witnessed mixed pose, including on a slow CPU.
            document.querySelector('#play').click();resolve(s);
          } else if(++n<=1200)requestAnimationFrame(observe);
          else resolve(null);
        }
        requestAnimationFrame(observe);
      });
      return true;
    });
    await p.locator('[data-action="walk"]').click();
    const blend=await p.evaluate(()=>window.__fadeWitness);
    assert.ok(blend&&blend.blendLeft>0);
    const mixed=Object.values(blend.layers).reduce((sum,x)=>sum+x.weight,0);
    close(mixed,1,1e-5);
    await pause();const t0=await state();await p.waitForTimeout(130);const t1=await state();
    close(t0.time,t1.time,1e-8);close(t0.blendLeft,t1.blendLeft,1e-8);
    await p.locator('#play').click();await readyClip('walk');
    witness.transition={effectiveSeconds:blend.fadeSeconds,liveLayerWeights:blend.layers,pausedStable:true};
    await pause();
    for(const x of [.5,1,1.5,2,1]){
      await p.locator('[data-speed="'+x+'"]').click();const po=await state();close(po.speed,x);
      assert.equal(await p.locator('[data-speed="'+x+'"]').getAttribute('aria-pressed'),'true');
      witness.rates.push(x);
    }
    await p.locator('#grid').click();assert.equal((await state()).grid,false);
    await p.locator('#grid').click();assert.equal((await state()).grid,true);
    witness.gridToggle=true;
    for(const view of ['half','back','side','full','face']){
      await p.locator('[data-view="'+view+'"]').click();const s=await state();
      assert.equal(s.view,view);
      if(view==='face')assert.ok(s.irisViewportNDC.length===2&&s.irisViewportNDC.every(x=>Math.abs(x[0])<.92&&Math.abs(x[1])<.93));
      witness.cameras[view]={actualPosition:s.cameraPosition,actualTarget:s.orbitTarget,irisViewportNDC:s.irisViewportNDC};
    }
    for(const [id,expect] of Object.entries(canonical)){
      await p.locator('[data-expression="'+id+'"]').click();const st=await state();
      assert.equal(st.expressionMode,'manual');assert.equal(st.playing,false);
      assert.deepEqual(Object.keys(st.morphWeights).sort(),Object.keys(expect).sort());
      for (const [k,v] of Object.entries(expect)) close(st.morphWeights[k],v,3e-6);
      witness.expressions[id]=st.morphWeights;
      if(id==='wink')await check('viewer_v8_04_face_wink.png','walk','exact signed native wink in face camera');
    }
    await p.locator('[data-expression="neutral"]').click();assert.equal((await state()).expressionMode,'timeline');
    await p.locator('[data-view="half"]').click();
    for(const light of ['left','right','back','front']){
      await p.locator('[data-light="'+light+'"]').click();assert.equal((await state()).light,light);witness.lights.push(light);
    }
    for(const mode of ['clay','wire','shaded']){
      await p.locator('[data-mode="'+mode+'"]').click();assert.equal((await state()).mode,mode);witness.modes.push(mode);
      if(mode==='clay')await check('viewer_v8_05_clay.png','walk','real native shaded shape, gray inspection materials');
      if(mode==='wire')await check('viewer_v8_06_wire.png','walk','live outline and underlying mesh geometry');
    }
    await p.locator('[data-view="full"]').click();
    await p.locator('#demo').click();
    for(const [i,id] of chain.entries()){
      await p.waitForFunction(([key,idx])=>{const s=window.suzuViewer.getState();return s.demo&&s.id===key&&s.demoIndex===idx},[id,i]);
      await readyClip(id);const actual=await state();witness.demo.push(id);
      if(id==='walk-to-run')await check('viewer_v8_07_game_chain.png',id,'automatic third game-demo state; true chain indicator');
      // Actual UI seek to the last sample; this test need not spend 27 s
      // watching the dwell times, but uses the same natural transition path.
      await seek(actual.duration-.05);
    }
    await p.waitForFunction(()=>!window.suzuViewer.getState().demo&&window.suzuViewer.getState().id==='idle');
    assert.deepEqual(witness.demo,chain);
    await pause();await p.locator('[data-action="cheer"]').click();await readyClip('cheer');await pause();await seek(2.);
    await p.setViewportSize({width:390,height:844});
    await raf();
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390);
    assert.ok((await p.locator('#scene').boundingBox()).width>355);
    await check('viewer_v8_08_mobile.png','cheer','responsive 390×844 viewport, same signed asset and actual render');
    for(const [k,a] of Object.entries(witness.errors))assert.equal(a.length,0,k+': '+JSON.stringify(a));
    witness.complete=true;
    console.log('actual offline full viewer PASS',JSON.stringify({clips:Object.keys(witness.actions).length,demo:witness.demo,images:witness.images.length,ms:witness.firstActualRenderMs,failed:witness.errors}));
  } finally {await browser.close();}
}
run().catch(e=>{witness.failure=e.stack;console.error(e);process.exitCode=1;}).finally(()=>{
  writeFileSync(join(dest,'viewer_v8_playwright.json'),JSON.stringify(witness,null,2)+'\n');
});
