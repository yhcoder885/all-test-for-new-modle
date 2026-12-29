// 在主画面的深度缓冲中寻找湿路能接住的第一处光色。出屏、深度断层和雾中的远景回退到环境项。
uniform sampler2D wetNormal;
uniform float wetEnabled;
vec3 roadMirror(vec3 p,vec3 v,float z,float wet,vec3 color){
 if(wetEnabled<.5||wet<.073||inside<.68||abs(p.y)>.132||z>19.)return color;
 vec2 q=p.xz;
 vec2 st=vec2(.514,.51)*q+vec2(.033*sin(q.y*.677),.017*sin(q.x*.89));
 vec2 g=texture2D(wetNormal,st).xy-.5;
 vec3 N=normalize(vec3(.223*g.x,1.,.223*g.y));
 vec3 D=reflect(v,N);
 vec3 dir=vec3(dot(aim[0],D),dot(aim[1],D),dot(aim[2],D));
 if(D.y<.036)return color;
 vec3 start=vec3((tc*2.-1.)*lens,-1.)*z;
 float dist=.051,prev=.0;
 vec2 hit=tc;float weight=0.;
 for(int j=0;j<19;j++){
  prev=dist;
  dist+=.123+.205*dist;
  vec3 r=start+dir*dist;
  vec2 u=.5-r.xy/(2.*r.z*lens);
  if(max(abs(u.x-.5),abs(u.y-.5))>.495||r.z>-.05||dist>16.)break;
  float dz=-r.z+sampleView(u).z;
  if(dz>0.&&dz<.48+dist*.26){
   for(int k=0;k<3;k++){
    float mid=(prev+dist)*.5;
    vec3 b=start+dir*mid;
    vec2 sub=.5-b.xy/(2.*b.z*lens);
    if(-b.z+sampleView(sub).z>0.)dist=mid;else prev=mid;
   }
   vec3 B=start+dir*dist;hit=.5-B.xy/(2.*B.z*lens);
   float error=abs(B.z-sampleView(hit).z);
   weight=(1.-smoothstep(.058,.24+.04*dist,error))*(1.-smoothstep(.39,.499,max(abs(hit.x-.5),abs(hit.y-.5))));
   break;
  }
 }
 if(weight<.005)return color;
 vec2 o=pixel*vec2(.98,1.81)*(.49+.24*dist);
 vec3 m=texture2D(src,hit).rgb*.372;
 m+=.157*(texture2D(src,hit+o).rgb+texture2D(src,hit-o).rgb
          +texture2D(src,hit+o*vec2(.2,1.8)).rgb+texture2D(src,hit-o*vec2(.2,1.8)).rgb);
 float F=.127+.66*pow(1.-clamp(dot(-v,N),0.,1.),3.);
 return mix(color,m,weight*F*wet*smoothstep(.059,.178,D.y)*(1.-smoothstep(10.,18.,dist)));
}
