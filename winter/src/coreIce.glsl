varying vec4 vRef;
varying vec3 w;
uniform sampler2D mirror,marks,blades,frost,snowTone,road,slingShadow;
uniform float amount,cutTime;
uniform vec2 refStep;
uniform vec3 squareShade;
uniform vec4 lamps[6];
vec3 iceReflection(vec2 u,float radius){
 vec2 p=refStep*radius;
 vec2 a=vec2(.825,.655)*p,b=vec2(-.606,.907)*p;
 vec3 sum=texture2D(mirror,u).rgb*.36;
 sum+=.16*(texture2D(mirror,u+a).rgb+texture2D(mirror,u-a).rgb);
 sum+=.16*(texture2D(mirror,u+b).rgb+texture2D(mirror,u-b).rgb);
 return sum;
}
void main(){
 const vec2 area=vec2(16.,12.);
 vec2 p=w.xz+vec2(17.,0.),uv=p/area+.5;
 vec3 E=normalize(cameraPosition-w);
 vec2 n0=texture2D(frost,p*.183).rg-.5,n1=texture2D(frost,p*.643+n0*.059).rg-.5;
 vec2 n2=texture2D(frost,p*2.47).rg-.5;
 float snow=texture2D(snowTone,p*.237+.19*n0).r;
 float grain=texture2D(snowTone,p*6.411).r-.627;
 float r=length(p/vec2(8.,6.));
 float edge=r+.134*n0.y+.053*n1.x;
 float white=smoothstep(.762,.992,edge+.075*(snow-.667));
 float frostline=white*(.092+.76*smoothstep(.21,.78,white+.48*n0.x+.17*n2.x));
 // 南岸泉眼有一小段流水，在滑道与行走区域之外。只有这一段因流动而改变反射法线。
 vec2 vent=(p-vec2(-3.132,4.711))/vec2(.921,.463);
 float thaw=1.-smoothstep(.73,1.13,length(vent)+.81*n0.y+.45*n1.x);
 vec2 ripple=vec2(sin(27.*p.x+3.41*cutTime+6.37*p.y),sin(17.*p.y+.86*p.x+2.387*cutTime));
 float track=texture2D(blades,uv).r;
 vec3 cut=texture2D(marks,uv).rgb;
 float grind=clamp(.41*cut.b+.397*track,0.,.447);
 vec2 surface=n0*.019+n1*.041+n2*.036+grind*n1*.63+thaw*(.017*ripple+.08*n1);
 vec3 N=normalize(vec3(surface.x,1.,surface.y));
 float gl=clamp(dot(N,E),0.,1.);
 // 由折射射线贯穿 2 至 18 厘米不同深度，裂隙形成本身有厚度的夹层。一条贯穿裂纹从上端到下端逐渐变暗。
 vec3 ray=refract(-E,N,.762);
 vec2 spread=ray.xz/(area*max(.34,-ray.y));
 float crack=0.;
 float bubbles=0.;
 for(int i=0;i<5;i++){
  float j=(.24+float(i))*.2;
  vec2 coord=uv+spread*(.011+.111*j);
  vec2 red=texture2D(marks,coord).rg;
  crack+=red.x*(1.-.62*j)*.234;
  bubbles+=red.y*((i==1||i==4)?.74:.074);
 }
 float blueDepth=clamp(.56+1.29*n0.x+.657*n1.y-.289*cut.b+.082*grain,0.,1.);
 vec3 core=mix(vec3(.009,.025,.046),vec3(.023,.074,.109),blueDepth);
 vec3 gas=vec3(.418,.719,.827)*(bubbles*.958+.7*crack+cut.x*.109);
 float pack=.135*max(.0,n1.x*2.1+grain*.5)+frostline*.92;
 pack*=1.-thaw;
 vec3 access=texture2D(road,w.xz/64.+.5).rgb;
 vec3 indirect=vec3(.18,.287,.462)*(.36+.64*access.r);
 indirect+=vec3(1.,.481,.151)*access.g*access.g*1.12;
 vec3 scatter=(core+gas)*(.55+.52*access.r);
 vec3 groundLit=indirect*clamp(.781+.33*snow+grain*.46,.56,1.38);
 scatter=mix(scatter,groundLit,clamp(pack,.0,1.));
 scatter=mix(scatter,vec3(.004,.015,.022),thaw);
 float rim=pow(1.-gl,4.821);
 float fresnel=mix(.117,.029,thaw)+rim*.729;
 vec2 tc=vRef.xy/max(.00001,vRef.w)*.5+.5;
 vec2 distort=surface*vec2(.021,.038)+n0*vec2(.0014,.0021)+thaw*.008*ripple;
 vec2 edgeGap=min(tc,1.-tc);
 float usable=smoothstep(.0,.044,min(edgeGap.x,edgeGap.y));
 float rough=1.+1.44*frostline+1.89*grind+.419*snow;
 vec2 tap=clamp(tc+distort*usable,refStep*3.,1.-refStep*3.);
 vec3 seen=iceReflection(tap,rough);
 vec3 reflection=mix(vec3(.124,.216,.357),seen,amount);
 vec3 color=mix(scatter,reflection,clamp((fresnel+.046)*(.951-.713*pack-.16*grind),0.,.895));
 for(int i=0;i<5;i++){
  vec3 L=lamps[i].xyz-w;
  float d=dot(L,L);
  float h=max(.0,dot(normalize(E+normalize(L)),N));
  float k=lamps[i].w/(.738+d);
  color+=k*vec3(1.,.536,.174)*(.064+1.43*pow(h,121.)+.62*pow(h,37.)*grind);
 }
 vec2 shadow=(w.xz-squareShade.xy)*squareShade.z+.5;
 float penumbra=texture2D(slingShadow,clamp(shadow,.001,.999)).r*(1.-smoothstep(.436,.49,max(abs(shadow.x-.5),abs(shadow.y-.5))));
 color*=1.-penumbra*.832;
 color+=grind*(1.-thaw)*vec3(.323,.482,.594)*(.73+grain);
 color+=.014*grain*(1.-thaw);
 gl_FragColor=vec4(max(color,.002),1.);
}
