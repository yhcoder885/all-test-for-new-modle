// 四个不同的雪人。压印、拾来的树枝和小石头用同一个不规则轮廓寻址，不绑在理想球面上。
const snowFriends=[];
let bowHat;
{
 const oldSeed=seed;seed=4149386;
 const sites=[[-4,4,.487,1], [11,6,-.766,.764],[-9.28,-5.2,-.641,.927],[-3,24,.886,.817]];
 for(let id=0;id<sites.length;id++){
  let [x,z,yaw,k]=sites[id];
  block(x,z,.507*k,.505*k);
  const g=group(world,x,0,z),w=new Workshop();
  g.rotation.y=yaw;g.scale.setScalar(k);
  const dye=[0x9e1226,0x1f665a,0xa17634,0x2e4565][id];
  const stripe=[0xd09f69,0xc18241,0x632632,0x963629][id];
  const coal=[0x2b2624,0x242626,0x3a373b,0x302f33,0x362e2d];
  const hY=1.312+.031*S(1.64*id),f=1.5+id*2.25;
  const bodyLevel=.476;
  const offsets=head=>head?[.028*C(f),-.016+.017*S(f)]:[0,0];
  const relief=(a,y,b)=>{
    const u=b?hY:bodyLevel,H=b?.414:.612,sy=clamp((y-u)/H,-1,1);
    let radial=Math.pow(max(0,1-sy*sy),b?.489:.431)*(b?.415:.55);
    if(!b)radial*=1-.152*sy;
    const amp=.043*S(3*a+3.466*y+f)+.028*C(5*a-5*y-f)+.018*S(8*a+9.42*y)+.01*S(16*a-18*y+f);
    const clump=.006*S(15*a+9*y)*S(26*y+3.51)+.0046*C(19*a-17*y)*S(37*y+f)+.0034*S(32*a-51*y);
    if(b){
     // 眼窝和鼻根被石块与胡萝卜压实，近距离保留少量嵌入边。
     const d=Math.atan2(S(a),C(a));
     const pits=Math.exp(-((abs(d)-.354)**2*53+(y-hY-.066)**2*487));
     const hole=Math.exp(-(d*d*26+(y-hY+.013)**2*279));
     radial-=.026*pits+.019*hole;
    }
    return radial*(1+amp)+clump*(1-sy*sy)
  };
  function face(a,h,boost=0,head=h>1.036){
   const r=relief(a,h,head)+boost,[off,front]=offsets(head);
   return [off+r*S(a),h,front+r*C(a)];
  }
  function sculpt(head){
   const hh=head?.414:.612,Y=head?hY:bodyLevel;
   w.coat(head?0xe1ebf4:0xd4dfeb,14).surface(76,43,(u,v)=>{
     let h=Y-hh*C(pi*v),a=tau*u,loc=face(a,h,0,head);
     let stack=head?.31+.69*smooth((h-.959)/.228):1.-.527*smooth((h-.775)/.247);
     const tophat=head?(1.-.538*smooth((h-hY-.19)/.126)):1;
     let rub=.952+.052*C(a*8.72+37.1*h)+.036*S(14*a+23*h);
     return [...loc,rub*stack*tophat];
   },false,true,null,[26,16]);
  }
  sculpt(false);sculpt(true);
  // 底下一圈拍实的雪与外侧的散落积屑，留出从硬地滚过来的脏雪带。
  w.coat(0xd5e0ed,14).surface(60,9,(u,v)=>{
    const a=u*tau,VV=v*pi*.5,span=.315+.075*S(3*a)+.048*C(7*a+f)+.027*S(17*a);
    const r=.347+span*C(VV);
    return [r*S(a),-.026+(.219+.067*S(6*a)+.03*C(13*a))*S(VV),r*C(a),.762+.198*C(2*VV)];
  },false,true,null,[18,5]);
  const pebble=(x,y,z,a,b,c,hue,kind=8,scale=0,spin=0)=>{
   let phase=x*61+z*71+y*31;
   w.coat(hue,kind,scale).surface(scale?9:14,scale?6:9,(u,v)=>{
    const th=u*tau,lat=(v-.5)*pi;
    const l=1+.121*S(th*2+phase)+.11*C(4*th+lat*3.7)+.069*S(th*5-5*lat);
    const p=a*S(th)*C(lat)*l,q=b*S(lat),r=c*C(th)*C(lat)*l;
    return [x+p*C(spin)-q*S(spin),y+q*C(spin)+p*S(spin),z+r,.675+.32*S(pi*v)];
   },false,true,null,[7,5]);
  };
  for(let s of [-1,1]){
   const a=s*.357,h=hY+.071+s*.004;
   const [x,y,z]=face(a,h,.008,true);
   pebble(x,y,z,.043,.047,.038,coal[s+2],8,0,a-.32);
   w.coat(0xc6d7e5,3,2).button(x,y+.041,z+.011,.024,.008,.015,8,0,s*.45,-.37*s);
  }
  for(let i=-3;i<=3;i++){
   let t=i*.135+.009*C(i*5.64+id),h=hY-.146+i*i*.0047+.0036*S(i*17);
   const width=.016+.005*S(i*4+f);
   pebble(...face(t,h,.007,true),width,.013,.016,coal[i+3&3],8,0,i*.17-.26);
  }
  for(let i=0;i<3;i++){
   let h=.781-i*.196+.018*S(i*2+f),a=.038*S(i*4+f);
   pebble(...face(a,h,.004,false),.047,.055,.046,coal[i],8,0,.641*C(i));
  }
  // 树叶、针叶和袖口抹下的泥粒。沿滚动轨迹稀疏分布，叶片一端仍埋在雪里。
  for(let i=0;i<69;i++){
   let h=.176+rand()*.731,a=(i%2?-1:1)*(.486+1.713*h+.21*rand()+f*.32);
   if(i>55){h=1.16+.36*rand();a=(i%2?-1:1)*(.797+rand()*2.31)}
   let [x,y,z]=face(a,h,.004);
   if(i%7===0){
    w.coat(i%3?0x654e35:0x876331,4,2).surface(5,3,(u,v)=>{
     const t=(u-.5)*.049;
     let bend=.005*S(v*pi)-.005+.0055*S(u*pi);
     const rise=.014*(2*v-1)*S(pi*u)-.017*t;
     return [x+t*C(a)+bend*S(a),y+rise+.009*C(pi*u),z-t*S(a)+bend*C(a),.796+.198*S(pi*v)];
    });
   }else if(i%3===0){
    w.coat(0x524333,16,2).line([[x-.025*C(a)-.009*S(a),h-.013,z+.025*S(a)-.009*C(a)],[x,h,z],[x+.007*C(a),h+.03,z-.008*S(a)]],.0017,4,4);
   }else{
    const r=.002+.007*rand();
    w.coat(i%4?0x5d5247:0x9e9078,8,2).button(x,h,z,r,r*.64,r,6);
   }
  }
  const [nx,ny,nz]=face(0,hY-.009,.0,true);
  // 胡萝卜断茬，纵向扭曲的筋和被冻硬的细根。
  const nose=(u,v)=>{
   let a=tau*u,r=(.0657-.014*id*.128)*(1.-.89*v**1.37)*(.96+.041*C(a*5+v)+.019*S(a*7+v*18));
   if(v>.96)r*=max(0,(1-v)*25);
   const s=.31*v;
   let y=ny+r*C(a)+.011*S(pi*v)-.046*v+.008*C(v*7.2);
   return [nx+r*S(a)+.029*v+.004*S(v*pi*2),y,nz-.032+s,.63+.369*smooth(v*6),u,s];
  };
  w.coat(0xdf5c18,17).surface(22,29,nose,true,true,null,[12,10]);
  for(let j=0;j<4;j++){
   const v=.314+.193*j,p=nose(.462+.023*C(j),v);
   w.coat(0xe99c52,4,2).line([p.slice(0,3),[p[0]+.002,p[1]-.006,p[2]+.006],[p[0]+.006,p[1]-.011,p[2]+.008]],.001,4,4);
  }
  // 围巾的两道叠绕。针织纹依曲面的弧长展开。下摆和流苏随雪人的弧面垂落。
  const baseY=hY-.282;
  for(let m=0;m<2;m++){
   w.coat(dye,15).surface(54,17,(u,v)=>{
    const a=tau*u,b=tau*v;
    let h=baseY+.035*m+.024*S(a+.7+id*1.73)-.079+.056*S(b)+.012*C(a*3+.91*m);
    const r=.379-.319*(h-1)+.048*C(b)+.016*S(4*a+.8*m)+.006*C(8*a-3*b);
    return [r*S(a),h,r*C(a),.707+.279*max(0,C(b)),u*2.55,.342*v]
   },false,true,null,[23,9]);
  }
  let knot=.662+.089*S(id*3.1);
  pebble(...face(knot,baseY-.048,.107,false),.106,.107,.102,dye,15,0,.23);
  for(let j=0;j<2;j++){
   const length=j?.422:.573;
   const drop=(u,v,depth=.0)=>{
    const a=pi*2*u;
    const rH=baseY-.023-length*v+.011*S(a)*v;
    const k=knot+(j?-.293:.211)*smooth(v*3.8)+.126*S(v*4.2+j);
    const off=.069*S(a);
    let q=k+off*2.12;
    const d=.03+.031*j+.018*C(a)+.014*C(14*v+3*a)+.108*(1.-smooth((v+.037)*3.43))+.024*smooth((v-.83)*5.86);
    let p=face(q,rH,d+depth,false);
    return [...p,.79+.21*C(a),.332*u,.55*v];
   };
   w.coat(dye,15).surface(17,26,(u,v)=>drop(u,v),true,true,null,[9,11]);
   for(let h of [.772,.875]){
    w.coat(stripe,15,1).surface(17,2,(u,v)=>drop(u,h+.042*v,.003*C(u*tau)),true,true);
   }
   for(let n=0;n<12;n++){
    const u=Math.asin((n-5.5)/5.96)/tau;
    const [x,y,z]=drop(u,1);
    const ll=.037+.041*rand();
    w.coat(dye,15,1).line([[x,y+.004,z],[x+.006,y-.015,z+.006],[x+.012*S(n*3),y-ll*.63,z+.008],[x+.006*C(n),y-ll,z+.009*S(.71*n)]],.0039,6,5);
   }
  }
  // 插入点和自然脱皮的桦木，保留断面和反向生长的小枝。
  function bough(w,points,r,end,color=0x624330,minor=1){
    const spline=new T.CatmullRomCurve3(points.map(p=>V(...p))),n=points.length*3;
    let frames=spline.computeFrenetFrames(n,false),path=spline.getSpacedPoints(n);
    const len=spline.getLength();
    w.coat(color,16,minor).surface(9,n,(u,v,i,j)=>{
     const t=tau*u,rad=mix(r,end,v)*(1+.117*C(1.62*t+v*6)+.049*S(3*t-11*v));
     const p=path[j].clone().addScaledVector(frames.normals[j],rad*C(t)).addScaledVector(frames.binormals[j],rad*S(t));
     return [p.x,p.y,p.z,1,len*v*1.54,u*.33]
    },false,true,null,[6,Math.ceil(n*.43)]);
    w.coat(0xaa8256,6,minor).button(...points.at(-1),end*.949,end*.617,end*.874,8);
  }
  for(let s of [-1,1]){
   const pt=face(1.372*s,.783);
   w.coat(0xa8b4bf,14).button(...pt,.047,.061,.063,14);
   if(s>0&&id===0)continue;
   const endY=1.239+.274*C((id+.7*s)*2.473);
   let pts=[[.328,.751,.065],[.624,.838,.116],[.785,.961,.058],[.867,1.038,.044],[1.063,endY,.014]].map(p=>[p[0]*s,p[1],p[2]]);
   bough(w,pts,.033,.014,0x543421,0);
   bough(w,[pts[2],[.771*s,1.116,.042],[.705*s,1.214,.027]],.017,.008);
   bough(w,[pts[3],[1.019*s,1.088,.076],[1.114*s,1.07,.115]],.014,.006);
   bough(w,[pts[3],[.981*s,1.018,-.085],[1.07*s,1.124,-.129]],.012,.005);
   if(endY>1.1)bough(w,[pts[4],[1.149*s,endY+.067,.042],[1.17*s,endY+.097,.014]],.008,.002);
  }
  w.finish(g,'滚雪 · '+id,craftMaterial,.0096);
  const hat=group(g,0,hY+.313,0);hat.rotation.z=-.114+.187*S(3.91*id);
  const top=new Workshop(),felt=[0x2d262c,0x415d4f,0x432f30,0x323244][id];
  if(id===0||id===2){
   const spread=id===0?1:.89;
   const height=id===0?.332:.255;
   top.coat(felt,9).turn([[.261,.0],[.309,-.012],[.369,-.009],[.404,.008],[.416,.022],[.416,.032],[.406,.043],[.37,.025],[.328,.016],[.303,.017],[.303,.078],[.287,.21*spread],[.301,height-.036],[.298,height-.012],[.28,height],[.213,height+.009],[0,height+.011]],52);
   // 脱帽时会看进帽膛，要能看到缝线、内衬与汗带，帽面不应从里面透光。
   top.coat(0x1d1719,9).turn([[0,height-.028],[.237,height-.027],[.252,height-.036],[.268,height-.062],[.268,.061],[.261,.031],[.261,0]],40);
   top.coat(0x462f25,9).turn([[.269,.083],[.254,.08],[.253,.067],[.253,.006],[.257,-.002],[.265,-.001],[.268,.013]],40);
   top.coat(0x362220,9).turn([[.261,.003],[.262,.024],[.317,.023],[.37,.036],[.406,.046],[.406,.024],[.369,.011],[.305,.003],[.271,-.003],[.261,.003]],48);
   top.coat(dye,15).turn([[.299,.047],[.313,.041],[.318,.072],[.312,.115],[.308,.128],[.292,.125]],48);
   top.coat(stripe,1,1).ring(0,.128,0,.306,.003,pi*.5,0,0,38);
   top.coat(0x94744e,7,1).ring(0,.028,0,.416,.0046,pi*.5);
   windPile(top,-.019,height+.01,-.017,.257,.255,.062,.1,0,38,0,.43);
   for(let j=0;j<5;j++){
    let a=.973*j+f,r=.358;
    windPile(top,r*S(a),.023,r*C(a),.08,.034,.016+.024*rand(),a,0,16,1,.49);
   }
   top.coat(0xc8995b,1).ring(-.177,.093,.265,.035,.005,.087,-.626,.11,22);
   for(let j=0;j<3;j++)top.coat(0xa22429).button(-.187+.014*j,.096+.012*S(j*4),.268+.012*j,.014,.016,.014,9);
  }else{
   const h=.309+.044*C(id);
   top.coat(felt,15).turn([[.294,-.031],[.331,-.016],[.353,.002],[.362,.057],[.348,.095],[.342,.107],[.309,.118],[.302,.154],[.25,.214],[.189,.263],[.104,h],[0,h+.011]],42);
   for(let a of [.023,.057,.093])top.coat(stripe,15,1).ring(0,a,0,.349,.011,pi*.5,0,0,32);
   top.coat(stripe,15).button(0,h+.063,0,.097,.086,.087,14);
   windPile(top,-.009,h+.142,.006,.068,.055,.028,.1,0,17,1);
  }
  const hm=top.finish(hat,'旧礼帽 · '+id,craftMaterial,.0087);
  if(id===0){
    bowHat=hat;
    const arms=[];
    for(let side=0;side<2;side++){
     const bone=new Workshop(),h=side?.641:.529;
     bough(bone,[[0,-.012,0],[.016,h*.318,-.011],[-.014,h*.644,.007],[0,h,0]],side?.023:.034,side?.012:.021,0x61402b,0);
     if(side){
      bough(bone,[[.004,h*.66,.003],[.024,h-.092,.041],[.066,h-.03,.035]],.012,.005);
      bough(bone,[[.003,h-.127,.007],[-.016,h-.079,-.016],[-.026,h-.031,-.045]],.013,.006);
     }else bough(bone,[[.009,.224,0],[.05,.306,.027],[.078,.369,.069]],.015,.009);
     let obj=bone.finish(g,'挥手枝 · '+side,craftMaterial,.01);
     obj.userData.movingProp=true;
     arms.push(obj);
    }
    hm.userData.movingProp=true;hat.userData.movingProp=true;
    snowFriends.push({hat,g,x,z,yaw,y:hat.position.y,arms});
  }else snowFriends.push({hat,g,x,z,yaw});
 }
 seed=oldSeed;
}
function waveToVisitor(age){
 const {hat,y,arms}=snowFriends[0];
 const reach=smooth((age-.02)/.493)*(1-smooth((age-1.879)/.516));
 const tip=smooth((age-.521)/.412)*(1-smooth((age-1.416)/.446));
 const swing=S((age-.633)*7.43)*tip;
 hat.rotation.z=-.114+.337*tip+.049*swing;
 hat.position.set(-.052*tip,y+.171*tip+.011*swing,0);
 const p=V(.366,-.002,.132).applyQuaternion(hat.quaternion).add(hat.position);
 // 末节对齐帽檐，关节解用两根定长树枝。离手后先归拢，再自然垂下。
 const base=V(.369,.782,.132);
 const end=V(1.081,1.163,.132).lerp(p,reach);end.x+=.182*S(pi*reach);
 const q=end.clone().sub(base);let dist=q.length();q.normalize();
 const a=.529,b=.641,f=(a*a-b*b+dist*dist)/(2*dist),offset=Math.sqrt(max(0,a*a-f*f));
 const pivot=base.clone().addScaledVector(q,f).add(V(q.y,-q.x,0).multiplyScalar(offset));
 for(let j=0;j<2;j++){
   const o=j?pivot:base,d=j?end:pivot;
   arms[j].position.copy(o);
   arms[j].rotation.z=-Math.atan2(d.x-o.x,d.y-o.y);
 }
}
waveToVisitor(-1);
