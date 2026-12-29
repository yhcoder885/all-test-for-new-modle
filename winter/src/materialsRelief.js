// 两类接收面共享一张数据图。桌面、墙面和布顶按片元取样，曲面沿顶点插值。
// 普通住宅不占用店铺图块。陈设调整后未重新烘焙时，仅该店退回解析光照。
const reliefLayout=/* @SHOP_CHARTS@ */;
let parlorLight;
readyImages.push(new Promise((resolve,reject)=>{
 parlorLight=imgLoader.load("data:image/png;base64,/* @SHOP_MAP@ */",resolve,undefined,()=>reject(new Error("店内遮挡图无法解码")));
}));
parlorLight.flipY=false;parlorLight.generateMipmaps=false;
parlorLight.minFilter=parlorLight.magFilter=T.LinearFilter;
const parlorStrength={value:1};
function lightCharts(geo,shop){
 const p=geo.attributes.position;
 const a=new Float32Array(p.count*2);
 geo.setAttribute("exposure",new T.BufferAttribute(a,2));
 const q=reliefLayout.shops[shop];
 if(!q||q[1]!==p.count)return;
 const W=reliefLayout.width,H=reliefLayout.height;
 for(let j=0;j<p.count;j++){
  let i=j+q[0];
  a[2*j]=-((i%W)+.5)/W;
  a[2*j+1]=(Math.floor(i/W)+.5)/H;
 }
 for(let [base,count,kind,x,y,w,h] of q[2]){
  for(let j=0;j<count;j++){
   let u=j&1,v=j>>1;
   if(kind===1){
    u=.5+(p.getX(base+j)-p.getX(base))/1.026;
    v=.5+(p.getZ(base+j)-p.getZ(base))/1.026;
   }
   if(kind===2){u=(j%23)/22;v=reliefLayout.cloth[Math.floor(j/23)]}
   a[2*(base+j)]=(x+.5+u*(w-1))/W;
   a[2*(base+j)+1]=(y+.5+v*(h-1))/H;
  }
 }
}
