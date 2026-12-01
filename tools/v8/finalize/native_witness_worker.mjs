import fs from 'node:fs';
import {once} from 'node:events';
import {decodeNativePNG,buildNativePhase} from './suzu-native-atlas.mjs';
const [meta,pack]=process.argv.slice(2),D=JSON.parse(fs.readFileSync(meta)),B=fs.readFileSync(pack);
for(const [name,c] of Object.entries(D.frames)){
 const v=await decodeNativePNG(B.subarray(c.offset,c.offset+c.length),c.frames);
 for(let f=0;f<c.frames;f++){
  const o=buildNativePhase(v,f,c,D.mesh,{nativeAxes:true});
  for(const k of Object.keys(D.mesh))for(const q of [o[k].P,o[k].N]){
   if(!process.stdout.write(Buffer.from(q.buffer)))await once(process.stdout,'drain');
  }
 }
 console.error('NATIVE PNG evaluated every '+c.frames+' pose samples: '+name);
}
