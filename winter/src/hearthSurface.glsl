uniform highp sampler2D walnut,heartwood,cambium,relief,fuzz,fibre,chisel,tableCast,enameled,damask,labelVoice;
uniform highp samplerCube cubeGlass;
uniform float clock,probing,hasBake;
varying vec3 P,N,loc;
varying vec4 dye,exposureMask;
varying vec2 st;
// 在同一块桌面上保留两个低对比杯底印与划痕。这些痕迹首先影响油层，然后才影响木色。
vec2 useMark(vec2 v){
 float d=abs(length((v-vec2(-22.35,68.3))*vec2(.97,1.02))-13.1);
 float e=abs(length(v-vec2(-24.61,69.71))-13.3);
 float rim=1.-smoothstep(.046,.59,min(d,e+.131));
 rim*=.37+.63*noise2(v*.24);
 vec2 p=mat2(.926,.377,-.377,.926)*v;
 float scratch=1.-smoothstep(.012,.137,abs(p.y-41.3-.352*sin(p.x*.13)));
 scratch*=smoothstep(-45.,-24.,p.x)*(1.-smoothstep(-13.,6.,p.x));
 vec2 q=mat2(.653,.758,-.758,.653)*v;
 float f=abs(q.y-59.+q.x*.17);
 scratch+=max(.0,1.-smoothstep(.008,.162,f))*(1.-smoothstep(3.,16.,abs(q.x-75.3)));
 return vec2(rim,scratch);
}
float fireFlux(){
 return .84+.089*sin(7.47*clock)+.072*sin(2.581*clock)+.032*sin(17.8*clock)+.047*cos(12.781*clock);
}
// 被木板或织物法线扰动的烛焰倒影。亮度按高光覆盖率滤波，随木纹起伏连续。
float lampSpec(vec3 n, vec3 l,vec3 v,float rough,float nv){
 vec3 halfsum=l+v;
 float h=dot(n,halfsum)*inversesqrt(max(.000001,dot(halfsum,halfsum)));
 float geom=.23+.42*max(.0,dot(n,l));
 return brdfHome(clamp(h,0.,1.),rough)*geom/(.33+.81*nv);
}
void main(){
 float n2=dot(N,N);
 vec3 normal=n2>.0001?N*inversesqrt(n2):vec3(0.,1.,0.);
 vec3 v=normalize(cameraPosition-P);
 vec3 n=faceforward(normal,-v,normal);
 int k=int(dye.w+.5);
 bool pillar=k>=6&&k<=11;
 bool metal=k==2||k==30||k==34;
 bool oil=k==0||k==1||k==24;
 bool top=k==0&&P.y> -12.19&&n.y>.64;
 bool cloth=k==13||k==16||k==23||k==25||k==28;
 vec4 castRays=exposureMask;
 float weight=1.;
 vec2 map=(P.xz+vec2(171.,114.))/vec2(342.,228.);
 if(top&&hasBake>.5)castRays=texture2D(tableCast,map);
 float ao=castRays.a;
 vec3 occ=castRays.rgb;
 // 转角、器脚和嵌口有不同幅度的接触暗部，窄于光照贴图的表面保留解析形状。
 if(top||k==23){
  float dr=length(P.xz);
  weight*=.33+.67*smoothstep(50.84,58.71,dr);
  for(int j=0;j<3;j++){
    float dr=length(P.xz-flameHome[j].xz);
    float rad=j==1?7.21:(j==0?6.33:4.99);
    weight*=.41+.59*smoothstep(rad-.56,rad+1.53,dr);
  }
 }
 ao*=weight;
 vec3 base=dye.rgb;
 vec2 mc=vec2(loc.x+.439*loc.y-.273*loc.z,loc.z-.849*loc.y-.317*loc.x);
 vec3 grain=texture2D(relief,mc*.084).rgb-.5;
 float fleck=texture2D(fuzz,mc*.315).r-.685;
 float rough=.516,conduct=.0,coat=.036,wrap=.016;
 vec3 self=vec3(0.);
 float baseR=length(loc.xz);
 if(oil){
   vec2 q=st;
   bool endface=st.x>3.9;
   if(k==1){
    q=vec2(loc.x+.047*loc.z,loc.y-.41*loc.z)*.00471+vec2(.389,.774);
    endface=false;
   }
   vec3 walnutSRGB=texture2D(walnut,q).rgb;
   float pupil=clamp(2.45*walnutSRGB.g,.061,1.9);
   vec2 details=(texture2D(heartwood,q).xy-.5);
   vec3 grainMask=texture2D(cambium,q).rgb;
   float waviness=details.g*2.;
   float medulla=sin(1.124*length(vec2(loc.z*.617+9.,loc.y+47.2))+waviness+grain.g*.394);
   float slope=k==1?abs(n.x):float(endface);
   float rings=smoothstep(.72,.961,medulla)*slope;
   vec2 use=vec2(0.);
   if(top)use=useMark(P.xz);
   float dyed=pow(pupil,2.61)*(.704+.157*grainMask.x);
   base*=dyed*(.913+.124*medulla*slope-.17*rings+.079*use.y-.068*use.x);
   rough=(k==0?.273:k==1?.234:.465)+.45*(grainMask.g-.553)+.092*use.x+.17*use.y+.089*slope;
   n=normalize(n+vec3(details.r,0.,details.g)*vec3(.44,.23,.79)+vec3(.012,.091,.021)*grain);
   coat=k==1?.075:.062;
   if(k==1&&baseR>49.){
     float cut=sin(loc.y*27.6+waviness*.32);
     rough+=cut*.016;
     n=normalize(n+vec3(.0,.012*cut,.0));
   }
 }else if(metal){
   float burned=fb(vec2(.073*loc.x+.34*loc.y,.107*loc.z-.054*loc.x));
   float salt=texture2D(relief,mc*.44).g-.5;
   float edge=sin(loc.y*31.34+salt*.63);
   float matte=smoothstep(.547,.897,burned+.136*salt+.072*grain.g);
   float detail=1.-smoothstep(.97,2.8,fwidth(loc.y)*28.);
   base*=.883+.211*burned+grain.x*.27+.019*edge*detail;
   base=mix(base,vec3(.063,.041,.019),.63*matte+.103*salt);
   conduct=.951-.45*matte;rough=.229+.226*matte+.12*salt+.019*detail*edge;
   if(k==30)rough+=.14;
   if(k==34)rough=.135;
   n=normalize(n+.117*grain+vec3(.0,.038*edge*detail,.0));
 }else if(k==4){
   float ink=texture2D(enameled,st).g;
   float leaf=smoothstep(.053,.673,ink);
   rough=mix(.224,.379,leaf);
   base=mix(base,vec3(.739,.396,.133),leaf);
   conduct=mix(.123,.856,leaf);
   coat=.065;
   n=normalize(n+.103*grain+vec3(.066,.022,.031)*(ink-texture2D(enameled,st+vec2(.00063,.0037)).g));
 }else if(pillar){
   bool pool=k>8;
   int j=k-(pool?9:6);
   vec3 d=flameHome[j].xyz-P;
   float opening=1.-smoothstep(2.11,10.37,d.y);
   float rim=opening*smoothstep(3.47,8.15,baseR);
   float scatter=exp(-max(.0,d.y-2.91)*.269);
   vec3 wax=mix(vec3(.163,.028,.002),vec3(.649,.183,.021),opening);
   float trap=noise2(vec2(loc.x-.491*loc.z,loc.y+.61*loc.z)*.416);
   base*=.637+.138*trap+.122*grain.g;
   rough=pool?.104:.489-.174*opening-.041*trap;
   ao=mix(ao,.91,.477+.341*opening);
   if(pool){
    float hot=min(1.,3.1/(.47+dot(d,d)));
    self=vec3(1.,.356,.053)*(.084+hot*1.364);
    coat=.069;
    n=normalize(n+.018*grain);
   }else{
    float flow=clamp(st.x,.0,1.);
    // 光先穿过熔池边缘。薄唇透光，堆起的蜡比邻近薄壁吸收更多。
    float through=exp(-1.247*flow);
    float wave=dot(normalize(d),n);
    float transmission=.233+.713*through+.394*rim*through;
    self=wax*scatter*transmission*(.827+.325*trap);
    float pits=texture2D(relief,mc*.571).g-.5;
    rough=.381-.094*opening-.143*flow+.097*pits;
    coat=.034+.026*flow;
    base*=.893+.19*flow+.284*pits;
    ao*=.71+.29*smoothstep(-.987,.47,n.y);
    n=normalize(n+vec3(.013,.028,.013)*pits);
    n=normalize(n+.067*grain);
    wrap=.271;
   }
   self*=flameHome[j].w;
 }else if(cloth){
   vec2 weave=(k==23?st:mc)*vec2(11.2,14.5);
   float q=cos(weave.x)*sin(weave.y+.673*sin(weave.x));
   float fill=1.-smoothstep(1.6,4.,max(fwidth(weave.x),fwidth(weave.y)));
   if(k==23){
    float strip=min(st.x,52.58-st.x);
    float gilt=1.-smoothstep(.08,.27,min(abs(strip-1.47),abs(strip-3.78)));
    float trim=abs(fract((st.y-.42)/3.29)-.5)+abs(strip-2.61)*.364;
    gilt+=1.-smoothstep(.164,.351,trim);
    float rib=abs(abs(st.y)-147.);
    gilt+=1.-smoothstep(.36,.613,min(rib,abs(rib-2.61)));
    float motif=texture2D(enameled,vec2(st.x/45.6+.071,(rib-3.78)*.154)).g;
    gilt+=motif*.78*step(3.78,rib)*(1.-step(9.98,rib));
    base=mix(base,vec3(.376,.191,.053),min(gilt,.91));
   }
   base*=.986+.23*q*fill+.38*fleck+.26*grain.r;
   n=normalize(n+.677*grain+.038*fill*vec3(-q,-q,q));
   rough=k==16?.387:.835;
   coat=k==16?.068:.016;
 }else if(k==14||k==21){
   n=normalize(n+.226*grain);
   base*=1.084+.38*fleck;
   coat=.032;wrap=k==14?.479:.062;
   rough=k==14?.421:.741;
   if(k==14){
     float vein=1.-smoothstep(.05,.192,abs(st.x));
     ao=.312+.688*ao;
     base*=1.61+.436*vein;
     self=base*vec3(.053,.131,.098);
   }
 }else if(k==5||k==32||k==33){
   float size=dot(grain,vec3(.171,.792,.164));
   n=normalize(n+grain*.452);
   base*=1.017+.271*fleck+.18*size;
   rough=k==33?.464:.752;coat=.021;
   if(k==5||k==33){
    float paperGrain=texture2D(chisel,mc*vec2(.239,.467)).g-.5;
    float fibre=texture2D(fuzz,vec2(loc.y*1.312+loc.z*.917,loc.x*.237+loc.z*.079)).g-.623;
    base*=.969+.306*fibre+.306*paperGrain;
    float inPlane=1.-abs(n.y);
    if(P.y> -11.83){
      ao=.093+.907*ao;
      base+=(.00127+.00746*dye.rgb)*inPlane;
    }
    n=normalize(n+vec3(.079,.074,.13)*paperGrain);
    rough+=.176*fibre+.213*paperGrain;
   }
   if(k==5&&loc.y<.89&&n.y>.41){
      vec2 axis=vec2(mc.x-.37*mc.y,mc.y+.37*mc.x);
      float fibreMask=texture2D(fuzz,axis*vec2(.164,.673)).r;
      base*=.793+.374*fibreMask;
      ao=.253+.747*ao;
      rough=.896;coat=.013;wrap=.167;
   }else if(k==32){
      float ink=texture2D(labelVoice,st).r;
      base*=.042+.958*ink;
      ao=.447+.553*ao;
   }else if(k==33){
      vec2 xy=vec2((loc.x-loc.z)*.0271,loc.y*.0374);
      float pigment=texture2D(damask,xy).r;
      float leaf=clamp((pigment-.315)*1.61,.0,1.);
      float bronze=smoothstep(.14,.99,leaf);
      base=mix(base,vec3(.731,.377,.119),.681*bronze);
      conduct=.48*bronze;rough-=.131*bronze;
      ao=.17+.83*ao;
   }
 }else if(k==15){
   // 冻果偏蜡质。微小浅斑凹入表皮，向光位能分辨干燥的哑区。
   vec2 pores=vec2(mc.x*.7+loc.z*.37,mc.y*.639-loc.y*.416);
   float age=noise2(pores*1.87);
   float stipple=smoothstep(.773,.939,noise2(pores*16.34));
   float cover=1.-smoothstep(.592,1.294,max(fwidth(pores.x),fwidth(pores.y))*14.);
   float skin=texture2D(relief,pores*.417).r-.5;
   n=normalize(n+.167*grain+.043*skin);
   base*=.826+.39*age+.273*fleck;
   base=mix(base,vec3(.521,.17,.082),.571*stipple*cover);
   rough=.209+.113*age+.077*skin+.113*stipple*cover;
   coat=.053;
   float align=pow(max(.0,dot(-n,v)),2.1);
   self=base*vec3(.054,.009,.007)*(.66+1.13*align);
   wrap=.368;
 }else if(k==12){
   base*=.492+.686*fleck;rough=.858;
 }else if(k==20||k==18){
   self=k==18?dye.rgb*4.63:vec3(1.41,.106,.007);
 }else{
   rough=k==22?.147:(k==26?.308:k==15?.212:.584);
   coat=(k==22||k==15)?.062:.034;
   if(k==26)wrap=.182;
   base*=1.+.263*grain.r+.241*fleck;
   n=normalize(n+.18*grain);
 }
 rough=clamp(rough,.127,.934);
 vec3 r=reflect(-v,n);
 float nv=clamp(dot(n,v),.0,1.);
 float edge=pow(1.-nv,5.);
 vec3 reflectance=mix(vec3(coat),base,conduct);
 vec3 spec=mix(reflectance,vec3(1.),edge*(.947-.56*rough));
 vec3 diffuse=base*(1.-.88*conduct);
 vec3 west=normalize(vec3(-323.,74.,-411.)-P);
 vec3 east=normalize(vec3(315.,96.,-499.)-P);
 vec3 lamp=normalize(vec3(292.,138.,414.)-P);
 float sky=.49+.51*n.y;
 vec3 ambient=mix(vec3(.071,.041,.026),vec3(.177,.139,.096),sky);
 ambient+=vec3(.239,.444,.912)*(.025+.172*max(.0,dot(n,east)));
 ambient+=vec3(.077,.137,.237)*max(.0,dot(n,normalize(vec3(-678.,339.,287.)-P)));
 ambient+=vec3(1.,.48,.166)*(.028+.162*(.16+.84*max(.0,dot(n,west)))*fireFlux());
 ambient+=vec3(.112,.061,.026)*(.35+.65*max(.0,dot(n,lamp)));
 ambient+=vec3(.054,.094,.215)*smoothstep(-.21,.79,n.y)*(1.-smoothstep(52.,89.,length(P.xz)));
 vec3 color=ambient*diffuse*ao;
 vec3 refl=vec3(0.);
 if(probing<.5){
   vec3 dir=apartment(P,r);
   vec3 film=textureCube(cubeGlass,dir,5.37*rough).rgb;
   if(top&&dot(P.xz,r.xz)<.0){
    // 油面上沿反射方向遇到的球座。木纹处镜面能量被分散。
    vec3 d=globeCenter-P;
    float t=dot(d,r);
    vec3 q=d-t*r;
    float rr=length(q);
    float spread=.84+rough*rough*max(.0,t);
    float ground=1.-smoothstep(54.-spread,54.+spread,rr);
    film=mix(film,vec3(.043,.082,.138)+vec3(.046,.02,.013)*max(.0,r.y),ground);
   }
   refl=film*spec*(.96-.645*rough)*(.21+.79*ao);
 }
 float fres=.36+.64*sky;
 color+=max(.0,dot(n,lamp))*spec*vec3(1.1,.62,.29)*lampSpec(n,lamp,v,rough+.21,nv)*.397*ao;
 for(int j=0;j<3;j++){
   vec3 d=flameHome[j].xyz-P;float rr=dot(d,d);
   vec3 l=d*inversesqrt(.0001+rr);
   float vis=occ[j];
   float hit=dot(n,l);
   float nd=clamp((hit+wrap)/(1.+wrap),0.,1.);
   float flicker=flameHome[j].w;
   float power=flicker*(.28+vis*.72)*min(2.03,574./(118.+rr));
   if(pillar&&(k==6+j||k==9+j)){
    nd*=.13;power*=.32;vis=max(vis,.84);
   }
   float h=lampSpec(n,l,v,rough,nv);
   vec3 reflection=spec*h*(.32+.68*vis);
   color+=(diffuse*(.069+vis*nd)+reflection*nd)*power*vec3(1.,.446,.158);
   if(rough<.59){
    float spread=rough*rough*(top?.936:.594)+.005;
    float filament=wickReflection(d,r,spread);
    refl+=spec*filament*flicker*vec3(1.,.478,.145)*(.21+vis*.787)*(.82-.77*rough);
   }
   if(k==22||k==15||k==26||cloth||k==14)color+=diffuse*power*max(.0,-hit)*wrap*(k==14?1.74:.382);
 }
 if(cloth)color+=vec3(.081,.058,.047)*edge*ao;
 if(k==20)color+=self*(.718+.276*fireFlux());else color+=self;
 vec3 result=color+refl;
 gl_FragColor=vec4(clamp(result,vec3(.00034),vec3(64.)),1.);
}
