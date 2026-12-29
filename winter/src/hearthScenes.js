// 桌面比例约为 1 场景单位对应 2.5 mm。室内和球中使用同一右手坐标，球的外半径为 55。
// 这一组通道不参加村内的灯具筛选。焰芯的空间位置、晃动与光强在桌面、眼前和反射里完全共用。
const roomSeed=seed;
seed=891453287;
/* @IMAGES@ */
const windowGlass={value:1},deskHeight=-11.86;
const candleDesign=[
 [-64.2,22.4,7.75,25.2,6.91],
 [64.3,15.8,8.91,35.61,8.21],
 [85.37,29.73,6.117,16.52,4.387]
];
// 环绕相机只改变观察高度，不平移用户设定的焦点。靠近点燃的蜡烛、压盖和礼盒时，
// 在实体外侧开始柔和地越过它们。绕到远端可继续降低，允许看桌面与球壁的收口。
function avoidTable(eye,focus){
 let x=eye.x-focus.x,z=eye.z-focus.z,d=Math.hypot(x,z);
 if(d<.02)return;
 let rise=eye.y;
 function prop(px,pz,r,h,guard){
   let dx=px-focus.x,dz=pz-focus.z,along=(dx*x+dz*z)/(d*d);
   if(along<=.06)return;
   let a=min(1,along);
   let off=Math.hypot(dx-x*a,dz-z*a);
   if(off>r+guard)return;
   const loss=smooth((r+guard-off)/guard);
   const top=focus.y+(h-focus.y)/max(.2,a);
   rise=max(rise,mix(eye.y,top,loss));
 }
 for(let [x,z,r,h,foot] of candleDesign)prop(x,z,r+1.03,deskHeight+foot+h+5.4,15.);
 prop(-92,-24.5,28,32,12);prop(-93.3,9.71,18,11.3,11);prop(96.64,-19.71,23,15.,11);
 eye.y=rise;
}
const roomCapture=new T.WebGLCubeRenderTarget((typeof matchMedia!=="undefined"&&matchMedia("(pointer:coarse)").matches)?256:384,{
 generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,
 type:renderer.capabilities.isWebGL2&&!!contextGL.getExtension('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType
});
const denProbe=new T.CubeCamera(.29,1620,roomCapture);denProbe.position.set(0,17,0);
const nearProps=group(den),baseGroup=group(nearProps),pillars=group(nearProps),furnishings=group(den);
const homeSources=candleDesign.map(([x,z,r,h,foot])=>new T.Vector4(x,deskHeight+foot+h+1.7,z,1));
const denUniform={
 cubeGlass:{value:null},flameHome:{value:homeSources},clock:fireClock,probing:{value:0},
 walnut:pavements.walnutGrain,heartwood:pavements.walnutRelief,cambium:pavements.walnutPores,
 relief:texset.snow_02_nor_gl,fuzz:texset.snow_02_diff,
 fibre:texset.dark_wooden_planks_diff,chisel:texset.dark_wooden_planks_nor_gl,
 tableCast:{value:null},hasBake:{value:0},enameled:{value:null},damask:{value:null},labelVoice:{value:null}
};
let captured=false;
function captureRoom(){
 const prev=renderer.getRenderTarget(),clear=renderer.autoClear;
 denUniform.cubeGlass.value=null;
 renderer.autoClear=true;
 baseGroup.visible=pillars.visible=false;
 denUniform.probing.value=1;
 roomAnimation(fireClock.value);
 denProbe.update(renderer,den);
 renderer.setRenderTarget(prev);
 renderer.autoClear=clear;baseGroup.visible=pillars.visible=true;
 denUniform.probing.value=0;
 denUniform.cubeGlass.value=roomCapture.texture;
 captured=true;
}
function roomAnimation(sec){
 fireClock.value=sec;
 for(let j=0;j<homeSources.length;j++){
   const [x,z,r,h,foot]=candleDesign[j],phase=sec+2.413*j;
   const pulse=.966+.067*S(phase*6.423)+.035*S(11.12*phase)+.021*C(phase*16.231);
   const pitch=.264*S(1.372*phase)+.159*C(5.625*phase)+.081*S(10.153*phase);
   const p=homeSources[j];
   p.set(x+.43+pitch,deskHeight+foot+h+2.217+.247*C(7.187*phase),
      z+.106*S(3.311*phase),pulse*[1.038,1.19,.778][j]);
 }
}
const houseLampsGL=`/* @FRESNEL@ */`;
const hearthMaterial=new T.ShaderMaterial({
 uniforms:denUniform, side:T.DoubleSide,
 vertexShader:`
 attribute vec4 patina,illum;
 varying vec3 P,N,loc;
 varying vec4 dye,exposureMask;
 varying vec2 st;
 void main(){
  vec4 p=modelMatrix*vec4(position,1.);
  P=p.xyz;loc=position;N=normalize(mat3(modelMatrix)*normal);
  st=uv;dye=patina;exposureMask=illum;
  gl_Position=projectionMatrix*viewMatrix*p;
 }`,
 fragmentShader:noiseGL+houseLampsGL+`/* @FRAGMENT@ */`
});
/* @PERF@ */
class HomeKit extends Workshop{
 get simplification(){return .043}
 retainDirect(){
  // 手工接出的单针、针脊没有经过 insert。它们保留原索引，包括最后一组。
  for(let j=this.caught||0;j<this.i.length;j++)this.reduced.push(this.i[j]);
  this.caught=this.i.length;
 }
 insert(geo,x=0,y=0,z=0,rx=0,ry=0,rz=0,w=1,h=1,d=1,warp=null){
  this.retainDirect();
  let alt=warp?null:profileIndices(geo,this.layout,w,h,d,this.simplification);
  lowIndexPool.set(geo,alt||geo.index?.array);
  super.insert(geo,x,y,z,rx,ry,rz,w,h,d,warp);
  this.caught=this.i.length;
  return this;
 }
 surface(u,v,...rest){
  this.layout=[u,v];
  let m=super.surface(u,v,...rest);
  this.layout=null;
  return m;
 }
 finish(g,name,mat=hearthMaterial){
  this.retainDirect();
  const m=super.finish(g,name,mat,0),geo=m.geometry;
  const illumination=new T.Uint8BufferAttribute(new Uint8Array(geo.attributes.position.count*4).fill(255),4,true);
  geo.setAttribute('illum',illumination);
  setHomeFormats(geo);
  if(this.reduced.length>0&&this.reduced.length<geo.index.count*.94){
   const lite=new T.BufferGeometry();
   lite.attributes={...geo.attributes};lite.setIndex(this.reduced);
   lite.name=name+' · 远察';
   lite.boundingSphere=geo.boundingSphere;
   homeVariants.push({m,hi:geo,lite,margin:this.simplification,sphere:new T.Sphere()});
  }
  m.userData.home=true;
  this.p=this.n=this.c=this.uv=this.i=this.reduced=this.rare=null;
  return m;
 }
}
roomAnimation(0);
