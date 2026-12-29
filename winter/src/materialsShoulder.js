// 石砟边坡下方伸入雪地。迎风侧侵入枕间，外侧转成与地面同采样的雪壳。
const railwayHeight=(a,d)=>{
 const base=.122+.0067*S(312*a+2.61*d)+.005*C(79*a-d*4.683)+.003*S(533*a+31.17*d);
 return base-.171*smooth((abs(d)-1.169)/.599);
};
{
 const p=[],uv=[],ids=[],rs=[-1.811,-1.613,-1.439,-1.238,-.929,-.571,0,.571,.929,1.238,1.439,1.613,1.811];
 const cap=[],seams=[];
 const setbacks=[[.935,.076],[1.029,.11],[1.12,.134],[1.233,.148],[1.301,.154],[1.395,.152],[1.489,.123],[1.589,.084],[1.751,.032],[1.904,-.006],[2.098,-.055]];
 const rows=945;
 for(let i=0;i<=rows;i++){
  const a=i*tau/rows,sa=S(a),ca=C(a);
  for(let j=0;j<rs.length;j++){
   const d=rs[j],k=p.length/3,n=rs.length,r=33+d;
   p.push(r*sa,railwayHeight(a,d),r*ca);uv.push(i*50/rows,d*.25);
   if(j&&i)ids.push(k-n-1,k-n,k,k-n-1,k,k-1);
  }
  const blocked=1.-smooth((abs(Math.atan2(sa,ca)+1.185)-.155)/.047);
  for(let s of [-1,1]){
   const sway=.046*S(37*a+s)+.031*C(67*a)+.027*S(273*a+s)+.018*C(124*a-.163);
   const heap=.019*S(38*a+s)+.015*C(151*a+s)+.009*S(297*a+s)+.011*S(11*a+s);
   for(let j=0;j<setbacks.length;j++){
    let [d,h]=setbacks[s<0?setbacks.length-1-j:j],k=cap.length/3,n=setbacks.length*2;
    let r=33+s*(d+sway+.01*C(64*a+j*2.81)),fade=smooth((d-.934)*2.11)*(1.-smooth((d-1.5)*1.744));
    let plow=(heap+.012*C(19*d+.311*S(33*a)+s)+.009*S(j*1.243+192*a+s))*fade;
    cap.push(r*sa,h+plow-.285*blocked,r*ca);
    if(i&&j)seams.push(k-n-1,k-n,k,k-n-1,k,k-1);
   }
  }
 }
 let geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(p,3));
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 geo.setIndex(ids);geo.computeVertexNormals();
 placeRing(geo,crushedRock,0);
 let crest=new T.BufferGeometry();
 crest.setAttribute('position',new T.Float32BufferAttribute(cap,3));
 crest.setIndex(seams);crest.computeVertexNormals();
 const glaze=new T.MeshLambertMaterial({color:snow});
 placeRing(crest,glaze,0,1);
 // 新断面的采样独立于镇上种子，跳过旧道床扰动次数。
 for(let i=0;i<631*9;i++)rand();
}
function looseChips(i,a,sa,ca){
 for(let j=0;j<21;j++){
  let h=j+i*21;
  let k=.319+.153*S(78.145*h+.863);
  let off=(j-10)*.132+.047*C(5.39*h),r=33+off;
  let d=Math.hypot(r,k)-33,angle=a+Math.atan2(k,r);
  if(abs(abs(d)-.751)<.087)continue;
  let size=.038+.012*S(17.317*h);
  let c=[0x6b645c,0x433d39,0x564b41,0x363330,0x575457,0x544943][h%6];
  part(world,ballastChip,c,r*sa+k*ca,railwayHeight(angle,d)-.003,r*ca-k*sa,size,.019,.026,.641*C(h),a+j*5.449,.45*S(h));
 }
}
