// 所有针脚和包边都在同一件皮具上生成一次，复用缝线、折角与金属扣的静态顶点。
function accessories(){
 const P=[],N=[],UV=[],I=[],RGB=[];
 function add(geo,col,id=0,p=V(),s=V(1,1,1),rotation=new T.Euler()){
   const color=new T.Color(col),base=P.length/3;
   const matrix=new T.Matrix4().compose(p,new T.Quaternion().setFromEuler(rotation),s);
   const normal=new T.Matrix3().getNormalMatrix(matrix);
   const {position:a,normal:b,color:c}=geo.attributes;
   for(let i=0;i<a.count;i++){
      const v=V().fromBufferAttribute(a,i).applyMatrix4(matrix),n=V().fromBufferAttribute(b,i).applyNormalMatrix(normal);
      P.push(v.x,v.y,v.z);N.push(n.x,n.y,n.z);UV.push(geo.userData.edge?geo.userData.edge[i]:id,0);
      RGB.push(color.r*(c?c.getX(i):1),color.g*(c?c.getY(i):1),color.b*(c?c.getZ(i):1));
   }
   if(geo.index)for(let k of geo.index.array)I.push(k+base);
   else for(let i=0;i<a.count;i++)I.push(i+base);
 }
 function ribbon(path,col,width,thick,guide,id=0,dy=19,dx=8,taper=()=>1,twist=()=>0){
   const spline=new T.CatmullRomCurve3(path.map(p=>V(...p)));
   const rows=Array.from({length:dy+1},(_,i)=>{
      const u=i/dy;
      const p=spline.getPointAt(u),d=spline.getTangentAt(u);
      const r=(typeof guide==='function'?guide(u,p,d):V(...guide));
      let a=r.clone().addScaledVector(d,-d.dot(r));
      if(a.length()<.00001)a.set(.002,-.00021,.0001);
      a.normalize().applyAxisAngle(d,twist(u));
      const b=a.clone().cross(d);
      return [p,a,b,u];
   });
   const edge=x=>Math.sign(x)*Math.pow(abs(x),.49);
   const geo=atelier(rows,dx,([p,a,b,u],q)=>{
      let v=p.clone().addScaledVector(a,edge(S(q))*width*taper(u)).addScaledVector(b,edge(C(q))*thick*taper(u));
      const k=.944+.056*C(2*q)-.09*S(9*u);
      return [v.x,v.y,v.z,k,k,k];
   });
   add(geo,col,id);
 }
 function build(){
   const geo=new T.BufferGeometry();
   for(let [name,data,n] of [['position',P,3],['normal',N,3],['uv',UV,2],['color',RGB,3]])geo.setAttribute(name,new T.Float32BufferAttribute(data,n));
   geo.setIndex(I);return geo;
 }
 return {add,ribbon,build};
}
const letterCase=[];let giftBraid;
function shoulderBag(torso,i){
 const fitted=+(i===18);
 if(!letterCase[fitted]){
  const {add,ribbon,build}=accessories();
  const leather=0x633219,edge=0xbb7941;
  const sq=x=>Math.sign(x)*Math.pow(abs(x),.37);
  const bag=atelier([[-.107,.001,.002],[-.106,.031,.092],[-.101,.048,.122],[-.092,.051,.129],[.022,.052,.127],[.077,.048,.124],[.104,.043,.123],[.107,.041,.121],[.106,.038,.119],[.092,.036,.117],[-.03,.028,.103],[-.041,.002,.005]],32,([y,b,w],a,k)=>{
    let q=.92+.05*C(a*7)-.47*smooth((k-7)/3);
    return [.218+sq(S(a))*b+.004*C(5*a+y*13),y-.006*C(2*a),-.045+sq(C(a))*w,q,q,q];
  });
  add(bag,leather,11);
  const binding=[[-.163,.095],[-.171,.052],[-.172,-.064],[-.149,-.095],[.062,-.096],[.081,-.073],[.082,.07],[.068,.096]].map(([z,y])=>[.259,y,z]);
  ribbon(binding,edge,.0026,.002,[1,0,0],11,28,5);
  const flap=[[-.142,.105],[-.15,.026],[-.137,.002],[.044,.001],[.059,.027],[.049,.101]].map(([z,y])=>[.273,y,z]);
  ribbon(flap,0xe0ae6f,.0015,.001,[1,0,0],11,27,5);
  ribbon([[.203,.073,-.042],[.233,.092,-.042],[.259,.088,-.042],[.268,.062,-.042],[.269,.006,-.042]],0x85482a,.103,.003,[0,0,1],11,13,12);
  ribbon([[.218,.097,-.042],[.257,.095,-.042],[.276,.062,-.042],[.279,.006,-.042],[.275,-.049,-.042]],0x60321b,.018,.003,[0,0,1],11,12,8);
  add(new T.TorusGeometry(.019,.003,6,14),0xe3ab63,9,V(.28,-.014,-.042),V(1.133,.97,1),new T.Euler(0,pi*.5,0));
  for(let z of [.029,-.113])add(small,0xb78254,9,V(.275,.017,z),V(.003,.005,.005));
  // 胸兜凸起与肩部坡度不同。两条背带的裁剪线分别穿过衣物量得的横截面，
  // 过肩时让带面沿胸、肩、背三段法线连续翻转。扣环中的滚轴和针脚挡住皮缘。
  const belt=fitted?
    [[.221,.067,.063],[.199,.113,.086],[.157,.158,.121],[.11,.202,.164],[.079,.236,.184],[.048,.268,.191],[.011,.301,.211],[-.023,.333,.182],[-.069,.374,.157],[-.109,.413,.119],[-.131,.438,.092],[-.136,.455,.049],[-.14,.468,-.009],[-.14,.464,-.062],[-.131,.433,-.097],[-.092,.392,-.119],[-.027,.328,-.116],[.064,.243,-.105],[.155,.156,-.125],[.215,.089,-.154]]:
    [[.223,.068,.065],[.216,.114,.103],[.19,.154,.14],[.158,.184,.169],[.124,.21,.197],[.091,.24,.205],[.047,.284,.206],[.009,.314,.195],[-.028,.342,.173],[-.083,.388,.15],[-.114,.423,.132],[-.131,.452,.101],[-.137,.473,.048],[-.14,.478,-.007],[-.139,.463,-.057],[-.124,.423,-.091],[-.081,.381,-.106],[-.017,.324,-.119],[.063,.252,-.111],[.164,.149,-.128],[.215,.089,-.154]];
  const across=(u,p,d)=>d.clone().cross(V(
      Math.sign(p.x)*smooth((abs(p.x)-.076)/.139)*.87,
      smooth((p.y-.376)/.092),p.z*7.2));
  ribbon(belt,0x754130,.018,.0036,across,11,53,12,u=>.881+.119*smooth(13*u)*smooth(13*(1.-u)));
  const spline=new T.CatmullRomCurve3(belt.map(p=>V(...p)));
  const U=Array.from({length:601},(_,k)=>k/600);
  const fitU=x=>U.find(u=>spline.getPointAt(u).x<x);
  const center=fitU(fitted?.073:.091);
  function onBelt(u,x,z){
    let p=spline.getPointAt(u),d=spline.getTangentAt(u),ax=across(u,p,d).normalize();
    return p.addScaledVector(ax,x).addScaledVector(ax.clone().cross(d),z);
  }
  for(let side of [-1,1]){
    let path=Array.from({length:46},(_,k)=>onBelt(.042+.924*k/45,side*.0144,.0036).toArray());
    ribbon(path,0xb67d57,.00077,.00073,[1,0,0],11,51,4);
    for(let [x,y,z] of [[.222,.086,.067],[.215,.09,-.154]]){
      add(small,0xbe834f,9,V(x+.004*side,y,z+.009*side),V(.003,.0036,.003));
    }
  }
  const hoop=[[.014,-.017],[.021,-.013],[.021,.014],[.014,.017],[-.014,.017],[-.021,.014],[-.021,-.014],[-.015,-.017],[.014,-.017],[.021,-.013]];
  const loop=p=>p.map(([x,u,d])=>onBelt(center+u/spline.getLength(),x,d||.006).toArray());
  ribbon(loop(hoop),0xca9759,.002,.002,[0,0,1],9,22,7);
  ribbon(loop([[-.021,0],[.004,0],[.021,0]]),0x955634,.003,.003,[0,0,1],9,6,7);
  ribbon(loop([[0,0,.008],[.001,.014,.009],[0,.022,.004]]),0xdeae65,.0016,.0016,[0,0,1],9,5,7);
  for(let j=1;j<4;j++){
    add(small,0x402013,11,onBelt(center+.019*j/spline.getLength(),0,.0034),V(.0025,.0027,.0017));
  }
  letterCase[fitted]=build();
  letterCase[fitted].userData.bothSides=true;
 }
 tailor(torso,letterCase[fitted],0xffffff,0,.024,0,1,1,1);
 if(i===5||i===11||i===18){
    const letter=torso.userData.letter=group(torso,.194,.142,-.038);
    letter.rotation.x=-.073;
    tailor(letter,box,0xe9c9a4,0,0,0,.004,.085,.144);
    for(let s of [-1,1])tailor(letter,box,0xbba488,.002,.027,.035*s,.001,.0017,.073,-.377*s,0,0);
    detail(letter,0x78261e,.003,.016,0,.0018,.008,.008);
 }
}
function giftBow(parent){
 if(!giftBraid){
   const {add,ribbon,build}=accessories();
   for(let s of [-1,1]){
     const dye=0xe3ad53, path=[[.004,.004,0],[.053,.029,.019],[.093,.038,.008],[.102,.024,-.002],[.081,.012,-.009],[.047,.011,-.005],[.005,.009,.001]];
     ribbon(path.map(([x,y,z])=>[x*s,y,z*s]),dye,.0135,.0013,[0,0,1],8,17,8,u=>.614+.37*S(pi*u),u=>.463*C(5*u));
     ribbon([[.004,.007,0],[.027,.008,-.027],[.053,.008,-.058],[.079,.001,-.081],[.112,.003,-.093]].map(([x,y,z])=>[x*s,y,z*s]),dye,.012,.001,[1,0,.36],8,7,6);
   }
   add(small,0xd79c4f,8,V(0,.013,0),V(.017,.014,.019));
   giftBraid=build();
 }
 tailor(parent,giftBraid,0xffffff,.034,.128,0,1,1,1);
}
function gestureIK(arm,side,f,goal,q,pole){
 if(f<.001)return;
 const saved=[arm.shoulder,arm.elbow,arm.wrist].map(o=>o.quaternion.clone());
 aimWrist(arm,side,goal,q,pole);
 [arm.shoulder,arm.elbow,arm.wrist].forEach((o,j)=>o.quaternion.slerp(saved[j],1-f));
}
function streetErrand(i,t,a,side,torso,head,now,wait){
 if(side<0)return;
 const letter=torso.userData.letter;
 if([5,7,11,13,18].includes(i)){
   // 右臂在邮袋外摆动。先向外提腕，越过袋盖之后再把指尖带到信封上沿。
   const u=(now+.3)%12.71;
   const press=letter?smooth((u-.838)/.522)*(1-smooth((u-6.41)/2.19)):0.;
   const f=letter?smooth(u/.864)*(1-smooth((u-1.54)/.935)):0.;
   const turn=clamp((a.shoulder.rotation.x-.113)*3.46,-1.,1.);
   const p=V(.329+.007*S(now),-.027+.015*turn*turn,.051-.151*turn);
   const gesture=new T.Quaternion().setFromEuler(new T.Euler(-.074+.23*turn,.109,.119,'XYZ'));
   if(letter){
     letter.position.y=.13763-.0365*press-(i===11?.0042:0.);
     const w=V(.314,.243-.0365*press,.036);
     const q=new T.Quaternion().setFromEuler(new T.Euler(.52,-.111,-.933,'XYZ'));
     p.lerp(w,f);
     p.x+=.12*S(f*pi);p.y+=.091*S(pi*f);p.z+=.047*S(f*pi);
     gesture.slerp(q,f);
     head.rotation.x+=.279*f;head.rotation.y+=.422*f;
   }
   aimWrist(a,1,p,gesture,V(1.,-.624+.559*f,-.148+.136*f));
 }
 if([6,7,8,10,13,17,20].includes(i)){
   let u=(now+.53)%14.64;
   let f=smooth(u/.82)*(1-smooth((u-1.943)/.81));
   let slide=smooth((u-.79)/.4)*(1-smooth((u-1.31)/.35))+.684*smooth((u-1.61)/.263);
   const w=V(-.051-.061*slide,.514-.038*slide,i===6?.143-.026*slide:(i===8?.152:.149)-.0145*slide);
   const q=new T.Quaternion().setFromEuler(new T.Euler(-.122,2.555,-1.586,'XZY'));
   gestureIK(a,1,f,w,q,V(.191,-.922,.531));
   head.rotation.y-=.447*f;head.rotation.x+=.183*f;
 }
}
let lacedIn;
function bootFinish(ankle){
 if(!lacedIn){
   const {add,ribbon,build}=accessories();
   // 鞋楦表面实测高度，顺序为皮革前后、孔眼、鞋舌顶点。交叉的两股编绳相隔一层绳厚。
   const steps=[[.048,.0124,.0174],[.059,.0056,.0098],[.07,-.0022,.0015],[.081,-.0102,-.0073],[.092,-.0178,-.0156]];
   const eye=new T.TorusGeometry(.00382,.00092,6,11);
   const cord=0x694837,lock=0x684327;
   for(let side of [-1,1]){
     const x=.0219*side;
     const seam=steps.map(([z,y])=>[x+.0056*side,y-.00475,z]);
     ribbon(seam,0x432b23,.00116,.00092,[1,0,0],11,11,5);
     for(let [k,[z,y,m]] of steps.entries()){
       add(eye,lock,9,V(x,y,z),V(1,1.044,1),new T.Euler(-.953,.492*side,-.042*side));
       if(k===0)continue;
       const [a,b,c]=steps[k-1];
       const top=.5*(m+c)+.00424+.00178*side;
       const path=[[x,y-.001,z],[x-.0025*side,y+.0038,z+.0007],[x*.554,(m+top)*.5+.0011,.744*z+.256*a],
          [0,top,.5*(z+a)],[-x*.556,(c+top)*.5+.00142,.254*z+.746*a],[-x+.0027*side,b+.0041,a-.001],[-x,b-.001,a]];
       ribbon(path,cord,.00153,.00175,[0,1,.72],5,9,6);
     }
   }
   // 上半段随膝、踝共同蒙皮，交叉绳和鞋结在加工靴筒时按皮革截面缝制。
   lacedIn=build();lacedIn.userData.minProjected=3.;
 }
 tailor(ankle,lacedIn,0xffffff,0,0,0,1,1,1);
}
const sharedGiftCache=new Map();
function sharedParcel(parent,w,h,d,paper,gilt){
 if(typeof parcelParts!=='function')return false;
 const key=[w,h,d,paper,gilt].join(',');
 let shape=sharedGiftCache.get(key);
 if(!shape){
   const kit=accessories();
   for(let {geometry,position,quaternion,scale,color} of parcelParts(w,h,d,paper,gilt)){
     kit.add(geometry,color,color===gilt?8:0,position,scale,new T.Euler().setFromQuaternion(quaternion));
   }
   shape=kit.build();
   shape.userData.bothSides=true;
   sharedGiftCache.set(key,shape);
 }
 tailor(parent,shape,0xffffff,0,-h*.5,0,1,1,1);return true;
}
// 驾驶者握住包皮的环柄，前端旋转扣与第一段缰绳同点。环柄轴线穿过弯曲的四指和拇指之间。
function driveAngle(side){
 return new T.Quaternion().setFromEuler(new T.Euler(-1.47,0,.021*side,'ZXY'));
}
function gripBail(side){
 return V(-.024*side,-.009,.173);
}
function holdRein(wrist,side){
 const {add,ribbon,build}=accessories();
 const parent=group(wrist);
 parent.quaternion.copy(driveAngle(side)).invert();
 const m=V(-.027218*side,0,.081),d=V(.21830*side,.88175,.41817).normalize();
 const pt=r=>m.clone().addScaledVector(d,r);
 const path=[pt(-.079),pt(-.025),pt(.031),pt(.079)];
 const ax=new T.Quaternion().setFromUnitVectors(V(0,1,0),d);
 const loopAxis=new T.Quaternion().setFromUnitVectors(V(0,0,1),d);
 const ferrule=new T.Euler().setFromQuaternion(ax);
 const lace=new T.Euler().setFromQuaternion(loopAxis);
 add(cyl,0x784228,11,m,V(.01015,.158,.01015),ferrule);
 for(let s of [-1,1]){
   add(cyl,0xc6904a,9,pt(.077*s),V(.013,.011,.013),ferrule);
   for(let i of [0,1,2])add(new T.TorusGeometry(.01021,.00067,5,11),0x381e17,11,pt((.066-.005*i)*s),V(1,1,1),lace);
 }
 const target=gripBail(side);
 const hook=[path[0].toArray(),[-.044*side,-.079,.064],[-.041*side,-.081,.101],[-.029*side,-.067,.136],[-.024*side,-.034,.156],
  [-.024*side,.009,.163],[-.021*side,.044,.161],[-.018*side,.066,.142],path[3].toArray()];
 ribbon(hook,0x805034,.0096,.0054,[1,0,0],11,25,9);
 ribbon(hook.map(([x,y,z])=>[x+.009*side,y,z]),0xd99c5d,.001,.001,[1,0,0],9,24,5);
 add(new T.TorusGeometry(.017,.0048,8,19),0xc79753,9,target,V(1,1,1),new T.Euler(0,pi/2,0));
 add(cyl,0x64412b,11,target.clone().add(V(0,0,.013)),V(.012,.028,.012),new T.Euler(pi/2,0,0));
 const bail=build();
 bail.userData.bothSides=true;
 tailor(parent,bail,0xffffff,0,0,0,1,1,1);
}

// 釉杯的圈足坐在托碟的凹槽内。两处把根渐宽，入釉后收尾，以免伸进液面。
function porcelainCup(cup){
 const {add,build}=accessories();
 const c=0xd8d3bc;
 const bowl=new T.LatheGeometry([
   [0,.004],[.026,.004],[.029,.003],[.031,.00024],[.032,0],[.036,0],[.037,.00028],
   [.0388,.0016],[.041,.006],[.043,.011],[.049,.019],[.055,.031],[.059,.044],
   [.062,.065],[.064,.099],[.065,.114],[.065,.1179],[.0646,.1191],[.063,.12],
   [.0594,.12],[.0576,.11945],[.057,.1184],[.056,.071],[.053,.046],[.048,.032],
   [.035,.016],[.026,.014],[0,.013]
 ].map(a=>new T.Vector2(...a)),56);
 add(bowl,c,17);
 const loop=new T.TorusGeometry(.031,.006,15,34,4.402);
 loop.rotateZ(-2.412);
 const {position:p,normal:n,uv}=loop.attributes;
 for(let i=0;i<p.count;i++){
   const u=uv.getX(i);
   const dr=.00273*smooth((u-.841)/.16)+.00236*smooth((.126-u)/.13);
   p.setXYZ(i,p.getX(i)+dr*n.getX(i),p.getY(i)+dr*n.getY(i),p.getZ(i)+dr*n.getZ(i));
 }
 loop.computeVertexNormals();
 add(loop,c,17.2,V(.073,.063,0),V(.928,1.12,1));
 for(let [h,r,d] of [[.11,.06484,.00088],[.1067,.06458,.00032]]){
   add(new T.TorusGeometry(r,d,6,58),0xbb854a,9,V(0,h,0),V(1,1,1),new T.Euler(pi/2,0,0));
 }
 const geo=build();
 tailor(cup,geo,0xffffff,0,0,0,1,1,1);
}

// 内壁截面半径 56–57 mm。液面、弯月面、奶泡三层共用一批顶点，倾斜由父层处理。
function cafeCrema(cup){
 porcelainCup(cup);
 const {add,ribbon,build}=accessories(),foam=group(cup);
 const edge=atelier([[.001,-.002],[.0572,-.002],[.0574,.0024],[.0559,.0023],[.054,.0018],[.049,.0017],[.022,.00171],[.009,.00177],[.000001,.0018]],56,([r,h],x,j)=>{
   return [r*S(x),h,r*C(x),1,1,1];
 });
 add(edge,0x9c5939,16);
 // 弯月面附近薄薄一圈泡沫，成簇、大小不同。
 for(let i=0;i<38;i++){
   const a=(i*1.99163+.068*S(i*8.41))%tau,r=.051+.0027*S(8.5*i),v=.00092+.00062*S(i*1.671);
   add(small,i%3===1?0xbb7549:0xe9b077,0,V(r*S(a),.00184,r*C(a)),V(v,.000226,.547*v),new T.Euler(0,a,0));
 }
 const crema=build();crema.userData.bothSides=true;
 tailor(foam,crema,0xffffff,0,0,0,1,1,1);
 return foam;
}
