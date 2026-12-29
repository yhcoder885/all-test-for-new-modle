// 贴脸可见的实物都在各自的局部坐标里装配。合并相同着色方式的零件，避免每颗螺钉一次绘制。
// 尺寸以米计，转台曲线为 [半径,高]。近远级共用同一批顶点，只减少小于像素的弧段。
const craftMeshes=[];
class Workshop {
 constructor(){
  this.p=[];this.n=[];this.c=[];this.uv=[];this.i=[];this.reduced=[];this.rare=[];
  this.tint=0x999999;this.kind=0;this.small=false;
 }
 coat(tint,kind=0,minor=0){this.tint=tint;this.kind=kind;this.small=minor;return this}
 insert(geo,x=0,y=0,z=0,rx=0,ry=0,rz=0,w=1,h=1,d=1,warp=null){
  const p=geo.attributes.position,uv=geo.attributes.uv;
  if(!geo.attributes.normal)geo.computeVertexNormals();
  const normal=geo.attributes.normal;
  const offset=this.p.length/3,dye=new T.Color(this.tint),v=V(),n=V(),q=new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ'));
  const weights=geo.attributes.shade;
  for(let j=0;j<p.count;j++){
   v.set(p.getX(j)*w,p.getY(j)*h,p.getZ(j)*d).applyQuaternion(q);
   n.set(normal.getX(j)/w,normal.getY(j)/h,normal.getZ(j)/d).applyQuaternion(q).normalize();
   v.x+=x;v.y+=y;v.z+=z;
   if(warp)warp(v,n,j);
   const shade=weights?weights.getX(j):1;
   this.p.push(v.x,v.y,v.z);
   this.n.push(n.x,n.y,n.z);
   this.c.push(dye.r*shade,dye.g*shade,dye.b*shade,this.kind);
   this.uv.push(uv?uv.getX(j):v.x,uv?uv.getY(j):v.y);
  }
  const idx=geo.index?.array||Array.from({length:p.count},(_,i)=>i);
  const coarse=indexForDistance(geo)||idx;
  for(let a of idx)this.i.push(offset+a);
  for(let a of coarse){if(this.small<2)this.reduced.push(offset+a);if(!this.small)this.rare.push(offset+a)}
  return this
 }
 turn(path,count=60,x=0,y=0,z=0,rx=0,ry=0,rz=0,start=0,range=tau){
  const outline=path.map(a=>new T.Vector2(...a));
  return this.insert(new T.LatheGeometry(outline,count,start,range),x,y,z,rx,ry,rz)
 }
 board(x,y,z,w,h,d,r=.003,rx=0,ry=0,rz=0,warp=null){
  let shape=roundStock.clone(),p=shape.attributes.position,n=shape.attributes.normal;
  r=min(r,w*.49,h*.49,d*.49);
  for(let i=0;i<p.count;i++){
   p.setXYZ(i,Math.sign(p.getX(i))*(w*.5-r)+n.getX(i)*r,
      Math.sign(p.getY(i))*(h*.5-r)+n.getY(i)*r,
      Math.sign(p.getZ(i))*(d*.5-r)+n.getZ(i)*r);
  }
  return this.insert(shape,x,y,z,rx,ry,rz,1,1,1,warp)
 }
 button(x,y,z,w,h=w,d=w,s=12,rx=0,ry=0,rz=0){
  return this.insert(new T.SphereGeometry(1,s,Math.max(5,Math.round(s*.66))),x,y,z,rx,ry,rz,w,h,d)
 }
 ring(x,y,z,r,width,rx=0,ry=0,rz=0,count=40,segments=8){
  return this.insert(new T.TorusGeometry(r,width,segments,count),x,y,z,rx,ry,rz)
 }
 line(pts,r,n=14,round=8,closed=false){
  const path=new T.CatmullRomCurve3(pts.map(a=>Array.isArray(a)?V(...a):a),closed);
  return this.insert(new T.TubeGeometry(path,n,r,round,closed))
 }
 surface(nx,ny,sample,reverse=false,copy=false,warp=null,reduce=null){
  let p=[],shade=[],uv=[],ii=[];
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
   let s=sample(i/nx,j/ny,i,j),k=j*(nx+1)+i;
   p.push(s[0],s[1],s[2]);shade.push(s[3]??1);uv.push(s[4]??i/nx,s[5]??j/ny);
   if(i===nx||j===ny)continue;
   const a=k+nx+1;
   if(reverse)ii.push(k,a,k+1,k+1,a,a+1);else ii.push(k,k+1,a,k+1,a+1,a);
  }
  let geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(p,3));
  geo.setAttribute('shade',new T.Float32BufferAttribute(shade,1));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setIndex(ii);geo.computeVertexNormals();
  if(copy){
   let a=geo.attributes.normal;
   for(let j=0;j<=ny;j++) {
    let k=j*(nx+1),l=k+nx,v=V().fromBufferAttribute(a,k).add(V().fromBufferAttribute(a,l)).normalize();
    a.setXYZ(k,v.x,v.y,v.z);a.setXYZ(l,v.x,v.y,v.z);
   }
  }
  if(reduce){
   const far=[],[u,v]=reduce,k=(x,y)=>Math.round(y*ny/v)*(nx+1)+Math.round(x*nx/u);
   for(let y=0;y<v;y++)for(let x=0;x<u;x++){
    let a=k(x,y),b=k(x+1,y),c=k(x,y+1),d=k(x+1,y+1);
    if(reverse)far.push(a,c,b,b,c,d);else far.push(a,b,c,b,d,c);
   }
   lowIndexPool.set(geo,far);
  }
  return this.insert(geo,0,0,0,0,0,0,1,1,1,warp)
 }
 finish(g,name,material=craftMaterial,cutoff=.005){
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(this.p,3));
  geo.setAttribute('normal',new T.Float32BufferAttribute(this.n,3));
  geo.setAttribute('patina',new T.Float32BufferAttribute(this.c,4));
  geo.setAttribute('uv',new T.Float32BufferAttribute(this.uv,2));
  geo.setAttribute('contact',new T.Uint8BufferAttribute(new Uint8Array(this.p.length/3).fill(255),1,true));
  geo.setIndex(this.i);geo.computeBoundingSphere();
  const m=mesh(g,geo,material);
  m.name=name;geo.name=name;
  if(cutoff>0&&this.rare.length&&this.i.length>this.rare.length){
   const variants=[geo];
   for(let index of [this.reduced,this.rare]){
    let lod=new T.BufferGeometry();lod.attributes={...geo.attributes};
    lod.setIndex(index);lod.boundingSphere=geo.boundingSphere;variants.push(lod);
   }
   craftMeshes.push({m,variants,cutoff,sphere:new T.Sphere()});
  }
  return m
 }
}
function chooseCraft(eye,mirror){
 let p=eye.position,f=eye.userData.focal*(mirror?.68:1);
 for(let {m,variants,cutoff,sphere} of craftMeshes){
  m.updateWorldMatrix(true,false);
  sphere.copy(variants[0].boundingSphere).applyMatrix4(m.matrixWorld);
  let d=sphere.distanceToPoint(p),size=cutoff*f;
  m.geometry=variants[d<1.5*size?0:d<4.7*size?1:2];
  m.visible=viewCull.intersectsSphere(sphere)&&!behindMasonry(sphere);
 }
}
// 0 烤漆铸铁，1 黄铜，2 发黑钢，3 雪，4 蜡纸，5 珐琅字牌，6 木料，7 麻绳，8 湿岩，9 毛呢。
// 10 润湿实木，11 立桩，12 端面，13 缆绳纤维。
const craftLabel={value:null},craftMaterial=new T.ShaderMaterial({
 uniforms:{
  skyGrid:pavements.irradiance,gridCafe:cafePower,
  micro:texset.snow_02_nor_gl,flakesAl:texset.snow_02_diff,
  woodAl:texset.wood_table_diff,woodN:texset.wood_table_nor_gl,
  timberDiff:texset.dark_wooden_planks_diff,timberN:texset.dark_wooden_planks_nor_gl,
  labelMap:craftLabel,
  sources:nearestLight,panes:glowNear,orient:winDir,litTree:gradeUniform,
 },
 vertexShader:`
 attribute vec4 patina;attribute float contact;
 varying vec3 P,N,local;varying vec4 ink;varying vec2 st;varying float cavities;
 void main(){
  vec4 q=modelMatrix*vec4(position,1.);
  P=q.xyz;N=normalize(mat3(modelMatrix)*normal);
  local=position;ink=patina;st=uv;cavities=contact;
  gl_Position=projectionMatrix*viewMatrix*q;
 }`,
 fragmentShader:ambientGL+`/* @METAL@ */`
});
