import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const W=1920,H=1080, U=W/2,V=H/2;
const views={front:0,left45:45,left90:90,back:180};
const targets={front:[0,V,U,V],left45:[U,V,U,V],left90:[0,0,U,V],back:[U,0,U,V]};
const captions=['FRONT 0°','LEFT 45°','LEFT 90°','BACK 180°'];
// Light neutral lilac is never an overexposed flat white; central fill leaves
// readable separation for the silver hair and no set-horizon line.
const stageColors=['#e9e1f0','#f8f5fb','#eee9f5'], target=new THREE.Vector3(-.015,.955,.075);
const height=2.17, pitch=4.25, distance=5.2;
const boneIds=['C_Hips','C_Head','C_Chest','C_UpperChest','L_Foot','R_Foot','L_ToeBase','R_ToeBase',
 'L_Hand','R_Hand','L_LowerLeg','R_LowerLeg'];
const faces=['Fcl_EYE_Close','Fcl_EYE_Close_L','Fcl_EYE_Close_R','Fcl_EYE_Joy','Fcl_EYE_Joy_L',
 'Fcl_EYE_Joy_R','Fcl_BRW_Fun','Fcl_BRW_Joy','Fcl_MTH_Up','Fcl_MTH_Fun','Fcl_MTH_Joy'];
const p=new THREE.Vector3();
let renderer,stage,canvas,cameras,grid,ctx,frontCopy,frontCtx,captionLayer,rig,mixer,action,
    bones,bonesByName,faceMeshes,faceWitness;
function backdrop() {
  const c=new OffscreenCanvas(768,432), x=c.getContext('2d',{alpha:false});
  const g=x.createLinearGradient(0,0,0,c.height);
  for(let i=0;i<3;i++)g.addColorStop([0,.63,1][i],stageColors[i]);
  x.fillStyle=g;x.fillRect(0,0,c.width,c.height);
  const fill=x.createRadialGradient(397,140,26,397,140,423);
  fill.addColorStop(0,'rgba(255,254,255,0.30)'); fill.addColorStop(1,'rgba(255,254,255,0)');
  x.fillStyle=fill;x.fillRect(0,0,c.width,c.height);
  const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;
  tex.minFilter=tex.magFilter=THREE.LinearFilter;return tex;
}
function camera(yaw){
  const a=THREE.MathUtils.degToRad(yaw),b=THREE.MathUtils.degToRad(pitch),h=height/2,w=h*16/9;
  const c=new THREE.OrthographicCamera(-w,w,h,-h,.02,40);
  c.position.copy(target).add(new THREE.Vector3(-distance*Math.sin(a)*Math.cos(b),distance*Math.sin(b),
                  -distance*Math.cos(a)*Math.cos(b)));
  c.lookAt(target);c.updateMatrixWorld();return c;
}
function gridLayer(){
  const c=new OffscreenCanvas(W,H), x=c.getContext('2d',{alpha:true});
  x.fillStyle='#d5c9e3';
  x.fillRect(U-1,0,2,H);x.fillRect(0,V-1,W,2);
  captions.forEach((text,i)=>{
    const u=i%2*U+26,v=Math.floor(i/2)*V+23;
    x.font='600 20px system-ui,sans-serif'; const a=x.measureText(text).width;
    x.fillStyle='rgba(251,248,254,.92)'; x.beginPath();x.roundRect(u,v,a+27,34,10);x.fill();
    x.fillStyle='#665478';x.textBaseline='middle';x.fillText(text,u+13,v+17);
  });
  return c;
}
function fillStudio(){
  stage.background=backdrop();
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(4.4,4.0),
    new THREE.ShadowMaterial({color:new THREE.Color('#684f80'),opacity:.19,depthWrite:false}));
  floor.rotation.x=-Math.PI/2;floor.position.y=-.00075;floor.receiveShadow=true;stage.add(floor);
  stage.add(new THREE.HemisphereLight('#fffaf7','#bbaace',1.83));
  const key=new THREE.DirectionalLight('#fff6f4',2.05);
  key.position.set(-1.6,9.8,-2.15);key.castShadow=true;
  key.shadow.mapSize.set(1024,1024);Object.assign(key.shadow.camera,{left:-2.1,right:2.1,top:2.1,bottom:-2.1,near:.1,far:12});
  key.shadow.camera.updateProjectionMatrix();key.shadow.bias=-.000085;key.shadow.normalBias=.0033;key.shadow.radius=4.5;
  stage.add(key);
  const fill=new THREE.DirectionalLight('#ecedff',.76);fill.position.set(2.5,3.2,1.9);stage.add(fill);
}
function seek(t){
  action.enabled=true;action.paused=false;mixer.setTime(t);rig.updateMatrixWorld(true);
  return mixer.time;
}
function pose(){
  const ww=Object.fromEntries(Object.entries(bonesByName).filter(([,o])=>o).map(([k,o])=>{
    o.getWorldPosition(p);return [k,[p.x,-p.z,p.y]];
  }));
  const ff=Object.fromEntries(faces.filter(k=>k in faceWitness.morphTargetDictionary).map(k=>[k,faceWitness.morphTargetInfluences[faceWitness.morphTargetDictionary[k]]]));
  return {ww,ff};
}
async function digest(){
  const v=[];for(const b of bones)v.push(...b.matrixWorld.elements);
  for(const m of faceMeshes)v.push(...m.morphTargetInfluences);
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new Float32Array(v)))).map(x=>x.toString(16).padStart(2,'0')).join('');
}
function optical(key,rect=[0,0,W,H]){
  renderer.setScissorTest(true);renderer.setViewport(...rect);renderer.setScissor(...rect);
  renderer.render(stage,cameras[key]);
}
async function zipFront(){
  return await new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(Error('front PNG export failed')),'image/png'));
}
async function capturePair(){
  renderer.shadowMap.needsUpdate=true;
  optical('front');frontCtx.drawImage(canvas,0,0,U,V);
  const front=await zipFront();
  for(const k of ['left45','left90','back'])optical(k,targets[k]);
  ctx.drawImage(canvas,0,0);ctx.drawImage(frontCopy,0,0);ctx.drawImage(captionLayer,0,0);
  const multi=await grid.convertToBlob({type:'image/png'});
  const e=renderer.getContext().getError();
  if(e!==0)throw Error('WebGL error in actual raster '+e);
  return [front,multi];
}
async function save(channel,frame,body) {
  const f=await fetch('/frame/'+channel+'/'+frame,{method:'POST',body});
  if(!f.ok)throw Error(channel+' '+frame+': '+await f.text());
}
globalThis.initSuzu2B=async({clipName,scout})=>{
  canvas=document.createElement('canvas');
  renderer=new THREE.WebGLRenderer({canvas,alpha:false,antialias:true,premultipliedAlpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(1);renderer.setSize(W,H,false);renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.NoToneMapping;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;renderer.shadowMap.autoUpdate=false;
  document.body.append(canvas);
  frontCopy=new OffscreenCanvas(U,V);frontCtx=frontCopy.getContext('2d',{alpha:false});frontCtx.imageSmoothingEnabled=true;frontCtx.imageSmoothingQuality='high';
  grid=new OffscreenCanvas(W,H);ctx=grid.getContext('2d',{alpha:false});ctx.imageSmoothingEnabled=false;
  captionLayer=gridLayer();
  stage=new THREE.Scene();fillStudio();
  cameras=Object.fromEntries(Object.entries(views).map(([k,v])=>[k,camera(v)]));
  const gltf=await new GLTFLoader().loadAsync('/asset.glb');
  if(gltf.animations.length!==1||gltf.animations[0].name!==clipName)throw Error('wrong or extra animation '+gltf.animations.map(a=>a.name));
  const clip=gltf.animations[0],first=Math.min(...clip.tracks.map(a=>a.times[0])),last=Math.max(...clip.tracks.map(a=>a.times.at(-1)));
  if(!scout&&(Math.abs(first)>2e-5||Math.abs(20-last)>2e-5||Math.abs(clip.duration-20)>2e-5))throw Error('requires exact portable timeline t=0–20: '+[first,last,clip.duration]);
  rig=gltf.scene;stage.add(rig);bones=[];faceMeshes=[];
  let meshes=0,skinned=0,triangles=0;
  rig.traverse(o=>{
    if(o.isBone)bones.push(o);
    if(o.morphTargetInfluences?.length)faceMeshes.push(o);
    if(o.isMesh){
      meshes++;skinned+=o.isSkinnedMesh?1:0;
      triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
      o.castShadow=!(Array.isArray(o.material)?o.material.some(m=>m.transparent):o.material.transparent);
      if(o.isSkinnedMesh)o.frustumCulled=false;
    }
  });
  bonesByName=Object.fromEntries(boneIds.map(k=>[k,rig.getObjectByName('J_Bip_'+k)]));
  faceWitness=faceMeshes.find(o=>o.morphTargetDictionary?.Fcl_EYE_Close!==undefined&&
                                  o.morphTargetDictionary?.Fcl_EYE_Joy_L!==undefined);
  if(bones.length!==186||!skinned||!faceWitness||!bonesByName.C_Hips||!bonesByName.C_Head||!bonesByName.L_Hand||!bonesByName.R_Hand)
    throw Error('wrong physical asset skeleton or face '+JSON.stringify({bones:bones.length,skinned,face:!!faceWitness,mesh:meshes}));
  mixer=new THREE.AnimationMixer(rig);action=mixer.clipAction(clip);
  action.setLoop(THREE.LoopOnce,1);action.clampWhenFinished=true;action.play();
  const f=[];
  for(const n of [1,58,74,85,105,127,177,190,300,395,404,405,420,460,498,511,592,600,601]){
    seek(Math.min((n-1)/30,last));f.push({frame:n,...pose()});
  }
  const bounds=f[0].ww.C_Hips.map((a,i)=>Math.max(...f.map(q=>q.ww.C_Hips[i]))-Math.min(...f.map(q=>q.ww.C_Hips[i])));
  if(!scout&&(Math.abs(bounds[0]-.9828749)>.001||Math.abs(bounds[1]-.6207283)>.001||Math.abs(bounds[2]-.2410811)>.001))
    throw Error('portable clip lacks accepted 2A actual playback hip chronology: '+JSON.stringify(bounds));
  seek(0);
  const gl=renderer.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info');
  return {clip:{name:clip.name,first,last,duration:clip.duration,channels:clip.tracks.length},
    bones:bones.length,meshes,skinned,triangles,faceTargets:Object.keys(faceWitness.morphTargetDictionary).length,selectedRealWitness:f,locked3dHipSpan_m:bounds,
    optics:{pixels:[W,H],target_glTF_m:target.toArray(),height_m:height,pitch_deg:pitch,background_srgb:stageColors,
      shadow:'per-frame real projected shadow from actual opaque mesh; same pose and shadow map across the four physical cameras',
      view_sequence:['front','left45','left90','back'],
      all_same_orthographic_projection:true,cameras:Object.fromEntries(Object.entries(cameras).map(([k,c])=>[k,{yaw_cw:views[k],
        blender_xyz:[c.position.x,-c.position.z,c.position.y],glTF_xyz:c.position.toArray(),projection:c.projectionMatrix.toArray()}])),
      grid_front:'same native front raster downsampled 2:1, other views genuine independent native 960x540 viewport rays'},
    device:dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),three:THREE.REVISION,msaaSamples:gl.getParameter(gl.SAMPLES)};
};
globalThis.backgroundSuzu2B=async()=>{
  rig.visible=false;const [front,multi]=await capturePair();rig.visible=true;
  await Promise.all([save('front',0,front),save('multi',0,multi)]);
};
globalThis.captureSuzu2B=async(frame)=>{
  const t=(frame-1)/30,observed=seek(t), witness=pose(), hash=await digest();
  if(Math.abs(t-observed)>1e-8)throw Error('seek jitter on frame '+frame+' '+observed);
  const [front,multi]=await capturePair();
  await Promise.all([save('front',frame,front),save('multi',frame,multi)]);
  return {observed,hash,...witness};
};
