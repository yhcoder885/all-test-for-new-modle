uniform sampler2D fibre,chisel,walnut,fuzz,relief,enameled;
uniform float clock;
varying vec3 P,N,loc;
varying vec4 dye,exposureMask;
varying vec2 st;
float logFire(){return .87+.109*sin(7.47*clock)+.069*cos(2.581*clock)+.047*sin(17.8*clock)+.04*cos(12.781*clock);}
vec3 lampLit(vec3 tint,vec3 d,vec3 n,float radius,float vis){
 float e=dot(d,d);
 float a=radius*radius;
 float wrap=clamp(dot(n,d)*inversesqrt(e+.237)*.76+.264,.039,1.);
 return tint*((.236+.764*vis)*wrap*a/(e+.27*a));
}
void main(){
 vec3 v=normalize(cameraPosition-P);
 vec3 n=N*inversesqrt(.000001+dot(N,N));n=faceforward(n,-v,n);
 int k=int(dye.w+.5);
 vec3 base=dye.rgb;
 float rough=.69,reflectance=.036;
 vec2 q=vec2(loc.x+.328*loc.z,loc.y-.682*loc.z+loc.x*.211);
 vec3 grain=texture2D(relief,q*.0283).rgb-.5;
 float ash=texture2D(fuzz,q*.0188).g;
 float fx=logFire();
 vec3 emissive=vec3(0.);
 vec3 fire=vec3(-345.,-16.,-366.)-P;
 vec3 sky=vec3(311.,112.,-482.)-P;
 vec3 rear=vec3(-407.,88.,473.)-P;
 vec3 reading=vec3(412.,82.,385.)-P;
 if(k==18){
    float flutter=.92+.087*cos(2.115*clock+.011*P.x+.04*P.z);
    float illuminate=1.96+1.39*max(.0,dot(n,v));
    emissive=base*illuminate*flutter;
 }else if(k==35){
    vec2 xy=vec2(P.z,P.y);
    float flux=fb(xy*.013)+.213*noise2(xy*.351);
    float dusk=.27+.73*smoothstep(228.,414.,P.y+15.*flux);
    float m=length(xy-vec2(183.,374.));
    emissive=vec3(.513,.759,1.23)*dusk*(.61+.47*flux)*(1.+.88*exp(-.007*m));
    base=vec3(.021,.044,.071);
 }else if(k==19){
    // 玻璃后远端的夜色；纵深不同的林木、低墙与窗面霜痕来自独立的空间层。
    float cloud=noise2(P.xy*.00516+clock*.007)+.27*noise2(P.xy*.026);
    float hill=57.+83.*noise2(vec2(P.x*.004,.467))+53.*noise2(vec2(P.x*.013,.411));
    vec3 haze=mix(vec3(.113,.219,.439),vec3(.012,.034,.105),smoothstep(.0,446.,P.y));
    haze*=.749+.34*cloud;
    float mountains=1.-smoothstep(hill-14.,hill+6.,P.y);
    emissive=mix(haze,vec3(.034,.079,.187),mountains*.77);
    emissive+=vec3(.094,.129,.146)*(1.-smoothstep(-73.,65.,P.y));
    base*=.08;
 }else if(k==31){
   // 窗台的凝露
   float drip=sin(P.x*.47+grain.r*3.314);
   float frost=smoothstep(.126,.573,grain.g+.163*(.5+drip));
   rough=.18+frost*.279;
   base=mix(base,vec3(.314,.358,.434),frost*.51);
 }else if(k==37||k==38){
   // 沿树皮生长方向的龟裂，横断面则按径向分布。距离越远，裂纹逐渐并入暗红的炭层。
   vec2 cell=st*vec2(13.,6.1);
   vec2 crack=abs(fract(cell+grain.xy*1.14+.36*fb(cell))-.5);
   float align=min(crack.x,crack.y*1.57+.097*smoothstep(.23,.68,fb(cell+.49)));
   float warm=(1.-smoothstep(.006,.063,align))*(.23+.697*noise2(q*.151));
   float oxidize=fb(cell*.357+.47*grain.xy);
   vec3 ember=vec3(.632,.061,.002);
   if(k==38){
     float r=length(st+vec2(.07,-.103))+.078*grain.x;
     float rr=r*68.+2.*grain.y;
     float ring=.71+.29*cos(rr)*(1.-smoothstep(1.,5.,fwidth(rr)));
     float dark=smoothstep(.46,.951,r);
     float split=abs(sin(3.*atan(st.y,st.x)+.21*r+.29*grain.y));
     base*=ring*(1.-.8*dark)*(.44+.56*smoothstep(.013,.071,split));
     emissive=vec3(1.,.237,.031)*fx*(.044+.088*oxidize)*ring;
     warm=(1.-smoothstep(.018,.058,split))*dark+.091*dark;
   }else{
     base=mix(base*.494,vec3(.173,.115,.077),smoothstep(.39,.753,oxidize+.19*grain.y));
     emissive=vec3(.082,.014,.002)*(.13+.81*oxidize);
   }
   emissive+=ember*warm*fx*smoothstep(.219,.831,oxidize+.12*grain.x);
   n=normalize(n+.531*grain);
   rough=.832;
 }else if(k==39){
   float ember=fb(q*.148+grain.xy*.48);
   float high=smoothstep(.36,.637,ember);
   base*=.172+.31*ash;
   emissive=vec3(.822,.071,.001)*high*high*fx;
   emissive+=vec3(1.12,.281,.043)*smoothstep(.669,.796,ember)*fx;
   rough=.767;
 }else if(k==20){
   float coal=fb(q*.18+vec2(.011,.086)*clock);
   float crack=1.-smoothstep(.06,.164,abs(coal-.49));
   emissive=vec3(1.72,.334,.021)*(.11+.89*crack)*fx;
   base*=.29;
 }else if(k==17||k==12||k==29){
   float brick=k==17?1.:.16;
   float grit=noise2(q*.083);
   base*=.958+.32*grain.r+.34*(grit-.352)*brick;
   n=normalize(n+brick*.673*grain);
   if(k==12)base*=.71+.216*ash;
   rough=.777;
 }else if(k==25||k==23||k==16||k==28||k==27){
   vec2 t=st*vec2(16.,9.);
   float thread=sin(q.x*2.52+.23)*sin(q.y*2.386)*max(0.,.97-fwidth(q.x)*.23);
   base*=.903+.321*grain.r+.233*thread;
   if(k==23){
    float edge=min(min(st.x,1.-st.x),min(st.y,1.-st.y));
    float band=smoothstep(.031,.041,edge)*(1.-smoothstep(.129,.147,edge));
    float pattern=texture2D(enameled,vec2((.5-abs(st.x-.5))*2.48,fract(st.y*8.))).g;
    base=mix(base,vec3(.671,.281,.056),.69*pattern*band);
    base*=.72+.269*sin(19.*t.x)*sin(62.*t.y);
   }
   if(k==25){
    float arc=.5+.5*cos(t.x*3.14+1.21*sin(t.y*2.88));
    base*=.923+.164*arc*arc;
   }
   n=normalize(n+.407*grain);
   rough=k==27?.351:.871;
   reflectance=k==27?.064:.013;
 }else if(k==2||k==3||k==30||k==22||k==15){
   n=normalize(n+grain*.256);
   reflectance=k==2?.53:k==3?.18:.063;rough=k==30?.45:.253;
 }else if(k==36){
   float powder=smoothstep(.382,.693,st.x+.208*grain.x+.13*grain.y+.124*n.y);
   vec3 shade=mix(vec3(.011,.021,.031),vec3(.092,.153,.228),powder);
   float high=smoothstep(6.,291.,P.y);
   emissive=shade*(.469+.684*st.y)*(.82+.233*high)+vec3(.007,.018,.043);
   base*=.233;reflectance=.0;
 }else if(k==14||k==21){
   base*=.48+.865*ash+.49*grain.r;
   if(k==21){
     vec3 d=texture2D(fibre,st*vec2(1.37,.261)).rgb;
     base*=.477+1.38*d;
   }
 }else{
   vec2 tx=st;
   if(k==1)tx=vec2(.46*loc.x+.53*loc.z,loc.y-.21*loc.z)*.0058;
   if(k==0)tx=vec2(.00169*P.z,.00169*P.x);
   float g=texture2D(walnut,tx).r;
   base*=clamp(g*g*4.81,.162,2.19);
   n=normalize(n+.21*grain);
   reflectance=.062;rough=.368;
   if(k==0){
     float seam=abs(fract(P.x*.0188)-.5);
     base*=.64+.31*smoothstep(.015,.047,seam);
   }
 }
 float ao=exposureMask.w;
 float fireplace=smoothstep(-501.,-467.,P.z)*(1.-smoothstep(-387.,-311.,P.z))*(1.-smoothstep(122.,169.,abs(P.x+345.)));
 float soot=fireplace*(1.-smoothstep(111.,196.,P.y))*.47;
 vec3 ambient=mix(vec3(.082,.042,.028),vec3(.141,.108,.091),.5+.5*n.y);
 float floorShadow=smoothstep(-314.,-196.,P.y);
 ambient*=.38+.65*floorShadow;
 vec3 col=base*ambient*(.12+.88*ao);
 vec3 burn=vec3(1.,.348,.087)*fx;
 float shelf=smoothstep(119.,149.,P.y);
 vec3 key=lampLit(burn*(.9-.73*shelf),fire,n,177.,exposureMask.x);
 key+=lampLit(vec3(.139,.249,.528),sky,n,333.,exposureMask.y);
 key+=lampLit(vec3(.924,.376,.119),rear,n,242.,exposureMask.z);
 key+=lampLit(vec3(.967,.513,.188),reading,n,172.,ao);
 key+=lampLit(vec3(.799,.364,.101),vec3(-331.,171.,-295.)-P,n,115.,ao);
 key+=lampLit(vec3(.301,.167,.083),vec3(0.,36.,0.)-P,n,123.,ao);
 col+=base*key*(.781+.217*ao);
 // 壁炉两侧反弹的铜色和窗边侧光。
 vec3 r=reflect(-v,n);
 float fresnel=pow(1.-clamp(dot(v,n),.0,1.),5.);
 vec3 fill=burn*23215./(22837.+dot(fire,fire))*max(.0,dot(n,normalize(fire)));
 vec3 reflection=vec3(.041,.031,.027)+.81*fill;
 reflection+=vec3(.132,.24,.39)*smoothstep(.61,.91,dot(r,normalize(sky)));
 reflection+=vec3(.667,.311,.16)*smoothstep(.795,.938,dot(r,normalize(rear)));
 col+=reflection*(reflectance+.24*fresnel)*(.94-rough*.694)*ao;
 col*=1.-soot;
 col+=emissive;
 if(k==25||k==16)col+=fresnel*vec3(.048,.025,.023)*ao;
 gl_FragColor=vec4(clamp(col,vec3(.00046),vec3(24.)),1.);
}
