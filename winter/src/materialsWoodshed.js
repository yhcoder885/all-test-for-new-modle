// 以每栋房屋自己的门面坐标布置后勤物件，后墙外法线为 -Z。
// 棚顶沿降水方向倾斜，雪、泛水片和防风板使用同一套坡面坐标。
const firewood=finishMaterial(10);
const splitOak=(()=>{
 const g=new T.CylinderGeometry(1,1,1,21,2),p=g.attributes.position;
 for(let j=0;j<p.count;j++){
   let x=p.getX(j),z=p.getZ(j),y=p.getY(j),a=Math.atan2(x,z);
   if(Math.abs(x)+Math.abs(z)<.01)continue;
   let r=.987+.028*S(3*a+.26*y)+.026*C(7*a)-.022*S(13*a+2.31*y);
   p.setXYZ(j,Math.min(.843,x*r),y+.007*S(a*6.)+.004*C(3*a+1.72),z*r);
 }
 g.computeVertexNormals();
 const ix=[];
 for(let k=0;k<14;k++){
   let i=Math.round(k*21/14),u=Math.round((k+1)*21/14);
   ix.push(i,i+44,u,i+44,u+44,u);
   for(let h of [0,1]){
    let c=66+43*h,l=c+21+i,r=c+21+u;
    if(h)ix.push(r,l,c);else ix.push(l,r,c);
   }
 }
 g.userData.distanceIndex=ix;g.userData.distanceError=.013;
 return g;
})();
function yardBlock(g,x,z,w,d){
 const a=g.rotation.y,c=C(a),s=S(a);
 block(g.position.x+c*x+s*z,g.position.z+c*z-s*x,(abs(c)*w+abs(s)*d)*.5,(abs(s)*w+abs(c)*d)*.5);
}
// 薄钢板铲面在纵向上有弧，左右折回，柄箍的两个铆钉穿过下部压条。
const scoop=(()=>{
 const g=new T.PlaneGeometry(1,1,13,7),p=g.attributes.position;
 for(let j=0;j<p.count;j++){
  let x=p.getX(j),t=.5+p.getY(j);
  let r=.184-.019*t;
  p.setXYZ(j,2*r*x,.357*t-.018*smooth((abs(x)-.34)*6.),
     .064*t+.035*S(2.99*t)-.044*smooth((abs(x)-.392)*9.26));
 }
 g.computeVertexNormals();
 const normal=g.attributes.normal;
 let surface=[],normals=[],uv=[],ix=[];
 for(let face of [1,-1])for(let i=0;i<p.count;i++){
   surface.push(p.getX(i),p.getY(i),p.getZ(i)+.002*face);
   normals.push(normal.getX(i)*face,normal.getY(i)*face,normal.getZ(i)*face);
   uv.push(0,0);
 }
 for(let k=0;k<g.index.count;k+=3){
  let a=g.index.getX(k),b=g.index.getX(k+1),c=g.index.getX(k+2),m=p.count;
  ix.push(a,b,c,m+a,m+c,m+b);
 }
 const side=(a,b)=>ix.push(a,b,b+p.count,a,b+p.count,a+p.count);
 for(let i=1;i<=13;i++){side(i-1,i);side(i+98,i+97)}
 for(let j=1;j<=7;j++){side(j*14,j*14-14);side(j*14-1,j*14+13)}
 let s=new T.BufferGeometry();
 s.setAttribute("position",new T.Float32BufferAttribute(surface,3));
 s.setAttribute("normal",new T.Float32BufferAttribute(normals,3));
 s.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
 s.setIndex(ix);return s;
})();
function yardShovel(g,x,z){
 let frame=group(g,x,.003,z);
 frame.rotation.y=.158;frame.rotation.z=.075;
 part(frame,scoop,0x4b504c,0,0,0,1,1,1,0,0,0,castMetal);
 plate(frame,0x827667,0,.017,.005,.361,.041,.009,.231);
 for(let k of [-1,1])stud(frame,.119*k,.02,-.004,.007,0x9a8261);
 plate(frame,0x675340,0,.241,.085,.061,.302,.029,-.011);
 for(let y of [.14,.24,.324])stud(frame,0,y,.072,.009,0x927449);
 beam(frame,0x965f2f,0,.842,.176,.047,1.168,.042,.192);
 for(let k of [-1,1])beam(frame,0x533727,.046*k,1.442,.289,.024,.161,.027,.191,0,-k*.524);
 beam(frame,0x925d35,0,1.512,.301,.201,.039,.047);
 for(let y of [.342,.382,1.357])part(frame,zincPipe,0x574839,0,y,.176+.196*(y-.842),.034,.032,.034,.192,0,0,castMetal);
 let xx=x-.057,zz=z+.282;
 beam(g,0x533727,xx,1.438,(zz-2.783)/2,.074,.056,-zz-2.783);
 plate(g,0x624a38,xx,1.432,zz-.018,.104,.097,.026);
 stud(g,xx,1.423,zz-.034,.009);
}
function yardShed(g,x,z,w,tiers,j,shovel){
 let rad=(w-.132)/10,height=.281+rad*(1.916+1.647*(tiers-1));
 const nut=0x604639;
 for(let s of [-1,1]){
  beam(g,0x563922,x+.389*w*s,.062,z,.077,.156,.664);
  for(let a of [-1,1]){
   let top=height+a*.028;
   beam(g,0x67462b,x+.5*w*s,top*.5-.012,z+.261*a,.076,top+.058,.073);
   if(a===-1)for(let h of [.168,top-.121])stud(g,x+.5*w*s,h,z-.297,.013,nut);
  }
  beam(g,0x472e21,x+.5*w*s,height-.049,z,.084,.107,.722,-.109);
  for(let j=0;j<2;j++)beam(g,0x563827,x+.504*w*s,.331+j*.211,z,.061,.056,.632);
 }
 for(let k=-1;k<=1;k++)beam(g,0x573720,x,.171,z+.191*k,w+.091,.061,.185);
 let slope=group(g,x,height+.034,z);slope.rotation.x=-.109;
 for(let k=-2;k<=2;k++)beam(slope,k%2?0x643920:0x794632,0,0,.147*k,w+.216,.071,.146);
 plate(slope,0x664634,0,.006,-.368,w+.218,.067,.013);
 capSnow(slope,0,.031,0,w+.262,.784,.158,j*2+11);
 for(let h=0;h<tiers;h++){
  let cols=5-(h%2);
  for(let b=0;b<cols;b++){
   let v=b*7.88+.97*h+4.177*j;
   if(h===tiers-1&&C(v)<-.443)continue;
   let X=x+(b-(cols-1)*.5)*rad*1.905,Y=.2015+rad*(.943+1.641*h);
   let Z=z+.029*S(v*3.61),r=rad*(.972+.016*S(v));
   const q=new T.Quaternion().setFromEuler(new T.Euler(pi/2,.014*S(v),0,"YXZ"));
   q.multiply(new T.Quaternion().setFromAxisAngle(V(0,1,0),v));
   const e=new T.Euler().setFromQuaternion(q,"YXZ");
   part(g,splitOak,h%2?0x6f4d36:0x593b2b,X,Y,Z,r,.524+.041*C(v),r,e.x,e.y,e.z,firewood);
  }
 }
 if(shovel)yardShovel(g,x+shovel*(w*.5+.243),z-.262);
 yardBlock(g,x+.148*shovel,z,w+.156+(shovel?.317:0),.668);
}
// 板条箱靠四条厚角撑叠放，正反两面错缝，箱口边留提手孔。
function yardCrate(g,x,y,z,w,d,h,j,paint=0x94633a,closed=false){
 const iron=0x49362a;
 const n=3,L=h/n;
 for(let k=-1;k<=1;k++)beam(g,0x6b4a2c,x+.303*w*k,y+.019,z,.288*w,.038,d-.037);
 for(let s of [-1,1]){
  for(let q of [-1,1]){
   beam(g,0x734c2a,x+s*(.5*w-.047),y+h*.5,z+q*(d*.5-.044),.049,h,.043);
   for(let k of [0,2])stud(g,x+s*(w*.5-.047),y+(k+.5)*L,z+q*d*.5,.006,iron);
  }
  for(let k=0;k<n;k++){
   let c=k===j%3?0x785133:paint;
   beam(g,c,x,y+(k+.5)*L,z+s*(d*.5-.011),w,L-.013,.022);
   if(k!==n-1)beam(g,c,x+s*(w*.5-.011),y+(k+.5)*L,z,.022,L-.013,d-.044);
   else{
    for(let q of [-1,1])beam(g,c,x+s*(w*.5-.011),y+(k+.5)*L,z+q*(d*.25+.026),.022,L-.013,d*.5-.096);
    beam(g,c,x+s*(w*.5-.011),y+h-.021,z,.022,.031,.151);
   }
  }
 }
 if(closed){
  for(let q of [-1,1])beam(g,0x43291c,x+q*w*.301,y-.022,z,.054,.056,d-.007);
  for(let i=0;i<4;i++)beam(g,paint,x+w*(i-1.5)*.25,y+h+.008,z,w*.25-.003,.017,d);
  for(let k of [-1,1]){
   let b=x+w*.317*k;
   plate(g,iron,b,y+h+.018,z,.019,.005,d+.007);
   for(let s of [-1,1])plate(g,iron,b,y+.5*h+.011,z+s*(.5*d+.0015),.019,h+.018,.005);
  }
  if(j%2)capSnow(g,x+.08*w,y+h+.009,z-.027,.71*w,.84*d,.047,j);
 }
}
// 加厚马口铁奶罐。两只曲柄连接肩环，罐口、压盖与提梁独立车出。
const creamTin=lathe([[0,.004],[.153,.004],[.171,.006],[.174,.019],[.17,.03],[.164,.032],[.164,.077],[.161,.341],[.159,.382],[.152,.402],[.119,.429],[.109,.448],[.109,.468],[.113,.481],[.105,.485],[0,.484]],28);
const tinLid=lathe([[.086,.463],[.118,.466],[.121,.475],[.122,.489],[.111,.495],[.084,.505],[0,.514]],24);
const tinBead=new T.TorusGeometry(.165,.0047,5,24);
const bail=new T.TubeGeometry(new T.CatmullRomCurve3([V(.147,.361,-.054),V(.183,.355,-.052),V(.19,.312,-.029),V(.19,.312,.029),V(.183,.355,.052),V(.147,.361,.054)]),12,.0062,7,false);
const liftingBow=new T.TubeGeometry(new T.CatmullRomCurve3([V(-.063,.491,0),V(-.052,.551,0),V(.052,.551,0),V(.063,.491,0)]),10,.0071,7,false);
function milkRun(g,x,z,s=1){
 const p=group(g,x,-.006,z);
 p.rotation.y=.146*S(x*51);
 forged(p,creamTin,0xa29a87,0,0,0);
 forged(p,tinLid,0x817767,0,0,0);
 for(let h of [.067,.302])forged(p,tinBead,0x79685b,0,h,0,1,pi/2);
 forged(p,liftingBow,0x625646,0,0,0);
 for(let side of [-1,1]){
  forged(p,bail,0x564638,0,0,0,1,0,side<0?pi:0);
  for(let q of [-1,1])stud(p,side*.159,.36,q*.05,.012,0x8a7964);
 }
 if(s>0)capSnow(p,.021,.494,-.023,.181,.149,.034,x*4);
}
// 向下倾的百叶给储物间留通气缝，内侧留出暗槽，中间一根压条将风叶固定。
function yardVent(g,x,h,j){
 let c=j%2?0x594435:0x524f44;
 let z=-2.819;
 plate(g,0x180f0c,x,h,z,.441,.267,.048);
 for(let k of [-1,1]){
  plate(g,c,x+.228*k,h,z-.037,.033,.302,.086);
  plate(g,c,x,h+.143*k,z-.045,.435,.027,.087);
  for(let v of [-1,1])stud(g,x+.227*k,h+.111*v,z-.081,.007,0x99846c);
 }
 for(let v=-2;v<=2;v++)plate(g,c,x,h+.043*v,z-.043,.424,.013,.078,-.483);
 plate(g,0x423829,x,h,z-.074,.013,.247,.023);
 plate(g,0x5f493e,x,h+.168,z-.066,.521,.022,.174,-.19);
}
// 防风板门向巷内开启。合页卷筒分段，搭扣与闭合的铁销固定在厚门框上。
function yardExit(id){return [1,4,5,7,8,9,11,13,17].includes(id)}
function yardDoor(g,id){
 const color=[0x394c46,0x7c4434,0x664326,0x435f5b][id%4];
 beam(g,0x231615,0,1.155,-2.816,1.163,2.066,.054);
 for(let side of [-1,1]){
  beam(g,0x623d25,side*.551,1.157,-2.697,.093,2.084,.237);
  beam(g,0x49301f,side*.561,1.148,-2.884,.116,2.086,.164);
  plate(g,0x423931,side*.563,.301,-2.967,.133,.196,.019);
 }
 for(let k=-3;k<=3;k++)beam(g,color,k*.141,1.151,-2.862,.138,1.997,.054);
 for(let side of [-1,1]){
  let y=1.143+.723*side;
  beam(g,color,0,y,-2.916,.987,.119,.056);
  plate(g,0x3a3024,.279,y,-2.955,.471,.053,.018);
  for(let u of [.107,.399,.474])stud(g,u,y,-2.966,.009,0x7a5c3b);
  for(let k=-1;k<=1;k++)part(g,zincPipe,k?0x44392f:0x80664a,.509,y+k*.058,-2.96,.024,.056,.024,0,0,0,castMetal);
 }
 beam(g,color,0,1.15,-2.918,.114,1.524,.056,0,0,.532);
 plate(g,0x4b3629,-.41,1.086,-2.904,.151,.173,.037);
 plate(g,0x3a2c24,-.484,1.089,-2.949,.312,.036,.036);
 for(let j of [-1,1]){
  let x=-.492+.084*j;
  plate(g,0x826240,x,1.09,-2.973,.029,.108,.035);
  for(let k of [-1,1])stud(g,x,1.091+.041*k,-2.992,.0058);
 }
 stud(g,-.348,1.086,-2.949,.029,0x866948);
 beam(g,0x65482f,0,2.209,-2.878,1.428,.152,.179);
 beam(g,0x734321,0,2.188,-2.699,1.179,.079,.237);
 const top=group(g,0,2.332,-3.015);top.rotation.x=-.21;
 beam(top,0x4e3726,0,0,0,1.509,.082,.486);
 capSnow(top,0,.037,0,1.414,.463,.082,id);
 beam(g,0x734523,0,.086,-2.676,1.161,.142,.285);
 beam(g,0x534437,0,.058,-3.034,1.368,.214,.542,0,0,0,sandstone);
 plate(g,0x765133,0,.164,-2.984,1.101,.011,.151);
 yardBlock(g,0,-2.876,1.153,.209);
}
// 扁钢雪橇的两道弯头用同一套截面，端部折回，顶端连接木把和拉绳。
const sleighIron=(()=>{
 const g=new T.TubeGeometry(new T.CatmullRomCurve3([
  V(0,0,0),V(0,.177,0),V(0,.726,0),V(0,1.041,.011),
  V(0,1.184,.053),V(0,1.251,.142),V(0,1.236,.196),V(0,1.155,.219)
 ]),23,.022,8,false);
 g.scale(.57,1,1);
 return g;
})();
const towCord=new T.TubeGeometry(new T.CatmullRomCurve3([
 V(-.19,1.09,.194),V(-.22,1.16,.052),V(-.148,.94,-.029),V(.04,.759,-.036),
 V(.192,.868,-.029),V(.219,1.071,.066),V(.187,1.1,.211)
]),21,.0062,6,false);
function winterSled(g,x,z){
 let frame=group(g,x,.053,z);frame.rotation.x=.16;frame.rotation.z=-.131;
 for(let s of [-1,1]){
  forged(frame,sleighIron,0x4d4441,s*.201,0,0);
  for(let v of [.227,.562,.851]){
   plate(frame,0x984832,s*.201,v,.071,.036,.071,.146);
   stud(frame,s*.201,v,-.022,.011,0x9b7642);
  }
  beam(frame,0x593821,s*.209,.457,.148,.046,.742,.037);
 }
 for(let v of [.22,.849,1.132])beam(frame,0x653822,0,v,v>1?.196:.129,.492,.059,.052);
 for(let i=-2;i<=2;i++){
  beam(frame,i%2?0x8a402b:0x975b31,.078*i,.538,.176,.068,.952,.036);
  for(let h of [.21,.846])stud(frame,.078*i,h,.198,.0082,0xb48759);
 }
 forged(frame,towCord,0x977247,0,0,0);
 plate(g,0x392d21,x+.13,1.233,-2.944,.219,.036,.296);
}
// 花房后窗下的盆架。喷壶从卷边过渡到空心的翻口，壶嘴落在锥形肩套里。
const potBlank=lathe([[0,0],[.064,0],[.068,.011],[.088,.119],[.101,.122],[.105,.143],[.099,.151],[.087,.154],[.08,.148],[.081,.124],[.057,.027],[0,.026]],18);
const wateringPot=lathe([[0,.001],[.123,.002],[.128,.017],[.128,.031],[.123,.037],[.118,.214],[.114,.231],[.121,.238],[.117,.246],[.107,.243],[.104,.226],[.11,.043],[0,.033]],23);
const sprinkler=lathe([[0,0],[.029,.001],[.026,.044],[.013,.282],[.012,.301],[.025,.317],[.047,.331],[.049,.342],[.044,.348],[0,.355]],14);
const basketGrip=new T.TorusGeometry(.12,.011,7,22,pi*1.046);
function yardPlant(g,x,z){
 for(let a of [-1,1]){
  for(let b of [-1,1])beam(g,0x52422b,x+.583*a,.135,z+.168*b,.064,.358,.062);
  beam(g,0x74502e,x+.581*a,.287,z,.062,.069,.489);
 }
 for(let k=-1;k<=1;k++)beam(g,0x684229,x,.339,z+.155*k,1.512,.039,.148);
 let body=group(g,x+.284,.357,z-.027);
 body.rotation.y=-.135;
 forged(body,wateringPot,0x65716b,0,0,0);
 forged(body,sprinkler,0x788478,.102,.072,0,1,0,0,-.981);
 forged(body,basketGrip,0x514534,0,.196,0);
 forged(body,basketGrip,0x646854,-.105,.124,0,.853,0,0,pi/2);
 for(let n of [-1,0,1]){
  const p=group(g,x-.367+.218*n,.357,z+.031*S(n));
  forged(p,potBlank,n===1?0x936241:0x9b593c,0,0,0,.931+.058*n);
  if(n<0)forged(p,potBlank,0x995337,0,.061,0,.88+.049*n);
  else capSnow(p,.016,.143,-.011,.167,.181,.057,x);
 }
 capSnow(g,x+.62,.355,z+.126,.414,.177,.057,x);
 yardBlock(g,x,z,1.52,.468);
}
// 小院围栏在一侧留宽门，另一侧为可直接进出的雪径。山墙后窗与栅栏间保留通行宽度。
function sidePlot(g,id,X,Z,width,hand){
 const start=-3.019,z=-Z,s=hand,L=Z+start;
 const c=id===7?0x365543:id===9?0x624635:0x5e4131;
 const upright=(x,z,h)=>{
  beam(g,c,x,h*.5-.068,z,.114,h+.136,.114);
  plate(g,0x524034,x,.094,z,.128,.112,.13);
  beam(g,0x574434,x,h-.005,z,.151,.039,.151);
  capSnow(g,x,h+.009,z,.17,.158,.063,x+23*z);
 };
 function align(mid,span,rot,tag){
  const side=group(g,mid[0],0,mid[1]);side.rotation.y=rot;
  const count=Math.floor(span/.152),step=(span-.183)/(count-1);
  for(let y of [.305,.659])beam(side,0x68472d,0,y,-.012,span-.047,.066,.039);
  for(let i=0;i<count;i++){
   let x=step*(i-.5*(count-1)),v=tag*11.38+i*6.78;
   let top=.824+.023*C(v)+.034*S(v*.157);
   beam(side,c,x,.5*(top+.124),.021,.088,top-.124,.034,0,0,.009*S(v));
   beam(side,0x7a5131,x,top-.006,.021,.089,.026,.038,.158,0,.119*S(v));
   if(i%3!==1)capSnow(side,x+.004,top+.006,.018,.091,.055,.028,v);
   if(i%2===0)stud(side,x,.645,.038,.006,0x473627);
  }
  yardBlock(g,...mid,rot===0?span:.151,rot===0?.151:span);
 }
 const inner=X+s*width;
 upright(X,start,.954);upright(X,z,1.023);upright(inner,z,.937);
 align([X,.5*(z+start)],L,s*pi/2,id);
 align([.5*(X+inner),z],width,0,id+1);
 if(id!==9){
   let q=inner+s*1.188;
   upright(q,z,.989);upright(q+s*.632,z,.92);
   align([q+s*.316,z],.632,0,id+2);
   for(let t of [.39,.718]){
    plate(g,0x38413c,inner,t,z+.061,.053,.119,.011);
    part(g,zincPipe,0x544231,inner+.056*s,t,z+.067,.012,.102,.012,0,0,0,castMetal);
   }
 }
}
for(let [j,h] of townHouses.entries()){
 const g=h.g;
 if([0,1,3,6,7,9,10,12,13,15,16].includes(j))yardVent(g,j%2?.12:-.25,2.574,j);
 if(yardExit(j))yardDoor(g,j);
 if(j===0||j===3){
  let s=j===0?-1:1;
  yardShed(g,j===0?-.097:-.167,j===0?-3.213:-3.247,j===0?1.341:1.192,j===0?4:3,j,s);
  let x=s*1.863;
  milkRun(g,x,-3.551,s);
  if(j===0)milkRun(g,x-.435,-3.548,1);
  yardBlock(g,j===0?x-.22:x,-3.55,j===0?.837:.397,.359);
 }
 if(j===1||j===4){
  const x=j===1?1.681:-1.62,z=-3.577;
  yardCrate(g,x,.011,z,.766,.462,.302,j,0x9a6744,true);
  yardCrate(g,x+.079,.332,z+.014,.532,.378,.223,j+2,j===1?0x74432c:0x976642,false);
  yardBlock(g,x,z,.768,.462);
 }
 if(j===2){
  winterSled(g,-.438,-3.274);
  yardCrate(g,.429,.016,-3.179,.724,.473,.401,j,0x865130,true);
  yardBlock(g,.029,-3.178,1.599,.483);
 }
 if(j===5)yardPlant(g,-1.982,-3.553);
 if(j===6||j===12)yardShed(g,.063,-3.277,1.411,j===6?5:4,j,j===6?-1:1);
 if(j===7)sidePlot(g,j,-1.984,5.166,1.756,1);
 if(j===8)yardShovel(g,1.02,-3.302);
 if(j===9)sidePlot(g,j,2.222,5.281,1.814,-1);
 if(j===10)yardShed(g,.029,-3.218,1.15,4,j,0);
 if(j===17)sidePlot(g,j,1.754,4.827,1.454,-1);
}
