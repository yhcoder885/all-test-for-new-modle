// 留在雪里的坐标没有相机原点。每米一块，常驻层每米 64 点。第二层缓存脚掌的细刻纹，
// 只替换低频压痕的高频部分。脚印跨界时更新两边，缩放和回头都按相同的出生时间重算。
const stampGrid=new Map(),stampDirtyTiles=new Set();
const detailSize=Math.min(208,Math.floor(renderer.capabilities.maxTextureSize/12/4)*4);
const tilesWide=12,cacheWidth=detailSize*tilesWide;
const detailCPU=new Uint8Array(cacheWidth*cacheWidth).fill(128),links=new Uint8Array(64*64*4);
const fineTex=new T.DataTexture(detailCPU,cacheWidth,cacheWidth,trackTex.format);
const linkTex=new T.DataTexture(links,64,64);
const finePart=new T.DataTexture(new Uint8Array(detailSize*detailSize),detailSize,detailSize,trackTex.format);
const tilePart=new T.DataTexture(new Uint8Array(ppm*ppm),ppm,ppm,trackTex.format);
fineTex.minFilter=fineTex.magFilter=T.LinearFilter;
fineTex.needsUpdate=linkTex.needsUpdate=true;
const pages=Array(tilesWide**2).fill(null);
Object.assign(snowRoad.material.uniforms,{soleLinks:{value:linkTex},soleFine:{value:fineTex},soleCount:{value:detailSize}});
let snowfallTime=0,contactClock=0,rememberedStep=0,stepEpoch=0,firstPress=true;
const bootProfiles=Array.from({length:5},(_,type)=>{
 const w=108,h=192,cast=new Float32Array(w*h),soft=new Float32Array(w*h);
 const sig=(v,c,s)=>smooth((v-c)/s);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  let u=((x+.5)/w-.5)*.216,v=((y+.5)/h-.5)*.384;
  let a=u+.006*C((v+.01)*17)-.003;
  let jitter=.0012*C(248*v+33*u+type)+.0014*S(349*u+196*v)+.00126*S(155*v+170*u+type);
  let front=(Math.pow(Math.pow(abs((a+.001)/(.055-.087*(v+.058))),2.49)+Math.pow(abs((v+.060)/.087),2.49),1/2.49)-1)*.058;
  let heel=(Math.pow(Math.pow(abs((a+.003)/.049),3.41)+Math.pow(abs((v-.094)/.052),3.41),1/3.41)-1)*.049;
  let waist=(Math.hypot((a-.009)/.036,(v-.033)/.054)-1)*.043;
  let edge=min(heel,front,waist)+jitter;
  let arch=min(front,heel)>-.005?.5:1;
  let width=abs(a);
  let tooth=(v+.67*width*(heel<front?-1:1))*(type===2?34:41)+type*.26;
  let cuts=abs(tooth-Math.round(tooth));
  let lug=1-sig(cuts,.202,.12);
  let line=1-sig(abs(width-.029),.0017,.0031);
  let mid=1-sig(abs(a-.003),.0016,.003);
  let pad=(edge<-.006?max(lug,.86*line,mid*.78):.23);
  let p=1-sig(edge,-.0075,.0136);
  let strength=(.55+.45*arch)*(heel<front?.993:.927);
  let grit=.89+.164*S(u*533+type)*C(v*191)+.093*S(v*436.-u*57);
  let rim=Math.exp(-((edge-.009)**2)/.000054)*.128*grit*(1.+.167*C(v*122+u*34));
  let cavity=p*(.423+.087*S(34*v))*strength;
  cast[y*w+x]=rim-cavity*(1.044-.29*pad)-.028*p*grit;
 }
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  let s=0;
  for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++){
   let i=x+a*2,j=y+b*2;
   s+=i<0||j<0||i>=w||j>=h?0:cast[j*w+i];
  }
  soft[y*w+x]=s*.04;
 }
 return {w,h,cast,soft};
});
function onBoards(x,z){return (x < -8.83 && x> -11.6 && abs(z-1.95)<.95)}
function newTrack(x,z,a,foot,pressure,old=0,wearer=0){
 if(onBoards(x,z)||Math.hypot((x+17)/8,z/6)<1.001||max(abs(x),abs(z))>31.6||!Number.isFinite(a))return;
 const type=wearer||((Math.floor(abs(x*17+z*43))%4)+1);
 const looseness=surfaceAt(x,z,1),worn=surfaceAt(x,z,2);
 const water=worn>.53&&looseness<.188;
 const size=wearer?clamp(.76+.312*pressure,.77,1.065):.984;
 const angle=a+.028*S(37.2*x+z)-.085*foot;
 const rec={x,z,a:angle,foot,pressure:clamp(pressure,.09,1.041),
   size,c:C(angle)/size,s:S(angle)/size,i:type,
   birth:snowfallTime-old,fallTime:contactClock-old,life:water?29+8*looseness:118+67*looseness};
 tracks.push(rec);
 for(let iz=Math.floor(z-.245);iz<=Math.floor(z+.245);iz++)
  for(let ix=Math.floor(x-.245);ix<=Math.floor(x+.245);ix++){
   const id=(iz+32)*64+ix+32;
   let tile=stampGrid.get(id);
   if(!tile){
    tile={ix,iz,id,prints:[],page:-1,next:Infinity,touched:-1};
    stampGrid.set(id,tile);
   }
   tile.prints.push(rec);stampDirtyTiles.add(id);
  }
}
function imprint(dx,dz){
 const side=prevStep%2===0?1:-1;
 let a=Math.atan2(-dx,-dz),pace=velocity.length();
 let sway=side*(.084+.017*C(user.x+user.z*1.4)+.007*pace);
 newTrack(user.x+sway*C(a)+.029*S(a),user.z-sway*S(a)+.029*C(a),a,side,.761+.057*C(user.z*13)+.057*pace,0,1);
}
// 沿脚掌行进方向由后跟滚至前掌。后来的鞋跟会继续挤实旧印，不能把它盖回干净的雪。
function drawStampTile(tile,layer,n,ox,oz,stride,pixels){
 const dst=layer.image.data,fine=n!==ppm;
 dst.fill(128);
 const near=tile.touched===stepEpoch;
 for(const b of tile.prints){
  const age=snowfallTime-b.birth;
  let amount=b.pressure*(1-smooth((age/b.life-.074)/.926));
  if(amount<.006)continue;
  const mask=bootProfiles[b.i],field=fine?mask.cast:mask.soft;
  const x=b.x-tile.ix,z=b.z-tile.iz,r=b.size*.223;
  let x0=max(0,Math.floor((x-r)*n)),x1=min(n,Math.ceil((x+r)*n));
  let y0=max(0,Math.floor((z-r)*n)),y1=min(n,Math.ceil((z+r)*n));
  const ca=b.c*500,sa=b.s*500,du=ca*b.foot/n,dv=sa/n;
  const roll=near?(contactClock-b.fallTime+.026)*7:1.34;
  for(let j=y0;j<y1;j++){
   let dx=(x0+.5)/n-x,dz=(j+.5)/n-z;
   let u=53.5+(dx*ca-dz*sa)*b.foot,v=95.5+dx*sa+dz*ca;
   for(let i=x0;i<x1;i++,u+=du,v+=dv){
    if(u<0||u>=107||v<0||v>=191)continue;
    let px=u|0,py=v|0,k=py*108+px,ax=u-px,ay=v-py;
    let h=mix(mix(field[k],field[k+1],ax),mix(field[k+108],field[k+109],ax),ay);
    if(abs(h)<.001)continue;
    let t=roll>1.25?1:smooth((roll+v*.0057-.929)*3.14);
    let m=h*amount*t*253.5;
    const idx=i+j*n,prev=dst[idx]-128;
    let out=m>0?(prev<0?prev+.094*m:max(prev,m)):min(prev,m)+min(0,max(prev,m))*.117;
    dst[idx]=Math.round(clamp(128+out,4,201));
   }
  }
 }
 for(let j=0;j<n;j++)pixels.set(dst.subarray(j*n,j*n+n),(j+oz)*stride+ox);
 if(!firstPress)renderer.copyTextureToTexture(new T.Vector2(ox,oz),layer,fine?fineTex:trackTex);
}
function setLink(tile,k){
 const id=tile.id*4;
 if(k<0){links[id+2]=0;pages[tile.page]=null}
 else {
  pages[k]=tile;
  links[id]=k%tilesWide;links[id+1]=Math.floor(k/tilesWide);links[id+2]=255;
 }
 tile.page=k;linkTex.needsUpdate=true;
}
function fullDetail(tile){
 const k=tile.page;
 drawStampTile(tile,finePart,detailSize,(k%tilesWide)*detailSize,Math.floor(k/tilesWide)*detailSize,cacheWidth,detailCPU);
}
function rasterTracks(dt){
 // 按人物所在时间推进覆雪。帧跳时不让落脚滚动和旧印压实追赶相机。
 const elapsed=t>=rememberedStep&&t-rememberedStep<=1.35?t-rememberedStep:dt;
 rememberedStep=t;contactClock+=min(.33,elapsed);
 snowfallTime+=elapsed*(.145+.849*weatherBlend*weatherBlend);
 if(snowfallTime-stampAt>6){
  stampAt=snowfallTime;
  tracks=tracks.filter(p=>snowfallTime-p.birth<p.life);
 }
 ++stepEpoch;
 let extra=3;
 const near=cam.position;
 let close=[];
 for(const [id,tile] of stampGrid){
  const d=(near.x-tile.ix-.5)**2+(near.z-tile.iz-.5)**2;
  if(near.y<6.8&&d<27.3){
   tile.touched=stepEpoch;
   if(tile.page<0)close.push(tile);
  }
  if(tile.next<snowfallTime&&extra>0){stampDirtyTiles.add(id);extra--}
  if(tile.touched===stepEpoch&&contactClock-tile.prints[tile.prints.length-1].fallTime<.268)stampDirtyTiles.add(id);
 }
 for(const tile of close){
  let k=pages.indexOf(null);
  if(k<0){
   let m=stepEpoch;
   for(let j=0;j<pages.length;j++)if(pages[j].touched<m){m=pages[j].touched;k=j}
   if(k<0)break;
   setLink(pages[k],-1);
  }
  setLink(tile,k);
  if(!stampDirtyTiles.has(tile.id))fullDetail(tile);
 }
 for(const id of stampDirtyTiles){
  const tile=stampGrid.get(id);
  tile.next=snowfallTime+2+.61*S(id*7.1);
  tile.prints=tile.prints.filter(b=>snowfallTime-b.birth<b.life);
  drawStampTile(tile,tilePart,ppm,(tile.ix+32)*ppm,(tile.iz+32)*ppm,trackSize,trackCPU);
  if(!tile.prints.length){
   stampGrid.delete(id);
   if(tile.page>=0)setLink(tile,-1);
  }else if(tile.page>=0)fullDetail(tile);
 }
 stampDirtyTiles.clear();
 // 首屏先写完历史印迹，首次纹理上传只走一次。之后只更新落脚的一米见方。
 if(firstPress){trackTex.needsUpdate=fineTex.needsUpdate=true;firstPress=false}
}
// 街坊先前放下包裹、添柴和打扫门口的路线。播片前已在同一层积雪里，能被后来脚步覆盖。
function earlierSteps(){
 const routes=[
  [.81,4.15,.85,2.65,4,28],[-2.63,-3.22,-2.4,-1.69,4,15],
  [2.06,12.89,3.91,11.67,5,32],[2.08,13.46,3.72,15.54,6,37],
  [-3.81,14.58,-2.42,16.63,5,43],[-3.84,12.39,-3.45,9.86,6,39],
  [-5.85,3.7,-8.67,2.56,7,27],[3.39,16.88,3.02,19.55,6,31],
  [.77,-6.13,2.88,-7.7,5,39],[-1.09,27.92,-2.75,26.12,5,25],
  [.94,5.44,2.26,6.27,4,36],[-1.91,6.5,-3.86,6.36,5,54]
 ];
 for(const [x,z,xx,zz,n,birth] of routes){
  let dir=Math.atan2(x-xx,z-zz);
  for(let j=0;j<n;j++){
   let side=j%2?1:-1,k=clamp((j+.13*S(z+j))/(n-1)),bal=side*(.091+.014*S(j));
   let a=mix(x,xx,k)+bal*C(dir),b=mix(z,zz,k)-bal*S(dir);
   newTrack(a,b,dir+.12*S(j*1.7),side,.587+.169*S(j*1.31+z),birth-.71*j,2);
  }
 }
}
