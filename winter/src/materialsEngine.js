// 锅炉珐琅、火箱和拉丝铜管。表层磨损跟随机件局部坐标。
// 环境高光保留冷天光和近场暖光，给深色漆面留出暗部层次。
const enginePaint=new T.MeshLambertMaterial();
const rollingPhase={value:new T.Vector2(1,0)};
function markTyre(g){
 const uv=g.attributes.uv;
 for(let i=0;i<uv.count;i++)uv.setX(i,-2);
 return g;
}
enginePaint.customProgramCacheKey=()=>"engine_coat";
enginePaint.onBeforeCompile=sh=>{
 Object.assign(sh.uniforms,{shale:texset.snow_02_diff,dimple:texset.snow_02_nor_gl,nearbyFire:nearestLight,wheelSpin:rollingPhase});
 sh.vertexShader="varying vec3 engineP,sourceP;uniform vec2 wheelSpin;\n"+sh.vertexShader.replace("#include <beginnormal_vertex>",`
  #include <beginnormal_vertex>
  vec3 ironSize=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
  if(uv.x>2.5)objectNormal*=ironSize;
 `).replace("#include <begin_vertex>",`
  #include <begin_vertex>
  if(uv.x>2.5){
   float b=min(.018,min(ironSize.y,min(ironSize.x,ironSize.z))*.21);
   transformed=(sign(position)*(.5*ironSize-b)+normal*b)/ironSize;
  }
  engineP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
  sourceP=transformed*ironSize+ironSize.yzx*.317;
  if(uv.x< -1.5){
   float s=wheelSpin.y*sign(instanceMatrix[1].z),c=wheelSpin.x;
   sourceP.xz=mat2(c,s,-s,c)*transformed.xz+ironSize.yz*.317;
  }
 `);
 sh.fragmentShader="varying vec3 engineP,sourceP;uniform sampler2D shale,dimple;uniform vec4 nearbyFire[6];\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
  vec3 P=engineP,N=normalize(inverseTransformDirection(normal,viewMatrix)),V=normalize(cameraPosition-P);
  vec3 paint=diffuseColor.rgb;
  float brass=smoothstep(.088,.462,paint.r-paint.g)*smoothstep(.07,.18,paint.g);
  float blackened=1.-smoothstep(.007,.033,max(max(paint.x,paint.y),paint.z));
  float carriage=smoothstep(1.41,1.527,P.y),hot=smoothstep(3.47,4.137,P.y);
  vec2 coord=vec2(sourceP.x+sourceP.z*.617,sourceP.y+.36*sourceP.z);
  float chip=texture2D(shale,coord*1.434).r-.647;
  vec2 peel=texture2D(dimple,coord*3.028).rg-.576;
  float oxide=texture2D(shale,coord*.47).r-.647;
  float finish=clamp(.5+.77*chip+1.18*oxide+.19*peel.y,.0,1.);
  N=normalize(N+vec3(peel.x,peel.y,peel.y)*(.152-.068*brass+.075*blackened));
  vec3 R=reflect(-V,N);
  float edge=pow(max(0.,1.-abs(dot(N,V))),3.);
  float sky=smoothstep(-.48,.68,R.y);
  float silver=exp(-abs(R.y-.185)*9.64);
  vec3 tint=mix(vec3(.488,.547,.663),vec3(.918,.557,.231),brass);
  vec3 glaze=vec3(.051,.066,.106)*(.31+.76*sky)+vec3(.235,.252,.308)*silver;
  vec3 base=outgoingLight*vec3(.52,.57,.724)+paint*vec3(.19,.175,.127);
  base+=vec3(.167,.095,.06)*exp(-abs(dot(R,normalize(vec3(.371,.297,.719)))-1.)*24.)*(1.+.38*brass);
  float recess=1.-.42*(1.-smoothstep(.072,.178,abs(P.y-1.219)));
  base*=recess;
  base+=tint*glaze*(.634+.921*brass+1.21*edge)*(.43+.92*finish);
  for(int k=0;k<6;k++){
   vec3 L=nearbyFire[k].xyz-P;
   float d=dot(L,L);L*=inversesqrt(d+.002);
   float radiance=nearbyFire[k].w/(.48+d);
   float spec=pow(max(0.,dot(L,R)),mix(23.,61.,brass));
   base+=vec3(1.,.499,.18)*radiance*((.68+.911*brass)*spec+paint*max(.0,dot(N,L)));
  }
  outgoingLight=base*(.75+.25*carriage)*(.93+.74*oxide+.81*chip)*(1.-.19*hot);
  #include <opaque_fragment>`);
};
const machineBox=(g,c,x,y,z,w,h,d,rx=0,ry=0,rz=0,m=enginePaint)=>part(g,m===carriageGlass?onePane:coachCore,c,x,y,z,w,h,d,rx,ry,rz,m);
const machinePart=(g,t,c,x,y,z,w,h,d,rx=0,ry=0,rz=0,m=enginePaint)=>part(g,t,c,x,y,z,w,h,d,rx,ry,rz,m===castMetal?enginePaint:m);
const machineDisc=(g,c,x,y,z,r,h,t=vessel,m=enginePaint)=>machinePart(g,t,c,x,y,z,r,h,r,0,0,0,m);
const machineOrb=(g,c,x,y,z,w,h=w,d=w,m=enginePaint)=>machinePart(g,ceramic,c,x,y,z,w,h,d,0,0,0,m);
const valveDials=[16,8].map(maxScale=>{
 let dial=canvas(384,384,c=>{
  let wash=c.createRadialGradient(182,161,123,192,191,196);
  wash.addColorStop(0,'#e7d6b1');wash.addColorStop(.81,'#c5a668');wash.addColorStop(1,'#422416');
  c.fillStyle=wash;c.fillRect(0,0,384,384);c.translate(192,192);
  c.textAlign='center';c.textBaseline='middle';
  for(let k=0;k<=40;k++){
   let a=-2.263+k*.11315;
   c.fillStyle=k>34?'#ae2a23':'#241c18';
   c.save();c.rotate(a);c.fillRect(-2,-168,4,k%5===0?27:13);c.restore();
   if(k%5===0){c.font='bold 28px Georgia,serif';c.fillText(String(k*maxScale/40),119*S(a),-119*C(a));}
  }
  c.fillStyle='#503924';c.font='20px Georgia,serif';c.fillText('bar',0,-63);
  c.font='bold 23px Georgia,serif';c.fillText(maxScale===16?'STEAM':'AIR',0,67);c.fillText('24',0,98);
  c.rotate(maxScale===16?1.186:.571);
  c.fillStyle='#8d3023';c.beginPath();c.moveTo(0,-157);c.lineTo(-8,48);c.lineTo(8,48);c.closePath();c.fill();
  c.fillStyle='#2f201b';c.beginPath();c.arc(0,0,14,0,tau);c.fill();
 });
 return basic(0xe5dcc9,dial);
});
const railwayBadge=canvas(416,224,c=>{
 c.fillStyle='#311d17';c.fillRect(0,0,416,224);c.fillStyle='#f4d995';
 c.font='bold 178px Georgia,serif';c.textAlign='center';c.fillText("24",208,166);
 c.lineWidth=8;c.strokeStyle='#b48753';c.strokeRect(6,6,404,212);
 c.lineWidth=3;c.strokeRect(16,15,384,194);
});
const enamelBadge=basic(0xbe9f7a,railwayBadge);
const engineFlue=lathe([[.21,0],[.346,0],[.369,.046],[.364,.091],[.297,.123],[.254,.214],[.249,.54],[.298,.737],[.335,.874],[.383,.932],[.389,.982],[.362,1.023],[.281,1.026],[.269,.914],[.197,.183],[.21,0]],33);
const steamDome=lathe([[.15,0],[.289,.012],[.302,.049],[.267,.075],[.231,.098],[.226,.28],[.217,.329],[.183,.375],[.134,.406],[.062,.423],[.01,.425]],22);
const engineCap=lathe([[.001,-.028],[.636,-.029],[.667,-.017],[.686,.004],[.681,.019],[.549,.082],[.385,.119],[.188,.138],[.001,.143]],38);
const cabLightCase=lathe([[.01,-.38],[.197,-.346],[.243,-.311],[.264,-.211],[.265,-.131],[.285,-.084],[.284,-.039],[.255,-.024],[.237,-.024]],26);
const cabGlass=lathe([[.237,-.036],[.221,-.011],[.197,.006],[.144,.017],[.093,.025],[.001,.029]],27);
const markerLight=new T.ShaderMaterial({
 vertexShader:`varying vec3 N,V;void main(){
  vec4 p=modelMatrix*instanceMatrix*vec4(position,1.);
  V=cameraPosition-p.xyz;N=mat3(modelMatrix)*mat3(instanceMatrix)*normal;
  gl_Position=projectionMatrix*viewMatrix*p;
 }`,
 fragmentShader:`varying vec3 N,V;void main(){
  float facing=abs(dot(normalize(N),normalize(V)));
  gl_FragColor=vec4(mix(vec3(.428,.216,.091),vec3(2.08,1.532,.681),pow(facing,1.37)),1.);
 }`
});
function engineer(g){
 const bolt=0xbc8647,iron=0x2d292d,spray=0x7d2026;
 const turn=(shape,c,x,y,z,a=0)=>machinePart(g,shape,c,x,y,z,1,1,1,0,0,a);
 const pipe=(ps,width,c)=>{
   let path=new T.CatmullRomCurve3(ps.map(p=>V(...p)));
   turn(new T.TubeGeometry(path,Math.max(7,ps.length*4),width,8),c,0,0,0);
 };
 const xPart=(x,y,z,r,l,c)=>machinePart(g,turnedWheel,c,x,y,z,r,l,r,0,0,pi/2);
 // 烟箱门弧面、门圈、横闩和手轮
 turn(engineCap,0x202328,2.668,2.314,0,-pi*.5);
 xPart(2.671,2.314,0,.731,.041,0x292225);
 xPart(2.842,2.314,0,.121,.117,0x443732);
 xPart(2.929,2.314,0,.046,.088,bolt);
 const hand=new T.TorusGeometry(.158,.018,6,23);
 machinePart(g,hand,0x352919,2.921,2.314,0,1,1,1,0,pi*.5);
 for(let k=0;k<3;k++)machineBox(g,0x403223,2.921,2.314,0,.023,.328,.022,k*pi/3);
 for(let k=0;k<12;k++){
  let a=k*tau/12;
  xPart(2.674,2.311+.746*S(a),.746*C(a),.032,.076,0x8a6644);
  if(k%2===0){
   machineBox(g,0x493a31,2.703,2.311+.683*S(a),.683*C(a),.05,.061,.175,-a);
   xPart(2.732,2.311+.677*S(a),.677*C(a),.026,.059,0x8d7354);
  }
 }
 for(let y of [2.094,2.532]){
  machineBox(g,iron,2.739,y,-.563,.106,.059,.434);
  machineDisc(g,bolt,2.717,y,-.714,.045,.127);
 }
 // 车灯、导线与支承架，烟道内壁和两只蒸汽罩。
 turn(cabLightCase,iron,2.913,3.116,0,-pi/2);
 machinePart(g,cabGlass,0xffffff,2.913,3.116,0,1,1,1,0,0,-pi/2,markerLight);
 xPart(2.829,3.116,0,.289,.026,bolt);
 for(let s of [-1,1])machineBox(g,iron,2.65,3.113,s*.266,.371,.071,.069);
 machineBox(g,iron,2.564,3.11,0,.105,.108,.674);
 machineDisc(g,bolt,2.705,3.366,0,.094,.102);
 machineDisc(g,iron,2.705,3.419,0,.118,.021);
 turn(engineFlue,0x29252a,1.935,3.089,0);
 machineDisc(g,0x0a0809,1.935,3.384,0,.219,.021);
 for(let [y,r] of [[3.254,.289],[3.942,.349],[4.052,.393]])turn(lathe([[r-.024,-.014],[r,-.014],[r+.003,-.006],[r+.003,.007],[r,.014],[r-.024,.014]],34),bolt,1.935,y,0);
 for(let x of [-.436,.74]){
  turn(steamDome,0x956232,x,3.084,0);
  machineDisc(g,0xce9a54,x,3.174,0,.263,.029,turnedWheel);
 }
 // 司炉台钢板、压力表和阀轮
 machineBox(g,iron,-1.264,2.753,0,.097,.637,1.465);
 machineBox(g,0x92542a,-1.337,2.507,0,.161,.126,1.51);
 machineBox(g,0x322726,-1.187,3.219,0,.168,.468,1.391);
 for(let x of [-2.61,-1.76])machineBox(g,0x30242a,x,3.615,0,.093,.064,2.205);
 for(let s of [-1,1]){
  for(let j=0;j<3;j++)machineBox(g,0x362329,-1.124,2.503+j*.489,s*.942,.153,.056,.442);
  machineBox(g,0x5b4434,-1.123,3.041,s*1.131,.129,1.047,.072);
  xPart(2.974,.82,s*1.098,.151,.033,0x3d3230);
  xPart(3.004,.82,s*1.098,.042,.048,bolt);
  for(let k=0;k<8;k++){
   let a=k*tau/8;
   xPart(2.97,.82+.18*C(a),s*1.098+.18*S(a),.014,.044,bolt);
  }
  // 锅炉两侧给水箱，包边与注水口低于蒸汽管和扶手。
  machineBox(g,0x173437,.38,1.762,s*.757,2.696,.272,.558);
  machineBox(g,0x8d583c,.38,1.891,s*.989,2.716,.024,.139);
  machineBox(g,0x412421,.38,1.684,s*1.031,2.691,.038,.043);
  for(let x of [-.902,-.315,.298,.93,1.663]){
   machineBox(g,0x775532,x,1.792,s*1.045,.036,.218,.018);
   for(let h of [1.727,1.854])machinePart(g,turnedWheel,bolt,x,h,s*1.059,.015,.017,.015,pi/2);
  }
  machineDisc(g,0x553829,1.024,1.896,s*.982,.085,.047,turnedWheel);
  machineDisc(g,0xb99153,1.024,1.925,s*.982,.093,.022,turnedWheel);
  machineBox(g,0x38201c,1.024,1.949,s*.982,.096,.034,.024);
 }
 // 驾驶台内侧两块压力表和阀轮
 for(let s of [-1,1]){
  xPart(-1.235,3.269,s*.314,.115,.131,bolt);
  mesh(g,new T.CircleGeometry(.094,32),valveDials[s>0?1:0],-1.307,3.269,s*.314).rotation.y=-pi*.5;
  pipe([[-1.169,2.421,s*.637],[-1.349,2.661,s*.66],[-1.371,2.826,s*.325],[-1.244,3.226,s*.314]],.021,bolt);
  xPart(-1.321,2.827,s*.427,.036,.246,bolt);
  machinePart(g,hand,0x84282b,-1.468,2.827,s*.427,.54,.54,.54,0,pi*.5);
  for(let a of [-.64,.64])machineBox(g,bolt,-1.468,2.827,s*.427,.022,.169,.021,a);
  // 锅炉扶栏、回水管、开关和车头号码
  for(let x of [-.96,-.087,.74,1.619,2.449]){
   machinePart(g,cyl,bolt,x,2.518,s*.856,.024,.148,.024,pi*.5);
   machineOrb(g,0x99612f,x,2.519,s*.928,.044);
  }
  xPart(.742,2.519,s*.928,.024,3.457,0xb78c55);
  pipe([[-1.182,2.724,s*.635],[-.994,2.788,s*.689],[-.947,2.704,s*.731],[-.86,2.064,s*.843],[-.69,2.026,s*.899],[1.593,2.026,s*.899],[1.996,1.966,s*.924],[2.117,1.714,s*.951]],.056,0x995430);
  for(let x of [-.633,.42,1.482])xPart(x,2.026,s*.899,.069,.053,0x523322);
  pipe([[1.163,2.988,s*.353],[1.307,3.024,s*.551],[1.367,2.899,s*.691],[1.367,2.448,s*.873]],.029,bolt);
  machineBox(g,bolt,-1.97,2.027,s*1.105,.654,.376,.059);
  mesh(g,new T.PlaneGeometry(.631,.348),enamelBadge,-1.97,2.027,s*1.143).rotation.y=s<0?pi:0;
  // 缓冲器底座、承托杆和反光面
  xPart(3.024,1.352,s*.837,.152,.23,0x383237);
  xPart(3.167,1.352,s*.837,.219,.05,0x26242b);
  xPart(3.2,1.352,s*.837,.167,.018,0x634945);
  for(let j=0;j<6;j++){
   let z=s*(.087+j*.169);
   machineBox(g,j%2?spray:0x872731,3.146,.898,z,.045,1.038,.063,0,0,.36);
  }
  machineBox(g,0x2c2527,3.119,.894,s*1.062,.089,1.118,.105,0,0,.334);
  machineBox(g,0x392729,2.919,.719,s*.912,1.039,.086,.057,0,0,-.628);
 }
 machineBox(g,0x734134,3.153,.868,0,.044,.07,2.093);
 machineBox(g,0x28232a,3.33,.439,0,.168,.102,2.274);
 machineBox(g,0x815437,3.39,.447,0,.054,.021,2.288);
 // 车尾沿驾驶室外壁的短煤仓与落煤斜板，圆弧段仍给前车留有净空。
 machineBox(g,0x332831,-2.949,2.088,0,.223,.916,1.649);
 machineBox(g,0x5a2b23,-3.052,2.538,0,.072,.061,1.731);
 for(let j=0;j<26;j++){
  let z=.732*S(j*1.641),x=-2.959+.051*C(j*2.35);
  machinePart(g,ballastChip,0x231e24,x,2.532+.053*S(17*j),z,.062,.065,.082,j,j*.436);
 }
}
