// 主树由四根斜撑和夹箍固定。底盘没入雪中，树脚是一根连续的松弛电缆。
function treeStand(fine){
  const P=[],N=[],C0=[],UV=[],J=[],up=V(0,1,0),normal=new T.Matrix3(),matrix=new T.Matrix4();
  const v=V(),color=new T.Color(),noTurn=new T.Quaternion(),unit=V(1,1,1);
  const traces=fine?27:11;
  const oxide=0x423932,brass=0xae8453,strap=0x282822,line=0x192b22;
  function put(g,ink,p=V(),q=noTurn,size=unit){
    const {position:a,normal:b,uv}=g.attributes,index=g.index;
    let base=P.length/3;
    matrix.compose(p,q,size);normal.getNormalMatrix(matrix);
    color.setHex(ink);
    for(let i=0;i<a.count;i++){
      v.fromBufferAttribute(a,i).applyMatrix4(matrix);
      P.push(v.x,v.y,v.z);
      v.fromBufferAttribute(b,i).applyNormalMatrix(normal);
      N.push(v.x,v.y,v.z);
      C0.push(color.r,color.g,color.b);
      UV.push(uv.getX(i),uv.getY(i));
    }
    const n=index?index.count:a.count;
    for(let i=0;i<n;i++)J.push(base+(index?index.getX(i):i));
  }
  const bolt=new T.CylinderGeometry(.012,.012,.012,6);
  const washer=new T.CylinderGeometry(.017,.017,.004,11);
  const pin=new T.CylinderGeometry(1,1,1,fine?13:7);
  function rod(a,b,r,ink){
    const delta=b.clone().sub(a),d=delta.length();
    put(pin,ink,a.clone().lerp(b,.5),new T.Quaternion().setFromUnitVectors(up,delta.normalize()),V(r,d,r));
  }
  const arc=fine?42:21;
  const hoop=V(.018,.634,.014);
  put(lathe([[.276,-.073],[.328,-.073],[.335,-.064],[.335,.064],[.328,.073],[.28,.073]],arc),oxide,hoop);
  if(fine)for(let s of [-1,1]){
    const y=.051*s;
    put(lathe([[.326,y-.006],[.339,y-.006],[.342,y],[.339,y+.006],[.326,y+.006]],arc),brass,hoop);
  }
  const lug=lathe(fine?[[.0,-.052],[.117,-.052],[.117,.01],[.104,.018],[.102,.028],[.061,.028],[.059,.04],[.0,.04]]:
    [[.0,-.051],[.114,-.051],[.114,.021],[0,.021]],traces);
  for(let j=0;j<4;j++){
    const a=tau*j/4+.157;
    const dir=V(S(a),0,C(a)),side=V(C(a),0,-S(a));
    const A=dir.clone().multiplyScalar(.778).setY(.028),B=hoop.clone().addScaledVector(dir,.314);
    put(lug,brass,A);
    rod(A,B,.037,strap);
    if(!fine)continue;
    for(let f of [.132,.924]){
      rod(A.clone().lerp(B,f-.027),A.clone().lerp(B,f+.027),.046,oxide);
      rod(A.clone().lerp(B,f-.011),A.clone().lerp(B,f+.011),.0467,brass);
    }
    for(let s of [-1,1]){
      const mount=A.clone().addScaledVector(side,s*.079);
      put(washer,strap,mount.clone().setY(.058));
      put(bolt,oxide,mount.clone().setY(.066));
      const host=B.clone().addScaledVector(dir,.013).addScaledVector(side,s*.074);
      const q=new T.Quaternion().setFromUnitVectors(up,dir);
      put(washer,strap,host,q);
      put(bolt,brass,host.addScaledVector(dir,.009),q);
    }
  }
  const path=[V(-.882,-.041,.609),V(-.873,.025,.619),V(-.812,.051,.648)];
  const rings=fine?128:56;
  for(let i=0;i<=rings;i++){
    let u=i/rings,a=tau*4*u;
    const r=.145+.011*S(2*a+.18)+.007*C(3*a-u);
    path.push(V(-.826+r*S(a)+u*.011,.018+u*.118+.009*S(a*2+u),.497+(r+.017)*C(a)));
  }
  path.push(V(-.685,.139,.614),V(-.612,.126,.514),V(-.556,.155,.417),V(-.477,.211,.353),
      V(-.372,.274,.192),V(-.321,.376,.126),V(-.301,.503,.083),V(-.282,.677,.089),V(-.277,.916,.12),V(-.234,1.183,.094));
  put(new T.TubeGeometry(new T.CatmullRomCurve3(path),fine?187:79,.0136,fine?9:5,false),line);
  if(fine){
    const lacing=new T.TorusGeometry(.065,.0052,6,21);
    for(let angle of [1.351,3.337,5.122]){
      const at=V(-.819+.15*S(angle),.075,.497+.166*C(angle));
      const turn=new T.Quaternion().setFromAxisAngle(up,angle);
      put(lacing,brass,at,turn,V(.34,1.171,1));
    }
  }
  const g=new T.BufferGeometry();
  for(let [name,data,k] of [['position',P,3],['normal',N,3],['color',C0,3],['uv',UV,2]])
    g.setAttribute(name,new T.Float32BufferAttribute(data,k));
  g.setIndex(J);
  return g;
}

function rootSnow(n=72,rings=11){
  const points=[],tris=[];
  for(let i=0;i<n;i++){
    let a=tau*i/n;
    for(let j=0;j<rings;j++){
      const f=j/(rings-1),smooth=f*f*(3.-2.*f);
      // 迎风侧薄，背风侧铺得更宽。低频扰动使脚坡连续，避免角向锯齿造成悬片。
      const span=.071+.009*S(3*a-.2)+.005*S(7*a+.713)+.0022*C(11*a);
      const d=.013+f*span;
      const knuckle=.0197+.0036*S(3*a+2*f)+.0019*C(a*6-2*f);
      let h=knuckle*(1.-smooth)-.0014-.009*Math.pow(f,6.);
      h+=.00137*(S(7*a+2*f)+.45*C(13*a-f))*S(pi*f);
      points.push(S(a)*d,h,C(a)*d);
      let q=i*rings+j,l=(i+1)%n*rings+j;
      if(j+1<rings)tris.push(q,q+1,l,q+1,l+1,l);
    }
  }
  let g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(points,3));
  g.setIndex(tris);g.computeVertexNormals();return g;
}

// 树根雪坡和湖岸共用同一批脚印的高度与法线。根际坡面有独自起伏，外圈逐渐接到实测地表。
const snowAprons=(()=>{
  const drifts=[],tiles=new Map();
  function register(x,z,h){
    const bound=new T.Sphere(V(x,.064,z),.108*h+.036);
    drifts.push({x,z,h,bound});
  }
  function ringsOf(size){
    let tile=tiles.get(size);
    if(tile)return tile;
    const n=size*32,nr=4*(size+1)+1,g=rootSnow(n,nr);
    const indices=[],ranges=[];
    for(const step of [1,2,4]){
      let first=indices.length;
      for(let j=0;j<n;j+=step){
        let k=(j+step)%n*nr;
        for(let i=0;i<nr-1;i+=step){
          let a=j*nr+i,b=k+i;
          indices.push(a,a+step,b,a+step,b+step,b);
        }
      }
      ranges.push([first,indices.length-first]);
    }
    const index=new T.BufferAttribute(new Uint16Array(indices),1);
    tile={n,nr,ranges,p:g.attributes.position,index,fine:g.index};
    tiles.set(size,tile);
    return tile;
  }
  function bind(d){
    const {x,z,h}=d;
    const hero=x===0&&z===0;
    const size=hero?3:h>8.4?5:h>6.3?4:3;
    const tile=d.tile=ringsOf(size);
    const g=new T.BufferGeometry(),data=tile.p.clone();
    const angle=x,yScale=h*(hero?.49:1),si=S(angle),co=C(angle);
    for(let i=0;i<data.count;i++){
      const dx=data.getX(i)*h,dz=data.getZ(i)*h;
      const px=x+co*dx+si*dz,pz=z+co*dz-si*dx;
      const f=(i%tile.nr)/(tile.nr-1);
      const ground=terrainHeight(px,pz);
      const cargo=data.getY(i)*yScale;
      // 内坡保住露出地表的木质根肩，脚坡以平缓的弧度沉入未压实的积雪。
      const delta=cargo-ground;
      const positive=max(0,delta+.007);
      const r=positive*positive/(.016+positive)-.00126;
      const soft=mix(delta,r,smooth((f-.33)*3.3));
      const burial=smooth((f-.767)/.233);
      data.setXYZ(i,px,ground+mix(soft,min(delta,-.046),burial),pz);
    }
    g.setAttribute("position",data);
    g.setIndex(tile.fine);g.computeVertexNormals();g.setIndex(tile.index);
    g.boundingSphere=d.bound;
    const m=d.mesh=new T.Mesh(g,shoreBody.material);
    m.name="雪松 · 树根压雪";
    m.userData.streetDrift=true;
    m.frustumCulled=false;world.add(m);
  }
  function submit(eye,scale,mirror){
    for(let d of drifts){
      const l=d.bound.distanceToPoint(eye.position)*scale;
      if(l>(mirror?10:21.59)||!viewCull.intersectsSphere(d.bound)||
        typeof behindMasonry==="function"&&behindMasonry(d.bound)){
        if(d.mesh)d.mesh.visible=false;
        continue;
      }
      if(!d.mesh)bind(d);
      d.mesh.material=shoreBody.material;
      d.mesh.visible=true;
      const range=d.tile.ranges[l<2.54?0:l<6.461?1:2];
      d.mesh.geometry.setDrawRange(range[0],range[1]);
    }
  }
  return {register,submit,drifts};
})();
