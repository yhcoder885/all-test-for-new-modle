// 两口钟有朝外和朝内的不同铸面，钟口翻唇后返回钟膛，不依赖双面着色。
const chimeBronze=new T.MeshLambertMaterial();
const hammerPose={value:new T.Vector4()};
chimeBronze.onBeforeCompile=sh=>{
 Object.assign(sh.uniforms,{oldCopper:texset.snow_02_diff,castPits:texset.snow_02_nor_gl,bulbs:nearestLight,hammerPose});
 sh.vertexShader="varying vec3 shellP,bellP;varying float interiorShade;varying vec2 casting;\n"+sh.vertexShader
  .replace("#include <begin_vertex>",`
   #include <begin_vertex>
   casting=uv;
   shellP=position;
   bellP=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
   interiorShade=(dot(normal.xz,position.xz)<-.007)?1.:0.;`);
 sh.fragmentShader="uniform sampler2D oldCopper,castPits;uniform vec4 bulbs[6],hammerPose;varying vec3 shellP,bellP;varying float interiorShade;varying vec2 casting;\n"+sh.fragmentShader
 .replace("#include <opaque_fragment>",`
  vec3 N=normalize(inverseTransformDirection(normal,viewMatrix));
  vec3 E=normalize(cameraPosition-bellP);
  float axis=-shellP.y*(bellP.y>8.?.716:1.408);
  float t=atan(shellP.z,shellP.x)*.159154943;
  vec2 st=vec2(t*5.,axis*1.614);
  bool hammer=casting.x>1.2;
  if(hammer)st=casting*vec2(3.,1.56);
  float patina=texture2D(oldCopper,st).r-.674;
  vec3 relief=texture2D(castPits,st*2.).xyz-.57;
  float brightLip=smoothstep(.864,.997,axis);
  float groove=min(abs(axis-.256),min(abs(axis-.326),abs(axis-.823)));
  float rule=1.-smoothstep(.006,.011,groove);
  float stamp=abs(fract(t*32.)-.5)*.04; 
  float bevel=1.-smoothstep(.002,.004,abs(abs(axis-.289)-stamp));
  float fresh=hammer?.78+.19*smoothstep(.812,.956,abs(shellP.x)):.91+.15*rule+.174*brightLip-.217*bevel;
  N=normalize(N+relief*.078);
  vec3 R=reflect(-E,N);
  vec3 coat=vec3(.338,.174,.071)*fresh*(.795+.591*patina+.172*relief.x);
  coat=mix(coat,vec3(.067,.062,.036),.691*(1.-smoothstep(-.211,.064,patina+relief.y*.17)));
  vec3 shine=vec3(.178,.144,.092)*smoothstep(-.493,.861,R.y);
  shine+=vec3(.21,.143,.064)*exp(-19.*abs(R.y-.14));
  shine+=vec3(.122,.11,.088)*pow(1.-abs(dot(N,E)),3.);
  vec3 finish=outgoingLight*.219+coat*.463+shine*(.84+relief.g*.314);
  for(int i=0;i<6;i++){
   vec3 d=bulbs[i].xyz-bellP;
   float light=bulbs[i].w/(1.56+dot(d,d));
   vec3 L=normalize(d);
   float hot=pow(max(0.,dot(L,R)),38.);
   finish+=vec3(1.,.629,.241)*light*(coat*(.381+.64*max(0.,dot(N,L)))+hot*.866);
  }
  vec2 pos=bellP.y>8.?hammerPose.zw:hammerPose.xy;
  float r=bellP.y>8.?.167:.082;
  float gap=length(shellP-vec3(pos,0.))/r-1.;
  float near=1.-smoothstep(-.013,.703,gap);
  finish*=.28+.72*smoothstep(.09,.32,axis);
  outgoingLight=finish*(1.-.807*interiorShade)*(1.-.821*near*interiorShade);
  if(hammer){
   float shadow=.28+.24*max(0.,N.y)+.33*smoothstep(.22,.83,shellP.y);
   float reflected=exp(-54.*abs(R.y-.18))+.37*exp(-76.*abs(R.z+.26));
   outgoingLight=(coat*(.527+.35*patina)+shine*.411+vec3(.206,.113,.048)*reflected)*(1.-shadow);
  }
  #include <opaque_fragment>`);
};
