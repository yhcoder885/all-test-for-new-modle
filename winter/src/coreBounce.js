// 24 层稀疏辐照度场沿高度插值。间接光不依赖相机排序，移动、反射、缩放时采同一个位置。
const ambientGL=`
 uniform sampler2D skyGrid;
 uniform float gridCafe;
 vec3 lightSlice(float slice,vec2 st){
  vec2 tile=vec2(mod(slice,6.),floor(slice/6.));
  return texture2D(skyGrid,(tile+clamp(st,.005,.995))/vec2(6.,4.)).rgb;
 }
 vec3 streetIrradiance(vec3 wp){
  vec2 p=wp.xz/64.+.5;
  float y=clamp((wp.y-.165)*2.,0.,23.);
  float y0=floor(y);vec3 q=mix(lightSlice(y0,p),lightSlice(min(23.,y0+1.),p),fract(y));
  float outer=max(smoothstep(.467,.5,max(abs(p.x-.5),abs(p.y-.5))),smoothstep(9.,13.,wp.y));
  float cafe=q.b*q.b*gridCafe*2.;
  return mix(vec3(q.r,q.g*q.g*2.+cafe,cafe),vec3(.93,0.,0.),outer);
 }
`;
function prepareBounce(shader){
 shader.uniforms.skyGrid=pavements.irradiance;
 shader.uniforms.gridCafe=cafePower;
 if(!shader.fragmentShader.includes('vec3 streetIrradiance('))shader.fragmentShader=ambientGL+shader.fragmentShader;
}
