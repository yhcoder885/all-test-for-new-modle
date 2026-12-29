   // 辐照度格从外侧半个体素采样，降低薄墙两面的串光。高光继续使用实际移动视线。
   vec3 sampled=streetIrradiance(P+N*.214);
   float access=clamp(.16+sampled.x*1.034,.16,1.);
   float indirect=sampled.y;
   float aloft=clamp(.44+.56*N.y,0.,1.);
   vec3 skyLight=mix(vec3(.088,.122,.209),vec3(.255,.359,.558),aloft);
   vec3 light=(skyLight*base+.27*outgoingLight)*(.35+.65*access);
   light+=min(1.44,indirect)*base*vec3(.61,.274,.094)*(.57+.33*N.y);
   light+=vec3(.037,.063,.128)*fr*(.38+.62*max(0.,N.y))*access;
   #if ROLE==2
     vec3 skyReflect=mix(vec3(.016,.015,.016),vec3(.17,.261,.412),smoothstep(-.39,.82,R.y));
     vec3 specCol=normalize(base+.012);
     light+=skyReflect*specCol*(.31+fr*.71)*access;
     vec3 litReflect=normalize(vec3(-.39,.72,-.517));
     float strip=pow(max(0.,dot(R,litReflect)),13.);
     light+=strip*vec3(.159,.162,.191)*(.45+specCol)*access;
   #endif
   float lampWeight=0.;
   for(int j=0;j<6;j++){
     vec3 L=lightsNear[j].xyz-P;
     float d=dot(L,L);
     L*=inversesqrt(d+.0001);
     float fall=lightsNear[j].w/(.61+d)*max(0.,1.-d*.018);
     float F=clamp(dot(N,L),0.,1.);
     float v=max(0.,dot(N,normalize(E+L)));
     float a2=rough*rough*rough*rough;
     float k=max(.003,v*v*(a2-1.)+1.);
     float D=min(52.,a2/(3.14159*k*k));
     vec3 spec=vec3(ss+fr*.26)*D;
     #if ROLE==2
       spec*=normalize(base+.002);
     #endif
     float vis=.244+.756*max(smoothstep(.018,.27,indirect),1.-smoothstep(0.,1.67,d));
     light+=vec3(1.,.552,.228)*fall*vis*(base*(.053+F*1.12)+spec*(.12+F));
     lampWeight+=fall;
   }
   for(int i=0;i<8;i++){
     vec3 D=win[i].xyz-P;vec4 F=dirWin[i];vec3 W=vec3(F.x,0.,F.y);
     float planeDist=dot(W,D);
     vec2 edge=vec2(dot(vec3(W.z,0.,-W.x),D),D.y);
     vec2 dd=max(abs(edge)-F.zw*.478,0.);
     float fall=win[i].w*exp(-2.71*length(dd)-2.03*abs(planeDist));
     vec3 L=normalize(D+W*.124);
     float glint=pow(max(0.,dot(N,normalize(L+E))),mix(105.,12.,rough));
     float fromInside=.19+.81*(1.-smoothstep(.08,.42,planeDist));
     vec3 reflected=base*(1.17*max(0.,dot(N,L))+.145)+.009+(.029+ss*.41)*glint;
     light+=vec3(1.,.453,.184)*fall*reflected*fromInside;
   }
   #if ROLE==1
     float wetCorner=1.-smoothstep(.16,1.17,P.y+.16*grain.y);
     light*=1.-wetCorner*.156;
     light+=vec3(.122,.151,.215)*fr*(.106+.64*wetCorner)*(1.-.651*rough);
   #endif
