// 双缸、四根联动轴。两侧曲柄相差九十度，计量基准为轮箍踏面，汽缸前移到首轮以外。
const valveLinks=[];
function addLink(section,s){
 const g=group(cars[0]);
 g.userData.linkage={section,s};
 return g;
}
for(let s of [-1,1]){
 const rods=addLink("coupling",s),driver=addLink("main",s),slideBlock=addLink("slide",s);
 valveLinks.push({s,rods,driver,slideBlock});
 machineBox(rods,0xae8d6a,0,0,s*1.001,4.082,.089,.064);
 machineBox(rods,0x573c2f,0,0,s*1.036,3.962,.037,.011);
 for(let x of [-2,-.7,.7,2]){
  machinePart(rods,turnedWheel,0x83512a,x,0,1.007*s,.094,.091,.094,pi/2);
  machinePart(rods,turnedWheel,0xbc9c72,x,0,1.041*s,.057,.033,.057,pi/2);
  if(x===-.7)machinePart(rods,turnedWheel,0x756248,x,0,1.105*s,.057,.152,.057,pi/2);
  else machineBox(rods,0x493829,x,0,1.059*s,.069,.011,.004,0,0,.342);
 }
 machineBox(driver,0xc7a783,.913,0,s*1.178,1.827,.092,.058);
 machineBox(driver,0x6c4e3b,.913,0,s*1.208,1.698,.035,.009);
 for(let x of [0,1.826]){
  machinePart(driver,turnedWheel,0x77563a,x,0,s*1.178,.089,.106,.089,pi/2);
  machinePart(driver,turnedWheel,0xcaa471,x,0,s*1.228,.064,.036,.064,pi/2);
  machinePart(driver,plateBolt,0x564534,x,0,s*1.252,.044,.033,.044,pi/2);
 }
 machineBox(slideBlock,0x755145,0,0,s*1.096,.231,.159,.126);
 for(let k of [-1,1])machineBox(slideBlock,0x8d806a,0,k*.082,s*1.098,.277,.023,.092);
 machinePart(slideBlock,turnedWheel,0x7c614f,0,0,1.124*s,.043,.135,.043,pi/2);
 machinePart(slideBlock,turnedWheel,0xc6a683,.81,0,1.098*s,.034,1.532,.034,0,0,pi/2);
 for(let h of [.701,.939])machineBox(cars[0],0x9a8864,1.153,h,1.098*s,.958,.046,.066);
 for(let x of [.716,1.549]){
  machineBox(cars[0],0x412b24,x,1.004,1.096*s,.075,.164,.075);
  machineBox(cars[0],0x57382e,x,1.139,1.064*s,.155,.161,.128);
  machinePart(cars[0],plateBolt,0xb88f59,x,1.137,1.138*s,.036,.037,.036,pi*.5);
 }
 machinePart(cars[0],turnedWheel,0x3d3330,2.677,.82,1.098*s,.215,.523,.215,0,0,pi/2);
 for(let x of [2.418,2.937])machinePart(cars[0],turnedWheel,0x97744d,x,.82,1.098*s,.228,.061,.228,0,0,pi/2);
 machinePart(cars[0],turnedWheel,0x6c553c,2.393,.82,1.098*s,.088,.122,.088,0,0,pi/2);
 machinePart(cars[0],turnedWheel,0x9a7f5d,2.341,.82,1.098*s,.063,.041,.063,0,0,pi/2);
 machineBox(cars[0],0x533c2b,2.671,1.086,1.075*s,.383,.346,.235);
 machineBox(cars[0],0x755231,2.687,1.181,1.034*s,.444,.133,.323);
}
// 有效曲柄销高度在两侧分别决定同一根驱动杆的转角和活塞位置。
function valvePose(angle){
 for(let {s,rods,driver,slideBlock} of valveLinks){
   let q=angle+(s<0?pi*.5:0),dx=.252*C(q),dy=.252*S(q);
   rods.position.set(dx,.82+dy,0);
   driver.position.set(-.7+dx,.82+dy,0);
   driver.rotation.z=-Math.asin(dy/1.826);
   slideBlock.position.set(-.7+dx+sqrt(1.826**2-dy**2),.82,0);
   rods.updateMatrix();driver.updateMatrix();slideBlock.updateMatrix();
 }
}
valvePose(0);
