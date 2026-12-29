// 吊架受冲击后，檐边的一小截松雪先沿原来的承托面滑出，越过滴水铜条才自由下落。
// 出发点按当前覆雪三角形的重心坐标求交。上层钟房和门头都使用其原有局部坐标。
const loosenedSnow=(()=>{
 const positions=[],dust=[],launch=[],takeoff=[];
 let seed=1207;
 const next=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)>>>8)/16777216;
 function startPoint(g,x,v,useY){
  let h=-1e8;
  const p=g.attributes.position,b=g.index.array,ordinate=useY?1:2;
  function uv(j,k){return p.array[3*b[j]+k];}
  for(let i=0;i<b.length;i+=3){
   let cx=uv(i,0),cv=uv(i,ordinate);
   let a=uv(i+1,0)-cx,d=uv(i+1,ordinate)-cv;
   let e=uv(i+2,0)-cx,f=uv(i+2,ordinate)-cv;
   let den=a*f-e*d;
   if(abs(den)<1e-8)continue;
   let u=((x-cx)*f-(v-cv)*e)/den;
   if(u<0||u>1)continue;
   let w=((v-cv)*a-(x-cx)*d)/den;
   if(w<0||u+w>1)continue;
   h=max(h,(1.-u-w)*uv(i,3-ordinate)+u*uv(i+1,3-ordinate)+w*uv(i+2,3-ordinate));
  }
  return h;
 }
 function strip(height,count,mid,width,delay){
  const high=height===2,low=height===0;
  let baseY=low?4.249:12.091,baseZ=low?2.976:2.699;
  let ledge=snowGeo(Math.floor((low?7.11:11.995)*107)%5);
  let baseX=low?.114:.124*C(11.995),W=low?1.473:4.761,D=low?.159:.271;
  for(let i=0;i<count;i++){
   let x=mid+width*(next()+next()-1),y,z;
   if(high){
    y=15.091+.067*next();z=startPoint(towerRoofSkin,x,y,true);
    if(z<2.84)continue;
   }else{
    z=baseZ+D*(.137+.148*next());
    y=baseY+(low?.086:.109)*startPoint(ledge,(x-baseX)/W,(z-baseZ)/D,false);
    if(y<baseY+.022)continue;
   }
   let loft=next(),cloud=loft>.882;
   let slip=(low?.089:.126)+.052*next();
   let size=cloud?.053+.171*next():.009+.037*loft*loft;
   let drag=low?1.62+loft:cloud?4.196:1.39+2.41*(1-loft);
   const later=delay+.14*next()+.094*abs(x-mid);
   positions.push(x,y,z);
   dust.push(later,size,(low?.718:1.112)+next()*(low?.36:.398),cloud?.136:.53+.432*next());
   launch.push((next()-.57)*(cloud?1.57:1.16),low?1.921+.14*next():.739+.531*next(),drag,slip);
   takeoff.push(low?4.243:high?14.984:12.109,low?3.181:high?3.113:2.947,cloud?1:0);
  }
 }
 strip(1,104,-1.212,.517,.021);
 strip(1,45,.726,.35,.096);
 strip(2,134,.917,.601,.249);
 strip(2,49,-.492,.247,.384);
 strip(0,58,-.236,.271,.054);
 const g=new T.BufferGeometry();
 for(let [key,a,k] of [['position',positions,3],['dust',dust,4],['launch',launch,4],['takeoff',takeoff,3]])
  g.setAttribute(key,new T.Float32BufferAttribute(a,k));
 g.boundingSphere=new T.Sphere(V(0,9,3.465),7.61);
 const pulse={value:0},pixels={value:440},gust={value:1};
 const m=new T.ShaderMaterial({
  transparent:true,depthWrite:false,
  uniforms:{pulse,pixels,gust},
  vertexShader:`attribute vec4 dust,launch;attribute vec3 takeoff;
  uniform float pulse,pixels,gust;
  varying vec4 tint;varying float cloudy;
  void main(){
    float age=pulse-dust.x;
    if(age<=0.||age>=dust.z){
      gl_PointSize=1.;gl_Position=vec4(-2.,-2.,2.,1.);tint=vec4(0.);cloudy=0.;return;
    }
    float t=max(0.,age-launch.w),slide=min(1.,age/launch.w);
    float drag=launch.z;
    float travel=(1.-exp(-drag*t))/drag;
    vec3 l=position;
    l.yz=mix(l.yz,takeoff.xy,slide*(1.74-.74*slide));
    l.z+=launch.y*travel;
    l.y-=9.81*(t-travel)/drag+.116*travel;
    l.x+=launch.x*travel+gust*(t-travel)*(.117+.163*launch.x)+.056*sin(7.*t+29.*position.x)*t;
    vec4 pos=modelViewMatrix*vec4(l,1.);
    gl_Position=projectionMatrix*pos;
    cloudy=takeoff.z;
    float dia=dust.y*(1.+cloudy*t*1.34)*pixels/max(.053,-pos.z);
    gl_PointSize=clamp(dia,1.,55.);
    float fade=smoothstep(.001,.043,age)*(1.-smoothstep(.458,.987,age/dust.z));
    fade*=min(1.,dia*dia)*smoothstep(.157,.68,-pos.z);
    vec3 dusk=vec3(.311,.434,.668);
    float warm=.736*exp(-1.13*abs(l.y-13.83))+.68*exp(-1.94*abs(l.y-9.94));
    float tumbling=.889+.156*cos(position.x*84.+age*12.31);
    tint=vec4((dusk+warm*vec3(1.,.63,.254))*tumbling,fade*dust.w);
  }`,
  fragmentShader:`varying vec4 tint;varying float cloudy;
  void main(){
   vec2 q=2.*gl_PointCoord-1.;
   float d=dot(q,q);
   if(d>=1.)discard;
   float alpha=mix(1.-smoothstep(.13,.79,d),pow(1.-d,3.76),cloudy);
   gl_FragColor=vec4(tint.rgb,tint.a*alpha);
  }`
 });
 const flakes=new T.Points(g,m);
 flakes.visible=false;flakes.renderOrder=-4;
 flakes.onBeforeRender=(renderer,scene,eye)=>{
  pixels.value=eye.userData.focal||innerHeight*ratio*eye.projectionMatrix.elements[5]*.5;
 };
 church.add(flakes);
 return function(age){
  flakes.visible=age>=0&&age<2.07;
  if(flakes.visible){
   pulse.value=age;gust.value=.71+.29*weatherBlend;
  }
 };
})();
