// 常见机位只能看见环线的一小段。索引沿曲线排列，每 21 根枕木为一段。
// 把环切成相对的两瓣，各自只提交第一段和最后一段入镜区间之间的面。
function placeRing(geo,mat,angle,off=0){
 const src=geo.index.array,one=src.length/15;
 const slices=Array.from({length:15},(_,i)=>{
  const a=angle+(i+.5)*tau/15,r=33*C(pi/15);
  const radius=Math.hypot(35.31*S(pi/15),2.54);
  return new T.Sphere(V(r*S(a),.174,r*C(a)),radius);
 });
 for(let [low,high] of [[0,8],[8,15]]){
  const idx=src.slice(low*one,high*one);
  let lo=Infinity,hi=-Infinity;
  for(let j of idx){lo=min(lo,j);hi=max(hi,j)}
  const group=new T.BufferGeometry();
  for(let [k,att] of Object.entries(geo.attributes)){
   let n=att.itemSize;
   group.setAttribute(k,new T.BufferAttribute(att.array.slice(lo*n,(hi+1)*n),n));
  }
  for(let j=0;j<idx.length;j++)idx[j]-=lo;
  group.setIndex(new T.BufferAttribute(idx,1));
  let m=mesh(world,group,mat);
  m.receiveShadow=true;
  if(off){m.userData.waySnow=true;m.userData.streetDrift=true;}
  const fr=new T.Frustum(),worldVP=new T.Matrix4();
  m.onBeforeRender=(_,scene,eye)=>{
   fr.setFromProjectionMatrix(worldVP.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse).multiply(m.matrixWorld));
   let first=low,last=high;
   while(first<high&&!fr.intersectsSphere(slices[first]))first++;
   while(last>first&&!fr.intersectsSphere(slices[last-1]))last--;
   group.setDrawRange((first-low)*one,(last-first)*one);
  };
  m.onBeforeShadow=()=>group.setDrawRange(0,idx.length);
 }
}
