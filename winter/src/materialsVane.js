  // 屋脊的箭簇和尾翼隔着旋转套筒保持平衡，竖轴落在既有塔尖中心。
  for(let [y,r,h] of [[21.664,.077,.053],[21.981,.086,.159],[22.124,.061,.048],[22.308,.054,.113]])
   Y(church,0xad7544,0,y,0,r,h,clockAxle,castMetal);
}
const vaneArm=group(church,0,22.033,0);
plate(vaneArm,0xb17d44,0,0,0,1.826,.041,.037);
part(vaneArm,clockAxle,0xd29f59,0,0,0,.097,.12,.097,0,0,0,castMetal);
{
 const wing=new T.Shape();
 wing.moveTo(-.453,0);wing.lineTo(-.58,.144);wing.lineTo(-.916,.195);wing.lineTo(-.828,0);wing.lineTo(-.916,-.195);wing.lineTo(-.58,-.144);wing.closePath();
 const arrow=new T.Shape();
 arrow.moveTo(.988,0);arrow.lineTo(.594,.146);arrow.lineTo(.677,0);arrow.lineTo(.594,-.146);arrow.closePath();
 for(let fig of [wing,arrow]){
  let g=new T.ExtrudeGeometry(fig,{depth:.018,bevelEnabled:true,bevelSegments:1,bevelThickness:.006,bevelSize:.006});
  part(vaneArm,g,0xc38d4c,0,0,-.01,1,1,1,0,0,0,castMetal);
 }
 for(let k of [-1,1])for(let j=0;j<3;j++){
  plate(vaneArm,0x96642e,-.654-j*.072,.011*k,0,.021,.259,.046,0,0,-.331*k);
 }
 for(let j=0;j<4;j++){
  let a=j*pi*.5;
  plate(church,0xb78244,.309*S(a),21.787,.309*C(a),.027,.036,.667,0,a);
  stud(church,.655*S(a),21.787,.655*C(a),.051,0xd89d4d);
 }
 part(church,ceramic,0xffda8f,0,22.414,0,.089,.106,.089,0,0,0,bright);
 glow(church,0,22.436,0,1.657,0xffbb61);
}
