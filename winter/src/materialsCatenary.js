// 节日横彩。小梢裹在钢丝上，吊耳进入最外层木墙。
function holidayChain(g,p,q,h,count,brightSide=1){
 const stationTrim=g!==world;
 let last=p.clone();
 for(let j=0;j<=count;j++){
  let t=j/count,a=4*h*t*(1-t);
  let r=.186+.056*rand(),m=p.clone().lerp(q,t);
  m.y-=a;
  if(j===0||j===count){
   let len=stationTrim?.265:.387;
   plate(g,0x654732,m.x,m.y,m.z-brightSide*len*.482,.048,.114,len);
   if(!stationTrim)plate(g,0x634a2c,m.x,m.y,m.z-len*.913,.143,.167,.06);
   stud(g,m.x,m.y,m.z+.027,.021,0x8f663f);
   if(j===0)continue;
  }
  let n=m.clone().lerp(last,.5),d=m.clone().sub(last);
  let rot=Math.atan2(d.y,d.x);
  B(g,0x30251a,n.x,n.y,n.z,d.length()+.014,.027,.033,0,0,rot);
  part(g,boundSprig,0xf3ffda,last.x,last.y,last.z,r*.706,r*.898,r*.724,.187*C(j*5),.38*S(j*3),rot-pi*.5,spruceShade);
  if(j%2===0){
   Y(g,0x7f5032,n.x,n.y-.043,n.z,.014,.063,cyl,castMetal);
   part(g,holidayDrop,j%3?0xffdd8d:0xff713d,n.x,n.y-.096,n.z,.036,.047,.036,0,0,0,bright);
   glow(g,n.x,n.y-.103,n.z+.024,.463,j%3?amber:0xff7042);
  }else stud(g,n.x,n.y+.029,n.z+.059,.025,j%5?0xb4232c:0x956239);
  last=m;
 }
}
