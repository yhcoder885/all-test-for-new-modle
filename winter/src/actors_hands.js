// 两段解析反解控制手腕，以衣袖肘部约束决定向外的弧线。握具姿态由手腕补偿两关节旋转。
function aimWrist(arm,side,wrist,orientation,pole){
 const ref=pole||V(side,-1,-.41);
 const axis=wrist.clone().sub(arm.shoulder.position),length=clamp(axis.length(),.043,.52493);
 axis.normalize();ref.addScaledVector(axis,-ref.dot(axis)).normalize();
 const cosA=clamp((.28*.28+length*length-.245*.245)/(.56*length),-1,1);
 const upper=axis.clone().multiplyScalar(cosA).addScaledVector(ref,sqrt(max(0,1-cosA*cosA)));
 let fore=axis.clone().multiplyScalar(length).addScaledVector(upper,-.28).normalize();
 const s=arm.shoulder.quaternion,e=arm.elbow.quaternion;
 s.setFromUnitVectors(V(0,-1,0),upper);
 fore.applyQuaternion(s.clone().invert());
 e.setFromUnitVectors(V(0,-1,0),fore);
 arm.wrist.quaternion.copy(s).multiply(e).invert().multiply(orientation);
}
function placeHands(torso,arm,side,point,quaternion,pole){
 const q=torso.quaternion.clone().invert();
 aimWrist(arm,side,point.sub(torso.position).applyQuaternion(q),q.multiply(quaternion),pole);
}
function neckJoint(head){
  // 将转动中心从眼球所在高度下移至寰枕关节。
  head.position.set(0,.063,.045).applyQuaternion(head.quaternion);
  head.position.add(V(0,.656-(head.userData.setback||0),-.01));
}
let rollNeck;
function neckwear(torso,coat,scarf,i){
 if(!rollNeck)rollNeck=fabricID(atelier([
   [.351,.076],[.389,.121],[.425,.119],[.456,.105],[.478,.092],[.489,.087],[.496,.078],
   [.493,.084],[.497,.091],[.506,.093],[.517,.09],[.521,.085],[.526,.081],
   [.533,.08],[.549,.079],[.564,.077],[.572,.074],[.577,.072],[.579,.066],[.578,.061],[.572,.054],[.553,.045],[.535,.042]],
   72,([y,r],a,j)=>{
   const q=smooth((y-.459)/.115);
   const roll=.0034*S(a*5+22*y)+.0014*C(8*a-19*y)+.0023*S(a*3+y*3);
   const rib=.00123*C(36*a+7.*y);
   const fold=roll+.0036*C(a*2+5*y)+rib;
   const shade=(j===5?.53:j===6?.29:j===7?.52:j===8?.84:j===12?.728:j>18?.497:.934)*(.922+.078*C(36*a+7.*y));
   const upper=y+roll-.011*C(a)-.013*q*C(a+.508)+.007*S(a*3+q*3);
   return [(r+fold)*S(a),upper,1.025*(r+fold)*C(a)+.004,shade,shade,shade];
 }),5.3);
 const collar=i===22?0x4b302a:i===10?0x584232:new T.Color(coat).multiplyScalar(.415);
 tailor(torso,rollNeck,collar,0,i===10?.008:0,.003,1,i===10?1.014:1,1);
 if(i!==22&&i%6!==4){
   const lean=.04*S(i);
   tailor(torso,woolWrap,scarf,0,.002,.005,1,1,1,-.021,.095,lean);
   if([0,4,5,8,13,16,17,21].includes(i))tailor(torso,stole,scarf,0,.036,.005,.935,.966,1.047,-.013,-.021,-.022);
 }
}
let bootBladeTemplate,flannelTemplate;
function flannelCuff(elbow,color){
 if(!flannelTemplate)flannelTemplate=fabricID(atelier([[-.226,.005],[-.25,.017],[-.262,.021],[-.266,.03],[-.265,.038],[-.262,.043],[-.257,.045],[-.254,.044],[-.252,.042],[-.249,.044],[-.229,.045],[-.218,.046],[-.213,.0465],[-.211,.045],[-.207,.0475],[-.202,.049],[-.198,.046],[-.196,.036]],32,([y,r],a,j)=>{
    const dr=.00081*C(16*a)+.0007*S(3*a+13*y),shade=(j<4?.314:j===8||j===13?.495:.915)+.095*C(16*a);
    const lift=.0024*S(3*a+.366)-.0013*C(6*a);
    return [(r+dr)*S(a),y+lift,(.91*r+dr)*C(a),shade,shade,shade];
 }),5.1);
 tailor(elbow,flannelTemplate,new T.Color(color).multiplyScalar(.698),0,0,0,1,1,1);
}
function attachBlade(ankle){
 if(!bootBladeTemplate){
   const {add,ribbon,build}=accessories();
   const profile=[[-.112,-.088,.002],[-.11,-.09,.008],[-.094,-.11,.016],[-.073,-.115,.02],
    [-.04,-.117,.021],[.084,-.117,.021],[.141,-.113,.021],[.176,-.099,.018],[.202,-.071,.012],[.203,-.066,.004]];
   const blade=atelier(profile,16,([z,y,h],a,j)=>{
     const w=.0034*Math.sign(S(a))*Math.pow(abs(S(a)),.51);
     const g=.5+.5*Math.sign(C(a))*Math.pow(abs(C(a)),.422);
     const sheen=.91-.246*Math.exp(-((g-.71)**2)*28);
     return [w,z,y+h*g,.83*sheen,.89*sheen,sheen];
   });
   blade.rotateX(-pi*.5);blade.scale(1,1,-1);
   const indices=blade.index.array;
   for(let i=0;i<indices.length;i+=3)[indices[i],indices[i+1]]=[indices[i+1],indices[i]];
   add(blade,0xb6c6da,9);
   // 跟座和前座从鞋底向下收腰，底边嵌入钢刃。有弧度的压脚片、垫层和贯穿紧固件。
   for(let [z,d,b] of [[-.039,.028,-.074],[.102,.041,-.0826]]){
     const post=atelier([[-.102,.003,.58],[-.1,.006,.631],[-.096,.009,.672],[-.09,.012,.684],
       [b-.005,.022,.732],[b-.004,.029,.908],[b-.003,.033,1],[b,.034,.998],[b+.002,.032,.946],[b+.003,.016,.686]],
       18,([y,w,s],a,k)=>{
         const h=z+d*C(a)*s;
         const col=k===4?.55:k<5?.79:k===6?.893:k===7?.934:.728;
         return [w*S(a),y-z*.024*C(a),h,.89*col,.934*col,col];
       });
     add(post,0xa1b4c9,9);
     for(let side of [-1,1])for(let end of [-1,1])add(small,0x92a8bc,9,V(.019*side,b-.0038,z+.48*d*end),V(.0035,.0023,.0035));
   }
   for(let s of [-1,1]){
     ribbon([[-.084,-.099],[.081,-.101],[.14,-.098],[.17,-.088]].map(([z,y])=>[.0032*s,y,z]),
        0x31404f,.0011,.00052,[0,1,0],9,12,5,u=>smooth((1-u)*5)*smooth(u*6));
   }
   bootBladeTemplate=build();
 }
 tailor(ankle,bootBladeTemplate,0xffffff,0,0,0,1,1,1);
}
