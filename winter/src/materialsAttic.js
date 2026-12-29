// 独立制作阁楼前后两扇拱窗。连通的直墙洞穿山墙，后墙和两侧壁向里收口。
// 透过扇格能看到有进深的存物空间和照明，不向主橱窗的动态反射池添加纹理。
const loftPaint=new T.MeshLambertMaterial();
loftPaint.onBeforeCompile=sh=>{
 sh.uniforms.pineBoards=texset.wood_table_diff;
 sh.vertexShader="varying vec2 stA;\n"+sh.vertexShader.replace("#include <begin_vertex>","#include <begin_vertex>\n stA=vec2(position.x,position.y)+.317*instanceMatrix[3].xy;");
 sh.fragmentShader="varying vec2 stA;uniform sampler2D pineBoards;\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
  float shade=.771+.248*max(0.,dot(normal,normalize(vec3(.48,.97,.19))));
  vec3 lamp=vec3(1.217,.501,.225)*diffuseColor.rgb*shade;
  outgoingLight=(lamp+outgoingLight*.22)*(.609+texture2D(pineBoards,stA).r*.737);
  #include <opaque_fragment>
 `);
};
const loftArch=new T.TorusGeometry(.434,.047,7,23,pi);
const lozengeStock=new T.TorusGeometry(1,.079,5,16);
const loftFrame=new T.CylinderGeometry(1,1,1,12);
function atticHole(shape){
 const cut=new T.Path();
 cut.moveTo(-.411,.266);cut.lineTo(-.411,1.084);
 cut.absarc(0,1.084,.411,pi,0,true);
 cut.lineTo(.411,.266);cut.lineTo(-.411,.266);cut.closePath();
 shape.holes.push(cut);
}
function loftFit(g,w,h,X,name){
 const phase=townHouses.length;
 const paint=name?housePaint[name][0]:[0x45503e,0x5e3b2b,0x6f2924][phase%3];
 const rafter=0x67432c;
 for(let side of [-1,1]){
  let f=side*2.804;
  let litRoom=side===1?(!!name||phase%4!==0):(phase%3===1);
  let boarded=!litRoom&&(phase%2===0||side<0);
  // 立梃承托拱环。中间的屋脊梁压在过梁上方，避免横穿窗洞。
  part(g,loftArch,0x8e623d,0,h+1.082,f,1,1,1,0,0,0,castMetal);
  beam(g,0x734227,0,h+.246,f,.993,.106,.332);
  beam(g,paint,0,h+1.081,f,.839,.067,.122);
  beam(g,paint,0,h+.879,f,.059,1.171,.097);
  beam(g,paint,0,h+.647,f,.847,.047,.089);
  for(let k of [-1,1]){
   beam(g,0x754d2d,.437*k,h+.652,f,.089,.865,.167);
   beam(g,0x6f3e24,.147*k,h+1.228,f,.034,.392,.067,0,0,-k*.714);
   beam(g,rafter,k*.432,h+.877,f-.561*side,.096,1.445,1.11);
  }
  beam(g,0x573023,0,h+.22,f-.56*side,1.009,.098,1.19);
  beam(g,0x5d331e,0,h+1.559,f-.541*side,1.013,.078,1.186);
  let caseWood=litRoom?loftPaint:lit;
  part(g,box,litRoom?0x875538:0x34241e,0,h+.901,f-side*1.083,1.035,1.403,.118,0,0,0,caseWood);
  if(!boarded){
   part(g,box,0x74401f,0,h+.648,f-.821*side,.809,.073,.317,0,0,0,caseWood);
   for(let i=-2;i<=3;i++){
    const c=[0x60412c,0x375245,0x2d3736,0x492a1b,0x984526,0x705635][i+2];
    const size=.147+.145*abs(S(phase+.97*i));
    part(g,box,c,i*.113,h+.689+size*.5,f-.86*side,.106,size,.205,0,0,0,caseWood);
   }
   part(g,vessel,0x794530,.118,h+.394,f-.389*side,.097,.27,.097,0,0,0,caseWood);
   if(litRoom){
    Y(g,bronze,.162,h+1.516,f-.59*side,.041,.043,loftFrame,castMetal);
    Y(g,bronze,.162,h+1.359,f-.59*side,.008,.383,loftFrame,castMetal);
    part(g,shadeGeo,0xd88e49,.162,h+1.177,f-.59*side,.132,.105,.131,0,0,0,caseWood);
    part(g,ceramic,0xffcd7b,.162,h+1.097,f-.59*side,.047,.059,.047,0,0,0,bright);
   }
  }else for(let i=0;i<10;i++)beam(g,0x614129,0,h+.333+.082*i,f-side*.091,.821,.029,.152,.52*side);
  capSnow(g,.099*S(X*4),h+.294,f+.089*side,.725,.204,.083,X+side);
  let decor=name==="CAFÉ"||name==="BAKERY"||name==="POST"||phase%3===1;
  for(let k of [-1,1]){
   if(decor&&side>0)timberShutter(g,k*.724,h+.677,f+.081,.382,.807,paint);
   for(let j=1;j<=3;j++){
    const u=1.217+.443*j,ht=.92*(w*.5-u)-.054;
    if(ht<.163)continue;
    beam(g,rafter,k*u,h+ht*.5,f,.089,ht,.104);
   }
  }
 }
}
function timberShutter(g,x,y,z,w,h,c){
 beam(g,c,x,y,z,w,h,.041);
 for(let k of [-1,1]){
  beam(g,0x472d21,x+k*(w*.5-.024),y,z+.026,.045,h+.015,.035);
  beam(g,0x653f2b,x,y+k*(h*.5-.051),z+.028,w-.076,.092,.041);
 }
 for(let j=0;j<7;j++)beam(g,c,x,y+(j-3)*h*.108,z+.043,w-.079,h*.071,.041,.481);
}
