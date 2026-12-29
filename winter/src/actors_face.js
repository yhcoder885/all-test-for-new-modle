// CC0 数据经过本项目的材质合图、局部遮挡烘焙、表情和拓扑变换。所有形变都在局部空间执行。
function actorData(encoded,Type=Uint8Array){
  const raw=atob(encoded),bytes=new Uint8Array(raw.length);
  for(let n=0;n<raw.length;n++)bytes[n]=raw.charCodeAt(n);
  return new Type(bytes.buffer);
}
function actorImage(url){
  let texture;
  readyImages.push(new Promise((resolve,reject)=>{
    texture=imgLoader.load(url,resolve,undefined,reject);
  }));
  texture.colorSpace=T.SRGBColorSpace;
  texture.anisotropy=onCPU?1:4;
  return texture;
}
const portraitSubjects=[2,0,7,3,4,4,2,3,0,6,5,0,2,4,1,9,7,2,1,5,9,5,8,4,0,2,9,5,1];
const facePasses=[],portraitClock={value:0};
let winterCap,skinPores;
function beanie(){
 if(winterCap)return winterCap;
 const bands=[[-30,73],[-24,83],[-20,91],[-16,94],[13,95],[17,94],[19,91],[20,89],[24,90],[31,91],[44,88],[73,85],[104,76],[128,57],[139,45],[144,32],[151,20],[151,9],[147,1]];
 const cap=atelier(bands,72,([h,r],a,j)=>{
   let v=smooth((h-21)/133),k=j<8?.9:1.;
   const rip=.0024*C(8*a+15*v)+.0014*S(13*a+9*v);
   const stitch=j<8?.00074*C(36*a):0.;
   const pinches=.009*Math.pow(.5+.5*C(7*a-v*3),4)*smooth((v-.37)/.49);
   const x=r*.001+rip*.42+stitch-pinches;
   let shade=(j===6?.66:j===7?.48:j===8?.71:j>=17?.63:1)*(.966-.11*pinches*100)*(j<8?.92+.08*C(36*a):1.);
   return [x*S(a)-.017*v*v,.001*h+.027*(1-v)+.027*C(a)*(1-v)+.002*S(4*a+5*v)+.63*rip,
    (1.255*x)*C(a)-.012-.051*v*v,shade,shade,shade];
 });
 return winterCap=fabricID(cap,5);
}
function portraitRig(g,head,i,scarf,coat){
 const type=g.userData.profile=portraitSubjects[i]??i%6;
 const kid=i<21&&i%7===2;
 const size=(kid?1.13:1.021)*(.998+.029*S(188*i));
 head.scale.set(size*(1+.048*S(i*81)),size*(.998+.027*C(i*23)),size);
 head.userData.setback=type===5?.014:type===3?.006:0;
 head.position.set(0,.719-head.userData.setback,.035);
 const hatOn=g.userData.hatOn=[0,2,4,5,8,9,10,13,16,17,18,21,26].includes(i);
 if(hatOn){
   const col=i===21?coat:(i%2?coat:scarf);
   tailor(head,beanie(),col,0,0,0,1,1,1);
   if(i%3===0){
     orb(head,scarf,-.016,.163,-.069,.032,.03,.034);
     for(let k=0;k<10;k++)detail(head,scarf,-.016+.027*S(2.4*k),.163+.011*C(7.5*k),-.069+.026*C(2.4*k),.008,.013,.011);
   }
 }
}
function personFaceMaterial(atlas){
 const mat=new T.MeshStandardMaterial({map:actorImage(atlas),side:T.DoubleSide,roughness:.624,metalness:0.});
 mat.onBeforeCompile=sh=>{
   const bounce=typeof prepareBounce==='function';
   if(bounce)prepareBounce(sh);

   sh.uniforms.poresMap={value:skinPores};sh.uniforms.grainSkin=texset.snow_02_diff;sh.uniforms.faceWindow=glowNear;sh.uniforms.faceLamp=nearestLight;
   sh.uniforms.hearth=cafePower;sh.uniforms.portraitClock=portraitClock;
   sh.vertexShader=`attribute vec3 closeLid,smile;
   attribute vec2 region;attribute vec4 diffusion;uniform float portraitClock;
   attribute vec4 expression,characterTone;attribute vec3 nape;
   varying vec3 cheekWorld,facePos;
   varying vec4 faceBlock,dye,transport;
   `+sh.vertexShader.replace('#include <begin_vertex>',`
   vec3 transformed=position+(closeLid*expression.x+smile*expression.y)/7500.;
   float kind=region.y;
   if(kind<.5||kind>4.5&&kind<5.5){
      vec3 foot=nape+vec3(.779*position.x,position.y+.163,.706*(position.z+.03));
      transformed=mix(transformed,foot,smoothstep(.096,.153,-position.y)*(1.-smoothstep(.033,.062,position.z)));
   }
   if(kind>.5&&kind<1.5){
     vMapUv+=expression.zw;
     vMapUv.x+=sign(position.x)*.0036*clamp(characterTone.w-4.,0.,1.);
   }
   if(kind>1.5&&kind<2.5||kind>7.5&&kind<10.5){
     float fringe=(1.-smoothstep(.021,.072,position.y))*smoothstep(.012,.054,position.z);
     transformed.z-=.0026*fringe;
     if(mod(min(characterTone.w,4.),2.)>.5){
        float pinch=smoothstep(-.028,.011,position.y-.21*position.z);
        transformed.xz=mix(transformed.xz,vec2(.85,.819)*(position.xz+vec2(0.,.016))-vec2(0.,.016),pinch);
     }
     float wind=portraitClock*.91+instanceMatrix[3].x*.398+instanceMatrix[3].z*.18;
     float gust=sin(wind)+.318*sin(1.72*wind+.845)+.214*sin(3.52*wind+.147);
     if(position.y<-.052){
       float wave=smoothstep(.052,.213,-position.y);
       transformed.x+=(gust*.0098+expression.y*.003)*wave;
       transformed.z-=.0042*wave*sin(wind+wave*.813);
     }
     if(kind>7.5&&kind<8.5){
       float freeTip=smoothstep(.519,.973,region.x/255.);
       transformed.x+=.0009*freeTip*gust;
       transformed.y+=.00056*freeTip*sin(wind*1.71+44.*position.x);
     }
   }
   cheekWorld=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
   facePos=position;
   faceBlock=vec4(region.x/255.,region.y,expression.xy);
   transport=vec4(mat3(modelMatrix*instanceMatrix)*diffusion.xyz,diffusion.w);
   dye=characterTone;
   `);
   sh.fragmentShader=`
   uniform sampler2D grainSkin,poresMap;uniform vec4 faceWindow[8],faceLamp[6];uniform float hearth;
   varying vec3 cheekWorld,facePos;
   varying vec4 faceBlock,dye,transport;
   `+sh.fragmentShader.replace('#include <color_fragment>',`
     vec3 q=facePos;
     q.x=abs(q.x);
     float kind=faceBlock.y;
     bool hair=kind>1.5&&kind<4.5||kind>7.5&&kind<10.5;bool fleece=kind>10.5;
     bool skin=kind<.5||kind>4.5&&kind<7.5;
     bool eyes=kind>.5&&kind<1.5;
     float occ=faceBlock.x;
     float lightScatter=0.;
     float throat=0.;
     vec2 surfaceUV=vec2(.089*atan(facePos.x,q.z+.017001),q.y);
     vec4 poreTex=vec4(.5);
     float microWeight=0.;
     float forehead=0.;
     if(skin){
       vec2 uvSkin=facePos.xy+vec2(.71,.47)*q.z;
       float pore=texture2D(grainSkin,uvSkin*6.81).r-.44;
       float pixels=length(fwidth(surfaceUV));
       microWeight=1.-smoothstep(.00049,.00172,pixels);
       poreTex=texture2D(poresMap,surfaceUV*19.23077);
       vec2 irisPad=(q.xy-vec2(.029,.001))/vec2(.017,.009);
       microWeight*=1.-.87*exp(-dot(irisPad,irisPad))*smoothstep(.049,.074,q.z);
       // 前额和鼻翼反光较集中。面颊细部主要由柔和的起伏塑造。
       forehead=smoothstep(.007,.028,q.y)*(1.-smoothstep(.026,.062,q.x));
       forehead+=smoothstep(.067,.094,q.z)*(1.-smoothstep(.009,.02,q.x));
       float pores=(poreTex.b-.51)*microWeight;
       diffuseColor.rgb*=1.+.263*pores;
       float warm=(poreTex.a-.51)*(.52+.48*microWeight);
       diffuseColor.rgb*=vec3(1.+.077*warm,1.-.06*warm,1.-.089*warm);
       float patina=texture2D(grainSkin,uvSkin*1.15).r-.44;
       float granular=1.-smoothstep(.00061,.00182,length(fwidth(uvSkin)));
       diffuseColor.rgb*=1.+.096*patina+.198*pore*granular;
       vec2 f=(q.xy-vec2(.044,-.035))/vec2(.028,.021);
       float blush=exp(-dot(f,f))*smoothstep(.031,.071,q.z);
       f=(q.xy-vec2(.005,-.041))/vec2(.014,.013);
       blush+=.7*exp(-dot(f,f))*smoothstep(.07,.09,q.z);
       diffuseColor.rgb*=vec3(1.+blush*.081,1.-blush*.19,1.-blush*.134);
       // 车厢材质标签的插值略小于整数时，也应保留原先的帽子标记。
       float hatShadow=mod(floor(min(dye.w,4.)+.5),2.)*smoothstep(.001,.052,q.y+.12*q.z);
       occ*=1.-.59*hatShadow;
       lightScatter=.016+.038*blush+.019*smoothstep(.069,.088,q.x);
       float rimEar=smoothstep(.066,.082,q.x)*smoothstep(-.071,-.039,q.y)*(1.-smoothstep(-.015,.013,q.y));
       diffuseColor.rgb*=vec3(1.+.069*rimEar,1.-.104*rimEar,1.-.115*rimEar);
       // 眼窝、鼻下和唇线保留解剖转折，即使面对灯火也不冲掉深色。
       vec2 under=(q.xy-vec2(.031,.001))/vec2(.022,.014);
       float lid=exp(-dot(under,under))*smoothstep(.042,.067,q.z);
       under=(q.xy-vec2(.011,-.044))/vec2(.007,.005);
       float nose=exp(-dot(under,under))*smoothstep(.071,.09,q.z);
       occ*=1.-.257*lid-.287*nose;
       // 下颌边缘悬在颈前，阴影随头转动。颧部与下唇附近的色温略有差异。
       float jaw=smoothstep(.006,.027,q.z)*(1.-smoothstep(.046,.084,q.z));
       float underside=smoothstep(.074,.128,-q.y+.141*q.x);
       float chin=1.-smoothstep(.044,.073,q.x);
       throat=underside*chin*(.247+.843*jaw);
       throat+=.164*underside*smoothstep(.128,.174,-q.y);
       // 面颊到下颌的软遮蔽，让骨性转折进入颈部阴影。
       float mandible=smoothstep(.058,.094,-q.y+.138*q.x)*smoothstep(.021,.049,q.z);
       mandible*=1.-smoothstep(.051,.082,q.z);
       throat+=.345*mandible*(1.-smoothstep(.094,.124,-q.y));
       occ*=1.-.461*throat;
       vec2 lowerLip=(q.xy-vec2(.009,-.067))/vec2(.018,.0064);
       float lip=exp(-dot(lowerLip,lowerLip))*smoothstep(.076,.089,q.z);
       vec2 corner=(q.xy-vec2(.026,-.063))/vec2(.006,.005);
       float smileFold=exp(-dot(corner,corner))*smoothstep(.063,.084,q.z);
       diffuseColor.rgb*=vec3(1.+.116*lip,1.-.123*lip,1.-.054*lip);
       occ*=1.-.152*smileFold;
       // 让额骨、颧弓和外耳保留漫反射的体积。
       float topLight=smoothstep(-.51,.641,inverseTransformDirection(normalize(vNormal),viewMatrix).y);
       diffuseColor.rgb*=.714+.394*topLight;

     }else if(hair){
       float alpha=diffuseColor.a;
       float threshold=kind<2.5||kind>7.5?.234:kind<3.5?.245:.71;
       if(alpha<threshold)discard;
       diffuseColor.a=1.;
       if(kind>9.5){
         diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.111,.056,.032),.315);
       }else if(kind>8.5){
         float t=smoothstep(.184,.97,occ);
         float core=cos(2196.*(facePos.x+.517*facePos.y+.412*facePos.z));
         vec3 pigment=mix(vec3(.102,.045,.021),vec3(.244,.143,.092),t*t);
         diffuseColor.rgb=mix(diffuseColor.rgb,pigment,.42+.327*t)*(.93+.091*core);
         occ=.946;
       }else if(kind>7.5){
         occ=.91;
         diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.079,.041,.022),.18);
       }else if(kind>2.5){
         float hairFade=smoothstep(.227,.914,alpha);
         diffuseColor.rgb=mix(vec3(.224,.125,.096),max(diffuseColor.rgb,vec3(.038,.019,.013)),hairFade);
       }
       diffuseColor.rgb*=dye.rgb;
       if(kind<2.5||kind>9.5){
         // 额发从分缝斜向眉弓，两侧沿耳后垂下。导数控制发束细到一个像素以下时的对比度。
         float flow=facePos.x+.171*facePos.y+.381*q.z;
         float top=smoothstep(.046,.115,q.y);
         float angle=atan(facePos.x,q.z+.014);
         flow=mix(flow,angle*.103,.357+.467*top);
         flow+=.003*abs(q.z)*sin(facePos.y*83.)+.00166*sin(38.*q.y+13.*q.z);
         float thin=1.-smoothstep(.0004,.00182,fwidth(flow));
         float medium=1.-smoothstep(.0011,.0049,fwidth(flow));
         float broad=cos(508.*flow+1.93*sin(214.*flow));
         float lock=sin(1466.*flow+.726*broad)+.527*sin(2461.*flow+.815*broad);
         float fibre=sin(3811.*flow+1.417*lock)+.437*sin(5912.*flow);
         diffuseColor.rgb*=.92+.083*broad*medium+.136*lock*medium+.144*fibre*thin;
       }
     }else if(fleece){
       diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.32,.184,.104),.171);
     }else{
       diffuseColor.rgb*=.816;
     }
     diffuseColor.rgb*=occ;
   `).replace('#include <roughnessmap_fragment>',`
     #include <roughnessmap_fragment>
     roughnessFactor=eyes?.245:hair?.647:(.543-.089*forehead+.147*smoothstep(.043,.064,q.x)+.198*(.5-poreTex.b));
 ` ).replace('#include <normal_fragment_maps>',`
   #include <normal_fragment_maps>
   if(skin){
     // 保留真皮的低频方向。毛孔的高频法线作用于表面高光和较窄的光照瓣。
     vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition);
     vec2 s=dFdx(surfaceUV),t=dFdy(surfaceUV);
     vec3 tangent=a*t.y-b*s.y;
     tangent-=normal*dot(normal,tangent);
     float handedness=sign(s.x*t.y-s.y*t.x);
     tangent*=handedness*inversesqrt(max(1.e-30,dot(tangent,tangent)));
     vec3 across=cross(normal,tangent);
     vec2 slopes=(poreTex.rg-.5)*(.794+.113*forehead)*microWeight;
     normal=normalize(normal+tangent*slopes.x+across*slopes.y);
   }
   `).replace('#include <opaque_fragment>',`
     vec3 N=inverseTransformDirection(normal,viewMatrix);
     vec3 V=normalize(cameraPosition-cheekWorld);
     float rim=pow(1.-clamp(dot(N,V),0.,1.),2.5);
     float room=1.-smoothstep(2.7,3.85,distance(cheekWorld.xz,vec2(8.,12.37)));
     vec3 skyLight=${bounce?'streetIrradiance(cheekWorld+.134*N)':'vec3(.93,0.,0.)'};
     float rail=step(1.5,dye.w)*(1.-step(3.5,dye.w));
     float windowHot=.496*skyLight.y,spec=0.;
     windowHot+=rail*(.378+.453*max(0.,N.y));

     vec3 wide=N;

     if(skin){
       vec3 baseNormal=dot(transport.xyz,transport.xyz)>.003?normalize(transport.xyz):N;
       wide=normalize(mix(N,baseNormal,.656));
       float dry=.13+.592*smoothstep(.046,.073,q.x);
       outgoingLight-=dry*(reflectedLight.directSpecular+reflectedLight.indirectSpecular);
       outgoingLight*=.875;
     }
     outgoingLight*=vec3(.926,.968,1.016)*(.34+.68*skyLight.x);
     vec3 lampColor=vec3(1.,.534,.236);
     float earGlow=0.;
     float lobe=0.;
     float terminator=0.;
     for(int j=0;j<4;j++){
       vec3 l=faceLamp[j].xyz-cheekWorld,w=faceWindow[j].xyz-cheekWorld;
       float power=faceLamp[j].w/(.94+dot(l,l)),shine=faceWindow[j].w/(1.+dot(w,w));
       vec3 lamp=normalize(l),windowAim=normalize(w);
       float a=dot(wide,lamp),b=dot(wide,windowAim);
       windowHot+=power*max(0.,a*.773+.227)+shine*max(0.,b*.773+.227);
       vec3 H=normalize(lamp+V);
       float shineEye=max(0.,dot(N,H));
       spec+=power*pow(shineEye,eyes?240.:38.);
       if(skin){
         lobe+=power*pow(shineEye,54.)+shine*pow(max(0.,dot(N,normalize(windowAim+V))),29.);
         earGlow+=power*max(0.,-a)+shine*max(0.,-b);
         terminator+=power*max(0.,1.-3.48*a*a)+shine*max(0.,1.-3.48*b*b);
       }
     }
     windowHot+=.319*exp(-.31*abs(length(cheekWorld.xz)-3.85));
     vec3 hot=normalize(vec3(6.994,2.161,13.061)-cheekWorld);
     float warmDir=dot(wide,hot);
     float localKey=.121+.937*hearth;
     windowHot+=room*localKey*(.216+max(0.,.876*warmDir+.124));
     windowHot=windowHot/(1.+.447*windowHot);
     vec3 warmth=lampColor*(windowHot*(diffuseColor.rgb*.918+rim*.063*occ)+spec*(eyes?1.79:.027));
     outgoingLight+=warmth;
     if(skin){
       float thickness=transport.w;
       // 深层红光越过明暗交界的范围较大。薄处额外计算来自背后的透射。
       float warmSky=dot(wide,normalize(vec3(.161,.469,.773)));
       terminator+=.137*max(0.,1.-3.*warmSky*warmSky);
       terminator+=room*localKey*max(0.,1.-3.96*warmDir*warmDir);
       earGlow+=.173*max(0.,-warmSky)+room*localKey*max(0.,-warmDir);
       float transmissionP=1.-exp(-1.77*earGlow);
       float red=1.-exp(-1.52*terminator);
       vec3 scatterColor=vec3(.172,.032,.009)*transmissionP*thickness;
       scatterColor+=vec3(.054,.017,.007)*red*(.513+.471*thickness);
       outgoingLight+=diffuseColor.rgb*lightScatter*vec3(1.5,.86,.45)+scatterColor*(.338+.662*occ);
       vec3 H=normalize(hot+V);
       lobe+=room*localKey*pow(max(0.,dot(N,H)),51.);
       outgoingLight+=vec3(.084,.064,.047)*min(1.6,lobe)*(.81+.55*forehead)*occ;
       outgoingLight*=vec3(1.-.162*throat,1.-.177*throat,1.-.123*throat);
       outgoingLight+=rim*.012*occ*vec3(.57,.731,.953);
     }
     if(fleece){
       outgoingLight=mix(outgoingLight,vec3(.309,.186,.134),.22);
       outgoingLight+=rim*vec3(.087,.05,.02)*(.276+.672*windowHot);
     }
     if(kind>5.5&&kind<7.5)outgoingLight*=.326;
     if(hair){
        vec3 strand=normalize(cross(vec3(.047,1.,.167),N));
        float sheen=pow(1.-abs(dot(strand,V)),9.);
        outgoingLight+=rim*vec3(.024,.033,.059)+.008*sheen*vec3(1.,.796,.537);
        float temple=smoothstep(.042,.064,q.x)*(1.-smoothstep(.023,.063,q.y));
        float intensity=max(max(outgoingLight.r,outgoingLight.g),outgoingLight.b);
        outgoingLight/=1.+max(0.,intensity-.264)*(.557+.691*temple);
        outgoingLight*=1.-temple*(.19+.247*mod(floor(min(dye.w,4.)+.5),2.));
     }
     if(eyes){
        
        vec3 light=normalize(V+vec3(.126,.184,.017));
        outgoingLight+=pow(max(0.,dot(N,light)),267.)*vec3(.572,.502,.451);
        // 冬夜的窗灯在角膜留下细小的暖反光。像素足迹控制积分面积，远景逐渐淡出。
        vec2 spot=(vMapUv-vec2(.5943,.3519))*vec2(1.,.772);
        float flux=1.3e-5,area=flux+.37*dot(fwidth(spot),fwidth(spot));
        float flare=flux/area*exp(-dot(spot,spot)/area);
        outgoingLight+=flare*vec3(.931,.741,.546)*(.483+.517*room)*smoothstep(.16,.83,dot(N,V));
     }
     outgoingLight*=mix(1.,.283+.717*hearth,room);
     #include <opaque_fragment>
   `);
 };
 return mat;
}
function initFaces(){
 skinPores=actorImage(skinRelief);
 skinPores.colorSpace=T.NoColorSpace;
 skinPores.wrapS=skinPores.wrapT=T.RepeatWrapping;
 for(let [p,f] of actorHeads.entries()){
   let attr=T.BufferAttribute;
   const pos=actorData(f.p,Int16Array),ns=actorData(f.n,Int8Array),uv=actorData(f.u,Uint16Array),occ=actorData(f.a),ty=actorData(f.k);
   const n=occ.length,reg=new Uint8Array(2*n);
   for(let k=0;k<n;k++){reg[2*k]=occ[k];reg[2*k+1]=ty[k];}
   function delta(pair){
     let ix=actorData(pair[0],Uint16Array),dv=actorData(pair[1],Int8Array),arr=new Int8Array(n*3);
     for(let j=0;j<ix.length;j++)for(let m=0;m<3;m++)arr[3*ix[j]+m]=dv[j*3+m];
     return new attr(arr,3);
   }
   const attributes={position:new attr(Float32Array.from(pos,k=>k/125000),3),normal:new attr(ns,3,true),uv:new attr(uv,2,true),
     region:new attr(reg,2),diffusion:new attr(actorData(f.scatter,Int8Array),4,true),closeLid:delta(f.b),smile:delta(f.j)};
   const mat=personFaceMaterial(f.t);
   let maxDraw=people.filter(a=>a.g.userData.profile===p).length||1;
   const levels=[];
   for(let level=0;level<f.i.length;level++){
     let geo=new T.BufferGeometry();
     for(let key in attributes)geo.setAttribute(key,attributes[key]);
     geo.setIndex(new attr(actorData(f.i[level],Uint16Array),1));
     for(let key of ['expression','characterTone'])geo.setAttribute(key,new T.InstancedBufferAttribute(new Float32Array(maxDraw*4),4));
     geo.setAttribute("nape",new T.InstancedBufferAttribute(new Float32Array(maxDraw*3),3));
     let batch=new T.InstancedMesh(geo,mat,maxDraw);
     batch.frustumCulled=false;batch.visible=false;
     scene.add(batch);levels.push(batch);
   }
   facePasses.push(levels);
 }
 actorHeads.length=0;
}
function performPortraits(t){
 portraitClock.value=t;
 if(!facePasses.length)initFaces();
 for(let levels of facePasses)for(let m of levels)m.count=0;
 for(let {g,head,i} of people){
   const u=g.userData;
   if(!u.near)continue;
   const p=u.profile,ppm=u.ppm;
   const level=ppm>=337?0:ppm>=112?1:ppm>34?2:3;
   const m=facePasses[p][level];
   const q=m.count++,attr=m.geometry.attributes;
   m.setMatrixAt(q,head.matrixWorld);
   const neck=V(0,.512,0).sub(head.position).applyQuaternion(head.quaternion.clone().invert()).divide(head.scale);
   attr.nape.setXYZ(q,neck.x,neck.y,neck.z);
   const b=3.85+.777*S(i*5.73);
   const cycle=(t+.628*i+.067*S(t*.67+i))%b;
   let blink=.075+.027*S(.843*t+i)+.891*smooth(1-abs(cycle-1.795)/.108);
   if(i%4===2)blink+=.887*smooth(1-abs(cycle-2.054)/.094);
   const smile=clamp((p===5?.284:.22)+.145*S(.97*t+1.31*i)+(p===5?.391:.47)*smooth(1-abs((t+i*4.53)%8.67-1.38)/1.19));
   const scan=Math.tanh(S(2.33*t+i*12.67)*3.)*.0021;
   if(p===6||p===7)blink+=(1.-blink)*(p===6?.179:.072);
   if(p===3||p===9)blink+=(1.-blink)*(.133+.046*smile);
   if(p===5)blink+=(1.-blink)*(.041+.088*smile);
   let gaze=scan+(p===6?.00149*S(t+.691):0),down=.0016*S(1.6*t+i);
   let style=+u.hatOn+(i>=23?2:0);
   if(i===22&&u.glance>0){
     const rim=V(.006,.109,.026).applyMatrix4(u.cup.matrixWorld).applyMatrix4(head.matrixWorld.clone().invert());
     const target=rim.sub(V(0,.001,.066));
     const focus=u.glance*(1.-smooth((target.length()-.14)/.43)*.64);
     target.normalize();
     gaze=mix(gaze,-.0113*Math.tanh(target.x*4.16),u.glance);
     down=mix(down,-.0132*Math.tanh(target.y*2.54),u.glance);
     blink+=(1.-blink)*(.115+.09*focus)*u.glance;
     style=4+focus;
   }
   attr.expression.setXYZW(q,blink,smile,gaze,down);
   attr.characterTone.setXYZW(q,1.087+.153*S(5.48*i),.915+.078*C(i*11.96),.87+.056*C(i*5.86),style);
 }
 for(let levels of facePasses)for(let m of levels){
   m.visible=m.count>0;
   if(m.visible){
     m.instanceMatrix.needsUpdate=true;
     m.geometry.attributes.nape.needsUpdate=m.geometry.attributes.expression.needsUpdate=m.geometry.attributes.characterTone.needsUpdate=true;
   }
 }
}
