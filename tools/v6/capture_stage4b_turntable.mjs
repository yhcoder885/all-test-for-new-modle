#!/usr/bin/env node
import {createHash} from 'node:crypto';
import {createReadStream} from 'node:fs';
import {mkdir,readFile,rename,stat,writeFile} from 'node:fs/promises';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';

const here=dirname(fileURLToPath(import.meta.url)),require=createRequire(import.meta.url);
export const SIGNED='c487e99304f3b11984d174fd52b34f91342eed2b574c74e167e94b232ba8e603';
const sig=b=>createHash('sha256').update(b).digest('hex');
export const phases=()=>Array.from({length:360},(_,i)=>i);
const atomic=async(p,b)=>{await writeFile(p+'.partial',b);await rename(p+'.partial',p);};
const pageHtml=`<!doctype html><meta charset="utf-8"><style>html,body,canvas{margin:0;display:block}</style><script type="importmap">{"imports":{"three":"/three/three.module.min.js","three/addons/":"/three/addons/"}}</script><script type="module" src="/turn.mjs"></script>`;
export async function main(){
  const {values:o}=parseArgs({options:{glb:{type:'string'},pose:{type:'string'},three:{type:'string'}, chromium:{type:'string'},
    out:{type:'string'},jobs:{type:'string'},'scout':{type:'boolean'}}});
  for(const n of ['glb','pose','three','out'])if(!o[n])throw Error('Missing --'+n);
  if(JSON.parse(await readFile(join(o.three,'package.json'),'utf8')).version!=='0.180.0')throw Error('Wrong THREE runtime');
  if(sig(await readFile(o.glb))!==SIGNED)throw Error('Wrong signed GLB bytes');
  const pose=await readFile(o.pose),f=JSON.parse(pose.toString());
  if(f.signed_GLTF_sha256!==SIGNED||f.mesh_witness.actual_opposed_shoe_intersections.length||
     f.mesh_witness.actual_hair_and_jacket_shell_intersections.length)throw Error('Native portfolio pose fails geometry');
  const plan=o.scout?[0,45,90,180,270,359]:phases();
  const jobs=Number(o.jobs??2);if(!Number.isInteger(jobs)||jobs<1||jobs>3)throw Error('jobs must be 1..3');
  await mkdir(o.out);const dir=resolve(o.out),raw=join(dir,'frames');await mkdir(raw);
  const rec=new Map(), workers=[], info=[];
  const files={
    '/turn.mjs':join(here,'capture_stage4b_turntable_scene.mjs'), '/pose.json':resolve(o.pose),'/model.glb':resolve(o.glb),
    '/three/three.module.min.js':join(o.three,'build','three.module.min.js'),
    '/three/three.core.min.js':join(o.three,'build','three.core.min.js'),
    '/three/addons/loaders/GLTFLoader.js':join(o.three,'examples','jsm','loaders','GLTFLoader.js'),
    '/three/addons/utils/BufferGeometryUtils.js':join(o.three,'examples','jsm','utils','BufferGeometryUtils.js')};
  const handle=async (q,r)=>{
    if(q.method==='POST'&&q.url.startsWith('/frame/')){
      const id=q.url.slice(7);if(!/^\d{1,3}$/.test(id)||!plan.includes(Number(id))||rec.has(Number(id)))throw Error('Invalid/duplicate frame '+id);
      const parts=[];let n=0;for await(const b of q){n+=b.length;if(n>12<<20)throw Error('PNG cap');parts.push(b);}
      const b=Buffer.concat(parts);
      if(b.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||b.readUInt32BE(16)!==1920||b.readUInt32BE(20)!==1080)
        throw Error('Not a native 1080p optical image '+id);
      const fn='turn_'+String(id).padStart(4,'0')+'.png';
      await atomic(join(raw,fn),b);rec.set(Number(id),{file:'frames/'+fn,sha256:sig(b),bytes:b.length});
      r.writeHead(201).end('OK');return;
    }
    if(q.method!=='GET')return r.writeHead(405).end();
    if(q.url==='/')return r.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}).end(pageHtml);
    if(!Object.hasOwn(files,q.url))return r.writeHead(404).end();
    r.writeHead(200,{'Content-Type':q.url.endsWith('.mjs')||q.url.endsWith('.js')?'text/javascript':
      q.url.endsWith('.json')?'application/json':'model/gltf-binary','Content-Length':(await stat(files[q.url])).size});
    createReadStream(files[q.url]).on('error',e=>r.destroy(e)).pipe(r);
  };
  const s=createServer((q,r)=>handle(q,r).catch(e=>{console.error(e.message);if(!r.headersSent)r.writeHead(500);r.end();}));
  await new Promise((yes,no)=>{s.once('error',no);s.listen(0,'127.0.0.1',yes)});
  const host='http://127.0.0.1:'+s.address().port,t0=Date.now();
  try{
    const {chromium}=require('playwright');
    const results=await Promise.all(Array.from({length:jobs},(_,id)=>(async()=>{
      const b=await chromium.launch({executablePath:o.chromium,headless:true,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader',
        '--enable-unsafe-swiftshader','--disable-background-networking','--no-first-run']});
      workers.push(b);const p=await b.newPage();p.setDefaultTimeout(120_000);
      await p.route('**/*',m=>new URL(m.request().url()).origin===host?m.continue():m.abort());
      let error=null;p.on('pageerror',e=>{error=e;});
      await p.goto(host);await p.waitForFunction(()=>typeof globalThis.bootTurntable==='function');
      info[id]=await p.evaluate(x=>globalThis.bootTurntable({expectedModelSha:x}),SIGNED);
      const local=[];
      for(let i=id;i<plan.length;i+=jobs){
        if(error)throw error;
        const n=plan[i],t=await p.evaluate(n=>globalThis.turntableSample(n,n),n);
        if(!rec.has(n))throw Error('Missing rendered frame '+n);
        local.push({...t,...rec.get(n)});
        if(n%15===0||o.scout)console.log('TURNTABLE_CAPTURE',n,local.length,Math.round((Date.now()-t0)/100)/10);
      }
      await b.close();return local;
    })()));
    const rows=results.flat().sort((a,b)=>a.frame-b.frame);
    if(rows.length!==plan.length||rows.some((r,i)=>r.frame!==plan[i])||
       new Set(rows.map(r=>r.held_pose_sha256)).size!==1||
       new Set(rows.map(r=>r.sha256)).size!==plan.length)
      throw Error('Incomplete, changing pose, or repeated optical image');
    if(sig(await readFile(o.glb))!==SIGNED||sig(await readFile(o.pose))!==sig(pose))throw Error('Input mutated during the draw');
    await atomic(join(dir,'turntable_capture.json'),JSON.stringify({schema:'suzu_v6_turntable_360',
      scout:!!o.scout,source_g_sha256:SIGNED,pose_json_sha256:sig(pose),frames:rows.length,
      camera_formula:'one sampled degree per frame in a 360-degree orbit about the held actual V6 model',
      loop_uses_359_then_0_no_duplicate_360_endpoint:true,fps:30,width:1920,height:1080,
      static_style:'Same verified V6 pose from native hero; recast shadow with fixed light, no moved model',
      renderer:info,seconds_per_capture_total:(Date.now()-t0)/1e3,samples:rows},null,2)+'\n');
  }finally{
    await Promise.allSettled(workers.map(x=>x.close()));s.closeAllConnections();await new Promise(y=>s.close(y));
  }
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e.stack);process.exitCode=1;});
