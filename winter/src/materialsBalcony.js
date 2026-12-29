// 临街花台从上层窗槛向外挑出。托梁落在两侧窗垛，角撑避开招牌上沿。
function balcony(g,w,h,f,k,X,name){
 const phase=townHouses.length,shop=!!name,paint=shop?housePaint[name][0]:0x4e3724;
 const u=k*w*.27,H=3.54;
 if(h<5.05){
  if(!shop){
   for(let j of [-1,1]){
    let x=k*w*.315+j*(w*.123+.209);
    if(abs(x)<w*.5-.213)timberShutter(g,x,1.592,f+.078,.268,1.354,phase%2?0x3f4d49:0x762c29);
   }
  }
  return;
 }
 if((!shop&&phase%2===1)||name==="TOYS"){
  const color=name==="TOYS"?0x535f51:0x713328;
  for(let j of [-1,1])timberShutter(g,u+j*.921,4.174,f+.095,.406,1.234,color);
  beam(g,color,u,4.938,f+.073,1.683,.141,.281);
  beam(g,0x7a4c32,u,5.034,f+.124,1.753,.061,.359,.147);
  capSnow(g,u,5.07,f+.171,1.692,.287,.073,phase+k);
  return;
 }
 const iron=name==="CAFÉ"||name==="FLORA"||phase%3===1;
 const rail=iron?0x332b24:0x5f3923;
 for(let j of [-1,1]){
  let x=u+.787*j;
  beam(g,0x583325,x,H-.039,f+.354,.112,.098,.815);
  if(!shop||abs(x)>1.78)beam(g,0x5a3322,x,H-.251,f+.288,.106,.128,.76,-.622);
  beam(g,paint,x,H+.314,f+.687,.089,.641,.095);
  beam(g,paint,x,H+.611,f+.363,.069,.071,.691);
  beam(g,0x593524,x,H+.054,f+.468,.075,.079,.432);
  for(let t=0;t<2;t++)plate(g,0x735030,x,H+.084+.446*t,f+.689,.103,.036,.106);
  forged(g,rivet,0xa27442,x,H+.673,f+.692,.061);
 }
 for(let q=0;q<3;q++)beam(g,0x775137,u,H+.014,f+.372+.152*q,1.78,.052,.149);
 beam(g,paint,u,H+.077,f+.687,1.633,.089,.079);
 beam(g,paint,u,H+.609,f+.688,1.679,.079,.106);
 if(iron){
  for(let j=-2;j<=2;j++){
   let x=u+.281*j;
   part(g,lozengeStock,rail,x,H+.337,f+.691,.107,.208,.127,0,0,0,castMetal);
   if(shop){
    part(g,lozengeStock,0x8a5e36,x,H+.337,f+.701,.067,.079,.11,0,0,0,castMetal);
    for(let k of [-1,1])plate(g,rail,x+.089*k,H+.337,f+.699,.049,.016,.017);
   }
   for(let k of [-1,1])plate(g,0x573d28,x,H+.337+.218*k,f+.693,.047,.038,.036);
   if(j<2)plate(g,rail,x+.141,H+.344,f+.691,.029,.467,.029);
  }
 }else for(let n=-4;n<=4;n++){
  let x=u+.163*n;
  beam(g,rail,x,H+.341,f+.688,.068,.466,.061);
  beam(g,0x996442,x,H+.374,f+.688,.087,.043,.093);
 }
 capSnow(g,u+.116*S(X+k),H+.646,f+.692,1.443,.114,.072,X+k);
 capSnow(g,u+.116*C(X+k),H+.044,f+.509,1.405,.38,.081,X+4*k);
 beam(g,0x69422d,u,4.952,f+.064,1.54,.103,.222);
 if(phase%3!==1||shop){
  for(let n of [-1,1])beam(g,0x60402a,u+n*.538,4.817,f+.157,.117,.199,.129);
  beam(g,0x5d3826,u,5.044,f+.178,1.729,.067,.479,.097);
  capSnow(g,u,5.089,f+.227,1.569,.322,.077,phase+k);
 }
}
