const roomFurnishings=new T.ShaderMaterial({
 side:T.DoubleSide,uniforms:denUniform,vertexShader:hearthMaterial.vertexShader,
 fragmentShader:noiseGL+`/* @FAR@ */`
});
class RoomKit extends HomeKit{
 get simplification(){return .137}
 finish(g,name){
  let part=super.finish(g,name,roomFurnishings);part.userData.farRoom=true;return part
 }
 wood(t,...args){return homePlank(this.coat(t,Hm.oak),...args);}
}
const denPalette={wall:0x53413a,panel:0x755035,paint:0x2b3631,trim:0x926042,sill:0x573524,black:0x281e1c};
{
 const w=new RoomKit();
 // 承托面与顶棚是封闭的整个房间。木地板沿纵向错开断缝，厚地毯压在桌脚和座椅下。
 w.coat(0x815437,Hm.board).board(0,-289,66,1408,18,1178,1.3);
 for(let i=0;i<26;i++){
  let z=-487+((i*161)%323);
  while(z<634){w.coat(0x443226,Hm.iron).board((i-12.5)*53.2,-279.872,z,53.14,.21,1.17,.052);z+=328.1}
 }
 w.coat(0x481f25,Hm.runner).surface(20,28,(u,v)=>{
  let t=.756+.72*rand();
  return [(u-.5)*776,-278.812+Math.sin(pi*v)*.31*t,46+(v-.5)*851,.9+.081*t];
 },true);
 w.coat(0xb49b7a,Hm.plaster).board(0,571,52,1414,34,1221,1.2);
 for(let z of [-371,-146,79,304,529])w.wood(0x4d3025,0,536,z,1361,38,31,3.5);
 w.finish(furnishings,'起居室 · 木地板、手织地毯与梁架');
 const walls=[[-678,66.5,pi/2,1129],[0,631,pi,1356],[678,66.5,-pi/2,1129],[0,-498,0,1356]];
 for(let [id,[x,z,a,width]] of walls.entries()){
  const face=group(furnishings,x,0,z),w=new RoomKit();face.rotation.y=a;
  if(id===3){
   // 右侧深窗从 x=84 到 546，y=-97 到 327，为真实洞口。
   for(let [x,y,wid,h] of [[-297,137,762,834],[612,137,132,834],[315,-188.5,462,183],[315,440.5,462,227]]){
    w.coat(0x5a3a2d,Hm.plaster).board(x,y,-14,wid+.27,h+.38,28,1.);
   }
  }else if(id===0){
    // 阁楼高窗在书架上方。四面压边、中心梃和木窗格会被球壁同时映出。
    const x0=-218,y0=341;
    for(let [x,y,xx,yy] of [[-518,137,94,835],[298,137,536,835],[-218,-9,496,542],[-218,487,496,134]])
      w.coat(0x503432,Hm.plaster).board(x,y,-14,xx+1.4,yy+1.2,28,1.);
    w.coat(0xa5c8de,Hm.skylight).board(x0,y0,-72,663,286,14,2.);
    for(let side of [-1,1]){
     w.wood(0x503124,x0,y0+side*75,-6,501,14,64,1.84);
     w.wood(0x71432b,x0+side*245,y0,-4,16,157,68,1.61);
     w.wood(0x70442d,x0,y0+side*86,13,521,19,28,1.95);
     w.wood(0x65422c,x0+side*253,y0,10,18,164,31,1.79);
    }
    for(let j=-3;j<=3;j++)w.wood(0x482f22,x0+j*60,y0,-7,j%2?6.4:12,145,29,1.63);
    w.wood(0x543423,x0,y0+4,-2,488,7.2,26,1.48);
    w.wood(0x865430,x0,y0-88,25,544,14,68,2.431);
    // 靠墙内侧摆放几件旅行时带回的器物。
    for(let [x,r,h] of [[-417,19,61],[-393,13,47],[-66,25,71]]){
     w.coat(0x304142,Hm.china).turn([[0,0],[r*.67,0],[r*.71,3],[r,.31*h],[r*.91,.593*h],[r*.468,.782*h],[r*.403,.934*h],[r*.476,.978*h],[r*.489,h],[r*.314,h],[r*.291,h*.883],[0,h*.761]],21,x,y0-80,29);
    }
  }else w.coat([0x503432,0x405245,0x616451][id],Hm.plaster).board(0,137,-14,width+2,835,28,1.);
  // 高踢脚板、凹板护墙、压条和阴角线。
  const cover=denPalette.panel,grip=denPalette.trim;
  for(let [y,h,d,tint] of [[-190,179,6,0x674330],[-259,44,11,cover],[-235,6,14,grip],[-224,12,9,cover],[-117,27,12,cover],[-110,9,15,grip],[-102,7,19,cover],[472,96,8,cover],[428,12,14,grip],[504,23,31,grip],[512,17,47,cover],[535,25,58,cover],[541,23,83,grip]]){
    w.wood(tint,0,y,d*.5,width+1.1,h,d,min(2.3,d*.23));
  }
  const n=Math.round(width/103),span=width/n;
  for(let i=0;i<n;i++){
   let t=span*(i+.5)-width*.5;
   w.wood(grip,t-span*.5,-177,9,11,109,7,.89);
   w.wood(cover,t,-177,7.6,span-22,82,6.8,2.94);
   for(let s of [-1,1]){
    w.wood(grip,t,-177+s*44,8,span-19,5.3,6,1.35);
   }
  }
  for(let s of [-1,1]){
    w.wood(0x593829,s*(width*.5-14),110,14,34,773,29,3);
    w.wood(0x865434,s*(width*.5-27),110,23,12,773,18,2.6);
  }
  w.finish(face,'起居室 · 榫接板墙 '+id);
 }
}
{
 // 冬夜窗外的雪坡、两层矮墙与错落松影，随远近相机在窗格后移动。
 const w=new RoomKit();
 w.coat(0x89abda,Hm.pane).board(381,98,-763,1190,1180,19,1.5);
 w.coat(0x7892b3,Hm.wool).board(286,-115,-639,812,16,293,1.1);
 w.coat(0x626971,Hm.stone).board(376,-111,-613,895,124,34,4);
 w.coat(0x9eafc7,Hm.pane).board(376,-48,-603,895,22,54,8.73);
 // 两列前后错开的矮冷杉。每根枝条由木轴、负雪下垂的侧梢和偏向天光的雪棱一起形成。
 // 窗棂、帘缝和球面倒影都采同一丛树。
 for(let i=0;i<25;i++){
  let x=3+i*31.37+rand()*24,z=-661-rand()*71,H=113+rand()*203,y=-96+rand()*28,seedA=rand()*26;
  const lean=-.016+.032*S(x);
  w.coat(0x2a2321,Hm.twig).line([[x,y-24,z],[x+lean*.39*H,y+H*.39,z],[x+lean*H,y+H,z]],2.143,6,6);
  const geo=new T.BufferGeometry(),pos=[],cover=[],ind=[];
  const rng=index=>{let s=S(5.197*index+.129*seedA)*7117.5884;return s-Math.floor(s)};
  const pin=(X,Y,Z,depth,light)=>{
    const j=pos.length/3;
    pos.push(X,Y,Z);cover.push(depth,light);
    return j;
  };
  const tiers=10+Math.floor(H*.027),girth=(.168+.055*rng(71))*H;
  for(let k=0;k<tiers;k++){
   const p=(k+.031+.33*rng(k))/(tiers+.29);
   const baseY=y+H*(.113+.864*p),baseX=x+lean*(baseY-y);
   const spread=girth*Math.pow(1.-p,.819)*(.83+.237*rng(11+k));
   const n=3+Math.floor(2.484*rng(k+145));
   for(let j=0;j<n;j++){
     const id=(j+1)*79+k,az=seedA+2.411*k+tau*(j+.423*rng(id))/n;
     const span=spread*(.711+.446*rng(87+id));
     const s=S(az),c=C(az);
     const wet=.119+.832*rng(81+id);
     const pitch=.081+.177*wet-.427*p+.146*rng(734+id);
     const root=pin(baseX,baseY,z,.079,.116);
     let last=[];
     const tip=(u,side,h,fill,l)=>pin(baseX+span*(s*u+c*side),baseY+span*(h-u*pitch),z+span*(c*u-s*side),fill,l);
     for(let l=0;l<3;l++){
       let a=.219+l*.284,width=(.22+.126*rng(id+73*l))*(1.-.611*l/3);
       let h=-.174*S(a*2.91);
       let layer=[
        tip(a+.077,-width,h-.061,.146,.61),
        tip(a-.041,.0,h+.107,wet*1.209+.36,.992),
        tip(a+.051,width,h-.087,.11,.72),
        tip(a+.122,-.07,h-.237,.0,.262)
       ];
       for(let r=0;r<4;r++){
        const next=(r+1)%4;
        if(!l)ind.push(root,layer[r],layer[next]);
        else ind.push(last[r],layer[r],layer[next],last[r],layer[next],last[next]);
       }
       if(l){
        let out=tip(a+.265,-width*1.276,h-.267-.13*rng(id+k),.11,.386);
        let far=tip(a+.28,width*1.09,h-.24,.014,.39);
        ind.push(layer[0],layer[1],out,layer[3],layer[0],out,layer[2],far,layer[1],layer[2],layer[3],far);
       }
       last=layer;
     }
     const end=tip(1.051,.043*rng(id),.052,wet,.91);
     for(let r=0;r<4;r++)ind.push(last[r],end,last[(r+1)%4]);
   }
  }
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(cover,2));geo.setIndex(ind);geo.computeVertexNormals();
  w.coat(0x204349,36).insert(geo);
 }
 w.finish(furnishings,'庭院 · 夜色与积雪林缘');
 const rail=group(furnishings,315,-97,-498),frame=new RoomKit();
 let end=denPalette.sill;
 for(let d of [-1,1]){
  frame.wood(end,d*226.5,212,-13,13,447,53,1.64);
  frame.wood(0x835535,d*236.5,216,9,27,453,23,2.04);
  frame.wood(0x976846,d*242.6,221,22,9,456,12,1.98);
  frame.wood(0x52331f,d*207,218,-15,11,399,17,1.41);
 }
 frame.wood(end,0,1.41,-13,457,22.1,57,2.4);
 frame.wood(0x865031,0,3,17,521,18,88,3.4);
 frame.wood(0x5e3622,0,-11.8,15,487,19,68,2.5);
 frame.wood(0x865631,0,427,0,486,34,37.83,3.68);
 frame.wood(0x67422d,0,441,6,519,16,48,2.46);
 for(let i=-1;i<=1;i++){
  frame.wood(i===0?0x3a241b:0x513521,i*104,217,-17,i?7.62:18.17,411,16.7,1.79);
  if(!i)for(let s of [-1,1])frame.wood(0x855c39,s*11,217,-9,3.69,404,6.41,1.49);
 }
 for(let [y,h] of [[27,14],[123,6.34],[229,13.72],[333,6.34],[408,15]])frame.wood(0x46291d,0,y,y===229?-6:-14,421,h,16,1.741);
 frame.coat(0xad6c30,Hm.bronze).board(0,195,5,13,36,5,1.41);
 frame.coat(0xb07942,Hm.bronze).button(0,195,8.53,6.49,7,6.48,11);
 frame.line([[0,195,10],[0,199,25],[0,185,21],[0,168,19]],3.462,14,7);
 for(let s of [-1,1])frame.wood(0x503725,s*226,-8,39,18,52,35,3.52);
 frame.finish(rail,'四扇窗 · 深窗台、双榫中梃和铜把');
 // 窗上的薄霜靠近玻璃边框多，中心保持通透。
 const paneMaterial=new T.ShaderMaterial({
  transparent:true,side:T.DoubleSide,depthWrite:false,uniforms:{relief:denUniform.relief},
  vertexShader:`varying vec2 est;varying vec3 p;
   void main(){est=uv;vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:noiseGL+`uniform sampler2D relief;varying vec2 est;varying vec3 p;
   void main(){vec2 st=4.*est;
    float n=noise2(st*4.87)+.6*noise2(st*13.47);
    vec2 edge=.5-abs(fract(st)-.5);
    float m=min(edge.x,edge.y);
    float blurry=texture2D(relief,st*1.47).r;
    float frost=1.-smoothstep(.0,.19+.31*n,m+.11-.114*blurry);
    vec3 nc=normalize(p-cameraPosition);vec3 rr=reflect(nc,vec3(0.,0.,1.));
    float lamp=pow(max(.0,dot(rr,normalize(vec3(-402.,112.,388.)-p))),21.);
    gl_FragColor=vec4(vec3(.167,.263,.429)*(.74+.67*n)+lamp*vec3(.85,.494,.183),.072+.21*frost*n*n+.31*lamp);
   }`
 });
 mesh(rail,new T.PlaneGeometry(421,401),paneMaterial,0,218,-24);
 const curtains=new RoomKit();
 curtains.coat(0xa97a43,Hm.bronze).turn([[0,-329],[5.61,-326],[5.61,323],[0,329]],14,0,453,48,0,0,pi/2);
 for(let s of [-1,1]){
   curtains.coat(0xb78641,Hm.bronze).button(s*325,453,48,17,12,12,15);
   curtains.coat(0x165050,Hm.velvet).surface(62,36,(u,v)=>{
     const span=181.-97*S(v*pi*.967)+19*S(v*pi*2.06),x=288-span*u;
     let a=6.26*u+.055*S(5*v+u*3.);
     let wave=2*pi*a;
     let dz=15.62*S(wave)+4.93*C(2*wave+2.67*v)+2.57*C(7*v);
     let y=mix(446,-167,v)+4.94*S(wave+2.42)*v*v+6*S(pi*u)*C(v*4.9);
     let z=49.5+dz+27.81*S(pi*v)*S(pi*u*.75)+19.8*v;
     return [s*x,y,z,.718+.24*S(wave),u,v];
   },s===1);
   for(let i=0;i<8;i++)curtains.coat(0xbc8755,Hm.bronze).ring(s*(288-i*24.36),451,48,10.08,1.541,0,pi/2,.03,13,5);
   let cord=[[282,93,7],[296,90,47],[294,87,91],[277,75,113],[247,68,117],[223,69,120],[206,78,101],[208,88,67],[228,92,47],[267,94,21],[282,93,7]];
   for(let d of [0,4.23])curtains.coat(0xb47c37,Hm.sinew).line(cord.map(([x,y,z])=>[s*x,y+d,z]),2.39,45,6);
   curtains.coat(0xb6813c,Hm.bronze).button(s*282,93,7,9.53,9.53,11.32,14);
   curtains.coat(0xa36637,Hm.sinew).line([[s*263,72,115],[s*259,66,119],[s*261,44,116],[s*256,38,115]],2.76,12,7);
   curtains.coat(0xb68241,Hm.sinew).turn([[0,-37],[11,-36],[6,-12],[4,-6],[7,-3],[5,3],[0,4]],16,s*256,38,115);
 }
 curtains.finish(rail,'墨绿绒窗帘 · 帘环与绑绳');
}
