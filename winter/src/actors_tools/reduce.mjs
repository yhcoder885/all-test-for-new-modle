import { MeshoptSimplifier as m } from 'meshoptimizer';
import fs from 'node:fs';
await m.ready;
const parts=JSON.parse(fs.readFileSync(0));
const out = parts.map(([pos,tri,attributes,targets,type])=>{
 const p=Float32Array.from(pos),i=Uint32Array.from(tri);
 let a=Float32Array.from(attributes);
 return targets.map((n,j)=>{
   if(n===0)return [];
   if(n*3>=i.length)return tri;
   // seam-locked decimation for close meshes. At distance relax UV and normal constraints.
   const weights=[.008,.008,.008,.013,.013].map(w=>j>0?w*.18:w);
   let [r,err]=m.simplifyWithAttributes(i,p,3,a,5,weights,null,n*3,1,['Prune','Permissive']);
   if(j>0&&r.length>n*4.5&&type==='hair'){
     let [l,_]=m.simplifySloppy(i,p,3,null,n*3,1);
     if(l.length>n*1.05)r=l;
   }
   return Array.from(r);
 });
});
console.log(JSON.stringify(out));
