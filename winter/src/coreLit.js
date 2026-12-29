// 按用途区分涂漆小件和雪盖。灯色取自实体光源和场景遮挡，避免按街道坐标叠橙色条带。
function shadeSurface(mat){
 mat.onBeforeCompile=sh=>{
  prepareBounce(sh);
  Object.assign(sh.uniforms,{sources:nearestLight,powTree:gradeUniform,surfaceNoise:texset.snow_02_nor_gl,stonegrain:texset.dark_wooden_planks_diff});
  sh.vertexShader="varying vec3 elementPoint;\n"+sh.vertexShader.replace("#include <project_vertex>",`
    vec4 qSite=vec4(transformed,1.);
    #ifdef USE_INSTANCING
      qSite=instanceMatrix*qSite;
    #endif
    elementPoint=(modelMatrix*qSite).xyz;
    #include <project_vertex>
  `);
  sh.fragmentShader="varying vec3 elementPoint;uniform sampler2D surfaceNoise,stonegrain;uniform float powTree;uniform vec4 sources[6];\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
    vec3 P=elementPoint;
    vec3 E=normalize(cameraPosition-P);
    vec3 N=normalize(inverseTransformDirection(normal,viewMatrix));
    vec3 dye=diffuseColor.rgb;
    float fresh=smoothstep(.458,.81,dye.b)*smoothstep(.36,.7,dye.g);
    vec3 g=streetIrradiance(P+.18*N);
    float env=.28+.72*g.r;
    vec2 st=abs(N.y)>.68?P.xz:abs(N.z)>abs(N.x)?P.xy:P.zy;
    vec2 grain=texture2D(surfaceNoise,st*1.3).xy-.5;
    float fine=texture2D(stonegrain,st*.67).r;
    float nearSize=1.-smoothstep(18.,38.,length(P-cameraPosition));
    float grainMix=nearSize*mix(.37,.048,fresh);
    vec3 micro=mix(vec3(1.),vec3(.45+1.82*fine+.45*grain.x),grainMix);
    vec3 n=normalize(N+vec3(grain.x,.17*grain.x,grain.y)*(.41+.49*fresh));
    float rim=pow(1.-max(0.,dot(n,E)),4.);
    vec3 blue=mix(vec3(.083,.111,.171),vec3(.228,.349,.568),max(0.,.5+.5*n.y));
    vec3 mainDiffuse=.386*outgoingLight*vec3(.64,.79,1.)*env+blue*env*dye;
    vec3 bounce=vec3(1.,.48,.19)*(.063+g.y*.487)*dye;
    vec3 specular=vec3(.048,.096,.16)*rim*env*(1.-fresh*.73);
    for(int i=0;i<6;i++){
     vec3 v=sources[i].xyz-P;
     float rr=dot(v,v);
     vec3 L=normalize(v);
     float fall=sources[i].w/(.31+rr);
     float albedoLight=max(dot(n,L),0.);
     float s=pow(max(0.,dot(normalize(E+L),n)),mix(52.,116.,fresh));
     bounce+=vec3(1.,.55,.22)*fall*dye*(.035+albedoLight)*(.43+.57*smoothstep(.009,.163,g.y));
     specular+=vec3(1.,.586,.298)*s*fall*(.13+.18*rim)*(1.-.78*fresh);
    }
    float target=dot(P.xz,P.xz)+(P.y-3.)*(P.y-3.)*.3025;
    vec3 spill=dye*powTree*vec3(.968,.473,.148)*1.41/(1.+.31*target);
    if(abs(P.x)<56.&&abs(P.z)<56.&&P.y>-.6)outgoingLight=(mainDiffuse+bounce+spill)*micro+specular;
    else outgoingLight*=.85+.19*fine;
    #include <opaque_fragment>
  `);
 };
}
