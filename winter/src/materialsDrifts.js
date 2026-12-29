// 扶手和窗台上的薄积雪。沿极角连续，复用几组不同风向的外缘，底部压入木石而不露圆球腹。
const bankCache=[];
function snowGeo(i){
 if(bankCache[i])return bankCache[i];
 let g=new T.SphereGeometry(1,24,12),p=g.attributes.position;
 for(let j=0;j<p.count;j++){
  let x=p.getX(j),y=p.getY(j),z=p.getZ(j);
  let wind=.073*S(4.1*x+2.41*z+i)+.091*C(6.151*x-z*2.71+i*4.627)+.044*C(9.71*x+3.57*z+i*.78);
  let shift=.049*S(4.73*z+i*1.631)+.017*C(7.41*z-x+i);
  let lip=.942+.128*C(5.18*x+i*4.11)+.083*S(6.43*x-3*z+i);
  let top=.917*pow(max(0,y),.867)+.117*y*y;
  let cap=y<0?-.197+.145*(1+y):-.052+top*(.906+wind)+.027*C(11.1*x+4.34*z+i)*S(y*pi*.767);
  p.setXYZ(j,x*(.485+shift)+.029*y,cap,z*.487*lip+.041*y*C(i));
 }
 g.computeVertexNormals();
 return bankCache[i]=g;
}
// 门前露出石阶，铲拢的雪沿着墙脚成带状。靠门的雪受鞋底和扫帚挤压，不占住出入通道。
const sweptBanks=[];
function ploughBank(id){
 if(sweptBanks[id])return sweptBanks[id];
 const g=new T.PlaneGeometry(1,1,21,11),p=g.attributes.position;
 let d=id*1.722;
 for(let j=0;j<p.count;j++){
  let x=p.getX(j),v=.5-p.getY(j),u=.5+x;
  let edge=smooth(min(u,1-u)*6.34);
  let lobe=.156*S(x*10+d)+.064*C(x*24-d*.23)+.041*S(31*x+v*13.8);
  let radius=.68+lobe+.091*C(d+x*4.42);
  let f=v*radius-.071;
  let crest=.197+.11*lobe+.039*C(8*x-3.94*d);
  let bank=Math.exp(-((v-crest)**2)/.149)+.143*Math.exp(-((v-.569)**2)/.025);
  let ripple=.711+.114*C(15*x-9*v+.872*d)+.127*S(8.731*x+12*v-1.869*d)+.083*S(x*27.1+v*5.136)+.061*S(v*22.3+19.8*x+d);
  let pile=(.673*ripple+.29*bank+.127)*bank*(1.+lobe*.741+.214*C(4.1*x+d));
  let y=edge*pile-.11*(1-edge)-1.47*smooth((v-.59)/.41);
  y-=1.37*(1.-edge);
  p.setXYZ(j,x+.022*S(v*4.945+x*7.224+d),y,f);
 }
 g.computeVertexNormals();
 g.userData.streetDrift=true;
 return sweptBanks[id]=g;
}
function snowByWall(g,w,f,X,name){
 let id=townHouses.length;
 for(let k of [-1,1]){
  let u=1+((id*7+(k>0?3:0))%7);
  let span=w*.5-.528;
  let h=(name?.132:.19)+.046*C(12.648*id+k*1.691);
  // 至少压到现有地面基准以下 13 厘米，包括下铲的店口。
  part(g,ploughBank(u),snow,k*(w*.25+.37),-.012,f,span,h,name?.737:.891,0,0,0,streetDrift);
  if(id%3!==2){
   let x=k*w*.5;
   part(g,ploughBank((id+u)%7),snow,x,-.003,.411*S(X),4.929,.179+.048*S(k+id),.791,0,k*pi*.5,0,streetDrift);
  }
 }
}
// 合成版沿用场地实际的雪、石、脚印和照度贴图，避免墙脚的堆雪和路面出现颜色断层。
// 独立预览退回与窗槛一致的雪面程序。
const streetDrift=new T.MeshLambertMaterial();
streetDrift.onBeforeCompile=sh=>snowSkin.onBeforeCompile(sh);
function bindBankMaterial(ground){
 const mat=new T.ShaderMaterial({
  uniforms:ground.uniforms,
  vertexShader:`
   varying vec3 ws,coastNormal;
   void main(){
    vec4 p=modelMatrix*instanceMatrix*vec4(position,1.);
    ws=p.xyz;
    vec3 scale=vec3(dot(instanceMatrix[0].xyz,instanceMatrix[0].xyz),dot(instanceMatrix[1].xyz,instanceMatrix[1].xyz),dot(instanceMatrix[2].xyz,instanceMatrix[2].xyz));
    coastNormal=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*(normal/scale));
    gl_Position=projectionMatrix*viewMatrix*p;
   }`,
  fragmentShader:ground.fragmentShader.replace('vec3 N=normalize(vec3(face.x-slopes.x,1.,face.y-slopes.y));',`
   vec3 N=normalize(coastNormal+vec3(face.x,.092*granules.y,face.y));
  `)
 });
 world.traverse(m=>{
   if(m.material===streetDrift){m.material=mat;m.userData.streetDrift=true}
   if(m.userData.waySnow&&typeof shoreBody!=="undefined")m.material=shoreBody.material;
 });
}
