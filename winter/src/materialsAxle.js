// 静止于车架的轴箱、导框和板簧，与随轴旋转的轮、销轴分开。车身荷载经弹簧传到轴颈。
// 内置轴箱保留外侧的曲柄和连杆净空，前后轴中心跟随曲线向内偏移。
const wheelWeight=(()=>{
 const a=.651;
 const shape=new T.Shape();
 shape.absarc(0,0,.399,pi-a,pi+a,false);
 shape.absarc(0,0,.278,pi+a-.119,pi-a+.119,true);
 shape.closePath();
 const g=new T.ExtrudeGeometry(shape,{depth:.037,curveSegments:9,bevelSegments:1,bevelSize:.003,bevelThickness:.003});
 g.translate(0,0,-.0185);return g;
})();
function axleFrame(car,x,d,s){
 let z=d+s*.493;
 machineBox(car,0x413533,x,.824,z,.261,.247,.217);
 machinePart(car,turnedWheel,0x493b34,x,.82,z,.116,.244,.116,pi*.5);
 machineBox(car,0x57493b,x,.961,z,.128,.091,.117);
 for(let side of [-1,1]){
  machineBox(car,0x2f2b2a,x+.158*side,.948,z,.049,.479,.191);
  machineBox(car,0x4d453c,x+.397*side,1.123,z,.067,.171,.166);
 }
 machineBox(car,0x2b2624,x,.711,z,.368,.043,.181);
 for(let i=0;i<3;i++){
  let half=.412-i*.079;
  for(let side of [-1,1])machineBox(car,i%2?0x2d292a:0x54453c,x+.498*half*side,1.017+.023*i,z,half,.024,.131,0,0,.098*side);
 }
 machineBox(car,0x745a39,x,1.031,z,.085,.122,.166);
}
