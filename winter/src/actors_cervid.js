// 肩胛、骨盆、颈、头、蹄和尾根共用连续的皮毛表面。每只鹿有单独的姿势行，静态毛流由绑定坐标产生。
const stagPalette=new T.DataTexture(new Float32Array(80*4*4),80,4,T.RGBAFormat,T.FloatType);
stagPalette.minFilter=stagPalette.magFilter=T.NearestFilter;
stagPalette.generateMipmaps=false;
function winterPelt(){
 const m=new T.MeshStandardMaterial({side:T.FrontSide,roughness:.897});
 m.onBeforeCompile=sh=>{
   sh.uniforms.stagPose={value:stagPalette};
   sh.uniforms.winterHair=texset.snow_02_diff;
   sh.vertexShader=`
    uniform sampler2D stagPose;
    attribute vec3 limb,impact,coatTint;attribute float tuft;
    attribute vec4 coatLine;
    varying vec3 pulse,lie,albedo;
    mat4 deerBone(float k,float v){
      vec2 uv=vec2(k*.05+.00625,v);
      vec2 d=vec2(.0125,0.);
      return mat4(texture2D(stagPose,uv),texture2D(stagPose,uv+d),texture2D(stagPose,uv+2.*d),texture2D(stagPose,uv+3.*d));
    }
   `+sh.vertexShader.replace('#include <beginnormal_vertex>',`
     #include <beginnormal_vertex>
     vec3 mass=impact/max(.001,impact.x+impact.y+impact.z);
     mat4 skinMat=deerBone(limb.x,coatLine.x)*mass.x;
     if(mass.y>.0)skinMat+=deerBone(limb.y,coatLine.x)*mass.y;
     if(mass.z>.0)skinMat+=deerBone(limb.z,coatLine.x)*mass.z;
     objectNormal=normalize(mat3(skinMat)*objectNormal);
   `).replace('#include <begin_vertex>',`
      vec3 transformed=(skinMat*vec4(position,1.)).xyz;
      // 束毛只在掠射轮廓处立起。正面软压回绒面，避免零散亚像素斑点。
      if(tuft>.5){
        vec3 dir=normalize(mat3(skinMat)*normal);
        float wing=abs(dot(dir,normalize(cameraPosition-transformed)));
        transformed-=dir*.031*smoothstep(.274,.536,wing);
      }
      pulse=transformed;lie=position;albedo=coatTint*coatLine.yzw;
   `);
   sh.fragmentShader=`
     uniform sampler2D winterHair;
     varying vec3 pulse,lie,albedo;
   `+sh.fragmentShader.replace('#include <color_fragment>',`
      vec3 p=lie;
      float neck=smoothstep(.388,.735,p.x)*(1.-smoothstep(.561,.653,p.y));
      vec2 wt=vec2(p.x-.628*p.z,p.y-.462*p.z);
      float low=texture2D(winterHair,wt*1.326).r;
      vec2 hairUV=mix(wt,vec2(-wt.y,wt.x),neck);
      float high=texture2D(winterHair,hairUV*vec2(.33,6.42)+.216*low).r;
      float down=texture2D(winterHair,hairUV*vec2(1.,15.)).r;
      float strand=.067*sin(1496.*hairUV.y+27.*high+3.1*sin(48.*p.x))*(1.-smoothstep(.001,.0038,length(fwidth(hairUV))));
      diffuseColor.rgb=albedo*(.388+.59*high+.556*low+.214*down+strand);
   `).replace('#include <opaque_fragment>',`
     vec3 N=inverseTransformDirection(normal,viewMatrix);
     vec3 V=normalize(cameraPosition-pulse);
     float edge=pow(1.-clamp(dot(N,V),0.,1.),3.42);
     vec3 sky=vec3(.16,.207,.317)*(.787+.487*N.y);
     vec3 town=vec3(.982,.497,.179)*(.175-.16*N.y);
     outgoingLight=outgoingLight*.729+diffuseColor.rgb*(sky+town);
     outgoingLight+=edge*vec3(.046,.062,.089)*(1.+.439*N.y);
     #include <opaque_fragment>
   `);
 };
 return m;
}
function hairPatches(P,N,B,W,C,straps){
 const count=P.length/3;
 const rng=i=>{let s=S(i*1.913)*671.47;return s-Math.floor(s);};
 const groom=[],n=V(),p=V(),d=V(),side=V(),v=V();
 let q=count;
 for(let i=0;i<count;i++){
   p.fromArray(P,3*i);n.fromArray(N,3*i);
   if(straps[i])continue;
   const ruff=p.x>.418&&p.x<.812&&p.y>-.19&&p.y<.566;
   const haunch=p.x<-.408&&p.y>-.326;
   if((!ruff&&!haunch&&p.y<-.52)||p.x>.818||rng(i)>(ruff?.898:haunch?.44:.167))continue;
   const j=3*i;
   const len=(ruff?.048:p.y<-.32?.018:.029)*(.683+.555*rng(i+443));
   d.set(ruff?.12:-.76,-.743+.36*n.y,.15*S(i*5));
   d.addScaledVector(n,.292-n.dot(d)).normalize();
   side.crossVectors(d,n).normalize();
   const width=(.018+.049*rng(i+112))*len;
   for(let h of [-1,1,0]){
     v.copy(p);
     if(h)v.addScaledVector(side,width*h).addScaledVector(n,-.0021);
     else v.addScaledVector(d,len);
     P.push(v.x,v.y,v.z);N.push(n.x,n.y,n.z);
     const shade=h?.969:1.135;
     for(let l=0;l<3;l++){B.push(B[j+l]);W.push(W[j+l]);C.push(C[j+l]*shade);}
   }
   groom.push(q,q+1,q+2);q+=3;
 }
 return groom;
}
// 绑定姿态中，以鹿身上的接触点和法线定出带缘。压在毛皮上的区域共用同一份曲线。
const harnessGuide=[
 {width:.042,thickness:.009,dye:0x6a2619,knots:[
   [.274,.392,0,-.51,.86,0],[.291,.327,.165,-.32,.67,.69],[.319,.224,.236,-.2,.31,.93],
   [.362,.114,.269,-.09,.16,.98],[.386,.04,.274,-.082,-.02,.994],[.475,.016,.264,.334,-.116,.931],
   [.588,-.018,.176,.631,-.299,.713],[.681,-.003,.051,.953,-.243,.165],[.687,.003,0,.965,-.248,0]]},
 {width:.034,thickness:.011,dye:0x941e1d,knots:[
   [.297,.409,0,-.52,.854,0],[.412,.395,.163,-.312,.64,.691],[.486,.317,.219,.045,.261,.96],
   [.554,.237,.224,.182,.113,.976],[.637,.166,.189,.512,-.053,.85],[.71,.136,.106,.817,-.284,.489],
   [.75,.14,0,.94,-.33,0]]},
 {width:.031,thickness:.007,dye:0x702922,knots:[
   [-.524,.322,0,-.1,.99,0],[-.524,.297,.126,-.09,.906,.433],[-.524,.251,.19,-.067,.677,.734],
   [-.524,.19,.241,-.046,.537,.842],[-.524,.123,.279,-.021,.35,.936],[-.524,.063,.294,0,0,1]]}
];
function harnessImprint(P,C){
  const bands=[];
  const straps=new Uint8Array(P.length/3);
  for(let {width,knots} of harnessGuide){
    const curve=new T.CatmullRomCurve3(knots.map(([x,y,z])=>V(x,y,z)));
    for(const {x,y,z} of curve.getSpacedPoints(35))bands.push([x,y,z,1./((width+.009)**2)]);
  }
  for(let k=0;k<P.length;k+=3){
    const x=P[k],y=P[k+1],z=abs(P[k+2]);
    if(y<-.225||y>.542||x<-.669||x>.871||x<.18&&x>-.409)continue;
    let reach=15.;
    for(let j=0;j<bands.length;j++){
       const row=bands[j];
       let dx=x-row[0];if(dx<-.119||dx>.119)continue;
       let dy=y-row[1],dz=z-row[2];
       let q=(dx*dx+dy*dy+dz*dz)*row[3];
       reach=reach<q?reach:q;
    }
    if(reach<4.35)straps[k/3]=1;
    const shade=1.-.559*Math.exp(-.702*reach);
    C[k]*=shade;C[k+1]*=shade;C[k+2]*=shade;
  }
  return straps;
}
function makePelt(data){
 const {p,n,c,b,w,i}=data;
 const P=Array.from(actorData(p,Int16Array),x=>x/23900),N=Array.from(actorData(n,Int8Array),x=>x/127);
 const B=Array.from(actorData(b)),W=Array.from(actorData(w)),C=Array.from(actorData(c),j=>Math.pow(j/255,2.176));
 const straps=harnessImprint(P,C);
 const hairs=hairPatches(P,N,B,W,C,straps);
 const fuzz=new Uint8Array(P.length/3);fuzz.fill(1,straps.length);
 const attr={
   position:new T.Float32BufferAttribute(P,3),normal:new T.Float32BufferAttribute(N,3),
   limb:new T.Uint8BufferAttribute(B,3),impact:new T.Uint8BufferAttribute(W,3,true),
   coatTint:new T.Float32BufferAttribute(C,3),tuft:new T.BufferAttribute(fuzz,1)
 };
 
 const material=winterPelt();
 return i.map((ix,level)=>{
   const geo=new T.BufferGeometry();
   for(let key in attr)geo.setAttribute(key,attr[key]);
   geo.setAttribute('coatLine',new T.InstancedBufferAttribute(new Float32Array(16),4));
   const ids=actorData(ix,Uint16Array);
   if(level===0)geo.setIndex([...ids,...hairs]);else geo.setIndex(new T.BufferAttribute(ids,1));
   const m=new T.InstancedMesh(geo,material,4);
   m.frustumCulled=false;m.visible=false;
   scene.add(m);return m;
 });
}
const herdCoats=makePelt(winterTeam);
const coatDyes=[[.838,.808,.788],[1.21,1.262,1.294],[1.,.883,.859],[.841,.85,.898]];
function judgeRig(node,radius){
 const data=node.userData;
 const p=actorLocal.setFromMatrixPosition(node.matrixWorld);
 p.sub(cam.position).applyQuaternion(inverseEye);
 const f=max(0,-p.z),tan=Math.tan(cam.fov*pi/360);
 const margin=radius*(1.25+.41*max(cam.aspect,1.)*tan);
 data.rigPart=true;
 data.near=p.z<radius&&abs(p.x)<=f*tan*cam.aspect+margin&&abs(p.y)<=f*tan+margin;
 // 宽角镜头与倒影视角仍使用同一运动姿势。
 if(!data.near)data.near=seesReflection(V().setFromMatrixPosition(node.matrixWorld),radius);
 data.ppm=innerHeight*ratio*.5*cam.projectionMatrix.elements[5]/max(.52,p.length()-.735*radius);
 return data;
}
function drawHerd(){
 for(let m of herdCoats){m.visible=false;m.count=0;}
 judgeRig(sleigh,2.55);
 for(let [i,{animal,bones}] of team.entries()){
   const u=judgeRig(animal,2.203);
   if(!u.near)continue;
   const level=u.ppm>158?0:u.ppm>44?1:u.ppm>15?2:3;
   const mesh=herdCoats[level];
   mesh.geometry.attributes.coatLine.setXYZW(mesh.count++,(i+.5)*.25,...coatDyes[i]);
   mesh.visible=true;mesh.geometry.attributes.coatLine.needsUpdate=true;
   for(let [j,bone] of bones.entries()){
     boneWorld.multiplyMatrices(bone.node.matrixWorld,bone.rest).toArray(stagPalette.image.data,320*i+j*16);
   }
 }
 stagPalette.needsUpdate=true;
}
function branchGeometry(){
 const {add,ribbon,build}=accessories();
 for(let s of [-1,1]){
  const tine=(shape,r,dye,tip=.11,n=17)=>{
    const path=new T.CatmullRomCurve3(shape.map(([x,y,z])=>V(x,y,s*z)));
    const N=n===32?12:8;
    const palette=new T.Color(dye);
    const plane=path.computeFrenetFrames(n,false);
    const rows=Array.from({length:n+1},(_,k)=>{
      const u=k/n,p=path.getPointAt(u),t=plane.tangents[k],a=plane.normals[k],b=plane.binormals[k].negate();
      return [u,p,t,a,b];
    });
    const main=n===32;
    const brow=shape[0][0]===.004;
    const geo=atelier(rows,N,([u,p,t,a,b],q,k)=>{
      const dry=smooth((u-.55)/.403);
      const burr=.366*(1.-smooth((u-.024)/.08));
      const crown=main?1.16*Math.exp(-((u-.814)**2)*96.):brow?.672*Math.exp(-((u-.71)**2)*34.):0;
      const fold=.059*S(5*q+6.341*u)+.037*C(3*q-17.1*u+s)+.018*S(15*q+8*u);
      const growth=.033*S(27*u+4*q)+.0175*C(37*u-2*q);
      const width=(mix(1.,tip,u)+burr)*r*(1.+fold+growth)*(k===n?.098:1.);
      const sweep=t.clone().cross(V(0,0,s)).normalize();
      const rib=a.clone().multiplyScalar(width*S(q)).addScaledVector(b,width*C(q));
      rib.addScaledVector(sweep,rib.dot(sweep)*crown);
      const point=p.clone().add(rib);
      const wear=.55+.46*Math.pow(u,.56)+.241*dry+.212*fold+.135*growth+.067*S(6*q+u*11.);
      return [point.x,point.y,point.z,wear,wear*(.95+.19*dry),wear*(.857+.353*dry)];
    });
    add(geo,palette,13);
  };
  // 角座、前额眉枝、侧枝、主梁、冠尖。基部角鞘深，远端磨亮。
  tine([[.039,.093,.062],[.017,.16,.088],[-.118,.311,.182],[-.283,.466,.294],[-.363,.592,.354],[-.317,.728,.377],[-.169,.821,.418],[.069,.851,.39]],.029,0xad8056,.199,32);
  tine([[.004,.179,.104],[.092,.215,.128],[.277,.192,.123],[.362,.234,.086],[.389,.307,.043]],s>0?.021:.016,0xbc925f);
  if(s>0){
    tine([[.28,.197,.119],[.342,.275,.119],[.332,.341,.132]],.017,0xd8b786);
    tine([[.298,.204,.107],[.383,.206,.09],[.429,.242,.071]],.013,0xc09a72);
  }
  tine([[-.134,.329,.192],[-.074,.396,.23],[.085,.485,.251],[.115,.581,.219]],.021,0xbf9465);
  tine([[.031,.448,.238],[.13,.456,.218],[.197,.527,.207]],.014,0xd1b084);
  tine([[-.349,.629,.367],[-.399,.713,.401],[-.408,.804,.432]],.015,0xb3865c);
  tine([[-.319,.731,.377],[-.289,.843,.412],[-.228,.921,.394]],.014,0xcdab7b);
  tine([[-.177,.82,.416],[-.106,.903,.446],[-.034,.948,.449]],.011,0xd7be95);
  for(let k=0;k<4;k++)add(new T.TorusGeometry(.029-.0016*k,.005,5,15),0x71523b,11,V(.036-.004*k,.127+.009*k,(.071+.002*k)*s),V(1,1,1),new T.Euler(1.57,0,.29));
 }
 return build();
}
function headStitch(){
 const {add,ribbon,build}=accessories();
 for(let s of [-1,1]){
   const path=(pts,dye,w,id=11,guide=[0,0,1])=>ribbon(pts.map(([x,y,z])=>[x-.742,y-.647,s*z]),dye,w,w*.81,guide,id,19,8);
   path([[.825,.642,.127],[.84,.663,.13],[.858,.666,.129],[.876,.657,.129],[.895,.634,.124]],0x493429,.0062);
   path([[.826,.641,.128],[.846,.628,.13],[.873,.627,.127],[.895,.634,.124]],0x654a3a,.0038);
   path([[.827,.664,.126],[.856,.679,.126],[.88,.666,.126],[.9,.652,.121]],0xcfb388,.003);
   path([[1.01,.469,.077],[1.056,.461,.077],[1.112,.455,.057],[1.133,.464,.029],[1.141,.461,0]],0x2e1c17,.00291,11,[0,1,0]);
   add(small,0x1b1613,11,V(.369,-.126,s*.051),V(.016,.011,.008),new T.Euler(.24*s,.57*s,.083));
   path([[1.094,.52,.066],[1.11,.534,.058],[1.127,.529,.044],[1.133,.52,.04]],0x553d30,.004);
   path([[.689,.778,0],[.701,.771,.062],[.719,.733,.11],[.741,.653,.144],[.807,.534,.142],[.864,.471,.096],[.922,.457,.063],[.935,.44,.037],[.935,.433,0]],0x682514,.0087,11,[1,0,0]);
   path([[.773,.581,.149],[.839,.56,.148],[.935,.543,.11],[1.006,.519,.09]],0x833827,.0097,11,[0,1,0]);
   path([[1.01,.658,0],[1.009,.646,.04],[1.011,.614,.068],[1.013,.535,.088],[1.009,.504,.092],[1.002,.451,.069],[.991,.422,.015],[.991,.421,0]],0x7a291c,.0096,11,[1,0,0]);
   add(new T.TorusGeometry(.016,.0037,6,15),trim,9,V(.261,-.124,.094*s),V(1,1,1));
 }
 return build();
}
function earLeather(){
 const ring=[[0,.018,.026],[.026,.041,.031],[.062,.044,.029],[.088,.046,.022],[.117,.04,.016],[.137,.026,.012],[.153,.014,.006],[.167,.001,.002]];
 const geo=atelier(ring,16,([u,r,w],a,k)=>{
   const fold=.016*Math.pow(Math.max(0.,C(a)),2)*smooth(u/.075);
   const q=.62+.378*S(k*.47);
   const tone=C(a)>.331?[.445,.213,.134]:[.328,.199,.136];
   return [S(a)*r,u,w*C(a)-fold-.014*S(u*20),...tone.map(v=>v*q)];
 });
 return fabricID(geo,10);
}
function winterTack(){
 const {add,ribbon,build}=accessories();
 for(let s of [-1,1]){
   const path=a=>a.map(([x,y,z])=>[x,y,z*s]);
   for(let [j,{width,thickness,dye,knots}] of harnessGuide.entries()){
     const scale=j===2?19:24,N=12;
     const curve=new T.CatmullRomCurve3(path(knots).map(q=>V(...q)));
     const direction=new T.CatmullRomCurve3(knots.map(([x,y,z,a,b,c])=>V(a,b,s*c)));
     const rows=Array.from({length:scale+1},(_,k)=>{
       const u=k/scale,p=curve.getPointAt(u),t=curve.getTangentAt(u);
       const skin=direction.getPoint(curve.getUtoTmapping(u)).normalize();
       const lateral=t.clone().cross(skin).normalize(),n=lateral.clone().cross(t).normalize();
       // 绒面内衬向鹿身内侧延伸，取收腿、伸蹄期间实测的法线间隙。
       const lining=j===2?.014+.01*S(pi*u)**2:j===1?.019+.008*S(pi*u):.017+.003*S(pi*u)**2;
       return [p,lateral,n,lining];
     });
     const trim=[];
     const strip=atelier(rows,N,([p,a,b,lining],q)=>{
       const u=S(q),v=C(q),r=width*Math.sign(u)*Math.pow(abs(u),.44);
       const h=v<0?-lining*Math.pow(-v,.41):thickness*Math.pow(v,.51);
       const point=p.clone().addScaledVector(a,r).addScaledVector(b,h-1.47*r*r);
       trim.push(18.5+.5*r/width);
       const shade=.719+.283*v-.096*abs(u);
       return [point.x,point.y,point.z,shade,shade,shade];
     });
     strip.userData.edge=trim;
     add(strip,dye,18);
   }
   ribbon(path([[.388,.043,.273],[.465,.103,.261],[.554,.197,.238],[.601,.201,.224]]),0x703226,.025,.008,[.11,1,0],11,10,9);
   for(let [x,y,z] of [[-.524,.063,.327],[.386,.04,.321]]){
     add(new T.TorusGeometry(.035,.0068,8,22),trim,9,V(x,y,z*s),V(1,1,1),new T.Euler(0,pi*.5,0));
     add(new T.TorusGeometry(.018,.0041,6,14),0xdda15c,9,V(x,y,(z-.035)*s),V(1,1,1),new T.Euler(pi*.5,0,0));
     add(small,0x93542d,11,V(x,y,(z-.038)*s),V(.025,.027,.016));
   }
   add(cyl,0xd7ad69,9,V(.418,.04,.321*s),V(.018,.042,.018),new T.Euler(0,0,-pi*.5));
   for(let [x,y,z] of [[.489,.316,.232],[.559,.231,.238],[.663,.153,.188],[.348,.173,.273]]){
     add(sphere,0xeba84b,9,V(x,y,z*s),V(.026,.029,.024));
     add(small,0x4b2d21,9,V(x,y-.016,(z+.016)*s),V(.02,.005,.005));
   }
 }
 return build();
}
const crownBranch=branchGeometry(),mount=headStitch(),softEar=earLeather(),breastpiece=winterTack();
const reins=[];
for(let i=0;i<4;i++){
 const animal=group(sleigh,2.91+2.6*i,0,0),legs=[],ears=[],eyes=[];
 const root=winterTeam.root.map(p=>V(...p));
 const bones=[{node:animal,rest:new T.Matrix4()}];
 function joint(n,parent){
   const center=root[n],p=center.clone().sub(root[parent]);
   const node=group(bones[parent].node,p.x,p.y,p.z);
   bones[n]={node,rest:new T.Matrix4().makeTranslation(-center.x,-center.y,-center.z)};
   return node;
 }
 const neck=joint(1,0),head=joint(2,1),tail=joint(3,0);
 tailor(animal,breastpiece,0xffffff,0,0,0,1,1,1);
 tailor(head,mount,0xffffff,0,0,0,1,1,1);
 const span=.886+.093*C(i*5.13);
 tailor(head,crownBranch,0xffffff,.013*(1-span),.12*(1-span),0,1.024-.036*i,span,.948+.052*S(5.11*i),-.013,.041*C(i),-.041+.045*S(i));
 for(let s of [-1,1]){
   const ear=group(head,-.043,.056,.102*s);
   ears.push(ear);tailor(ear,softEar,0xffffff,0,0,0,1,1,1);
   const eye=group(head,.113,-.005,.1227*s);
   eyes.push(eye);
   orb(eye,0x251712,0,0,0,.029,.02,.014,0,.113*s,-.116);
   detail(eye,0x150f12,.002,0,.009*s,.021,.014,.006,0,.152*s,-.091);
   detail(eye,0xeddccb,.009,.007,.014*s,.003,.002,.003);
   for(let side of [-1,1]){
     const j=4+legs.length*4;
     legs.push({thigh:joint(j,0),shin:joint(j+1,j),pastern:joint(j+2,j+1),hoof:joint(j+3,j+2),s,side});
   }
 }
 team.push({animal,head,legs,tail,ears,eyes,bones,neck});
}
