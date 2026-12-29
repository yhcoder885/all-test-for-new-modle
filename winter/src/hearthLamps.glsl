// 命中漫反射墙面之前，先做桌板和最近一组礼物的视差修正。探针位置与玻璃球同心。
uniform vec4 flameHome[3];
const vec3 globeCenter=vec3(0.,17.,0.);
const vec3 amberFire=vec3(1.,.394,.106);
const vec3 winterBlue=vec3(.218,.424,1.);
float candleLimit(vec3 hit,vec3 ray,vec3 at,vec3 halfsize){
 vec3 inv=sign(ray)/max(vec3(.00001),abs(ray));
 vec3 c=(at-hit)*inv,d=abs(inv)*halfsize;
 vec3 e=c-d,f=c+d;
 float s=max(max(e.x,e.y),e.z);
 return s>.1&&s<min(min(f.x,f.y),f.z)?s:3200.;
}
vec3 apartment(vec3 p,vec3 r){
 vec3 wall=mix(vec3(-678.,-280.,-498.),vec3(678.,554.,631.),step(vec3(0.),r));
 vec3 tt=abs(wall-p)/max(vec3(.00001),abs(r));
 float d=min(tt.x,min(tt.y,tt.z));
 if(r.y<-.0001){
  float top=(-11.85-p.y)/r.y;
  vec2 q=abs(p.xz+top*r.xz);
  if(top>.23&&q.x<171.&&q.y<114.)d=min(d,top);
 }
 d=min(d,candleLimit(p,r,vec3(-91.,7.,-24.),vec3(20.,19.,19.)));
 d=min(d,candleLimit(p,r,vec3(95.,.7,-21.),vec3(16.,12.,16.)));
 return p-globeCenter+r*d;
}
// 由焰体形状得到反射能量。粗糙时趋向小面积光源积分，不能给每个方向画同一条光斑。
float wickReflection(vec3 v,vec3 r,float width){
 float t=dot(r,v);
 if(t<=.05)return 0.;
 vec3 q=r*t-v;
 float spread=width*t;
 vec2 ss=vec2(.553,2.074)+spread;
 float e=dot(q.xz,q.xz)/(ss.x*ss.x)+q.y*q.y/(ss.y*ss.y);
 float k=dot(q,q);
 return 39.*exp(-e*1.39)/(1.+1.53*spread*spread)+.534*exp(-k/(13.+spread*spread))/(1.+.11*spread);
}
float brdfHome(float theta,float rough){
 float a2=max(.00056,rough*rough*rough*rough);
 float f=max(.0005,1.-theta*theta*(1.-a2));
 return min(170.,.31831*a2/(f*f));
}
