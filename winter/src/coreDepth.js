// 从实墙、板料中提取内收的遮挡体，先写深度，再绘制屋面与物品。
// 只取能证实在倒角内侧的区间；透明窗户、开放的门洞、动画构件和植物都不参加。
function makeDepthCores(){
 const p=[],idx=[];
 for(let {geo,m,size,matrices} of slices){
  if(geo!==roundStock||m.parent!==world||![woodLit,masonry,sandstone].includes(m.material))continue;
  for(let j=0;j<size;j++){
   const mat=new T.Matrix4().fromArray(matrices,j*16),s=V().setFromMatrixScale(mat);
   let w=Math.max(s.x,s.y,s.z),r=Math.min(s.x,s.y,s.z),d=s.x+s.y+s.z-w-r;
   if(r<.058||w*d<.449||d<.153)continue;
   const margin=m.material===masonry?.012:m.material===woodLit?.016:.027;
   if(r<margin*2.1)continue;
   stoneScreens.add(mat,margin);
   if(w*d<.983||d<.283)continue;
   const off=p.length/3;
   for(let i=0;i<8;i++){
    let a=V((i&1?1:-1)*(.5-margin/s.x),(i&2?1:-1)*(.5-margin/s.y),(i&4?1:-1)*(.5-margin/s.z));
    a.applyMatrix4(mat);p.push(a.x,a.y,a.z);
   }
   for(let axis=0;axis<3;axis++){
    let u=1<<axis,v=1<<((axis+1)%3),k=1<<((axis+2)%3);
    idx.push(off,off+v,off+u,off+v,off+v+u,off+u);
    idx.push(off+k,off+k+u,off+k+v,off+k+v,off+k+u,off+k+v+u);
   }
  }
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);
 const opaque=new T.MeshBasicMaterial({colorWrite:false,depthWrite:true,fog:false});
 const mask=mesh(scene,g,opaque);mask.renderOrder=-111;mask.name='Occlusion';
 // 大面先确定深度，避免在背后柜架和门板上重复着色。透明表面沿用引擎的深度顺序。
 world.traverse(o=>{
  if(!o.material||o.material.transparent||o.renderOrder!==0)return;
  let a=o.material;
  if(a===masonry)o.renderOrder=-43;
  else if(a===sandstone)o.renderOrder=-44;
  else if(a===snowSkin)o.renderOrder=-39;
  else if(a===woodLit)o.renderOrder=-33;
  else if(a===roomMaterial)o.renderOrder=33;
 });
 sky.renderOrder=67;
 return mask;
}
const occlusionCores=makeDepthCores();
