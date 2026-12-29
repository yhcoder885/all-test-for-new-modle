uniform highp samplerCube diningRoom;
uniform sampler2D speckle;
uniform float shellPower,fuelTime;
vec2 viewUV(vec3 p){
 float z=max(.25,-dot(p,aim[2]));
 return vec2(.5)+.5*vec2(dot(p,aim[0]),dot(p,aim[1]))/(z*lens);
}
float glassF(float a,float b,float eta){
 float s=(a*eta-b)/(a*eta+b+.0001);
 float p=(a-eta*b)/(a+eta*b+.0001);
 return .5*(s*s+p*p);
}
vec2 projectIce(vec3 wall,vec3 direction,vec2 at){
 float z=-sampleView(at).z;
 float k=max(.02,-dot(direction,aim[2]));
 float travel=clamp((min(z,398.)+dot(wall,aim[2]))/k,.001,121.);
 return viewUV(wall+direction*travel);
}
vec3 decoratedRoom(vec3 p,vec3 mirror,float blur){
 vec3 dir=apartment(p,mirror);
 vec3 film=textureCube(diningRoom,dir,blur).rgb;
 float radius=length(dir+globeCenter-p);
 float depth=radius+4.;
 for(int j=0;j<3;j++){
   vec3 v=flameHome[j].xyz-p;
   float dist=dot(mirror,v);
   float radiusW=j==0?7.75:j==1?8.91:6.117;
   float lo=j==0?-4.95:j==1?-3.65:-7.473;
   vec3 c=j==0?vec3(-64.2,20.25,22.4):j==1?vec3(64.3,31.96,15.8):vec3(85.37,9.047,29.73);
   vec2 off=c.xz-p.xz;
   float m2=max(.00001,dot(mirror.xz,mirror.xz));
   float s=dot(off,mirror.xz)/m2;
   float k=(radiusW*radiusW-dot(off,off))/m2+s*s;
   if(k>0.&&s>0.){
    float rimY=c.y+.28+.32*sin(s*.52)-.41*cos(s*.21);
    float hit=max(s-sqrt(k),mirror.y<-.0001?(rimY-p.y)/mirror.y:-1.);
    float y=p.y+hit*mirror.y;
    if(hit>0.&&hit<s+sqrt(k)&&y>lo&&y<rimY+.74&&hit<depth){
     vec2 n=(mirror.xz*hit-off)/radiusW;
     float edge=clamp(-dot(n,mirror.xz),.0,1.);
     float gain=exp(-max(.0,rimY-y)*.241);
     vec3 wax=vec3(.147,.079,.038)*(.493+.593*edge)+vec3(.735,.279,.056)*gain*flameHome[j].w;
     float mask=smoothstep(0.,1.62,k)*smoothstep(.0,.89,s+sqrt(k)-hit);
     mask*=1.-smoothstep(-.74,.74,y-rimY);
     film=mix(film,wax,mask);
     depth=hit;
    }
   }
   if(dist<depth+10.)film+=vec3(1.,.571,.218)*flameHome[j].w*wickReflection(v,mirror,.0091+.005*blur);
 }
 return film;
}
void crystalView(vec2 here,inout vec2 at,inout vec3 reflected,inout vec3 tint){
 vec3 ray=normalize(aim*vec3((here*2.-1.)*lens,-1.));
 vec3 eyeV=eye-globeCenter;
 float b=dot(eyeV,ray);
 float d2=dot(eyeV,eyeV),h=55.*55.+b*b-d2;
 if(b>=0.||d2<=3025.||h<=0.)return;
 float root=sqrt(h),front=-b-root;
 vec3 skinPt=eyeV+ray*front;
 vec3 p=skinPt+globeCenter;
 if(p.y< -1.1)return;
 float zfront=-dot(ray,aim[2])*front,z0=-sampleView(here).z;
 if(z0<zfront-.08)return;
 vec3 N=skinPt/55.;
 // 微小波纹使用固定的世界位置，旋转时不能锁到屏幕。
 vec2 q=skinPt.xy*.027+vec2(.023,-.008)*skinPt.z;
 vec3 scratch=texture2D(speckle,q).rgb-.5;
 float flaw=noise2(q*3.7)-.5;
 vec3 m=normalize(N+.005*vec3(scratch.xy,flaw*.066));
 const float eta=1.493;
 float cos0=clamp(-dot(N,ray),.0,1.);
 vec3 glassRay=refract(ray,N,1./eta);
 float gl=dot(skinPt,glassRay);
 float depth=-gl-sqrt(max(0.,gl*gl-3025.+54.21*54.21));
 vec3 backPt=skinPt+glassRay*depth;
 vec3 n2=normalize(backPt);
 vec3 outRay=refract(glassRay,n2,eta);
 float cosine=clamp(-dot(n2,outRay),.0,1.);
 float f0=glassF(cos0,max(.001,-dot(N,glassRay)),1./eta);
 float f1=glassF(max(.001,-dot(n2,glassRay)),cosine,eta);
 float cover=shellPower*smoothstep(-1.10,-.68,p.y);
 float t=(1.-f0)*(1.-f1)/max(.016,1.-f0*f1);
 float reflectivity=clamp(1.-t,0.,1.);
 float distortion=cover*smoothstep(.199,.486,cos0);
 if(distortion>.001){
   vec3 insideFace=backPt-eyeV;
   vec2 approx=projectIce(insideFace,outRay,here);
   vec2 corrected=projectIce(insideFace,outRay,approx);
   vec2 delta=mix(approx,corrected,.794)-here;
   vec2 pick=here+clamp(delta,vec2(-.031),vec2(.031))*distortion;
   // 如果邻近的采样对应的是球前遮挡物，用原始采样。防止把烛台抽进玻璃。
   float backdrop=-sampleView(pick).z;
   at=mix(here,pick,smoothstep(zfront-.12,zfront+.33,backdrop));
 }
 vec3 mirror=reflect(ray,m);
 vec3 film=decoratedRoom(p,mirror,.438);
 // 从内界面反射回玻璃，再穿过外表面。斜视时内外层的窗光会略微分离。
 vec3 bounce=reflect(glassRay,n2);
 float outD=dot(backPt,bounce);
 vec3 outP=backPt+bounce*(-outD+sqrt(outD*outD+3025.-54.21*54.21));
 vec3 ghost=refract(bounce,-normalize(outP),eta);
 if(dot(ghost,ghost)>.67){
   float fraction=clamp(1.-f0/max(.0001,reflectivity),0.,.68);
   film=mix(film,decoratedRoom(outP+globeCenter,ghost,.821),fraction);
 }
 vec3 beer=exp(-depth*vec3(.012,.0042,.0023));
 float fogged=(1.-smoothstep(-.36,.65,p.y))*.43;
 float rim=1.-smoothstep(.018,.137,cos0);
 vec3 side=vec3(.093,.15,.19)*(rim*.42+fogged*.33);
 tint=mix(vec3(1.),beer*t*(1.-fogged),cover);
 reflected=(reflectivity*film*(.899+.032*flaw)+side)*cover;
}
