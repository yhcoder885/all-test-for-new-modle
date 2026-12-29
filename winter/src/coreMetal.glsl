varying vec3 P,N,local;
varying vec4 ink;
varying vec2 st;
varying float cavities;
uniform sampler2D micro,flakesAl,woodAl,woodN,labelMap,timberDiff,timberN;
uniform vec4 sources[6],panes[8],orient[8];
uniform float litTree;
float shininess(vec3 H,vec3 n,float a){
 float d=max(.0,dot(n,H)),k=max(.004,d*d*(a-1.)+1.);
 return min(67.,a/(3.14159*k*k));
}
void main(){
 vec3 n=normalize(N),E=normalize(cameraPosition-P),base=ink.rgb;
 float kind=ink.w;
 float range=length(cameraPosition-P);
 vec2 coord=vec2(local.x+.529*local.z,local.y-.733*local.z);
 vec3 grain=texture2D(micro,coord*4.31).xyz-.5;
 float lightness=texture2D(flakesAl,coord*.634+grain.xy*.041).g;
 float moss=texture2D(micro,coord*.713).x-.5;
 float pores=texture2D(flakesAl,coord*8.267).r;
 float rough=.335,metal=.058,topcoat=.031,bump=.279;
 float mixFine=1.-smoothstep(2.,6.3,range);
 bool rolled=abs(kind-14.)<.48;
 bool ice=abs(kind-3.)<.48||rolled;
 bool foil=abs(kind-1.)<.48;
 bool ferrous=abs(kind-2.)<.48;
 if(foil||ferrous){
  bump=foil?.218:.344;
  metal=foil?.872:.68;
  rough=(foil?.267:.425)+.17*(lightness-.602);
  float tarnish=smoothstep(.02,.19,moss+.094*(1.-pores));
  vec3 bronze=vec3(.15,.053,.016);
  base=mix(base,foil?vec3(.058,.106,.091):bronze,tarnish*(foil?.27:.37));
  base*=.832+.22*lightness;
  base*=.99+.076*sin(local.y*2784.+moss*5.)*(1.-smoothstep(.00043,.00194,fwidth(local.y)));
 }else if(ice){
  rough=.724;bump=1.1;
  base*=clamp(.71+.324*lightness+.15*pores+.46*grain.y,.59,1.259);
  topcoat=.019;
  if(rolled){
    vec2 chips=texture2D(micro,coord*.982+grain.xy*.004).rg-.5;
    float froze=smoothstep(.548,.814,lightness+.64*chips.x);
    vec3 crystals=texture2D(micro,coord*18.6).xyz-.5;
    grain.xy+=chips*.86+crystals.xy*(.829-.48*froze);
    base*=.858+.27*chips.x+.36*crystals.y+.184*pores;
    rough=.747-.278*froze;
    bump=1.31-.62*froze;
  }
 }else if(abs(kind-15.)<.42){
   // 双股羊毛，线圈两个斜面在折返处交错。超过像素覆盖范围的细纹逐渐退成底色。
   vec2 q=st*vec2(148.,197.);
   float row=floor(q.y);
   vec2 f=fract(q)-.5;
   float line=abs(f.x)-.204-.194*f.y;
   float strand=cos(10.*line);
   float tight=1.-smoothstep(.394,1.487,max(fwidth(q.x),fwidth(q.y)));
   float fibre=sin(85.*line+grain.x*11.)*(1.-smoothstep(.013,.134,fwidth(line)));
   base*=.804+.36*pores+.153*grain.y+.527*grain.x+tight*(.26*strand+.117*fibre);
   grain.xy+=vec2(-sign(f.x),f.y)*sin(10.*line)*tight*.23;
   bump=1.;topcoat=.012;rough=.823;metal=.0;
 }else if(abs(kind-16.)<.42){
   vec3 ring=texture2D(woodAl,st*.281).rgb;
   grain.xy+=.837*(texture2D(timberN,st).xy-.5);
   base*=clamp(.48+.82*ring+.977*grain.x,.41,1.38);
   bump=1.17;metal=.0;rough=.816;
 }else if(abs(kind-17.)<.42){
   float ring=sin(st.y*291.+.87*sin(st.x*18.85)+5.7*moss+1.79*grain.x+1.17*sin(221.*st.y));
   float mark=smoothstep(.29,.74,texture2D(micro,st*vec2(2.1,13.)).g);
   base*=.82+.26*pores-.19*smoothstep(.71,.99,ring)*mark+.273*grain.y;
   rough=.482;bump=.515;metal=.0;topcoat=.037;
 }else if(abs(kind-4.)<.4){
  base*=.75+.374*pores;
  rough=.78;bump=.55;metal=.0;
 }else if(abs(kind-5.)<.4){
  base*=texture2D(labelMap,st).rgb;
  rough=.226;bump=.043;metal=.0;
 }else if(abs(kind-6.)<.4){
  vec2 t=st;
  vec3 wood=texture2D(woodAl,t).rgb;
  vec3 scratches=texture2D(woodN,t+.005*grain.xy).rgb-.5;
  rough=.57-.11*clamp(moss+.77,0.,1.);
  grain+=scratches*.74;
  base*=clamp(wood*1.7+.272,.43,1.57);
  bump=.643;
 }else if(abs(kind-7.)<.41){
  grain.y-=.109*cos(st.x*77.+st.y*45.);
  bump=.68;rough=.81;
  base*=.74+.369*pores+.721*grain.y;
 }else if(kind>12.5&&kind<13.5){
  float yarn=3.*st.x-st.y;
  float strands=.5+.5*cos(yarn*6.2831853);
  float visible=1.-smoothstep(.06,.53,fwidth(yarn));
  float fibres=sin(yarn*61.+2.3*st.x+grain.x*1.783)*(1.-smoothstep(.003,.092,fwidth(yarn)));
  float marks=texture2D(micro,vec2(yarn*.82,st.y*.043)).x-.54;
  float bound=.7+.37*pow(clamp(strands,0.,1.),.541);
  base=base*vec3(.42,.391,.356)*clamp(.81+.19*pores+.641*grain.y+.713*marks+((strands-.5)*.627+.33*fibres)*visible,.283,1.598);
  base*=mix(1.,bound,visible);
  rough=.893;bump=1.04;topcoat=.009;
  grain.xy+=visible*(.17*vec2(strands,fibres)-.084);
 }else if(kind>9.5&&kind<12.5){
  // 板材沿轴向生长。沿切口可读出不同方向的纹理和年轮，临水部分干湿分界被盐霜打断。
  vec2 t=st;
  vec3 fib=texture2D(timberDiff,t).rgb;
  vec2 curl=texture2D(timberN,t).rg-.5;
  vec3 stripe=texture2D(woodAl,t*.883+vec2(.023,.414)).rgb;
  vec3 teak=.64*fib+.36*stripe;
  float grey=dot(teak,vec3(.31,.58,.11));
  float tide=1.-smoothstep(.04,.239,P.y-.196*moss+.026*(pores-.48));
  float deck=(1.-smoothstep(.046,.219,abs(P.y-.201)))*step(-11.87,P.x)*step(P.x,-8.64)*(1.-smoothstep(1.08,1.21,abs(P.z-1.95)));
  float wet=clamp(tide+.35*deck+.11*lightness+.21*grain.x,.0,1.);
  if(kind>11.5){
   float r=length(st*vec2(.966,1.18)+.008*grain.xy);
   float rings=sin(r*592.+1.77*moss)*(1.-smoothstep(.0023,.0075,fwidth(r)));
   base*=.765+.16*rings+.241*grain.y+.308*pores;
   curl*=.124;
  }else{
   vec3 lumber=clamp(mix(teak,vec3(grey),.49)*3.42,vec3(.443),vec3(1.58));
   float split=smoothstep(.023,.19,-curl.x+.44*moss+.18*grain.x);
   base*=lumber*(1.-split*.49);
  }
  base*=vec3(.762-.462*wet,.784-.392*wet,.809-.364*wet);
  rough=mix(.736,.259,wet);
  grain.xy+=curl*1.191;
  bump=.673;
  float windrow=smoothstep(.41,.855,abs(P.z-1.986)+.43*moss+.14*grain.x);
  float brushed=smoothstep(.634,.889,.784*lightness+.34*pores+.324*moss+.194*grain.y);
  float rim=clamp(.426*smoothstep(.82,1.,windrow)+windrow*brushed,0.,1.);
  rim*=deck*smoothstep(.073,.81,n.y)*smoothstep(.197,.206,P.y);
  base=mix(base,vec3(.757,.838,.956)*(.63+.42*pores),rim);
  rough+=.17*rim;
 }else if(kind>7.6){
  grain+=.6*(texture2D(woodN,coord*.68).xyz-.5);
  bump=1.13;rough=kind>8.5?.83:.571;
  base*=.55+.73*lightness+.74*grain.x;
 }else{
  // 潮湿铸漆的细小凹坑、积水线，油漆磨穿后露出深铁色。常摸区的漆保持温润。
  float lip=smoothstep(.08,.59,n.y)*smoothstep(.36,.88,lightness);
  float boot=1.-smoothstep(.12,.58,P.y-.89*moss);
  base*=1.+.35*moss+grain.y*.13-.32*boot;
  float chips=smoothstep(.102,.267,moss+(pores-.68)*.273+.037*boot);
  base=mix(base,vec3(.068,.046,.027),chips*.67);
  rough+=.29*chips-.069*lip-.101*smoothstep(.874,1.23,P.y);
  metal=.108;
 }
 rough=clamp(rough+.073*(.681-pores),.189,.97);
 vec3 bitan=normalize(vec3(.591,-.09,.66)+.64*n);
 n=normalize(n+bump*(grain.x*bitan+grain.y*cross(n,bitan))*(.48+.52*mixFine));
 float nv=clamp(dot(n,E),0.,1.);
 vec3 R=reflect(-E,n);
 float fresnel=pow(1.-nv,5.);
 vec3 env=streetIrradiance(P+.16*n);
 float access=clamp(.164+.912*env.x,.14,1.);
 float rad=dot(P.xz,P.xz);
 vec3 ambient=mix(vec3(.087,.118,.214),vec3(.364,.511,.748),.5+.5*n.y)*access;
 ambient+=vec3(1.,.479,.183)*(.075+env.y*.671+litTree*1.86/(1.+.29*rad));
 vec3 shine=mix(vec3(topcoat),base,metal);
 shine+=fresnel*(1.-shine)*(.844-.61*rough);
 vec3 sky=mix(vec3(.049,.067,.101),vec3(.176,.279,.494),smoothstep(-.26,.52,R.y));
 vec3 spec=shine*sky*(.46+.54*access);
 vec3 diffuse=base*(1.-.742*metal);
 vec3 light=ambient*diffuse;
 float a=max(.0031,rough*rough*rough*rough);
 for(int i=0;i<6;i++){
  vec3 v=sources[i].xyz-P;
  float rr=dot(v,v);
  vec3 l=v*inversesqrt(rr+.00012);
  float nd=clamp(dot(n,l),.0,1.);
  float fall=sources[i].w/(.57+rr)*(1.-smoothstep(19.,58.,rr));
  float ggx=shininess(normalize(l+E),n,a);
  vec3 sh=shine*ggx*(.28+.24*nd)/(1.+nv);
  light+=(diffuse*(.067+nd*1.15)+sh*nd)*vec3(1.,.581,.281)*fall;
 }
 // 真实窗框的方向、长宽和距离控制镜像亮条。粗糙表面上亮区展宽，峰值随之下降。
 for(int i=0;i<4;i++){
  vec3 v=panes[i].xyz-P;
  vec3 normal=vec3(orient[i].x,0.,orient[i].y);
  float t=dot(v,normal)/min(-.0012,dot(normal,R));
  vec3 q=R*t-v;
  float width=.025+rough*rough*.92*max(.05,t);
  vec2 delta=abs(vec2(dot(q,vec3(normal.z,0.,-normal.x)),q.y))-.456*orient[i].zw;
  float vis=(1.-smoothstep(-width,width,max(delta.x,delta.y)))*step(.0,t);
  float fall=panes[i].w/(.89+.42*dot(v,v));
  spec+=vec3(1.,.594,.277)*shine*vis*panes[i].w*1.36/(.81+2.09*width);
  light+=vec3(1.,.512,.196)*diffuse*fall*(.061+.39*max(.0,dot(normalize(v),n)));
 }
 vec3 moon=normalize(vec3(-.32,.44,-1.));
 float sun=clamp(dot(n,moon),.0,1.)*access;
 light+=(diffuse+shine*.63*shininess(normalize(E+moon),n,a))*sun*vec3(.115,.204,.371);
 if(ice){
  light+=base*vec3(.021,.042,.074)*fresnel;
  light+=.2*max(.0,dot(n,E))*smoothstep(.796,.89,pores)*mixFine;
 }
 if(abs(kind-15.)<.46||abs(kind-9.)<.45)light+=vec3(.034,.037,.052)*access*pow(1.-nv,3.);
 float soil=.564+.436*smoothstep(-.019,.235,P.y);
 gl_FragColor=vec4(max(vec3(.00063),soil*(light*cavities+spec*(.24+.76*cavities))),1.);
}
