#!/usr/bin/env node
// Private local Blender-derived geometry optical renderer. No external requests.
import {createHash} from 'node:crypto';
import {readFile,writeFile,realpath,mkdir,rename,stat} from 'node:fs/promises';
import {createReadStream} from 'node:fs';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import {dirname,resolve,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';

const here=dirname(fileURLToPath(import.meta.url)),require=createRequire(import.meta.url),{chromium}=require('playwright');
const html='<!doctype html><meta charset=utf-8><style>html,body,canvas{margin:0;padding:0;display:block}</style><script type=importmap>{"imports":{"three":"/lib/build/three.module.min.js","three/addons/":"/lib/addons/"}}</script><script type=module src="/scene.mjs"></script>';
const libs={'/lib/build/three.module.min.js':'build/three.module.min.js','/lib/build/three.core.min.js':'build/three.core.min.js',
 '/lib/addons/loaders/GLTFLoader.js':'addons/loaders/GLTFLoader.js','/lib/addons/utils/BufferGeometryUtils.js':'addons/utils/BufferGeometryUtils.js'};
const id=i=>String(i).padStart(3,'0'),sha=a=>createHash('sha256').update(a).digest('hex');
async function put(p,x){await writeFile(p+'.pending',x);await rename(p+'.pending',p);}
async function main(){
 const {values:a}=parseArgs({options:{optic:{type:'string'},proof:{type:'string'},three:{type:'string'},chrome:{type:'string'},out:{type:'string'},
    angles:{type:'string'},jobs:{type:'string'}}});
 for(const k of ['optic','proof','three','chrome','out'])if(!a[k])throw Error('Missing --'+k);
 const optic=await realpath(a.optic),three=await realpath(a.three),out=resolve(a.out),
   bound=JSON.parse(await readFile(a.proof)), scene=join(here,'turntable_scene.mjs');
 const n=Number(a.jobs??1);if(n<1||n>3||!Number.isInteger(n))throw Error('jobs 1–3');
 if(sha(await readFile(optic))!==bound.optical_static_glb_sha256||!bound.optical_only_unpublished_contains_no_motion_data)
   throw Error('Wrong frozen optical source');
 const plan=a.angles?a.angles.split(',').map(Number):Array.from({length:360},(_,i)=>i);
 if(new Set(plan).size!==plan.length||plan.some(f=>f<0||f>359||!Number.isInteger(f)))throw Error('Invalid exact angles');
 const valid=new Set(plan);
 await mkdir(join(out,'frames'),{recursive:true});
 const files=Object.fromEntries(Object.entries(libs).map(([r,p])=>[r,join(three,p)]));
 files['/asset.glb']=optic;files['/scene.mjs']=scene;
 const stored=new Map();let origin;
 const serve=createServer((rq,rs)=>handle(rq,rs).catch(e=>{if(!rs.headersSent)rs.writeHead(500);rs.end(e.message);}));
 async function handle(rq,rs){
   const p=new URL(rq.url,origin??'http://127.0.0.1').pathname;
   if(rq.method==='GET'){
     if(p==='/')return rs.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end(html);
     if(p==='/favicon.ico')return rs.writeHead(204).end();
     if(!Object.hasOwn(files,p))return rs.writeHead(404).end();
     rs.writeHead(200,{'content-type':p==='/asset.glb'?'model/gltf-binary':'text/javascript; charset=utf-8',
       'cache-control':'no-store','content-length':(await stat(files[p])).size});
     createReadStream(files[p]).once('error',e=>rs.destroy(e)).pipe(rs);return;
   }
   const m=/^\/frame\/(\d{1,3})$/.exec(p);
   if(rq.method!=='POST'||!m||!valid.has(Number(m[1])))return rs.writeHead(404).end();
   const f=Number(m[1]);if(stored.has(f))throw Error('Repeated raw optical frame '+f);
   const q=[];let size=0;for await(const b of rq){size+=b.length;if(size>10485760)throw Error('PNG too large');q.push(b);}
   const b=Buffer.concat(q);
   if(b.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||b.readUInt32BE(16)!==1920||b.readUInt32BE(20)!==1080)
    throw Error('Not native 1080p PNG');
   const qname='frames/f'+id(f)+'.png';
   await put(join(out,qname),b);
   stored.set(f,{file:qname,sha256:sha(b),bytes:size});
   rs.writeHead(201).end('ok');
 }
 await new Promise((yes,no)=>{serve.once('error',no);serve.listen(0,'127.0.0.1',yes);});
 origin='http://127.0.0.1:'+serve.address().port;
 const records=[],browsers=[],started=performance.now(),infos=[];
 async function worker(jobs,k){
   const b=await chromium.launch({headless:true,executablePath:resolve(a.chrome),
     args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader',
       '--disable-background-networking','--disable-extensions','--no-first-run','--font-render-hinting=none']});
   browsers.push(b);
   const ctx=await b.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1,serviceWorkers:'block'});
   await ctx.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
   const pg=await ctx.newPage(); pg.setDefaultTimeout(120000);
   let err;pg.on('pageerror',e=>{err=e;console.error(e.message);});
   pg.on('console',x=>{if(x.type()==='error')console.error('Renderer:',x.text());});
   await pg.goto(origin);await pg.waitForFunction(()=>typeof globalThis.initV7Turntable==='function');
   const info=await pg.evaluate(q=>globalThis.initV7Turntable(q),{meshCount:bound.meshes_count,expectedBounds:bound.model_bounds_blender_xyz_per_axis});
   if(info.three!=='180')throw Error('Wrong frozen Three build '+info.three);
   infos[k]={...info,chromium:b.version()};
   console.log('V7_NATIVE_CAMERA_INIT',k,JSON.stringify(info));
   for(const frame of jobs){
     if(err)throw err;
     const q=await pg.evaluate(frame=>globalThis.captureV7Turntable(frame),frame);
     const proof={frame0:frame,time:[frame,30],...q,...stored.get(frame)};
     if(!proof.sha256||proof.yaw_blender_deg!==-frame)throw Error('Proof absent or angle wrong');
     records.push(proof);
     if(records.length<6||records.length%12===0||records.length===plan.length)
       console.log('V7_NATIVE_ORBIT_FRAME',records.length+'/'+plan.length,frame,((performance.now()-started)/1000).toFixed(2));
   }
   if(err)throw err;
   await b.close();
 }
 try {
    const workers=Array.from({length:Math.min(plan.length,n)},()=>[]);
    plan.forEach((f,i)=>workers[i%workers.length].push(f));
    await Promise.all(workers.map(worker));
    if(records.length!==plan.length||new Set(records.map(x=>x.sha256)).size!==plan.length)throw Error('Duplicate or missing native poses');
    if(sha(await readFile(optic))!==bound.optical_static_glb_sha256)throw Error('Frozen source changed');
    const doc={schema:'suzu-v7-1080p-photographic-orbit-v1',basis:bound.source_blend_sha256,approved_pose_sha256:bound.source_gate1_presentation_sha256,
       static_optic_hash:bound.optical_static_glb_sha256,local_only_zero_external_requests:true,
       render_count:records.length,fully_wrapped:records.length===360,pixels:[1920,1080],fps:30,
       native_360_one_deg_each_frame:true,frame_modulo_at_12s_repeat:false,
       original_3d_images_no_interpolation_no_resizing:true,workers:infos,
       three_sources:Object.fromEntries(await Promise.all(Object.entries(libs).map(async([k,v])=>[k,sha(await readFile(join(three,v)))]))),
       scene_script_sha256:sha(await readFile(scene)),elapsed_s:(performance.now()-started)/1000,
       frames:records.sort((x,y)=>x.frame0-y.frame0)};
    await put(join(out,'turntable_capture.json'),JSON.stringify(doc,null,2)+'\n');
 } finally {
    await Promise.allSettled(browsers.map(b=>b.close()));
    serve.closeAllConnections();await new Promise(ok=>serve.close(ok));
 }
}
main().catch(e=>{console.error(e.stack||e);process.exitCode=1;});
