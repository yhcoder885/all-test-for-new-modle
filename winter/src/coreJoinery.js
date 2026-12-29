// 木料轴向纹理随局部构件旋转。端切与侧面使用不同纤维方向，浅倒棱处共享法线。
// 默认宽、高、厚中最长的一维为生长方向。可用 axis 覆盖，例如方形木框的短边。
function lumber(w,x,y,z,sx,sy,sz,r=.003,rx=0,ry=0,rz=0,axis=-1,warp=null){
 const dims=[sx,sy,sz];
 if(axis<0)axis=dims.indexOf(Math.max(...dims));
 const k=(axis+1)%3,l=(axis+2)%3;
 const wide=dims[k]>dims[l]?k:l,thin=wide===k?l:k;
 const q=new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')).invert();
 const start=w.p.length/3;
 const seed=Math.abs(S(11.483*x-38.11*y+1.117*z+3.142*sx+13.82*sz)*4536.47);
 const v=seed%1;
 w.board(x,y,z,sx,sy,sz,r,rx,ry,rz,warp);
 const p=V(),n=V(),c=V(x,y,z);
 for(let j=start;j<w.p.length/3;j++){
  p.fromArray(w.p,3*j).sub(c).applyQuaternion(q);n.fromArray(w.n,3*j).applyQuaternion(q);
  const a=Math.abs(n.getComponent(axis));
  const data=p.getComponent(axis),side=p.getComponent(wide),edge=p.getComponent(thin);
  if(a>.89){
   w.c[j*4+3]=12;
   w.uv[j*2]=side+(v-.37)*.084;
   w.uv[j*2+1]=edge+.107*S(seed*157);
  }else{
   const f=dims[wide],t=dims[thin];
   const strip=Math.floor(seed)%8;
   const coord=(side+.6*edge)/(f+.6*t);
   w.uv[j*2]=data*.481+v;
   w.uv[j*2+1]=(strip+.52+.696*coord+.039*C(4.22*data+seed))/8.;
  }
 }
 return w
}
// 横截面有三股相捻的轮廓，下垂、过孔和绕桩时用沿线传递的局部标架展开，无世界轴翻转。
function hawser(w,pts,r,steps=44,color=0xd4a467,tier=0){
 const spline=new T.CatmullRomCurve3(pts.map(p=>Array.isArray(p)?V(...p):p));
 const repeat=spline.getLength()/(r*2.48);
 const path=spline.getSpacedPoints(steps),frames=spline.computeFrenetFrames(steps,false);
 w.coat(color,13,tier).surface(15,steps,(u,v,i,j)=>{
  const a=tau*u;
  const ridges=3*u-v*repeat;
  let size=r*(.91+.098*C(tau*ridges)+.015*C(tau*ridges*2));
  const nd=frames.normals[j],bd=frames.binormals[j];
  const p=path[j].clone().addScaledVector(nd,size*C(a)).addScaledVector(bd,size*S(a));
  return [p.x,p.y,p.z,.966+.063*C(tau*ridges),u,repeat*v]
 },false,true,null,[6,Math.ceil(steps*.296)]);
 return w
}
// 被手或风扫开的薄雪，外圈没入承托面几毫米。h 和边缘的凹凸均以米为单位。
function windPile(w,x,y,z,a,b,h,theta=0,tilt=0,detail=28,tier=1,soft=1){
 const tag=S(251*x+84*y+41*z)*54;
 const c=C(theta),s=S(theta);
 const along=detail>33?10:7;
 w.coat(0xf2f7ff,3,tier).surface(detail,along,(u,v)=>{
  const t=u*tau;
  let r=C(v*pi*.5);
  let d0=soft*(.164*C(3*t+tag)+.109*C(5*t-tag*1.6)+.068*S(9*t+tag)+.032*S(13*t-tag*.61));
  let size=r*(1.+d0);
  const dx=a*size*S(t),dz=b*size*C(t);
  let w1=S(v*pi*.5);
  let dy=(h+.005)*Math.pow(w1,.802)-.005;
  dy+=soft*w1*h*r*(.371*d0+.112*C(t+tag+v*4.2)+.071*S(4*t-tag-3*v));
  return [x+dx*c+dz*s,y+dy+tilt*dz,z+dz*c-dx*s,.59+.373*smooth(7*v)];
 },false,true,null,[Math.max(9,Math.round(detail*.44)),4]);
 return w
}
