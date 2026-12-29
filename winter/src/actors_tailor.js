// 蒙皮骨架参考常服静止姿态，单位为米。每位居民有一行当前姿势矩阵，所有服装、鞋、掌指共用。
const coatAtlas=new T.DataTexture(new Float32Array(64*32*4),64,32,T.RGBAFormat,T.FloatType);
coatAtlas.minFilter=coatAtlas.magFilter=T.NearestFilter;
coatAtlas.generateMipmaps=false;
const tailorPasses=[];
function weaveMaterial(atlas){
 const mat=new T.MeshStandardMaterial({map:actorImage(atlas),side:T.DoubleSide,roughness:.81});
 mat.onBeforeCompile=sh=>{
   const bounce=typeof prepareBounce==='function';
   if(bounce)prepareBounce(sh);

   sh.uniforms.clothClock=portraitClock;sh.uniforms.dustYarn=texset.snow_02_diff;sh.uniforms.poses={value:coatAtlas};sh.uniforms.feltWindow=glowNear;
   sh.uniforms.feltLamp=nearestLight;sh.uniforms.hearth=cafePower;
   sh.vertexShader=`
   attribute vec3 anchors,loadWeights,grasp;
   attribute vec2 garment;attribute vec4 knuckles;
   attribute vec4 palette,pose;
   varying vec3 knitWorld;
   varying vec3 garmentCoord;
   varying vec4 clothProperties,baseTint;
   uniform sampler2D poses;uniform float clothClock;
   mat4 hinge(float ix){
      vec2 uv=vec2((ix*4.+.5)/64.,pose.x);
      vec2 d=vec2(.015625,0.);
      return mat4(texture2D(poses,uv),texture2D(poses,uv+d),texture2D(poses,uv+2.*d),texture2D(poses,uv+3.*d));
   }
   `+sh.vertexShader.replace('#include <beginnormal_vertex>',`
     #include <beginnormal_vertex>
     vec3 mass=loadWeights/max(.001,loadWeights.x+loadWeights.y+loadWeights.z);
     mat4 frame=hinge(anchors.x)*mass.x;
     if(mass.y>0.)frame+=hinge(anchors.y)*mass.y;
     if(mass.z>0.)frame+=hinge(anchors.z)*mass.z;
     float squeeze=pose.z>.5&&position.x<0.?.031:pose.y;
     bool finger=garment.y>3.5&&garment.y<4.5;
     if(finger)objectNormal=mix(objectNormal,knuckles.xyz,squeeze);
     objectNormal=normalize(mat3(frame)*objectNormal);
   `).replace('#include <begin_vertex>',`
     vec3 base=position+grasp*squeeze;
     if(garment.y<1.5&&base.y>.238){
       float arm=dot(mass,step(vec3(.5),anchors)*(1.-step(vec3(4.5),anchors)));
       float fade=smoothstep(.253,.421,base.y)*(1.-arm);
       float pull=smoothstep(.046,.204,abs(base.x));
       base.x-=sign(base.x)*.028*fade*pull;
       base.y-=.023*fade*pull;
     }
     if(garment.y<1.5&&base.y<.125&&abs(base.x)<.19&&pose.w<21.5){
       float wind=sin(clothClock*1.23+pose.w*4.13)+.399*sin(clothClock*2.17+position.x*6.29);
       base.z+=wind*.0027*(1.-smoothstep(-.041,.125,base.y));
     }
     vec3 transformed=(frame*vec4(base,1.)).xyz;
     knitWorld=transformed;
     garmentCoord=base;
     clothProperties=vec4(garment,pose.zw);
     if(finger)clothProperties.x=mix(garment.x,knuckles.w,squeeze);
     baseTint=palette;
   `);
   sh.fragmentShader=`
   uniform vec4 feltWindow[8],feltLamp[6];
   uniform float hearth;uniform sampler2D dustYarn;
   varying vec3 knitWorld;
   varying vec3 garmentCoord;
   varying vec4 clothProperties,baseTint;
   `+sh.fragmentShader.replace('#include <color_fragment>',`
     float id=clothProperties.y;float cuticle=0.;
     bool glove=id>3.5&&id<4.5;
     bool leather=id>2.5&&id<3.5||id>5.5;
     bool wool=id<1.5;
     vec3 p=garmentCoord;
     vec3 dye=diffuseColor.rgb;
     float fibre=dot(dye,vec3(.255,.685,.06));
     float closeUp=1.-smoothstep(.00072,.004,length(fwidth(p)));
     vec2 stitch=vec2(p.x+.327*p.z,p.y-.534*p.z);
     float grain=sin(1784.*stitch.x+14.*sin(p.y*216.))*sin(1487.*stitch.y);
     if(wool){
        vec3 coat=baseTint.rgb;
        diffuseColor.rgb=coat*clamp(fibre*(baseTint.w<.5?7.1:4.7),.035,2.);
        // 非周期色斑按面料局部坐标取样。近距离才出现纤维、双股斜纹和微小绒团。
        float fleck=texture2D(dustYarn,stitch*9.314).r;
        float flock=texture2D(dustYarn,stitch*37.51+.17).r;
        float woven=sin(667.*stitch.y+91.*stitch.x)*sin(893.*stitch.x-126.*stitch.y);
        float yarn=smoothstep(.431,.868,flock)*smoothstep(.285,.688,fleck);
        float bloom=smoothstep(.652,.918,fleck);
        float middle=1.-smoothstep(.002,.01,length(fwidth(p)));
        diffuseColor.rgb*=.873+.279*fleck+middle*(.183*(flock-.537)+.051*grain)+closeUp*(.19*woven+.086*grain);
        diffuseColor.rgb+=vec3(.061,.044,.036)*yarn*middle+.014*bloom;
        if(baseTint.w<.5){
           float button=abs(abs(p.x)-.012);
           float front=smoothstep(.111,.167,p.z)*(1.-smoothstep(.284,.329,p.y));
           float hem=1.-smoothstep(.00084,.0023,button);
           float holes=.5+.5*cos(1198.*p.y+18.*p.x);
           diffuseColor.rgb*=1.-.172*front*(1.-smoothstep(.011,.034,abs(p.x)))+.214*hem*holes*closeUp*front;
           diffuseColor.rgb+=vec3(.0011,.0016,.0021);
        }
     }else if(id<2.5){
        diffuseColor.rgb=vec3(.184,.178,.212)*mix(vec3(fibre),dye,.48);
        vec2 rise=vec2(abs(p.x)-.103,p.z);
        float cut=p.y+.64-.008*cos(atan(rise.x,rise.y));
        float edgeShade=1.-smoothstep(.008,.043,cut);
        float hemstitch=1.-smoothstep(.001,.0026,abs(cut-.024));
        diffuseColor.rgb*=1.-.37*edgeShade-.148*hemstitch+.17*closeUp*grain;
     }else if(leather){
        float h=p.y+.743;
        float side=abs(abs(p.x)-.103);
        float toe=smoothstep(.072,.156,p.z);
        float welt=1.-smoothstep(.002,.006,abs(h+.041+toe*.013));
        float cord=cos(p.z*686.+side*336.+.366*sin(p.z*154.));
        float pores=texture2D(dustYarn,stitch*14.72).r;
        vec3 grainDye=id>5.5?vec3(.032,.018,.012):dye*vec3(1.19,.922,.813);
        diffuseColor.rgb=grainDye*(.855+.281*pores);
        if(id>5.5){
           vec2 boot=vec2(abs(p.x)-.103-.006*smoothstep(.021,.063,h),p.z+.004);
           float a=atan(boot.x,boot.y);
           float top=h-.0032*cos(a)+.0027*sin(3.*a);
           float join=abs(abs(boot.x)-.0265);
           float rear=abs(abs(boot.x)-.0092);
           float seam=min(abs(top-.089),mix(rear,join,smoothstep(-.016,.017,p.z)));
           float pierce=cos(994.*(top+.023*a));
           float thread=.587+.376*pierce;
           float raised=1.-smoothstep(.0012,.0031,seam);
           float lining=smoothstep(.080,.086,top)*(1.-smoothstep(.099,.107,top));
           float channel=(1.-smoothstep(.016,.024,abs(boot.x)))*smoothstep(.012,.029,p.z);
           diffuseColor.rgb*=.84+.134*closeUp*grain+.174*lining-.313*channel;
           diffuseColor.rgb*=1.-.52*raised+1.641*closeUp*thread*(1.-smoothstep(.00048,.00138,abs(seam-.0029)));
           if(id>6.5){
             diffuseColor.rgb=(id>7.5?vec3(.128,.065,.026):vec3(.102,.067,.042))*(.87+.417*pores+.187*grain*closeUp);
           }
        }
        diffuseColor.rgb*=1.-.167*(1.-smoothstep(-.062,-.046,h))+.173*cord*welt*closeUp;
        float crease=1.-smoothstep(.0013,.0038,abs(p.z-.119-side*.194));
        float stitchLine=1.-smoothstep(.001,.0024,abs(p.z-.122-side*.194));
        float thread=pow(.5+.5*sin(side*1074.),2.)*closeUp;
        diffuseColor.rgb*=(1.-.289*crease*smoothstep(-.052,-.035,h))*(1.+.486*thread*stitchLine);
        diffuseColor.rgb*=.848+.268*pores;
     }else if(glove){
        float speckle=texture2D(dustYarn,stitch*14.738).r;
        vec3 outside=inverseTransformDirection(normalize(vNormal),viewMatrix);
        float shade=smoothstep(-.62,.73,outside.y);
        float wrist=1.-smoothstep(.016,.041,-p.y-.082);
        if(clothProperties.z>.5){
           // 甲面、指缘、皱褶使用与面部同一套肤色图。屈指时法线与指缝受光一起改变。
           cuticle=clamp((1.-diffuseColor.a)*1.36,0.,1.);
           diffuseColor.rgb=mix(vec3(.388,.184,.131),dye*vec3(.804,.627,.604),.89);
           diffuseColor.rgb*=.784+.248*shade+.184*closeUp*(speckle-.439);
           diffuseColor.rgb*=1.-.33*wrist;
           diffuseColor.a=1.;
        }else{
           diffuseColor.rgb=vec3(.087,.037,.024)*(.782+.346*shade+.221*speckle+.101*closeUp*grain);
           diffuseColor.rgb*=1.-.24*wrist;
        }
     }else{
        diffuseColor.rgb=mix(dye,vec3(fibre)*vec3(.98,.72,.53),.35)*.86;
     }
     float occl=clothProperties.x;
     // 领口、内搭及腋下的局部遮光随衣物运动，鞋底落地加深。
     occl*=1.-.47*smoothstep(.397,.531,p.y)*(1.-smoothstep(.059,.149,length(p.xz)));
     occl*=1.-.27*(1.-smoothstep(-.826,-.783,p.y));
     if((wool||leather)&&clothProperties.w<21.5){
        vec2 grainCoord=vec2(p.x+.224*p.y,p.z+.416*p.y);
        vec3 nface=inverseTransformDirection(normalize(vNormal),viewMatrix);
        float lift=smoothstep(.278,.81,nface.y);
        float powder=texture2D(dustYarn,grainCoord*3.642).r;
        float flecks=texture2D(dustYarn,grainCoord*19.1+vec2(.546)).r;
        float snow=smoothstep(.68,.888,.83*powder+.32*flecks);
        if(wool){
           float brushed=clamp(2.52*(baseTint.w-step(.6,baseTint.w)),0.,1.);
           float across=smoothstep(.061,.158,-p.x)*smoothstep(-.069,.062,p.z);
           snow*=.382*lift*smoothstep(.398,.505,p.y)*(1.-.964*brushed*across);
        }
        else{
           float grit=texture2D(dustYarn,grainCoord*28.76+vec2(.257)).r;
           float feather=.259+.741*smoothstep(.763,.833,-p.y);
           snow*=.184*feather*(.413+lift)*(.187+.813*smoothstep(.461,.841,grit));
        }
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.639,.705,.821),snow);
     }
     diffuseColor.rgb*=occl;
   `).replace('#include <roughnessmap_fragment>',`
     #include <roughnessmap_fragment>
     roughnessFactor=id>7.5?.321:leather?.697:glove?.657-.333*cuticle:wool?.913:.85;
   `).replace('#include <opaque_fragment>',`
     vec3 N=inverseTransformDirection(normal,viewMatrix);
     vec3 V=normalize(cameraPosition-knitWorld);
     float edge=pow(1.-clamp(dot(N,V),0.,1.),3.2);
     float room=1.-smoothstep(2.7,3.85,distance(knitWorld.xz,vec2(8.,12.37)));
     vec3 skyLight=${bounce?'streetIrradiance(knitWorld+.113*N)':'vec3(.93,0.,0.)'};
     float windowHot=.68*skyLight.y+step(22.5,clothProperties.w)*(.421+.421*max(0.,N.y));
     outgoingLight*=vec3(.889,.956,1.023)*(.28+.74*skyLight.x);
     vec3 lampColor=vec3(1.,.542,.264);
     for(int j=0;j<4;j++){
       vec3 l=feltLamp[j].xyz-knitWorld,w=feltWindow[j].xyz-knitWorld;
       float power=feltLamp[j].w/(.94+dot(l,l)),shine=feltWindow[j].w/(1.+dot(w,w));
       windowHot+=power*max(0.,dot(normalize(l),N)*.784+.216)+shine*max(0.,dot(normalize(w),N)*.82+.18);
     }
     windowHot+=.29*exp(-.31*abs(length(knitWorld.xz)-3.85));
     windowHot+=room*(.147+.59*hearth)*(1.+.54*N.y);
     windowHot=windowHot/(1.+.191*windowHot);
     outgoingLight+=lampColor*windowHot*(diffuseColor.rgb*1.13+edge*.061*occl);
     if(wool){
       float pile=pow(1.-clamp(dot(N,V),0.,1.),1.97);
       float light=smoothstep(-.56,.618,N.y);
       outgoingLight*=.926+.129*light;
       outgoingLight+=pile*occl*mix(vec3(.027,.034,.049),vec3(.076,.087,.101),light);
     } else outgoingLight+=edge*occl*vec3(.021,.03,.063)*.48;
     if(glove){
       outgoingLight*=.557+.444*occl;
       if(clothProperties.z>.5){
         float gloss=pow(max(0.,dot(normalize(V+vec3(-.32,.61,.344)),N)),94.);
         outgoingLight+=gloss*cuticle*vec3(.31,.236,.147);
         outgoingLight*=vec3(.806,.856,.879);
       }
     }
     outgoingLight*=mix(1.,.283+.717*hearth,room);
     #include <opaque_fragment>
   `);
 };
 return mat;
}
function initGarments(){
 for(let [style,f] of actorCoats.entries()){
  const attr=T.BufferAttribute,poss=actorData(f.p,Int16Array);
  const n=poss.length/3,reg=new Float32Array(n*2),occ=actorData(f.a),regions=actorData(f.k);
  const fold=new Int8Array(n*4);
  if(f.c){
    const indices=actorData(f.c[0],Uint16Array),values=actorData(f.c[1],Int8Array);
    for(let j=0;j<indices.length;j++)for(let k=0;k<4;k++)fold[indices[j]*4+k]=values[j*4+k];
  }
  const grasp=new Float32Array(n*3),vi=actorData(f.g[0],Uint16Array),dv=actorData(f.g[1],Int8Array);
  for(let k=0;k<vi.length;k++)for(let j=0;j<3;j++)grasp[3*vi[k]+j]=dv[3*k+j]/1230;
  for(let k=0;k<n;k++){reg[2*k]=occ[k]/255;reg[2*k+1]=regions[k];}
  const attributes={position:new attr(Float32Array.from(poss,x=>x/30000),3),
   normal:new attr(actorData(f.n,Int8Array),3,true),uv:new attr(actorData(f.u,Uint16Array),2,true),
   anchors:new attr(actorData(f.b),3),loadWeights:new attr(actorData(f.w),3,true),
   grasp:new attr(grasp,3),knuckles:new attr(fold,4,true),garment:new attr(reg,2)};
  const mat=weaveMaterial(f.t),levels=[];
  for(let j=0;j<f.i.length;j++){
   const geo=new T.BufferGeometry();
   for(let key in attributes)geo.setAttribute(key,attributes[key]);
   geo.setIndex(new attr(actorData(f.i[j],Uint16Array),1));
   for(let key of ['palette','pose'])geo.setAttribute(key,new T.InstancedBufferAttribute(new Float32Array(4*people.length),4));
   const m=new T.InstancedMesh(geo,mat,people.length);
   m.frustumCulled=false;m.visible=false;
   scene.add(m);levels.push(m);
  }
  tailorPasses.push(levels);
 }
 actorCoats.length=0;
}
function tailorPerson(g,torso,arms,legs,i,color){
 const u=g.userData;
 const slim=[1,2,3,6,7,8,9].includes(portraitSubjects[i]);
 for(let k=0;k<2;k++){
    const a=arms[k];
    a.shoulder.position.set((k*2-1)*(slim?.1665:.183),slim?.428:.434,0);
 }
 const fitted=u.style=+[0,1,2,3,4,6,9,12,15,16,18,21,23,25,27].includes(i);
 u.dye=new T.Color(color);
 const bones=[torso,...arms.map(a=>a.shoulder),...arms.map(a=>a.elbow),...arms.map(a=>a.wrist),
  ...legs.map(l=>l.hip),...legs.map(l=>l.knee),...legs.map(l=>l.ankle)];
 const centers=[[0,0]];
 for(let [x,y] of [[.194,.443],[.194,.163],[.194,-.082],[.103,-.012],[.103,-.383],[.103,-.743]])
   centers.push([-x,y],[x,y]);
 u.joints=bones.map((bone,k)=>({bone,rest:new T.Matrix4().makeTranslation(-centers[k][0],-centers[k][1],0)}));
}
const boneWorld=new T.Matrix4();
function drawGarments(t){
 for(let levels of tailorPasses)for(let m of levels)m.count=0;
 for(let {i,g,arms} of people){
   const u=g.userData;
   if(!u.near)continue;
   const dress=u.style,level=u.ppm>=365?0:u.ppm>121?1:u.ppm>33?2:3;
   let m=tailorPasses[dress][level],attr=m.geometry.attributes;
   const q=m.count++;
   const sweep=(t+i*5.81+.53)%14.64;
   const dust=[6,7,8,10,13,17,20].includes(i)?smooth((sweep-.86)/.417)*(1.-smooth((sweep-4.77)/5.13)):0.;
   attr.palette.setXYZW(q,u.dye.r,u.dye.g,u.dye.b,dress+.396*dust);
   attr.pose.setXYZW(q,(i+.5)/32,i===21?.944:u.carry?0:i===22?1.:.183+.084*S(1.47*t+i),+(i===22),i);
   for(let k=0;k<u.joints.length;k++){
    const {bone,rest}=u.joints[k];
    boneWorld.multiplyMatrices(bone.matrixWorld,rest).toArray(coatAtlas.image.data,256*i+k*16);
   }
 }
 coatAtlas.needsUpdate=true;
 for(let levels of tailorPasses)for(let m of levels){
   m.visible=m.count>0;
   if(m.visible){
     m.geometry.attributes.pose.needsUpdate=m.geometry.attributes.palette.needsUpdate=true;
   }
 }
}
