uniform sampler2D field,roadFlux,cafePlate,trackTex,stoneAl,stoneN,stoneHeight,stoneArm,frostAl,frostN;
uniform float cafePower,treePower,elapsed,quality;
uniform vec4 lamps[6],win[8],dirWin[8];
uniform sampler2D slingShadow;uniform vec3 squareShade;
varying vec3 ws,coastNormal;
uniform float shore;
const vec3 warmLamp=vec3(1.,.501,.197);
const vec3 moonDir=vec3(-.28114,.38658,-.87859);
float sqr(float a){return a*a;}
float hashCell(vec2 p){
 vec3 v=fract(vec3(p.xyx)*vec3(.0713,.1937,.1271));
 v+=dot(v,v.zyx+31.17);return fract((v.x+v.y)*v.z);
}
// 近似法线分布积分的圆形光源。极细的水膜和压雪分开计算，粗糙度决定高光宽度。
float filmSpec(vec3 N,vec3 E,vec3 L,float alpha){
 float NoL=max(0.,dot(N,L)),NoV=max(.001,dot(N,E));
 vec3 H=normalize(E+L);
 float NoH=max(0.,dot(N,H)),VoH=clamp(dot(E,H),0.,1.);
 float a2=alpha*alpha;
 float D=a2/(3.14159265*sqr(1.+(a2-1.)*NoH*NoH));
 float F=.035+.965*pow(1.-VoH,5.);
 float G=.5/(NoV*(NoL*(1.-alpha)+alpha)+NoL*(NoV*(1.-alpha)+alpha)+.00001);
 return min(3.,D*F*G*NoL);
}
float terrain(vec2 u){
 vec3 st=texture2D(field,u).rgb;
 return st.r*.2-.075+(texture2D(trackTex,u).r-.5019607843)*st.g*.087;
}
/* @PRESS@ */
void main(){
 vec2 q=ws.xz;
 float radius=length(q);
 if(radius>51.19) discard;
 vec3 E=cameraPosition-ws;
 float d=length(E);E/=max(.001,d);
 float px=max(length(dFdx(q)),length(dFdy(q)));
 vec2 uv=q/64.+.5;
 float mapWeight=(1.-smoothstep(31.,32.,max(abs(q.x),abs(q.y))));
 vec3 st=mix(vec3(.46,.83,0.),texture2D(field,uv).rgb,mapWeight);
 float shoreW=shore*smoothstep(.027,.077,ws.y);
 st.gb=mix(st.gb,vec2(.83,0.),shoreW);
 vec3 light=mix(vec3(.72,.0,.2),texture2D(roadFlux,uv).rgb,mapWeight);
 float print=(texture2D(trackTex,uv).r-.5019607843)*mapWeight;

 vec2 cc=(q-vec2(4.,11.))/16.+.5;
 float cafe=sqr(texture2D(cafePlate,cc).r)*1.53846*cafePower*(1.-smoothstep(.45,.5,max(abs(cc.x-.5),abs(cc.y-.5))));
 float incidence=light.g*light.g*1.36986+cafe;
 float occl=light.r;
 float sun=light.b;
 vec2 k=vec2(.025/64.,0.);
 vec2 slopes=vec2(terrain(uv+k)-terrain(uv-k),terrain(uv+k.yx)-terrain(uv-k.yx))*20.*mapWeight;
 vec2 relief=slopes;
 pressedDetail(q,px,print,relief);
 slopes=mix(slopes,relief,clamp(st.g*2.13,0.,1.));
 float press=max(.0,-print);
 vec2 lightWind=texture2D(frostN,q*.134).rg-.5;
 vec3 dust=texture2D(frostAl,q*.36+lightWind*.049).rgb;
 vec2 granules=texture2D(frostN,q*.616+lightWind*.089).rg-.5;
 vec2 flake=texture2D(frostN,q*3.812).rg-.5;
 float micro=texture2D(frostAl,q*8.9).r;
 // 小尺度保留铲雪的碎边。深雪完全屏蔽砖缝，薄雪最先从石块的凸部磨掉。
 vec2 drift=q+lightWind*.081+.017*granules;
 vec2 pavementUV=vec2(.514,.51)*q+vec2(.033*sin(q.y*.677),.017*sin(q.x*.89));
 float cap=texture2D(stoneHeight,pavementUV).r;
 vec3 mixMask=texture2D(stoneArm,pavementUV).rgb;
 float wear=texture2D(frostAl,drift*.86).r-.675;
 float noiseV=lightWind.y*.48+granules.x*.715+flake.x*.59+wear*.71+(micro-.68)*.29;
 float broken=texture2D(frostN,q*.487+vec2(3.57,.12)).x-.586;
 float brush=texture2D(frostN,vec2(q.x*.78,q.y*.127)+.048*lightWind).y-.565;
 float toss=clamp(.37+.73*brush+.52*broken+.59*wear+.51*granules.y,.05,.77);
 float amount=st.b*.796+(cap-.5)*.551+noiseV-.092*st.g+press*(.33+.25*st.g)-.187*toss;
 // 水沿车辙和灰缝回流，车轮擦亮凸起的石面；正中的铲雪残脊断续相接。
 float highway=smoothstep(5.1,8.,q.y)*(1.-smoothstep(26.,30.,q.y));
 float divider=exp(-sqr((q.x+.17*sin(q.y*.51)+.23*granules.x)*1.7))*(.66+.41*sin(.61*q.y)+brush);
 float scuff=highway*(.28*divider-.08*smoothstep(.7,.97,abs(q.x)));
 amount-=scuff;

 float pave=smoothstep(.253,.47,amount)*(1.-smoothstep(.52,.68,st.g));
 pave*=smoothstep(.018,.224,st.b);
 float slush=smoothstep(.14,.524,amount)*(1.-smoothstep(.57,.77,amount))*(1.-smoothstep(.28,.61,st.g));
 float snowPack=1.-smoothstep(.09,.751,st.g);
 vec3 cRock=texture2D(stoneAl,pavementUV).rgb;
 cRock=mix(cRock*cRock,vec3(.191,.19,.21),.094)*mix(.39,.69,mixMask.r);
 float pool=clamp(1.-cap+.26*broken+.94*brush+slush*.23+press*.87,.0,1.);
 float damp=smoothstep(.16,.738,pool+.4*(1.-mixMask.g)+.12*st.b);

 damp*=mixMask.r;
 vec2 normMap=texture2D(stoneN,pavementUV).rg*2.-1.;
 vec2 rock=vec2(normMap.x,normMap.y)*(.65-.502*damp);
 vec2 granular=.72*lightWind+.697*granules+.37*flake;
 vec2 face=mix(granular,rock,pave);
 vec3 N=normalize(vec3(face.x-slopes.x,1.,face.y-slopes.y));
 if(shore>.5){
  vec2 r=relief-.895*slopes;
  N=normalize(coastNormal+vec3(face.x-r.x,0.,face.y-r.y));
 }
 float clear=clamp(1.-slush-.56*press,0.,1.);
 float snowTone=clamp(.91+.468*(dust.g-.61)+.148*(micro-.61),.64,1.13);
 vec3 albedo=mix(vec3(.784,.85,.968),vec3(.428,.495,.583),.67*snowPack+slush*.22)*snowTone;
 albedo*=1.+max(0.,print)*.94;
 albedo=mix(albedo,cRock*(1.-.44*damp),pave);
 float heel=1.-press*st.g*.92;
 float scattering=.32+.68*max(0.,dot(N,moonDir));
 vec3 environment=vec3(.218,.337,.546)*(.094+.906*pow(occl,1.78))*(.54+.31*N.y+.17*dot(N,normalize(vec3(-.68,.43,-.25))));
 environment*=1.+.71*(wear+.19*lightWind.y)+.30*(micro-.64);

 environment+=vec3(.227,.298,.414)*sun*scattering;
 vec3 diffuse=albedo*environment;
 if(shore>.5){
   vec2 water=ws.xz+vec2(17.,0.);
   float shoreIce=1.-smoothstep(.043,.127,ws.y+.022*noiseV);
   shoreIce*=1.-smoothstep(.981,1.022,length(water/vec2(8.,6.)));
   diffuse=mix(diffuse,diffuse*vec3(.34,.52,.67)+vec3(.024,.052,.078)*pow(1.-max(0.,dot(N,E)),2.),shoreIce);
 }
 vec3 lights=vec3(0.);
 float direct=.897*incidence;
 float rough=mix(.48,clamp(.163+.16*mixMask.g-.236*damp,.074,.41),pave);
 float wet=clamp(pave*damp*1.078+.277*slush+press*.233,0.,1.);
 vec3 R=reflect(-E,N);
 // 当视点移动时只重算高光和凹凸变化。照度与遮挡从实际光源和静态场景离线积分。
 float slopeI=0.;
 for(int j=0;j<6;j++){
  vec3 dir=lamps[j].xyz-ws;
  float rr=dot(dir,dir)+.042;
  vec3 L=dir*inversesqrt(rr);
  float power=lamps[j].w/(.38+rr);
  slopeI+=power*(max(0.,dot(N,L))-L.y);
  float spec=filmSpec(N,E,L,rough)*(.18+4.58*wet);
  lights+=vec3(1.,.563,.242)*spec*power*smoothstep(.006,.114,incidence);
 }
 if(pave>.02||slush>.11){
  for(int i=0;i<6;i++){
   vec3 r=win[i].xyz-ws;
   float rr=dot(r,r);
   float dp=-dot(dirWin[i].xy,r.xz);
   float power=win[i].w*smoothstep(0.,.43,dp)/(.73+rr);
   vec3 L=r*inversesqrt(max(.014,rr));
   lights+=vec3(1.,.543,.218)*2.77*wet*power*filmSpec(N,E,L,rough+.08);
  }
  float sheen=(.047+.76*pow(1.-max(.0,dot(N,E)),4.));
  vec3 sky=mix(vec3(.022,.026,.034),vec3(.107,.182,.307),smoothstep(-.13,.362,R.y));
  lights+=sky*wet*(.28+sheen*1.06)*(.22+.78*occl);
 }
 diffuse+=albedo*warmLamp*max(.0,direct+.39*slopeI*smoothstep(.018,.105,direct));
 if(radius<16.){
  vec3 treeGlow=vec3(.0,3.14,.0)-ws;
  float s=treePower/(1.+.174*dot(treeGlow,treeGlow));
  vec3 L=normalize(treeGlow);
  diffuse+=albedo*vec3(1.,.544,.225)*s*(.36+.84*max(dot(N,L),0.));
  lights+=vec3(1.,.588,.237)*s*wet*filmSpec(N,E,L,.257)*1.71;
 }
 // 雪晶固定在世界中。按像素足迹预滤，投影小于一个像素后过渡到连续的润泽。
 float glint=pow(max(0.,dot(normalize(E+moonDir),N)),92.);
 float sparkle=0.;
 if(px<.014&&pave<.82){
  vec2 g=q*53.;
  float seed=hashCell(floor(g));
  vec2 shift=fract(vec2(seed*79.,seed*29.));
  float sz=.034+min(.28,px*34.);
  float delta=length(fract(g)-.61*shift-.17);
  float sparkleMask=1.-smoothstep(.0,sz,delta);
  sparkle=sparkleMask*smoothstep(.923,.995,seed)*(.083+.349*sin(seed*211.+E.y*12.)*.5+.192)*(1.-smoothstep(.003,.014,px));
 }
 lights+=(sparkle*(.21+.54*sun+incidence)+.062*glint*sun)*vec3(.71,.898,1.)*(1.-pave)*clear;
 vec2 shadowUV=(q-squareShade.xy)*squareShade.z+.5;
 float groundShade=texture2D(slingShadow,clamp(shadowUV,.001,.999)).r;
 groundShade*=1.-smoothstep(.424,.499,max(abs(shadowUV.x-.5),abs(shadowUV.y-.5)));
 vec3 col=(diffuse*max(vec3(.15),1.-groundShade*vec3(.924,.874,.776))+lights*(1.-groundShade*.565))*max(.29,heel);
 col*=1.-.063*slush;
 col+=vec3(.011,.023,.046)*press*(1.-pave);
 gl_FragColor=vec4(max(col,.00001),1.-.768*wet);
}
