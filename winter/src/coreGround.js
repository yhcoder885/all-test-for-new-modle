// 环状采样间隔以 1/32 米为单位。落脚处保留足印下陷，镜像和球外使用同一高度场的稀疏采样。
const groundMeshes=[192,146,94,52].map(n=>new T.PlaneGeometry(2,2,n,n));
const groundBox=new T.Box3(V(-51.2,-.155,-51.2),V(51.2,.14,51.2));
const terrainQuality={value:1};
const snowRoad=mesh(world,groundMeshes[0],new T.ShaderMaterial());
snowRoad.frustumCulled=false;
function chooseGround(eye,mirror){
 rangeShore(eye,mirror);
 const p=eye.position;
 let r=eye.userData.focal/Math.max(.325,Math.abs(p.y));
 const grid=mirror?(r>220?2:3):r<45?3:r<114?2:r<351||chosenQuality==='low'?1:0;
 snowRoad.visible=viewCull.intersectsBox(groundBox);
 snowRoad.geometry=groundMeshes[grid];terrainQuality.value=grid;
}
function createSnow(){
 let uniforms={
   ...pavements,
   trackTex:{value:trackTex},quality:terrainQuality,shore:{value:0},
   lamps:nearestLight,win:glowNear,dirWin:winDir,
   cafePower,treePower:gradeUniform,elapsed:fireClock,
   frostAl:texset.snow_02_diff,frostN:texset.snow_02_nor_gl,
 };
 snowRoad.material=new T.ShaderMaterial({
  uniforms,
  vertexShader:`/* @GROUNDVERTEX@ */`,
  fragmentShader:`/* @GROUNDFRAGMENT@ */`
 });
}
