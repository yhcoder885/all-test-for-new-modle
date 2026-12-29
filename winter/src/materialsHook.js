// 接头在两节车中心线的夹角平分线上相遇。内侧压缩行程略大，两端留出衬垫。
function drawGear(g,i){
 const half=.195*.5;
 for(let side of [-1,1])for(let end of [-1,1]){
  if(end>0&&i===0)continue;
  const z=side*.816;
  const x=(33+z)*Math.tan(half)-.019,d=x-2.937;
  machineBox(g,0x342a2b,2.927*end,1.311,z,.142,.327,.361);
  machinePart(g,turnedWheel,0x554034,end*(2.937+d*.5),1.315,z,.084,d,.084,0,0,pi*.5);
  machinePart(g,turnedWheel,0x674b35,end*(2.941+d*.31),1.315,z,.117,d*.64,.117,0,0,pi*.5);
  machinePart(g,turnedWheel,0x392d29,end*x,1.315,z,.176,.041,.176,0,half*end,pi*.5);
  for(let t of [-1,1])machinePart(g,turnedWheel,0x846740,end*2.999,1.398,z+t*.137,.019,.029,.019,0,0,pi/2);
 }
 if(!i)return;
 const center=33*Math.tan(half),left=2.854,len=(center-left)*2;
 machineBox(g,0x48322d,center,1.172,0,len+.139,.139,.162,0,half);
 for(let s of [-1,1]){
  let x=center+s*(center-left),z=-s*(center-left)*Math.tan(half);
  machineBox(g,0x392825,x,1.166,z,.286,.232,.305,0,half);
  machineDisc(g,0x816045,x,1.174,z,.052,.297,turnedWheel);
  machineDisc(g,0xb78a52,x,1.309,z,.083,.043,turnedWheel);
  for(let b of [-1,1]){
   machineBox(g,0x4c3428,x-.073*s,1.044,z+.095*b,.281,.042,.061,0,half,-s*.582);
  }
 }
 // 中间万向卸扣与软管回弯低于底梁，避让交叠的前后车壳。
 machinePart(g,slingRing,0x644a36,center,.947,0,.247,.086,.331,0,half,0);
 for(let s of [-1,1])machinePart(g,slingRing,0x523726,center+.262*s,1.016,-.026*s,.134,.081,.271,pi*.46,half,.473*s);
}
