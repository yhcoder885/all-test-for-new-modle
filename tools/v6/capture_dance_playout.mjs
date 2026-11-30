#!/usr/bin/env node
// Real local Chromium player check of the encoded Stage 4A MP4s at 1.0×.
// FFprobe timestamps, not display callback drop counts, remain the stream clock oracle.
import {createServer} from 'node:http';
import {createReadStream} from 'node:fs';
import {stat,writeFile,rename,realpath} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {join,resolve} from 'node:path';
import {parseArgs} from 'node:util';
const require=createRequire(import.meta.url);
const names=['dance_front_1080p.mp4','dance_multiangle_1080p.mp4'];
const home='<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#000}video{width:960px;height:540px}</style><video playsinline muted></video>';
async function sha(p) {
 const h=createHash('sha256'); for await(const buf of createReadStream(p))h.update(buf); return h.digest('hex');
}
async function main(){
 const {values:o}=parseArgs({options:{
  'media-dir':{type:'string'},'report':{type:'string'},'chromium':{type:'string'}, 'count':{type:'string'},'help':{type:'boolean'}
 }});
 if(o.help){console.log('Usage: capture_dance_playout.mjs --media-dir DIR --report FILE [--chromium BIN] [--count 450]');return;}
 if(!o['media-dir']||!o.report)throw Error('provide the exact encoded media-dir and report');
 const folder=await realpath(o['media-dir']), count=Number(o.count??450);
 if(!Number.isSafeInteger(count)||count<420||count>480)throw Error('unexpected sequence count');
 const items={};
 for(const name of names){const f=join(folder,name);items[name]={f,size:(await stat(f)).size,sha256:await sha(f)};}
 const server=createServer((req,res)=>{
    const u=new URL(req.url,'http://127.0.0.1'), n=u.pathname.slice(1);
    if(!n){res.writeHead(200,{'content-type':'text/html; charset=utf-8'}).end(home);return;}
    const found=items[n];
    if(!found){res.writeHead(404).end();return;}
    let start=0,end=found.size-1;
    if(req.headers.range){
      const r=/^bytes=(\d+)-(\d+)?$/.exec(req.headers.range);
      if(!r){res.writeHead(416).end();return;}
      start=+r[1];if(r[2])end=Math.min(end,+r[2]);
      if(start> end){res.writeHead(416).end();return;}
    }
    const headers={'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':end-start+1};
    if(req.headers.range)headers['Content-Range']='bytes '+start+'-'+end+'/'+found.size;
    res.writeHead(req.headers.range?206:200,headers);
    if(req.method==='HEAD')res.end();else createReadStream(found.f,{start,end}).on('error',e=>res.destroy(e)).pipe(res);
 });
 await new Promise((a,b)=>{server.once('error',b);server.listen(0,'127.0.0.1',a)});
 let app;
 try{
  const base='http://127.0.0.1:'+server.address().port;
  const {chromium}=require('playwright');
  app=await chromium.launch({executablePath:o.chromium?resolve(o.chromium):undefined,headless:true,
     args:['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling',
       '--disable-renderer-backgrounding','--mute-audio','--disable-background-networking']});
  const result={schema:'suzu_gate4a_chromium_actual_1x_playout',browser:app.version(),native_count:count,source_cached_before_playout:true,outputs:{}};
  for(const n of names){
   const context=await app.newContext({viewport:{width:960,height:540}});
   await context.route('**/*',r=>new URL(r.request().url()).origin===base?r.continue():r.abort());
   const page=await context.newPage();
   await page.goto(base);
   const r=await page.evaluate(async (src)=>{
    // Keep this playback measurement independent of HTTP range scheduling or
    // concurrent local I/O: the exact uploaded asset is fully cached first.
    const bytes=await (await fetch('/'+src)).blob();
    const stored=URL.createObjectURL(bytes);
    try {return await new Promise((yes,no)=>{

    const v=document.querySelector('video'), t=performance.now(), presented=new Map(), pauses=[];
    let started, last=-1;
    const fail=()=>no(Error(v.error?.message??'playback failed'));
    const id=setTimeout(()=>no(Error('playout timeout')),28000);
    v.src=stored;v.playbackRate=1;
    v.addEventListener('error',fail,{once:true});
    v.addEventListener('waiting',()=>pauses.push({at:v.currentTime,seconds:(performance.now()-t)/1000}));
    const frame=(ts,data)=>{
     const k=Math.round(data.mediaTime*30);
     presented.set(k,{s:data.mediaTime,n:data.presentedFrames,wall:(ts-t)/1000});last=k;
     if(!v.ended)v.requestVideoFrameCallback(frame);
    };
    v.requestVideoFrameCallback(frame);
    v.addEventListener('playing',()=>{if(started===undefined)started=performance.now()});
    v.addEventListener('ended',()=>{
      clearTimeout(id);
      const q=v.getVideoPlaybackQuality();
      const ids=[...presented.keys()];
      yes({wall_seconds_since_playing:(performance.now()-started)/1000,intrinsic_pixels:[v.videoWidth,v.videoHeight],
         playback_rate:v.playbackRate,media_duration:v.duration,ended:v.ended,displayed_distinct_ids:ids.length,first:ids[0],last,
         actual_video_frames_to_player:q.totalVideoFrames,display_decoder_dropped:q.droppedVideoFrames,
         waiting_report:pauses,presentation_missed_ids:[...Array(Math.round(v.duration*30)).keys()].filter(k=>!presented.has(k))});
    },{once:true});
    v.play().catch(e=>no(e));
   });} finally {URL.revokeObjectURL(stored);}
   },n);
   if(!r.ended||r.playback_rate!==1||r.intrinsic_pixels.join('x')!=='1920x1080'||
      Math.abs(r.media_duration-count/30)>1e-5||r.wall_seconds_since_playing<count/30-.5||
      r.wall_seconds_since_playing>count/30+2||r.first>1||r.last<count-2||
      (r.display_decoder_dropped>5&&r.display_decoder_dropped/r.actual_video_frames_to_player>.025))
     throw Error(n+' did not play to end at real speed: '+JSON.stringify(r));
   if(items[n].sha256!==await sha(items[n].f))throw Error('video was replaced during readback');
   result.outputs[n]={sha256:items[n].sha256,...r};
   console.log(n,JSON.stringify(r));
   await context.close();
  }
  const out=resolve(o.report);
  await writeFile(out+'.partial',JSON.stringify(result,null,2)+'\n'); await rename(out+'.partial',out);
 }finally{
  if(app)await app.close();server.closeAllConnections();
  await new Promise(a=>server.close(a));
 }
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
