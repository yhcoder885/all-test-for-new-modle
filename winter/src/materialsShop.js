// 门楣和灯罩用原有系统字体，校准字距以适应不同设备的降级字体。
// 所有招牌以原比例绘制，近观时仍有漆色、压印暗边和两道描金细线。
const housePaint={
 "CAFÉ":[0x20453d,0x812432,0xddd0a6,"C O F F E E   &   C O C O A"],
 "POST":[0x263d54,0x253c4c,0xb68d66,"P A R C E L S   &   L E T T E R S"],
 "NOËL":[0x7c2630,0x2f523c,0xe1c48d,"G I F T S   &   C A N D L E S"],
 "TOYS":[0x265355,0x346166,0xd79743,"H A N D M A D E   T O Y S"],
 "BAKERY":[0x6b3025,0x97501f,0xe2c589,"B R E A D   &   P A S T R Y"],
 "FLORA":[0x35503b,0x6f535c,0xd8bca9,"F L O W E R S   &   H O L L Y"],
 "CHOCOLAT":[0x482221,0x54322b,0xb99563,""]
};
function lettering(txt,ratio=5) {
 const cols=housePaint[txt]||[0x163331,0,0,""];
 let W=Math.min(1536,Math.round(ratio*264)),H=Math.round(W/ratio);
 let map=canvas(W,H,(c,w,h)=>{
  let rgb=new T.Color(cols[0]);
  const shade=v=>"#"+rgb.clone().multiplyScalar(v).getHexString();
  let palette=c.createLinearGradient(0,0,0,h);
  palette.addColorStop(0,shade(.23));palette.addColorStop(.37,shade(.8));palette.addColorStop(1,shade(.46));
  c.fillStyle=palette;c.fillRect(0,0,w,h);
  for(let k=0;k<250;k++){
   c.fillStyle=k%3?"rgba(75,35,12,.047)":"rgba(243,189,112,.052)";
   c.fillRect(w*(.63*S(13*k)+.293),h*(.48*S(17*k)+.5),w*(.22+.15*C(k*3)),1.2);
  }
  c.strokeStyle="#c79554";
  for(let i=0;i<2;i++){
   let v=h*(i?.077:.04);
   c.lineWidth=h*(i?.005:.014);
   c.strokeRect(v,v,w-2*v,h-2*v);
  }
  let label=txt,sub=cols[3];
  let y=h*(sub?.622:.73),fontSz=h*(sub?.53:.599);
  c.textBaseline="alphabetic";
  c.textAlign="left";
  c.font='600 '+fontSz+'px Georgia, "Times New Roman", serif';
  let sizes=[...label].map(l=>c.measureText(l).width),spacing=.215*fontSz,total=sizes.reduce((x,y)=>x+y)+spacing*(label.length-1);
  if(total>w*.842){
   const factor=w*.842/total;fontSz*=factor;spacing*=factor;
   c.font='600 '+fontSz+'px Georgia, "Times New Roman", serif';
   sizes=[...label].map(l=>c.measureText(l).width);
   total=sizes.reduce((x,y)=>x+y)+spacing*(label.length-1);
   if(!sub)y=h*.5+.348*fontSz;
  }
  let gold=c.createLinearGradient(0,.17*h,0,y);
  gold.addColorStop(0,"#d59c55");gold.addColorStop(.46,"#ffeaa9");gold.addColorStop(.72,"#f4d18f");gold.addColorStop(1,"#d7a35d");
  for(let step=0;step<3;step++){
   c.fillStyle=step===0?"#110f12":step===1?"#ffe6a5":gold;
   let x=w*.5-total*.5;
   for(let i=0;i<label.length;i++){
    c.fillText(label[i],x+(step===0?3:0),y+[4,-1.5,0][step]);x+=sizes[i]+spacing;
   }
  }
  if(sub){
   c.fillStyle="#eabe7b";c.textAlign="center";c.font='500 '+(.124*h)+'px Georgia, "Times New Roman", serif';
   c.fillText(sub,w*.5,h*.836,w*.73);
  }
  const inset=(w-total)/2;
  if(inset>.49*h){
   for(let s of [-1,1]){
    c.save(); c.translate((w*.5)*(1-s)+s*inset*.522,h*.47);c.scale(s,1);
    c.fillStyle="#edbe78";c.strokeStyle="#d9a566";c.lineWidth=h*.009;
    c.beginPath();c.moveTo(-inset*.32,0);c.lineTo(inset*.317,0);c.stroke();
    for(let k=0;k<8;k++){
     c.rotate(pi*.25);c.beginPath();c.moveTo(.013*h,0);c.lineTo(.088*h,.017*h);c.lineTo(h*(k%2?.133:.084),0);c.lineTo(.089*h,-.017*h);c.closePath();c.fill();
    }
    for(let j of [-1,1]){
     c.beginPath();c.moveTo(inset*.275,0);c.bezierCurveTo(inset*.14,.055*h*j,inset*.12,.137*h*j,inset*.19,.11*h*j);
     c.bezierCurveTo(inset*.22,.077*h*j,inset*.17,.052*h*j,inset*.152,.09*h*j);c.stroke();
    }
    c.restore();
   }
  }
 });
 map.anisotropy=4;
 return map;
}
function label(g, txt, x, y, z, w, h) {
 let map=lettering(txt,w/h);
 let m=new T.MeshLambertMaterial({map,color:0xfff1d4,emissive:0xffdfa5,emissiveIntensity:.33,emissiveMap:map});
 return mesh(g,new T.PlaneGeometry(w,h),m,x,y,z);
}
function plate(g,color,x,y,z,w,h,d,rx=0,ry=0,rz=0){
 beam(g,color,x,y,z,w,h,d,rx,ry,rz,brassPlate);
}
// 帆布经纬、缝边、暗面折返。条纹在前沿连续，雪负荷引起的轻微下垂留在模型中。
const stripedCotton=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
stripedCotton.onBeforeCompile=sh=>{
 sh.uniforms.fibre=texset.snow_02_diff;
 sh.vertexShader="varying vec2 sew;\n"+sh.vertexShader.replace("#include <begin_vertex>","#include <begin_vertex>\nsew=uv;");
 sh.fragmentShader="varying vec2 sew;uniform sampler2D fibre;\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
  float threads=texture2D(fibre,sew*vec2(1.76,3.9)).g-.65;
  float stain=texture2D(fibre,sew*vec2(.147,.49)).g-.65;
  float width=fwidth(sew.x);
  float hem=abs(fract(sew.x+.5)-.5);
  float seam=1.-smoothstep(.001,.013+width,hem);
  float braid=1.-smoothstep(.004,.012+width,abs(hem-.09));
  vec3 dye=diffuseColor.rgb;
  vec3 glimmer=vec3(.62,.395,.163)*braid*max(.0,1.-width*18.);
  float lip=smoothstep(1.14,1.41,sew.y);
  float damp=1.-lip*(.33+2.3*stain);
  vec3 face=outgoingLight*vec3(.63,.71,.898)+dye*vec3(.75,.33,.143)*smoothstep(.65,1.39,sew.y);
  face=mix(face,glimmer,.53*braid*max(.0,1.-width*18.));
  outgoingLight=face*(.92+1.23*threads+1.49*stain)*damp*(1.-.37*seam*max(.0,1.-width*11.));
  #include <opaque_fragment>`);
};
function shopFront(g,w,f,name,X,Z){
 const [paint,fabric,canvasColor]=housePaint[name];
 const piv=.5*w-.252,bar=1.133;
 const sz=3.334;
 beam(g,0x2e1d17,0,3.187,f+.115,sz+.116,.536,.186);
 for(let j of [-1,1]){
  beam(g,0x4d311d,j*1.37,3.174,f+.061,.139,.569,.137);
  beam(g,0x49301f,0,3.187+.256*j,f+.207,sz+.148,.047,.063);
  beam(g,paint,0,3.187+.232*j,f+.234,sz+.046,.034,.051);
  plate(g,0xb18042,0,3.187+.232*j,f+.263,sz+.052,.009,.014);
  beam(g,paint,(sz*.5+.026)*j,3.187,f+.224,.074,.482,.061);
  for(let a of [-1,1])stud(g,(sz*.5+.026)*j,3.187+.193*a,f+.254,.01);
 }
 label(g,name,0,3.187,f+.211,sz,.446);
 // 双侧钢撑和三道受力线，饰布不穿过连接板。
 for(let side of [-1,1]){
  let x=side*piv;
  plate(g,0x37261e,x,2.573,f+.039,.101,.568,.079);
  for(let y of [2.331,2.793])stud(g,x,y,f+.081,.016);
  plate(g,0x292022,x,2.399,f+.582,.032,.045,1.115,-.121);
  plate(g,0x372a21,x,2.659,f+.58,.041,.05,1.173,.331);
  plate(g,0x473325,x,2.47,f+1.132,.053,.098,.089);
  part(g,cyl,0xafa06d,x,2.477,f+1.135,.023,.076,.023,0,0,pi/2,castMetal);
 }
 for(let [y,z] of [[2.488,1.138],[2.865,.03]])part(g,cyl,0x3c2926,0,y,f+z,.031,w,.031,0,0,pi/2,castMetal);
 const p=[],uv=[],cols=[],idx=[];
 const Vt=(x,y,z,u,v,c,ao)=>{
  p.push(x,y,z);uv.push(u,v);
  cols.push(c.r*ao,c.g*ao,c.b*ao);
 };
 const K=name==="POST"?13:name==="NOËL"?15:17, gap=(w-.047)/K, n=8;
 for(let k=0;k<K;k++){
  const c=new T.Color(k%2?fabric:canvasColor);
  let start=p.length/3, ny=14;
  for(let i=0;i<=n;i++){
   let s=i/n,x=(k+s-K*.5)*gap;
   let sag=.029*(1.-(x/(w*.5))**2)+.007*C(18*x);
   let drop=.138+.068*S(pi*s)+.007*C(6.8*x);
   for(let j=0;j<ny;j++){
    let t=Math.min(1,j/7),z=.012+1.127*t;
    let y=2.919-.363*t-.055*S(pi*t)-sag*(.19+.8*t);
    let v=t*1.175,ao=.99-.16*(.5+.5*C(tau*s));
    if(j>=8){
     let a=[.48,1.31,1.49,1.58,1.72,2.03][j-8],q=[.005,.033,.092,drop-.016,drop,drop+.009][j-8];
     z+=.04*S(a)+q*.074+.006*S(8*x)+.005*C(21*x);
     y-=q;v+=q;
     if(j>=12)ao*=1.52;
    }
    Vt(x,y,f+z,k+s,v,j>=12?new T.Color(0xc69656):c,ao);
    if(j&&i){
     const l=start+i*ny+j;
     idx.push(l-ny-1,l-ny,l,l-ny-1,l,l-1);
    }
   }
  }
  // 每店的冰锥长短和偏斜依附集水低点，保留融化后裸布段。
  if(C(k*29+X)>.37){
   let xx=(k+.5-K*.5)*gap,q=.031+.084*S(k*11+Z)**2;
   let lip=2.556-.029*(1-(xx/(w*.5))**2)-.007*C(18*xx)-.206-.007*C(6.8*xx);
   part(g,shard,0xb2cee8,xx,lip+.005,f+1.193+.006*S(8*xx)+.005*C(21*xx),.016,q,.014,0,k,.026*C(X+k),glacier);
  }
 }
 const geo=new T.BufferGeometry();
 for(const [a,v,n] of [["position",p,3],["uv",uv,2],["color",cols,3]])geo.setAttribute(a,new T.Float32BufferAttribute(v,n));
 geo.setIndex(idx);geo.computeVertexNormals();
 mesh(g,geo,stripedCotton).receiveShadow=true;
 for(let j=0;j<4;j++){
  let x=(j-1.52)*w*.223;
  if(C(x+X*2)>.44) continue;
  capSnow(g,x,2.545+.007*C(18*x),f+1.043,.78+.45*C(x*3),.184,.036+.009*S(2*x),x+Z);
 }
}
