// 预制可平铺的三维浓度场和弱方向梯度。所有相机采样同一世界坐标，纹理方向不随视线翻转。
// 纯 WebGL 1 环境保留二维截面兼容路径，三维纹理不参与原有雾窗和天气采样器上限。
const vapour3D=renderer.capabilities.isWebGL2&&!!T.Data3DTexture;
const vapourField=(()=>{
 const N=vapour3D?48:128,layers=vapour3D?N:1,count=N*N*layers;
 let values=new Float32Array(count),rgb=new Uint8Array(count*4),dice=788913;
 function random(){dice=(Math.imul(dice,1664525)+1013904223)>>>0;return dice/4294967296}
 for(let [n,amount] of [[5,.484],[10,.292],[19,.147],[34,.077]]){
  let tile=new Float32Array(n*n*n);
  for(let k=0;k<tile.length;k++)tile[k]=random();
  for(let z=0;z<layers;z++){
   const iz=z*n/N,k=Math.floor(iz),a=k*n*n,b=((k+1)%n)*n*n,uz=smooth(iz-k);
   for(let y=0;y<N;y++){
    const iy=y*n/N,j=Math.floor(iy),c=j*n,d=((j+1)%n)*n,uy=smooth(iy-j);
    for(let x=0;x<N;x++){
     const ix=x*n/N,i=Math.floor(ix),m=(i+1)%n,ux=smooth(ix-i);
     const p=mix(mix(tile[a+c+i],tile[a+c+m],ux),mix(tile[a+d+i],tile[a+d+m],ux),uy);
     const q=mix(mix(tile[b+c+i],tile[b+c+m],ux),mix(tile[b+d+i],tile[b+d+m],ux),uy);
     values[x+N*(y+N*z)]+=mix(p,q,uz)*amount;
    }
   }
  }
 }
 for(let i=0;i<count;i++){
  const x=i%N,y=Math.floor(i/N)%N,z=Math.floor(i/(N*N));
  let dy=values[x+N*((y+2)%N+N*z)]-values[x+N*((y+N-2)%N+N*z)];
  let dx=values[(x+2)%N+N*(y+N*z)]-values[(x+N-2)%N+N*(y+N*z)];
  rgb[i*4]=Math.round(values[i]*255);
  rgb[i*4+1]=Math.round(clamp(.5+.9*dy)*255);
  rgb[i*4+2]=Math.round(clamp(.5+.9*dx)*255);
  rgb[i*4+3]=255;
 }
 const m=vapour3D?new T.Data3DTexture(rgb,N,N,N):new T.DataTexture(rgb,N,N);
 m.format=T.RGBAFormat;m.type=T.UnsignedByteType;
 m.magFilter=m.minFilter=T.LinearFilter;
 m.wrapS=m.wrapT=m.wrapR=T.RepeatWrapping;
 m.generateMipmaps=false;m.needsUpdate=true;
 return m;
})();
const vapourLens=new T.ShaderMaterial({
 transparent:true,depthWrite:false,
 defines:{FULL_FIELD:vapour3D?1:0},
 uniforms:{densityMap:{value:vapourField},streetlight:nearestLight},
 vertexShader:`
 attribute vec4 emission;
 varying vec3 eyeRay,offsetP,sizeP,illum;
 varying vec4 state;
 uniform vec4 streetlight[6];
 void main(){
   vec3 origin=instanceMatrix[3].xyz;
   sizeP=vec3(instanceMatrix[0].x,instanceMatrix[1].y,instanceMatrix[2].z);
   vec3 p=cameraPosition-origin;
   offsetP=p/sizeP;
   vec4 film=viewMatrix*vec4(origin,1.);
   float slope=length(film.xy)/max(.08,-film.z);
   vec2 footprint=vec2(sizeP.x,sizeP.y)*(1.14+min(slope*.47,.68)+min(.66,sizeP.x/max(.08,-film.z)));
   film.xy+=position.xy*2.*footprint;
   eyeRay=film.xyz*mat3(viewMatrix);
   vec4 at=projectionMatrix*film;
   vec4 front=projectionMatrix*(film+vec4(0.,0.,.263*sizeP.x,0.));
   if(front.w>.045)at.z=at.w*front.z/front.w;
   gl_Position=at;
   float dist=length(p),age=emission.x;
   state=emission;
   state.w*=smoothstep(.53,2.16,length(offsetP))*(1.-smoothstep(59.,98.,dist));
   float head=emission.z;
   float aperture=1.-smoothstep(.02,.39,age);
   float light=0.;
   for(int i=0;i<6;i++){
     vec3 d=streetlight[i].xyz-origin;
     light+=streetlight[i].w/(.886+dot(d,d));
   }
   float silver=.391+.479*smoothstep(.21,1.47,age);
   vec3 backlight=vec3(.483,.56,.694)*silver;
   float soot=.85+.15*head-.169*aperture;
   float horizon=pow(max(0.,dot(normalize(p),normalize(vec3(.63,-.39,-.89)))),3.);
   illum=soot*(backlight*(.84+.24*horizon)+vec3(1.,.59,.318)*(.287*min(.89,light)+.047*head*aperture));
 }`,
 fragmentShader:`
 varying vec3 eyeRay,offsetP,sizeP,illum;
 varying vec4 state;
 #if FULL_FIELD==1
 uniform highp sampler3D densityMap;
 vec3 field(vec3 q){return texture(densityMap,q).rgb;}
 #else
 uniform sampler2D densityMap;
 vec3 field(vec3 q){return .5*(texture2D(densityMap,q.xy+.671*q.z).rgb+texture2D(densityMap,q.zy-.344*q.x).rgb);}
 #endif
 void main(){
   if(state.w<.003)discard;
   vec3 ray=normalize(eyeRay),v=ray/sizeP;
   // 与椭球的真实入射、出射点。对短光路做四次分层积分，深度取近侧高密度层。
   float a=dot(v,v),mid=-dot(offsetP,v)/a;
   vec3 axis=offsetP+mid*v;
   float len2=(1.-dot(axis,axis))/a;
   if(len2<=0.||mid<=.002)discard;
   float halfPath=sqrt(len2),age=state.x;
   vec3 uv=vec3(1.34*state.y,1.17*state.y-.146*age,.478*state.y)+age*vec3(.046,.104,-.035);
   float mass=0.,shade=0.;
   float scale=.217+.114*min(age,1.962);
   float nearBoiler=state.z*(1.-smoothstep(9.,24.,mid));
   for(int j=0;j<4;j++){
     if(j>1&&nearBoiler<.1)break;
     float u=nearBoiler<.1?float(j)-.5:float(j)*.5-.75;
     vec3 q=axis+(u*halfPath)*v;
     vec3 grain=field(q*scale+uv);
     if(nearBoiler>.1){
       vec3 eddy=field(q*(scale*2.271)+uv*.97+.34*grain.gbr);
       grain=mix(grain,eddy,.326*nearBoiler);
     }
     float gas=smoothstep(.424,.646,grain.x+.18*grain.y-.074);
     float volume=max(0.,1.-dot(q,q));
     float f=volume*(.31+.669*volume)*(.041+gas*gas*1.657);
     if(nearBoiler<.1)f*=2.11;
     mass+=f;
     shade+=f*(.66+.37*grain.y+.245*grain.z+.27*q.y);
   }
   float covering=halfPath/max(.07,sizeP.x);
   float alpha=1.-exp(-mass*state.w*covering*.574);
   if(alpha<.002)discard;
   gl_FragColor=vec4(illum*(shade/max(.001,mass))*(1.14-.236*alpha),alpha);
 }`
});
const boilerMist=(()=>{
 const g=new T.PlaneGeometry(1,1),capacity=77+chimneys.length*12;
 const flows=new T.InstancedBufferAttribute(new Float32Array(4*capacity),4);
 flows.setUsage(T.DynamicDrawUsage);
 g.setAttribute("emission",flows);
 const cloud=new T.InstancedMesh(g,vapourLens,capacity);
 cloud.instanceMatrix.setUsage(T.DynamicDrawUsage);
 cloud.frustumCulled=false;world.add(cloud);
 let n=0;
 function steam(x,y,z,w,h,age,jitter,engine,density){
  if(density<.002)return;
  temp.matrix.makeScale(w,h,w);temp.matrix.setPosition(x,y,z);
  cloud.setMatrixAt(n,temp.matrix);flows.setXYZW(n++,age,jitter,engine,density);
 }
 function advance(t){
  n=0;
  // 烟囱中心由构件原点计算，风先使近口的热羽流略微偏转，冷却后向下风侧散开。
  for(let i=0;i<chimneys.length;i++){
   const p=chimneys[i],step=.339,ix=t/step+i*.413;
   for(let j=11;j>=0;j--){
    const q=(j+ix-Math.floor(ix))*step;
    let birth=t-q,seed=i+.127*birth;
    const gust=.237+.065*C(seed*5.31),wave=.071*S(t*1.67+q*1.11+i);
    let w=.108+.191*q;
    steam(p.x+q*(gust+wave),p.y-.054+.747*q,p.z+q*(.097*C(t*.538+q*1.183+i)-.087),
     w,w+.145,q,seed,0,.241*smooth(q/.28)*(1.-smooth((q-1.537)/2.437)));
   }
  }
  // 两缸机车每一轮周四个排汽脉冲。取烟囱的历史刚体位置和出口速度，随气团膨胀衰减。
  const cadence=.068,count=51,jetAngle=Math.atan2(1.935,33),jetR=Math.hypot(33,1.935);
  let ticket=Math.floor(t/cadence);
  for(let i=count-1;i>=0;i--){
   let birth=(ticket-i)*cadence,q=t-birth;
   let axle=angleAt(birth),a=axle+jetAngle;
   let speed=jetR*(angleAt(birth+.018)-angleAt(birth-.018))/.036;
   let drive=clamp(abs(speed)/3.61);
   let phase=.5+.5*C(4.*axle*33/.465+1.271);
   let pressure=.327+drive*(.39+.384*phase);
   let tangent=speed*.346*(1.-Math.exp(-q/.346));
   let wind=(.271+.117*C(.817*birth))*q*(1.-Math.exp(-q*.877));
   let wave=.047*q*S(t*3.31+.464*birth);
   let x=jetR*S(a)+tangent*C(a)+wind+.123*q*S(1.78*t+1.33*q)+wave;
   let z=jetR*C(a)-tangent*S(a)-.37*wind+.137*q*C(t*1.517+1.63*q);
   let y=4.097+q*(1.531+.69*drive+.211*phase)/(1.+.187*q)+.063*q*S(2.17*t+q);
   let swell=smooth(q/.418);
   x+=swell*q*(.153*S(t*.61+birth*4.17)+.049*C(9.49*birth));
   z+=swell*q*(.141*C(t*.611+birth*4.23)+.058*S(9.468*birth));
   y+=q*.109*S(6.23*birth);
   let w=.189+.477*q+.097*q*C(5.36*birth)+.067*phase*swell;
   let h=.208+.413*q+.13*q*S(4.18*birth)+.042*pressure;
   // 拱腹接住上升气团。到达净空上缘后水平铺开，在洞内冷凝、消散。
   const covered=1.-smooth((abs(Math.atan2(x,z)+1.185)-.161)/.021);
   const curving=clamp(abs(Math.hypot(x,z)-33.)+.416*w,0.,2.219);
   let ceiling=3.11+sqrt(2.277**2-curving**2)-.589*h;
   let squeeze=smooth((y-ceiling+.16)/.344)*covered;
   y-=max(0,y-ceiling)*covered;
   h*=1.-.492*squeeze;w*=1.+.252*squeeze;
   let density=(.21+.298*pressure)*smooth(q/.11)*(1.-smooth((q-.66)/2.731))/(1.+.637*q);
   density*=.538+.563*phase;
   if(covered>0)density*=1.-.359*covered;
   density*=1.-.86*squeeze;
   steam(x,y,z,w,h,q,birth*.152,1,density);
   if((ticket-i)%2===0){
    let r=swell*w*.632,b=birth*5.512+.942*t;
    steam(x+r*C(b),y+.421*r*C(b*.513),z+r*S(b),w*.769,h*.708,q,birth*.19+1.588,1,density*swell*.883);
   }
  }
  cloud.count=n;flows.needsUpdate=true;cloud.instanceMatrix.needsUpdate=true;
 }
 return {advance,cloud};
})();
