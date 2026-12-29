// r160 在第一次取 uniform 列表时同步询问驱动。先提交链接，不在每次绘制之间等一份结果。
// 代表网格共享材质和几何，保持原场景的层次、光源和阴影设置。面板进度只表达真实阶段。
let winterReady=false;
const progressText=s=>{const o=$('load');if(o&&!o.hidden)o.textContent=s};
function representatives(sc){
 const out=new T.Group(),types=new Set();
 sc.traverse(o=>{
  if(!o.material||o.isLight||Array.isArray(o.material)||!o.geometry)return;
  let a=o.geometry.attributes;
  const key=[o.material.id,+!!o.isInstancedMesh,+!!o.isSkinnedMesh,+!!o.instanceColor,+!!a.color,+!!a.tangent,+!!o.isPoints,+!!o.isLine].join('/');
  if(!types.has(key)){out.children.push(o);types.add(key)}
 });
 return out;
}
const allowPaint=()=>new Promise(cb=>requestAnimationFrame(()=>cb()));
async function lightPrograms(){
 let target=renderer.getRenderTarget();
 const parallel=!!contextGL.getExtension('KHR_parallel_shader_compile');
 const prepare=(s,c)=>renderer.compileAsync(representatives(s),c,s);
 progressText('准备街灯和玻璃…');
 await allowPaint();
 const all=[];
 try{
  renderer.setRenderTarget(lensRT);
  if(parallel){
   all.push(prepare(scene,cam),prepare(den,cam));
   all.push(prepare(haloScene,quadCam),prepare(veilScene,quadCam),prepare(figurePass,quadCam));
   all.push(prepare(cutPass,quadCam));
   renderer.setRenderTarget(null);
   all.push(prepare(lensScene,quadCam));
  }else{
   // 无 KHR 扩展的旧设备仍允许驱动先看到所有待链接的程序。
   renderer.compile(representatives(scene),cam,scene);
  }
 }finally{
  renderer.setRenderTarget(target);
 }
 await Promise.all(all);
}
function collectSurfaces(){
 // 只处理有本地内容的资源。渲染目标须等它们的第一轮写入，再交给后续通道使用。
 const pool=new Set(),materials=new Set();
 function add(t){
  if(!t?.isTexture||t.isRenderTargetTexture||t.isDepthTexture||t.isCubeTexture||!t.image?.width||!t.version)return;
  pool.add(t);
 }
 for(let item of [...Object.values(texset),...Object.values(pavements)])add(item?.value);
 for(let s of [scene,den,haloScene,veilScene,figurePass,cutPass,lensScene])s.traverse(o=>{
    const m=o.material;if(!m||materials.has(m))return;
    materials.add(m);
    for(let t of Object.values(m))add(t);
    if(m.uniforms)for(let v of Object.values(m.uniforms))add(v?.value);
 });
 // Canvas/HTMLImageElement 与 GPU 有独立同步开销。先提交这一类，再提交 TypedArray。
 return [...pool].sort((a,b)=>(+!!a.image.data+ +!!a.isCompressedTexture)-(+!!b.image.data+ +!!b.isCompressedTexture));
}
async function warmWinter(){
 progressText('装入石路、雪层和木纹…');
 await allowPaint();
 const pool=collectSurfaces();
 let lastStep=performance.now();
 for(let i=0;i<pool.length;i++){
   renderer.initTexture(pool[i]);
   if(performance.now()-lastStep<105)continue;
   progressText('装入石路、雪层和木纹  '+Math.round(100*(i+1)/pool.length)+'%');
   await allowPaint();lastStep=performance.now();
 }
 await linkedWorld;
 progressText('收拢灯影…');
 // 链接结束后一次性查询位置，避免把强制同步夹在驱动首次绘制和编译工作之间。
 for(const p of renderer.info.programs){p.getUniforms();p.getAttributes()}
 await allowPaint();
}
