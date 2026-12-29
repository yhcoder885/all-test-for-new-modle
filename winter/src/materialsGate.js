// 从月台回望的林间门柱、立木和横向拉带。保留根系、地势和路渠的已布置位置。
const pathShoulder=lathe([[.12,0],[.186,.018],[.19,.046],[.173,.069],[.131,.101],[.114,.159],[.112,.189],[.131,.216],[.142,.229],[.142,.26],[.117,.267]],17);
for(let x of [-3.25,3.25]){
 beam(world,0x573421,x,1.428,41,.217,2.883,.217);
 beam(world,0x675047,x,.187,41,.383,.564,.388,0,0,0,sandstone);
 forged(world,pathShoulder,0x333232,x,.45,41,1);
 forged(world,pathShoulder,0x44382d,x,2.749,41,1);
 for(let h of [.74,2.051,2.574,2.731]){
  plate(world,h>2.1?0x786043:0x3c403a,x,h,41,.263,.076,.26);
  for(let k of [-1,1])part(world,plateBolt,0x9d704a,x+.137*k,h,41,.017,.016,.017,0,0,-pi*.5*k,castMetal);
 }
 lantern(world,x,3.34,41,1.15);
 shade(x,41,4,"#ff963dbf");
}
for(let side of [-1,1]){
 let last=null;
 for(let j=0;j<9;j++){
  let x=side*(2.74+rand()*.34),z=36.3+1.46*j;
  beam(world,j%2?0x55362a:0x4e3524,x,.423,z,.144,1.115,.141);
  plate(world,0x403433,x,.094,z,.168,.289,.167);
  plate(world,0x845535,x,.953,z,.157,.071,.166);
  capSnow(world,x,1.001,z,.219,.206,.072,x*19+z);
  for(let y of [.459,.813]){
   plate(world,0x5e4b34,x,y,z,.161,.056,.173);
   part(world,plateBolt,0x9d704a,x-.088*side,y,z,.019,.022,.019,0,0,side*pi*.5,castMetal);
  }
  if(last){
   let U=x-last.x,W=z-last.z,q=Math.atan2(U,W),L=Math.hypot(U,W);
   for(let y of [.459,.813]){
    beam(world,0x593a29,x-U*.5,y,z-W*.5,.086,.118,L-.089,0,q);
    if(y>.7)part(world,snowGeo(j%5),snow,x-U*.5,.874,z-W*.5,.115,.054,L-.077,0,q,0,snowSkin);
   }
  }
  O(world,snow,x+side*.24,.079,z,.72,.22+rand()*.19,1.1);
  last={x,z};
 }
