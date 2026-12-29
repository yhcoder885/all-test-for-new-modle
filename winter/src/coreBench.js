// 曲线铸铁长椅。木条背面的螺母和垫圈从湖岸往回看时会露出，所有尺寸均按米计。
// 给一条 yz 平面上的铸件中心线，展开带微小圆角和凸起脊线的型材。截面受力端变宽。
function casting(w,x,points,width,height,n=24,taper=0){
 const curve=new T.CatmullRomCurve3(points.map(([z,y])=>V(0,y,z)));
 const spine=curve.getSpacedPoints(n),tan=Array.from({length:n+1},(_,j)=>curve.getTangentAt(j/n));
 const profile=[[-.93,-.81],[-.69,-.97],[.61,-1.],[.89,-.917],[1.,-.658],[1.,.661],[.89,.902],[.57,1.],[-.68,.98],[-.923,.74],[-1.,.469],[-1.,-.54],[-.93,-.81]];
 w.surface(profile.length-1,n,(u,v,i,j)=>{
   const k=tan[j],p=spine[j],gain=(1.-taper*v+.134*S(pi*v*3.));
   const f=height*profile[i][1]*.5*gain,y=p.y+f*k.z,z=p.z-f*k.y;
   return [x+.5*width*profile[i][0]*gain,y,z,.70+.27*Math.abs(profile[i][0]),u,v]
 },false,true,null,[6,Math.ceil(n*.6)]);
 return w
}
const gardenSeats=[];
{
 const keep=seed;seed=13170012;
 // 水边的长椅面朝滑冰场。拐角休憩处斜对树冠，背后留出过人的距离。
 const sites=[[-16.82,7.24,pi+.03],[6,6,-2.74],[-13,6,pi+.32],[14,1,.048],[-10.85,-6.94,-.463]];
 let code=0;
 for(let [x,z,yaw] of sites){
  const g=group(world,x,0,z);g.rotation.y=yaw;
  const deep=0x30403e,oxide=0x444e49,polish=0x9c7849,pin=0x86634c;
  const wood=[0x87523a,0x906244,0x744730,0x764934,0x8f6247,0x89583c];
  const w=new Workshop(),span=1.09+.014*C(code*4),foot=.883;
  const stick=(...args)=>casting(w.coat(deep,2),...args);
  const curl=(...args)=>casting(w.coat(oxide,2,1),...args);
  const board=(k,...args)=>lumber(w.coat(wood[(k+code)%6],10),0,...args);
  const brushed=code===0||code===2||code===4;
  const ends=[];
  for(let j=0;j<5;j++){
   const ax=j-2,bz=.105*ax,h=.445+.008*ax*ax+.012*ax;
   const slope=-Math.atan((.016*ax+.012)/.105);
   ends.push([bz,h-.033,slope,0]);
   board(j,h,bz,2*span+.005*rand(),.043,.092,.0057,slope);
   for(let a of [-1,1]){
    const snow=brushed?(.088+.126*rand()):.35+.25*rand();
    const cx=a*(span-snow-.038-.021*C(10*j+code));
    if(rand()<.066&&brushed)continue;
    windPile(w,cx,h+.021,bz,snow,.041,.016+rand()*.038,0,-Math.tan(slope),26,1,.54);
   }
  }
  const backs=[];
  for(let j=0;j<4;j++){
   const by=.591+j*.115,depth=-(.236+.241*(by-.47)+.0043*j*j);
   const tilt=-Math.atan(.241+.079*j);
   backs.push([depth,by,tilt]);
   board(j+1,by,depth,2*span,.103,.041,.006,tilt);
  }
  // 一段薄雪伏在椅背上棱。厚度由风、座位朝向和被擦掉的缺口决定。
  const [top,high,angle]=backs.at(-1);
  const z0=top+.0515*S(angle),y0=high+.0515*C(angle);
  w.coat(0xe0ebf9,3).surface(62,13,(u,v)=>{
    const h=u*2-1,t=v*tau;
    const center=.65+.392*S(code*1.93+6.1*h)+.18*C(13*h+3.6);
    const taper=.16+.84*smooth((1.-abs(h))/.089);
    const cover=(.041+.035*center+.005*C(32*h)+.004*S(49*h))*taper;
    const width=.031+cover*.382;
    const gap=smooth((.079+abs(h-.327-.321*S(code)))*4);
    return [h*(span+.006),y0+.008+.92*cover*C(t)*gap-.041*(1.-taper),z0+width*S(t)*taper+.002*S(17*h+v),.746+.24*C(t)];
  },true,false,null,[24,6]);
  // 局部风吹雪在椅背投影的间隙积聚。
  for(let j=0;j<(brushed?4:7);j++){
   const u=rand(),cx=(2*u-1)*.916;
   const len=min(.37,.134+rand()*.18,span-abs(cx));
   windPile(w,cx,.469,-.201,len,.066,.022+.043*rand(),.015,.02,22,1,.874);
  }
  for(let a of [-1,1]){
   let f=a*foot;
   const frame=ends.map(([z,y])=>[z,y-.015]);
   frame.push([.259,.436],[.28,.404],[.27,.373],[.25,.36],[.237,.372]);
   stick(f,frame,.057,.047,32,.218);
   for(let s of [-1,1]){
     const front=s>0;
     const base=front?.236:-.264;
     const joint=front?.192:-.175;
     const line=[[base,-.066],[base,.063],[base*.907,.118],[joint,.205],[joint*.81,.293],[joint*.917,.373],[joint,.428]];
     stick(f,line,.054,.057,23,.29);
     w.coat(oxide,2).turn([[.017,-.051],[.061,-.023],[.061,.039],[.053,.052],[.049,.076],[.032,.092],[.021,.104]],18,f,0,base);
     w.coat(pin,1,1).ring(f,.056,base,.047,.0037,pi*.5,16,6);
     // 铁脚的弯边、两片对称卷草和中心连接点。
     const scroll=[[.19,.137],[.143,.197],[.057,.264],[.018,.274],[-.012,.238],[.015,.208],[.044,.224],[.035,.242]];
     curl(f,scroll.map(([z,y])=>[s*z-.014,y]),.031,.033,28,.56);
     w.coat(oxide,2,1).button(f,.24,s*.035-.014,.012,.009,.01,8);
     curl(f,[[s*.137-.013,.296],[s*.113,.365],[s*.06,.398],[.0,.393]],.025,.028,12,.19);
    }
    const rest=backs.map(([z,y,t])=>[z-.044,y-.01]);
    stick(f,[[-.181,.298],[-.223,.407],[-.254,.491],...rest,[z0-.024,y0-.021],[z0+.032,y0-.013],[z0+.045,y0-.035]],.056,.049,32,.219);
    stick(f,[[.157,.411],[.202,.529],[.259,.633],[.264,.686],[.225,.724],[.042,.729],[-.154,.763],[-.298,.882]],.049,.034,32,.072);
    curl(f,[[.202,.544],[.197,.617],[.131,.66],[.051,.636],[.03,.566],[.071,.532],[.108,.551],[.092,.581],[.081,.57]],.032,.034,37,.49);
    curl(f,[[-.117,.754],[-.182,.685],[-.176,.596],[-.121,.566],[-.084,.604],[-.099,.641],[-.126,.631]],.034,.029,29,.36);
    w.coat(0x775439,1).line([[f,.692,.266],[f,.743,.213],[f,.747,.036],[f,.775,-.142],[f,.841,-.259]],.009,16,8);
    if(!brushed||rand()>.64)windPile(w,f,.746,.091,.03,.113,.023,0,-.043,19,1,.572);
    for(let [z,h,r] of ends){
      const y=h+.056,depth=z+.022*S(r);
      w.coat(polish,1,1).button(f,y,depth,.012,.0046,.012,10,r);
      w.coat(0x392d25,2,2).board(f,y+.0047,depth,.013,.001,.0016,.00042,r,.3+C(z*66));
    }
    for(let [z,y,r] of backs){
      for(let b of [-1,1]){
       const gap=b>0?.022:-.063;
       w.coat(b>0?polish:oxide,b>0?1:2,1).button(f,y-gap*S(r),z+gap*C(r),.012,.012,.0064,11,r);
      }
    }
  }
  // 横拉杆使两片铸铁支架成为一个整体。
  w.coat(oxide,2).turn([[.001,-foot-.02],[.018,-foot-.02],[.018,foot+.02],[.001,foot+.02]],14,0,.291,-.17,0,0,pi*.5);
  for(let side of [-1,1])w.coat(pin,1,1).turn([[0,-.01],[.026,-.01],[.026,.009],[.021,.013],[0,.013]],6,side*(foot+.032),.291,-.17,0,0,pi*.5);
  const b=w.finish(g,'湖畔铁花长椅 '+code,craftMaterial,.0089);
  gardenSeats.push({x,z,yaw,span,g,b});
  for(let i=-3;i<=3;i++)block(x+span*.2857*i*C(yaw),z-span*.2857*i*S(yaw),.173+.18*abs(S(yaw)),.32);
  code++;
 }
 seed=keep;
}
