// 五角星由两块压制玻璃和独立黄铜压框合拢，侧面凹下的乳色玻璃带露出内灯。
// 两面分开压制，凸起的中央圆片上嵌着与信封相同的六瓣印记。
function starCasing(outline,fine){
  const p=[],n=[],tex=[],colors=[],ix=[];
  const axis=V(0,1,0),none=new T.Quaternion();
  const brass=[.651,.408,.132],old=[.337,.163,.057],bright=[.919,.611,.234],glass=[2,.841,.428];
  const point=(i,scale,z)=>{
    const a=pi*i*.2,r=scale*(i%2?.434:1);
    return V(S(a)*r,C(a)*r,z);
  };
  function put(g,c,base=V(),turn=none){
    const v=V(),at=p.length/3,{position:P,normal:N}=g.attributes;
    for(let j=0;j<P.count;j++){
      v.fromBufferAttribute(P,j).applyQuaternion(turn).add(base);
      p.push(v.x,v.y,v.z);tex.push(.5+.5*v.x,.5+.5*v.y);
      v.fromBufferAttribute(N,j).applyQuaternion(turn);
      n.push(v.x,v.y,v.z);colors.push(...c);
    }
    const count=g.index?g.index.count:P.count;
    for(let j=0;j<count;j++)ix.push(at+(g.index?g.index.getX(j):j));
  }
  function tube(a,b,r,c,sides=6){
    const d=b.clone().sub(a);
    put(new T.CylinderGeometry(r,r,d.length(),sides,1,true),c,a.clone().lerp(b,.5),
      new T.Quaternion().setFromUnitVectors(axis,d.normalize()));
  }
  const rim=outline(.962);
  rim.holes.push(outline(.826));
  const stock=new T.ExtrudeGeometry(rim,{depth:.066,bevelEnabled:fine,bevelSize:.011,bevelThickness:.009,bevelSegments:2});
  // 周边闭合灯箱位于两面压框内侧，尖角有实心的黄铜铆钉座。
  // 箱体与压框各重叠 4 毫米，正侧视角看不穿两面之间的缝。
  const sideWall=new T.ExtrudeGeometry(outline(.954),{depth:.052,bevelEnabled:false});
  put(sideWall,glass,V(0,0,-.026));
  if(fine){
    // 压边的斜角向外多出两厘米。五片折弯的护尖跨在两框之间，盖住玻璃的切口。
    const cap=new T.Shape();
    cap.moveTo(-.034,.902);cap.lineTo(-.005,.982);cap.lineTo(0,.986);
    cap.lineTo(.005,.982);cap.lineTo(.034,.902);cap.closePath();
    const cover=new T.ExtrudeGeometry(cap,{depth:.058,bevelEnabled:true,
      bevelSize:.003,bevelThickness:.003,bevelSegments:2});
    for(let i=0;i<5;i++){
      const turn=new T.Quaternion().setFromAxisAngle(V(0,0,1),tau*i/5);
      put(cover,old,V(0,0,-.029),turn);
    }
  }
  for(let side of [-1,1]){
    put(stock,brass,V(0,0,side*.055-.033));
    for(let i=0;i<10;i++){
      const middle=V(0,0,.213*side),A=point(i,.859,.074*side),B=point(i+1,.859,.074*side);
      const normal=V().crossVectors(A.clone().sub(middle),B.clone().sub(middle)).normalize();
      if(normal.z*side<0)normal.negate();
      const off=p.length/3;
      for(let q of [middle,A,B]){
        p.push(...q.toArray());n.push(...normal.toArray());
        tex.push(.5+.5*q.x,.5+.5*q.y);colors.push(...glass);
      }
      ix.push(off,off+1,off+2);
      if(!fine)continue;
      tube(middle.clone().setZ(side*.22),A.clone().setZ(side*.082),i%2?.0082:.011,old);
      tube(point(i,.853,.095*side),point(i+1,.853,.095*side),.009,bright);
      if(i%2===0){
        put(new T.SphereGeometry(.022,9,6),bright,point(i,.879,.096*side));

      }
    }
    const orientation=new T.Quaternion().setFromAxisAngle(V(1,0,0),side*pi*.5);
    put(new T.CylinderGeometry(.124,.129,.066,fine?39:14),old,V(0,0,.19*side),orientation);
    if(fine){
      put(new T.TorusGeometry(.116,.009,7,34),bright,V(0,0,.223*side));
      winterRays(([x,y],[u,v],width)=>{
        tube(V(x*.102,y*.102,side*.226),V(u*.102,v*.102,side*.226),.056*width,bright,5);
      });
    }
  }
  // 最高一轮新梢的生长点都在 12.44 米以下。铜套从 12.50 米开始抱住主轴，
  // 套口收进树轴，接线从灯座内部进入，底部可从仰角看见滚边、压条和螺丝。
  put(lathe([[.003,-1.029],[.071,-1.035],[.083,-1.03],[.086,-1.017],[.086,-.989],
    [.102,-.973],[.123,-.95],[.121,-.929],[.094,-.902],[.071,-.842],[.069,-.77],
    [.107,-.742],[.069,-.702],[.053,-.668],[.048,-.339]],fine?27:11),old);
  if(fine){
    const quarter=new T.Quaternion().setFromAxisAngle(V(1,0,0),pi*.5);
    for(let [y,r] of [[-1.024,.083],[-.96,.119],[-.944,.123],[-.926,.117],[-.769,.07]]){
      put(new T.TorusGeometry(r,.0066,7,29),bright,V(0,y,0),quarter);
    }
    const washer=new T.CylinderGeometry(.016,.016,.0038,15);
    const bolt=new T.CylinderGeometry(.0107,.0107,.011,6);
    for(let i=0;i<5;i++){
      const dir=V(S(i*1.257),0,C(i*1.257));
      const axis=new T.Quaternion().setFromUnitVectors(V(0,1,0),dir);
      put(washer,brass,dir.clone().multiplyScalar(.087).setY(-.997),axis);
      put(bolt,bright,dir.clone().multiplyScalar(.093).setY(-.997),axis);
    }
  }
  const g=new T.BufferGeometry();
  for(let [name,data,size] of [['position',p,3],['normal',n,3],['uv',tex,2],['color',colors,3]])
    g.setAttribute(name,new T.Float32BufferAttribute(data,size));
  g.setIndex(ix);
  return g;
}

