#!/usr/bin/env node
import { createHash } from 'node:crypto';
import { createReadStream, existsSync } from 'node:fs';
import { mkdir, readFile, realpath, rename, stat, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';

const require=createRequire(import.meta.url);
const here=dirname(fileURLToPath(import.meta.url));
export const FPS=30, stageSize=[1920,1080], cameraSequence=['front','left45','left90','back'];
export const finalClip='Suzu V6 | Starlight Step', fixtureClip='Suzu V5 native 11.4s performance';
const shellNames=new Set(['front','multi',...cameraSequence.map(v=>'peak_'+v)]);
const rawPaths={
  '/stage.mjs':join(here,'capture_dance_scene.mjs'),
  '/three/three.module.min.js':'build/three.module.min.js',
  '/three/three.core.min.js':'build/three.core.min.js',
  '/three/addons/loaders/GLTFLoader.js':'examples/jsm/loaders/GLTFLoader.js',
  '/three/addons/utils/BufferGeometryUtils.js':'examples/jsm/utils/BufferGeometryUtils.js',
};
const html=`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Suzu V6: headless capture</title>
<style>html,body,canvas{display:block;margin:0;background:#eeeaf2}</style><script type="importmap">{"imports":{"three":"/three/three.module.min.js","three/addons/":"/three/addons/"}}</script>
<script type="module" src="/stage.mjs"></script>`;

export function framePlan({count,fixture=false,samples=null}) {
  if (!Number.isSafeInteger(count)||count<1) throw Error('count must be a positive integer');
  if (!fixture && (count<420||count>480)) throw Error('final count must be within 420–480 inclusive');
  if (samples!==null && !fixture) throw Error('discrete --samples are for the internal fixture only');
  if (samples===null) return [...Array(count).keys()];
  if (!Array.isArray(samples)||!samples.length||samples.some(n=>!Number.isSafeInteger(n)||n<0||n>=count)) throw Error('fixture sample out of range');
  if (samples.some((n,k)=>k && n<=samples[k-1])) throw Error('fixture samples must be strictly increasing');
  return samples;
}
export function prioritizedPhaseOrder(chronological, selector) {
  if(!selector)return chronological.slice();
  const seen=new Set(),member=new Set(chronological),ordered=[];
  for(const span of selector.split(',')){
    const m=/^(\d+)(?:-(\d+))?$/.exec(span);
    if(!m) throw Error('invalid --priority span '+span);
    const lo=Number(m[1]),hi=Number(m[2]??m[1]);
    if(!Number.isSafeInteger(lo)||!Number.isSafeInteger(hi)||lo>hi || hi-lo>chronological.length)
      throw Error('invalid --priority range '+span);
    for(let f=lo;f<=hi;f++){
      if(!member.has(f))throw Error('priority frame outside capture: '+f);
      if(seen.has(f))throw Error('priority ranges overlap at '+f);
      ordered.push(f);seen.add(f);
    }
  }
  return ordered.concat(chronological.filter(n=>!seen.has(n)));
}
export function clipTimeIsValid(first,last,count,fixture=false) {
  const end=(count-1)/FPS, eps=2e-5; // glTF sampler times are Float32
  return Number.isFinite(first)&&Number.isFinite(last) &&
    (fixture ? first<=1/FPS+eps && last>=end-eps && last<=count/FPS+eps :
     Math.abs(first)<eps && last>=end-eps && last<=count/FPS+eps);
}
export function isStarlightBody(m) {
  // Non-artistic guard: rejects the demonstrated exporter failure (new face
  // track glued to archived static hips), even if its clip name and t=15 pass.
  return m && m.turn_phrase_heading_delta_abs>=340 && m.turn_phrase_heading_delta_abs<=410 &&
    m.hip_span_xz_m?.some(v=>v>=0.10) &&
    m.left_step_range_xz_m>=0.09 && m.right_step_range_xz_m>=0.09 &&
    m.wrist_y_span_m?.length===2 && m.wrist_y_span_m.every(v=>v>=0.17) &&
    m.ankle_y_span_m?.length===2 && m.ankle_y_span_m.every(v=>v>=0.025);
}
export function viewRect(view) {
  const i=cameraSequence.indexOf(view);
  if (i<0) throw Error('unknown view: '+view);
  return [i%2*960,i<2?540:0,960,540];
}
const hashData=b=>createHash('sha256').update(b).digest('hex');
const hashFile=async p=>{
  const h=createHash('sha256');
  for await(const b of createReadStream(p)) h.update(b);
  return h.digest('hex');
};
const atomic=async (fl,data)=>{
  const temp=fl+'.partial'; await writeFile(temp,data); await rename(temp,fl);
};
const validFrame=(n,count)=>Number.isInteger(n)&&n>=0&&n<count;
const validPeak=(p,count)=>p && validFrame(p.frame,count)&&cameraSequence.includes(p.view)&&
   typeof p.title==='string'&&!!p.title.trim();
const verifyPeakPlan=(peaks,count)=>{
  if(!Array.isArray(peaks)||peaks.length!==12||new Set(peaks.map(p=>p?.frame)).size!==12||
     peaks.some(p=>!validPeak(p,count)))
    throw Error('--peaks requires 12 distinct in-range {frame,view,title} entries');
  return peaks;
};
export function makeWipPlan(p,count){
  const hero=p?.hero, checks=p?.checks;
  if(!Array.isArray(hero)||hero.length!==8||new Set(hero.map(p=>p?.frame)).size!==8||
     hero.some(h=>!validPeak(h,count)))throw Error('WIP needs 8 unique actual {frame,view,title} poses');
  if(!Array.isArray(checks)||checks.length!==2||new Set(checks.map(p=>p?.frame)).size!==2||
     checks.some(q=>!q||!validFrame(q.frame,count)||typeof q.title!=='string'||!q.title.trim()))
    throw Error('WIP needs two distinct synchronized {frame,title} four-view checks');
  return {hero,checks,frames:[...new Set([...hero,...checks].map(x=>x.frame))].sort((a,b)=>a-b)};
}
const help=`Capture an exact Suzu dance GLB, not a screen recording. Required:
  node tools/v6/capture_dance.mjs --glb PATH --source-sha HEX --three ROOT --out NEW_DIR
Options:
  --chromium PATH   explicit Chrome for Testing, or use Playwright's installed Chromium
  --count 450       delivery frames (native f1…f450 ⇒ GLB samples 0…449)
  --jobs 1          independent Chromium shards, 1–4; default one interleaved frame loop
  --peaks FILE     additionally render 12 full-res physical angle samples; see usage
  --only-peaks     render strict 12-peak plan only in a new scratch directory
  --wip-plan FILE  Round26.5 gate: eight actual poses + two synchronous grids; no video
  --priority EXPR  capture specific early review windows first (zero based; e.g. 164-194,292-321)
  --native-first N production-only Blender frame number for t=0 (default 1)
  --fixture --count 342 --samples 0,1,30,120,341  internal signed Stage 3 smoke run
`;

async function main() {
  const {values:a}=parseArgs({ options:{
    glb:{type:'string'}, 'source-sha':{type:'string'}, three:{type:'string'}, out:{type:'string'},
    chromium:{type:'string'}, count:{type:'string'}, jobs:{type:'string'}, peaks:{type:'string'},
    'only-peaks':{type:'boolean'}, 'wip-plan':{type:'string'}, fixture:{type:'boolean'}, samples:{type:'string'},
    'native-first':{type:'string'}, priority:{type:'string'}, help:{type:'boolean'},
  }});
  if(a.help){console.log(help);return;}
  for(const k of ['glb','source-sha','three','out']) if(!a[k]) throw Error('missing --'+k+'\n'+help);
  if(!/^[0-9a-f]{64}$/.test(a['source-sha'])) throw Error('expected 64 lowercase SHA256 characters');
  const fixture=!!a.fixture, count=Number(a.count??(fixture?'342':'450')), jobs=Number(a.jobs??1);
  const nativeFirst=Number(a['native-first']??1);
  if(!Number.isSafeInteger(jobs)||jobs<1||jobs>4) throw Error('--jobs must be 1–4');
  if(!Number.isSafeInteger(nativeFirst)||nativeFirst<0) throw Error('--native-first must be >= 0');
  const expectedClip=fixture?fixtureClip:finalClip;
  const originalPlan=framePlan({count,fixture,samples:a.samples?.split(',').map(Number)??null});
  const model=await realpath(a.glb), three=await realpath(a.three), out=resolve(a.out);
  if(fixture && out.replaceAll('\\','/').includes('/previews/v6_gate4')) throw Error('fixtures cannot write into official preview paths');
  if(fixture && (a.peaks||a['wip-plan'])) throw Error('the signed Gate3 fixture cannot produce gate pose boards');
  if(a['wip-plan']&&(a.peaks||a['only-peaks'])) throw Error('--wip-plan is a separate stage, with no formal peaks or videos');
  if(a['wip-plan']&&!out.replaceAll('\\','/').includes('wip')) throw Error('keep WIP frames in a path marked wip');
  if(a['only-peaks']&&!a.peaks) throw Error('--only-peaks needs --peaks plan');
  const {version}=JSON.parse(await readFile(join(three,'package.json'),'utf8'));
  if(version!=='0.180.0') throw Error('expected pinned Three.js 0.180.0; got '+version);
  const sha=await hashFile(model);
  if(sha!==a['source-sha']) throw Error('GLB SHA-256 mismatch: '+sha);
  const wip=a['wip-plan']?makeWipPlan(JSON.parse(await readFile(a['wip-plan'],'utf8')),count):null;
  const peaks=wip?.hero??(a.peaks?verifyPeakPlan(JSON.parse(await readFile(a.peaks,'utf8')),count):[]);
  const byFrame=new Map(peaks.map(x=>[x.frame,x]));
  const wipGrids=new Set(wip?.checks.map(x=>x.frame)??[]);
  const plan=wip?.frames??(a['only-peaks']?[...byFrame.keys()].sort((i,j)=>i-j):originalPlan);
  const doNormal=f=>wip?wipGrids.has(f):!a['only-peaks'];
  if(a.priority && (wip||a['only-peaks']))throw Error('raw early playback --priority is for the full capture pass');
  const priorityOrder=prioritizedPhaseOrder(plan,a.priority);
  const allowed=new Set(plan);
  if(existsSync(out)) throw Error('--out must not exist to prevent stale prior renders: '+out);
  await mkdir(dirname(out),{recursive:true}); await mkdir(out); await mkdir(join(out,'frames')); if(a.priority)await mkdir(join(out,'ready_samples'));
  const fixtureTag=fixture?'fixture':wip?'wip':'dance';
  const records=new Map(), workers=[];
  const pngSizes={width:stageSize[0],height:stageSize[1]};
  const guard=a['only-peaks']?new Set(peaks.map(x=>'peak_'+x.view)):shellNames;
  const maxPng=12*1024*1024;
  let origin;
  const handle=async (req,res)=>{
    const uri=new URL(req.url,origin||'http://127.0.0.1');
    if(req.method==='POST'){
      const m=/^\/r\/([a-z0-9_]+)\/(\d{1,4})$/.exec(uri.pathname);
      if(!m||!guard.has(m[1])||!allowed.has(Number(m[2]))) {res.writeHead(404).end();return;}
      const kind=m[1], frame=Number(m[2]), peak=byFrame.get(frame);
      if((kind==='front'||kind==='multi')&&!doNormal(frame)){res.writeHead(404).end();return;}
      if(kind.startsWith('peak_')&&kind!=='peak_'+peak?.view) {res.writeHead(404).end();return;}
      const id=kind+'/'+frame;
      if(records.has(id)) throw Error('duplicate renderer submission: '+id);
      const number=String(frame).padStart(4,'0'), name=`${fixtureTag}_${kind}_${number}.png`;
      const chunks=[]; let size=0;
      for await(const b of req){ size+=b.length; if(size>maxPng)throw Error('PNG too large'); chunks.push(b); }
      const data=Buffer.concat(chunks);
      if(data.length<128 || data.subarray(0,8).toString('hex')!=='89504e470d0a1a0a' ||
         data.readUInt32BE(16)!==pngSizes.width || data.readUInt32BE(20)!==pngSizes.height)
        throw Error('renderer PNG malformed for '+id);
      await atomic(join(out,'frames',name),data);
      records.set(id,{file:'frames/'+name,sha256:hashData(data),bytes:data.length});
      res.writeHead(201).end('ok');return;
    }
    if(req.method!=='GET'){res.writeHead(405).end();return;}
    if(uri.pathname==='/'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}).end(html);return;}
    const path=uri.pathname==='/source.glb'?model:rawPaths[uri.pathname]?
      (uri.pathname==='/stage.mjs'?rawPaths[uri.pathname]:join(three,rawPaths[uri.pathname])):null;
    if(!path){res.writeHead(404).end();return;}
    const size=(await stat(path)).size;
    res.writeHead(200,{'Content-Type':uri.pathname==='/source.glb'?'model/gltf-binary':'text/javascript; charset=utf-8',
       'Content-Length':size,'Cache-Control':'no-store'});
    createReadStream(path).on('error',error=>res.destroy(error)).pipe(res);
  };
  const server=createServer((req,res)=>handle(req,res).catch(error=>{
    console.error(error.message); if(!res.headersSent)res.writeHead(500); res.end(error.message);
  }));
  await new Promise((yes,no)=>{server.once('error',no);server.listen(0,'127.0.0.1',yes)});
  origin='http://127.0.0.1:'+server.address().port;
  let complete=false;
  const manifest={
    schema:'suzu_v6_gate4a_webgl_capture_v1', nonfinal_fixture:fixture, declared_frames:count, frames_sampled:plan, fps:FPS,
    source:{name:resolve(model).split(/[\\/]/).at(-1), sha256:sha, bytes:(await stat(model)).size},
    sampling:{portable_first_frame:0,native_blender_first_frame:nativeFirst,period:'1/30',only_peaks:!!a['only-peaks'],wip:wip?'r26_5':null,early_capture_priority:a.priority??null},
    nonfinal_wip:!!wip, synchronized_wip_check_frames:wip?.checks??[],
    output_pixels:stageSize, view_order:cameraSequence,
    view_rectangles_bottom_left:Object.fromEntries(cameraSequence.map(v=>[v,viewRect(v)])),
    dependencies:{three:version,playwright:require('playwright/package.json').version}, peaks, workers:[],
  };
  const t=Date.now();
  async function share(shard,index) {
    const {chromium}=require('playwright');
    const runner=await chromium.launch({executablePath:a.chromium?resolve(a.chromium):undefined,headless:true,
      args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader',
        '--disable-background-networking','--no-first-run','--disable-features=Translate,MediaRouter']});
    workers.push(runner);
    const browser=await runner.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1,
       serviceWorkers:'block',colorScheme:'light',reducedMotion:'reduce'});
    await browser.route('**/*',route=> new URL(route.request().url()).origin===origin?route.continue():route.abort());
    const page=await browser.newPage();
    page.setDefaultTimeout(120_000);
    let error=null;
    page.on('pageerror',e=>{error=e; console.error('page error',e.message);});
    page.on('console',e=>{if(e.type()==='error'||e.type()==='warning')console.error('browser '+e.type()+': '+e.text());});
    await page.goto(origin,{waitUntil:'load'});
    await page.waitForFunction(()=>typeof globalThis.suzuInit==='function');
    const info=await page.evaluate(opts=>globalThis.suzuInit(opts), {expectedClip,fixture,count});
    if(!clipTimeIsValid(info.clip.first,info.clip.last,count,fixture))
      throw Error('GLB key range does not fit native time mapping: '+JSON.stringify(info.clip));
    if(!fixture && !isStarlightBody(info.physical_motion))
      throw Error('Not portable 4A body dynamics (check archived NLA/single-name re-label): '+JSON.stringify(info.physical_motion));
    manifest.workers[index]={browser:runner.version(),info};
    const saved=[];
    for(const f of shard){
      if(error)throw error;
      const peak=byFrame.get(f)?.view??null;
      const normal=doNormal(f);
      const r=await page.evaluate(opts=>globalThis.suzuCapture(opts),
        {f,time:f/FPS,normal,peak});
      const files={};
      const roles=(normal?['front','multi']:[]).concat(peak?['peak_'+peak]:[]);
      for(const role of roles) {
        const picked=records.get(role+'/'+f);
        if(!picked) throw Error('missing saved PNG '+role+'/'+f);
        files[role]=picked;
      }
      const ready={frame:f,source_time_fps30:[f,FPS],native_blender_frame:f+nativeFirst,
        actual_mixer_time:r.observed,scene_pose_digest:r.pose,joint_world_blender_m:r.joints,face_morph_weights:r.face,files};
      saved.push(ready);
      // Early review reads only fully hashed files and retains exactly the
      // same authored image bits to use for the formal 450 frame mux.
      if(a.priority) await atomic(join(out,'ready_samples',String(f).padStart(4,'0')+'.json'),
          JSON.stringify({source_glb_sha256:sha,...ready})+'\n');
      if(f%15===0||f===shard.at(-1)) console.log(JSON.stringify({
        capture:f,shard:index,of:shard.length,local_index:saved.length,seconds:Math.round((Date.now()-t)/100)/10}));
    }
    if(error)throw error;
    await runner.close();
    return saved;
  }
  try {
    const shards=Array.from({length:Math.min(jobs,plan.length)},()=>[]);
    priorityOrder.forEach((f,i)=>shards[i%shards.length].push(f));
    manifest.samples=(await Promise.all(shards.map(share))).flat().sort((x,y)=>x.frame-y.frame);
    if(await hashFile(model)!==sha) throw Error('source GLB changed during capture');
    if(manifest.samples.length!==plan.length || manifest.samples.some((x,i)=>x.frame!==plan[i])) throw Error('sample order drop');
    manifest.elapsed_seconds=(Date.now()-t)/1000;
    manifest.dependencies.three_served_files_sha256=Object.fromEntries(await Promise.all(
      Object.entries(rawPaths).filter(([url])=>url.startsWith('/three/')).map(async ([url,p])=>[p,await hashFile(join(three,p))])));
    await atomic(join(out,'capture_manifest.json'),JSON.stringify(manifest,null,2)+'\n');
    complete=true;
  } finally {
    await Promise.allSettled(workers.map(b=>b.close())); server.closeAllConnections();
    await new Promise(yes=>server.close(yes));
    if(!complete) console.error('Incomplete capture; do not encode: '+out);
  }
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))
  main().catch(error=>{console.error(error.stack??error);process.exitCode=1;});
