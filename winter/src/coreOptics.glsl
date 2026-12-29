uniform highp sampler2D broad;
uniform float tone,aa;
float luminanceF(vec3 c){return dot(c,vec3(.259,.628,.113));}
float contrastSample(vec2 at){return sqrt(clamp(luminanceF(texture2D(src,at).rgb),.0,1.));}
vec3 stableEdge(vec2 u,vec3 col){
 vec2 x=vec2(pixel.x*.764,0.),y=vec2(0.,pixel.y*.764);
 float a=contrastSample(u-x-y),b=contrastSample(u+x-y);
 float c=contrastSample(u-x+y),d=contrastSample(u+x+y);
 float center=sqrt(clamp(luminanceF(col),0.,1.));
 float high=max(max(max(a,b),max(c,d)),center),low=min(min(min(a,b),min(c,d)),center);
 float range=high-low;
 if(range<max(.055,.155*high))return col;
 vec2 tangent=vec2(c+d-a-b,a+c-b-d);
 tangent/=max(.112,max(abs(tangent.x),abs(tangent.y)));
 vec2 axis=tangent*pixel*.52;
 vec3 avg=.5*(texture2D(src,u+axis).rgb+texture2D(src,u-axis).rgb);
 float softness=clamp((range-.039)*2.43,.13,.85);
 return mix(col,avg,softness);
}
vec3 focusedScene(vec2 u,float blur){
 vec3 center=texture2D(src,u).rgb;
 if(blur<.53)return aa>.5?stableEdge(u,center):center;
 vec3 accumulated=center*1.34;
 vec2 step=vec2(.16,.0);
 for(int i=0;i<12;i++){
  vec2 offset=vec2(cos(2.4*float(i)),sin(2.4*float(i)))*sqrt((float(i)+.5)/12.);
  accumulated+=texture2D(src,u+offset*pixel*blur).rgb;
 }
 return accumulated/13.34;
}
vec3 lightVeil(vec2 uv){
 vec2 j=pixel*vec2(2.38,1.52);
 vec3 thin=.25*(texture2D(bloom,uv+j).rgb+texture2D(bloom,uv-j).rgb+texture2D(bloom,uv+j*vec2(-1.,1.)).rgb+texture2D(bloom,uv+j*vec2(1.,-1.)).rgb);
 vec2 h=pixel.y*vec2(lens.y/lens.x,1.)*min(25.,.016/pixel.y);
 vec3 thick=.2*(texture2D(broad,uv).rgb+texture2D(broad,uv+h).rgb+texture2D(broad,uv-h).rgb+texture2D(broad,uv+h*vec2(-1.,1.)).rgb+texture2D(broad,uv+h*vec2(1.,-1.)).rgb);
 return thin*.117+thick*.222+texture2D(bloom,uv).rgb*.076;
}
// 中性灰轴上的弱黑位趾段、连续肩部与亮部去饱和。曝光始终由同一条曲线给出，不依赖画面平均亮度。
vec3 processNegative(vec3 inLight){
 vec3 c=max(vec3(.00001),inLight);
 float y=luminanceF(c);
 c*=tone*1.17;
 c*=.79+.305*smoothstep(.003,.208,y);
 c*=mix(vec3(.899,.974,1.036),vec3(1.013,1.,.991),smoothstep(.01,.31,y));
 float peak=max(c.r,max(c.g,c.b));
 float above=max(.0,peak-.391);
 float limited=min(peak,.391)+.609*above/(.609+above);
 float toe=.0033*(1.-smoothstep(.025,.112,y));
 vec3 balanced=c*limited/max(.00003,peak);
 vec3 bend=max(c-.391,0.);
 vec3 split=min(c,.391)+.609*bend/(.609+bend);
 vec3 col=mix(balanced,split,.73);
 col=mix(col,vec3(limited),.492*(1.-exp(-.254*(peak-limited))));
 col=max(vec3(.0),col-toe*min(vec3(1.),col*94.));
 float gray=luminanceF(col);
 col=mix(vec3(gray),col,.981+.041*smoothstep(.16,.52,gray));
 return col;
}
