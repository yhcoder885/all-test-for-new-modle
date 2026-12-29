// 镜湖栈桥。实木枕梁穿过四根立桩，桥板端面预留干缩缝；临湖左侧的小托板是天灯的点火位置。
const launchShelf=V(-11.414,.803,2.424);
{
 const w=new Workshop(),pale=0xb5825e,oil=0x86502f,oak=0x956745,iron=0x4d4641,brass=0xb18551;
 const pileX=[-11.365,-9.209],piers=[.963,2.937];
 const xmid=-10.257;
 let fitted=(color,...data)=>lumber(w.coat(color,10),...data);
 // 横向托梁和三道纵梁，潮湿水线略高于现时冰封的位置。
 for(let x of pileX){
  fitted(0x82573b,x,-.023,1.95,.173,.195,2.157,.006);
  for(let z of piers){
   // 削平处夹紧，腰间的热浸铁带嵌入木料。四侧留出铁件深度。
   const side=z>2?1:-1,xdir=x<-10?-1:1;
   const capped=side===1&&xdir===-1,limit=capped?.896:1.127+.014*xdir;
   w.coat(oak,11).surface(36,16,(u,v)=>{
    const a=tau*u,k=(limit+.454)*v,h=k-.454;
    let r=.112+.006*(1-v)+.0018*S(3*a+x+xdir)+.0015*C(7*a+.66*z)+.0011*S(19*a-.28*h);
    return [x+S(a)*r,h,z+C(a)*r,.582+.418*smooth((h-.173)*2.52),k*.63+.14*x,u*.436+.12];
   },false,true,null,[18,5]);
   block(x,z,.118,.116);
   for(let [h,m] of [[.162,.046],[limit-.089,.039]]){
    const r=.121;
    w.coat(0x504743,2).turn([[.108,-m*.5],[r,-m*.5],[r+.0015,-m*.36],[r+.0015,m*.36],[r,m*.5],[.109,m*.5]],28,x,h,z);
    w.coat(0x885736,1,1).board(x+.122*xdir,h,z,.008,m*.753,.036,.002);
    for(let s of [-1,1])w.coat(0x3a3229,2,1).button(x+.127*xdir,h,z+.009*s,.005,.005,.005,9);
   }
   // 拉结螺栓带一只宽垫圈和承托臂。
   for(let y of [.082,.294]){
    w.coat(0x64432e,2,1).turn([[0,0],[.031,0],[.031,.005],[.027,.007],[0,.007]],20,x,y,z+.115*side,side*pi*.5);
    w.coat(0x826748,1,1).turn([[0,0],[.017,0],[.017,.014],[.013,.017],[0,.017]],6,x,y,z+.121*side,side*pi*.5);
   }
   if(capped){
    // 油灯盘底尚有一段落差，黄铜接头把受力传给整根木桩。
    w.coat(0x45372c,2).turn([[0,.852],[.126,.852],[.13,.862],[.127,.891],[.112,.897],[.087,.903],[.074,.934],[0,.934]],36,x,0,z);
    w.coat(brass,1).turn([[.074,.89],[.129,.887],[.129,.893],[.095,.9],[.07,.914]],32,x,0,z);
   }else{
    w.coat(0x635242,2).turn([[.108,limit-.035],[.13,limit-.035],[.132,limit-.027],[.13,limit],[.122,limit+.008],[.009,limit+.068],[0,limit+.068]],36,x,0,z);
    w.coat(0x8d7352,1,1).ring(x,limit-.022,z,.131,.003,pi*.5);
    // 积雪沿桩帽坡面变薄。下口覆盖锥边，迎风面只粘着小块冰屑。
    w.coat(0xdbeafa,3).surface(32,9,(u,v)=>{
     const a=u*tau,r=(.129+.009*C(3*a+x)+.004*S(7*a))*C(v*pi*.5);
     const y=limit-.003+(.102+.014*C(a+z)*r/.13)*S(v*pi*.5)+r*.082*C(5*a);
     return [x+r*S(a),y,z+r*C(a),.661+.33*smooth(v*5)];
    },false,true,null,[15,5]);
   }
   for(let y of [.412,.762]){
    const zring=z+.005*side;
    // 固绳销从桩侧面穿入，两端的孔套有真实厚度。
    w.coat(0x794721,1,1).turn([[.018,-.154],[.034,-.154],[.037,-.149],[.037,-.142],[.029,-.138],[.026,-.121],[.024,.119],[.03,.145],[.037,.145],[.037,.155],[.029,.157],[.018,.155]],20,x,y,zring,0,0,-pi*.5);
   }
   const end=side>.1&&xdir<0?.579:.873;
   const turns=side<0&&xdir<0?4:2.41;
   const lines=Array.from({length:55},(_,j)=>{
    const t=j/54,a=tau*turns*t;
    const r=.093+.035*smooth(t*21);
    return [x+r*C(a),end+t*turns*.029,z+r*S(a)];
   });
   hawser(w,lines,.017,76,0xc0905f,1);
   const a=tau*turns,last=lines.at(-1),fin=[];
   for(let i=0;i<=17;i++){
    const f=i/17,r=.128+.027*S(f*pi)-.039*smooth((f-.743)*3.94);
    fin.push([x+r*C(a+1.42*f),last[1]+.015*S(tau*f)-.064*f,z+r*S(a+1.42*f)]);
   }
   hawser(w,fin,.017,24,0x9b744e,1);
  }
 }
 for(let z of [1.14,1.95,2.76]){
  fitted(z===1.95?0x6d4938:oak,xmid,.084,z,2.705,.136,.132,.005);
  for(let x of pileX){
   w.coat(0x3b3735,2,1).board(x,.135,z,.168,.046,.146,.005);
  }
 }
 // 斜方支撑、墩台和端梁。
 for(let x of [-11.516,-8.996]){
  fitted(0x614331,x,.078,1.95,.111,.135,1.867,.007);
  w.coat(iron,2).board(x,.032,1.95,.119,.028,1.888,.006);
  for(let z of [1.14,1.95,2.76])
   w.coat(brass,1,1).turn([[0,0],[.015,0],[.015,.016],[.011,.02],[0,.02]],6,x+(x<-10?-.052:.052),.092,z,0,0,x<-10?pi*.5:-pi*.5);
 }
 for(let s of [-1,1]){
  let z=1.95+s*.99;
  block(xmid,z,.985,.002);
  // 两条松紧略异的系索均由套孔支承。下方留有视线。
  for(let [height,sag] of [[.762,.149],[.412,.117]]){
   const pts=Array.from({length:33},(_,i)=>{
    const x=mix(pileX[0]-.21,pileX[1]+.21,i/32),u=clamp((x-pileX[0]-.158)/(pileX[1]-pileX[0]-.316));
    return [x,height-4*u*(1-u)*sag,z+.003*s+.014*s*S(u*pi)];
   });
   hawser(w,pts,height>.5?.0195:.0168,118,height>.5?0xc49769:0xae8359);
   for(let e of [-1,1]){
    const x=e<0?pileX[0]:pileX[1];
    const knot=Array.from({length:27},(_,j)=>{
     let a=j*.34,r=.034*smooth(j/4);
     return [x+e*(.187+j*.0021),height+r*S(a),z+r*C(a)];
    });
    const end=knot.at(-1);
    knot.push([x+.267*e,height+.006,z-.035],[x+.255*e,height-.048,z-.008],[x+.239*e,height-.091,z+.01],[x+.245*e,height-.125,z-.011]);
    hawser(w,knot,.0158,43,0xc49769,1);
    w.coat(0x694331,7,1).button(x+.245*e,height-.125,z-.011,.015,.006,.015,12);
    w.coat(0x8e6643,7,2).ring(x+.245*e,height-.116,z-.011,.014,.0032,pi*.5,16,5);
   }
  }
 }
 // 板材整体向两侧微落水。中心留下被鞋磨湿的横纹，边缘有少许湿雪。
 const colors=[0x916441,0x996944,0x896043,0xa37852,0x996e47,0x8a5d3f,0x806447];
 for(let j=0;j<14;j++){
  const x=-11.47+j*.19,h=.181+.0016*S(2.1*j),depth=1.827+.014*C(4.5*j);
  fitted(colors[(j*3)%7],x,h,1.95,.182+.002*C(j*3),.062,depth,.004,0,0,0,2,(v,n)=>{
   if((abs(v.x-pileX[0])<.116||abs(v.x-pileX[1])<.116)&&abs(v.z-1.95)>.87)
     v.z=1.95+.862*Math.sign(v.z-1.95);
   v.y+=.0013*S(41*x+1.27*v.z)+.0011*C(4.8*v.z+x);
  });
  for(let z of [1.141,1.95,2.759]){
   for(let offset of [-.057,.057]){
    const y=h+.033+.0011*S(41*x+1.27*z)+.0011*C(4.8*z+x),p=x+offset+.002*S(j*8);
    w.coat(0x45362e,2,1).turn([[0,-.006],[.009,-.006],[.009,-.001],[.007,.0005],[0,.0005]],12,p,y,z);
    w.coat(0x806d51,2,2).button(p,y,z,.0067,.0018,.0067,9);
    w.coat(0x38231c,2,2).board(p,y+.00183,z,.0087,.0003,.0013,.00012,0,j*1.476+offset*31);
   }
  }
 }
 for(let side of [-1,1])for(let j=0;j<8;j++){
   const a=j*17.593+side*5.33;
   if(S(a)<-.49)continue;
   const z=1.95+side*(.812+.019*C(a*3));
   windPile(w,-11.314+j*.288+.095*C(a),.211,z,.145+.097*C(1.3*a),.059+.018*C(a),.019+.014*S(.817*a),.127*S(a),0,17,1,.86);
 }
 // 缆桩旁的青铜双角系缆器、尾端与绳圈。长轴沿桥面。
 {
  const x=-10.337,z=1.194;
  w.coat(0x796247,2).board(x,.226,z,.262,.029,.092,.006);
  for(let a of [-1,1]){
   w.coat(0xa8753d,1,1).turn([[.022,0],[.019,.034],[.021,.053],[.029,.062],[.016,.067]],16,x+.065*a,.237,z,0,0,-.223*a);
   for(let s of [-1,1])w.coat(0x554630,2,1).button(x+.107*a,.241,z+s*.022,.009,.006,.009,8);
  }
  w.coat(0xab8157,1).line([[-.201,.317],[-.156,.313],[-.11,.304],[0,.301],[.11,.304],[.156,.313],[.201,.317]].map(([a,b])=>[x+a,b,z]),.018,15,12);
  w.coat(0x946746,1,1).button(x-.201,.317,z,.015,.018,.018);
  w.coat(0x946746,1,1).button(x+.201,.317,z,.015,.018,.018);
  const coil=Array.from({length:83},(_,i)=>{
   const k=i/82,r=.043+.114*k,a=tau*4.034*k;
   return [-10.863+r*1.26*C(a),.225+.0017*S(5*a),1.293+r*S(a)];
  });
  coil.push([-10.556,.237,1.301],[x-.174,.247,z-.028],[x-.129,.261,z-.063],[x+.072,.264,z-.047],[x+.125,.269,z],[x+.087,.271,z+.037],[x-.067,.267,z+.05],[x-.119,.273,z+.004],[x+.045,.284,z-.04],[x+.118,.306,z-.062],[x+.137,.321,z],[x+.137,.304,z+.068],[x+.207,.261,z+.091],[x+.461,.225,z+.11]);
  hawser(w,coil,.0136,203,0xd5ac7d,1);
 }
 // 左前角的侧托板，插舌连接到明火灯立桩。支点和天灯下圈的高度相同。
 const x=launchShelf.x,z=launchShelf.z;
 fitted(oil,x,.448,z-.124,.087,.602,.091,.004);
 fitted(0x845439,x,.542,z+.199,.075,.603,.084,.005,-.82);
 for(let j=-1;j<=1;j++)fitted(0x936a48,x+j*.172,.768,z+.052,.169,.056,.668,.005);
 w.coat(iron,2).board(x,.722,z+.138,.497,.047,.095,.007);
 w.coat(0x774d2b,1).turn([[0,-.012],[.204,-.012],[.207,0],[.198,.018],[.195,.018],[.19,.004],[0,.004]],44,x,.797,z);
 w.finish(world,'镜湖 · 栈桥、桩脚、索结与放灯台',craftMaterial,.0127);
 block(x,z+.045,.239,.319);
 lantern(world,pileX[0],1.213,piers[1],.91);
}
