// 石匠的拱券样板。每块楔石沿半径收口，留灰缝和背衬，下边缘有圆角。
function wedgeBlock(n,lo,hi,z,bevel=.009){
 const shape=new T.Shape(),step=(pi-.014)/n,da=step*.5-(.003+bevel*.81)/lo;
 shape.moveTo(-lo*S(da),lo*C(da));
 for(let i=1;i<=3;i++){
  let u=da*(i*2/3-1);
  shape.lineTo(lo*S(u),lo*C(u));
 }
 for(let i=0;i<=4;i++){
  let u=da*(1-i*.5);
  shape.lineTo(hi*S(u),hi*C(u));
 }
 shape.closePath();
 return new T.ExtrudeGeometry(shape,{depth:z,bevelEnabled:true,bevelSegments:2,bevelSize:bevel,bevelThickness:bevel,curveSegments:2});
}
function arcCourse(g,x,y,z,wedge,n,palette,key,seed){
 for(let j=0;j<n;j++){
  let a=pi*((.5+j)/n-.5),center=Math.abs(.5+j-n*.5)<.1;
  let tone=palette[Math.floor(abs(S(seed+j*75))*palette.length*.999)];
  part(g,center&&key?key:wedge,center&&palette.length>2?palette[1]:tone,x,y,z,1,1,1,0,0,-a,roughStone);
 }
}
function ashlar(g,c,x,y,z,w,h,d,rx=0,ry=0,rz=0){
 beam(g,c,x,y,z,w,h,d,rx,ry,rz,sandstone);
}
