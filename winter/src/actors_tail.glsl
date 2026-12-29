  vertexShader:`
 uniform float epoch,pixels;
 attribute vec4 seed4;
 varying vec3 tint;
 varying vec4 spin;
 varying vec2 head;
 void main(){
   float type=fract(seed4.w*19.537+seed4.x*5.17);
   float smoke=step(.918,type),dust=step(.488,type)-smoke;
   float life=mix(.48,1.84,seed4.z)+dust*2.7+smoke*2.245;
   float age=mod(epoch+seed4.x*life,life),born=epoch-age,u=age/life;
   float s=seed4.w<.5?-1.:1.;
   float phase=born*2.17+seed4.y*3.01;
   float th=6.283185*fract(seed4.w*4.49+seed4.x*.62);

   // 出生时的滑条尖端局部点做同样的 Z、X、Y 三步旋转。旧火星不再读当前橇体位置。
   float a=(born-34.)*.15707963268;
   vec3 pos=vec3(34.*sin(a),16.+5.54*(1.-cos(a))+.347*sin(6.*a)+.296*sin(10.*a),17.*cos(a)-21.);
   vec3 velocity=vec3(34.*cos(a),5.54*sin(a)+2.082*cos(6.*a)+2.96*cos(10.*a),-17.*sin(a))*.15707963268;
   vec3 dir=normalize(velocity),forward=normalize(vec3(dir.x,0.,dir.z));
   vec3 right=vec3(-forward.z,0.,forward.x);
   vec3 nozzle=vec3(-1.973,-.576,.592*s);
   float roll=.075*sin(2.*a)+.043*sin(8.*a);
   float pitch=.63*asin(dir.y);
   nozzle.xy=mat2(cos(pitch),sin(pitch),-sin(pitch),cos(pitch))*nozzle.xy;
   nozzle.yz=mat2(cos(roll),sin(roll),-sin(roll),cos(roll))*nozzle.yz;
   pos+=nozzle.x*forward+nozzle.z*right;pos.y+=nozzle.y;
   float power=.031+seed4.y*seed4.y;
   float drag=mix(1.728,.891,dust)+.224*smoke;
   vec3 blast=right*cos(th)*(.35+1.461*power)+vec3(0.,.367+.796*power+.72*sin(th),0.);
   vec3 birthVelocity=.473*velocity+blast-forward*(.413+.853*power);
   vec3 wind=vec3(-.281,.113,.386);
   vec3 terminal=wind+vec3(0.,(-2.29+1.77*dust+2.538*smoke)/drag,0.);
   float decay=exp(-age*drag);
   pos+=terminal*age+(birthVelocity-terminal)*((1.-decay)/drag);
   pos+=right*(.121+.37*power)*age*sin(.637*epoch+th)+.424*right*sin(phase+age*.67)*u;
   pos.y+=.265*cos(age*2.214+phase)*smoothstep(0.,1.,age);
   vec4 mv=viewMatrix*vec4(pos,1.);
   gl_Position=projectionMatrix*mv;
   float flicker=.5+.5*sin(epoch*(4.+seed4.y*9.)+seed4.z*316.);
   float glint=pow(flicker,9.)*smoothstep(.79,.93,seed4.x)*(1.-smoke);
   float fade=smoothstep(0.,.067+smoke*.17,age)*(1.-smoothstep(.21,1.,u));
   float size=mix(.053,.134,seed4.z)*mix(1.,.746,dust);
   size=mix(size,.377+.864*u,smoke);
   float radius=size*(.813+.438*flicker)*(1.-u*.438);
   gl_PointSize=clamp(pixels*radius*(1.+glint*2.4+.37*power)/max(.231,-mv.z),1.2,69.);
   vec3 warm=mix(vec3(1.,.702,.215),vec3(.991,.226,.034),u);
   warm=mix(warm,vec3(.721,.896,1.),step(.823,seed4.y)*dust);
   warm=mix(warm,vec3(.76,.528,.331),smoke);
   float intensity=(.32+.74*flicker+1.27*glint)*(1.-.24*dust);
   tint=warm*fade*mix(intensity,.032,smoke);
   float turn=phase*.373+age*(1.396+2.75*seed4.z);
   spin=vec4(cos(turn),sin(turn),glint,smoke);
   vec2 streak=(viewMatrix*vec4(mix(terminal,birthVelocity,decay),0.)).xy;
   head=normalize(streak+vec2(.0001));
 }`,
 fragmentShader:`
 varying vec3 tint;
 varying vec2 head;
 varying vec4 spin;
 void main(){
   vec2 q=gl_PointCoord-.5;
   float d=dot(q,q);
   vec2 p=mat2(spin.x,spin.y,-spin.y,spin.x)*q;
   float streak=dot(q,vec2(head.y,head.x));
   float a=1.45*exp(-d*121.-streak*streak*166.)+.153*exp(-d*20.);
   float b=exp(-abs(p.x*p.y)*452.-d*17.);
   float fog=exp(-21.*d-sin(p.y*27.+4.*sin(13.*p.x))*.216);
   gl_FragColor=vec4(tint*mix(a+spin.z*b,fog,spin.w)*(1.-smoothstep(.13,.251,d)),1.);
 }`,
