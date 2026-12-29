// UASTC 保留多级图和相同的纹理原点。只在 WebGL 报告相应硬件格式时才使用分块压缩。
// Wasm、JS 和所有层级全都在 HTML 内。页面不访问 CDN，也不依赖跨源隔离或共享内存。
const encodedScans=/* @FILES@ */;
function scanTranscoder(post){
/* @LIBRARY@ */
 let engine,format,skipLarge;
 return async ({data:task})=>{
  const {key,bytes}=task;
  try{
   if(key==='boot'){
     format=task.format;
     skipLarge=task.skipLarge;
     engine=await BASIS({wasmBinary:new Uint8Array(bytes)});
     engine.initializeBasis();
     return post({key});
   }
   const file=new engine.KTX2File(new Uint8Array(bytes));
   try{
    if(!file.isValid()||!file.isUASTC()||!file.startTranscoding())throw new Error('纹理封装失效');
    const levels=file.getLevels(),base=file.getWidth(),height=file.getHeight();
    const first=skipLarge&&Math.max(base,height)>1450?1:0;
    const mips=[];
    for(let mip=first;mip<levels;mip++){
      const n=file.getImageTranscodedSizeInBytes(mip,0,0,format);
      const target=new Uint8Array(n);
      if(!file.transcodeImage(target,mip,0,0,format,0,-1,-1))throw new Error('无法转码 '+key+' 的层级 '+mip);
      mips.push({data:target,width:Math.max(1,base>>mip),height:Math.max(1,height>>mip)});
    }
    post({key,mips},mips.map(m=>m.data.buffer));
   }finally{file.close();file.delete()}
  }catch(e){post({key,error:String(e)})}
 };
}
const winterTextures=(()=>{
 let gl=contextGL;
 const types=gl.getExtension('WEBGL_compressed_texture_astc');
 const fmt=types&&(!types.getSupportedProfiles||types.getSupportedProfiles().includes('ldr'))?10:gl.getExtension('EXT_texture_compression_bptc')?7:13;
 const gpu=fmt===10?T.RGBA_ASTC_4x4_Format:fmt===7?T.RGBA_BPTC_Format:T.RGBAFormat;
 const skipLarge=fmt===13&&typeof navigator!=='undefined'&&navigator.deviceMemory&&navigator.deviceMemory<=4;
 let queue=[],worker=null,url=null,engine=null,busy=null,running=false,warm=false,failed=false,ending=null;
 const decode=s=>{
  if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s).buffer;
  const raw=atob(s),out=new Uint8Array(raw.length);
  for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i);return out.buffer;
 };
 function stop(){
   if(worker)worker.terminate();
   if(url)URL.revokeObjectURL(url);
   worker=null;url=null;running=false;warm=false;engine=null;
 }
 function done({key,mips,error}){
   if(error){
    let ex=new Error(key+' '+error);
    if(busy)busy.no(ex);
    for(let q of queue)q.no(ex);
    queue=[];stop();return;
   }
   if(key==='boot')warm=true;
   else{
    let {texture,ok}=busy;
    let first=mips[0];
    texture.image=fmt===13?first:{width:first.width,height:first.height};
    texture.mipmaps=mips;
    texture.needsUpdate=true;
    delete encodedScans[key];
    ok(texture);
    busy=null;
   }
   step();
 }
 function step(){
   if(!warm||busy)return;
   if(!queue.length){
     if(ending===null)ending=setTimeout(()=>{ending=null;if(!busy&&!queue.length)stop()},120);
     return;
   }
   busy=queue.shift();
   send({key:busy.key,bytes:decode(encodedScans[busy.key])});
 }
 function send(m){
   if(worker)worker.postMessage(m,[m.bytes]);
   else setTimeout(()=>engine?.({data:m}),0);
 }
 function run(){
  running=true;
  if(!failed&&typeof Worker==='function'){
   try{
    const src='self.onmessage=('+scanTranscoder.toString()+')((data,transfer)=>self.postMessage(data,transfer||[]));';
    url=URL.createObjectURL(new Blob([src],{type:'text/javascript'}));
    worker=new Worker(url);
    worker.onmessage=e=>done(e.data);
    worker.onerror=e=>{
       e.preventDefault();failed=true;
       if(busy){queue.unshift(busy);busy=null}
       stop();run();
    };
   }catch{
      failed=true;
      if(url)URL.revokeObjectURL(url);
      url=null;worker=null;
   }
  }
  if(!worker)engine=scanTranscoder(done);
  send({key:'boot',format:fmt,skipLarge,bytes:decode('/* @WASM@ */')});
 }
 function load(key,aniso){
   const texture=fmt===13?new T.DataTexture(null,1,1):new T.CompressedTexture([],1,1,gpu,T.UnsignedByteType);
   texture.name=key;
   texture.wrapS=texture.wrapT=T.RepeatWrapping;
   texture.anisotropy=aniso;texture.flipY=false;
   texture.minFilter=T.LinearMipmapLinearFilter;
   texture.magFilter=T.LinearFilter;
   texture.generateMipmaps=false;
   readyImages.push(new Promise((ok,no)=>{
     queue.push({key,texture,ok,no});if(!running)run();else step();
   }));
   return texture
 }
 return {load,format:fmt,skipLarge};
})();
