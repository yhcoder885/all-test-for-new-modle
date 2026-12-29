// 街灯串两端实际落在砖墙的固定耳轴。矮檐处压小垂度，避免穿过布棚。
const socketDie=new T.CylinderGeometry(.89,1,1,7);
const holidayDrop=new T.SphereGeometry(1,9,6);
for(let [z,id,top,sag] of [[13,0,5.441,.987],[19,1,3.603,.247],[25,2,5.423,1.04],[28,2,5.431,.851]]){
 const xL=townHouses[id].g.position.x+2.814,xR=townHouses[3+id].g.position.x-2.814;
 for(let d of [-1,1]){
  let x=d<0?xL:xR;
  plate(world,0x362921,x,top,z,.081,.213,.091);
  for(let y of [top+.077,top-.077])stud(world,x-.047*d,y,z,.013,0xa97046);
  part(world,slingRing,0x715231,x-.069*d,top,z,.065,.065,.073,0,0,0,castMetal);
 }
 const clips=44,phase=(z/3)%1;
 let last=V(xL,top,z);
 for(let j=1;j<=clips;j++){
  let t=j/clips,h=t*(1-t)*4,dx=(t-.5)*8*sag/(xR-xL);
  let p=V(xL+(xR-xL)*t,top-h*sag,z+.034*h);
  let d=p.clone().sub(last),q=p.clone().lerp(last,.5);
  B(world,0x322e21,q.x,q.y,q.z,d.length()+.005,.017,.018,0,0,Math.atan2(d.y,d.x));
  last=p;
  if(j===clips)continue;
  let rx=.142*S(j*6.7),rz=.165*C(j*4.59)+dx*.3;
  let x=p.x+.086*S(rz),y=p.y-.083*C(rz),zz=p.z-.083*S(rx);
  part(world,socketDie,0x5a4534,p.x+.025*S(rz),p.y-.026,p.z-.025*S(rx),.036,.074,.036,rx,0,rz,castMetal);
  part(world,holidayDrop,j%4===id?0xff6c38:0xffdc93,x,y-.038,zz,.054,.074,.054,rx,0,rz,bright);
  glow(world,x,y-.043,zz,.598,j%4===id?0xff6234:amber);
 }
}
