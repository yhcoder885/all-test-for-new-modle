import { MeshoptSimplifier as m } from 'meshoptimizer';
import fs from 'node:fs';
await m.ready;
const kits=JSON.parse(fs.readFileSync("source_shape.json"));
let out={};
for(let [key,value] of Object.entries(kits)){
 let [P,I,A,count]=value;
 let i=Uint32Array.from(I),p=Float32Array.from(P),a=Float32Array.from(A);
 const faces=I.length/3;
 let middle=faces>20000?4930:faces>5500?1036:faces>2100?449:faces>810?215:102;
 if(count>45)middle=faces>1600?154:76;
 let far=faces>20000?670:faces>5500?144:faces>2100?68:faces>810?51:34;
 if(count>45)far=faces>1600?0:32;
 function reduce(goal,detail){
   if(!goal)return null;
   let [r,err]=m.simplifyWithAttributes(i,p,3,a,5,[.008,.008,.008,.002,.002].map(w=>w*detail),null,goal*3,1.,['Prune','Permissive']);
   if(r.length>goal*3.7){
     const [small,error]=m.simplifySloppy(i,p,3,null,goal*3,1);
     if(small.length>goal)r=small;
   }
   if(r.length===i.length||r.length===0)return null;
   const low=Uint16Array.from(r);
   return Buffer.from(low.buffer).toString('base64');
 }
 const low=reduce(middle,1.),tiny=reduce(far,.193);
 if(!low)continue;
 out[key]=[low,tiny];
 console.log(key,faces,'->',Math.floor(low.length/8),tiny?Math.floor(tiny.length/8):0,'×',count);
}
fs.writeFileSync('actors_indices.js','const costumeIndex='+JSON.stringify(out)+';\n');
