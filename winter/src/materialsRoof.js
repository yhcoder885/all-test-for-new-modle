// 按 0.92 坡度搭设椽条。屋面雪使用连通网格，积雪厚度在屋脊、烟道和檐边连续变化。
// x 与 y 共用半跨尺度，顶脊沿 z。共享五件雪壳，改变偏风和吹薄区域。
// 边界行由内向外压弯进板瓦，不额外塞白色长方体。
const roofMantles=Array.from({length:5},(_,phase)=>{
 const p=[],idx=[];
 const xs=[-1.005,-1.009,-.986,...Array.from({length:11},(_,i)=>-.936+.084*i),-.046,-.018,0,.018,.046,...Array.from({length:11},(_,i)=>.096+.084*i),.986,1.009,1.005];
 const zs=[-1.004,-1.007,-.981,...Array.from({length:17},(_,i)=>(i-8)*.116),.981,1.007,1.004];
 for(let q=0;q<xs.length;q++)for(let k=0;k<zs.length;k++){
  const x=xs[q],z=zs[k],X=abs(x),Z=abs(z);
  let ripple=.015*S(6.63*x+phase+z)*C(8.62*z-.19*x)+.009*S(18*z+13*x+phase)+.004*C(32*z-8*x);
  let thaw=Math.exp(-15*((x-.56)**2+(z+.305)**2));
  let peak=1./(1+25*x*x),rim=1./(1+87*(X-1)**2);
  let deep=.052+ripple+.024*rim+.016*S(phase+z*12)*rim-.012*peak+.009*peak*C(z*7);
  deep=max(.003,deep-.075*thaw);
  if(q===0||q===xs.length-1||!k||k===zs.length-1)deep=-.018;
  else if(q===1||q===xs.length-2||k===1||k===zs.length-2)deep*=.59;
  let v=x*(1+.008*C(phase+z*11.4)+.003*S(z*26+phase));
  let u=z*(1+.007*C(x*13-phase)+.004*C(x*34.7-3*z));
  let y=-.92*Math.sqrt(v*v+.00061)+.061+deep;
  const j=p.length/3;
  p.push(v,y,u);
  if(q&&k){let l=j-zs.length;idx.push(l-1,l,j,l-1,j,j-1);}
 }
 let g=new T.BufferGeometry();
 g.setAttribute("position",new T.Float32BufferAttribute(p,3));
 g.setIndex(idx);g.computeVertexNormals();return g;
});
const gutterForm=(()=>{
 const v=[],idx=[];
 for(let j=0;j<2;j++)for(let i=0;i<17;i++){
  let a=(i<=8?i:16-i)*pi/8;
  let r=i<=8?.073:.065;
  v.push(-r*C(a),-.92*r*S(a),j-.5);
  if(j&&i)idx.push(i-1,i,i+17,i-1,i+17,i+16);
 }
 const g=new T.BufferGeometry();
 g.setAttribute("position",new T.Float32BufferAttribute(v,3));
 g.setIndex(idx);g.computeVertexNormals();return g;
})();
const zincPipe=new T.CylinderGeometry(1,1,1,17),pipeCollar=lathe([[.046,-.022],[.057,-.021],[.062,-.011],[.062,.011],[.057,.021],[.046,.022]],14);
const chimneyLip=lathe([[.097,0],[.133,.003],[.148,.019],[.148,.041],[.139,.064],[.125,.067],[.122,.112],[.131,.124],[.139,.145],[.136,.159],[.123,.168],[.095,.167],[.094,.138],[.092,.018],[.097,0]],24);
function roofStructure(g,w,h,d,X,name){
 const half=w*.5,peak=w*.46,ridge=h+peak;
 const overhang=name?.164:.269,L=half+overhang,angle=Math.atan(.92),pitch=L/C(angle);
 const edge=ridge-.92*L,zLength=6.468,tag=townHouses.length;
 part(g,roofMantles[tag%5],snow,0,ridge,0,L,L,zLength*.5,0,0,0,snowSkin);
 for(let r of [-1,1]){
  let tilt=-r*angle;
  beam(g,0x453735,r*L*.5,ridge-.46*L+.043,0,pitch+.03,.166,zLength,0,0,tilt);
  // 挡风板分段搭接，外层防水折边盖过坡面。
  for(let side of [-1,1]){
   let z=.5*zLength*side;
   beam(g,0x56321e,r*(L*.5-.018),ridge-.46*L-.011,z,pitch+.051,.204,.114,0,0,tilt);
   plate(g,0x574634,r*(L*.5+.023),ridge-.46*L+.114,z,pitch+.014,.067,.181,0,0,tilt);
   beam(g,0x734b32,r*(L*.5-.035),ridge-.46*L-.086,z+.062*side,pitch,.022,.023,0,0,tilt);
  }
  // 屋脊下的屋面骨架与檐柱
  for(let n=-4;n<=4;n++)beam(g,0x57351e,r*(half-.164),h+.009,.754*n,.773,.143,.104,0,0,tilt);
  beam(g,0x43271d,r*(L-.008),edge-.064,0,.087,.239,zLength+.135);
  beam(g,0x62422b,r*half,h-.135,0,.198,.211,5.947);
  for(let j of [-1,1])beam(g,0x553124,r*half,(h-.05)*.5,j*2.8,.223,h-.05,.223);
  // 开口檐沟、卷边、挂带和落管。接箍在变向与中腰固定。
  let trough=r*(L+.075),gy=edge+.012;
  part(g,gutterForm,0x59483e,trough,gy,0,1,1,zLength+.099,0,0,0,castMetal);
  for(let k of [-1,1])part(g,cyl,0x8c6741,trough+.069*k,gy,0,.009,zLength+.147,.009,pi/2,0,0,castMetal);
  for(let j=-3;j<=3;j++)part(g,gutterForm,0x8c6443,trough,gy,j*1.04,1.078,1.109,.038,0,0,0,castMetal);
  let px=r*(half+.104),z=-2.414;
  part(g,zincPipe,0x514236,px,.5*(gy-.203),z,.054,gy-.456,.054,0,0,0,castMetal);
  let path=V(trough-px,.285,0);
  part(g,zincPipe,0x4c3e33,.5*(px+trough),gy-.174,z,.055,path.length()+.066,.055,0,0,-Math.atan2(path.x,path.y),castMetal);
  part(g,zincPipe,0x594331,trough,gy-.075,z,.062,.135,.062,0,0,0,castMetal);
  for(let at of [.217,h*.44,gy-.394]){
   forged(g,pipeCollar,0x977756,px,at,z);
   plate(g,0x3f362c,px-r*.088,at,z,.106,.028,.04);
  }
  // 排水嘴沿背巷偏斜，口内保留暗部。
  part(g,zincPipe,0x655344,px,.112,z-.07,.055,.199,.055,.774,0,0,castMetal);
  part(g,cyl,0x201711,px,.039,z-.141,.042,.01,.042,.774);
  // 轻细屋檐灯，铜灯座紧贴木条。保留全局随机数顺序。
  for(let j=0;j<16;j++){
   const x=j*w/28;
   let v=rand();
   if((j&1)&&x<L-.045){
    let y=ridge-.92*x-.159;
    part(g,cyl,0x624222,r*x,y+.035,3.301,.034,.081,.034,0,0,0,castMetal);
    part(g,ball,0xffe6b1,r*x,y-.038,3.311,.044,.061,.044,0,0,0,bright);
    glow(g,r*x,y-.041,3.36,.67);
   }else if(!(j&1)&&v>.55&&x<L-.15){
    part(g,shard,0xb4c8db,r*x,ridge-.92*x+.122,3.28,.013,v*.176,.015,.026,0,.034*C(X+j),glacier);
   }
  }
 }
 for(let k of [-1,1]){
  beam(g,0x593625,0,h,k*2.831,w+.09,.172,.148);
  beam(g,0x603922,0,h+.5*(peak+1.524),k*2.831,.15,peak-1.524,.149);
  // 斜撑端点从主横梁直接贴入斜椽
  for(let r of [-1,1]){
   let base=half*.166,across=(half-base)*.486;
   let slope=.92*(half-base-across);
   beam(g,0x543024,r*(base+across*.5),h+slope*.5,k*2.84,Math.hypot(across,slope),.125,.139,0,0,r*Math.atan2(slope,across));
  }
 }
 // 烟囱穿屋面处的上坡沟和侧向搭接泛水
 const cx=w*.29,z=-1,cy=ridge-.92*cx;
 beam(g,0x994831,cx,ridge-.87,z,.669,2.615,.728,0,0,0,masonry);
 for(let sign of [-1,1]){
  for(let n=0;n<4;n++){
   let off=(n-1.5)*.173;
   plate(g,0x5d544b,cx+off,cy+.319-.92*off,z+sign*.365,.186,.268,.024);
  }
  plate(g,0x4d463e,cx,cy+.229,z+sign*.411,.966,.028,.181,0,0,-angle);
  plate(g,0x514539,cx+sign*.337,cy+.328-.31*sign,z,.025,.306,.829);
 }
 // 砖身上的压顶有出挑，排烟管口不被雪封住。
 beam(g,0x8a5742,cx,ridge+.342,z,.731,.08,.779,0,0,0,masonry);
 beam(g,0x644e43,cx,ridge+.431,z,.801,.111,.85,0,0,0,sandstone);
 forged(g,chimneyLip,0x663a2a,cx,ridge+.478,z);
 part(g,cyl,0x151116,cx,ridge+.496,z,.102,.009,.1);
 for(let sign of [-1,1]){
  capSnow(g,cx+sign*.279,ridge+.488,z,.232,.751,.097,cx+sign*8);
  capSnow(g,cx,ridge+.485,z+sign*.308,.662,.212,.082,cx+sign*9);
 }
}
