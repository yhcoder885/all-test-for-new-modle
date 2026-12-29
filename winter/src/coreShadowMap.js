// 视野之外的屋脊、榫木、松枝也会投下月影。离线光线图与 sun.shadow.camera 使用完全相同的投影。
// r160 的定向光采样点改为高低字节深度的四点 PCF。此处不向驱动申请第二张深度缓冲。
function installMoon(){
 const atlas=pavements.moonAtlas.value;
 atlas.minFilter=atlas.magFilter=T.NearestFilter;atlas.anisotropy=1;
 atlas.generateMipmaps=false;
 sun.shadow.mapSize.set(2048,2048);
 sun.updateMatrixWorld(true);sun.target.updateMatrixWorld(true);
 sun.shadow.updateMatrices(sun);sun.shadow.map={texture:atlas};
 sun.shadow.normalBias=.041;
 sun.shadow.bias=-.000211;
 const chunk=T.ShaderChunk.shadowmap_pars_fragment;
 const i=chunk.indexOf('#if defined( SHADOWMAP_TYPE_PCF )',chunk.indexOf('float getShadow('));
 const j=chunk.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )',i);
 if(!(i>0&&j>i))throw Error('月影处理要求随包的 Three.js r160');
 T.ShaderChunk.shadowmap_pars_fragment=chunk.slice(0,i)+`#if defined( SHADOWMAP_TYPE_PCF )
 vec2 st=shadowCoord.xy*shadowMapSize-.5;
 vec2 subp=fract(st),delta=1./shadowMapSize;
 vec2 c=(floor(st)+.5)*delta;
 vec2 weights=vec2(256./257.,1./257.);
 vec4 depths=vec4(
   dot(texture2D(shadowMap,c).rg,weights),
   dot(texture2D(shadowMap,c+vec2(delta.x,0.)).rg,weights),
   dot(texture2D(shadowMap,c+vec2(0.,delta.y)).rg,weights),
   dot(texture2D(shadowMap,c+delta).rg,weights));
 vec4 vis=smoothstep(-.00017,.00008,depths-shadowCoord.z);
 shadow=mix(mix(vis.x,vis.y,subp.x),mix(vis.z,vis.w,subp.x),subp.y);
 `+chunk.slice(j);
 renderer.shadowMap.needsUpdate=false;
}
installMoon();
function applyContacts(){
 const record=/* @LABELS@ */;
 const data=atob('/* @CONTACTS@ */');
 let k=0;
 const objects=new Map();
 world.traverse(m=>{if(m.name&&m.geometry?.attributes?.contact)objects.set(m.name,m)});
 for(let [name,n] of record){
  let attr=objects.get(name)?.geometry?.attributes?.contact;
  if(attr?.count===n){
   for(let i=0;i<n;i++)attr.array[i]=data.charCodeAt(k+i);
   attr.needsUpdate=true;
  }
  k+=n;
 }
}
applyContacts();
