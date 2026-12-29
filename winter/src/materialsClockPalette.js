// 表盘使用一套固定的琥珀色釉和墨色。保留原字形与 1536 方形分辨率，在线性光下
// 把暖色投影到两个通道。二者都允许硬件预滤，字边和描线仍可用各向异性采样。
// 系数由本表盘原绘图的颜色拟合而来，只用于这一张表。浏览器字体变化时会复核误差。
const dialInk=[
 [1.342098,.378637,.260543],[-.256122,.581385,.579633],
 [.006558,-.000626,.011308],[-.048246,-.008664,-.076829],
 [-.006022,.009692,-.003491],[-.048773,.320330,-.927401],
 [-.114930,.085069,-.279497],[.161319,-.566196,1.731190],
 [.148950,-.355506,1.020318],[-.183749,.525562,-1.568778]
];
function clockTransfer(){
 const terms=["x","y","1.","sqrt(x)","sqrt(y)","x*y","x*x","y*y","x*x*y","x*y*y"];
 const ink=terms.map((v,i)=>"vec3("+dialInk[i].join(",")+")*"+v).join("+");
 return "{vec2 ink=texture2D(map,vMapUv).rg; float x=ink.x,y=ink.y;diffuseColor.rgb*=clamp("+ink+",0.,1.);}";
}
// 这块画布专供一次读回。强制 CPU 像素路径以免 1536² readback 等待整条 GL 队列。
function dialCanvas(w,h,paint){
 const c=document.createElement("canvas");
 c.width=w;c.height=h;
 paint(c.getContext("2d",{willReadFrequently:true}),w,h);
 const out=new T.CanvasTexture(c);out.colorSpace=T.SRGBColorSpace;
 return out;
}
function clockChannels(original){
 if(!renderer.capabilities.isWebGL2||!T.RGFormat)return original;
 let el=original.image,w=el.width,h=el.height,src;
 try{src=el.getContext("2d").getImageData(0,0,w,h).data}
 catch{return original}
 if(!src||src[3]!==255)return original;
 const lut=new Float32Array(256);
 for(let i=0;i<256;i++){
   let x=i/255;
   lut[i]=x<.04045?255*x/12.92:255*((x+.055)/1.055)**2.4;
 }
 const out=new Uint8ClampedArray(2*w*h);
 for(let j=0;j<h;j++){
   let k=(h-1-j)*w*2;
   for(let i=j*w*4,end=i+w*4;i<end;i+=4){
    let r=lut[src[i]],g=lut[src[i+1]],b=lut[src[i+2]];
    const u=.71*r+.29*g;
    out[k++]=u/.99229914;
    out[k++]=(.7*g+.3*b-.29*u)/.6150182;
   }
 }
 // Canvas 读取受限、色域或设计改动超出拟合范围，原始全色纹理自动接管。
 let error=0,checks=0;
 for(let j=2;j<h;j+=27)for(let i=1;i<w;i+=29){
   let d=(j*w+i)*4,k=((h-1-j)*w+i)*2;
   let x=out[k]/255,y=out[k+1]/255;
   let p=[x,y,1,Math.sqrt(x),Math.sqrt(y),x*y,x*x,y*y,x*x*y,x*y*y];
   if(src[d+3]!==255)return original;
   for(let c=0;c<3;c++){
    let value=0;
    for(let a=0;a<10;a++)value+=p[a]*dialInk[a][c];
    let delta=clamp(value)-lut[src[d+c]]/255;
    if(abs(delta)>.072)return original;
    error+=delta*delta;checks++;
   }
 }
 if(error>checks*.000084)return original;
 const compact=new T.DataTexture(new Uint8Array(out.buffer),w,h,T.RGFormat,T.UnsignedByteType);
 compact.generateMipmaps=true;
 compact.minFilter=T.LinearMipMapLinearFilter;
 compact.magFilter=T.LinearFilter;
 compact.needsUpdate=true;
 return compact;
}
