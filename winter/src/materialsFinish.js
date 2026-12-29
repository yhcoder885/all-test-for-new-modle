      "varying vec3 worldP,localP,faceDir,dims;varying vec2 cut;\n" +
      sh.vertexShader.replace("#include <beginnormal_vertex>",`
        #include <beginnormal_vertex>
        vec3 ds=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
        ${variant===2||variant>=5?"":"objectNormal*=ds;"}
      `).replace("#include <begin_vertex>",`
        #include <begin_vertex>
        dims=ds;
        ${variant===2||variant>=5?"":`
         float b=min(${[".012",".009",".003",".021",".0045"][variant]},min(min(ds.x,ds.y),ds.z)*.119);
         ${variant===1?"if(ds.z<.22)b=.000015;":""}
         transformed=(sign(position)*(.5*ds-b)+normal*b)/ds;
        `}
        localP=transformed*ds;
        faceDir=normal;
        vec3 center=instanceMatrix[3].xyz;
        cut=fract(vec2(dot(center,vec3(.472,.769,.351)),dot(center,vec3(1.043,.316,-.589))));
        if(uv.x< -10.)cut=uv;
        worldP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
       `);
    sh.fragmentShader =
      `varying vec3 worldP,localP,faceDir,dims;
   varying vec2 cut;
   uniform vec4 lightsNear[6],win[8],dirWin[8];uniform sampler2D tColor,tNormal,tDepth,tRough,glazeMap,gritMap;
   #define ROLE ${role}
   #define COAT ${variant}
   ` +
      sh.fragmentShader.replace(
        "#include <opaque_fragment>",
        `
   vec3 P=worldP;
   vec3 N=normalize(inverseTransformDirection(normal,viewMatrix));
   vec3 E=normalize(cameraPosition-P);
   float distanceP=length(cameraPosition-P);
   vec3 axis=abs(faceDir);
   vec2 st=axis.y>.52?localP.xz:(axis.x>.52?localP.zy:localP.xy);
   vec2 coord=st;
   vec3 rimD=max(.5*dims-abs(localP),0.);
   float edgeDist=min(max(rimD.x,rimD.y),min(max(rimD.y,rimD.z),max(rimD.z,rimD.x)));
   #if COAT==10
     vec3 oakUnit=localP/dims;
     coord=(axis.y>.812?localP.xz*2.41:vec2(localP.y*.762,(localP.x+.84*localP.z)*3.07))+cut;
   #elif ROLE==0
     // 旋转切口跟随长轴，端部环纹沿相应短轴接续。每根木料独立取样。
     float endBoard=0.;
     if(dims.x>=max(dims.y,dims.z)){endBoard=axis.x;}
     else if(dims.y>=dims.z){endBoard=axis.y;coord=st.yx;}
     else {endBoard=axis.z;coord=axis.y>.52?st.yx:st;}
     coord=coord*vec2(.44,1.18)+cut;
   #elif ROLE==1
     // 错缝在同一层标高连续，沿立面宽度按 236×83 mm 左右的面砖校准。
     vec2 plane=abs(N.z)>abs(N.x)?P.xy:P.zy;
     #if COAT==7
       float radius=length(P.xz)-33.;
       float radialAngle=atan(radius,max(.0,P.y-3.118));
       float opened=P.y>3.118?radialAngle*2.297:sign(radius)*(3.608+3.118-P.y);
       plane=vec2(atan(P.x,P.z)*33.,abs(radius)>2.858?P.y:opened);
     #endif
     coord=plane*vec2(.847,.862);
     if(distanceP<4.3){
       vec2 B=vec2(abs(N.z)>abs(N.x)?E.x:E.z,E.y)/max(.28,abs(dot(E,N)));
       vec2 shiftB=.009*B*(1.-smoothstep(2.65,4.3,distanceP));
       vec2 st0=coord+shiftB*.39;
       for(int i=0;i<6;i++){float u=(float(i)+.5)/6.;float dh=1.-texture2D(tDepth,st0).r;if(u<dh)st0-=shiftB/6.;}
       coord=st0;
     }
   #elif ROLE==2
     // 氧化斑固定在工件坐标上，列车行驶时不会逆向滑动。
     #if COAT==8
       float polar=atan(localP.x,localP.z)*.1591549431;
       coord=vec2(polar*4.,localP.y*2.947+length(localP.xz)*.637)+cut;
       if(abs(N.y)>.68)coord=localP.xz*3.271+cut;
     #else
       coord=vec2(localP.x+.661*localP.z,localP.y)*2.159+cut;
       if(axis.y>.69)coord=localP.xz*2.271+cut;
     #endif
     #if COAT==2
       if(cut.x< -10.)coord=vec2(localP.x+.62*localP.z,localP.y-.18*localP.z)*16.31;
     #endif
   #else
     coord=st*1.34+cut;
   #endif
   vec3 dxP=dFdx(P),dyP=dFdy(P);
   vec2 dxT=dFdx(coord),dyT=dFdy(coord);
   #if COAT==8 && __VERSION__>=300
     // 铸铁桶身转一周刚好四个周期。跨过 atan 的分支点时，纹素足迹按最短差计算。
     dxT.x-=4.*floor(.5+.25*dxT.x);
     dyT.x-=4.*floor(.5+.25*dyT.x);
     vec3 albedo=textureGrad(tColor,coord,dxT,dyT).rgb;
     vec3 grain=textureGrad(tNormal,coord,dxT,dyT).rgb*2.-1.;
     vec2 fine=textureGrad(gritMap,coord*4.75,dxT*4.75,dyT*4.75).rg-.576;
   #else
     vec3 albedo=texture2D(tColor,coord).rgb;
     vec3 grain=texture2D(tNormal,coord).rgb*2.-1.;
     vec2 fine=texture2D(gritMap,coord*4.63).rg-.576;
   #endif
   vec3 T1=cross(dyP,N),T2=cross(N,dxP);
   vec3 tx=T1*dxT.x+T2*dyT.x,ty=T1*dxT.y+T2*dyT.y;
   float res=inversesqrt(max(1e-19,max(dot(tx,tx),dot(ty,ty))));
   vec3 perturbed=(tx*(grain.x+.27*fine.x)+ty*(grain.y+.27*fine.y))*res;
   vec3 base=diffuseColor.rgb;
   float rough=.59,ss=.058;
   #if COAT==10
     // 带皮短柴。横切面的锯痕、树心偏移及劈口由每根的长轴和落点决定。
     vec2 q=oakUnit.xz+.179*(cut-.5);
     float r=length(q)+.023*grain.y;
     float rings=sin(62.*r+1.56*sin(19.*r)+1.94*grain.x);
     float tooth=sin(313.*q.x+5.1*q.y+.39*grain.g);
     float cutLine=abs(dot(q,vec2(1.,.376-.849*cut.y))+.039*grain.y);
     float saw=1.-smoothstep(.004,.041,cutLine);
     vec3 face=mix(vec3(.347,.176,.071),vec3(.608,.392,.199),cut.x);
     face*=.836+.114*rings*(1.-smoothstep(.013,.064,fwidth(r)))+.042*tooth*(1.-smoothstep(.004,.018,fwidth(q.x)))+.331*grain.x;
     face*=1.-.78*saw*smoothstep(.153,.528,r);
     float cambium=smoothstep(.824,.989,length(oakUnit.xz)+.086*grain.g);
     float bark=.661+.827*albedo.r+.26*grain.x+.371*fine.y;
     base=mix(base*bark,face,(1.-cambium)*smoothstep(.78,.94,axis.y));
     N=normalize(N+perturbed*mix(.681,.168,axis.y));ss=.024;rough=.789;
   #elif COAT==9
     float wear=texture2D(glazeMap,st*2.43+cut).r-.697;
     vec2 crease=texture2D(gritMap,st*18.47).rg-.54;
     float rubbed=smoothstep(.14,.446,wear*1.63+.83*grain.x+.496*crease.x);
     base*=.918+2.42*wear+.539*fine.x;
     base=mix(base,vec3(.421,.212,.097),.318*rubbed);
     N=normalize(N+.411*perturbed+.192*vec3(crease,0.));
     rough=.484-.108*rubbed;ss=.092;
   #elif ROLE==0
     float painted=smoothstep(.42,1.,max(base.g,base.b)/(base.r+.013));
     float fiber=dot(albedo,vec3(.53,.34,.13));
     float detail=texture2D(tColor,coord*vec2(1.76,3.4)+cut.yx).r;
     float pore=smoothstep(.14,.27,fiber+fine.y*.066);
     float edge=1.-smoothstep(.003,.018,edgeDist);
     float ringD=length(st*vec2(1.,1.19)+cut*.12+.035*albedo.gr);
     float endG=cos(368.*ringD+2.*sin(ringD*147.)+2.3*grain.y)*(1.-smoothstep(.003,.013,fwidth(ringD)));
     base*=mix(.291+2.23*fiber,.704+.96*fiber,painted)*(.724+.622*detail);
     base*=mix(.8+.2*pore,.78+.19*endG+.44*detail,smoothstep(.28,.89,endBoard));
     base=mix(base,vec3(.46,.218,.093),(.048+.31*edge)*smoothstep(.352,.615,fiber+fine.y*.42));
     base*=.78+.22*smoothstep(.17,.52,P.y);
     rough=clamp(.59-.24*fiber-.084*edge+.11*grain.y-.037*painted,.28,.69);ss=.053;
     N=normalize(N+perturbed*(1.21-.43*painted));
   #elif ROLE==1
     float height=texture2D(tDepth,coord).r;
     vec2 pores=texture2D(gritMap,coord*8.37).rg-.576;
     float lime=smoothstep(.51,.657,albedo.g)*(1.-smoothstep(.42,.63,height));
     float damp=1.-smoothstep(.21,1.26,P.y+.16*grain.g+.19*pores.x);
     // 每面墙沿砌筑层叠加独立的窑色、粉刷和修补，保持原有高度图的砖缝。
     vec2 cell=coord*vec2(5.,14.);
     float row=floor(cell.y);
     cell.x+=.5*mod(row,2.);
     vec2 unit=fract(cell);
     vec2 blockID=floor(cell);
     float kiln=fract(sin(dot(blockID,vec2(1.02,37.188)))*817.123);
     float scuff=smoothstep(.08,.64,texture2D(glazeMap,coord*.572).r+albedo.g-.699);
     float limewash=smoothstep(.29,.72,base.g/(base.r+.043));
     float salts=smoothstep(.64,.773,texture2D(glazeMap,coord*3.71).r+.12*fine.y);
     float tone=texture2D(tColor,coord.yx*.243+vec2(.12,.83)).r;
     vec3 clay=mix(albedo,vec3(dot(vec3(.62,.23,.15),albedo)),.27+.61*limewash);
     base=(base*.647+vec3(.084,.07,.058))*pow(clay,vec3(1.802))*3.053;
     base*=.887+.142*kiln+.285*scuff+.176*(tone-.48);
     base=mix(base,vec3(.463,.394,.295),limewash*(.094+.14*scuff));
     base=mix(base,vec3(.337,.254,.205),salts*(.11+.145*damp)*(.527+.473*scuff));
     base=mix(base,vec3(.314,.261,.223),lime*.67);
     float mortar=smoothstep(.18,.54,height);
     base*=(.47+.59*mortar)*(.71+.67*texture2D(tColor,coord*3.73).r+.23*pores.x);
     base*=(1.-damp*.31)*(.813+.409*texture2D(tColor,coord*.231).r);
     N=normalize(N+perturbed*1.23+vec3(pores.x,pores.y,pores.x)*.389);
     rough=clamp(texture2D(tRough,coord).r+.096+.09*lime-.19*damp,.33,.91);
     #if COAT==7
       float soot=1.-smoothstep(.22,2.358,abs(radius)+.377*grain.x);
       float fall=1.-smoothstep(.119,.183,abs(atan(P.x,P.z)+1.185));
       base*=1.-.541*soot-.214*fall;
     #endif
     ss=.032+.045*damp;
   #elif ROLE==2
     float copper=smoothstep(.03,.347,base.r-base.b);
     float corrosion=1.-smoothstep(.035,.446,P.y+.081*grain.y);
     float patina=clamp(.57+5.3*(albedo.g-.646)+.594*fine.y-.232*corrosion,0.,1.);
     #if COAT==8 && __VERSION__>=300
       float speck=textureGrad(glazeMap,coord*2.,dxT*2.,dyT*2.).r-.649;
     #else
       float speck=texture2D(glazeMap,coord*1.95).r-.649;
     #endif
     float touch=smoothstep(.75,.93,patina+speck*.68);
     float turning=.5+.5*cos(432.*localP.y+.4*grain.x);
     #if COAT==8
       float fluting=.5+.5*cos(75.39822*polar);
       float fluteEnd=smoothstep(.217,.278,localP.y)*(1.-smoothstep(.492,.563,localP.y));
       patina=.54+(patina-.5)*.741;
       base*=.93+.14*fluting*fluteEnd;
     #endif
     base*=.466+.741*patina+1.16*speck;
     float brassShine=.08*turning+.041*touch;
     base+=brassShine*copper*vec3(.644,.412,.228);
     base=mix(base,vec3(.072,.102,.081),.291*copper*(1.-smoothstep(.24,.43,patina)));
     base=mix(base,vec3(.094,.037,.011),(.226+.482*corrosion)*(1.-copper)*(1.-smoothstep(.08,.31,patina)));
     rough=clamp(.459-.133*copper+.524*speck-.139*touch+.087*corrosion,.23,.64);
     ss=.291+.33*copper;
     N=normalize(N+perturbed*(.497-.221*copper));
     #if COAT==2
       if(cut.x< -10.){
         float touch=cut.y;
         float grit=texture2D(gritMap,coord*2.61).g-.54;
         float recess=1.-smoothstep(.083,.219,touch);
         float outer=1.-smoothstep(.0013,.0044,abs(abs(localP.x)-.018));
         float pit=smoothstep(.22,.706,.21+2.71*grit+1.327*speck+.279*recess-.281*touch);
         float polish=clamp(.78*touch+.29*outer-pit*.344+.079*speck,.011,1.);
         float brushed=sin(4101.*localP.z+3.683*grain.y+.723*fine.x);
         float roll=.879+.127*brushed*(1.-smoothstep(.0006,.0021,fwidth(localP.z)));
         base=vec3(.434,.236,.077)*(.476+.681*touch+.267*polish+1.067*speck)*roll;
         base=mix(base,vec3(.048,.077,.059),.781*pit);
         base*=1.-.91*recess;
         rough=.435-.299*polish+.142*pit;
         ss=(.297+.638*polish)*(1.-.743*recess);
         N=normalize(N+perturbed*(.076+.137*pit));
       }
     #endif
   #else
     float damp=1.-smoothstep(.09,.6,P.y+.12*grain.y);
     vec2 rock=texture2D(tNormal,coord*.28).rg-.576;
     base=base*(.322+.96*albedo.r+.28*fine.x+.39*rock.y)*(.994-damp*.39);
     rough=.771-.28*damp;
     N=normalize(N+perturbed*.81);
   #endif
