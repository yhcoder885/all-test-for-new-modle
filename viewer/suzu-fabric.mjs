import {decodeNativePNG,buildNativePhase} from './suzu-native-atlas.mjs';
/** Offline reader for the explicit SUZU_physical_surface_cache extension. No network other than the model, no CDN, no shader change. */
const EXT = 'SUZU_physical_surface_cache';
const states=new WeakMap();
const bounds=(v,l,h)=>Math.min(h,Math.max(l,v));
async function inflate(buffer,n) {
  const input=new Blob([buffer]).stream().pipeThrough(new DecompressionStream('deflate'));
  const r=input.getReader();const out=new Uint8Array(n);let p=0;
  for(;;){const a=await r.read();if(a.done)break;if(p+a.value.byteLength>n)throw Error('fabric frame overflow');out.set(a.value,p);p+=a.value.byteLength;}
  if(p!==n)throw Error('fabric frame underflow');return out;
}
export async function decodeFabricComponents(B,m,start=0) {
  const F=m.frames,C=m.components,L=F*C,n=m.integer_bytes,d=m.delta_order;
  if(!(F>=2&&F<=601&&C>0&&C<40000&&n>0&&n<=4&&d>=0&&d<=2))throw Error('invalid fabric stream');
  const u=await inflate(B.subarray(start+m.offset,start+m.offset+m.length),L*n);
  const result=new Int32Array(L);
  for(let c=0,p=0;c<C;c++,p+=F){let x=0,v=0;
    for(let f=0;f<F;f++){const z=p+f, w=u[z]|((n>1?u[L+z]:0)<<8)|((n>2?u[2*L+z]:0)<<16)|((n>3?u[3*L+z]:0)<<24);let v1=(w>>>1)^-(w&1);
      if(d===2){v=(v+v1)|0;v1=v;}if(d>0){x=(x+v1)|0;v1=x;}result[f*C+c]=v1;
    }
  }
  if(m.parent){
    if(m.parent.length!==C||m.parent.some((p,j)=>p>=j||p< -1))throw Error('bad predictive links');
    for(let f=0;f<F;f++)for(let c=0,q=f*C;c<C;c++)if(m.parent[c]>=0)result[q+c]=(result[q+c]+result[q+m.parent[c]])|0;
  }
  return result;
}
export function enableSuzuFabric(loader) {
  loader.register(parser=>({name:EXT,async afterRoot(result){
    const c=parser.json.extensions?.[EXT];if(!c)return;
    if(!((c.schema===1&&c.codec==='deflate'&&c.step.length===6)||(c.schema===2&&c.codec==='rgb16png'))||Object.keys(c.frames).length!==10)throw Error('invalid signed fabric extension');
    const B=new Uint8Array(await parser.getDependency('bufferView',c.bufferView));
    if(B.length!==c.byteLength)throw Error('bad fabric container length');
    const meshes=await Promise.all(c.nodes.map(async([i,ids,role])=>{
      const o=await parser.getDependency('node',i);const p=o.geometry?.attributes.position,n=o.geometry?.attributes.normal;if(!o.isSkinnedMesh||p.count!==ids.length||n.count!==ids.length)throw Error('wrong fabric scene binding '+i);
      // Individual sectors may share an immutable original byte view. Detach just their mutable arrays, keep the original geometry object and stable attribute IDs.
      p.array=new Float32Array(p.array);n.array=new Float32Array(n.array);
      const P=new Float32Array(p.array),N=new Float32Array(n.array);p.setUsage(35048);n.setUsage(35048);o.frustumCulled=false;
      return {p,n,P,N,role,ids:c.schema===1?Object.freeze(ids.map(j=>j>=0?[j*3,-1]:[c.seams_ref[~j]*3,(~j)*3])):ids.map(v=>v*3)};
    }));
    if(new Set(meshes.map(x=>x.p)).size!==meshes.length)throw Error('fabric draw bindings must be unique');
    const s={data:c,B,meshes,clips:result.animations,loaded:new Map(),jobs:new Map(),current:null};states.set(result.scene,s);result.userData={...result.userData,suzuPhysicalCache:true};
  }}));return loader;
}
export function hasSuzuFabric(scene){return states.has(scene);}
export async function prepareSuzuFabric(scene,key) {
  const s=states.get(scene);if(!s)return false;
  if(s.loaded.has(key))return true;if(!s.data.frames[key])throw Error('no fabric for '+key);
  let job=s.jobs.get(key);if(job)return job;
  const raw=s.data.frames[key];job=(async()=>{
    if(s.data.schema===2){
      const raw16=await decodeNativePNG(s.B.subarray(raw.offset,raw.offset+raw.length),raw.frames);const lru=new Map();
      const phaseAt=f=>{
        if(!lru.has(f)){lru.set(f,buildNativePhase(raw16,f,raw,s.data.mesh));if(lru.size>18)lru.delete(lru.keys().next().value);}
        return lru.get(f);
      };
      s.loaded.set(key,{F:raw.frames,phaseAt});return true;
    }
    const out={F:raw.sample_count};
    // Blocks are independent; do not stage two full motion banks in one zlib buffer.
    for(const m of raw.parts)out[m.kind]=await decodeFabricComponents(s.B,m,raw.offset);
    if(out.up.length!==out.F*s.data.u*3||out.sp.length!==out.F*s.data.s*3)throw Error('bad fabric topology count');
    s.loaded.set(key,out);return true;
  })();s.jobs.set(key,job);try{return await job;}finally{s.jobs.delete(key);}
}
export async function loadSuzuGLTF(loader,url,{initial='Suzu V8 | Dance_20s',progress}={}) {
  const gltf=await enableSuzuFabric(loader).loadAsync(url,progress);if(hasSuzuFabric(gltf.scene))await prepareSuzuFabric(gltf.scene,initial);return gltf;
}
function phase(a,t){
  const fmax=a.F-1;const p=bounds(t*30,0,fmax);const f=Math.min(fmax-1,Math.floor(p));
  const a0=Math.fround(f/30),a1=Math.fround((f+1)/30);return [f,bounds((t-a0)/(a1-a0),0,1)];
}
const row=(X,D,i,j)=>X[i+j];
export function applySuzuFabric(scene,mixerOrLayers) {
  const s=states.get(scene);if(!s)return true;
  const raw=Array.isArray(mixerOrLayers)?mixerOrLayers:s.clips.flatMap(clip=>{
    const a=mixerOrLayers?.existingAction(clip);const w=a?.getEffectiveWeight()??0;
    return a?.isScheduled()&&a.enabled&&w>1e-9?[{key:clip.name,time:a.time,weight:w}]:[];
  });
  const active=raw.filter(r=>r.weight>1e-9);
  for(const l of active)if(!s.loaded.has(l.key))return false;
  let total=active.reduce((x,l)=>x+l.weight,0),def=Math.max(0,1-total);const denom=Math.max(1,total);
  const contract=s.data, U=contract.u*3,V=contract.s*3;
  const current=active.map(l=>[l.key,l.time,l.weight]).flat().join('|');if(s.current===current)return true;
  if(contract.schema===2){
    const poses=active.map(l=>{const x=s.loaded.get(l.key);const [f,h]=phase(x,l.time);return {p:x.phaseAt(f),q:x.phaseAt(f+1),t:h,w:l.weight/denom};});
    for(const {p,n,P,N,ids,role} of s.meshes){
      const planes=poses.map(v=>({ ...v,pp:v.p[role],qq:v.q[role]}));
      for(let i=0;i<ids.length;i++){
        const c=ids[i],off=i*3;
        for(let a=0;a<3;a++){
          let po=P[off+a]*def,no=N[off+a]*def;
          for(const d of planes){const pp=d.pp.P[c+a],nn=d.pp.N[c+a];po+=(pp+(d.qq.P[c+a]-pp)*d.t)*d.w;no+=(nn+(d.qq.N[c+a]-nn)*d.t)*d.w;}
          p.array[off+a]=po;n.array[off+a]=no;
        }
      }
      p.needsUpdate=true;n.needsUpdate=true;
    }
    s.current=current;return true;
  }
  const poses=active.map(l=>{let x=s.loaded.get(l.key);const [f,h]=phase(x,l.time);return {up:x.up,un:x.un,sp:x.sp,sn:x.sn,u:f*U,v:f*V,alpha:h,w:l.weight/denom};});
  for(const {p,n,P,N,ids} of s.meshes){
    for(let i=0;i<ids.length;i++){
      const [ci,si]=ids[i],off=i*3;
      for(let k=0;k<3;k++){
        let dp=P[off+k]*def,dn=N[off+k]*def;
        for(const z of poses){
          const a=z.u+ci+k,b=a+U,al=z.alpha,w=z.w,add=si>=0,ra=z.v+si+k,rb=ra+V;
          const p0=z.up[a]+(add?z.sp[ra]:0),p1=z.up[b]+(add?z.sp[rb]:0),n0=z.un[a]+(add?z.sn[ra]:0),n1=z.un[b]+(add?z.sn[rb]:0);
          dp+=(p0+(p1-p0)*al)*contract.step[k]*w;dn+=(n0+(n1-n0)*al)*contract.step[k+3]*w;
        }
        p.array[off+k]=dp;n.array[off+k]=dn;
      }
    }
    p.needsUpdate=true;n.needsUpdate=true;
  }
  s.current=current;return true;
}
