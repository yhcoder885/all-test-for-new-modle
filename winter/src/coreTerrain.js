// 地表烘焙接收器、可行走高度与材质使用同一份数据。地图沿世界 x、z 正方向增长，不随相机滚动。
// 所有数据贴图以线性通道采样。CPU 只在首次解码时读取一次结构贴图，供足底和音效查询。
let obstacles=[],chimneys=[],lamps=[];
// 替换了原本随机铺色的 2048² 画布。恢复同一段随机序列的结束值，避免街道和地名换位。
seed=2491560855;
function shade(){}
const pavements={};
let terrainPixels=null,terrainSize=0;
function loadSurface(name,url,wrapped=false){
 let texture;
 readyImages.push(new Promise((done,err)=>{
   texture=imgLoader.load(url,t=>{
    if(name==='field'){
     const cv=document.createElement('canvas'),w=t.image.width;
     terrainSize=cv.width=cv.height=w;
     const c=cv.getContext('2d',{willReadFrequently:true});
     c.drawImage(t.image,0,0);terrainPixels=c.getImageData(0,0,w,w).data;
    }
    done(t);
   },undefined,()=>err(new Error('无法解码地表 '+name)));
 }));
 texture.flipY=wrapped;
 if(wrapped)texture.wrapS=texture.wrapT=T.RepeatWrapping;
 texture.anisotropy=onCPU?1:wrapped?6:2;
 if(name==='irradiance'){
  texture.generateMipmaps=false;texture.minFilter=texture.magFilter=T.LinearFilter;
 }
 pavements[name]={value:texture};
}
/* @SURFACES@ */
function surfaceAt(x,z,k){
 if(!terrainPixels||Math.max(Math.abs(x),Math.abs(z))>=31.93)return k===1?.82:k===0?.375:0;
 const w=terrainSize,ux=clamp((x/64+.5)*w-.5,0,w-1.001),uz=clamp((z/64+.5)*w-.5,0,w-1.001);
 let i=Math.floor(ux),j=Math.floor(uz),p=ux-i,q=uz-j,a=(j*w+i)*4+k,b=a+4*w,v=terrainPixels;
 return mix(mix(v[a],v[a+4],p),mix(v[b],v[b+4],p),q)/255;
}
function terrainHeight(x,z){
 const d=Math.hypot((x+17)/8,z/6);
 if(d<.82)return .035;
 let h=surfaceAt(x,z,0)*.2-.075;
 return max(clamp(h,-.027,.098),d<1?.035:-.16,d<1.25?bankAt(x,z):-.17);
}
