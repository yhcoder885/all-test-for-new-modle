// 铆接包角、皮带扣和朝向月台两侧的行李签。提手垂在前壁，叠放时上盖不受力。
{
 const hide=finishMaterial(9);
 const handleCurve=new T.CatmullRomCurve3([
   V(-.102,.026,.002),V(-.096,.011,.023),V(-.066,-.027,.036),
   V(-.028,-.031,.04),V(.068,-.027,.036),V(.099,.014,.023),V(.102,.027,.002)
 ]);
 const folded=new T.TubeGeometry(handleCurve,14,.013,8);
 const ticket=canvas(328,212,c=>{
  c.fillStyle="#dec489";c.fillRect(0,0,328,212);
  c.fillStyle="#2c4a4c";c.fillRect(0,0,328,67);
  c.fillStyle="#f2d690";c.textAlign="center";c.font="bold 41px Georgia,serif";c.fillText("EVERGREEN",164,48,291);
  c.strokeStyle="#664933";c.lineWidth=4;c.strokeRect(5,5,318,202);
  c.fillStyle="#704427";c.font="bold 71px Georgia,serif";c.fillText("24",237,164);
  c.fillStyle="#314b39";
  for(let j=0;j<3;j++){
   let H=71+27*j;
   c.beginPath();c.moveTo(89,H);c.lineTo(58-j*9,H+59);c.lineTo(122+j*9,H+59);c.closePath();c.fill();
  }
 });
 const tag=basic(0xb7a177,ticket);
 const label=new T.PlaneGeometry(.129,.083);
 for(let [x,y,z,w,h,d,c] of [[-2,.275,.693,.79,.367,.482,0x793628],[-2.037,.592,.72,.606,.265,.411,0x865634],[-1.348,.299,.661,.483,.412,.37,0x435757]]){
  const b=.021,hw=w*.5-b,hh=h*.5-b,R=.026,F=z+d*.5;
  let s=new T.Shape();
  s.moveTo(-hw+R,-hh);s.lineTo(hw-R,-hh);s.absarc(hw-R,-hh+R,R,-pi*.5,0,false);
  s.lineTo(hw,hh-R);s.absarc(hw-R,hh-R,R,0,pi*.5,false);
  s.lineTo(-hw+R,hh);s.absarc(-hw+R,hh-R,R,pi*.5,pi,false);
  s.lineTo(-hw,-hh+R);s.absarc(-hw+R,-hh+R,R,pi,1.5*pi,false);s.closePath();
  const shape=new T.ExtrudeGeometry(s,{depth:d-2*b,bevelEnabled:true,bevelThickness:b,bevelSize:b,bevelSegments:3,curveSegments:3});
  shape.translate(0,0,-d*.5+b);
  part(station,shape,c,x,y,z,1,1,1,0,0,0,hide);
  const seam=y+.131*h;
  for(let side of [-1,1]){
   const X=x+side*(.5*w-.016);
   beam(station,0x482b1d,x,seam,z+side*.5*d,w-.014,.012,.008);
   beam(station,0x472a1a,x+side*w*.5,seam,z,.012,.012,d-.013);
   // 上角和底角用包皮铆牢。
   for(let j of [-1,1])for(let t of [-1,1]){
    const px=x+j*(.5*w-.046),py=y+t*(.5*h-.044),pz=z+side*(.5*d-.036);
    beam(station,0x4c2b1e,px,py,pz,.092,.088,.074);
    stud(station,px-.018*j,py-.021*t,pz+side*.039,.007,0xad7d49);
   }
   let u=x+side*.322*w;
   beam(station,0x3f2418,u,y,z,.041,h+.009,d+.014);
   for(let j of [-1,1]){
    let t=z+j*(.5*d+.012);
    plate(station,0x815329,u,seam,t,.053,.067,.01);
    plate(station,0x573525,u,seam+.003,t+.009*j,.034,.047,.014);
    for(let a of [-1,1])stud(station,u,seam+.024*a,t+.012*j,.006,0xb69953);
    plate(station,0xb69357,u,seam-.012,t+.016*j,.044,.011,.005);
   }
   plate(station,0x926e42,x+.102*side,y+.025,F+.006,.043,.051,.014);
   part(station,stationCuff,0xd5a552,x+.102*side,y+.025,F+.018,.01,.017,.01,pi/2,0,0,castMetal);
   beam(station,0x412518,u,y+h*.5+.005,z,.046,.009,d-.017);
  }
  part(station,folded,0x43281f,x,y,F+.016,1,1,1,0,0,0,hide);
  const stamp=mesh(station,label,tag,x+.172*w,y-.237*h,z-.5*d-.004);
  stamp.rotation.set(0,pi,.132);
  block(x,29.64+z,w*.5+.063,d*.5+.063);
 }
}
