// 一张压在冷杉枝下的来信。两侧内折、贴合底边和封口各占一层，纸厚沿斜边也存在。
denUniform.damask.value=canvas(1024,768,(ctx,w,h)=>{
 ctx.fillStyle='#9a8368';ctx.fillRect(0,0,w,h);
 ctx.strokeStyle='#d39d6a';ctx.lineWidth=1.91;
 for(let i=-384;i<w+461;i+=128){
  for(let j of [-1,1]){
    ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i+j*384,h);ctx.stroke();
  }
 }
 for(let j=0;j<12;j++)for(let i=-2;i<12;i++){
   let x=(i+.5*(j%2))*128,y=j*128;
   winterMark(ctx,x,y,(i+j)%2===0?26:19,(i+j)%2===0?'#f8df9e':'#e6b569');
 }
});
denUniform.damask.value.anisotropy=onCPU?1:8;
denUniform.damask.value.wrapS=denUniform.damask.value.wrapT=T.RepeatWrapping;
denUniform.labelVoice.value=canvas(300,490,(c,w,h)=>{
 c.fillStyle='#fff';c.fillRect(0,0,w,h);
 c.strokeStyle='#413028';c.lineWidth=3.6;
 c.strokeRect(14,14,w-28,h-28);c.strokeRect(22,22,w-44,h-44);
 winterMark(c,150,195,84,'#3c3122');
 // 单独写的一行 Noël。以固定笔画呈现，离线也不依赖平台字体。
 c.save();c.translate(59,390);c.transform(.99,0,-.193,1,0,0);
 const ink=new Path2D('M-12,-40 C-34,-58 22,-82 26,-66 L3,-4 Q-8,24 -18,19 C-29,12 -7,-6 22,-4 M26,-66 Q27,-43 51,-1 Q50,-30 56,-48 C70,-90 93,-84 78,-66 M52,-9 Q59,-16 75,-25 C118,-66 93,9 71,-4 C57,-12 74,-39 83,-28 Q94,-15 113,-26 C129,-49 137,-29 117,-20 Q105,-17 111,-10 C123,9 155,-29 164,-57 C177,-107 145,-57 145,-20 C147,2 162,-1 177,-18 M113,-48 L113,-49 M130,-48 L130,-50 M85,15 Q133,6 182,19');
 c.lineWidth=5;c.lineJoin='round';c.lineCap='round';c.stroke(ink);c.restore();
});
function foldedSheet(w,pts,thick=.078){
 // 共用边界点；每片纸单独插值，避免按三角形重复顶点得到互相矛盾的环境遮挡。
 const pairs=pts.map(([x,y,z])=>new T.Vector2(x,z));
 const faces=T.ShapeUtils.triangulateShape(pairs,[]);
 let index=[],points=pts.slice();
 // 顶角大多压在另一张纸下面。必须从实际展开的面上取光，不能把角上的遮挡插值到整片三角形。
 let split=new Map();
 function half(a,b){
   const key=Math.min(a,b)*65536+Math.max(a,b);
   if(split.has(key))return split.get(key);
   let index=points.length;
   points.push(points[a].map((x,i)=>(x+points[b][i])*.5));
   split.set(key,index);
   return index;
 }
 function subdivide(a,b,c,n){
   if(n===0){index.push(a,b,c);return}
   const i=half(a,b),j=half(b,c),k=half(c,a);
   subdivide(a,i,k,n-1);subdivide(i,b,j,n-1);subdivide(k,j,c,n-1);subdivide(i,j,k,n-1);
 }
 for(let [i,j,k] of faces)subdivide(i,k,j,5);
 for(let k=pts.length;k<points.length;k++){
   let [x,y,z]=points[k];
   let rise=.014*S(.418*x+.331*z)*C(z*.251)*smooth((18.8-abs(x))*.65);
   points[k][1]+=rise;
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(points.flat(),3));
 geo.setIndex(index);geo.computeVertexNormals();
 w.insert(geo);
 const center=pts.reduce((m,q)=>m.add(V(...q)),V()).multiplyScalar(1/pts.length);
 if(thick)for(let j=0;j<pts.length;j++){
    const a=pts[j],b=pts[(j+1)%pts.length];
    const l=V(...a).distanceTo(V(...b));
    w.surface(32,5,(u,v)=>{
      let x=mix(a[0],b[0],u),z=mix(a[2],b[2],u);
      let k=Math.sin(pi*v)*thick*.593/Math.max(.186,Math.hypot(x-center.x,z-center.z));
      let rise=.014*S(.418*x+.331*z)*C(z*.251)*smooth((18.8-abs(x))*.65);
      return [x+k*(x-center.x),mix(a[1],b[1],u)+rise-(.5-.5*C(pi*v))*thick,z+k*(z-center.z),.951-.184*v];
    });
 }
}
{
 const paper=group(nearProps,-35.4,deskHeight,67.35),w=new HomeKit();
 paper.rotation.y=-.308;
 const a=18.83,b=10.95;
 w.coat(0xe2c28e,Hm.paper).board(0,.177,0,2*a,.263,2*b,.114);
 for(let s of [-1,1]){
  foldedSheet(w.coat(0xf3d7a3,Hm.paper),[[s*(a-.038),.391,-b+.293],[s*(a-.124),.427,b-.219],[s*1.461,.41,.07],[s*.117,.423,-.466]]);
 }
 foldedSheet(w.coat(0xf7dfb8,Hm.paper),[[-a,.493,b-.274],[-a+.157,.472,b-.063],[a-.354,.469,b],[a-.057,.496,b-.215],[.17,.521,-1.412],[-.24,.523,-1.412]],.156);
 foldedSheet(w.coat(0xfce6bc,Hm.paper),[[-a,.561,-b+.201],[-a+.167,.427,-b],[a-.116,.427,-b],[a,.542,-b+.257],[.418,.651,2.184],[-.238,.653,2.169]],.166);
 const seal=winterSeal(1),rad=3.07;
 seal.children.forEach((m,j)=>{
   w.coat(j?0xe0a150:0x941426,j?Hm.bronze:Hm.thinWax).insert(m.geometry,-.46,.627,.537,-pi*.5,0,-.265,rad,rad,rad*1.16);
   m.geometry.dispose();m.material.dispose();
 });
 for(let j=0;j<3;j++){
  const r=.089+.056*S(j*2.194);
   w.coat(0xa22722,Hm.thinWax).button(-3.911-j*.279,.44,.945+j*.348,r*1.271,.9*r,r,8);
 }
 w.finish(paper,'未启的信 · 雪花火漆');
}
// 丝带沿闭合的空间曲线翻折，中心结处收窄，边沿织金。双层厚度和滚边随曲线扭转。
function bendRibbon(w,points,width,col,hint=V(0,0,1),twist=0,pinch=.588,steps=48){
 const curve=new T.CatmullRomCurve3(points.map(a=>V(...a)),false,'centripetal');
 const frame=curve.computeFrenetFrames(steps,false);
 const constant=frame.tangents[0],basis=hint.addScaledVector(constant,-hint.dot(constant)).normalize();
 const phase=Math.atan2(basis.dot(frame.binormals[0]),basis.dot(frame.normals[0]));
 const spine=curve.getSpacedPoints(steps);
 const level=[],widths=[];
 for(let i=0;i<=steps;i++){
  const t=i/steps;
  let a=phase+twist*S(t*pi)+.193*S(t*tau-.47),u=C(a),v=S(a);
  const N=frame.normals[i].clone().multiplyScalar(u).addScaledVector(frame.binormals[i],v);
  level.push({N,B:frame.tangents[i].clone().cross(N),m:width*(.5-pinch*.39*Math.pow(abs(2*t-1),3.61))});
 }
 function edge(i,u,dy=.0){
  const {N,B,m}=level[i];
  const lateral=m*u;
  const crown=.148*(1.-u*u)+.062*C(u*4.712+2.14*i/steps);
  return spine[i].clone().addScaledVector(N,lateral).addScaledVector(B,crown+dy);
 }
 const len=curve.getLength();
 w.coat(col,Hm.ribbon).surface(12,steps,(u,v,i,j)=>{
    let a=tau*u,h=.076*clamp(S(a)*4,-1,1);
    const p=edge(j,C(a),h);
    return [p.x,p.y,p.z,.768+.211*smooth(v*5)*smooth((1.-v)*5),len*v,width*C(a)];
 },false,true);
 for(let s of [-.946,.946]){
   const line=level.map((_,i)=>edge(i,s,.087));
   w.coat(0xd6a961,Hm.sinew).line(line,.048,steps,4);
 }
}
function giftKnot(w,y,wid,scale,hue){
 for(let d of [-1,1]){
   const s=scale*(d===1?.976:1.13);
   const p=(x,z,h)=>[d*x*s,y+s*h,.75*s*z];
   bendRibbon(w,[p(.49,0,.25),p(3.58,-.33,2.981),p(7.42,-1.619,4.36),p(10.2,-1.413,3.245),p(9.08,.189,1.737),p(6.21,.49,1.041),p(3.312,.518,.729),p(.29,.149,.271)],wid*.829,hue,V(0,0,1),d*.597);
   bendRibbon(w,[p(.49,-.751,.552),p(1.284,-3.423,1.587),p(3.713,-7.869,.629),p(6.328,-10.49,1.254),p(8.617,-12.827,.331)],wid*.813,hue,V(1,0,0),-.939*d,.042,31);
 }
 w.coat(hue,Hm.ribbon).board(0,y+1.236*scale,0,wid*.642,2.38*scale,wid*.943,.81*scale,.194,.241,.186);
}
function wrappedGift(x,z,l,h,d,a,tint,ribbon,print,shift,tag){
 const w=new HomeKit(),pose=group(nearProps,x,deskHeight+shift,z);
 pose.rotation.y=a;
 const wid=min(d,l)*.161;
 const X=l*.5,Z=d*.5;
 w.coat(tint,print?Hm.card:Hm.paper).board(0,h*.5,0,l,h,d,.468);
 w.coat(tint,Hm.paper).board(0,h-.573,0,l+.461,1.195,d+.479,.274);
 // 折向短边的下层包装纸和沿棱线的暗部。
 for(let s of [-1,1]){
   w.coat(tint,Hm.paper).surface(4,7,(u,v)=>{
    let Y=.589+v*(h-2.024);
    let Z0=(Z-.267)*(u*2-1.)*(1.-.836*v);
    return [s*(X+.092+.119*S(pi*v)*S(pi*u)),Y,Z0,.902+.090*S(pi*v)];
   });
   for(let e of [-1,1]){
    let path=[[s*(X+.045),.449,e*(Z-.31)],[s*(X+.192),h*.471,e*(Z*.563)],[s*(X+.104),h-1.496,e*(Z*.147)]];
    w.coat(tint,Hm.paper).line(path,.068,6,4);
   }
   // 丝带越过顶边再贴住纸面，两道金线跟着中心折线走。内侧无穿过盒盖的线段。
   for(let along of [0,1]){
     let d=along?Z:X,H=h+(along?.319:.155);
     let shape=[[.02,d+.137],[h-1.63,d+.142],[h-1.183,d+.263],[h-.789,d+.354],[h-.191,d+.359],
       [H-.257,d+.326],[H-.129,d+.254],[H-.041,d+.141],[H,d-.04],[H,d-.483],[H,.0]];
     const f=(i,t,edge=0)=>{
       let [y,q]=shape[i],roll=.074*(1.-t*t)+edge;
       if(i<=7)q+=roll;
       if(i>=5)y+=roll;
       return along?[t*.5*wid,y,s*q]:[s*q,y,t*.5*wid];
     };
     w.coat(ribbon,Hm.ribbon).surface(6,shape.length-1,(u,v,i,j)=>[...f(j,2*u-1.),.996,u*wid,v*8.5],(s<0)!==!!along);
     for(let r of [-1,1])w.coat(0xe5bb72,Hm.sinew).surface(1,shape.length-1,(u,v,i,j)=>[...f(j,r*(.908+.041*u),.024),1,u,v]);
   }
 }
 giftKnot(w,h+.451,wid,min(1.62,wid/4.49),ribbon);
 if(tag){
   const tilt=new T.Quaternion().setFromEuler(new T.Euler(-.062,0,-.395,'YXZ'));
   const px=-wid*1.658,py=h-4.614,pz=Z+.567;
   const local=(x,y,z)=>V(x,y,z).applyQuaternion(tilt).add(V(px,py,pz));
   const hole=local(0,2.2,.114);
   w.coat(0xe9c99b,Hm.paper).board(px,py,pz,3.68,5.961,.173,.085,-.062,0,-.395);
   w.coat(0xebcf9a,Hm.page).surface(6,7,(u,v)=>[...local((u-.5)*3.57,(v-.5)*5.831,.098).toArray(),1,u,v]);
   w.coat(0x95703c,Hm.bronze).ring(...hole.toArray(),.244,.086,-.062,0,-.395,16);
   w.coat(0x493523,Hm.iron).button(...hole.toArray(),.175,.175,.062,8);
   w.coat(0xe6ce9c,Hm.sinew).line([[0,h+1,0],[-wid*.771,h+.27,Z*.29],[-wid*1.34,h+.178,Z*.83],[hole.x+.221,h+.129,Z],
       [hole.x+.15,h-.67,Z+.72],[hole.x,hole.y+.19,hole.z+.28],hole.toArray()],.063,42,6);
 }
 w.finish(pose,'包裹 · '+tint);
}
wrappedGift(-92,-24.5,39.8,34.64,34.01,-.226,0xa72c3a,0xd89b51,true,0,true);
wrappedGift(-93.3,9.71,26.14,18.11,22.52,.222,0x347461,0xd49d5a,false,0,false);
wrappedGift(96.64,-19.71,32.1,20.58,28.86,.37,0x244f61,0xb64737,true,0,true);
