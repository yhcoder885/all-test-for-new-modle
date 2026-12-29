// 49E1 截面沿定曲率路径扫掠。每 21 根枕木有一对接头，接缝位于枕间空档。
const wayBar=21*tau/315,wayStart=.5*tau/315;
{
 const side=[[62.5,0],[62.5,9],[61,10.5],[57,11.8],[17,21],[10,25],[7,32],[7,88],[10,94],[28,99],[33.5,105],[33.5,134],[31,142],[26,147],[19,148.4]];
 const contour=[...side,[0,149],...side.slice().reverse().map(([x,y])=>[-x,y])];
 const path=[...contour,contour[0]];
 const ink=path.map(([w,y])=>new T.Color(y>139?0x959397:y>102?0x886659:y>58?0x553832:0x735147).toArray());
 const caps=T.ShapeUtils.triangulateShape(contour.map(([x,y])=>new T.Vector2(x,y)),[]);
 let p=[],c=[],idx=[];
 for(let piece=0;piece<15;piece++)for(let r of [32.249,33.751]){
  const start=wayStart+piece*wayBar+.0035/r,end=start+wayBar-.007/r;
  for(let j=0;j<=28;j++){
   const a=mix(start,end,j/28),sa=S(a),ca=C(a);
   for(let i=0;i<path.length;i++){
    let [w,y]=path[i],k=p.length/3,n=path.length;
    p.push((r+w*.001)*sa,.206+y*.001,(r+w*.001)*ca);c.push(...ink[i]);
    if(i&&j)idx.push(k-n-1,k,k-n,k-n-1,k-1,k);
   }
  }
  // 连续截面生成完再附加两端的铣切平面，防止端面副本打断第一段的索引步长。
  for(let stop of [false,true]){
   const base=p.length/3,a=stop?end:start,sa=S(a),ca=C(a);
   for(let [w,y] of contour){
    p.push((r+w*.001)*sa,.206+y*.001,(r+w*.001)*ca);c.push(.047,.029,.019);
   }
   for(let [u,v,w] of caps){if(stop)idx.push(base+u,base+w,base+v);else idx.push(base+u,base+v,base+w)}
  }
 }
 const rail=new T.BufferGeometry();
 rail.setAttribute("position",new T.Float32BufferAttribute(p,3));
 rail.setAttribute("color",new T.Float32BufferAttribute(c,3));
 rail.setIndex(idx);rail.computeVertexNormals();
 placeRing(rail,railPaint,wayStart);
}
// 轨道扣件截面以轨心为横坐标，以雪地为标高。在水平切线方向压制，尺寸以毫米给出。
function railStamp(section,width){
 const shape=new T.Shape(section.map(([z,y])=>new T.Vector2(z*.001,y*.001)));
 const g=new T.ExtrudeGeometry(shape,{depth:width*.001,bevelEnabled:false});
 g.translate(0,0,-.0005*width);g.rotateY(-pi*.5);
 g.userData.tiny=true;
 return g;
}
const webPlate=railStamp([[6,241],[10,233],[30,227],[51,225],[52,232],[34,238],[31,244],[31,289],[37,295],[34,300],[26,303],[11,300],[7,295]],545);
const springClip=railStamp([[42,221],[59,217],[79,222],[97,222],[109,215],[120,215],[121,226],[109,232],[104,237],[68,237],[63,232],[41,229]],65);
const footRib=railStamp([[63,202],[125,202],[124,214],[96,224],[77,224],[65,219]],147);
const plateBolt=lathe([[.001,-.5],[.943,-.5],[1,-.37],[1,.371],[.897,.478],[.509,.478],[.504,.691],[.406,.732],[.001,.732]],6);
plateBolt.userData.tiny=true;
const webWasher=lathe([[.001,-.5],[1,-.5],[1,.395],[.912,.5],[.001,.5]],9);
webWasher.userData.tiny=true;
for(let k=0;k<15;k++){
 let a=wayStart+k*wayBar,sa=S(a),ca=C(a);
 for(let r of [32.249,33.751])for(let side of [-1,1]){
  let h=r+side*.041;
  part(world,webPlate,k%3?0x634339:0x4b322a,r*sa,0,r*ca,1,1,1,0,a+(side===1?0:pi),0,castMetal);
  for(let x of [-.2225,-.0625,.0625,.2225]){
   const nut=(x<0?side:-side)>0;
   let q=r+side*.033;
   part(world,webWasher,0x2e231d,q*sa+x*ca,.2665,q*ca-x*sa,.026,.009,.026,pi*.5*side,a,0,castMetal);
   part(world,nut?plateBolt:webWasher,nut?0x83543c:0x764b37,h*sa+x*ca,.2665,h*ca-x*sa,.021,.023,.021,pi*.5*side,a,0,castMetal);
  }
 }
}
