// 林带从平地延伸到低矮的山肩。先找有效积雪斑块，再按实际坡度、根间距和风口决定株高。
// 与近景共用长梢、松针、枝雪骨架。站口的 12 株旧行道木另保留原位置。
const timberLine=(()=>{
 const anchored=[];
 let serial=583279146;
 function roll(){return (serial=(Math.imul(serial,1664525)+1013904223)>>>0)/4294967296}
 const ordinate=highEarth.height;
 const hardHeight=(x,z)=>{
   // 在简化后的三角形上插值。压入 35mm 覆雪，根部与顶点采样精度无关。
   const turn=(Math.atan2(x,z)/tau+1)%1,index=Math.floor(turn*highEarth.terrain.length);
   const geom=highEarth.terrain[index].geometry,a=geom.attributes.position.array,b=geom.index.array;
   for(let i=0;i<b.length;i+=3){
    const i0=b[i]*3,i1=b[i+1]*3,i2=b[i+2]*3;
    const dx=x-a[i0],dz=z-a[i0+2],ax=a[i1]-a[i0],az=a[i1+2]-a[i0+2],bx=a[i2]-a[i0],bz=a[i2+2]-a[i0+2];
    const det=ax*bz-az*bx;
    let u=(dx*bz-dz*bx)/det;if(u<-.00001||u>1.00001)continue;
    let v=(ax*dz-az*dx)/det;if(v<-.00001||u+v>1.00001)continue;
    return max(0,(1.-u-v)*a[i0+1]+u*a[i1+1]+v*a[i2+1]);
   }
   return max(0,ordinate(x,z));
 };
 function consider(a,r,nominal,pioneer=false){
   let cost=1e5,candidate;
   const forestSeed=roll();
   for(let k=0;k<(pioneer?14:32);k++){
    let phi=a+(roll()-.5)*(pioneer?.113:.234);
    let reach=r+(roll()-.53)*(pioneer?4.39:10.41);
    const entrance=smooth((C(phi)-.392)/.364);
    const stop=smooth((C(phi)-.882)/.102);
    if(reach<36.12||reach>48.93||reach>46.2&&!pioneer)continue;
    const x=S(phi)*reach,z=C(phi)*reach;
    if(z>30&&abs(x)<6.84)continue;
    let level=max(0,ordinate(x,z));
    let margin=level+(reach-39.4)*.26;
    if(level>(pioneer?9.87:5.772))continue;
    let dy=ordinate(x+.26,z)-ordinate(x-.26,z);
    let dz=ordinate(x,z+.26)-ordinate(x,z-.26);
    let slope=Math.sqrt(dy*dy+dz*dz)/.52;
    if(slope>(pioneer?1.88:1.241))continue;
    let loaded=clamp(.82-.098*level-.083*max(0,margin)-.151*slope+.087*S(x*1.22+z*.41),.15,1.);
    let h=nominal*(.59+.483*loaded)*(.98-.287*entrance-.121*stop);
    h=clamp(h,2.084,pioneer?4.59:10.853);
    if(reach-h*.263<35.552||reach+h*.259>50.6)continue;
    // 保留进镜车头与站牌前的通道。此处靠铁轨的枝条也不会扫过车顶。
    if(z>31&&abs(x)<8.72&&reach<40.7)continue;
    if(z>8&&x<10&&x>-34&&reach<39.95&&z>19.75&&phi<.35)continue;
    if(z> -17.61&&z<7.489&&x< -32.46&&reach<39.73)continue;
    let room=8.;
    for(let v of anchored){
     let diff=x-v.x;if(abs(diff)>7)continue;
     let b=z-v.z;if(abs(b)>7)continue;
     const d=(diff*diff+b*b)/((h+v.h)*(h+v.h));
     room=min(room,d);
    }
    if(room<(pioneer?.0091:.0121))continue;
    let tag=.536*C(6*phi-.73)+.278*C(13*phi+reach*.67)-.355*S(z*1.421+.37*x)+.184*S(29*phi);
    let fit=roll()*.431+slope*(pioneer?.14:.39)+max(0,.018-room)*48;
    fit+=abs(reach-r)*.031+abs(a-phi)*.73+.237*tag;
    fit+=abs(level-(pioneer?2.91+.37*tag:1.156*forestSeed))*.082;
    if(fit>=cost)continue;
    cost=fit;candidate={x,z,h,pioneer};
   }
   if(!candidate)return;
   let {x,z,h}=candidate;
   candidate.y=hardHeight(x,z)-.035;
   anchored.push(candidate);
 }
 function populate(){
  for(let j=0;j<216;j++){
    // 保持主世界后续户型与角色的位置种子。
    let a=rand()*tau,r=36+rand()*11,nominal=4+rand()*9;
    consider(a,r,nominal*(C(a)>.5?.664:1.));rand();
  }
  // 高处林缘多从落种点向下和背风面发展，给岩面和开阔雪坡留出空隙。
  for(let j=0;j<43;j++){
    let a=roll()*tau,r=40.29+roll()*6.82;
    for(let i=0,n=2+Math.floor(4.*roll());i<n;i++){
      consider(a+(.5-roll())*.096,r+(roll()-.5)*2.56,2.411+roll()*2.71,true);
    }
  }
  // 同一个山口在 atan2 中为负角，布林时的方位却属于 [0,2π)。先统一方位，
  // 再把占据铁路外侧养护通道的树移上坡。全程保留树种与株数，所有相机使用相同位置。
  for(const tree of anchored){
    const a=Math.atan2(tree.x,tree.z),h=tree.h,r=Math.hypot(tree.x,tree.z);
    const minR=40.35+.347*h;
    if(a< -1.068||a>-.396||r>minR)continue;
    let cost=Infinity,best;
    for(let i=0;i<88;i++){
      let u=a+(roll()-.5)*.212,r1=minR+roll()*min(5.12,49.84-.327*h-minR);
      let x=S(u)*r1,z=C(u)*r1,y=highEarth.height(x,z);
      let dx=highEarth.height(x+.31,z)-highEarth.height(x-.31,z);
      let dz=highEarth.height(x,z+.31)-highEarth.height(x,z-.31);
      let penalty=.057*(r1-minR)+.264*Math.hypot(dx,dz)+.164*y+7.32*abs(u-a);
      for(let b of anchored)if(b!==tree&&abs(x-b.x)<6&&abs(z-b.z)<6){
        const d=Math.hypot(x-b.x,z-b.z);
        penalty+=38*max(0,.168*(h+b.h)-d)+.33*max(0,.298*(h+b.h)-d);
      }
      if(penalty<cost){best={x,z};cost=penalty}
    }
    tree.x=best.x;tree.z=best.z;tree.y=hardHeight(tree.x,tree.z)-.035;
  }
  const old=seed;
  for(let {x,z,y,h} of anchored)naturalFir(x,y,z,h);
  // 站道在谷口转入雪坡。相机可以从两边接近，坡的内外侧都回到覆雪基面。
  // 此处在行走圈和街灯烘焙范围之外。按极角封边，避免出现可从站台直视的圆盘锐边。
  if(typeof snowRoad!=='undefined'){
   function drift(a,r){
    let x=47*S(a),crest=49.167+.48*S(1.31*x)+.19*C(3.83*x);
    let ridge=.387+.71*smooth((abs(x)-.08)/5.71)+.197*C(1.1*x)+.086*S(3.431*x+.941*r);
    let distance=(r-crest)/(r<crest?2.117:1.07);
    const low=.154*(.57+.41*S(.72*x)+.15*C(1.43*r+x*.93));
    let bed=low+.041*S(3.51*r+1.77*x)+ridge*Math.exp(-1.263*distance*distance);
    return (bed+.11)*smooth((r-44.49)/2.16)*smooth((51.08-r)/.703)*smooth((11.76-abs(x))/3.19)-.117;
   }
   const g=new T.BufferGeometry(),idx=[],p=[],n=112,b=29;
   for(let i=0;i<=n;i++)for(let j=0;j<=b;j++){
    let a=(i/n-.5)*.536,r=44.36+6.82*j/b,k=i*(b+1)+j;
    p.push(S(a)*r,drift(a,r),C(a)*r);
    if(i<n&&j<b)idx.push(k,k+1,k+b+1,k+1,k+b+2,k+b+1);
   }
   g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();
   const approach=mesh(world,g,snowRoad.material);
   approach.name='谷口 · 风积雪';approach.userData.waySnow=true;approach.userData.mountainPass=true;
   for(let [x,z,h] of [[-5.42,46.32,4.93],[-3.47,47.3,2.88],[-2.71,48.34,1.78],[2.83,47.13,2.167],[4.24,48.11,3.447],[5.41,46.75,2.914]]){
    let y=max(hardHeight(x,z),drift(Math.atan2(x,z),Math.hypot(x,z)));
    naturalFir(x,y-.065,z,h);
   }
  }
  seed=old;
 }
 return {plants:anchored,populate,hardHeight};
})();
