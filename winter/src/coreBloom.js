// 倒金字塔的两级采样各做一次带权卷积。保留低于阈值的弱光，抑制运动中高亮细线跳动。
const haloRT=new T.WebGLRenderTarget(1,1,{type:colorBuffer,depthBuffer:false});
const veilRT=new T.WebGLRenderTarget(1,1,{type:colorBuffer,depthBuffer:false});
const haloScene=new T.Scene(),veilScene=new T.Scene();
const blurTap=new T.Vector2();
function glareFilter(incoming,texel,first){
 return new T.ShaderMaterial({
  uniforms:{uSource:{value:incoming},uTap:{value:texel}},
  depthTest:false,depthWrite:false,
  vertexShader:quadV,fragmentShader:`
   varying vec2 tc;uniform highp sampler2D uSource;uniform vec2 uTap;
   vec3 tex(float u,float v){vec3 light=texture2D(uSource,tc+uTap*vec2(u,v)).rgb;
    return all(greaterThanEqual(light,vec3(-.5)))?clamp(light,0.,128.):vec3(0.);}
   void main(){
    vec3 a=tex(0.,0.)*.124;
    a+=.125*(tex(-.74,.74)+tex(.74,.74)+tex(-.74,-.74)+tex(.74,-.74));
    a+=.063*(tex(-1.55,0.)+tex(1.55,0.)+tex(0.,1.55)+tex(0.,-1.55));
    a+=.031*(tex(-1.55,1.55)+tex(1.55,1.55)+tex(-1.55,-1.55)+tex(1.55,-1.55));
    ${first?'float v=dot(a,vec3(.36,.52,.12));a*=mix(.083,1.,smoothstep(.135,.78,v))/(1.+.046*v);':''}
    gl_FragColor=vec4(a,1.);
   }`
 });
}
mesh(haloScene,new T.PlaneGeometry(2,2),glareFilter(lensRT.texture,lens.pixel.value,true));
mesh(veilScene,new T.PlaneGeometry(2,2),glareFilter(haloRT.texture,blurTap,false));
lens.broad={value:veilRT.texture};
lens.tone={value:1};
lens.aa={value:1};
