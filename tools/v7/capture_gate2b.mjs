#!/usr/bin/env node
// Continuous offline optical capture. Run through Chromium on a localhost-only
// server. Review early samples from ready/f####.json; they are the same inputs
// kept for final MP4, not double-rendered or time-stretched.
import {createHash} from 'node:crypto';
import {existsSync} from 'node:fs';
import {createReadStream} from 'node:fs';
import {readFile,writeFile,realpath,mkdir,rename,stat} from 'node:fs/promises';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import {dirname,resolve,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';
const require=createRequire(import.meta.url), here=dirname(fileURLToPath(import.meta.url));
const list={
 '/lib/build/three.module.min.js':'build/three.module.min.js','/lib/build/three.core.min.js':'build/three.core.min.js',
 '/lib/addons/loaders/GLTFLoader.js':'addons/loaders/GLTFLoader.js','/lib/addons/utils/BufferGeometryUtils.js':'addons/utils/BufferGeometryUtils.js',
};
const pageHtml='<!doctype html><meta charset=utf-8><style>html,body,canvas{margin:0;padding:0;display:block;background:#eee9f5}</style><script type="importmap">{"imports":{"three":"/lib/build/three.module.min.js","three/addons/":"/lib/addons/"}}</script><script type="module" src="/scene.mjs"></script>';
const count=600, sourceIndex=(f)=>5520+4*(f-1);
const shab=(b)=>createHash('sha256').update(b).digest('hex');
async function sha(p){ const h=createHash('sha256');for await(const b of createReadStream(p))h.update(b);return h.digest('hex'); }
async function atomic(p,x){const q=p+'.partial';await writeFile(q,x);await rename(q,p);}
const id=(f)=>String(f).padStart(4,'0');
export const reviewFrames=Array.from({length:40},(_,i)=>1+Math.round(i*599/39));
export const priorityFrames=[404,127,1,600,...Array.from({length:51},(_,i)=>382+i)].filter((x,i,a)=>a.indexOf(x)===i);
export const deploymentOrder=priority=>[...(priority?priorityFrames:[]),...Array.from({length:600},(_,i)=>i+1)].filter((x,i,a)=>a.indexOf(x)===i);
const help='node capture_gate2b.mjs --glb assets/suzu_final.glb --sha HEX --clip EXACT --three viewer/vendor/three --chrome /path/to/chrome-headless-shell --out NEW_DIR [--jobs 1..4] [--priority] [--scout 1,127,404]';
async function main(){
  const {values:a}=parseArgs({options:{glb:{type:'string'},sha:{type:'string'},clip:{type:'string'},three:{type:'string'},chrome:{type:'string'},out:{type:'string'},jobs:{type:'string'},scout:{type:'string'},priority:{type:'boolean'},help:{type:'boolean'}}});
  if(a.help){console.log(help);return;}
  for(const k of ['glb','sha','clip','three','out'])if(!a[k])throw Error('missing --'+k+'\n'+help);
  if(!/^[0-9a-f]{64}$/.test(a.sha))throw Error('expected exact lowercase sha256');
  const n=Number(a.jobs??1);
  if(!Number.isInteger(n)||n<1||n>4)throw Error('jobs must be 1..4');
  const glb=await realpath(a.glb), three=await realpath(a.three), out=resolve(a.out), scout=a.scout!==undefined;
  if(await sha(glb)!==a.sha)throw Error('portable source hash mismatch');
  if(existsSync(out))throw Error('out must be brand new to avoid mixed frame hashes');
  if(scout&&!/(scout|fixture|probe)/i.test(out))throw Error('non-final scout needs marked output path');
  const plan=scout?a.scout.split(',').map(Number):deploymentOrder(a.priority);
  if((scout&&plan.length>60)||plan.some(x=>!Number.isInteger(x)||x<1||x>count)||new Set(plan).size!==plan.length)throw Error('bad frame plan');
  await mkdir(join(out,'frames'),{recursive:true});await mkdir(join(out,'ready'));
  const assets=Object.fromEntries(Object.entries(list).map(([r,p])=>[r,join(three,p)]));
  const libs=Object.fromEntries(await Promise.all(Object.entries(assets).map(async([r,p])=>[r,await sha(p)])));
  assets['/asset.glb']=glb;assets['/scene.mjs']=join(here,'capture_gate2b_scene.mjs');
  const browsers=[],pending=new Map(),allowed=new Set([0,...plan]);
  const browserInfo=[], outRecords=[];
  let origin;
  const http=createServer((rq,rs)=>handle(rq,rs).catch(e=>{console.error(e.message);if(!rs.headersSent)rs.writeHead(500);rs.end(e.message);}));
  const handle=async(rq,rs)=>{
    const p=new URL(rq.url,origin??'http://127.0.0.1').pathname;
    if(rq.method==='GET'){
      if(p==='/'){rs.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end(pageHtml);return;}
      if(!Object.prototype.hasOwnProperty.call(assets,p)){rs.writeHead(404).end();return;}
      rs.writeHead(200,{'content-type':p==='/asset.glb'?'model/gltf-binary':'text/javascript; charset=utf-8',
         'cache-control':'no-store','content-length':(await stat(assets[p])).size});
      createReadStream(assets[p]).once('error',e=>rs.destroy(e)).pipe(rs);return;
    }
    const m=/^\/frame\/(front|multi)\/(\d{1,4})$/.exec(p);
    if(rq.method!=='POST'||!m||!allowed.has(Number(m[2]))){rs.writeHead(404).end();return;}
    const f=Number(m[2]), key=m[1]+'/'+f, file='frames/'+m[1]+'_f'+id(f)+'.png';
    if(pending.has(key))throw Error('duplicate raw optical frame '+key);
    const parts=[];let size=0;
    for await(const d of rq){parts.push(d);size+=d.length;if(size>10*1024*1024)throw Error('PNG input too large');}
    const data=Buffer.concat(parts);
    if(data.length<128||data.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||data.readUInt32BE(16)!==1920||data.readUInt32BE(20)!==1080)throw Error('wrong true raster size '+key);
    const row={file,sha256:shab(data),bytes:size};
    pending.set(key,row);await atomic(join(out,file),data);rs.writeHead(201).end('ok');
  };
  await new Promise((y,n)=>{http.once('error',n);http.listen(0,'127.0.0.1',y);});
  origin='http://127.0.0.1:'+http.address().port;
  const started=performance.now();
  const now=()=>((performance.now()-started)/1000).toFixed(2);
  const playwright=require('playwright');
  let finalWritten=false;
  async function worker(jobs,k){
    const browser=await playwright.chromium.launch({headless:true,executablePath:a.chrome?resolve(a.chrome):undefined,
      args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-background-networking','--disable-extensions','--no-first-run','--font-render-hinting=none']});
    browsers.push(browser);
    const c=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1,serviceWorkers:'block'});
    await c.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
    const p=await c.newPage();p.setDefaultTimeout(120000);
    let error=null;p.on('pageerror',e=>{error=e; console.error('page error',e.message);});
    p.on('console',q=>{if(q.type()==='error')console.error('browser error:',q.text());});
    await p.goto(origin); await p.waitForFunction(()=>typeof globalThis.initSuzu2B==='function');
    const info=await p.evaluate(cfg=>globalThis.initSuzu2B(cfg),{clipName:a.clip,scout});
    if(info.three!=='180')throw Error('Expected locked Three.js r180; got '+info.three);
    browserInfo[k]={browser:browser.version(),...info};
    console.log(JSON.stringify({worker:k,online_seconds:now(),renderer:info.device,clip:info.clip}));
    if(k===0)await p.evaluate(()=>globalThis.backgroundSuzu2B());
    for(const f of jobs){
      if(error)throw error;
      const q=await p.evaluate(f=>globalThis.captureSuzu2B(f),f);
      const files=Object.fromEntries(['front','multi'].map(t=>[t,pending.get(t+'/'+f)]));
      if(!files.front||!files.multi)throw Error('partial raw optic on frame '+f);
      const r={frame1:f,time_fraction:[f-1,30],source_frame0:scout?null:sourceIndex(f),actual_seek_time:q.observed,
        actual_bones_and_morph_digest:q.hash,witness_bone_positions_blender_m:q.ww,witness_face_weights:q.ff,files};
      await atomic(join(out,'ready','f'+id(f)+'.json'),JSON.stringify(r)+'\n');
      outRecords.push(r);
      if(outRecords.length<8||outRecords.length%10===0||outRecords.length===plan.length)
        console.log(JSON.stringify({frame:f,worker:k,complete:outRecords.length,total:plan.length,seconds:now()}));
    }
    if(error)throw error;
    await browser.close();
  }
  try{
    const files=Array.from({length:Math.min(n,plan.length)},()=>[]);
    plan.forEach((f,i)=>files[i%files.length].push(f));
    await Promise.all(files.map(worker));
    const sorted=outRecords.sort((a,b)=>a.frame1-b.frame1);
    if(sorted.length!==plan.length||(!scout&&sorted.some((x,i)=>x.frame1!==i+1)))throw Error('missing frame');
    if(await sha(glb)!==a.sha)throw Error('GLB changed mid-capture');
    const basis={front:pending.get('front/0'),multi:pending.get('multi/0')};
    const doc={schema:'suzu-v7-r31-gate2b-true-portable-optics-v1',nonfinal_scout:scout,asset:{file:glb.split('/').at(-1),sha256:a.sha,bytes:(await stat(glb)).size},
      native:[1,600],portable_times:'0/30 .. 599/30 inclusive; right endpoint 20.0 is outside MP4 footage',fps:30,
      role_canvas_px:[1920,1080],raw_optical_frame_counts:{front:sorted.length,multi:sorted.length},empty_studio:basis,
      lighting:browserInfo[0].optics,workers:browserInfo,libraries_sha256:libs,scene_helper_sha256:await sha(assets['/scene.mjs']),
      timings_seconds:Number(now()),frames:sorted};
    await atomic(join(out,'capture_manifest.json'),JSON.stringify(doc,null,2)+'\n');
    finalWritten=true;
  }finally{
    await Promise.allSettled(browsers.map(x=>x.close()));
    http.closeAllConnections();await new Promise(r=>http.close(r));if(!finalWritten)console.log('INCOMPLETE, do not encode '+out);
  }
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e.stack);process.exitCode=1;});
