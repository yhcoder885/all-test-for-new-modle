// 薄冰面和木桥在同一世界高度。所有刀痕都记录世界坐标，摄影机回到岸边再重绘时不会跟着漂移。
const cutPass=new T.Scene(),icePulse={value:0},cutTotal=3584;
const cutTarget=new T.WebGLRenderTarget(1536,1152,{
 format:renderer.capabilities.isWebGL2?T.RedFormat:T.RGBAFormat,
 depthBuffer:false,stencilBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter
});
const marksGeo=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(2,2));
const skatePath=new T.InstancedBufferAttribute(new Float32Array(cutTotal*4),4).setUsage(T.DynamicDrawUsage);
const skateLoad=new T.InstancedBufferAttribute(new Float32Array(cutTotal*3),3).setUsage(T.DynamicDrawUsage);
marksGeo.setAttribute('tracePair',skatePath);marksGeo.setAttribute('loadAge',skateLoad);
marksGeo.instanceCount=0;
const skatedLine=mesh(cutPass,marksGeo,new T.ShaderMaterial({
 transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending,uniforms:{clock:icePulse},
 vertexShader:`
 attribute vec4 tracePair;
 attribute vec3 loadAge;
 uniform float clock;
 varying vec4 sheath;
 void main(){
  vec2 axis=tracePair.zw-tracePair.xy;
  float len=max(.0001,length(axis));axis/=len;
  vec2 side=vec2(-axis.y,axis.x);
  vec2 q=tracePair.xy+axis*(uv.x*(len+.019)-.0095)+side*(uv.y-.5)*.052;
  float age=max(0.,clock-loadAge.z);
  float force=mix(loadAge.x,loadAge.y,uv.x)*(1.-smoothstep(4.,28.,age));
  sheath=vec4(uv.y*2.-1.,force,uv.x,len+.019);
  gl_Position=vec4((q+vec2(17.,0.))/vec2(8.,6.),0.,1.);
 }`,
 fragmentShader:`
 varying vec4 sheath;
 void main(){
  float a=abs(sheath.x);
  float v=.52*exp(-a*a*33.)+.16*exp(-a*a*4.);
  gl_FragColor=vec4(v*sheath.y*smoothstep(0.,.011,min(sheath.z,1.-sheath.z)*sheath.w),0.,0.,1.);
 }`
}));
skatedLine.frustumCulled=false;
let lastBladeTime=-20,headBlade=0;
function traceEdges(){
 const clock=t+townClock;
 const step=clock-lastBladeTime;
 if(step<.003&&step>=0)return;
 const contiguous=step<.297&&step>0;
 lastBladeTime=clock;
 icePulse.value+=contiguous?step:Math.min(.1,Math.abs(step));
 let changed=false;
 for(let i=0;i<5&&i<people.length;i++){
  let {legs,g}=people[i];
  if(!legs||!g||Math.abs(g.position.x+17)>7.65)continue;
  g.updateMatrixWorld(true);
  for(let leg of legs){
   const steel=V(0,-.117,.053).applyMatrix4(leg.ankle.matrixWorld),old=leg.lastScratch;
   const force=1.-smooth((steel.y-.04)/.042);
   const d=old?Math.hypot(steel.x-old.x,steel.z-old.z):1;
   if(d<.028&&contiguous&&force>.03)continue;
   if(contiguous&&old&&d>.0001&&d<.549&&force+old.load>.13){
    const k=headBlade++%cutTotal;
    skatePath.setXYZW(k,old.x,old.z,steel.x,steel.z);
    skateLoad.setXYZ(k,old.load,force,icePulse.value);
    changed=true;
   }
   leg.lastScratch={x:steel.x,z:steel.z,load:force};
  }
 }
 if(changed){
  skatePath.needsUpdate=skateLoad.needsUpdate=true;
  marksGeo.instanceCount=Math.min(headBlade,cutTotal);
 }
}
function writeEdges(){
 const w=chosenQuality==="low"?832:chosenQuality==="high"?2048:touch?1248:1536;
 if(cutTarget.width!==w)cutTarget.setSize(w,w*3/4);
 renderer.setRenderTarget(cutTarget);
 renderer.clear(true,false,false);
 if(marksGeo.instanceCount>0)renderer.render(cutPass,quadCam);
}
const iceStrength={value:0};
const iceResolution={value:new T.Vector2(1/512,1/300)};
const iceUniform={
 mirror:{value:lakeRT.texture},proj:{value:mirrorMat},amount:iceStrength,
 marks:pavements.stressMap,blades:{value:cutTarget.texture},frost:texset.snow_02_nor_gl,
 snowTone:texset.snow_02_diff,lamps:nearestLight,road:pavements.roadFlux,refStep:iceResolution,
 cutTime:icePulse,skyGrid:pavements.irradiance,gridCafe:cafePower
};
const lake=mesh(world,new T.CircleGeometry(1,194),new T.ShaderMaterial({
 uniforms:iceUniform,
 vertexShader:`
 uniform mat4 proj;varying vec4 vRef;varying vec3 w;
 void main(){vec4 pos=modelMatrix*vec4(position,1.);w=pos.xyz;vRef=proj*pos;gl_Position=projectionMatrix*viewMatrix*pos;}`,
 fragmentShader:`/* @ICE@ */`
}),-17,.035,0);
lake.scale.set(8,6,1);
lake.rotation.x=-pi/2;
