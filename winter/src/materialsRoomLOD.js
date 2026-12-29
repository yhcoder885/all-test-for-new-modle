// 房内的点位保持 32 位浮点。法线、纹理坐标和两种图块地址交错成一个 16 字节的记录。
// 原始色号与材质号合占 4 字节，颜色到顶点着色器中才转为线性光，避免深色木饰局部色阶丢失。
function roomPacket(geo,norm,dye,pattern){
 const count=geo.attributes.position.count,light=geo.attributes.exposure.array;
 const surface=new Int16Array(count*8);
 const round=Math.round;
 for(let j=0;j<count;j++){
  const k=8*j,h=3*j,wood=dye[4*j+3]===0;
  surface[k]=round(norm[h]*32767);
  surface[k+1]=round(norm[h+1]*32767);
  surface[k+2]=round(norm[h+2]*32767);
  // 球面北极的 U 坐标超出 1 半个经线间距，保留这段环绕，避免在极点折回。
  surface[k+3]=round(pattern[h]*(wood?8191.75:16383.5));
  surface[k+4]=round(pattern[h+1]*(wood?4095.875:16383.5));
  surface[k+5]=round(pattern[h+2]*32767);
  surface[k+6]=round(light[2*j]*32767);
  surface[k+7]=round(light[2*j+1]*32767);
 }
 const m=new T.InterleavedBuffer(surface,8),c=new T.InterleavedBuffer(new Uint8Array(dye),4);
 geo.setAttribute("normal",new T.InterleavedBufferAttribute(m,3,0,true));
 geo.setAttribute("pattern",new T.InterleavedBufferAttribute(m,3,3,true));
 geo.setAttribute("exposure",new T.InterleavedBufferAttribute(m,2,6,true));
 geo.setAttribute("dye",new T.InterleavedBufferAttribute(c,3,0,true));
 geo.setAttribute("style",new T.InterleavedBufferAttribute(c,1,3,false));
}
// 远处窗洞只看得到家具的剪影。按截面半径约束投影弦高，重用实物顶点、UV、法线和炉火动画。
// 通用可见性逻辑先处理球、窗帘和回转体。这里仅换掉瓶罐、弯管、盆栽曲面的一小段索引。
function roomRings(out,offset,start,g,style,a,b,d){
 const shape=g.type,k=g.parameters;
 const around=(u,r)=>Math.min(u,Math.max(5,Math.ceil(pi/Math.acos(1-Math.min(.9,.0078/Math.max(.001,r))))));
 function patch(u,v,nu,nv,flip=false){
  out.length=offset;
  const i=(x,y)=>start+Math.round(y*v/nv)*(u+1)+Math.round(x*u/nu);
  for(let y=0;y<nv;y++){
   let l=i(0,y),h=i(0,y+1);
   for(let x=1;x<=nu;x++){
    let L=i(x,y),H=i(x,y+1);
    if(flip)out.push(h,l,H,l,L,H);
    else out.push(l,h,L,h,H,L);
    l=L;h=H;
   }
  }
 }
 if(shape==="CylinderGeometry"&&k.radiusTop>0&&k.radiusBottom>0){
  const u=k.radialSegments,v=k.heightSegments;
  let n=around(u,Math.max(abs(a),abs(d))*Math.max(k.radiusTop,k.radiusBottom));
  if(n>=u)return;
  patch(u,v,n,v);
  if(k.openEnded)return;
  for(let j=0;j<2;j++){
   const mid=start+(u+1)*(v+1)+j*(u*2+1),rim=mid+u;
   for(let x=0;x<n;x++){
    let l=rim+Math.round(x*u/n),h=rim+Math.round((x+1)*u/n);
    if(j)out.push(h,l,mid);else out.push(l,h,mid);
   }
  }
 }else if(shape==="TorusGeometry"){
  let r=Math.max(abs(a),abs(b),abs(d))*(k.radius+k.tube);
  patch(k.tubularSegments,k.radialSegments,around(k.tubularSegments,r),Math.min(4,k.radialSegments),true);
 }else if(shape==="TubeGeometry"){
  let n=Math.min(5,k.radialSegments),m=Math.max(5,Math.round(k.tubularSegments*.6));
  patch(k.radialSegments,k.tubularSegments,n,Math.min(k.tubularSegments,m));
 }else if(shape==="PlaneGeometry"&&style===17){
  patch(k.widthSegments,k.heightSegments,2,3);
 }
}
