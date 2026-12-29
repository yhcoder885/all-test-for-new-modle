// 车辆是可动总成，不能用城镇固定切片的世界坐标。远近两档共享材质和实例矩阵。
const movingParts=[],runningPool=new Map();
function prepareRunningStock(m,owner,geo){
 if(owner!==vehicleAnchor&&!cars.includes(owner)&&!cars.includes(owner.parent))return;
 if(!runningPool.has(geo)){
  let v=null;
  if(geo===coachCore)v=new T.BoxGeometry();
  else if(geo===coachSeat||geo===coachDrape){
   const a=geo.parameters;
   const u=geo===coachSeat?a.widthSegments:a.radialSegments,b=a.heightSegments,W=geo===coachSeat?8:10,H=5;
   let idx=[];
   const n=(i,j)=>Math.round(i*u/W)+(u+1)*Math.round(j*b/H);
   for(let i=0;i<W;i++)for(let j=0;j<H;j++){
    let a=n(i,j),b=n(i+1,j),c=n(i,j+1),d=n(i+1,j+1);
    idx.push(a,c,b,c,d,b);
   }
   v=new T.BufferGeometry();v.attributes={...geo.attributes};v.setIndex(idx);
  }else if(geo===turnedWheel||geo===vessel)v=new T.CylinderGeometry(1,1,1,11);
  else if(geo===tyre||geo===lampCase||geo===lampBowl||geo===engineCap||geo===steamDome)v=new T.LatheGeometry(geo.parameters.points,geo===tyre?16:10);
  else if(geo===ceramic)v=ball;
  else if(geo===coachBow)v=new T.TubeGeometry(geo.parameters.path,5,.019,4);
  if(geo===tyre){markTyre(geo);markTyre(v)}
  runningPool.set(geo,v);
 }
 const distant=runningPool.get(geo);
 if(!distant)return;
 m.computeBoundingSphere();
 movingParts.push({m,near:geo,distant});
}
function clipRunningStock(eye,mirror){
 let size=eye.userData.focal||innerHeight*ratio*eye.projectionMatrix.elements[5]*.5;
 let all=!mirror&&renderer.shadowMap.needsUpdate;
 vehicleAnchor.updateWorldMatrix(true,true);
 submitRunningBays(eye,mirror,all);
 for(let {m,near,distant} of movingParts){
  if(!m.visible)continue;
  let d=m.userData.nearestBay;
  if(d===undefined){
   runningCenter.copy(m.boundingSphere.center).applyMatrix4(m.matrixWorld);
   d=runningCenter.distanceTo(eye.position)-m.boundingSphere.radius;
  }
  let switchAt=near===coachCore?.011:near===tyre?.019:.023;
  let full=all||switchAt*size>Math.max(.15,d)*(mirror?1.6:m.geometry===near?.812:.975);
  m.geometry=full?near:distant;
 }
}
