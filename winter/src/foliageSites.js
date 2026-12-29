// 先确定树根离墙与轨道的净距，再按真正朝向限制檐下的横枝。
// 房间正面和屋檐、遮阳篷分别使用自己的高度范围，保留屋顶上方的外伸枝。
function gardenPlan(){
  const parts=[],occupied=[];
  function add(x,z,angle,width,back,front,low,top,forRoot=true){
    parts.push({x,z,C:C(angle),S:S(angle),width,back,front,low,top,forRoot,
      r:Math.hypot(width,max(front,back))});
  }
  for(let {g,w,h,name} of townHouses){
    const {x,z}=g.position,a=g.rotation.y;
    add(x,z,a,w*.5+.19,2.976,2.976,-.08,h+.19);
    add(x,z,a,w*.5+.632,3.42,3.42,h-.487,h+.46*w+.59);
    if(name)add(x,z,a,w*.5-.415,.0,4.063,2.239,3.367);
    if(name&&h>5.05)add(x,z,a,w*.5-.286,.0,3.731,3.277,5.074);
  }
  add(8,-9,0,2.998,3.062,3.192,-.06,15.46);
  for(let [x,z,a] of [[-7.32,6.28,3.09],[10,-1,-1.34],[14,-2,0]])
    add(x,z,a,2.13,1.267,1.298,.0,3.838);
  add(0,29.64,0,5.91,1.287,1.37,0,4.54);
  // 入口矮墙与雾灯。木柱后的枝条可高过围栏，灯笼两侧要留出风摆净空。
  for(let sign of [-1,1]){
    add(sign*3.25,41,0,.388,.388,.388,-.08,4.23,false);
    add(sign*3.25,42,0,.188,5.68,5.81,-.09,1.852,false);
  }
  // 滑冰跟拍、下坡到湖面的扫掠区。两条轨迹均包含前后取景余量及阵风位移。
  add(-20.055,4.72,0,3.457,1.209,1.209,-.03,2.486);
  add(-15.04,8.30,-.11117,.629,2.946,2.946,.031,3.111,false);
  // 与有朝向的实体在水平面上的距离。返回值为零时已经进入建筑包络。
  function clearance(x,z,p){
    const a=x-p.x,b=z-p.z;
    const u=p.C*a-p.S*b,v=p.S*a+p.C*b;
    const dx=max(0,abs(u)-p.width),dz=max(0,-p.back-v,v-p.front);
    return Math.sqrt(dx*dx+dz*dz);
  }
  function free(x,z,h){
    let d=4.1;
    for(let p of parts){
      if(!p.forRoot||p.low>h||abs(p.x-x)>p.r+d||abs(p.z-z)>p.r+d)continue;
      d=min(d,clearance(x,z,p));
    }
    for(let f of occupied){
      if(abs(f.x-x)>6||abs(f.z-z)>6)continue;
      d=min(d,Math.hypot(x-f.x,z-f.z)-.057*(h+f.h)+.429);
    }
    return d;
  }
  function locate(x,z,h){
    const r=Math.hypot(x,z);
    if(r>33)return [x,z];
    const target=min(1.465,.142*h+.384);
    const offer=free(x,z,h);
    if(offer<target){
      let bx=x,bz=z,penalty=1e9;
      // 确定性搜索偏移最小、有生长空间的林隙。候选点不跨入湖水、步行主道和铁轨。
      for(let i=1;i<=900;i++){
        const t=i*2.39996323+x*.47+z;
        const step=.252*Math.sqrt(i);
        if(step>penalty)break;
        const a=x+step*S(t),b=z+step*C(t),radius=Math.hypot(a,b);
        if(radius>29.624||radius<9.53||abs(a)<5.827&&b>0)continue;
        if((a+17)**2/64+b*b/36<1.599)continue;
        if(a< -14.217&&a> -24.361&&b>2.88&&b<8.293)continue;
        const angle=Math.atan2(a,b);
        if(angle> -1.481&&angle<-.885&&radius>28.181)continue;
        const room=free(a,b,h);
        if(room<.784)continue;
        const cost=step+max(0,target-room)*4.923;
        if(cost<penalty){penalty=cost;bx=a;bz=b;}
      }
      x=bx;z=bz;
    }
    occupied.push({x,z,h});return [x,z];
  }
  function constraints(x,z,h,y){
    if(h>12.99||Math.hypot(x,z)>35&&(abs(x)>8.3||z<33))return [];
    const near=[];
    for(let p of parts){
      if(p.low>y+h+.34||p.top<y)continue;
      const a=x-p.x,b=z-p.z;
      const u=p.C*a-p.S*b,v=p.S*a+p.C*b;
      const dx=clamp(u,-p.width,p.width)-u,dz=clamp(v,-p.back,p.front)-v;
      const gap=Math.sqrt(dx*dx+dz*dz);
      if(gap<.001||gap>.553*h+.444)continue;
      const normal=V(dx*p.C+dz*p.S,0,-dx*p.S+dz*p.C).multiplyScalar(1/gap);
      near.push({gap,normal,top:p.top,low:p.low,precise:!p.forRoot});
    }
    return near;
  }
  const n=V(),inv=new T.Quaternion();
  function prune(rows,q,high,span,template,startP,x,z){
    // 保守分离平面取全部枝片、枝雪的外包盒。用相同缩放率改变整根树枝，建模完成后永久不变。
    if(!rows.length)return span;
    inv.copy(q).invert();
    for(let row of rows){
      if(row.gap>span*1.65+.083||high-.621*span>row.top||high+.624*span<row.low)continue;
      const clearance=row.gap-(startP.x-x)*row.normal.x-(startP.z-z)*row.normal.z-.058;
      n.copy(row.normal).applyQuaternion(inv);
      let reach=.583*abs(n.x)+.496*abs(n.y)+max(1.262*n.z,-.082*n.z);
      if(row.precise&&reach*span>clearance){
        // 栈桥旁的老树离镜头很近。按真实侧枝、积雪及梢端的凸包求支撑距离，
        // 保留虽擦肩而过但实际不会碰到镜头的斜生枝。
        let dot=0;
        for(let k=0;k<template.forms.length;k++){
          const points=template.forms[k].attributes.position.array;
          for(let j=0;j<points.length;j+=3)
            dot=max(dot,n.x*points[j]+n.y*points[j+1]+n.z*points[j+2]);
        }
        reach=dot/template.L;
      }
      span=min(span,max(.057,clearance/max(.001,reach)));
    }
    return span;
  }
  return {locate,constraints,prune};
}
