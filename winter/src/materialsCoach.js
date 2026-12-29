// 车厢玻璃只绘制中面，薄木压边承接厚度。沿列车本地坐标计算车顶吊灯的镜面像。
// 原箱体六面都参与透明混合，车内望出去会叠两次黄色。
// 合批后按车中心角重建车厢局部坐标，保持布纹和玻璃镜像跟随车辆自身。
const stockAxes=`
 float yawC=clamp(floor(atan(instanceMatrix[3].x,instanceMatrix[3].z)/.195+.5),-3.,0.)*.195;
 float caC=cos(yawC),saC=sin(yawC);
 mat3 rollLocal=mat3(caC,0.,saC,0.,1.,0.,-saC,0.,caC);
`;
const carriageGlass=new T.ShaderMaterial({
 transparent:true,depthWrite:false,side:T.DoubleSide,
 uniforms:{stain:texset.snow_02_diff},
 vertexShader:`varying vec3 eyew,pt,glassN;
 void main(){
  vec4 p=instanceMatrix*vec4(position,1.);
  ${stockAxes}
  pt=rollLocal*p.xyz-vec3(0.,0.,33.);
  glassN=normalize(rollLocal*mat3(instanceMatrix)*normal);
  if(abs(glassN.x)>.8)glassN=vec3(1.,0.,0.);
  else glassN=vec3(0.,0.,sign(pt.z));
  eyew=rollLocal*((cameraPosition-(modelMatrix*p).xyz)*mat3(modelMatrix));
  gl_Position=projectionMatrix*modelViewMatrix*p;
 }`,
 fragmentShader:`varying vec3 eyew,pt,glassN;
 uniform sampler2D stain;
 void main(){
  vec3 V=normalize(eyew);
  float facing=dot(V,glassN);
  bool outside=facing>0.;
  float rim=pow(max(0.,1.-abs(facing)),4.);
  float grime=texture2D(stain,(abs(glassN.z)>.5?pt.xy:pt.zy)*2.4).r-.65;
  vec3 R=reflect(-V,glassN);
  vec3 c=outside?mix(vec3(.094,.116,.18),vec3(.181,.233,.375),smoothstep(-.34,.48,R.y)):vec3(.244,.159,.086);
  float glint=0.;
  if(!outside)for(int k=-1;k<=1;k++){
   vec3 L=normalize(vec3(1.85*float(k),3.22,0.)-pt);
   glint+=pow(max(0.,dot(R,L)),139.);
  }
  c+=vec3(.854,.55,.261)*glint+.18*grime;
  float f=(outside?.093:.034)+rim*.46+glint*.26;
  gl_FragColor=vec4(c,min(.84,f+.11*grime));
 }`
});
const onePane=new T.PlaneGeometry();
const coachCore=roundStock.clone();
coachCore.setAttribute('uv',new T.Float32BufferAttribute(new Array(coachCore.attributes.position.count*2).fill(3),2));
// 经向褶裥形成封闭截面，帘带收紧较低的一段，底边略微起伏。
const coachDrape=(()=>{
 const g=new T.CylinderGeometry(1,1,1,24,9,true),p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  let u=p.getX(i),v=p.getY(i),z=p.getZ(i);
  let gather=Math.exp(-62*(v+.17)**2);
  p.setXYZ(i,u*(.078-.039*gather),v+.006*C(u*9),.018*z+.016*S(11*u+v*2.2)*(1-.621*gather));
  g.attributes.uv.setX(i,4);
 }
 g.computeVertexNormals();return g;
})();
const coachSeat=(()=>{
 const g=new T.SphereGeometry(1,18,10),p=g.attributes.position,n=g.attributes.normal;
 const q=(x,a)=>abs(x)<1e-6?0:Math.sign(x)*abs(x)**a;
 for(let i=0;i<p.count;i++){
  let u=p.getX(i),v=p.getY(i),w=p.getZ(i),a=.437;
  p.setXYZ(i,q(u,a),q(v,a),q(w,a));
  n.setXYZ(i,q(u,2-a),q(v,2-a),q(w,2-a));
  g.attributes.uv.setX(i,4);
 }
 g.normalizeNormals();
 return g;
})();
const velvetTie=(()=>{
 const g=new T.CylinderGeometry(1,1,1,16,3),p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  let x=p.getX(i),y=p.getY(i),z=p.getZ(i);
  let r=.98+.04*Math.cos(5.*y);
  p.setXYZ(i,x*r,y+.17*x+.041*z,z*r);
  g.attributes.uv.setX(i,6);
 }
 g.computeVertexNormals();return g;
})();
const coachBow=new T.TubeGeometry(new T.CatmullRomCurve3([V(0,0,1.018),V(0,.045,.842),V(0,.135,.728),V(0,.25,.695)]),9,.019,7);
const coachRoof=new T.CylinderGeometry(1,1,1,26,1,true,-pi*.5,pi);
coachRoof.rotateX(-pi/2);coachRoof.rotateY(-pi/2);
const coachSnow=new T.CylinderGeometry(1,1,1,21,11,true,-1.47,2.94);
{
 const p=coachSnow.attributes.position;
 for(let i=0;i<p.count;i++){
  let v=p.getY(i),u=p.getX(i),z=p.getZ(i);
  let tide=(.57+.27*C(15*v+u)+.18*S(33*v-u))*(1.-Math.exp(-8*(abs(u)-.987)**2));
  p.setXYZ(i,u*(.987+.022*tide),v,z+.228*tide);
  coachSnow.attributes.uv.setX(i,5);
 }
 coachSnow.rotateX(-pi/2);coachSnow.rotateY(-pi/2);coachSnow.computeVertexNormals();
}
const carriagePanel=new T.MeshLambertMaterial();
carriagePanel.customProgramCacheKey=()=>"saloon";
carriagePanel.onBeforeCompile=sh=>{
 Object.assign(sh.uniforms,{coachWood:texset.wood_table_diff,coachCloth:texset.snow_02_diff,coachFine:texset.snow_02_nor_gl,platformLights:nearestLight});
 sh.vertexShader="varying vec3 saloonP,eyeC,localN,cutP,dimC,normalP;varying float work,passing,coachNo;uniform vec4 platformLights[6];\n"+sh.vertexShader
 .replace("#include <beginnormal_vertex>",`
  #include <beginnormal_vertex>
  dimC=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
  work=uv.x>2.?uv.x:0.;
  if(work==3.)objectNormal*=dimC;
  ${stockAxes}
  coachNo=-yawC/.195;
  normalP=normalize(rollLocal*mat3(instanceMatrix)*(objectNormal/(dimC*dimC)));`)
 .replace("#include <begin_vertex>",`
  #include <begin_vertex>
  if(work==3.){
   float b=min(.011,min(min(dimC.x,dimC.y),dimC.z)*.18);
   transformed=(sign(position)*(.5*dimC-b)+normal*b)/dimC;
  }
  localN=normal;cutP=transformed*dimC;
  vec4 pt=instanceMatrix*vec4(transformed,1.);
  saloonP=rollLocal*pt.xyz-vec3(0.,0.,33.);
  eyeC=rollLocal*((cameraPosition-(modelMatrix*pt).xyz)*mat3(modelMatrix));
  passing=0.;
  for(int j=0;j<6;j++){
    vec3 w=platformLights[j].xyz-(modelMatrix*pt).xyz;
    passing+=platformLights[j].w/(.72+dot(w,w));
  }
 `);
 sh.fragmentShader="varying vec3 saloonP,eyeC,localN,cutP,dimC,normalP;varying float work,passing,coachNo;uniform sampler2D coachWood,coachCloth,coachFine;\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
  vec3 P=saloonP,V=normalize(eyeC);
  vec3 N=normalize(normalP);
  vec2 st=abs(localN.y)>.59?cutP.xz:(abs(localN.z)>.59?cutP.xy:cutP.zy);
  if(dimC.y>max(dimC.x,dimC.z))st=st.yx;
  st+=dimC.xy*vec2(.783,1.148);
  float grain=texture2D(coachWood,st*vec2(.44,1.47)).r;
  float fiber=texture2D(coachCloth,st*2.15).r-.652;
  vec2 noise=texture2D(coachFine,st*4.).rg-.574;
  N=normalize(N+vec3(noise.x,noise.y,noise.x)*.173);
  vec3 albedo=diffuseColor.rgb;
  float inside=(1.-smoothstep(1.062,1.139,abs(P.z)))*(1.-smoothstep(2.69,2.804,abs(P.x)))*(1.-smoothstep(3.453,3.513,P.y));
  float cloth=1.-step(.5,abs(work-4.));
  float brass=step(.374,albedo.r)*(1.-cloth)*step(albedo.b,.216);
  float dx=P.x-1.85*clamp(floor(P.x/1.85+.5),-1.,1.);
  vec3 L=vec3(-dx,3.251-P.y,-P.z);
  float light=.606/(.706+dot(L,L));
  float incidence=max(0.,dot(N,normalize(L)));
  float spec=pow(max(0.,dot(reflect(-V,N),normalize(L))),mix(21.,59.,brass));
  float fr=pow(max(0.,1.-abs(dot(V,N))),3.);
  float headliner=smoothstep(3.347,3.446,P.y);
  vec3 c=mix(outgoingLight*vec3(.49,.55,.668),albedo*vec3(.248,.132,.076)+vec3(.012,.011,.017),inside);
  light*=1.-.48*headliner;
  c+=light*(.169+inside)*vec3(1.91,1.073,.519)*((.624+.718*incidence)*albedo+.022);
  // 灯光从窗洞下沿扫过帘子和椅背，矮墙挡住座下和过道。
  float passGlow=min(.841,passing)*(.16+.84*smoothstep(1.81,2.59,P.y));
  c+=vec3(.69,.384,.147)*passGlow*inside*(albedo+.052);
  vec3 q=cutP/max(dimC,vec3(.0001));
  float fold=step(.54,dimC.x)*cloth;
  float large=step(.193,max(dimC.x,dimC.y));
  vec2 panel=dimC.y>dimC.x?cutP.zy:cutP.zx;
  vec2 stitch=fold>.5?cutP.xy:panel;
  float dist=length(fwidth(stitch));
  float weft=cos(stitch.x*1431.)*sin(1686.*stitch.y)*(1.-smoothstep(.00071,.0026,dist));
  vec2 damask=abs(fract(stitch*vec2(11.,8.)+.5)-.5);
  float scroll=damask.x+.78*damask.y-.31-.036*sin(21.*damask.x);
  float leaf=1.-smoothstep(.019,.055,abs(scroll));
  float petal=(1.-smoothstep(.143,.208,damask.y+.49*damask.x))*(.4+.56*sin(damask.x*33.));
  float jacquard=1.+.218*leaf+.287*petal-.141*smoothstep(.18,.438,damask.x);
  jacquard+=.137*weft+.391*noise.x;
  jacquard=mix(jacquard,.87+.296*N.x+.116*N.z+.294*noise.x+.149*weft,fold);
  float coat=dimC.y>dimC.x?abs(q.x):abs(q.y);
  float piping=(1.-smoothstep(.026,.075,abs(coat-.561)))*(1.-smoothstep(.002,.017,dist));
  float wick=(1.-smoothstep(.012,.046,abs(coat-.473)));
  jacquard*=1.-.327*wick;
  float embroidery=(1.-smoothstep(.009,.026,abs(abs(q.y)-.694)))*(1.-large);
  c+=cloth*(1.-fold)*(vec3(.201,.109,.043)*piping+vec3(.136,.08,.017)*embroidery);
  float panelShade=1.-.317*(1.-smoothstep(.07,.224,abs(abs(P.z)-.94)))*(1.-smoothstep(2.184,2.449,P.y));
  c*=panelShade;
  c*=mix(.468+1.399*grain,(1.01+1.31*fiber)*jacquard,cloth);
  c+=vec3(1.,.71,.413)*(.016+.099*brass+.03*(1.-cloth))*(spec+fr)*(.395+.614*inside);
  c*=.51+.49*smoothstep(1.617,2.071,P.y);
  c*=1.-.42*inside*smoothstep(2.56,2.777,abs(P.x));
  // 木框靠墙的接缝、座垫和靠背的承压线、过道两旁椅脚的接触暗部。
  float ax=abs(P.x),az=abs(P.z);
  if(inside>.354&&P.y>3.341){
   float beam=min(abs(ax-.559),min(abs(ax-1.427),abs(ax-2.419)));
   float stain=length(L.xz);
   c*=1.-.49*headliner*(1.-smoothstep(.013,.136,beam));
   c*=1.-.48*headliner*(1.-smoothstep(.047,.398,stain));
   c*=1.-.539*headliner*smoothstep(.581,.953,az);
   c*=.962+.28*fiber+.137*noise.y;
  }
  if(inside>.354&&P.y>3.116&&P.y<3.337&&az<.282){
   float edge=1.-smoothstep(.002,.013,min(abs(P.y-3.258),abs(P.y-3.294)));
   float flute=.5+.5*cos(36.*atan(L.x,L.z));
   vec3 R=reflect(-V,N);
   float window=1.-smoothstep(.09,.43,abs(R.y+.124));
   c*=.633+.233*flute+.277*edge;
   c+=vec3(.145,.09,.049)*window*(.641+.62*flute);
  }
  if(inside>.354&&P.y<2.718){
   float row=min(2.,floor(ax+.5));
   float seatPresent=max(step(.51,row),step(0.,P.z));
   vec2 delta=vec2(ax-row,az-.657);
   float base=length(max(abs(delta)-vec2(.203,.247),vec2(0.)));
   c*=1.-.57*seatPresent*(1.-smoothstep(.02,.19,base))*(1.-smoothstep(1.693,1.736,P.y));
   float aft=abs(P.x-sign(P.x)*(row+.286));
   float seam=abs(P.y-2.061)+aft*.82;
   c*=1.-.462*seatPresent*cloth*large*(1.-smoothstep(.021,.13,seam));
   c*=1.-.33*seatPresent*cloth*(1.-smoothstep(.028,.117,abs(P.y-2.205)+abs(abs(delta.y)-.264)));
   // 三节车厢分别沿用实际座点。鞋底在朝向的前方，横向间距来自乘客的两踝。
   float first=1.-step(1.5,coachNo),last=step(2.5,coachNo);
   float left=step(P.x,0.);
   float which=mix(2.-left,1.+left,1.-max(first,last));
   float side=mix(first-.5,left-.5,1.-max(first,last));
   float present=(1.-last*(1.-left))*step(0.,P.z*side);
   vec2 foot=vec2(ax-which+.346,abs(delta.y)-.099);
   float sole=length(max(abs(foot)-vec2(.084,.028),vec2(0.)));
   float low=1.-smoothstep(1.692,1.736,P.y);
   c*=1.-present*low*(.526*(1.-smoothstep(.004,.069,sole))+.243*(1.-smoothstep(.026,.312,sole)));
   float seat=length(vec2((ax-which)*.729,delta.y));
   c*=1.-present*cloth*(1.-smoothstep(.131,.281,seat))*(1.-smoothstep(2.111,2.351,P.y))*.574;
   float below=1.-smoothstep(.031,.154,abs(abs(delta.y)-.282));
   c*=1.-.216*below*cloth*(1.-smoothstep(.017,.234,abs(P.y-2.119)));
  }
  if(work>4.5&&work<5.5)c=vec3(.22,.287,.459)*(.718+.281*N.y+.94*fiber);
  if(work>5.5){
   float line=abs(q.y-.17*q.x-.041*q.z);
   c*=.817+.385*smoothstep(.27,.341,line)+.11*cos(q.x*103.)+.18*noise.x;
   c*=1.-.61*(1.-smoothstep(.019,.051,abs(line-.38)));
  }
  outgoingLight=c;
  #include <opaque_fragment>`);
};
const saloonLights=basic(0xffffff);
saloonLights.customProgramCacheKey=()=>"dipped_opal";
saloonLights.onBeforeCompile=sh=>{
 sh.vertexShader="varying vec3 globePart;\n"+sh.vertexShader.replace("#include <begin_vertex>","#include <begin_vertex>\n globePart=position;");
 sh.fragmentShader="varying vec3 globePart;\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
  float radius=length(globePart.xz);
  float skirt=smoothstep(.082,.159,radius);
  float edge=smoothstep(-.051,-.024,globePart.y);
  float facet=.043*cos(32.*atan(globePart.x,globePart.z));
  outgoingLight*=mix(vec3(2.626,2.206,1.64),vec3(.829,.639,.412),skirt)*(.99+facet-.51*edge);
  #include <opaque_fragment>`);
};
const capPaint=new T.MeshLambertMaterial({side:T.DoubleSide}),bodyArch=new T.CircleGeometry(1,26,0,pi),typePlate=new T.PlaneGeometry(.543,.149);
const lampCase=lathe([[.031,.123],[.046,.121],[.052,.071],[.077,.045],[.157,.042],[.181,.033],[.201,.023],[.207,.024],[.211,.021],[.209,.016],[.206,.013],[.21,-.004],[.193,-.017],[.187,-.018],[.188,-.023],[.186,-.026],[.181,-.027],[.144,-.028]],36);
const lampBowl=lathe([[.001,-.118],[.056,-.11],[.094,-.097],[.127,-.074],[.156,-.041],[.158,-.023],[.141,-.011]],33);
const rideBoard=canvas(640,176,c=>{
 c.fillStyle="#17352e";c.fillRect(0,0,640,176);
 c.lineWidth=4;c.strokeStyle="#d5a55a";c.strokeRect(8,8,624,160);
 c.lineWidth=1.5;c.strokeRect(15,15,610,146);
 c.font='bold 63px Georgia,serif';c.fillStyle="#f1d7a1";c.textAlign="center";
 c.fillText("E V E R G R E E N",320,83,572);
 c.font='33px Georgia,serif';c.fillText("F I R S T    •    2 4",320,136);
});
rideBoard.anisotropy=4;
const stockPlate=basic(0xffffff,rideBoard);
function carriage(g,i){
 const paint=i%2?0x5c2125:0x174138,oak=0x724728,trim=0xab763f;
 const partC=(geo,c,x,y,z,w,h,d,rx=0,ry=0,rz=0)=>part(g,geo,c,x,y,z,w,h,d,rx,ry,rz,carriagePanel);
 const panel=(...a)=>partC(coachCore,...a);
 const bench=(...a)=>partC(coachSeat,...a);
 panel(0x744327,0,1.653,0,5.634,.069,2.192);
 panel(0xdcc399,0,3.503,0,5.637,.085,2.252);
 panel(0x55342b,0,1.692,0,5.321,.016,.703);
 for(let k of [-1,1])panel(0xb48152,0,1.703,k*.291,5.303,.011,.021);
 partC(coachRoof,0x241f26,0,3.49,0,5.904,.353,1.225);
 partC(coachSnow,snow,0,3.513,0,5.79,.35,1.213);
 for(let end of [-1,1]){
  panel(0x573624,end*2.759,2.578,0,.092,1.791,2.224);
  panel(0x713f25,end*2.698,2.536,0,.069,1.681,.718);
  panel(0x473121,end*2.811,2.536,0,.066,1.681,.718);
  panel(0x2e2621,end*2.851,2.669,0,.038,.667,.5);
  for(let y of [2.028,2.871]){
   panel(0x3e281d,end*2.656,y,0,.021,.523,.536);
   panel(0x744729,end*2.644,y,0,.017,.471,.494);
  }
  for(let s of [-1,1]){
   panel(0x3a221b,end*2.691,2.564,s*.36,.127,1.805,.065);
   panel(0x41302b,end*2.568,2.562,s*1.08,.291,1.843,.144);
   panel(0x3a201b,end*2.677,2.618,s*.732,.084,1.446,.463);
   panel(0x673523,end*2.634,2.618,s*.732,.014,1.38,.411);
  }
  panel(0x8d6136,end*2.624,2.381,end*.251,.035,.185,.072);
  partC(cyl,0xc28f4c,end*2.562,2.401,end*.249,.019,.124,.019,0,0,pi/2);
  panel(0xe4bc73,end*2.512,2.401,end*.192,.03,.028,.128);
  part(g,typePlate,0xffffff,end*2.629,2.812,0,1,1,1,0,-end*pi/2,0,stockPlate);
  panel(0x341e19,end*2.831,3.443,0,.202,.118,2.396);
  for(let s of [-1,1]){
   panel(0x906438,end*2.868,2.562,s*.364,.032,1.779,.026);
   panel(0x5c2f20,end*2.832,2.51,s*.936,.052,1.721,.074);
   panel(0x514029,end*2.885,2.22,s*.664,.038,.699,.039);
   for(let h of [1.891,2.562])panel(0x885927,end*2.862,h,s*.664,.136,.043,.039);
  }
  part(g,bodyArch,0x3b312e,end*2.939,3.486,0,1.223,.363,1,0,pi/2,0,capPaint);
 }
 for(let x of [-2.419,-1.427,-.559,.559,1.427,2.419])panel(0x865334,x,3.436,0,.067,.069,2.07);
 for(let s of [-1,1]){
  panel(paint,0,1.904,s*1.071,5.554,.517,.143);
  panel(paint,0,3.374,s*1.071,5.554,.275,.143);
  panel(0x291e23,0,3.479,s*1.162,5.876,.048,.121);
  panel(0x513821,0,3.452,s*1.188,5.856,.035,.063);

  panel(0x583522,0,3.235,s*1.071,5.553,.091,.194);
  panel(trim,0,2.169,s*1.071,5.555,.081,.245);
  panel(0x4c291d,0,2.116,s*.965,5.411,.067,.066);
  for(let h of [1.75,2.041,3.33,3.45])panel(0xc39a58,0,h,s*1.149,5.531,.02,.019);
  for(let j=-2;j<=2;j++){
   const margin=j===0?.564:.485,center=j===0?0:j+Math.sign(j)*.075;
   const inner=margin-.111;
   for(let k of [-1,1]){
    let xx=center+k*(margin-.043);
    panel(paint,xx,2.69,s*1.071,.113,.994,.147);
    panel(trim,center+(inner+.039)*k,2.69,s*1.071,.069,.995,.167);
    panel(oak,center+(inner+.011)*k,2.69,s*1.064,.034,.993,.122);
    partC(coachDrape,i===2?0x4a553d:0x77303c,center+k*(inner-.013),2.69,s*.958,1,.954,1);
    partC(velvetTie,0xa97b3e,center+k*(inner-.013),2.531,s*.958,.046,.041,.037);
    partC(cyl,0xbb9464,center+k*(inner-.064),2.524,s*.954,.011,.029,.011,0,0,pi*.5);
    panel(0xc6a15f,xx,1.893,s*1.154,.018,.247,.025);
   }
   panel(0x5d3420,center,2.996,s*1.081,2*inner,.047,.112);
   panel(0xb08050,center,3.095,s*1.081,.038,.188,.118);
   panel(0xb9874a,center,2.229,s*.997,2*inner,.032,.05);
   part(g,onePane,0xffffff,center,2.695,s*1.067,2*inner,.984,1,0,0,0,carriageGlass);
   if(j!==0||s>0){
    let dir=j>0?1:-1,back=j+dir*.342,z=s*.657;
    let cloth=i===2?0x2c5148:0x782d3a;
    bench(cloth,j,2.013,z,.307,.075,.279);
    panel(0x412719,j,1.841,z,.405,.314,.483);
    panel(oak,j,1.929,z,.563,.097,.592);
    bench(cloth,back,2.307,z,.064,.364,.281,0,0,-.118*dir);
    panel(0x633c26,back+.057*dir,2.302,z,.048,.674,.524,0,0,-.118*dir);
    panel(0x895f38,back+.039*dir,2.654,z,.104,.046,.585);
    bench(0xb2a181,back-.034*dir,2.554,z,.039,.079,.165,0,0,-.118*dir);
    for(let a of [-1,1]){
     panel(0x573019,j,2.233,z+a*.278,.69,.05,.063);
     panel(0x88502a,j-.017*dir,2.259,z+a*.278,.647,.023,.065);
     panel(0x744322,j-.231*dir,2.087,z+a*.278,.051,.281,.045,0,0,.155*dir);
     panel(0xa77841,j-.211*dir,1.978,z+a*.278,.063,.049,.057,0,0,.155*dir);
     partC(cyl,0xc69657,j-.211*dir,1.981,z+a*.31,.011,.013,.011,pi*.5);
     panel(0x8e602a,j-.247*dir,2.204,z+a*.278,.074,.029,.059);
    }
   }
  }
  partC(cyl,0xac824f,0,3.191,s*.683,.022,5.328,.022,0,0,pi/2);
  for(let x of [-2.45,-1.51,-.56,.56,1.51,2.45])partC(coachBow,0xa07138,x,2.943,0,1,1,1,0,s<0?pi:0);
  for(let j=0;j<6;j++)panel(0x5f3c25,0,3.169,s*(.734+j*.047),5.316,.016,.019);
  panel(0x67442d,0,3.447,s*.939,5.369,.062,.172);
 }
 for(let x of [-1.85,0,1.85]){
  partC(cyl,0x6c4323,x,3.389,0,.046,.216,.046);
  partC(lampCase,0xba8b4e,x,3.268,0,1,1,1);
  part(g,lampBowl,0xffe1ae,x,3.268,0,1,1,1,0,0,0,saloonLights);
  glow(g,x,3.173,0,.59,0xe99c67);
 }
 for(let s of [-1,1]){
  let x=s*1.791;
  panel(0x774328,x,3.284,s*.845,.493,.211,.244);
  for(let u of [-1,1])panel(0x42241c,x+u*.141,3.29,s*.845,.038,.226,.254);
  panel(0xbc8b42,x,3.309,s*.719,.067,.048,.032);
  panel(0x6b3620,x,3.407,s*.845,.167,.047,.032);
 }
