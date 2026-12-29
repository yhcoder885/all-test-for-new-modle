// 咖啡屋小黑板与画框共享一张灰粉笔/版画图册，不使用网络字体。
const roomGraphic=canvas(1024,1024,c=>{
 c.fillStyle="#1d3332";c.fillRect(0,0,512,512);
 c.textAlign="center";c.lineWidth=2;
 c.strokeStyle="#bca870";c.strokeRect(24,25,463,463);c.strokeRect(32,33,447,447);
 c.fillStyle="#eadcb7";c.font='italic bold 53px Georgia,serif';c.fillText('Café de Noël',256,116);
 c.strokeStyle="#ddd1af";c.lineWidth=2;c.beginPath();
 c.moveTo(84,148);c.lineTo(428,148);c.moveTo(84,365);c.lineTo(428,365);c.stroke();
 for(let [name,n] of [['Hot Chocolate','3'],['Winter Tea','2'],['Ginger Cakes','4']]){
  let y=[0,0,262,203,322][Number(n)];
  c.font='33px Georgia,serif';c.textAlign='left';c.fillText(name,74,y);c.fillText(n,405,y);
 }
 c.textAlign="center";c.font='italic 34px Georgia,serif';c.fillText("Warm wishes",256,434);
 let fog=c.createLinearGradient(512,0,512,512);
 fog.addColorStop(0,"#31556c");fog.addColorStop(.43,"#ebba70");fog.addColorStop(.78,"#c7ccbb");fog.addColorStop(1,"#3f5957");
 c.fillStyle=fog;c.fillRect(512,0,512,512);
 c.fillStyle="#f2e9c4";c.beginPath();c.arc(888,116,41,0,tau);c.fill();
 for(let j=0;j<4;j++){
  c.fillStyle=["#7e8482","#647773","#485855","#112d2b"][j];c.beginPath();c.moveTo(512,512);
  for(let n=0;n<=128;n++){
   let x=512+n*4,y=222+j*62+38*S(.09*n+1.66*j)+14*S(.18*n)+5*S(3.7*n);
   c.lineTo(x,y);
  }
  c.lineTo(1024,512);c.closePath();c.fill();
 }
 for(let i=0;i<37;i++){
  let x=523+i*13.4,y=408+53*S(i*6.8),h=42+(1+S(i*5.12))*(35+62*C(i*.1)**2);
  c.fillStyle="#132824";c.beginPath();c.moveTo(x,y-h);
  for(let j=1;j<=7;j++)c.lineTo(x-j*3,y-h+j*h/7);
  c.lineTo(x+23,y);c.closePath();c.fill();
 }
 shopArt(c);
});
roomGraphic.anisotropy=4;
const warmCups=[];
const pepperCut=new T.IcosahedronGeometry();
const clayPot=lathe([[.002,0],[.36,.012],[.429,.827],[.48,.841],[.48,.982],[.421,.979],[.414,.895],[.001,.871]],10);
function leafBlank(fat){
 const g=new T.PlaneGeometry(1,1,4,6),p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  let t=p.getY(i)+.5,w=p.getX(i),bulb=S(t*pi)**(fat?.579:.85);
  let n=(fat?.591:1.483)*t;
  p.setXYZ(i,w*bulb*(fat?1.353-.358*t:.975),t*(fat?.944:.988)-.058*t*t,.229*t*t-.133*abs(w)*bulb+.041*C(19*t)*w*n);
 }
 g.computeVertexNormals();return g;
}
const leafSword=leafBlank(false),leafHeart=leafBlank(true);
const tulipPetal=(()=>{
 const g=new T.PlaneGeometry(1,1,4,5),p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  let t=p.getY(i)+.5,u=p.getX(i),a=u*2.82;
  let radius=.13+.74*S(t*2.26)+.12*t*t;
  p.setXYZ(i,radius*S(a),t-.129*t**4*(u*2)**2,radius*C(a)+.035*S(a*3+.41)*t);
 }
 g.computeVertexNormals();return g;
})();
const pendantShade=(()=>{
 const g=lathe([[.967,-.492],[1,-.442],[.961,-.384],[.578,.324],[.51,.436],[.458,.492],[.391,.491],[.361,.469]],48);
 const p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  let v=Math.floor(i/8)%2?.991:1.018;p.setX(i,p.getX(i)*v);p.setZ(i,p.getZ(i)*v);
 }
 g.computeVertexNormals();return g;
})();
// 红色通道储存起伏噪波，绿色和蓝色是两套方向略有差异的短绒簇。
// 一次性生成并使用 GPU 预滤，远看不绘制逐根闪烁的毛线。
const strandNoise=(()=>{
 const tex=new Uint8Array(256*256*4);
 let seed=89047;
 const draw=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)>>>8)/16777216;
 for(let j=0;j<tex.length;j+=4){
   tex[j]=~~(256*draw());tex[j+1]=tex[j+2]=127;tex[j+3]=255;
 }
 for(let channel=1;channel<=2;channel++)for(let i=0;i<39831;i++){
   let x=256*draw(),y=256*draw(),l=1.31+draw()*4.63;
   let slope=draw()*1.11-.6+.191*S(x*.08)-.091*C(y*.14);
   let contrast=(draw()-.493)*214;
   for(let j=0;j<l;j++){
    let k=(((~~(j+y)&255)*256+(~~(x+j*slope)&255))*4)+channel;
    tex[k]=Math.min(255,Math.max(0,127+.479*(tex[k]-127)+contrast*(1.-.213*j/l)));
   }
 }
 // 透明通道存奶泡覆盖率。先压出逐层缩窄的叶片，再从叶心向下收针。
 // 合并入已有的线性纹理，按屏幕距离预滤，不增加取样器和逐帧曲线求值。
 for(let j=0;j<256;j++)for(let i=0;i<256;i++){
   let x=(i-127.5)/128,y=(j-127.5)/128;
   let u=Math.abs(x+.029*y+.008*S(y*12)+.011*S(13*x-7*y));
   let v=y+.017*C(14*x+3*y)+.013*S(19*y+x*6)+.042*x*S(18*y+3*x)+.007*C(33*x-y*2);
   let at=u*.107+.326*u*u-.164*Math.exp(-10*u);
   let fill=0;
   for(let k=0;k<7;k++){
    let radius=.656-k*(.032+.0042*k);
    if(u>radius+.026)break;
    let a=u/radius,d=v+.531-.135*k-at-.121*a*a;
    let h=(.074-.0026*k)*(1.-a*a*a*a);
    fill=Math.max(fill,smooth((h+.032-Math.abs(d))/.061));
   }
   let d=Math.hypot((u-.078)*1.06,(v-.487+.087*Math.exp(-6*u))*.947);
   fill=Math.max(fill,smooth((.195-d)/.067));
   let line=Math.abs(x+.029*y+.014*S(y*10));
   fill=Math.max(fill,smooth((y+.751)/.219)*(1.-smooth((y-.313)/.09))*smooth((.038+.029*y-line)/.022));
   tex[(j*256+i)*4+3]=~~(255*fill);
 }
 const data=new T.DataTexture(tex,256,256,T.RGBAFormat);
 data.generateMipmaps=true;data.needsUpdate=true;
 data.wrapS=data.wrapT=T.RepeatWrapping;
 data.minFilter=T.LinearMipMapLinearFilter;data.magFilter=T.LinearFilter;
 return {value:data};
})();
const roomMaterial = new T.ShaderMaterial({
 side:T.DoubleSide,
 uniforms:{
  tim:clockU,lampState:{value:1},cafeLayer:{value:0},shopLight:{value:parlorLight},shopFactor:parlorStrength,napTex:strandNoise,
  walnutTex:texset.wood_table_diff,linen:texset.snow_02_diff,
  roomBrick:texset.red_brick_03_diff,artwork:{value:roomGraphic},
 },
 vertexShader:`attribute vec2 exposure;uniform sampler2D shopLight;varying vec3 windowLight;
 attribute vec3 dye;attribute float style;attribute vec3 pattern;
 varying vec3 p,n,albedo,eye,paper;varying float kind;uniform float tim;
 void main(){
   ivec2 addr=ivec2(abs(exposure)*vec2(textureSize(shopLight,0)));
   windowLight=exposure.x<0.?texelFetch(shopLight,addr,0).rgb:exposure.x>0.?vec3(exposure,-1.):vec3(1.,1.,0.);
   p=position;n=normal;
   albedo=mix(pow(dye*.9478673+.0521327,vec3(2.4)),dye*.07739938,lessThanEqual(dye,vec3(.04045)));
   kind=style;paper=pattern*(style<.5?vec3(4.,8.,1.):vec3(2.,2.,1.));
   if(style>2.8&&style<3.2&&p.z>2.4&&p.y>.56)p.z+=.014*sin(2.2*p.x+tim*1.65+p.z*4.)*(1.-smoothstep(.7,2.2,p.y));
   if(style>5.5&&style<6.5){
     float wick=clamp((p.y-.16)*2.4,0.,1.);
     p.y+=wick*(.022*sin(p.x*72.+tim*7.7+p.z)+.018*cos(p.z*96.+tim*10.3));
     p.x+=.016*wick*sin(tim*4.+p.y*12.);
   }
   eye=(cameraPosition-(modelMatrix*vec4(p,1.)).xyz)*mat3(modelMatrix);
   gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
 }`,
 fragmentShader:`uniform float tim,lampState,shopFactor,cafeLayer;
 uniform sampler2D shopLight;
 varying vec3 windowLight;
 uniform sampler2D walnutTex,linen,roomBrick,artwork,napTex;
 varying vec3 p,n,albedo,eye,paper;varying float kind;
 vec3 bulb(vec3 L,vec3 N,float power){
  vec3 v=L-p;float d=dot(v,v);
  float a=.115+.885*max(dot(N,normalize(v)),0.);
  return power*a*vec3(1.,.566,.262)/(.36+d);
 }
 void main(){
  vec3 baked=windowLight.z<0.?texture2D(shopLight,windowLight.xy).rgb:windowLight;
  baked=mix(vec3(1.,1.,0.),baked,shopFactor);
  float edgeAO=.19+.81*smoothstep(.047,.885,baked.r);
  float openLamp=.191+.809*baked.g;
  vec3 N=normalize(n)*(gl_FrontFacing?1.:-1.);
  vec3 V=normalize(eye);
  vec2 uv=abs(N.y)>.69?p.xz:abs(N.z)>.7?p.xy:p.zy;
  float f=texture2D(linen,uv*2.67).r-.647;
  float flecks=texture2D(linen,uv*12.41).r-.647;
  vec3 v=albedo;float ay=p.y;
  float highlight=.006,gloss=9.,barkHeat=.0;
  float rim=pow(max(0.,1.-abs(dot(V,N))),3.);
  if(kind<.5){
    float grain=texture2D(walnutTex,paper.xy).r;
    v*=.438+1.46*grain;
    highlight=.019+.017*grain;gloss=24.;
  }else if(kind<1.5){
    v*=.923+.939*f;
  }else if(kind<2.5){
    v*=1.+f;
  }else if(kind<3.5){
    float fabric=cos(233.*uv.x)*cos(259.*uv.y);
    float cord=1.-smoothstep(.0,.02,min(abs(p.y-.71),abs(p.y-2.3)));
    v*=.902+1.53*f+fabric*.036;
    if(p.z>2.42)v=mix(v,vec3(.55,.295,.094),cord*.78);
  }else if(kind<4.5){
    highlight=.389;gloss=56.; v*=.78+1.34*f;
  }else if(kind<5.5){
    highlight=.019;gloss=64.; v*=.417;
  }else if(kind<6.5){
    v*=1.;
  }else if(kind<7.5){
    // 烘烤表面，裂口和撒粉仅落在朝上部分。
    float flour=smoothstep(.011,.113,f+2.1*flecks)*smoothstep(.41,.96,N.y);
    v*=.86+1.78*f+1.3*flecks;
    v=mix(v,vec3(.754,.577,.341),flour*.33);
    v*=1.-.42*pow(max(N.y,0.),4.);
  }else if(kind<8.5){
    // 皮书脊滚金压印。每册局部空间排线。
    vec2 b=paper.xy;
    float line=min(abs(.089-b.y),min(abs(.898-b.y),abs(.844-b.y)));
    vec2 aaf=.001+fwidth(b);
    float inch=max(.006,.57*aaf.y);
    float stamp=1.-smoothstep(.011-inch,.011+inch,line);
    float frame=(1.-smoothstep(.5,.6,abs(b.y-.597)*5.))*(1.-smoothstep(.2,.39,abs(b.x-.5)));
    v=mix(v,v*.37,frame);
    float lettering=(1.-smoothstep(.022-inch*11.,.022+inch*11.,abs(fract(b.y*15.)-.5)));
    if(N.y>.77){
      // 平放的书封有四周压线和烫金的小花。
      vec2 off=abs(b-.5);
      float border=abs(max(off.x,.89*off.y)-.403);
      float width=max(aaf.x,aaf.y)*.693+.00091;
      float petal=length((b-.5)*vec2(1.,.741));
      float phi=atan(b.y-.5,b.x-.5);
      float flower=abs(petal-.103-.049*cos(8.*phi));
      stamp=(1.-smoothstep(.004-width,.004+width,min(border,flower)));
      stamp*=1.-smoothstep(.013,.047,width);
    }else{
      stamp=max(stamp,frame*lettering*(1.-smoothstep(.004,.021,aaf.y)));
    }
    v=mix(v,vec3(.695,.406,.127),stamp*.79);
    v*=.72+1.63*f+.274*cos((b.x-.5)*3.14159265);
    highlight=.032;
  }else if(kind<9.5){
    v*=.52+1.34*texture2D(roomBrick,uv*vec2(.762,.88)).rgb;
    v*=.67+.9*f;
  }else if(kind<10.5){
    highlight=.266;gloss=92.;
    v*=.939+.535*f;
    if(cafeLayer>.5&&p.x>1.5&&p.x<1.946&&p.y<.895){
     vec2 dish=p.xz-vec2(1.72076287,1.243);
     float away=length(dish);
     float wick=1.-smoothstep(.00091,.00286,abs(away-.0325+.00174*flecks));
     float stain=smoothstep(-.031,.033,dish.x+.317*dish.y+.052*flecks);
     v=mix(v,vec3(.262,.111,.041),wick*stain*.387);
    }
  }else if(kind<11.5){
    v*=1.39+f;
  }else if(kind<12.5){
    vec2 tile=fract((uv+vec2(0.,.11))*.92*vec2(6.,4.))-.5;
    float leaf=abs(tile.x)+abs(tile.y)*.872;
    v*=.97+1.08*f+.94*flecks-.235*(1.-smoothstep(.017,.054,abs(leaf-.19)));
  }else if(kind<13.5){
    float weave=sin(613.*uv.x)*sin(613.*uv.y);
    v*=.839+.235*weave+.95*f;
  }else if(kind<14.5){
    highlight=.14;gloss=41.;v*=.949+f;
  }else if(kind<16.5){
    float which=step(15.5,kind);
    v=texture2D(artwork,vec2((which+paper.x)*.5,.5+paper.y*.5)).rgb;
  }else if(kind<17.5){
   float mid=1.-smoothstep(.008,.036,abs(paper.x-.5));
   float net=sin(69.*paper.y-26.*abs(paper.x-.5));
   v*=.83+.314*paper.y+.15*net+.51*mid+.744*f;
   highlight=.039; gloss=33.;
  }else if(kind<18.5){
   float flour=smoothstep(.02,.138,f+2.33*flecks)*smoothstep(.02,.97,N.y);
   float crust=1.-smoothstep(.107,.517,paper.x);
   float cut=smoothstep(.17,.604,paper.x+flecks*.68);
   v*=.94+1.96*f+1.56*flecks+.37*paper.y;
   v=mix(v,vec3(.762,.439,.179),cut*.849);
   v=mix(v,vec3(.829,.687,.556),flour*.412);
   v*=1.-.313*crust*pow(max(0.,N.y),4.);
   highlight=.033;
  }else if(kind<19.5){
   // 绒毛顺着耳朵和头部原裁片的经线，车缝略陷，表层短绒在轮廓处提亮。
   vec2 h=paper.xy;
   float d=abs(fract((h.x-.25)*2.+.5)-.5)*.5;
   float seam=1.-smoothstep(.004,.013,d);
   float thread=(1.-smoothstep(.002,.005,abs(d-.013)))*smoothstep(-.37,.14,sin(196.*h.y+61.*h.x));
   vec2 pile=(texture2D(napTex,h*vec2(6.11,2.8)).gb-.5);
   vec2 brush=texture2D(napTex,h*vec2(.493,.597)).gb-.5;
   float fiber=texture2D(napTex,h*vec2(3.19,1.43)+.029*brush).b-.5;
   float lap=texture2D(napTex,h*vec2(1.689,.654)+.027*brush).g-.5;
   float dust=smoothstep(.28,.87,N.y)*(1.-smoothstep(.07,.16,abs(f)));
   v*=max(.3,.984+1.17*f+.91*flecks+.45*fiber+.43*pile.x-.302*pile.y+.158*lap-.45*seam-.201*thread+.144*dust);
   N=normalize(N+.064*vec3(pile.x,brush.y,lap));
   v=v*(.997+.64*rim)+vec3(.073,.049,.041)*rim;
   highlight=.019;
  }else if(kind<30.5){
   // 上排四块商标、下排一块商标和六张商品签。给图块边沿预留两个像素。
   float a=floor(kind+.5)-20.;
   float j=a<5.?a:5.+floor((a-5.)*.5);
   vec2 tile=vec2(mod(j,4.),floor(j*.25));
   // 整块签条作仿射内缩。逐片元钳制会让边带一阶导数归零，某些驱动的各向异性采样由此出现非有限值。
   vec2 q=vec2(.011)+paper.xy*.978;
   if(a>=5.)q.y=.5*(q.y+1.-mod(a-5.,2.));
   v=texture2D(artwork,vec2(tile.x+q.x,1.-tile.y+q.y)*.25).rgb*(.979+1.311*f);
  }else if(kind<31.5){
   float fil=1.-smoothstep(.014,.026,min(abs(paper.y-.151),abs(paper.y-.034)));
   float cord=1.-smoothstep(.0,.022,abs(.091-paper.y)+.018*sin(136.*paper.x));
   v=mix(v,vec3(.619,.369,.133),max(fil,cord)*.88);
   float weave=sin(918.*uv.y)*sin(1101.*uv.x)*(1.-smoothstep(.001,.005,length(fwidth(uv))));
   v*=.932+1.527*f+.671*flecks+.127*weave;
  }else if(kind<32.5){
   float grain=texture2D(walnutTex,uv*vec2(1.366,4.81)).r;
   v*=.68+.796*grain+1.39*flecks;
   highlight=.112;gloss=53.;
  }else if(kind<33.5){
   vec2 g=paper.xy-.5;
   float r=length(g+vec2(-.051,.081));
   float grain=sin(132.*r+.89*sin(12.*g.x)+8.*f);
   float split=1.-smoothstep(.003,.022,abs(g.x+.57*g.y+.052+.059*flecks));
   v*=.913+.155*grain+1.749*flecks-.632*split*smoothstep(.068,.239,g.y);
  }else if(kind<34.5){
   highlight=.496;gloss=97.;v*=.74;
  }else if(kind<35.5){
   vec2 h=paper.xy;
   float hem=1.-smoothstep(.011,.044,min(h.y,1.-h.y));
   float silk=.163*cos(26.*h.x+.81*sin(7.*h.y));
   v*=1.+silk+.78*f+1.057*flecks-.301*hem;
   highlight=.117;gloss=34.;
  }else if(kind<37.5){
   float beeswax=smoothstep(.902,.973,p.y);
   v*=.83+.717*f+.56*flecks;
   v+=vec3(.292,.178,.035)*beeswax;
   highlight=kind<36.5?.093:.414;gloss=51.;
  }else if(kind>38.5&&kind<39.5){
   float pages=texture2D(napTex,vec2(p.x+.33*p.z,p.y*4.53)).r-.5;
   v*=.94+.59*flecks+.474*pages;
  }else if(kind>39.5&&kind<40.5){
   // 顺着木纤维开长裂，遇到横裂时露出少量内部炭火。节理噪波锚定在实物表面。
   vec2 face=vec2(1.644*p.x+.411*p.y,1.579*p.z-2.012*p.y);
   vec3 charMap=texture2D(napTex,face*vec2(.31,.967)).rgb-.5;
   vec3 twist=texture2D(napTex,face*.078).rgb-.5;
   vec2 q=vec2(18.,6.371)*paper.xy;
   q.x+=.414*twist.y+.139*charMap.x+.083*sin(8.94*q.y+3.41*p.x);
   float cell=floor(q.x);
   q.y+=.293*twist.x+.347*twist.z+.061*charMap.g+.39*sin(8.733*cell);
   vec2 gap=abs(fract(q)-.5);
   vec2 blur=clamp(fwidth(q)*.519,vec2(.026),vec2(.379));
   vec2 split=1.-smoothstep(vec2(.071,.027)-blur,vec2(.071,.027)+blur,gap);
   float crack=max(split.x,split.y);
   float ash=smoothstep(.134,.731,.44*N.y+.581*charMap.g+.661*twist.r+.131);
   float air=smoothstep(-.13,.496,twist.g+.813*twist.r+.197*charMap.r);
   float ember=smoothstep(.045,.498,1.01-p.y-.33*N.y+.254*charMap.g-1.084*abs(p.x));
   float within=.53+.47*sin(32.*p.x+41.*p.z+2.11*tim+1.23*twist.b);
   barkHeat=ember*(.26+.74*within)*(.041+crack*(.22+1.42*air)+.139*air);
   vec3 soot=mix(vec3(.019,.01,.009),vec3(.21,.117,.076),ash);
   v=soot*(.67+.34*charMap.x+.23*twist.y)*(1.-crack*.525);
   N=normalize(N+.466*charMap+.125*twist);
  }else if(kind>40.5&&kind<41.5){
   float soot=smoothstep(.5,.91,p.y+.173*f);
   v*=(1.01-.646*soot)*(.93+f+1.19*flecks);
  }else if(kind>45.5){
   highlight=.461;gloss=131.;v*=.687+.81*f+.91*flecks;
   N=normalize(N+vec3(.027*flecks,0.,.051*f));
  }else if(kind>44.5){
   vec2 cloth=paper.xy;
   vec2 h=(.5-abs(cloth-.5))*vec2(.162,.248);
   float woven=sin(984.*cloth.x)*cos(1558.*cloth.y);
   float seam=min(h.x,h.y);
   float ink=1.-smoothstep(.00027,.00096,min(abs(seam-.0063),abs(seam-.0098)));
   float tooth=1.-smoothstep(.0001,.00071,abs(seam-.00224));
   float mark=length(cloth-vec2(.223,.273));
   float spot=1.-smoothstep(.016,.042,mark+.011*flecks);
   spot=max(spot,1.-smoothstep(.004,.014,length(cloth-vec2(.276,.307))));
   v=mix(v,vec3(.441,.041,.025),ink*.853);
   v=mix(v,vec3(.294,.169,.105),spot*.469);
   v*=.949+.69*f+.81*flecks-.156*tooth+.121*woven*(1.-smoothstep(.001,.009,length(fwidth(cloth))));
  }else if(kind>43.5){
   vec2 q=paper.xy;
   // 奶泡贴合液面，边缘受杯壁弯月面压暗。三只杯子分别倒入牛奶、咖啡与浓缩。
   float rad=length(q);
   vec2 tile=p.x>0.?mat2(.931,.365,-.365,.931)*q:mat2(.497,-.868,.868,.497)*q;
   vec2 b=vec2(.5)+.486*tile*vec2(1.,-1.);
   vec2 foam=texture2D(napTex,b).ra;
   float speckle=foam.r-.5;
   float fil=foam.y*(p.z<1.39?.0:p.x<0.?.952:.743);
   float wave=texture2D(napTex,.051*q+.187).r-.5;
   float rimTint=1.-smoothstep(.004,.108,abs(rad-.91)+.033*wave);
   float caramel=.713+.112*wave+.19*speckle+.126*sin(55.*rad+2.*wave+q.y*4.);
   vec3 glaze=mix(vec3(.103,.027,.009),vec3(.518,.221,.061),clamp(rimTint*.617+.342*caramel,0.,1.));
   if(p.z<1.39)glaze*=.28+.59*rimTint;
   v=mix(glaze,vec3(.937,.782,.513),fil);
   v*=max(.39,1.+.133*speckle+.201*wave-.327*smoothstep(.856,.988,rad));
   N=normalize(N+vec3(.019*speckle,.0,.028*wave));
   highlight=.182-.113*fil;gloss=92.;
  }else if(kind>42.5){
   v*=1.04+.482*paper.x;
   N=normalize(n);
   edgeAO=max(edgeAO,.749);
  }
  float power=lampState*paper.z;
  vec3 tableLamp=vec3(p.x<0.?-1.953:1.953,2.137,1.611);
  vec3 light=.55*vec3(.293,.152,.081)+vec3(.071,.089,.128)*max(N.z,0.);
  light+=openLamp*bulb(vec3(0.,2.145,.016),N,2.96);
  light+=openLamp*bulb(tableLamp,N,1.75);
  light+=openLamp*bulb(vec3(-tableLamp.x,tableLamp.yz),N,.99);
  light+=vec3(.156,.209,.352)*baked.b;
  light+=bulb(vec3(0.,1.43,-1.303),N,.52);
  if(p.z<-1.867) light+=bulb(vec3(sign(p.x)*1.745,1.411,-2.213),N,1.91);
  light+=vec3(.184,.146,.093)*smoothstep(1.31,2.212,p.z)*max(.0,N.z);
  if(kind>16.5)light+=vec3(.159,.083,.032)*max(.0,dot(N,normalize(vec3(.48,.236,.69))));
  float flicker=.92+.086*sin(6.4*tim)+.062*cos(11.9*tim);
  float radius=length(vec2(abs(p.x)-1.951,p.z-1.31));
  vec3 hearth=bulb(vec3(0.,.67,-1.024),N,2.46*flicker)*vec3(1.,.699,.417);
  light+=hearth*(.419+.581*openLamp);
  // 矮蜡投射到桌边和书本上的暖光，保留暖焰的亮度起伏。
  if(cafeLayer>.5&&p.z>.34&&p.z<2.19&&p.y<1.79){
    vec3 toCandle=vec3(sign(p.x)*2.0148,.98,1.145)-p;
    float fire=1.+.047*cos(9.197*(tim+sign(p.x)*2.0148));
    float c=dot(toCandle,toCandle);
    float l=fire*(.138+.862*max(dot(N,toCandle)*inversesqrt(.000001+c),0.));
    light+=vec3(.024,.011,.0029)*l/(.024+c);
  }
  float shelf=1.-smoothstep(-1.59,-1.14,p.z);
  float gap=fract((p.y-.254)/.453);
  light*=1.-.53*shelf*(1.-smoothstep(.0,.26,min(gap,1.-gap)))*smoothstep(.88,1.06,abs(p.x));
  light*=.693+.307*smoothstep(.0,.16,abs(p.y-.89)+.4*abs(p.z-1.43));
  light*=.49+.51*smoothstep(0.,.44,ay);
  vec3 c=v*light*edgeAO;
  vec3 R=reflect(-V,N);
  vec3 H=normalize(tableLamp-p);
  float spec=pow(max(dot(R,H),0.),gloss)+.6*pow(max(dot(R,normalize(vec3(0.,2.207,0.)-p)),0.),gloss);
  float polish=step(3.5,kind)*(1.-step(4.5,kind))+(1.-step(.5,abs(kind-10.)))+(1.-step(.5,abs(kind-34.)));
  float pane=smoothstep(.41,.88,R.z);
  float upright=(1.-smoothstep(.23,.53,abs(R.y)))*(.223+.777*smoothstep(.017,.153,abs(R.x)));
  vec3 reflectedLamp=vec3(1.,.712,.397)*(spec*openLamp+.58*rim);
  vec3 reflectedSky=vec3(.231,.349,.557)*pane*upright;
  // 抛光铜、漆面和彩珠对同一扇窗的反射宽度和饱和度不同。
  if(kind<4.5)reflectedSky*=vec3(.921,.693,.447);
  if(kind>9.5&&kind<10.5)reflectedSky*=.189+2.41*v;
  if(kind>45.5){
   polish=1.;
   vec2 sky=abs(R.xy-vec2(.20,.11));
   float frame=1.-smoothstep(.88,1.14,max(sky.x*2.37,sky.y*3.186));
   float bars=smoothstep(.017,.073,min(sky.x,sky.y));
   reflectedSky=vec3(.38,.49,.731)*frame*bars*smoothstep(.395,.791,R.z);
   float sheen=smoothstep(.29,.94,-R.y);
   reflectedLamp+=vec3(.431,.268,.137)*sheen+.564*v*smoothstep(.29,.847,R.y);
  }
  if(kind>33.5&&kind<34.5){
   vec2 glass=abs(R.xy-vec2(-.147,.231));
   float grid=1.-smoothstep(.67,1.13,max(glass.x/.351,glass.y/.234));
   float mullion=.353+.647*smoothstep(.023,.094,min(glass.x,glass.y));
   reflectedSky=vec3(.379,.542,.775)*grid*mullion*smoothstep(.384,.768,R.z);
  }
  c+=highlight*(reflectedLamp+.871*polish*reflectedSky)*edgeAO;
  if(kind>18.5&&kind<19.5)c+=v*vec3(.231,.142,.075)*rim*openLamp;
  if(kind<.5)c+=vec3(.049,.056,.073)*pane*upright*edgeAO;
  if(kind<.5&&N.y>.86&&abs(p.y-.867)<.022){
    vec2 table=vec2(abs(p.x)-1.98,p.z-1.31);
    float wick=dot(table+vec2(0.,.165),table+vec2(0.,.165));
    float cup=length(table-vec2(.265,.219));
    float plate=length(table-vec2(-.267,-.067));
    c+=vec3(.174,.066,.018)*exp(-wick*16.);
    c*=mix(.496+.504*smoothstep(.06,.164,min(cup,plate)),1.,shopFactor);
  }
  if(kind>1.5&&kind<2.5)c=albedo*(1.62+.255*f+.042*sin(tim*2.6+p.x));
  if(kind>10.5&&kind<11.5)c=albedo*(.963+.97*f)*(.784+.216*N.y);
  if(kind>5.5&&kind<6.5)c=albedo*(1.073+.638*sin(11.4*tim+4.1*p.x)+.14*cos(7.*tim));
  if(kind>35.5&&kind<37.5)c+=albedo*vec3(1.41,.731,.19)*smoothstep(.882,.976,p.y)*(.931+.062*cos(8.*tim));
  if(kind>37.5&&kind<38.5)c=albedo*vec3(3.19,2.78,1.67)*(.973+.144*cos(9.136*tim+p.x));
  if(kind>39.5&&kind<40.5){
    c+=vec3(2.306,.167,.007)*barkHeat*(.68+.32*flicker);
    c+=vec3(.653,.345,.023)*barkHeat*barkHeat;
  }
  if(kind>41.5&&kind<42.5){
    float fissure=texture2D(napTex,p.xz*.491).r-.5;
    float core=.235+.178*sin(119.*p.x+4.7*tim+42.*p.z)+.44*fissure+2.1*flecks;
    c+=vec3(2.216,.277,.017)*max(.013,core);
  }
  float skirting=1.-.49*exp(-abs(p.y-.061)*8.)*(1.-smoothstep(.204,.55,radius));
  vec3 darkRoom=v*(vec3(.048,.074,.145)+hearth*.356+vec3(.095,.164,.231)*baked.b)*edgeAO;
  float hot=float((kind>5.5&&kind<6.5)||(kind>39.5&&kind<42.5))*(cafeLayer>.5?.83:smoothstep(.11,.687,paper.z));
  c=mix(darkRoom,c*skirting,mix(power,1.,hot));
  // 留一道亮度保护，防止无效纹理或法线沿后续亮区卷积扩散。
  if(!all(lessThan(abs(c),vec3(42.))))c=albedo*vec3(.374,.247,.141);
  gl_FragColor=vec4(max(vec3(0.),c),1.);
 }`,
});
