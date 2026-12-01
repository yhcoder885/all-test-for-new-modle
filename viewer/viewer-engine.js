import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ClipDeck, ACTIONS, BY_ID, DEMO_CHAIN, FADE_SECONDS } from './motion-state.mjs';
import { createGroundGuide } from './ground-guide.js';
import { signedVelocity } from './root-motion.mjs';
import { loadSuzuGLTF, prepareSuzuFabric, applySuzuFabric, hasSuzuFabric } from './suzu-fabric.mjs';

const DEFAULT_MODEL_URL = '../assets/suzu_final.glb';
export const STARLIGHT_CLIP = BY_ID.dance.clip;
export const STARLIGHT_SECONDS = 20.0;
const FACE_TRACK = 'Fcl_';
const CAMERA_FRAME = Object.freeze({
  full: { focus: .493, height: 1.16, width: 1.20, angle: 180, elevation: .023 },
  back: { focus: .493, height: 1.16, width: 1.20, angle: 0, elevation: .023 },
  side: { focus: .493, height: 1.16, width: 1.10, angle: 270, elevation: 0 },
  half: { focus: .765, height: .568, width: .49, angle: 188, elevation: .019 },
  face: { focus: .869, height: .216, width: .190, angle: 180, elevation: .004 },
});

// Round 30.5 checked native full-face recipes.
const FACE_PRESET = Object.freeze({
  neutral: Object.freeze({}),
  smile: Object.freeze({"MTH_Up": 0.473, "MTH_Fun": 0.17, "BRW_Fun": 0.125, "EYE_Joy": 0.075}),
  laugh: Object.freeze({"MTH_Joy": 0.79, "MTH_A": 0.07, "MTH_Up": 0.38, "EYE_Joy": 0.3, "BRW_Joy": 0.36, "MTH_SkinFung": 0.095}),
  joy: Object.freeze({"EYE_Joy": 1.0, "MTH_Up": 0.58, "MTH_Fun": 0.395, "BRW_Joy": 0.19, "MTH_SkinFung": 0.092}),
  wink: Object.freeze({"EYE_Joy_L": 1.0, "BRW_Joy": 0.24, "MTH_Up": 0.5, "MTH_Fun": 0.44}),
  closed: Object.freeze({"EYE_Close": 1.0, "BRW_Fun": 0.14, "MTH_Up": 0.43, "MTH_Fun": 0.18}),
  surprise: Object.freeze({"MTH_O": 0.46, "MTH_U": 0.29, "BRW_Surprised": 0.415, "MTH_Small": 0.66, "EYE_Joy": 0.042}),
});

const LIGHT_RIG = Object.freeze({
  front: { pos: [-1.15, 2.60, 3.30], key: 1.66, fill: .82, rim: .94, hemi: 1.08, lift: .30, gain: .90 },
  left: { pos: [-2.72, 2.75, 2.68], key: 2.02, fill: .77, rim: .86, hemi: 1.21, lift: .28 },
  right: { pos: [2.72, 2.75, 2.68], key: 2.02, fill: .77, rim: .86, hemi: 1.21, lift: .28 },
  back: { pos: [-.62, 2.65, -3.13], key: 1.55, fill: 1.40, rim: .89, hemi: 1.37, lift: .41 },
});

function inOptions(object, value) {
  return Object.hasOwn(object, value);
}

function readMorphPrimitives(model) {
  const primitives = [];
  model.traverse((object) => {
    if (!object.isMesh || !object.morphTargetInfluences?.length) return;
    const indices = Object.fromEntries(Object.entries(object.morphTargetDictionary)
      .filter(([name]) => name.includes(FACE_TRACK))
      .map(([name, index]) => [name.slice(name.indexOf(FACE_TRACK) + FACE_TRACK.length), index]));
    if (indices.MTH_Joy !== undefined) {
      primitives.push({ mesh: object, indices, base: object.morphTargetInfluences.slice() });
    }
  });
  return primitives;
}

function surfaceRole(material) {
  const name = material.name.toLowerCase();
  if (/hair|lavender strand|satin rear palette|silver angel glints/.test(name)) return 'hair';
  if (name.includes('face_00_skin')) return 'skin';
  if (name.includes('body_00_skin')) return 'body';
  if (name.includes('eyehighlight')) return 'highlight';
  if (name.includes('eyewhite')) return 'white';
  if (name.includes('eyeiris')) return 'iris';
  if (name.includes('facebrow')) return 'brow';
  if (name.includes('facemouth')) return 'mouth';
  if (/faceeye(line|lash)/.test(name)) return 'line';
  if (name.startsWith('suzu b ')) return 'hair';
  if (name.startsWith('suzu a ')) {
    for (const role of ['mouth', 'iris', 'skin', 'white', 'line', 'brow', 'highlight', 'body']) {
      if (name.includes(role)) return role;
    }
  }
  return 'other';
}

function clayMaterialFor(original) {
  const role = surfaceRole(original);
  const colors = { mouth: 0x998e99, iris: 0x7c768b, white: 0xe9e5ec, line: 0x746e7e,
    brow: 0x827888, highlight: 0xd0cad7 };
  const isCard = original.transparent;
  const material = new THREE.MeshLambertMaterial({
    color: colors[role] ?? 0xc3c0ca,
    side: original.side,
    map: isCard ? original.map : null,
    alphaTest: isCard ? .28 : 0,
  });
  // An imported decal's map is only a stencil here, not a gray-graded texture.
  if (isCard && original.map) {
    material.onBeforeCompile = (shader) => {
      shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>', `
        #ifdef USE_MAP
          diffuseColor.a *= texture2D(map, vMapUv).a;
        #endif
      `);
    };
    material.customProgramCacheKey = () => 'suzu-clay-alpha';
  }
  return material;
}

function wireMaterial() {
  const material = new THREE.MeshBasicMaterial({
    color: 0x33264e,
    transparent: true,
    opacity: .44,
    depthWrite: false,
    wireframe: true,
    side: THREE.FrontSide,
    forceSinglePass: true,
  });
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <project_vertex>', `
      #include <project_vertex>
      gl_Position.z -= gl_Position.w * 0.00012;
    `);
  };
  material.customProgramCacheKey = () => 'suzu-wire-depth-bias';
  return material;
}

function makeContactShadow(scene) {
  const image = document.createElement('canvas');
  image.width = image.height = 96;
  const ctx = image.getContext('2d');
  if (!ctx) return null;
  const ring = ctx.createRadialGradient(48, 48, 3, 48, 48, 47);
  ring.addColorStop(0, 'rgba(35,30,62,.35)');
  ring.addColorStop(.35, 'rgba(43,36,74,.25)');
  ring.addColorStop(.70, 'rgba(47,40,78,.07)');
  ring.addColorStop(1, 'rgba(47,40,78,0)');
  ctx.fillStyle = ring;
  ctx.fillRect(0, 0, 96, 96);
  const texture = new THREE.CanvasTexture(image);
  texture.colorSpace = THREE.SRGBColorSpace;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(.79, .53), new THREE.MeshBasicMaterial({
    map: texture, transparent: true, depthWrite: false, toneMapped: false,
    polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
  }));
  mesh.rotation.x = -Math.PI / 2;
  mesh.renderOrder = -1;
  scene.add(mesh);
  return mesh;
}

/**
 * Inspect the frozen character, with render-only lighting and inspection passes.
 * onProgress receives a fraction and a {phase, loaded?, total?} detail.
 * onState receives a snapshot; timeline updates are throttled.
 */
export async function createViewer(canvas, {
  modelUrl = DEFAULT_MODEL_URL,
  onProgress = () => {},
  onState = () => {},
} = {}) {
  if (!(canvas instanceof HTMLCanvasElement)) throw new TypeError('A canvas is required.');
  const launchTime = performance.now();
  onProgress(0, { phase: 'loading' });
  const renderer = new THREE.WebGLRenderer({
    canvas, antialias: true, alpha: true, powerPreference: 'high-performance',
  });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.setClearColor(0x000000, 0);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(33, 1, .17, 13);
  camera.position.set(0, .83, 3.5);
  const orbit = new OrbitControls(camera, canvas);
  orbit.enableDamping = true;
  orbit.dampingFactor = .15;
  orbit.enablePan = true;
  orbit.enableRotate = true;
  orbit.enableZoom = true;
  orbit.zoomSpeed = .9;
  orbit.rotateSpeed = .78;
  orbit.panSpeed = .8;
  orbit.minDistance = .22;
  orbit.maxDistance = 12;
  orbit.minPolarAngle = .10;
  orbit.maxPolarAngle = Math.PI - .06;
  if (!canvas.hasAttribute('tabindex')) canvas.tabIndex = 0;
  orbit.listenToKeyEvents(canvas);

  const hemi = new THREE.HemisphereLight('#e8e9ff', '#f1cdc6', 1.26);
  const key = new THREE.DirectionalLight('#fff1eb', 2.23);
  const fill = new THREE.DirectionalLight('#e8edff', 1.23);
  const rim = new THREE.DirectionalLight('#cbdcff', 1.08);
  for (const light of [key, fill, rim]) {
    light.target.position.set(0, 1.05, 0);
    scene.add(light, light.target);
  }
  scene.add(hemi);
  const contactShadow = makeContactShadow(scene);
  const studio = {
    suzuKey: {value: new THREE.Vector3()},
    suzuFill: {value: new THREE.Vector3()},
    suzuRim: {value: new THREE.Vector3()},
    suzuLift: {value: 0},
    suzuKeyGain: {value: 1},
  };

  let gltf,assetReadyMs=0;
  const assetStart=performance.now();
  try {
    gltf = await loadSuzuGLTF(new GLTFLoader(),modelUrl,{
      initial: BY_ID.dance.clip,
      progress(event) {
        const fraction=event.lengthComputable ? event.loaded/event.total : 0;
        onProgress(Math.min(.96,fraction*.96),{phase:'loading',loaded:event.loaded,total:event.total});
      }
    });
  } catch (error) {
    orbit.dispose();
    renderer.dispose();
    throw error;
  }
  assetReadyMs=performance.now()-assetStart;
  onProgress(.97, { phase: 'preparing' });
  const model = gltf.scene;
  const displayCarrier = new THREE.Group();
  displayCarrier.name='Viewer-only ground centering';
  displayCarrier.add(model);scene.add(displayCarrier);
  const surfaces = [];
  const bones = new Set();
  model.traverse((object) => {
    if (!object.isMesh) return;
    const slot = object.material;
    const first = Array.isArray(slot) ? slot[0] : slot;
    if (object.isSkinnedMesh) {
      for (const bone of object.skeleton.bones) bones.add(bone);
      // The rest-pose box is not valid for the late wrist, dress and hair motion.
      object.frustumCulled = false;
    }
    // glTF BLEND primitives share a pivot; object-center sorting can draw the
    // native iris over its own star/glint layer. Order only the face decals.
    // Keep the GLB's depth test: opaque eyelids must still occlude closed eyes.
    const role = surfaceRole(first);
    if (first.transparent && role === 'highlight') object.renderOrder = 1;
    if (first.transparent && role === 'line') object.renderOrder = 2;
    const shaded = slot;
    surfaces.push({ object, original: slot, shaded, clay: undefined, wire: undefined,
      card: first.transparent });
  });

  const morphs = readMorphPrimitives(model);
  const nativeMorphCount = Object.keys(morphs[0]?.indices ?? {}).length;
  const byName = new Map(gltf.animations.map(clip => [clip.name,clip]));
  if (byName.size!==ACTIONS.length || gltf.animations.length!==ACTIONS.length ||
      ACTIONS.some(spec=>!byName.has(spec.clip) || Math.abs(byName.get(spec.clip).duration-spec.duration)>.00002) ||
      bones.size!==186 || nativeMorphCount!==57) {
    orbit.dispose();
    renderer.dispose();
    throw new Error('需要带全部 10 条原动作、186 骨及 57 个原生表情的星野铃 V8 GLB。');
  }
  for (const {indices} of morphs) {
    for (const keys of Object.values(FACE_PRESET)) {
      for (const name of Object.keys(keys)) {
        if (!Object.hasOwn(indices, name)) throw new Error('缺少原生面部目标 '+name);
      }
    }
  }
  const deck=new ClipDeck(), mixer=new THREE.AnimationMixer(model);
  const runningActions=new Map();
  const authorFabric=hasSuzuFabric(model);
  let selection=0;
  const manifest=Object.fromEntries(ACTIONS.map(a=>[a.id,byName.get(a.clip).tracks.length]));
  const state = {
    ready: true, view: 'full', mode: 'shaded', light: 'front',
    expression: 'neutral', expressionMode: 'timeline',grid:true,
    meshCount: surfaces.length, boneCount: bones.size, morphTargetCount: nativeMorphCount,
  };
  const surfaceMaterials = new Set();
  const nativeTint = new Map();
  const originalTextures = new Set();
  for (const surface of surfaces) {
    for (const m of [].concat(surface.original, surface.shaded)) {
      surfaceMaterials.add(m);
      if (m.isMeshBasicMaterial && m.color && ['skin','body','hair'].includes(surfaceRole(m))) nativeTint.set(m, m.color.clone());
      for (const value of Object.values(m)) if (value?.isTexture) originalTextures.add(value);
    }
  }
  const geometries = new Set(surfaces.map(({object}) => object.geometry));
  const clayCache = new Map();
  let commonWire = null;
  let destroyed = false;
  let raf = 0;
  let dirty = false;
  let cameraDirty = false;
  let previousTime = 0;
  let previousNotification = 0;
  let lastWidth = 0;
  let lastHeight = 0;
  let followsPreset = true;
  let manual = null;
  let eyeAnchors = null;

  let follower=null;
  let gridGuide=null;
  const visual = {rootWorld:[0,0,0],subjectCenterNDC:[0,0],groundSpeed:0};
  let firstPaintMs=0;
  function restoreAuthoredMorphs() {
    if (!manual) return;
    for (const {mesh,indices,base} of morphs) {
      for (const i of Object.values(indices)) mesh.morphTargetInfluences[i]=base[i];
    }
    manual=null;
  }
  function sample(dt=0, direct=false) {
    restoreAuthoredMorphs();
    const snapshot=deck.snapshot();
    for (const [id,a] of runningActions) {
      if (!snapshot.layers[id]) { a.stop(); runningActions.delete(id); }
    }
    for (const [id,item] of Object.entries(snapshot.layers)) {
      let a=runningActions.get(id);
      if (!a) {
        a=mixer.clipAction(byName.get(BY_ID[id].clip));
        a.reset().setLoop(THREE.LoopOnce,1).play();
        a.clampWhenFinished=true;
        runningActions.set(id,a);
      }
      a.enabled=true;a.setEffectiveWeight(item.weight);
      a.time=Math.min(item.time,a.getClip().duration);
    }
    mixer.update(0);
    if (!applySuzuFabric(model,Object.entries(snapshot.layers).map(([id,x])=>({key:BY_ID[id].clip,time:x.time,weight:x.weight})))) {
      throw new Error('物理衣料未预备：'+snapshot.clipName);
    }
    if (follower) follower(dt,direct,snapshot);
    if (eyeAnchors && state.view==='face' && followsPreset) applyFrame('face',false);
  }

  sample();
  model.updateMatrixWorld(true);
  const bounds=new THREE.Box3().setFromObject(model,true);
  const size=bounds.getSize(new THREE.Vector3());
  const center=bounds.getCenter(new THREE.Vector3());
  const modelHeight=size.y;
  const hips=model.getObjectByName('J_Bip_C_Hips');
  if (!hips) throw new Error('模型缺少髋骨，无法显示真实的运动方向。');
  const hipsStart=hips.getWorldPosition(new THREE.Vector3());
  const stageCenter=center.clone();
  const rootVector=new THREE.Vector3(), speedVector=new THREE.Vector3();
  const basis=new THREE.Matrix3().setFromMatrix4(hips.parent.matrixWorld);
  const rootRoutes=new Map();
  for (const spec of ACTIONS) {
    const clip=byName.get(spec.clip);
    const track=clip.tracks.find(t=>t.name===hips.name+'.position'||t.name===hips.uuid+'.position');
    if (!track || track.values.length<6) {
      if (spec.moving) throw new Error('缺少实际世界位移：'+spec.clip);
      continue;
    }
    if (track.getInterpolation()!==THREE.InterpolateLinear) throw new Error('原生地面轨需保留线性采样：'+spec.clip);
    const q=track.createInterpolant();
    const first=new THREE.Vector3().fromArray(q.evaluate(0));
    const cycle=new THREE.Vector3().fromArray(q.evaluate(spec.duration)).sub(first);
    rootRoutes.set(spec.id,{q,first,cycle,track});
  }
  gridGuide=createGroundGuide(scene,bounds.min.y);
  const valueA=new THREE.Vector3(),travelled=new THREE.Vector3(),sourceRate=new THREE.Vector3(),components=[0,0,0];
  function originalWorldRate(route,time) {
    return valueA.fromArray(signedVelocity(route.track.times,route.track.values,time,components)).applyMatrix3(basis);
  }
  follower=(dt,direct,snapshot)=>{
    hips.getWorldPosition(rootVector).sub(displayCarrier.position);
    visual.rootWorld=rootVector.toArray();
    displayCarrier.position.set(hipsStart.x-rootVector.x,0,hipsStart.z-rootVector.z);
    displayCarrier.updateMatrixWorld(true);
    speedVector.set(0,0,0);travelled.set(0,0,0);sourceRate.set(0,0,0);
    const sourceRoute=rootRoutes.get(snapshot.id);
    if(sourceRoute)sourceRate.copy(originalWorldRate(sourceRoute,snapshot.time));
    // The readout is the signed clip's source measurement even when paused
    // or scrubbed. Only the visual ground follows playback rate/fade inertia.
    visual.groundSpeed=Math.hypot(sourceRate.x,sourceRate.z);
    visual.sourceGroundVector=[sourceRate.x,sourceRate.z];
    for(const [id,layer] of Object.entries(snapshot.layers)) {
      const route=rootRoutes.get(id);
      if(!route||layer.weight<=0)continue;
      const {q,first,cycle}=route;
      if(direct)travelled.addScaledVector(valueA.fromArray(q.evaluate(layer.time)).sub(first)
        .addScaledVector(cycle,layer.cycles).applyMatrix3(basis),layer.weight);
      speedVector.addScaledVector(originalWorldRate(route,layer.time),layer.weight*snapshot.speed);
    }
    if(direct)gridGuide.setPosition(travelled.x,travelled.z);
    if(snapshot.playing)gridGuide.advance(speedVector.x,speedVector.z,dt);
  };

  // glTF Y-up: the character's Blender +Y front is toward GLB -Z.
  // Use the actual opening anatomical hip rail to align the two opposite
  // camera views and true left 90°. These axes stay fixed during the dance.
  const openingRail = model.getObjectByName('J_Bip_R_UpperLeg').getWorldPosition(new THREE.Vector3())
    .sub(model.getObjectByName('J_Bip_L_UpperLeg').getWorldPosition(new THREE.Vector3()));
  const privateFrontAxis = new THREE.Vector3(openingRail.z, 0, -openingRail.x).normalize();
  const openingAngle = Math.atan2(privateFrontAxis.x, privateFrontAxis.z) - Math.PI;

  // Frame actual V7 iris geometry, not an estimated world-X=0 rectangle.
  // The actor can move laterally or turn completely during the 20 s clip.
  const head = model.getObjectByName('J_Bip_C_Head');
  const irisPoints = [];
  const scratch = new THREE.Vector3();
  for (const {object, original} of surfaces) {
    if (Array.isArray(original) || surfaceRole(original) !== 'iris') continue;
    const positions = object.geometry.getAttribute('position');
    for (let i = 0; i < positions.count; i++) {
      object.getVertexPosition(i, scratch);
      irisPoints.push(head.worldToLocal(scratch.clone().applyMatrix4(object.matrixWorld)));
    }
  }
  if (!irisPoints.length) throw new Error('原生虹膜几何未随模型导入。');
  const centerLocal = new THREE.Box3().setFromPoints(irisPoints).getCenter(new THREE.Vector3());
  const irisLeft = new THREE.Box3().setFromPoints(irisPoints.filter(p => p.x < centerLocal.x)).getCenter(new THREE.Vector3());
  const irisRight = new THREE.Box3().setFromPoints(irisPoints.filter(p => p.x >= centerLocal.x)).getCenter(new THREE.Vector3());
  const openingHeadInverse = head.getWorldQuaternion(new THREE.Quaternion()).invert();
  const frontLocal = privateFrontAxis.clone().applyQuaternion(openingHeadInverse);
  const faceFocusLocal = centerLocal.clone().add(new THREE.Vector3(0, .023, 0).applyQuaternion(openingHeadInverse));
  eyeAnchors = { head, center: faceFocusLocal, directions: frontLocal, iris: [irisLeft, irisRight] };
  const eyeQuaternion = new THREE.Quaternion();
  if (contactShadow) {
    contactShadow.position.set(center.x * .33, bounds.min.y - .001, center.z * .32);
  }

  // Keep the first frame sharp without making small mobile viewports render 3× pixels.
  renderer.setPixelRatio(Math.min(Math.max(window.devicePixelRatio || 1, 1.20), 1.60));

  function getState() {
    const { mesh, indices } = morphs[0];
    const morphWeights = {};
    for (const [name, index] of Object.entries(indices)) {
      const value = mesh.morphTargetInfluences[index];
      if (Math.abs(value) > .0001) morphWeights[name] = value;
    }
    const irisViewportNDC = state.view === 'face' && eyeAnchors
      ? eyeAnchors.iris.map(p => eyeAnchors.head.localToWorld(p.clone()).project(camera).toArray())
      : undefined;
    const actual=deck.snapshot();
    const rootNDC=hips.getWorldPosition(new THREE.Vector3()).project(camera).toArray();
    return { ...state, ...actual, morphWeights, anatomicalOpeningFrontAxis: privateFrontAxis.toArray(),
      irisViewportNDC, cameraPosition: camera.position.toArray(), orbitTarget: orbit.target.toArray(),
      actualRootNDC:rootNDC, rawAnimatedHips:visual.rootWorld, stageOffset:displayCarrier.position.toArray(),
      speedMps:visual.groundSpeed, sourceGroundVector:visual.sourceGroundVector, ground:gridGuide.summary(),
      animationChannels:manifest, fadeSeconds:FADE_SECONDS, firstPaintMs, assetReadyMs, authorFabric };

  }

  function notify() {
    previousNotification = performance.now();
    onState(getState());
  }

  function requestFrame() {
    dirty = true;
    if (!destroyed && !raf) raf = requestAnimationFrame(frame);
  }

  function frame(now) {
    raf = 0;
    if (destroyed) return;
    const dt = previousTime ? Math.min(.089,Math.max(0, (now - previousTime) / 1000)) : 0;
    previousTime = now;
    const animated = deck.playing;
    if (animated) {
      const past=deck.id;
      deck.tick(dt);
      sample(dt);
      if (!deck.playing || deck.id!==past || now - previousNotification > 73) notify();
    }
    const moved = orbit.update(Math.min(.067, dt));
    if (dirty || moved || animated) {
      renderer.render(scene, camera);
      dirty = false;
    }
    if (deck.playing || moved || cameraDirty) {
      cameraDirty = false;
      if (!raf) raf = requestAnimationFrame(frame);
    }
  }

  function orbitStart() {
    followsPreset = false;
  }
  function orbitChange() {
    cameraDirty = true;
    requestFrame();
  }
  orbit.addEventListener('start', orbitStart);
  orbit.addEventListener('change', orbitChange);

  function applyFrame(view, remember = true) {
    const preset = CAMERA_FRAME[view];
    const h = modelHeight * preset.height;
    const w = modelHeight * preset.width;
    const fov = THREE.MathUtils.degToRad(camera.fov);
    const distance = Math.max(h, w / camera.aspect) / (2 * Math.tan(fov / 2)) + size.z * .18;
    const angle = THREE.MathUtils.degToRad(preset.angle) + openingAngle;
    const y = bounds.min.y + preset.focus * modelHeight;
    const x=stageCenter.x;
    const targetZ=stageCenter.z;
    if (view === 'face' && eyeAnchors) {
      model.updateMatrixWorld(true);
      orbit.target.copy(eyeAnchors.head.localToWorld(eyeAnchors.center.clone()));
      const fromFace = eyeAnchors.directions.clone().applyQuaternion(eyeAnchors.head.getWorldQuaternion(eyeQuaternion));
      camera.position.copy(orbit.target).addScaledVector(fromFace, distance);
      camera.position.y += preset.elevation * distance;
    } else {
      orbit.target.set(x, y, targetZ);
      camera.position.set(x + Math.sin(angle) * distance, y + preset.elevation * distance,
        targetZ + Math.cos(angle) * distance);
    }
    orbit.update();
    camera.updateMatrixWorld(true);
    if (remember) orbit.saveState();
  }

  function resize() {
    if (destroyed) return;
    const width = Math.max(1, Math.round(canvas.clientWidth));
    const height = Math.max(1, Math.round(canvas.clientHeight));
    if (width === lastWidth && height === lastHeight) return;
    lastWidth = width;
    lastHeight = height;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    if (followsPreset) applyFrame(state.view);
    requestFrame();
  }

  function setView(view) {
    if (!inOptions(CAMERA_FRAME, view)) return;
    const damping = orbit.enableDamping;
    orbit.enableDamping = false;
    orbit.update(); // clear any residual manual orbit velocity before selecting an exact axis
    state.view = view;
    followsPreset = true;
    applyFrame(view);
    orbit.enableDamping = damping;
    requestFrame();
    notify();
  }

  function applyLight(name) {
    const preset = LIGHT_RIG[name];
    const [x,y,z] = preset.pos;
    key.position.set(-x,y,-z);
    key.intensity = preset.key;
    fill.position.set(name === 'right' ? -1.73 : 1.73, 1.71, -3.1);
    fill.intensity = preset.fill;
    rim.position.set(name === 'left' ? 1.7 : -1.45, 2.2, name === 'back' ? 2.96 : 2.5);
    rim.intensity = preset.rim;
    hemi.intensity = preset.hemi;
    studio.suzuKey.value.copy(key.position).sub(key.target.position).normalize();
    studio.suzuFill.value.copy(fill.position).sub(fill.target.position).normalize();
    studio.suzuRim.value.copy(rim.position).sub(rim.target.position).normalize();
    studio.suzuLift.value = preset.lift;
    studio.suzuKeyGain.value = preset.gain ?? 1;
    const tint = {
      front: [1, 1, 1], left: [.98, .962, .946],
      right: [.936, .964, 1], back: [.874, .891, .952],
    }[name];
    for (const [material, original] of nativeTint) {
      material.color.copy(original).multiply(new THREE.Color(...tint));
    }
  }
  applyLight(state.light);

  function setLight(light) {
    if (!inOptions(LIGHT_RIG, light) || light === state.light) return;
    state.light = light;
    applyLight(light);
    requestFrame();
    notify();
  }

  function wireFor(surface) {
    if (surface.card || surface.wire) return surface.wire;
    commonWire ||= wireMaterial();
    const source = surface.object;
    const overlay = source.clone(false);
    overlay.name = `${source.name} · inspection wire`;
    overlay.material = commonWire;
    overlay.renderOrder = 3;
    overlay.position.set(0, 0, 0);
    overlay.quaternion.identity();
    overlay.scale.set(1, 1, 1);
    overlay.matrix.identity();
    overlay.matrixAutoUpdate = true;
    // Mesh and SkinnedMesh.copy preserve geometry/skeleton. Share, rather than copy,
    // the source's influence array so linework follows the actual expression.
    if (source.morphTargetInfluences) overlay.morphTargetInfluences = source.morphTargetInfluences;
    source.add(overlay);
    surface.wire = overlay;
    return overlay;
  }

  function setMode(mode) {
    if (!['shaded', 'clay', 'wire'].includes(mode) || mode === state.mode) return;
    state.mode = mode;
    for (const surface of surfaces) {
      if (mode === 'clay') {
        if (!surface.clay) {
          const neutral = (source) => {
            if (!clayCache.has(source)) clayCache.set(source, clayMaterialFor(source));
            return clayCache.get(source);
          };
          surface.clay = Array.isArray(surface.original) ? surface.original.map(neutral) : neutral(surface.original);
        }
        surface.object.material = surface.clay;
      } else {
        surface.object.material = surface.shaded;
      }
      if (mode === 'wire') wireFor(surface);
      if (surface.wire) surface.wire.visible = mode === 'wire';
    }
    requestFrame();
    notify();
  }

  function setExpression(expression) {
    if (!inOptions(FACE_PRESET, expression)) return;
    restoreAuthoredMorphs();
    if (expression === 'neutral') {
      useTimeline();
      sample();
      requestFrame();
      notify();
      return;
    }
    deck.setPlaying(false);
    state.expression = expression;
    state.expressionMode = 'manual';
    manual = expression;
    for (const { mesh, indices, base } of morphs) {
      const influences = mesh.morphTargetInfluences;
      for (const i of Object.values(indices)) {
        base[i] = influences[i];
        influences[i] = 0;
      }
      for (const [name, weight] of Object.entries(FACE_PRESET[expression])) {
        influences[indices[name]] = weight;
      }
    }
    requestFrame();
    notify();
  }

  function useTimeline() {
    state.expression = 'neutral';
    state.expressionMode = 'timeline';
  }

  function seek(seconds) {
    if (!deck.seek(seconds)) return;
    useTimeline(); sample(0,true);
    previousTime=performance.now();requestFrame();notify();
  }

  function setPlaying(playing) {
    if (Boolean(playing)===deck.playing) return;
    deck.setPlaying(playing);
    if (deck.playing) { useTimeline();sample();previousTime=performance.now(); }
    requestFrame();notify();
  }

  async function selectAction(id) {
    if (!BY_ID[id]) return;
    const intent=++selection;
    await prepareSuzuFabric(model,BY_ID[id].clip);
    if(destroyed||intent!==selection||!deck.select(id)) return;
    useTimeline();sample();previousTime=performance.now();requestFrame();notify();
  }

  function setSpeed(rate) {
    if (deck.setSpeed(rate)) { requestFrame();notify(); }
  }

  async function toggleDemo() {
    const intent=++selection;
    if(!deck.demo) await Promise.all([...new Set(DEMO_CHAIN)].map(id=>prepareSuzuFabric(model,BY_ID[id].clip)));
    if(destroyed||intent!==selection)return;
    deck.toggleDemo();useTimeline();sample();previousTime=performance.now();requestFrame();notify();
  }

  function setGrid(enabled) {
    state.grid=Boolean(enabled);gridGuide.view(state.grid);requestFrame();notify();
  }

  function destroy() {
    if (destroyed) return;
    destroyed = true;
    if (raf) cancelAnimationFrame(raf);
    observer.disconnect();
    orbit.dispose();
    mixer.stopAllAction();
    mixer.uncacheRoot(model);
    for (const geo of geometries) geo.dispose();
    for (const tex of originalTextures) tex.dispose();
    for (const m of surfaceMaterials) m.dispose();
    for (const m of clayCache.values()) m.dispose();
    commonWire?.dispose();
    gridGuide.dispose();
    if (contactShadow) {
      contactShadow.geometry.dispose();
      contactShadow.material.map.dispose();
      contactShadow.material.dispose();
    }
    for (const skeleton of new Set(surfaces.map(({object}) => object.skeleton).filter(Boolean))) skeleton.dispose();
    renderer.dispose();
  }

  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();
  if (raf) cancelAnimationFrame(raf);
  raf = 0;
  dirty = false;
  cameraDirty = false;
  sample(0,true);
  renderer.render(scene,camera);
  firstPaintMs=performance.now()-launchTime;
  onProgress(1, { phase: 'ready' });
  notify();
  return { setView, setMode, setLight, setExpression, setPlaying, selectAction, setSpeed, setGrid, toggleDemo, seek, getState,
    reset: () => setView(state.view), destroy };
}
