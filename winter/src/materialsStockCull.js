// 不把同列客车拆成许多绘制批次。原始矩阵留在列车坐标，转向时重新拾取窗框、座椅和帘子。
// 近景能看到隔壁车厢时，物件会通过自己的包围球连续进入视锥，镜像及主视图分别计算。
const stockBays=[],runningCenter=V(),runningEye=V(),stockFrustum=new T.Frustum(),bayVP=new T.Matrix4();
function runningBays(m,g){
 if(!m.boundingSphere)m.computeBoundingSphere();
 if(!g.boundingBox)g.computeBoundingBox();
 const ext=g.boundingBox.getSize(V()),center=g.boundingBox.getCenter(V());
 const mat=new T.Matrix4(),items=[];
 for(let i=0;i<m.count;i++){
  m.getMatrixAt(i,mat);
  let e=mat.elements;
  let size=(j,a)=>a*a*(e[j]**2+e[j+1]**2+e[j+2]**2);
  let r=.5*Math.sqrt(size(0,ext.x)+size(4,ext.y)+size(8,ext.z))+.012;
  items.push(new T.Sphere(center.clone().applyMatrix4(mat),r));
 }
 for(let a of [m.instanceMatrix,m.instanceColor])a.setUsage(T.DynamicDrawUsage);
 stockBays.push({m,items,src:m.instanceMatrix.array.slice(),color:m.instanceColor.array.slice(),last:new Int32Array(items.length).fill(-1)});
}
function submitRunningBays(eye,mirror,all){
 bayVP.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse).multiply(vehicleAnchor.matrixWorld);
 stockFrustum.setFromProjectionMatrix(bayVP);
 runningEye.copy(eye.position).applyMatrix4(bayVP.copy(vehicleAnchor.matrixWorld).invert());
 for(let {m,items,src,color,last} of stockBays){
  if(!all&&!stockFrustum.intersectsSphere(m.boundingSphere)){m.visible=false;continue}
  let n=0,start=items.length,dist=Infinity;
  let matrix=m.instanceMatrix.array,tint=m.instanceColor.array;
  for(let j=0;j<items.length;j++){
   let sphere=items[j];
   if(!all&&!stockFrustum.intersectsSphere(sphere))continue;
   dist=Math.min(dist,sphere.distanceToPoint(runningEye));
   if(j!==last[n]){
    start=Math.min(start,n);
    for(let k=0;k<16;k++)matrix[n*16+k]=src[j*16+k];
    for(let k=0;k<3;k++)tint[n*3+k]=color[j*3+k];
    last[n]=j;
   }
   n++;
  }
  m.visible=n>0;m.count=n;m.userData.nearestBay=dist;
  if(start>=n)continue;
  for(let attr of [m.instanceMatrix,m.instanceColor]){
   if(attr.clearUpdateRanges){attr.clearUpdateRanges();attr.addUpdateRange(start*attr.itemSize,(n-start)*attr.itemSize)}
   attr.needsUpdate=true;
  }
 }
}
