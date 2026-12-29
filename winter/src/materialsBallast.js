    float r=length(rp.xz)-33.,d=abs(r),w=abs(d-.751),u=atan(rp.x,rp.z);
    float f=abs(fract(u*50.133807+.5)-.5);
    vec2 snowUV=rp.xz*.41;
    float pile=texture2D(snowCover,snowUV).r;
    float lumps=texture2D(snowCover,snowUV*.383).r;
    vec2 mica=texture2D(railIce,rp.xz*1.967).rg-.56;
    float v=d+(pile-.76)*.91+.137*sin(3.*rp.x+.726*rp.z)+.34*(diffuseColor.r-.29)+.42*mica.y;
    float amount=smoothstep(.941,1.213,v)+.35*smoothstep(.201,.49,w)*smoothstep(.719,.921,pile+.31*mica.x);
    float trainShade=smoothstep(.33,.41,abs(atan(sin(u-rollingArc+.293),cos(u-rollingArc+.293))));
    vec3 E=normalize(cameraPosition-rp);
    vec3 proj=normalize(vec3(rp.z,0.,-rp.x));
    vec2 gravel=vMapUv;
    float closeStone=1.-smoothstep(2.,5.,length(cameraPosition-rp));
    if(closeStone>.01){
      vec2 ray=.005*vec2(dot(E,proj),dot(E,normalize(rp)))/max(.35,E.y);
      gravel+=.59*ray*closeStone;
      for(int j=0;j<4;j++){
        float depth=1.-min(.98,3.7*texture2D(map,gravel).r);
        if(depth>(float(j)+.5)*.25)gravel-=.25*ray*closeStone;
      }
      vec3 sampleStone=texture2D(map,gravel).rgb;
      outgoingLight*=mix(vec3(1.),sampleStone/max(vec3(.011),diffuseColor.rgb),closeStone);
    }
    float left=texture2D(map,gravel+vec2(-.00114,0.)).r;
    float tall=texture2D(map,gravel+vec2(0.,.00114)).r;
    float high=texture2D(map,gravel).r;
    vec3 N=normalize(vec3(0.,1.,0.)+proj*(left-high)*6.35+normalize(rp)*(high-tall)*6.35+vec3(mica.x,.02,mica.y)*1.07);
    float crystal=pow(max(0.,dot(normalize(E+vec3(.303,.757,-.573)),N)),24.);
    amount*=smoothstep(.142,.196,abs(u+1.185));
    vec3 stone=outgoingLight*vec3(.746,.701,.675)*(.712+.491*lumps+mica.x*.144+.285*N.z+.098*N.x);
    vec3 icy=vec3(.49,.63,.816)*pile*(.766+.29*lumps+.45*mica.y);
    vec3 ballast=mix(stone,icy,clamp(amount,0.,1.))+crystal*.056;
    float dusting=smoothstep(.88,1.023,d+mica.x*.127+.068*(lumps-.641))*smoothstep(.157,.21,abs(u+1.185));
    vec3 powder=vec3(.067,.099,.152)*(.604+.583*pile+.571*mica.y);
    ballast=mix(ballast,powder,dusting);
    outgoingLight=ballast*(.389+.611*max(smoothstep(1.096,1.257,d),smoothstep(.135,.287,f)))*(.704+.296*smoothstep(.02,.151,w))*(.366+.634*max(trainShade,smoothstep(.814,1.391,d)));
