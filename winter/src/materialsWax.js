// 咖啡桌上成对的矮蜡。盒子只限制作着色的区域，亮度由视线穿过焰心、蓝焰和高温外焰的路径决定。
function cafetierFlames(room,ax){
 let positions=[],source=[],ids=[];
 for(let side of [-1,1])for(let home of [V(side*ax,.96,1.145),V(side*.689,1.856,-1.183)]){
  let g=new T.BoxGeometry(.056,.082,.056),p=g.attributes.position,start=positions.length/3;
  for(let i=0;i<p.count;i++){
   positions.push(home.x+p.getX(i),home.y+.026+p.getY(i),home.z+p.getZ(i));
   source.push(home.x,home.y,home.z);
  }
  for(let i of g.index.array)ids.push(i+start);
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 g.setAttribute('burnAt',new T.Float32BufferAttribute(source,3));
 g.setIndex(ids);
 const m=new T.ShaderMaterial({
  uniforms:{clock:clockU},transparent:true,depthWrite:false,
  vertexShader:`attribute vec3 burnAt;
   varying vec3 p,view;
   varying float seed;
   void main(){
    p=position-burnAt;
    seed=burnAt.x;
    view=((modelMatrix*vec4(position,1.)).xyz-cameraPosition)*mat3(modelMatrix);
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
   }`,
  fragmentShader:`uniform float clock;varying vec3 p,view;varying float seed;
   void main(){
    vec3 d=normalize(view);
    vec3 hit=p-d*dot(d,p-vec3(0.,.021,0.));
    float phase=clock+seed;
    float h=.048+.0031*cos(9.197*phase)+.0017*sin(16.54*phase);
    vec2 draft=vec2(.003+.0038*sin(6.18*phase)+.0016*cos(12.178*phase),.003*cos(7.59*phase));
    float opacity=0.;vec3 energy=vec3(0.);
    for(int j=0;j<19;j++){
     vec3 x=hit+d*((float(j)-9.)*.00356);
     float u=(x.y-.0017)/h;
     if(u<=0.||u>=1.)continue;
     vec2 q=x.xz-vec2(.002,.0003)-draft*u*u;
     q.x-=.00145*sin(7.8*u-6.12*phase)*u;
     float r=length(q)/(.0001+.0088*pow(sin(3.141593*pow(u,.786)),.72)*(1.-.46*u));
     float edge=smoothstep(.199,.81,r);
     float core=mix(edge,.914,smoothstep(.061,.451,u));
     float blue=1.-smoothstep(.079,.236,u);
     vec3 heat=mix(vec3(1.,.368,.039),vec3(1.,.829,.47),core*.953);
     heat=mix(heat*(.19+core*4.11),vec3(.083,.363,1.49),blue);
     float a=(1.-smoothstep(.48,1.121,r))*.49*(1.-opacity)*(.6+.4*core);
     energy+=a*heat;opacity+=a;
    }
    if(opacity<.008)discard;
    gl_FragColor=vec4(energy/opacity,opacity);
   }`
 });
 const m0=new T.Mesh(g,m);m0.renderOrder=-6;room.add(m0);
}
function pourCandle(add,x,z,cafe){
 const body=lathe([[.001,.871],[.039,.871],[.044,.876],[.044,.892],[.043,.934],[.043,.958],[.042,.966],[.04,.969],[.032,.969],[.028,.965],[.027,.961],[.024,.958],[.001,.958]],cafe?30:12);
 const p=body.attributes.position;
 for(let i=0;i<p.count;i++){
  let a=Math.atan2(p.getX(i),p.getZ(i)),y=p.getY(i);
  let tilt=.0031*S(4*a+x)+.0023*C(7*a+z);
  let r=1+.016*S(7*a+x)+.011*C(9*a+z);
  p.setXYZ(i,p.getX(i)*r,y+tilt*smooth((y-.958)*91.),p.getZ(i)*r);
 }
 body.computeVertexNormals();
 add(body,0xe9ba81,x,0,z,1,1,1,36);
 add(lathe([[.001,0],[.051,0],[.061,.006],[.065,.011],[.066,.014],[.063,.014],[.056,.008],[.048,.004],[.001,.004]],cafe?24:10),0xb28242,x,.868,z,1,1,1,4);
 add(vessel,0xcd9048,x,.959,z,.026,.002,.026,37);
 add(vessel,0x352014,x+.001,.965,z,.0015,.014,.0015,1,0,0,-.253);
 if(cafe){
  add(ceramic,0xdda562,x-.022,.943,z+.0368,.004,.023,.005,36);
  add(ceramic,0xe1b077,x-.022,.925,z+.0368,.005,.008,.005,36);
 }else add(lathe([[.001,.961],[.006,.966],[.009,.98],[.006,.993],[.001,1.012]],7),0xffc368,x,0,z,1,1,1,38);
}
