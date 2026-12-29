// 骨架投到世界 xz 平面，按胶囊体分段。雪地和湖面的着色器在自己的实际高度上接收，不叠悬空的透明平面。
// 以空间位置而非镜头选择两盏主灯，远处和遮挡处通过离线能量项调制。
const actorCast=new T.Group(),footShade=new T.Group();
const movingShadeRT=new T.WebGLRenderTarget(1024,1024,{
 format:renderer.capabilities.isWebGL2?T.RedFormat:T.RGBAFormat,
 type:T.UnsignedByteType,depthBuffer:false,stencilBuffer:false,
 minFilter:T.LinearFilter,magFilter:T.LinearFilter
});
const shadeSquare={value:new T.Vector3(0,0,1/32)};
const figurePass=new T.Scene();
const shadowGeom=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(2,2));
let shadowJ=0;
const capsule=new T.InstancedBufferAttribute(new Float32Array(720*4),4).setUsage(T.DynamicDrawUsage);
const widths=new T.InstancedBufferAttribute(new Float32Array(720*3),3).setUsage(T.DynamicDrawUsage);
shadowGeom.setAttribute('poles',capsule);shadowGeom.setAttribute('params',widths);
const silhouettes=mesh(figurePass,shadowGeom,new T.ShaderMaterial({
 transparent:true,depthWrite:false,depthTest:false,blending:T.AdditiveBlending,uniforms:{square:shadeSquare},
 vertexShader:`attribute vec4 poles;attribute vec3 params;
 varying vec4 bar;varying vec2 xy;varying vec3 measure;uniform vec3 square;
 void main(){
  float r=params.x+params.y;
  vec2 p=mix(min(poles.xy,poles.zw)-r,max(poles.xy,poles.zw)+r,uv);
  bar=poles;xy=p;measure=params;
  gl_Position=vec4((p-square.xy)*(square.z*2.),0.,1.);
 }`,
 fragmentShader:`varying vec4 bar;varying vec2 xy;varying vec3 measure;
 void main(){
  vec2 a=xy-bar.xy,u=bar.zw-bar.xy;
  float d=length(a-u*clamp(dot(u,a)/max(.00001,dot(u,u)),0.,1.));
  float m=1.-smoothstep(max(0.,measure.x-measure.y),measure.x+measure.y,d);
  gl_FragColor=vec4(m*measure.z,0.,0.,1.);
 }`
}));
silhouettes.frustumCulled=false;
const together={slingShadow:{value:movingShadeRT.texture},squareShade:shadeSquare};
Object.assign(snowRoad.material.uniforms,together);Object.assign(lake.material.uniforms,together);
function shadows(){
 const eye=cam.position;
 const span=chosenQuality==='low'?30:36;
 const texels=chosenQuality==='low'?512:touch?896:1024;
 if(movingShadeRT.width!==texels)movingShadeRT.setSize(texels,texels);
 const step=span/texels;
 const cx=Math.round(eye.x/step)*step,cz=Math.round(eye.z/step)*step;
 shadeSquare.value.set(cx,cz,1/span);
 shadowJ=0;
 function add(a,b,r,soft,power){
  if(shadowJ>=capsule.count||power<.001)return;
  capsule.setXYZW(shadowJ,a.x,a.z,b.x,b.z);
  widths.setXYZ(shadowJ,r,soft,power);shadowJ++;
 }
 for(let i=0;i<Math.min(21,people.length);i++){
  const {g,legs,head,torso,arms}=people[i];
  const dx=g.position.x-cx,dz=g.position.z-cz;
  if(!legs||Math.max(abs(dx),abs(dz))>span*.5+2)continue;
  let s=g.scale.x;
  const visible=1-smooth((Math.max(abs(dx),abs(dz))/span-.38)*8.4);
  if(visible<.001)continue;
  if(!g.userData.near)g.updateMatrixWorld(true);
  let p=g.position;
  const pt=a=>V().setFromMatrixPosition(a.matrixWorld);
  const pelvis=pt(torso),crown=pt(head);crown.y+=.147*s;
  let y0=i<5?.035:terrainHeight(p.x,p.z);
  let ambient=V(pelvis.x,0,pelvis.z);
  add(ambient,p,.208*s,.39*s,.155*visible);
  let joints=[];
  for(let l of legs){
   let ankle=pt(l.ankle),knee=pt(l.knee),hip=pt(l.hip);
   let toe=V(0,-.073,.152).applyMatrix4(l.ankle.matrixWorld),heel=V(0,-.073,-.045).applyMatrix4(l.ankle.matrixWorld);
   let height=Math.max(.0,ankle.y-y0-(i<5?.153:.101)*s);
   add(heel,toe,.068*s,.036+height*.48,.697*visible*(1-smooth(height/.245)));
   add(heel,toe,.125*s,.145+height*.67,.22*visible*(1-smooth(height/.48)));
   joints.push([hip,knee,.128],[knee,ankle,.093],[toe,ankle,.067]);
  }
  joints.push([pelvis,pt(head),.215],[crown,crown,.149]);
  if(arms)for(let arm of arms){
   if(arm.shoulder&&arm.elbow)joints.push([pt(arm.shoulder),pt(arm.elbow),.082]);
  }
  let first=null,second=null,w0=.0,w1=.0;
  for(let l of emitters){
   if(l.y<2.02)continue;
   let w=l.w*(l.cafe?cafePower.value:1)/(.97+(p.x-l.x)**2+(p.z-l.z)**2);
   if(w>w0){second=first;w1=w0;first=l;w0=w}
   else if(w>w1){second=l;w1=w}
  }
  for(let [l,weight] of [[first,w0],[second,w1]]){
   if(!l||weight<.031)continue;
   const intensity=visible*.363*weight/(w0+w1+.13)*smooth((weight-.031)/.071);
   const project=a=>{
    let h=clamp(a.y-y0,.0,2.13);
    let k=h/max(.82,l.y-y0-h);
    const x=a.x-l.x,z=a.z-l.z;
    k=min(k,3.27/max(.4,Math.hypot(x,z)));
    return V(a.x+x*k,h,a.z+z*k);
   };
   for(let [a,b,r] of joints){
    let from=project(a),to=project(b),h=.5*(to.y+from.y);
    add(from,to,r*s*(1.+h*.31),.049+h*.116,intensity*(1.-h*.19));
   }
  }
 }
 capsule.needsUpdate=widths.needsUpdate=true;
 shadowGeom.instanceCount=shadowJ;
}
function projectShadows(){
 renderer.setRenderTarget(movingShadeRT);
 renderer.clear(true,false,false);
 if(shadowJ&&Math.hypot(cam.position.x,cam.position.z)<55){
  let u=renderer.shadowMap.needsUpdate;renderer.shadowMap.needsUpdate=false;
  renderer.render(figurePass,quadCam);
  renderer.shadowMap.needsUpdate=u;
 }
}
