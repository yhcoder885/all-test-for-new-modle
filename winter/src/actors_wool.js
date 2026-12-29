// 这里绘制毛线、皮具与金属件。UV.x 的保留整数区分薄围巾、毛线、漆面、毛皮、鞋带和扣环。
const scarfTime={value:0};
personMat.onBeforeCompile=sh=>{
 const bounce=typeof prepareBounce==='function';
 if(bounce)prepareBounce(sh);
 Object.assign(sh.uniforms,{linenTex:texset.snow_02_diff,glimmer:glowNear,lanterns:nearestLight,scarfTime,hearth:cafePower});
 sh.vertexShader=`
 varying vec3 stitchPos,coatWorld;
 varying float item;
 uniform float scarfTime;
 `+sh.vertexShader.replace('#include <begin_vertex>',`
   #include <begin_vertex>
   stitchPos=position;
   item=uv.x;
   if(item>6.9&&item<7.1){
     float d=smoothstep(.006,.334,.494-position.y);
     float u=scarfTime*2.33+instanceMatrix[3].x*.67+.55*instanceMatrix[3].z;
     transformed.z+=d*(.019+.016*sin(u+d)+.008*sin(3.*u-2.*d));
     transformed.x+=.015*d*sin(u*.84+d);
   }
   coatWorld=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
 `);
 sh.fragmentShader=`
 varying vec3 stitchPos,coatWorld;
 varying float item;
 uniform float hearth,scarfTime;
 uniform sampler2D linenTex;
 uniform vec4 glimmer[8],lanterns[6];
 `+sh.fragmentShader.replace('#include <color_fragment>',`
 #include <color_fragment>
 vec3 p=stitchPos;
 vec2 wool=vec2(p.x+.525*p.z,p.y+.231*p.z);
 float lint=texture2D(linenTex,wool*3.46).r;
 float closeUp=1.-smoothstep(.001,.006,length(fwidth(wool)));
 bool knit=item>4.5&&item<7.5;
 bool metal=item>8.5&&item<9.5;
 bool hide=item>9.5&&item<10.5;
 bool tackBand=item>17.95&&item<19.05;
 bool calf=item>10.5&&item<11.5||tackBand;
 bool lacquer=item>11.5&&item<12.5;
 bool cocoa=item>15.5&&item<16.5;
 bool enamel=item>16.6&&item<17.5;
 if(knit){
   float stitch=.71+.53*lint+.13*closeUp*cos(1041.*wool.x+1.8*cos(wool.y*1258.));
   float twist=cos(wool.y*1858.+2.55*sin(1149.*wool.x));
   diffuseColor.rgb*=stitch*(1.+.102*twist*closeUp);
   if(item>5.06&&item<5.17){
     float a=atan(p.x,p.z/.91);
     float h=p.y-.0024*sin(3.*a+.366)+.0013*cos(6.*a);
     float rib=sin(59.*a+.221*sin(h*519.));
     float row=sin(1124.*h+.893*rib);
     float fine=1.-smoothstep(.0008,.0038,length(fwidth(vec2(.041*a,h))));
     float line=1.-smoothstep(.00081,.00182,abs(abs(h+.233)-.018));
     diffuseColor.rgb*=1.+fine*(.23*rib+.124*row);
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.166,.124,.081),line*(.593+.147*row*fine));
   }
   if(item>5.24&&item<5.39){
     // 反针罗口压着一窄条套色菱纹。经线沿衣领圆周走，远处逐渐合为色块。
     float a=atan(p.x,p.z);
     float u=3.1831*a;
     float h=p.y+.011*cos(a)+.013*cos(a+.508)-.007*sin(3.*a+3.);
     float fine=1.-smoothstep(.001,.006,length(fwidth(vec2(u*.025,h))));
     float ribs=sin(112.*a+4.3*sin(h*243.));
     diffuseColor.rgb*=1.+.126*ribs*fine;
     float grid=abs(fract(u+.5)-.5)+abs(h-.536)*18.;
     float motif=1.-smoothstep(.038,.101,abs(grid-.313));
     motif+=1.-smoothstep(.043,.102,grid);
     float edge=1.-smoothstep(.0011,.0024,abs(abs(h-.536)-.02));
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.255,.159,.084)*stitch,.71*fine*min(1.,motif+edge));
   }
   if(item>6.5){
     float brocade=sin(wool.x*194.)*.53+cos(wool.x*78.+wool.y*62.)*.421;
     float threads=sin((p.y-.183)*198.)*(1.-smoothstep(.008,.042,abs(p.y-.166)));
     diffuseColor.rgb*=1.+.057*closeUp*brocade+.33*threads;
   }
   if(item>5.5&&item<6.5){
     float band=p.y-.027*normalize(vec2(p.x,p.z+.012)).y;
     float hem=1.-smoothstep(.004,.006,abs(band-.012));
     float loops=cos(159.*atan(p.x,p.z+.012)+2.3*sin(p.y*1171.));
     diffuseColor.rgb*=1.+.071*loops*hem*closeUp;
     float twill=sin(195.*atan(p.x,p.z+.011))+sin(221.*atan(p.x,p.z+.011));
     diffuseColor.rgb*=1.+closeUp*.052*twill;
     float frost=smoothstep(.031,.13,p.y)*smoothstep(.621,.821,lint);
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.647,.721,.89),.824*frost);
   }
 }else if(item>12.5&&item<13.5){
   // 角梁脊纹，低处的硬角鞘棕黑，接近角尖是浅而平滑的骨质。
   vec2 groove=vec2(p.x+p.z*.451,p.y-.468*p.z);
   float ridges=texture2D(linenTex,groove*vec2(21.,2.)).r;
   float line=sin(423.*groove.x+32.*ridges+.97*groove.y);
   diffuseColor.rgb*=(.738+.468*ridges)*(1.+.129*line*closeUp);
   diffuseColor.rgb*=.633+.572*smoothstep(.099,.536,p.y);
 }else if(item>13.5&&item<14.5){
   vec2 woodUV=vec2(p.x*.416,p.z*3.817+1.93*p.y+.043*cos(3.29*p.x));
   float plank=texture2D(linenTex,woodUV).r;
   float thread=sin(143.*woodUV.y+6.*plank+.917*sin(6.*woodUV.x));
   float band=smoothstep(.198,.381,length(fwidth(woodUV))*38.);
   diffuseColor.rgb*=(.673+.591*plank)*(1.+.128*thread*(1.-band));
   float strut=1.-smoothstep(.066,.151,abs(abs(p.x)-.68));
   diffuseColor.rgb*=1.-.41*strut*(1.-smoothstep(-.449,-.411,p.y));
 }else if(item>14.5&&item<15.5){
   // 格毯的经、纬色带和窄金线。随投影缩小时先滤掉细密斜纹。
   float v=p.y+1.43*p.x;
   vec2 weaveUV=vec2(p.z,v)*11.;
   vec2 cell=abs(fract(weaveUV+.5)-.5);
   float fine=1.-smoothstep(.124,.29,length(fwidth(weaveUV)));
   float wide=1.-smoothstep(.131,.184,min(cell.x,cell.y));
   float selvedge=1.-smoothstep(.019,.048,min(abs(cell.x-.287),abs(cell.y-.287)));
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.219,.044,.027),.773*wide);
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.413,.251,.129),.686*fine*selvedge);
   diffuseColor.rgb*=.644+.623*lint+.084*closeUp*sin(1561.*(p.y-p.z));
 }else if(cocoa){
   // 热可可中的奶油旋涡在杯内平面上连续采样。中心不使用极角，避免放射形纹缝。
   vec2 cup=p.xz*17.48;
   float r=length(cup),haze=texture2D(linenTex,cup*.53+.4).r-.42;
   float a=4.88*r+.513*haze+.89+.041*sin(2.14*scarfTime);
   float cu=cos(a),su=sin(a);
   vec2 q=mat2(cu,-su,su,cu)*cup;
   float drift=texture2D(linenTex,q*.924).r-.41;
   q.y+=.063*haze+.041*drift+.069*sin(q.x*7.+2.*r);
   float curl=q.y+.162-.185*q.x*q.x;
   float rim=smoothstep(.76,.95,r);
   float wake=abs(curl+.124);
   float lobe=abs(curl);
   float eddy=1.-smoothstep(.011,.094,lobe);
   eddy*=smoothstep(-.536,.076,q.x)*(1.-smoothstep(.72,.924,r));
   eddy+=.436*(1.-smoothstep(.006,.041,wake))*smoothstep(.124,.431,r)*(1.-smoothstep(.635,.84,r));
   eddy+=.383*(1.-smoothstep(.016,.082,abs(curl-.15)))*(1.-smoothstep(.27,.63,r));
   float fine=texture2D(linenTex,q*3.78).r;
   float foam=smoothstep(.834,.94,r+.149*drift+.083*haze);
   float crest=foam*(1.-smoothstep(.903,.995,r));
   vec3 brew=vec3(.081,.026,.012)*(.893+.57*haze+.472*drift+.313*fine);
   vec3 milk=vec3(.586,.329,.162)*(.761+.67*fine);
   float dyeFlow=clamp(.81*eddy+.693*crest+.21*rim+.022,0.,.92);
   diffuseColor.rgb=mix(brew,milk,dyeFlow)*(1.-.412*smoothstep(.922,1.,r));
 }else if(enamel){
   float h=p.y;
   float r=length(p.xz);
   float speck=texture2D(linenTex,wool*39.).r;
   diffuseColor.rgb*=.941+.123*speck+.021*lint;
   if(item<17.09){
     // 杯腹的双枝为釉下青。用每个像素的足迹过滤细叶，在唇边内壁止住纹样。
     float a=atan(p.z,p.x+1.e-8);
     float f=.63661977*a;
     float u=(fract(f)-.5)*.098;
     float y=h-.054+.00033*speck;
     float ease=abs(u+.00217)+.134*y;
     float v=y-.422*ease-4.7*ease*ease;
     float fw=max(.00039,length(fwidth(vec2(h,r*a))));
     float stem=1.-smoothstep(.00022,.00049+fw,abs(v));
     float joint=abs(fract(ease*171.+.217)-.5)-.16;
     float axis=abs(fract((ease-.406*abs(v))*171.+.217)-.5);
     vec2 leaf=vec2((abs(v)-.004)*235.,axis*4.33);
     float stroke=1.-smoothstep(.717,1.+fw*219.,length(leaf));
     float d=stem+.87*stroke+.382*(1.-smoothstep(.001,.002+fw,length(vec2(u+.00217,y))));
     float edges=smoothstep(.057,.059,r)*(1.-smoothstep(.023,.029,ease));
     edges*=1.-smoothstep(.00147,.0051,fw);
     vec3 pine=mix(vec3(.036,.116,.092),vec3(.103,.152,.105),clamp(.21+joint+lint,0.,1.));
     diffuseColor.rgb=mix(diffuseColor.rgb,pine,clamp(d*edges*.871,0.,1.));
     diffuseColor.rgb*=.548+.452*smoothstep(.001,.031,h);
     diffuseColor.rgb*=.695+.305*smoothstep(.097,.121,h+.022*smoothstep(.057,.061,r));
   }else{
     float grip=length((p-vec3(.087,.104,-.001))*vec3(.61,1.,.63));
     diffuseColor.rgb*=.638+.362*smoothstep(.003,.018,grip);
   }
 }else if(lacquer){
   float knot=texture2D(linenTex,vec2(p.x*.47+p.z*.44,p.y*3.51+.021*sin(p.x*9.))).r;
   float vein=cos(247.*p.y+12.*knot+4.*sin(2.41*p.x+1.81*p.z));
   diffuseColor.rgb*=.911+.173*knot+.067*vein*closeUp;
 }else if(calf){
   float grain=texture2D(linenTex,wool*24.).r;
   diffuseColor.rgb*=.758+.54*grain;
   if(tackBand){
     // 皮带上的细金边直接积分到皮面，消除细管与皮带互相穿插时的亮暗断点。
     float span=abs(item-18.5)*2.;
     float delta=abs(span-.692);
     float width=max(.008,2.*fwidth(item));
     float fraction=clamp((.051-delta)/width+.5,0.,min(1.,.102/width));
     float glow=.739+.369*grain;
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.497,.311,.126)*glow,.872*fraction);
   }
 }else{
   diffuseColor.rgb*=.909+.173*lint;
 }
 `).replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   roughnessFactor=cocoa?.268:enamel?.313:knit?.932:metal?.241:calf?.557:lacquer?.43:hide?.897:.721;
 `).replace('#include <opaque_fragment>',`
   vec3 N=inverseTransformDirection(normal,viewMatrix);
   vec3 V=normalize(cameraPosition-coatWorld);
   float edge=pow(max(0.,1.-abs(dot(N,V))),2.95);
   vec3 g=${bounce?'streetIrradiance(coatWorld+.147*N)':'vec3(.93,0.,0.)'};
   float room=1.-smoothstep(2.7,3.85,distance(coatWorld.xz,vec2(8.,12.37)));
   float tree=.286*exp(-.364*abs(length(coatWorld.xz)-3.94));
   float heat=.62*g.y+tree+.153*room*(.192+hearth);
   float gleam=.0;
   for(int i=0;i<4;i++){
    vec3 w=glimmer[i].xyz-coatWorld,l=lanterns[i].xyz-coatWorld;
    float power=lanterns[i].w/(1.+dot(l,l));
    heat+=glimmer[i].w*max(0.,dot(normalize(w),N))/(.94+dot(w,w));
    heat+=power*max(0.,dot(normalize(l),N));
    gleam+=power*pow(max(0.,dot(N,normalize(normalize(l)+V))),metal?65.:32.);
   }
   outgoingLight*=vec3(.886,.957,1.023)*(.305+.718*g.x);
   heat=heat/(1.+.236*heat);
   outgoingLight+=vec3(1.,.485,.204)*(.071*heat*edge+1.094*heat*diffuseColor.rgb+gleam*(metal?1.02:.053));
   outgoingLight+=vec3(.021,.034,.068)*edge*(knit||hide?1.:metal?1.33:.49);
   if(lacquer||metal||enamel||cocoa){
      vec3 R=reflect(-V,N);
      float streak=exp(-22.*abs(R.y-.211));
      outgoingLight+=vec3(.142,.186,.299)*(streak+.178*max(R.y,0.))*(metal?.746:.193);
      outgoingLight+=vec3(.314,.133,.039)*(.11+.423*edge)*max(-R.y,0.);
   }
   outgoingLight*=mix(1.,.283+.717*hearth,room);
   #include <opaque_fragment>
 `);
};
