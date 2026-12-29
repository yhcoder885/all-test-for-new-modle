// 两层固定相位的降雪。横向扰动取决于世界风带和种子，密度只改变权重，原有雪花不整批换位。
let flakes=[];
const trainRain={value:[new T.Vector4(),new T.Vector4(),new T.Vector4(),new T.Vector4()]};
function updatePrecipitation(){
 for(let i=0;i<4;i++){
  let a=cars[i].rotation.y,p=cars[i].position;
  trainRain.value[i].set(p.x,p.z,C(a),-S(a));
 }
}
for(let band=0;band<2;band++){
 let old=seed;
 seed=band?59117:736186;
 const n=band?4620:12520,position=new Float32Array(n*3),bias=new Float32Array(n*2);
 for(let i=0;i<3*n;i++)position[i]=rand();
 for(let i=0;i<2*n;i++)bias[i]=rand();
 seed=old;
 // 与旧版其余粒子和节日事件共用相同的随机序列
 for(let i=0;i<(band?3150:14700);i++)rand();
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.BufferAttribute(position,3));
 geo.setAttribute('bias',new T.BufferAttribute(bias,2));
 const mat=new T.ShaderMaterial({
  uniforms:{
    time:fireClock,px:{value:1},nearby:{value:band},weather:{value:1},
    foliage:pavements.weatherCover,
    skyGrid:pavements.irradiance,gridCafe:cafePower,sources:nearestLight,trainRain,
    userWind:{value:1}
  },
  depthWrite:false,transparent:true,
  vertexShader:ambientGL+`
  uniform sampler2D foliage;uniform vec4 sources[6],trainRain[4];
  uniform float time,px,nearby,weather,userWind;
  varying vec3 tint;varying vec3 ice;attribute vec2 bias;
  void main(){
   float span=nearby>.5?29.:104.;
   float phase=bias.x*6.283185,cycle=6.283185*bias.y;
   float clock=time;
   float drift=mix(.33,.95,bias.y)+.45*position.x;
   float y=mod(position.y*30.-clock*drift,30.);
   vec2 origin=position.xz*span;
   vec2 center=cameraPosition.xz*nearby;
   vec2 coord=mod(origin+vec2(.393,-.143)*clock-center,span)-span*.5+center;
   float storm=clamp(weather-1.,0.,1.);
   float gust=.57*sin(clock*.627+coord.x*.084+coord.y*.052)+.23*cos(coord.y*.263-clock*.335);
   vec2 wind=vec2(1.,-.38)*(.45+.69*y/24.+.69*storm)*gust;
   vec2 turn=vec2(cos(.877*clock+phase+y*.174),sin(.871*clock+cycle-y*.136));
   vec2 local=texture2D(foliage,clamp(coord/80.+.5,.0,1.)).rg;
   vec2 shelter=vec2(.5+.5*smoothstep(-.4,1.8,y-31.25*local.g));
   coord+=(wind*shelter+turn*(.12+.18*position.y+.195*storm))*userWind;
   vec3 q=vec3(coord.x,y,coord.y);
   float shadow=31.25*texture2D(foliage,clamp(coord/80.+.5,.0,1.)).r;
   shadow*=1.-smoothstep(38.6,40.,max(abs(q.x),abs(q.z)));
   for(int i=0;i<4;i++){
    vec2 o=q.xz-trainRain[i].xy,u=trainRain[i].zw;
    if(abs(dot(o,u))<2.666&&abs(dot(o,vec2(-u.y,u.x)))<1.216)shadow=max(shadow,3.734);
   }
   vec4 v=viewMatrix*vec4(q,1.);
   float d=max(.02,-v.z);
   float density=smoothstep(.00,.13,weather-.44*bias.y)*(.42+.58*smoothstep(.05,.92,weather));
   density*=smoothstep(-.12,.07,mix(.508,1.015,storm)-bias.y);
   density*=1.-smoothstep(47.,51.3,length(q.xz));
   if(nearby>.5)density*=(1.-smoothstep(9.,12.55,length(cameraPosition.xz-q.xz)))*smoothstep(.18,.65,d);
   else density*=smoothstep(.43,3.,d);
   density*=smoothstep(.014,.166,y-shadow)*(1.-smoothstep(25.,29.,y));
   density*=1.-smoothstep(50.8,54.48,length(q-vec3(0.,17.,0.)));
   gl_Position=projectionMatrix*v;
   if(density<=.0001||v.z>-.066){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;ice=vec3(0.);tint=vec3(0.);return;}
   vec3 field=streetIrradiance(q);
   float k=0.;
   for(int i=0;i<6;i++){
    vec3 delta=sources[i].xyz-q;
    float r=dot(delta,delta);
    k+=sources[i].w/(.41+r)*(1.-smoothstep(2.,15.,r));
   }
   float pin=.72+.28*abs(sin(clock*(1.6+.36*bias.y)+phase));
   tint=vec3(.344,.519,.814)*(.35+.65*field.r)+vec3(1.,.595,.293)*(.37*field.y+.83*k);
   float size=.006+.025*pow(bias.x,3.)+.004*storm;
   float coc=1.-smoothstep(.21,1.61,d);
   float points=px*size/d+.46;
   gl_PointSize=clamp(points+4.2*coc,1.,21.);
   ice=vec3(.63*density*pin*min(1.,points)*mix(1.,.42,coc)*(.88+storm*.42),phase+clock*(.38+bias.y),coc);
  }`,
  fragmentShader:`
  varying vec3 ice,tint;
  void main(){
   vec2 p=gl_PointCoord-.5;
   float r=length(p),angle=atan(p.y+.00001,p.x)+ice.y;
   float lobes=1.-.112*cos(angle*6.)*(1.-ice.z);
   float a=1.-smoothstep(.06,.481,r*lobes);
   gl_FragColor=vec4(tint,a*ice.x);
  }`
 });
 const m=new T.Points(geo,mat);m.frustumCulled=false;m.renderOrder=5;
 world.add(m);flakes.push(mat);
}
