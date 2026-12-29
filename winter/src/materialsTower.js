// 塔身用四道厚砖墙围合。前拱门、层窗和钟盘在墙皮与内墙上都留有实际洞口。
let towerRoofSkin;
const archPalette=[0x887664,0xbda588,0xa18c76,0x957f65,0xa38b70];
const littleArch=wedgeBlock(9,.339,.491,.193,.006);
const archFillet=new T.TorusGeometry(.317,.024,7,18,pi);
const bezelStock=new T.TorusGeometry(1.953,.089,8,60);
const stoneWedge=wedgeBlock(23,1.958,2.132,.121,.006);
const towerGlass=canvas(288,576,c=>{
 c.fillStyle="#33261e";c.fillRect(0,0,288,576);
 for(let row=0;row<18;row++)for(let j=-1;j<5;j++){
  let x=j*72+(row%2)*36,y=row*36;
  let k=.72+.12*C(4*row+j*6.08)+.13*S(row*1.59+j*3.73);
  c.beginPath();c.moveTo(x-34,y);c.lineTo(x,y+34);c.lineTo(x+34,y);c.lineTo(x,y-34);c.closePath();
  c.fillStyle="rgb("+[251*k,189*k,108*k].map(Math.round).join(",")+")";c.fill();
 }
 let l=c.createRadialGradient(114,291,41,119,298,314);
 l.addColorStop(.01,"rgba(255,215,115,.53)");l.addColorStop(.451,"rgba(221,126,34,.321)");
 l.addColorStop(1,"rgba(72,24,14,.67)");c.fillStyle=l;c.fillRect(0,0,288,576);
 for(let j=0;j<1580;j++){
  c.fillStyle=j%3?"rgba(181,157,99,.099)":"rgba(33,16,9,.07)";
  c.fillRect(144+142*S(j*9.3),288+286*S(j*4.157),1.9,4.7);
 }
});
const diamondGlass=new T.MeshLambertMaterial({map:towerGlass,emissiveMap:towerGlass,emissive:0xffcf85,emissiveIntensity:.391});
const spandrelGlass=new T.MeshLambertMaterial({map:towerGlass,emissiveMap:towerGlass,color:0x60504a,emissive:0xd87936,emissiveIntensity:.042});
const levels=[[1.216,2.942],[5.171,6.174]];
const leadedPanels=levels.map(([lo,spring])=>{
 let p=new T.Shape(),r=.314,h=spring-lo;
 p.moveTo(-r,0);p.lineTo(r,0);p.lineTo(r,h);
 p.absarc(0,h,r,0,pi,false);p.lineTo(-r,0);p.closePath();
 let g=new T.ShapeGeometry(p,10),a=g.attributes;
 for(let j=0;j<a.uv.count;j++)a.uv.setXY(j,a.position.getX(j)/(.628)+.5,a.position.getY(j)/(h+r));
 return g;
});
function clerestory(g,i,x,level,on){
 let [lo,spring]=levels[level],h=spring-lo;
 let sill=lo-.073;
 ashlar(g,0x9d8770,x,sill,2.489,1.019,.151,.443);
 ashlar(g,0x826d54,x,sill-.104,2.539,.939,.069,.231);
 for(let k of [-1,1]){
  let n=level?4:6;
  for(let j=0;j<n;j++)ashlar(g,j%2===0?0x9f8b73:0x857462,x+.409*k,lo+(j+.5)*h/n,2.49,.153,h/n-.011,.317);
  ashlar(g,0xae987a,x+.415*k,spring-.018,2.499,.193,.104,.366);
  beam(g,0x33201b,x+k*.309,lo+h*.5,2.373,.053,h+.045,.145);
 }
 arcCourse(g,x,spring,2.423,littleArch,9,archPalette,null,x+i*6.42);
 part(g,archFillet,0x3e2e24,x,spring,2.411,1,1,1,0,0,0,castMetal);
 part(g,leadedPanels[level],0xffffff,x,lo,2.349,1,1,1,0,0,0,on?diamondGlass:spandrelGlass);
 for(let y of [lo+.013,lo+h*.57,spring])plate(g,0x412e1f,x,y,2.396,.629,.041,.064);
 plate(g,0x50321d,x,lo+h*.5+.166,2.387,.028,h+.279,.056);
 capSnow(g,x+.061*S(i+x),lo-.011,2.568,.792,.206,.063,x+level);
}
function towerWall(g,i){
 let p=new T.Shape(),w=i%2===1?2.134:2.502;
 p.moveTo(-w,-.119);p.lineTo(-w,11.827);p.lineTo(w,11.827);p.lineTo(w,-.119);
 if(i===0){
  p.lineTo(1.297,-.119);p.lineTo(1.297,2.788);
  p.absarc(0,2.788,1.297,0,pi,false);p.lineTo(-1.297,-.119);
 }
 p.lineTo(-w,-.119);p.closePath();
 const hole=new T.Path();hole.absarc(0,9.7,1.761,0,tau,false);hole.closePath();p.holes.push(hole);
 const lower=i===0?[]:i===2?[-1.02,0,1.02]:[-.831,.831];
 const upper=i===0||i===2?[-1.018,0,1.018]:[-.837,.837];
 for(let l=0;l<=1;l++){
  let [lo,spring]=levels[l],r=.318;
  for(let x of l?upper:lower){
   let path=new T.Path();
   path.moveTo(x-r,lo);path.lineTo(x+r,lo);path.lineTo(x+r,spring);
   path.absarc(x,spring,r,0,pi,false);path.lineTo(x-r,lo);path.closePath();
   p.holes.push(path);
   let on=l?i!==2&&!(i===3&&x<0):i===1||x<0;
   clerestory(g,i,x,l,on);
  }
 }
 if(i!==2){
  let h=V(0,5.817,2.29).applyAxisAngle(V(0,1,0),i*pi*.5).add(church.position);
  wick(h.x,h.y,h.z,1.812);
 }
 const geo=new T.ExtrudeGeometry(p,{bevelEnabled:false,depth:.369,curveSegments:21});
 part(g,geo,0x9a6354,0,0,2.131,1,1,1,0,0,0,gableBrick);
 for(let k of [-1,1]){
  // 转角交替出长短料，两面在一侧留收口。
  for(let j=0;j<30;j++){
   let h=.389,y=h*(j+.5);
   let end=(i%2?2.49:2.587);
   let w=(j%2===0)===(i%2===0)?.411:.589;
   let c=[0x947e65,0x9c856b,0x8a7461,0x987e65][(i+3*j)%4];
   if(j<=1||j===11||j===18)continue;
   ashlar(g,c,k*(end-w*.5),y,2.508,w-.003,.379,.158);
  }
  for(let [y,h,c] of [[.312,.703,0x857262],[.725,.137,0xab9577],[4.534,.344,0xa98d71],[7.209,.338,0xa88d70],[11.756,.172,0xa68868]]){
   ashlar(g,c,k*2.293,y,2.471,.591,h,.251);
  }
  let lo=i===0?1.311:0;
  let size=(2.121-lo)/(lo===0?3:1);
  for(let j=0;j<(lo===0?3:1);j++)for(let b=0;b<2;b++){
   let x=lo+size*(j+.5);
   ashlar(g,b===0?0x695747:0x8f7965,k*x,.163+.316*b,2.485,size-.008,.311,.281);
  }
  let u=(2.163+lo)*.5;
  ashlar(g,0x9e876d,k*u,.689,2.515,2.187-lo,.126,.311);
  if(i>0)capSnow(g,k*u,.757,2.593,1.907,.127,.051,i+k*9.42);
  // 上、下两层的砖墩压住下方托石，铜皮压条在墙体的滴水线之外。
  for(let y of [4.62,7.167,11.73]){
   let u=k*2.056;
   ashlar(g,0x715c4b,u,y-.185,2.558,.244,.309,.167);
   ashlar(g,0x947658,u,y-.073,2.577,.311,.161,.267);
   if(y>4.7)for(let j=0;j<2;j++)ashlar(g,0x765f4e,k*(.483+j*.825),y-.106,2.571,.179,.19,.209);
  }
  for(let y of [8.118,11.209]){
   let h=y<9?-1:1;
   ashlar(g,0x796651,k*1.717,y,2.537,.163,.704,.117,0,0,h*k*.779);
   plate(g,0x845839,k*1.717,y,2.611,.091,.644,.098,0,0,h*k*.779);
   for(let d of [-1,1])stud(g,k*(1.716+.15*d),y-.148*h*d,2.666,.024,0xb68d59);
  }
 }
 for(let [y,h,d,c] of [[4.673,.143,.314,0x91785b],[4.789,.092,.424,0xb09272],[7.25,.216,.414,0x785d49],[7.413,.137,.564,0xa88c71],[11.832,.182,.378,0x94785f],[11.995,.166,.552,0xa48b6f]]){
  let len=i%2===0?5.073+d:5.074-d;
  ashlar(g,c,0,y,2.537,len,h,d);
  if(d>.42){
   plate(g,0x654224,0,y+.5*h+.007,2.674,len,.031,d-.134,.079);
   capSnow(g,.124*C(y+i),y+h*.5+.013,2.699,4.761,d-.281,.109,y+i);
  }
 }
 arcCourse(g,0,9.7,2.492,stoneWedge,23,archPalette,null,i*3.187);
 for(let j=0;j<23;j++){
  let a=pi*((j+.5)/23+.5);
  part(g,stoneWedge,archPalette[(j+3*i)%5],0,9.7,2.492,1,1,1,0,0,-a,roughStone);
 }
 part(g,bezelStock,0x714f30,0,9.7,2.556,1,1,1,0,0,0,castMetal);
 pinHands(g);
}
// 钟房上下楼面留出实际深度，钟架的转轴投在两道横梁之间。
beam(church,0x513424,0,4.619,0,4.291,.176,4.291);
beam(church,0x422a1e,0,7.343,0,4.321,.24,4.321);
beam(church,0x553629,0,11.92,0,5.213,.321,5.214);
beam(church,0x533722,0,14.764,0,5.093,.227,5.092);
for(let k of [-1,1]){
 part(church,clockAxle,0x4d3124,0,14.193,k*1.246,.118,.281,.118,pi*.5,0,0,castMetal);
 plate(church,0x78573a,0,14.275,k*1.246,.413,.227,.302);
 for(let u of [-1,1])stud(church,u*.14,14.239,k*1.413,.027,0x865f3e);
}
