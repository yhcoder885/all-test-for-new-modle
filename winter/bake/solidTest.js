// 基于真实节点与视图，验证每个被遮挡小格的角、中心都命中距离不比记录更远的墙板。
{
 const sheets=stoneScreens.panels.map(({p})=>{
  const left=V(...p.slice(0,3)),u=V(...p.slice(3,6)).sub(left),v=V(...p.slice(9)).sub(left);
  const n=u.clone().cross(v).normalize();
  u.multiplyScalar(1/u.lengthSq());v.multiplyScalar(1/v.lengthSq());
  return {l:left,u,v,n};
 });
 let rng=91213546;
 const random=()=>{rng=Math.imul(48271,rng)>>>0;return rng/4294967296};
 const sphere=new T.Sphere(),p=V(),dir=V(),hit=V();
 function check(grid,c){
   let x=grid%112,y=Math.floor(grid/112),limit=stoneScreens.depth[grid]+.001;
   for(let [u,v] of [[0,0],[0,1],[1,0],[1,1],[.5,.5]]){
     dir.set((2*(x+u)/112-1+c.projectionMatrix.elements[8])/c.projectionMatrix.elements[0],(2*(y+v)/68-1+c.projectionMatrix.elements[9])/c.projectionMatrix.elements[5],-1).applyQuaternion(c.quaternion);
     if(!sheets.some(({l,u,v,n})=>{
       const d=dir.dot(n);if(abs(d)<1e-7)return false;
       const t=p.subVectors(l,c.position).dot(n)/d;
       if(t<0||t>limit)return false;
       hit.copy(dir).multiplyScalar(t).sub(p);
       const a=u.dot(hit),b=v.dot(hit);
       return a>=0&&a<=1&&b>=0&&b<=1;
     }))throw Error('错误遮挡 '+[grid,x+u,y+v,limit,c.position.toArray()]);
   }
 }
 let hitCount=0,nViews=0,reject=0,visible=0,suppressed=0,panels=stoneScreens.panels.length;
 console.log({panels,rooms:rooms.length,facades:facadeTests.length});
 for(let j=0;j<92;j++){
   const a=2*pi*random(),r=j<8?89:6+random()*23,y=j<8?12+random()*38:j<58?1.543:random()*18.;
   const c=new T.PerspectiveCamera(29+47*random(),j%2?.563:1.777,.045,1620);
   c.position.set(r*S(a),y,r*C(a));
   c.lookAt(18*random()-9,random()*7,21*random()-12);
   c.updateMatrixWorld();
   if(j%6===1){
     c.projectionMatrix.elements[8]=random()*2-1;c.projectionMatrix.elements[9]=random()*2-1;
     c.projectionMatrix.elements[0]*=1.756;
   }
   viewCull.setFromProjectionMatrix(matCull.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse));
   stoneScreens.begin(c,false);
   let q=0;
   for(let k=0;k<stoneScreens.depth.length;k++){
    if(stoneScreens.depth[k]>=1e5)continue;
    q++;if(random()<.0273){check(k,c);hitCount++}
   }
   if(q)nViews++;
   chooseOccluders(c);
   for(let {groups} of slices)for(let {bounds} of groups){
    if(!viewCull.intersectsSphere(bounds))continue;
    visible++;
    if(hiddenBySolid(bounds))reject++;
   }
   for(let m of rooms)if(j<8&&m.userData.far)suppressed+=m.userData.far.index.count;
 }
 console.log({nViews,hitCount,visible,reject,suppressed});
}
