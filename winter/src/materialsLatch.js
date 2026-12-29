// 橱窗木竖梃上的偏心执手。底片宽 39 mm，舌头偏向右，窗扇打开时才能转过止动坎。
const espagnolette=(()=>{
 const position=[],normal=[],uv=[],idx=[],lo=[];
 const piece=(geo,tone,reduced)=>{
  const base=position.length/3;
  for(let i=0;i<geo.attributes.position.count;i++)uv.push(-11,tone);
  position.push(...geo.attributes.position.array);
  normal.push(...geo.attributes.normal.array);
  for(let i of geo.index.array)idx.push(i+base);
  if(reduced)for(let i of reduced.index.array)lo.push(i+base);
  else for(let i of geo.index.array)lo.push(i+base);
 };
 function turn(profile,n,x,y,z,value,angle=0){
  const geo=lathe(profile,n);
  if(angle)geo.rotateZ(angle);
  else geo.rotateX(pi/2);
  geo.translate(x,y,z);
  const cheap=[];
  const v=profile.length;
  for(let j=0;j<n;j+=2)for(let k=0;k<v-1;k++){
   const a=j*v+k,b=a+2*v;
   cheap.push(a,b,a+1,b+1,a+1,b);
  }
  piece(geo,value,{index:{array:cheap}});
 }
 // 基片的圆弧端头与折光线，侧面压入中央木梃 1mm。
 const outline=new T.Shape();
 outline.moveTo(-.0174,.051);
 outline.lineTo(-.0174,-.051);outline.lineTo(-.0137,-.055);outline.lineTo(-.0137,-.064);
 outline.absarc(0,-.064,.0137,pi,2*pi,false);
 outline.lineTo(.0137,-.055);outline.lineTo(.0174,-.051);outline.lineTo(.0174,.051);
 outline.lineTo(.0137,.055);outline.lineTo(.0137,.064);
 outline.absarc(0,.064,.0137,0,pi,false);
 outline.lineTo(-.0137,.055);outline.closePath();
 const blank=new T.ExtrudeGeometry(outline,{depth:.0034,bevelSize:.0018,bevelThickness:.0018,bevelSegments:1,curveSegments:4});
 blank.setIndex(Array.from({length:blank.attributes.position.count},(_,i)=>i));
 piece(blank,.284);
 // 两枚一字槽圆头螺钉。半圆顶面分别挤出，槽底单独沉入。
 for(let s of [-1,1]){
  let y=.061*s;
  turn([[.0062,0],[.007,.001],[.0061,.002],[.005,.0023],[.004,.0011],[0,.0012]],14,0,y,.004,.117);
  turn([[.004,.001],[.0049,.002],[.0047,.0024],[0,.0023]],14,0,y,.004,.019);
  for(let k of [-1,1]){
   const limb=new T.Shape(),gap=.00058;
   limb.moveTo(-.00421,gap);
   limb.absarc(0,0,.0043,.14,pi-.14,false);limb.closePath();
   const cap=new T.ExtrudeGeometry(limb,{depth:.0011,bevelSize:.00016,bevelThickness:.00036,bevelSegments:1,curveSegments:4});
   cap.setIndex(Array.from({length:cap.attributes.position.count},(_,i)=>i));
   cap.rotateZ(s===1?.471+(k<0?pi:0):-.163+(k<0?pi:0));cap.translate(0,y,.00635);
   piece(cap,.612);
  }
 }
 // 轴套衔接压环和深色的隔垫；长柄在离窗 50mm 的位置逐级收口。
 turn([[.009,.005],[.017,.005],[.0187,.0064],[.0189,.009],[.0176,.0112],[.0152,.0113],[.0149,.0133],[.0111,.0141],[.009,.018],[.009,.032]],20,0,0,0,.452);
 turn([[.009,.014],[.0103,.017],[.0102,.022],[.008,.023]],20,0,0,0,.104);
 turn([[.008,.0215],[.009,.024],[.009,.031],[.0117,.0325],[.0125,.035],[.011,.036],[.009,.038],[.0127,.042],[.0134,.048],[.0122,.054],[.009,.058],[.005,.06],[0,.06]],22,0,0,0,.81);
 turn([[.006,.006],[.008,.014],[.0079,.0165],[.006,.018],[.0061,.023],[.007,.029],[.009,.042],[.011,.055],[.0101,.059],[.0083,.062],[.0041,.064],[0,.064]],18,0,0,.047,.984,-pi*.5-.437);
 turn([[.008,.0124],[.0091,.0136],[.0091,.0153],[.008,.0167]],16,0,0,.047,.282,-pi*.5-.437);
 const g=new T.BufferGeometry();
 for(let [key,a,n] of [['position',position,3],['normal',normal,3],['uv',uv,2]])
  g.setAttribute(key,new T.Float32BufferAttribute(a,n));
 g.setIndex(idx);
 g.userData.distanceIndex=lo;g.userData.distanceError=.0015;g.userData.tiny=true;
 return g;
})();
