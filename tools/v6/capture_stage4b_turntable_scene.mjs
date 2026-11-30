import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const W=1920,H=1080, V=THREE.Vector3;
const target=new V(.021,.818,0),distance=5.5,height=1.925,pitch=2.2;
let renderer,scene,cam,canvas,model,poseHash;
const film=['#e6e7f0','#f0edf6','#e4e4ef'];
function backdrop(){
  const p=new OffscreenCanvas(768,432),c=p.getContext('2d',{alpha:false,colorSpace:'srgb'});
  const g=c.createLinearGradient(0,0,0,432);
  film.forEach((v,i)=>g.addColorStop([0,.58,1][i],v));
  c.fillStyle=g;c.fillRect(0,0,768,432);
  const h=c.createRadialGradient(384,187,19,384,187,352);
  h.addColorStop(0,'rgba(254,253,255,0.26)');h.addColorStop(1,'rgba(254,253,255,0)');
  c.fillStyle=h;c.fillRect(0,0,768,432);
  const tex=new THREE.CanvasTexture(p);tex.colorSpace=THREE.SRGBColorSpace;tex.minFilter=tex.magFilter=THREE.LinearFilter;
  return tex;
}
function addLamps(){
  const sky=new THREE.HemisphereLight('#fff7f4','#bab1d1',2.06);scene.add(sky);
  const key=new THREE.DirectionalLight('#fff3eb',2.02);
  key.position.set(-2.5,7.3,-3);key.castShadow=true;key.shadow.mapSize.set(2048,2048);
  Object.assign(key.shadow.camera,{left:-1.65,right:1.65,top:1.75,bottom:-1.75,near:.1,far:12});
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.bias=-.000007;key.shadow.normalBias=.002;scene.add(key);
  const rim=new THREE.DirectionalLight('#e9edff',.87);rim.position.set(2.3,3.7,3.4);scene.add(rim);
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(24,24),new THREE.ShadowMaterial({
    opacity:.195,color:new THREE.Color('#58516f'),depthWrite:false}));
  floor.position.y=-.0018;floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
}
function aim(deg){
  const a=deg*Math.PI/180,b=pitch*Math.PI/180;
  cam.position.copy(target).add(new V(-distance*Math.sin(a)*Math.cos(b),distance*Math.sin(b),-distance*Math.cos(a)*Math.cos(b)));
  cam.lookAt(target);cam.updateMatrixWorld();
}
async function digestState(bones,face){
  const dst=[];
  for(const b of bones)dst.push(...b.matrixWorld.elements);
  dst.push(...face.morphTargetInfluences);
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new Float32Array(dst)))).map(x=>x.toString(16).padStart(2,'0')).join('');
}
globalThis.bootTurntable=async ({expectedModelSha})=>{
  canvas=document.createElement('canvas');
  renderer=new THREE.WebGLRenderer({canvas,alpha:false,antialias:true,preserveDrawingBuffer:true});
  renderer.setPixelRatio(1);renderer.setSize(W,H,false);
  renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;
  // The actor/lights are held: the real cast shadow is computed once per
  // graphics context, then every truly new camera projects it independently.
  renderer.shadowMap.autoUpdate=false;
  document.body.append(canvas);
  scene=new THREE.Scene();scene.background=backdrop();addLamps();
  const hs=height/2;cam=new THREE.OrthographicCamera(-hs*W/H,hs*W/H,hs,-hs,.02,50);
  const g=await new GLTFLoader().loadAsync('/model.glb');
  const response=await fetch('/pose.json');if(!response.ok)throw Error('missing native hero pose');
  const pose=await response.json();
  if(pose.signed_GLTF_sha256!==expectedModelSha||pose.base_approved_Blender_frame!==1||
     !pose.native_skin_geometry_not_modified)throw Error('pose and verified portrait model do not match');
  if(g.animations.length!==1||g.animations[0].name!=='Suzu V6 | Starlight Step'||g.animations[0].duration!==15)
    throw Error('legacy or wrong portable model');
  model=g.scene;scene.add(model);const joints=[],faces=[];let meshCount=0;
  model.traverse(m=>{
    if(m.isBone)joints.push(m);
    if(m.isMesh){meshCount++;m.castShadow=!m.material.transparent;if(m.isSkinnedMesh)m.frustumCulled=false;}
    if(m.morphTargetDictionary?.Fcl_MTH_Up!==undefined)faces.push(m);
  });
  // 179 native GLB logical meshes are split into 207 render primitives by
  // GLTFLoader. Test each real morph-bearing face primitive as well.
  if(joints.length!==186||meshCount!==207||!faces.length||faces.some(f=>f.morphTargetInfluences.length!==57))
    throw Error('scene is not signed V6: '+JSON.stringify([joints.length,meshCount,faces.map(f=>f.morphTargetInfluences.length)]));
  const mixer=new THREE.AnimationMixer(model),a=mixer.clipAction(g.animations[0]);a.play();mixer.setTime(0);
  model.updateMatrixWorld(true);
  const mats=new Map(joints.map(b=>[b.name,b.matrixWorld.clone()]));
  const all=pose.bone_deltas_gltf_column_major;
  if(mats.size!==186||Object.keys(all).length!==186||Object.keys(all).some(n=>!mats.has(n)))throw Error('bone pose mismatch');
  for(const bone of joints){
    const delta=new THREE.Matrix4().fromArray(all[bone.name]),want=delta.multiply(mats.get(bone.name));
    bone.parent.updateWorldMatrix(true,false);
    const base=bone.parent.matrixWorld.clone().invert();
    base.multiply(want).decompose(bone.position,bone.quaternion,bone.scale);
    bone.updateMatrix();bone.updateWorldMatrix(false,false);
  }
  for(const face of faces){
    face.morphTargetInfluences.fill(0);
    for(const [n,val]of Object.entries(pose.held_face)){
      if(face.morphTargetDictionary[n]===undefined)throw Error('native face morph missing '+n);
      face.morphTargetInfluences[face.morphTargetDictionary[n]]=val;
    }
  }
  model.updateMatrixWorld(true);
  const requested=['J_Bip_C_Head','J_Bip_C_Hips','J_Bip_L_Hand','J_Bip_R_Hand','J_Bip_L_Foot','J_Bip_R_Foot'];
  let deltaPos=0;
  for(const n of requested){
    const j=model.getObjectByName(n),d=j.getWorldPosition(new V());
    const v=pose.native_hero_joint_xyz_m[n],raw=new V(v[0],v[2],-v[1]);
    deltaPos=Math.max(deltaPos,d.distanceTo(raw));
  }
  if(deltaPos>.00012)throw Error('native→portable held-pose joint reference diverged: '+deltaPos);
  poseHash=await digestState(joints,faces[0]);
  aim(0);renderer.shadowMap.needsUpdate=true;renderer.render(scene,cam);
  const gl=renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info');
  return {joints:joints.length,meshes:meshCount,heldPoseHash:poseHash,native_joint_max_error_m:deltaPos,
    frame_px:[W,H],view_height_m:height,azimuth_zero:'+Y in Blender',pitch_degrees:pitch,
    background_palette:film,fixed_shadow_map_resolution:2048,
    renderer:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
    MSAA_samples:gl.getParameter(gl.SAMPLES)};
};
globalThis.turntableSample=async (f,degrees)=>{
  aim(degrees);renderer.render(scene,cam);
  const png=await new Promise((ok,fail)=>canvas.toBlob(x=>x?ok(x):fail(Error('png failed')),'image/png'));
  const a=await fetch('/frame/'+f,{method:'POST',body:png});
  if(!a.ok)throw Error('frame failed '+f);
  if(renderer.getContext().getError())throw Error('physical draw failed '+f);
  return {frame:f,camera_rotation_degrees:degrees,camera_xyz_glTF:cam.position.toArray(),held_pose_sha256:poseHash};
};
