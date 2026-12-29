// 半张信笺从上方的麻绳扣下露出。上封舌压住下封舌，火漆黏住两层纸边。
const postPaper=canvas(960,640,(ctx,w,h)=>{
  ctx.fillStyle="#f3e5bf";ctx.fillRect(0,0,w,h);
  let seed=319489;
  const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  ctx.lineCap="round";
  for(let i=0;i<13900;i++){
    const x=rng()*w,y=rng()*h;
    ctx.lineWidth=.34+1.5*rng();
    ctx.strokeStyle=i%3?"rgba(122,89,41,.089)":"rgba(255,253,237,.31)";
    ctx.beginPath();ctx.moveTo(x,y);
    ctx.lineTo(x+(rng()-.5)*17,y+(rng()-.5)*9);ctx.stroke();
  }
  const fade=ctx.createLinearGradient(0,0,0,h);
  fade.addColorStop(0,"rgba(117,60,16,.17)");
  fade.addColorStop(.58,"rgba(174,99,42,0)");
  fade.addColorStop(1,"rgba(91,39,10,.21)");
  ctx.fillStyle=fade;ctx.fillRect(0,0,w,h);
  // 火漆包住上封舌和底纸，纸纤维在蜡液外缘略微透色。
  const margin=ctx.createRadialGradient(480,380,69,480,386,109);
  margin.addColorStop(0,"rgba(74,23,10,.51)");
  margin.addColorStop(.57,"rgba(87,31,13,.27)");
  margin.addColorStop(1,"rgba(113,55,24,0)");
  ctx.fillStyle=margin;ctx.fillRect(353,246,254,273);
  ctx.strokeStyle="#a18353";ctx.lineWidth=3;ctx.strokeRect(24,24,w-48,h-48);
  ctx.strokeStyle="#c49c63";ctx.lineWidth=1.4;ctx.strokeRect(30,30,w-60,h-60);
  ctx.fillStyle="#775135";ctx.textAlign="center";
  ctx.font='italic 55px Georgia, serif';ctx.fillText("Evergreen",w/2,137);
  ctx.font='24px Georgia, serif';ctx.fillText("2 4     D E C E M B E R",w/2,185);
  ctx.font='21px Georgia, serif';ctx.fillText("Nº   24    •    23 : 59",w/2,h-72);
});
function envelopePaper(color,vertexColors=false){
  const paper=new T.MeshLambertMaterial({map:postPaper,color,vertexColors,side:T.DoubleSide});
  paper.onBeforeCompile=shader=>{
    shader.uniforms.heightLit=forestPainter.optics.heightLit;
    shader.fragmentShader="uniform float heightLit;\n"+shader.fragmentShader.replace("#include <opaque_fragment>",`
      float warmth=smoothstep(1.021,2.665,heightLit);
      outgoingLight+=diffuseColor.rgb*vec3(.395,.261,.136)*(.092+.98*warmth);
      #include <opaque_fragment>
    `);
  };
  return paper;
}
const letterM=envelopePaper(0xe7cb9b);
const letter=mesh(world,new T.PlaneGeometry(.66,.438),letterM,0,.568,3.443);
letter.rotation.order="YXZ";letter.rotation.y=.036;letter.rotation.z=.048;letter.rotation.x=-.012;
const envelopeDetail=(()=>{
  const pulp=new T.MeshLambertMaterial({color:0xcfaa79});
  const base=mesh(letter,new T.BoxGeometry(.659,.437,.009),pulp,0,0,-.0045);
  const xyz=[],uv=[],tint=[],idx=[];
  function flap(points,shade){
    const n=xyz.length/3;
    for(let [x,y,z,w=1] of points){
      xyz.push(x,y,z);
      uv.push(.5+x/.66,.5+y/.438);
      tint.push(shade*w,shade*w,shade*w);
    }
    for(let i=1;i<points.length-1;i++)idx.push(n,n+i,n+i+1);
  }
  for(let s of [-1,1])flap([
    [s*.329,.218,.00174],[s*.329,-.218,.00174],[s*.025,-.031,.0021,.86]],
    .834);
  flap([[-.326,-.217,.00269],[.327,-.217,.00261],[.017,.057,.00391,.754],
        [-.017,.057,.00384,.754]],.91);
  flap([[-.329,.218,.0049],[.329,.218,.00496],[.022,-.066,.00671,.94],
        [0,-.073,.0067,.949],[-.022,-.065,.00673,.94]],1.071);
  const folds=new T.BufferGeometry();
  folds.setAttribute("position",new T.Float32BufferAttribute(xyz,3));
  folds.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  folds.setAttribute("color",new T.Float32BufferAttribute(tint,3));
  folds.setIndex(idx);folds.computeVertexNormals();
  const leaves=new T.Mesh(folds,envelopePaper(0xffffff,true));
  letter.add(leaves);
  const badge=winterSeal(.064);badge.position.set(0,-.041,.0053);letter.add(badge);
  const fiber=new T.MeshStandardMaterial({color:0xc79a5c,roughness:.84});
  // 麻绳由蝴蝶结下穿过两角的压扣。所有点在信封的局部正面定义。
  const twine=new T.CylinderGeometry(.0025,.0025,1,7,1,true);
  const brass=new T.MeshStandardMaterial({color:0xd59245,metalness:.38,roughness:.28});
  const laces=new T.InstancedMesh(twine,fiber,8);
  const loops=new T.InstancedMesh(new T.TorusGeometry(.0084,.0031,6,13),brass,2);
  const m=new T.Object3D();
  let iLace=0;
  for(const s of [-1,1]){
    let line=[V(.041*s,.36,-.352),V(.19*s,.359,-.156),V(.255*s,.35-s*.014,-.004),
      V(.268*s,.289,.003),V(.269*s,.174,.009)];
    for(let i=1;i<line.length;i++){
      const p=line[i-1],q=line[i],d=q.clone().sub(p);
      m.scale.y=d.length();
      m.position.copy(p).lerp(q,.5);m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());
      m.updateMatrix();laces.setMatrixAt(iLace++,m.matrix);
    }
    loops.setMatrixAt(s<0?0:1,new T.Matrix4().makeTranslation(.269*s,.174,.009));
  }
  letter.add(laces,loops);
  const spot=mesh(letter,new T.CircleGeometry(.064,11),
    new T.MeshLambertMaterial({color:0x791c1a}),0,-.041,.014);
  return (eye,scale)=>{
    const d=letter.position.distanceTo(eye.position)*scale;
    letter.visible=d<67;
    laces.visible=loops.visible=d<7.9;
    badge.visible=d<7.71;
    spot.visible=!badge.visible&&d<25;
    leaves.visible=base.visible=d<24;
  };
})();

