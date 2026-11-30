import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const W=1920,H=1080;
// Y-up glTF: Blender +Y fronts toward −Z. Anatomical left is −X.
// Physical cameras share same projection, with no position/scale follow.
const angles={front:0,left45:45,left90:90,back:180};
const target=new THREE.Vector3(0,0.83,0);
const distance=5,height=2.04,pitch=3;
const backdrop_colors=['#e1d9e9','#eeeaf3','#e6deeb'];
function makeBackdrop() {
  const plate=new OffscreenCanvas(512,294);
  const ctx=plate.getContext('2d',{alpha:false,colorSpace:'srgb'});
  const falloff=ctx.createLinearGradient(0,0,0,294);
  backdrop_colors.forEach((c,i)=>falloff.addColorStop([0,.58,1][i],c));
  ctx.fillStyle=falloff;ctx.fillRect(0,0,512,294);
  const halo=ctx.createRadialGradient(256,122,20,256,122,306);
  halo.addColorStop(0,'rgba(255,252,255,0.19)');
  halo.addColorStop(1,'rgba(255,252,255,0.0)');
  ctx.fillStyle=halo; ctx.fillRect(0,0,512,294);
  const tex=new THREE.CanvasTexture(plate);
  tex.colorSpace=THREE.SRGBColorSpace;
  tex.minFilter=tex.magFilter=THREE.LinearFilter;
  return tex;
}
const neutralLights={hemisphere:2.1,key:2.2,fill:0.7};
let stage, renderer, canvas, actions, cameras, model, modelJoints, headSignals, witness;
const witnessNames=['C_Hips','C_Head','C_Chest','L_UpperLeg','R_UpperLeg','L_Foot','R_Foot',
                    'L_ToeBase','R_ToeBase','L_UpperArm','R_UpperArm','L_Hand','R_Hand'];
const projection=new THREE.Vector3();
const desiredMorphs=['Fcl_EYE_Close','Fcl_EYE_Close_L','Fcl_EYE_Close_R','Fcl_EYE_Joy','Fcl_EYE_Joy_L','Fcl_EYE_Joy_R',
                     'Fcl_MTH_Up','Fcl_MTH_Fun','Fcl_MTH_A','Fcl_MTH_Joy'];
let faceWitness;
const pairs=[
  ['left45',960,540],['left90',0,0],['back',960,0],
];
let opticalCopy, photo2D, gridCanvas, grid2D;
function makeFrontCopy() {
  opticalCopy=new OffscreenCanvas(960,540);
  photo2D=opticalCopy.getContext('2d',{alpha:false,colorSpace:'srgb'});
  photo2D.imageSmoothingEnabled=true; photo2D.imageSmoothingQuality='high';
  gridCanvas=new OffscreenCanvas(W,H);
  grid2D=gridCanvas.getContext('2d',{alpha:false,colorSpace:'srgb'});
  grid2D.imageSmoothingEnabled=false;
}
async function gridPng() {
  grid2D.drawImage(canvas,0,0);
  grid2D.drawImage(opticalCopy,0,0);
  return gridCanvas.convertToBlob({type:'image/png'});
}

function ortho(yaw) {
  const a=yaw*Math.PI/180,b=pitch*Math.PI/180;
  const h=height/2,w=h*W/H;
  const p=target.clone().add(new THREE.Vector3(-distance*Math.sin(a)*Math.cos(b),distance*Math.sin(b),-distance*Math.cos(a)*Math.cos(b)));
  const camera=new THREE.OrthographicCamera(-w,w,h,-h,0.02,50);
  camera.position.copy(p); camera.lookAt(target); camera.updateMatrixWorld();
  return camera;
}
function syncPose(t) {
  const {clip,action,mixer}=actions;
  // AnimationMixer#setTime is an absolute seek. Clamp final float32 glTF time,
  // not f/30 wall-clock at H.264 presentation nor the source ramp.
  action.enabled=true; action.paused=false;
  const requestedTime=Math.min(t,clip.duration);
  mixer.setTime(requestedTime);
  model.updateMatrixWorld(true);
  return mixer.time;
}
function observeFace() {
  const out={};
  for(const key of desiredMorphs){
    const i=faceWitness.morphTargetDictionary[key];
    if(i!==undefined)out[key]=faceWitness.morphTargetInfluences[i];
  }
  return out;
}
function observeJoints() {
  const state={};
  for(const [n,b] of Object.entries(witness)) {
    b.getWorldPosition(projection);
    state[n]=[projection.x,-projection.z,projection.y];
  }
  return state;
}
function physicalMotion(count) {
  const frames=[], yaws=[];
  for(let f=0;f<count;f++){
    syncPose(f/30);
    const row=observeJoints();frames.push(row);
    const [lx,ly]=row.L_UpperLeg,[rx,ry]=row.R_UpperLeg;
    const yaw=Math.atan2(ry-ly,rx-lx)*180/Math.PI;
    if(!f)yaws.push(yaw);
    else yaws.push(yaws.at(-1)+((yaw-yaws.at(-1)+540)%360-180));
  }
  const series=(name,axis)=>frames.map(row=>row[name][axis]);
  const span=(name,axis)=>Math.max(...series(name,axis))-Math.min(...series(name,axis));
  const xz=name=>[span(name,0),span(name,1)];
  const turns=yaws[Math.min(count-1,345)]-yaws[225]; // 7.5s–11.5s
  return {turn_phrase_heading_delta:turns,turn_phrase_heading_delta_abs:Math.abs(turns),
    hip_span_xz_m:xz('C_Hips'),left_step_range_xz_m:Math.hypot(...xz('L_Foot')),right_step_range_xz_m:Math.hypot(...xz('R_Foot')),
    wrist_y_span_m:['L_Hand','R_Hand'].map(k=>span(k,2)),ankle_y_span_m:['L_Foot','R_Foot'].map(k=>span(k,2)),
    yaw_degrees_at_native_f1_f226_f274_f346_f450:[0,225,273,Math.min(count-1,345),count-1].map(f=>yaws[f]),
    method:'Per-source-sample bony world witness over exact 30 fps; angles from independent hip rail'};
}
async function digestPose() {
  // Include evaluated world matrices for every loaded joint plus actual morph influences.
  // This is a provenance stamp, not a replacement for image/physical collision QA.
  const leaf=[];
  for(const j of modelJoints) leaf.push(...j.matrixWorld.elements);
  for(const m of headSignals) leaf.push(...m.morphTargetInfluences);
  const dig=await crypto.subtle.digest('SHA-256',new Float32Array(leaf));
  return Array.from(new Uint8Array(dig)).map(x=>x.toString(16).padStart(2,'0')).join('');
}
function view(view,x=0,y=0,w=W,h=H) {
  renderer.setScissorTest(true); renderer.setViewport(x,y,w,h); renderer.setScissor(x,y,w,h);
  renderer.render(stage,cameras[view]);
}
async function png() {
  const v=await new Promise((yes,no)=>canvas.toBlob(b=>b?yes(b):no(Error('WebGL canvas PNG failed')),'image/png'));
  return v;
}
async function sendPng(name,frame,bytes) {
  const r=await fetch('/r/'+name+'/'+frame,{method:'POST',body:bytes});
  if(!r.ok)throw Error('storing PNG failed: '+name+' '+frame+' '+await r.text());
}
function floor() {
  const mat=new THREE.ShadowMaterial({opacity:.20,color:new THREE.Color('#4c3658'),depthWrite:false});
  const plate=new THREE.Mesh(new THREE.PlaneGeometry(24,24),mat);
  plate.rotation.x=-Math.PI/2; plate.position.y=-.0018; plate.receiveShadow=true; stage.add(plate);
}
globalThis.suzuInit=async ({expectedClip,fixture,count})=>{
  canvas=document.createElement('canvas');
  renderer=new THREE.WebGLRenderer({canvas,alpha:false,antialias:true,premultipliedAlpha:false,
    preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(1);renderer.setSize(W,H,false);
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.NoToneMapping;
  renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate=false;
  document.body.append(canvas);
  makeFrontCopy();
  stage=new THREE.Scene();
  stage.background=makeBackdrop();
  cameras=Object.fromEntries(Object.entries(angles).map(([id,angles])=>[id,ortho(angles)]));
  const sky=new THREE.HemisphereLight('#fff6f1','#b2a3c6',neutralLights.hemisphere);
  stage.add(sky);
  const key=new THREE.DirectionalLight('#fff4eb',neutralLights.key);
  key.position.set(-1.50,7.80,-1.40);
  key.castShadow=true;
  key.shadow.mapSize.set(1024,1024);
  Object.assign(key.shadow.camera,{left:-2,right:2,top:2,bottom:-2,near:.15,far:12});
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.bias=-.00007;key.shadow.normalBias=.003;key.shadow.radius=3.4;
  stage.add(key);
  const fill=new THREE.DirectionalLight('#e9edff',neutralLights.fill);
  fill.position.set(1.7,3.8,3); stage.add(fill);
  floor();
  const gltf=await new GLTFLoader().loadAsync('/source.glb');
  const exact=gltf.animations.filter(x=>x.name===expectedClip);
  if(exact.length!==1||(!fixture&&gltf.animations.length!==1))
    throw Error('expected exactly production clip "'+expectedClip+'"; got '+gltf.animations.map(x=>x.name).join(', '));
  model=gltf.scene;
  modelJoints=[]; headSignals=[];
  let meshCount=0,skinnedCount=0,triangleCount=0;
  model.traverse(m=>{
    if(m.isBone) modelJoints.push(m);
    if(m.morphTargetInfluences?.length) headSignals.push(m);
    if(m.isMesh){
      ++meshCount;if(m.isSkinnedMesh) ++skinnedCount;
      triangleCount+=(m.geometry.index?.count??m.geometry.attributes.position.count)/3;
      // Existing jacket, hair, body cast real lights. Eyelash/iris transparencies
      // don't cast full rectangular shadow; never change original material/geometry.
      m.castShadow=!m.material.transparent;
      if(m.isSkinnedMesh)m.frustumCulled=false; // rest-pose bounds don't contain spun arms
    }
  });
  witness=Object.fromEntries(witnessNames.map(n=>[n,model.getObjectByName('J_Bip_'+n)]));
  faceWitness=headSignals.find(m=>m.morphTargetDictionary?.Fcl_EYE_Close!==undefined);
  if(!faceWitness)throw Error('missing preserved native closure morph');
  if(Object.values(witness).some(b=>!b?.isBone))throw Error('missing anatomically referenced witness joints');
  if(!meshCount||!skinnedCount||!modelJoints.length||!headSignals.length) throw Error('model must have real skinned meshes, joints and face morphs');
  const clip=exact[0], first=Math.min(...clip.tracks.map(x=>x.times[0])),last=Math.max(...clip.tracks.map(x=>x.times.at(-1)));
  stage.add(model);
  const mixer=new THREE.AnimationMixer(model),action=mixer.clipAction(clip);
  action.setLoop(THREE.LoopOnce,1); action.clampWhenFinished=true; action.play();
  actions={clip,action,mixer};
  const motion=fixture?null:physicalMotion(count);
  syncPose(0);
  const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info');
  return {
    renderer:{revision:THREE.REVISION,context:gl.getParameter(gl.VERSION),
      device:debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
      samples:gl.getParameter(gl.SAMPLES),canvas_device_resolution:[canvas.width,canvas.height]},
    meshCount,skinnedCount,triangleCount,bones:modelJoints.length,morph_meshes:headSignals.length,
    clip:{name:clip.name,duration:clip.duration,tracks:clip.tracks.length,first,last},physical_motion:motion,
    stage:{background:{palette_srgb:backdrop_colors,no_hard_horizon:true,contact_shadow:"real animated shadow projection, raised diffuse stage key"},cameras:Object.fromEntries(Object.entries(cameras).map(([name,c])=>[name,
      {glTF_xyz:c.position.toArray(),blender_xyz:[c.position.x,-c.position.z,c.position.y],ortho_matrix:c.projectionMatrix.toArray(),yaw_degrees:angles[name]}])),
      locked_target_gltf_xyz:target.toArray(),view_height_m:height,view_distance_m:distance,pitch_degrees:pitch,
      no_auto_frame:true,grid_front:"from same native 1920x1080 optical frame, half scaled by Canvas2D",
      grid_other_cameras:"true independent 960x540 camera viewports",light_intensities:neutralLights,shadow_size:1024},
  };
};
globalThis.suzuCapture=async ({f,time,normal,peak})=>{
  const observed=syncPose(time), pose=await digestPose(), joints=observeJoints(), face=observeFace();
  renderer.shadowMap.needsUpdate=true; // exactly once for this pose across all the cameras
  if(normal){
    view('front'); photo2D.drawImage(canvas,0,0,960,540); const a=await png();
    for(const [name,x,y] of pairs)view(name,x,y,960,540);
    const b=await gridPng();
    await Promise.all([sendPng('front',f,a),sendPng('multi',f,b)]);
  }
  if(peak){view(peak);await sendPng('peak_'+peak,f,await png());}
  const drawError=renderer.getContext().getError();
  if(drawError!==0)throw Error('WebGL reported a draw error: '+drawError);
  return {observed,pose,joints,face};
};
