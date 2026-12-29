// 炉口宽 1.08 米，壁炉架和挡火栅单独遮挡。四段劈柴的位置只记一份，供几何与积火共用。
const cafeWood=[
 [.013,.37,-1.112,.809,.053,-.028,.015],
 [-.011,.364,-1.265,.766,.053,.017,-.048],
 [.047,.4677,-1.187,.581,.046,-.0174,.433],
 [-.131,.5212,-1.209,.505,.042,.3039,-.419]
];
function grateFlame(room){
 const center=V(0,.651,-1.206);
 const form=new T.BoxGeometry(.943,.696,.36);
 const axes=[],stubs=[];
 for(let [x,y,z,l,r,tilt,spin] of cafeWood){
  axes.push(new T.Vector4(C(tilt)*C(spin),S(tilt),-C(tilt)*S(spin),l*.493));
  stubs.push(new T.Vector4(x-center.x,y-center.y,z-center.z,r*.936));
 }
 const shader=new T.ShaderMaterial({
  transparent:true,depthWrite:false,uniforms:{drift:strandNoise,tim:clockU,axis:{value:axes},stick:{value:stubs}},
  vertexShader:`varying vec3 p,ray;
   void main(){
    ray=((modelMatrix*vec4(position,1.)).xyz-cameraPosition)*mat3(modelMatrix);
    p=position;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
   }`,
  fragmentShader:`uniform float tim;uniform vec4 axis[4],stick[4];
   uniform sampler2D drift;varying vec3 p,ray;
   float reach(vec3 D,vec4 a,vec4 s){
    vec3 q=p-s.xyz;float x=dot(q,a.xyz),m=dot(D,a.xyz);
    vec3 u=q-a.xyz*x,v=D-a.xyz*m;
    float e=dot(v,v),f=dot(u,v),g=f*f-e*(dot(u,u)-s.w*s.w);
    if(g<0.)return 2.;
    float t=(-f-sqrt(g))/max(.00001,e);
    if(t>=0.&&abs(x+m*t)<a.w)return t;
    float end=(sign(x)*a.w-x)/(abs(m)<.0001?.0001:m);
    vec3 d=u+v*end;
    return end>0.&&dot(d,d)<s.w*s.w?end:2.;
   }
   float noise(vec2 q){
    vec2 a=fract(q);a=a*a*(3.-2.*a);
    return texture2D(drift,(floor(q)+a+.5)/256.,-5.).r;
   }
   void main(){
    vec3 D=normalize(ray);
    vec3 bounds=vec3(.4715,.348,.18);
    vec3 M=(bounds-sign(D)*p)/max(abs(D),vec3(.00001));
    float path=min(M.x,min(M.y,M.z));
    for(int j=0;j<4;j++)path=min(path,reach(D,axis[j],stick[j]));
    if(path<.001)discard;
    float h=path/33.;
    float tau=0.;vec3 outColor=vec3(0.);
    float gust=.638+.038*sin(6.4*tim)+.027*cos(11.9*tim);
    // 固定的屏幕微抖动与深度方向的低差异步长，避免斜视薄焰时各层截面形成条纹。
    float jitter=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
    for(int i=0;i<33;i++){
     float n=fract(jitter+.61803399*float(i));
     vec3 a=(p+D*(float(i)+n)*h)/bounds;
     float y=.5+.5*a.y;
     vec2 flow=vec2(4.751*a.x+.384*a.z,3.241*y-1.75*tim);
     vec2 curl=vec2(noise(flow+vec2(.243*tim,.42*a.z)),noise(flow*1.677+vec2(.224*a.z,.37*tim)))-.5;
     float z=a.z+.253*curl.y;
     float x=a.x+.411*curl.x*(.393+y);
     float fire=min(
      length(vec2((x+.556-.231*y)*3.21,(z+.08)*1.452)),
      min(length(vec2((x+.041)*2.587,(z+.335)*1.571)),
          length(vec2((x-.48+.139*y)*3.253,(z-.14)*1.611))));
     vec2 q=flow+curl*(.974+1.413*y);
     float f=.487*noise(q*vec2(1.783,.944))+.399*noise(q*vec2(3.419,1.378)+.206*tim)+.114*noise(q*vec2(5.117,3.24));
     float energy=gust+f-.861-.303*fire*fire-.361*y*y-.106*y;
     float hull=(1.-smoothstep(.66,.976,abs(a.z)))*(1.-smoothstep(.785,.996,abs(a.x)))*(1.-smoothstep(.727,.997,y));
     float density=smoothstep(-.022,.246,energy)*hull*smoothstep(.04,.252,y);
     float coal=hull*(1.-smoothstep(.081,.31,y))*(1.-smoothstep(.14,.67,abs(z)));
     float opacity=1.-exp(-h*(5.41*coal+16.88*density));
     float heat=smoothstep(.012,.417,energy+.166*curl.y);
     vec3 color=mix(vec3(1.142,.05,.004),vec3(3.641,.674,.017),heat);
     color=mix(color,vec3(5.576,2.841,.459),smoothstep(.53,1.,heat));
     color*=.791+.321*curl.x+.213*f;
     outColor+=color*opacity*(1.-tau);
     tau+=opacity*(1.-tau);
    }
    if(tau<.005)discard;
    gl_FragColor=vec4(outColor/tau,tau);
   }`
 });
 const m=new T.Mesh(form,shader);m.position.copy(center);m.renderOrder=-7;
 room.add(m);
}
