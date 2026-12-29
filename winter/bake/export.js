{
// 森林运行时根据视锥装配。烘焙时对全部树使用实际枝杈和受雪轮廓，去掉切片、透明针簇与可摆动装饰。
if(typeof closeForest!=='undefined'&&closeForest.length&&closeForest[0].branches&&closeForest[0].branches[0]?.prototype?.batches){
 const bins=new Map();
 const add=(geo,matrix)=>{if(!geo||!matrix)return;if(!bins.has(geo))bins.set(geo,[]);bins.get(geo).push(matrix)};
 for(let tr of closeForest){
  for(let b of tr.branches){
   let [card,limb,fork,tips,load,mantle]=b.prototype.batches;
   if(limb)add(limb.geometry,b.matrix);
   if(mantle||load)add((mantle||load).geometry,b.matrix);
  }
 }
 if(typeof visitForestSolids==="function")visitForestSolids((geo,pose)=>add(geo,pose));
 for(let [geo,mats] of bins){
  let m=new T.InstancedMesh(geo,lit,mats.length);
  mats.forEach((t,i)=>m.setMatrixAt(i,t));world.add(m);
 }
}
// 静态材料的真实世界变换，每个几何原型只传一次。相机跟随的地表网格、粒子、角色、列车和可操作饰物排除。
world.updateMatrixWorld(true);
const file=process.argv[2];
const fd=fs.openSync(file+'.scene','w');
const wr=a=>fs.writeSync(fd,new Uint8Array(a.buffer,a.byteOffset,a.byteLength));
const fi=a=>wr(new Float32Array(a)),ui=a=>wr(new Uint32Array(a));
const lights=emitters.map(v=>[v.x,v.y,v.z,v.w,0,0,0,0,+!!v.cafe]);
for(let w of windows3D)lights.push([...w.center.toArray(),w.heat,w.normal.x,w.normal.z,w.width,w.height,+!!w.cafe]);
const types=new Map();
const castSamples=[], sampleNames=[];
scene.traverse(m=>{
 if(typeof visitForestSolids==="function"&&["root","stem","bole","garden","floor"].includes(m.userData.foliage))return;
 if(m.userData.streetDrift||m.geometry?.userData.streetDrift||m.userData.movingProp)return;
 if(!m.isMesh||m.userData.lodProxy||m===snowRoad||m===glass||m===lake||m===sky||m.material.transparent||m.material===glazing)return;
 if(m.isInstancedMesh&&m.count===0)return;
 let parent=m;while(parent!==null&&parent!==world){
  if(parent===train||parent===sleigh||people.some(v=>v.g===parent))return;
  parent=parent.parent;
 }
 if(!parent)return;
 // 避免双计，房间细节需接收环境项、对外只产生地面遮挡。
 const geo=m.geometry,mat=m.material;
 if(!geo.attributes.position)return;
 if(geo.attributes.contact&&m.name&&m.parent!==slip&&m.parent!==flap){
  const nmat=new T.Matrix3().getNormalMatrix(m.matrixWorld);
  let p=V(),n=V();
  for(let k=0;k<geo.attributes.position.count;k++){
   p.fromBufferAttribute(geo.attributes.position,k).applyMatrix4(m.matrixWorld);
   n.fromBufferAttribute(geo.attributes.normal,k).applyNormalMatrix(nmat);
   castSamples.push(p.x,p.y,p.z,n.x,n.y,n.z);
  }
  sampleNames.push([m.name,geo.attributes.position.count]);
 }
 const slot=geo.id+':'+mat.id;
 if(!types.has(slot))types.set(slot,{geo,mat,list:[]});
 const type=types.get(slot);
 let q=new T.Matrix4(),rgb=new T.Color();
 for(let i=0;i<(m.isInstancedMesh?m.count:1);i++){
  q.identity();rgb.setRGB(1,1,1);
  if(m.isInstancedMesh){m.getMatrixAt(i,q);if(m.instanceColor)m.getColorAt(i,rgb)}
  q.premultiply(m.matrixWorld);
  if(mat.color)rgb.multiply(mat.color);
  if(!Number.isFinite(q.elements[12])||Math.abs(q.elements[12])>56||Math.abs(q.elements[14])>56)continue;
  type.list.push(...q.elements,...rgb.toArray());
 }
});
let tri=0,inst=0;
ui([0x4156454e,types.size,lights.length]);fi(lights.flat());
for(let {geo,mat,list} of types.values()){
 const attr=geo.attributes.position;
 let n=list.length/19,pos=attr.array,idx=geo.index?.array;
 if(attr.normalized||attr.isInterleavedBufferAttribute||attr.itemSize!==3||attr.isFloat16BufferAttribute){
   pos=new Float32Array(attr.count*3);
   const p=V();
   for(let j=0;j<attr.count;j++)p.fromBufferAttribute(attr,j).toArray(pos,3*j);
 }
 let role=mat===woodLit?1:mat===castMetal?2:mat===masonry?3:mat===snowSkin?4:mat===roomMaterial?5:mat.isMeshBasicMaterial?6:0;
 if(mat===glacier)role=7;
 if(geo===roundStock&&role===0)role=1;
 ui([role,pos.length/3,idx?idx.length:pos.length/3,n]);
 fi(pos);ui(idx||Array.from({length:pos.length/3},(_,i)=>i));fi(list);
 tri+=(idx?idx.length:pos.length/3)/3*n;
 inst+=n;
}
fs.closeSync(fd);
// 这是雪坡顶面的光照接收位置，避免把斜坡下方的旧地面当成接收者。
if(typeof bankAt==='function'){
 const density=32,W=640,H=512,quay=new Float32Array(W*H);
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
   const x=(i+.5)/density-27,z=(j+.5)/density-8;
   quay[i+j*W]=Math.max(bankAt(x,z),Math.hypot((x+17)/8,z/6)<1?.038:-.1);
 }
 let inside=townHouses.flatMap(({g,w})=>[g.position.x,g.position.z,Math.cos(g.rotation.y),Math.sin(g.rotation.y),w*.5,2.8]);
 fs.writeFileSync(file+'.scene.house',Buffer.from(new Float32Array(inside).buffer));
 fs.writeFileSync(file+'.scene.ridge',Buffer.from(quay.buffer));
}
fs.writeFileSync(file+'.points',Buffer.concat([Buffer.from(new Uint32Array([castSamples.length/6]).buffer),Buffer.from(new Float32Array(castSamples).buffer)]));
fs.writeFileSync(file+'.labels',JSON.stringify(sampleNames));
fs.writeFileSync(file+'.json',JSON.stringify({tri,inst,seed,obstacles,houses:townHouses.map(h=>[...h.g.position.toArray(),h.g.rotation.y,h.w,h.h,h.name]),lights}));
console.log(file,types.size,'groups',inst,'placements',tri,'triangles',lights.length,'lights',seed);
}
