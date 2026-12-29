// 每家店的印刷商标、面包价目和咖啡罐标贴与室内版画共用图册。
function shopArt(c){
 const card=(i,color)=>{
  c.save();c.translate(256*(i%4),512+256*Math.floor(i/4));
  c.fillStyle=color;c.fillRect(0,0,256,256);
  c.textAlign="center";c.textBaseline="middle";
 };
 function ellipse(x,y,a,b,phi,color){
  c.fillStyle=color;c.beginPath();c.ellipse(x,y,a,b,phi,0,tau);c.fill();
 }
 function stroke(pts,color,w){
  c.strokeStyle=color;c.lineWidth=w;c.beginPath();
  for(let [x,y] of pts)c.lineTo(x,y);
  c.stroke();
 }
 function title(text,y,font,color,wide=224){
  c.font=font+' Georgia,serif';c.fillStyle=color;c.fillText(text,128,y,wide);
 }
 const ink="#533426",warm="#d4aa59",pale="#f2e2b6",red="#ab3f39",green="#417155";
 for(let [i,shade,title1,sub] of [
  [0,"#673526","The Granary","S T O N E   M I L L E D"],
  [1,"#173c31","Noël","W A X   &   W I C K"],
  [2,"#163c42","Express","W O O D E N   T O Y S"],
  [3,"#212f43","North Mail","L E T T E R S   &   P O S T"],
  [4,"#394733","Flora","W I N T E R   G A R D E N"]
 ]){
  card(i,shade);
  c.strokeStyle=warm;c.lineWidth=3;c.strokeRect(10,10,236,236);
  c.lineWidth=1;c.strokeRect(16,16,224,224);
  title(title1,48,'italic bold 35px',pale,193);
  title(sub,214,'bold 14px',warm,196);
  stroke([[43,189],[213,189]],warm,1.8);
  if(i===0){
   for(let j=-1;j<2;j++){
    c.save();c.translate(128+j*3,181);c.rotate(.465*j);
    stroke([[0,0],[0,-87]],warm,3);
    for(let k=0;k<6;k++)for(let s of [-1,1])ellipse(s*7,-34-k*10,4,9,.71*s,k%2?warm:pale);
    ellipse(0,-96,4,12,0,pale);c.restore();
   }
  }else if(i===1){
   for(let s of [-1,1]){
    c.save();c.translate(128+s*36,141);c.rotate(-.39*s);
    c.fillStyle=warm;c.beginPath();c.moveTo(-33,17);c.quadraticCurveTo(-22,6,-22,-21);c.arc(0,-21,22,pi,0);c.quadraticCurveTo(22,6,33,17);c.fill();
    ellipse(0,17,31,6,0,ink);ellipse(0,20,9,9,0,pale);
    c.restore();ellipse(128+s*15,79,19,8,s*.488,red);
   }
  }else if(i===2){
   c.fillStyle=red;c.fillRect(53,116,98,38);c.fillRect(56,150,144,12);
   c.fillStyle=warm;c.fillRect(60,97,17,28);c.fillRect(54,91,29,9);c.fillRect(134,91,54,63);
   c.fillStyle=ink;c.fillRect(141,99,24,29);
   c.fillStyle=pale;c.fillRect(128,85,65,8);
   for(let j=0;j<3;j++){
    ellipse(78+j*45,162,21,21,0,ink);ellipse(78+j*45,162,15,15,0,warm);ellipse(78+j*45,162,9,9,0,red);
   }
   stroke([[78,163],[168,163]],pale,5);
  }else if(i===3){
   c.fillStyle=pale;c.fillRect(49,83,158,93);
   stroke([[49,176],[128,112],[207,176]],warm,3);
   stroke([[49,83],[128,144],[207,83]],ink,5);
   ellipse(128,142,16,16,0,red);
   title('N',143,'bold 16px',pale);
  }else{
   for(let j=0;j<8;j++){
    let a=j*tau/8;ellipse(128+35*S(a),128+35*C(a),13,27,-a,j%2?green:'#68885a');
   }
   for(let j=0;j<10;j++){
    let a=j*tau/10;ellipse(128+18*S(a),128+18*C(a),10,24,-a+.17,j%2?red:'#ce5942');
   }
   ellipse(128,128,12,12,0,warm);
  }
  c.restore();
 }
 for(let i=0;i<3;i++){
  card(i+5,pale);
  for(let j of [0,1]){
   c.save();c.translate(0,j*128);
   c.strokeStyle=ink;c.lineWidth=2;c.strokeRect(7,7,242,114);
   let text=[['Brioche','Rye loaf'],['Pain au lait','Walnut'],['Café','Cacao']][i][j];
   title(text,i===2?55:47,'italic bold 42px',ink,208);
   title(i===2?'E V E R G R E E N':(['4','3','2','5'][i*2+j]+'   ·   each'),94,i===2?'bold 16px':'29px',i===2?green:red);
   c.restore();
  }
  c.restore();
 }
}
