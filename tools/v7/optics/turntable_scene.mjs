import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const W=1920,H=1080;
const TINTS=['#efe8f8','#fbf8fe','#f7f2fa','#eee6f6'];
let canvas,renderer,stage,lens,rig,target,span,worldMin,worldMax;
function backdrop() {
  const c=new OffscreenCanvas(W,H),ctx=c.getContext('2d',{alpha:false});
  const g=ctx.createLinearGradient(0,0,0,H);
  [0,.31,.64,1].forEach((t,i)=>g.addColorStop(t,TINTS[i]));
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  const halo=ctx.createRadialGradient(W*.51,H*.40,35,W*.51,H*.40,W*.53);
  halo.addColorStop(0,'rgba(255,254,255,.25)');halo.addColorStop(1,'rgba(255,254,255,0)');
  ctx.fillStyle=halo;ctx.fillRect(0,0,W,H);
  const x=new THREE.CanvasTexture(c);x.colorSpace=THREE.SRGBColorSpace;x.generateMipmaps=false;
  x.minFilter=THREE.LinearFilter;x.magFilter=THREE.LinearFilter;
  return x;
}
function fillStudio() {
  stage.background=backdrop();
  const ground=new THREE.Mesh(new THREE.PlaneGeometry(3.3,3.3),
    new THREE.ShadowMaterial({color:new THREE.Color('#7a648e'),opacity:.169,depthWrite:false}));
  ground.rotation.x=-Math.PI/2;ground.position.y=worldMin.y-.00032;
  ground.receiveShadow=true;stage.add(ground);
  stage.add(new THREE.HemisphereLight('#fff9f5','#bdaece',1.69));
  const light=new THREE.DirectionalLight('#fff7f2',1.83);
  light.position.set(-.80,10.5,-.66);light.castShadow=true;
  light.shadow.mapSize.set(512,512);
  Object.assign(light.shadow.camera,{left:-1.1,right:1.1,top:1.1,bottom:-1.1,near:.02,far:14});
  light.shadow.camera.updateProjectionMatrix();light.shadow.bias=-.00011;light.shadow.normalBias=.0023;light.shadow.radius=4.2;
  stage.add(light);
  const bounce=new THREE.DirectionalLight('#eeeeff',.65);
  bounce.position.set(1.4,3.5,2.8);stage.add(bounce);
}
function place(k) {
  const theta=-k*Math.PI/180,d=5.55,pitch=4.7*Math.PI/180;
  lens.position.copy(target).add(new THREE.Vector3(d*Math.sin(theta),d*Math.tan(pitch),-d*Math.cos(theta)));
  lens.lookAt(target);lens.updateMatrixWorld(true);
  // World-to-camera reprojection of the complete static posed extent, including
  // ahoge, two hands, dress, and both shoe heels.
  const pr=[];
  for(let i=0;i<8;i++)pr.push(new THREE.Vector3(
    i&1?worldMax.x:worldMin.x,i&2?worldMax.y:worldMin.y,i&4?worldMax.z:worldMin.z).project(lens));
  const q=[
    (1+Math.min(...pr.map(x=>x.x)))*W*.5,(1-Math.max(...pr.map(x=>x.y)))*H*.5,
    (1+Math.max(...pr.map(x=>x.x)))*W*.5,(1-Math.min(...pr.map(x=>x.y)))*H*.5
  ];
  if(q[0]<21||q[1]<21||q[2]>W-21||q[3]>H-21)throw Error('Model clipped '+k+' '+q);
  return {yaw_blender_deg:-k,camera_glTF_xyz:lens.position.toArray(),
      projected_full_extent_xyxy_px:q.map(x=>Math.round(x*100)/100)};
}
globalThis.initV7Turntable=async({meshCount,expectedBounds})=>{
  canvas=document.createElement('canvas');
  renderer=new THREE.WebGLRenderer({canvas,alpha:false,antialias:true,premultipliedAlpha:false,
       preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(1);renderer.setSize(W,H,false);
  renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.needsUpdate=true;document.body.append(canvas);
  const g=await new GLTFLoader().loadAsync('/asset.glb');
  if(g.animations.length)throw Error('Optical copy must not carry motion data');
  rig=g.scene;rig.updateMatrixWorld(true);
  stage=new THREE.Scene();stage.add(rig);
  let mesh=0,orig=0,triangles=0;
  rig.traverse(o=>{
    if(o.isGroup&&o.name.startsWith('Optical_'))orig++;
    if(o.isMesh) {
      mesh++;if(o.isSkinnedMesh)throw Error('Pose was not baked into actual mesh');
      triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
      o.castShadow=!(Array.isArray(o.material)?o.material.some(m=>m.transparent):o.material.transparent);
    }
  });
  if(mesh<meshCount||triangles<27000)throw Error('Geometry incomplete '+JSON.stringify({mesh,meshCount,triangles,orig}));
  const box=new THREE.Box3().setFromObject(rig,true);worldMin=box.min;worldMax=box.max;
  const actual=[[box.min.x,box.max.x],[-box.max.z,-box.min.z],[box.min.y,box.max.y]];
  // Exporter already checks all world extrema; allow looser tolerance for the
  // source mesh-oriented axis-aligned boxes vs the browser's actual vertices.
  if(actual.some((range,i)=>range.some((value,j)=>Math.abs(value-expectedBounds[i][j])>.018)))
    throw Error('Different final V7 physical bounds '+JSON.stringify({actual,expectedBounds}));
  target=new THREE.Vector3(0,(worldMin.y+worldMax.y)/2-.001,.008);
  span=(worldMax.y-worldMin.y)*1.112;
  const hh=span/2,ww=hh*W/H;
  lens=new THREE.OrthographicCamera(-ww,ww,hh,-hh,.025,30);
  fillStudio();
  place(0);renderer.render(stage,lens); // Generate the real static geometry shadow map once.
  const gl=renderer.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info');
  if(gl.getError())throw Error('Failed WebGL optical initialization');
  return {three:THREE.REVISION,pixels:[W,H],optical_model_primitives:mesh,native_triangles:triangles,
    static_complete_bounds_blender_m:actual,
    backend:dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
    msaa_samples:gl.getParameter(gl.SAMPLES),target_gltf_m:target.toArray(),vertical_fov_m:span,
    light:'real static model contact shadow baked by stationary key; orbit-only camera',studio_tints:TINTS};
};
globalThis.captureV7Turntable=async(k)=>{
  const q=place(k);
  renderer.render(stage,lens);
  if(renderer.getContext().getError())throw Error('WebGL error'+k);
  const blob=await new Promise((ok,err)=>canvas.toBlob(x=>x?ok(x):err(Error('No PNG')), 'image/png'));
  const response=await fetch('/frame/'+k,{method:'POST',body:blob});
  if(!response.ok)throw Error('Frame '+k+': '+await response.text());
  return q;
};
