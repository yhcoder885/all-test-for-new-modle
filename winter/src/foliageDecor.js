
// 树灯、吊件和包装。所有挂点直接取自可见木轴末端；线在相邻两点之间按重力下垂。
const clipCap=new T.CylinderGeometry(1,.84,1,10);
const treeLight=new T.PointLight(0xff983a,66,13);
tree.add(treeLight);
treeLight.position.y=3.8;
const treeJewels=(()=>{
  let next=5487032;
  function rnd(){next=(Math.imul(next,1664525)+1013904223)>>>0;return next/4294967296;}
  let jointA=0,jointB=0,suspension=0;
  const master=closeForest.find(t=>t.hero), fittings=[], led=[];
  const optics=forestPainter.optics;
  optics.jewelSky={value:null};optics.jewelWicks={value:null};
  optics.cafeReflection=cafePower;
  /*glaze*/
  optics.tagMap={value:canvas(512,224,(c,w,h)=>{
    c.fillStyle="#f0e2bf";c.fillRect(0,0,w,h);
    c.beginPath();
    c.moveTo(91,16);c.lineTo(496,16);c.lineTo(496,208);c.lineTo(91,208);c.lineTo(26,112);
    c.closePath();
    c.lineWidth=5;c.strokeStyle="#973929";c.stroke();
    c.fillStyle="#651b19";c.font="italic bold 83px Georgia, serif";c.fillText("For you",105,105);
    c.fillStyle="#1e3926";c.font="bold 38px Georgia, serif";c.fillText("24  DECEMBER",128,174);
    winterMark(c,441,82,36,"#a1571f");
    c.fillStyle="#885f24";c.beginPath();c.arc(68,112,17,0,tau);c.fill();
    c.fillStyle="#2f2413";c.beginPath();c.arc(68,112,8,0,tau);c.fill();
  })};
  const metal=0xd5a864, cord=0x233c2a;
  const bronzeBow=0xc9974e;
  const parcels=winterParcels();
  const axisY=V(0,1,0), unit=V(1,1,1), noTurn=new T.Quaternion();
  function holder(label,id,hi,mid,far,d1,d2,wind=true) {
    const base=fittingShader(id,wind);
    const layer={label,id,d1,d2,frames:[],parts:[],base};
    for(const g of [hi,mid,far]){
      if(!g||layer.parts.some(p=>p.geo===g))continue;
      layer.parts.push({geo:g,mesh:null});
    }
    layer.find=g=>layer.parts.find(o=>o.geo===g);
    layer.hi=layer.find(hi);layer.mid=layer.find(mid);layer.far=layer.find(far);
    layer.insert=(p,scale,q,col)=>{
      const matrix=new T.Matrix4().compose(p,q,scale),c=new T.Color(col);
      // 仿射矩阵的最后一行存两个承重挂点的滞后量，xyz 变换不受影响。
      if(wind){
        matrix.elements[3]=jointA;matrix.elements[7]=jointB;
        // 吊线、钩环、球帽和球体共享吊点高度。该行只供着色器读取，变换仍取前三个分量。
        if(suspension>0)matrix.elements[15]=-suspension;
      }
      layer.frames.push({p,matrix,c,s:new T.Sphere(p,scale.length()+.086)});
    };
    fittings.push(layer);
    return layer;
  }
  function tube(holder,p,q,w,c){
    const d=q.clone().sub(p),l=d.length();
    holder.insert(p.clone().lerp(q,.5),V(w,l+(holder===string?w*1.03:0),w),new T.Quaternion().setFromUnitVectors(axisY,d.normalize()),c);
  }
  function place(holder,p,s,c,q=noTurn){
    holder.insert(p,typeof s==="number"?V(s,s,s):s,q,c);
  }

  // 挂球能看见上方云杉、下方冷雪、街边暖窗及金色挂灯。手绘回纹由经纬线和角向花瓣构成。
  function fittingShader(id,wind){
    return new T.ShaderMaterial({
      side:T.DoubleSide,uniforms:{...optics},vertexColors:id===12||id===13,onBeforeCompile:forestPainter.streetLight,
      defines:{PIECE:id,STATIC_FRAME:wind?0:1},
      vertexShader:forestPainter.gustCode+`
        uniform float clock,wetWind;
        varying float sparkleKey;
        varying vec3 p,n,c,q,ext;
        varying vec2 st;
        varying float origin;
        vec3 rotateHook(vec3 a,vec2 co,vec2 si){
          a.xy=mat2(co.x,-si.x,si.x,co.x)*a.xy;
          a.zy=mat2(co.y,-si.y,si.y,co.y)*a.zy;
          return a;
        }
        void main(){
          mat3 frame=mat3(instanceMatrix);
          vec3 normalScale=vec3(dot(frame[0],frame[0]),dot(frame[1],frame[1]),dot(frame[2],frame[2]));
          n=normalize(frame*(normal/normalScale));
          c=instanceColor;q=position;
          #if PIECE == 12 || PIECE == 13
            c*=color;
          #endif
          ext=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
          #if PIECE == 6
            vec3 a=sign(position)*(.5*ext-.009)+normal*.009;
            n=normalize(frame*(normal/ext));vec3 v=a/ext;q=a;
          #else
            vec3 v=position;
          #endif
          p=(instanceMatrix*vec4(v,1.)).xyz;
          origin=instanceMatrix[3].y;sparkleKey=instanceMatrix[2].w;
          #if STATIC_FRAME == 0
            float lag=mix(instanceMatrix[0].w,instanceMatrix[1].w,clamp(q.y+.5,0.,1.));
            float root=-instanceMatrix[3].w;
            if(root>.0){
              vec3 hook=vec3(instanceMatrix[3].x,root,instanceMatrix[3].z);
              float phase=hook.x*.71+hook.z*.47+root*1.03;
              float drift=(clock-.63*lag)*1.51+phase;
              float pendulum=clock*(5.19+.761*sin(phase))+root*4.18;
              float wind=smoothstep(.094,.551,wetWind)*(.014+.014*wetWind);
              vec2 swing=wind*vec2(.821*sin(drift-.51)+.255*sin(pendulum),
                 -.412*sin(drift-.734)+.179*cos(pendulum*1.03));
              vec2 co=cos(swing),si=sin(swing);
              p=spruceWind(hook,vec2(.0),13.,lag,clock,wetWind)+rotateHook(p-hook,co,si);
              n=rotateHook(n,co,si);
            }else p=spruceWind(p,vec2(.0),13.,lag,clock,wetWind);
          #endif
          st=uv;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
        }
      `,
      fragmentShader:`
        uniform float clock,heightLit,cafeReflection;
        uniform sampler2D iceN,iceD,tagMap,jewelSky,jewelWicks;
        varying float sparkleKey;
        varying vec3 p,n,c,q,ext;
        varying vec2 st;
        varying float origin;
        #if PIECE == 2
          // 玻璃球内只有两根细引线和一段折成浅弧的灯丝。
          // 求折射射线到短线段的最近距离，透过磨砂层观察时按一个像素的足迹柔化。
          float pearlWire(vec3 o,vec3 d,vec3 a,vec3 b){
            vec3 w=o-a,h=b-a;
            float dh=dot(d,h);
            float u=clamp((dot(w,h)-dot(w,d)*dh)/max(.00001,dot(h,h)-dh*dh),.0,1.);
            vec3 delta=w-u*h;
            return length(delta-min(.0,dot(delta,d))*d);
          }
        #endif
        void main(){
          vec3 E=normalize(cameraPosition-p);
          vec3 N=normalize(n);
          float rim=pow(max(.0,1.-abs(dot(N,E))),3.);
          vec3 R=reflect(-E,N);
          vec3 L=vec3(-.425,.806,.412);
          float halo=smoothstep(origin-.41,origin+.19,heightLit);
          float key=pow(max(0.,dot(R,L)),81.);
          vec3 cold=vec3(.259,.365,.72)*(.63+.78*max(.0,dot(N,L)));
          vec3 warm=vec3(1.,.524,.208);
          #if defined(SNOW_BOUNCE) && PIECE != 2
            vec3 street=streetIrradiance(p+N*.091);
            cold=cold*(.54+.46*street.r)+warm*.36*street.g;
          #endif
          vec3 pigment=c;
          float direct=clamp(.24+.54*N.y+.52*abs(N.z),.15,1.);
          vec3 result=pigment*(cold+warm*halo*direct);
          #if PIECE == 1
            float variant=fract(origin*14.13);
            vec2 line=vec2(atan(N.z,N.x),N.y);
            float phi=line.x;
            float keep=1.-smoothstep(.042,.173,fwidth(line.y));
            float blur=min(.036,.38*fwidth(line.y));
            float sash=.108+.091*sin(6.*phi+4.*variant);
            float border=1.-smoothstep(.005,.016+blur,abs(abs(N.y)-.184));
            float motif=1.-smoothstep(.006,.022+blur,abs(abs(N.y)-sash));
            float dots=1.-smoothstep(.027,.046+blur,length(vec2(fract(phi*3.8197)-.5,N.y)));
            float etch=mix(border,motif,step(.713,variant));
            vec2 medallion=vec2((fract(phi*1.27323954+.5)-.5)*.785398,N.y);
            float r=length(medallion);
            float angle=abs(mod(atan(medallion.y,medallion.x)+.5235988,1.0471976)-.5235988);
            vec2 branch=r*vec2(cos(angle),sin(angle));
            float twig=min(abs(branch.y)+max(.0,branch.x-.108),
              abs(branch.x-branch.y-.046)*.707+max(.0,branch.x-.093));
            float mark=(1.-smoothstep(.001,.007+blur,twig))*(1.-smoothstep(.026,.055,fwidth(line.y)));
            etch=max(etch,max(.892*mark,dots))*keep;
            float frost=texture2D(iceD,line*vec2(.77,.42)).g-.56;
            float grain=texture2D(iceN,line*vec2(3.18,1.947)).r-.5;
            float silk=variant<.25?.334:1.;
            float foil=smoothstep(.064,.341,c.g);
            pigment=mix(c,vec3(.872,.529,.174),etch*step(.29,variant));
            pigment*=1.+.283*frost+.149*grain*(1.23-silk);

            vec3 skyDir=normalize(R+(p-vec3(0.,2.13,0.))*.0817);
            vec2 probe=vec2(.5+atan(skyDir.x,skyDir.z)/6.2831853,.5+asin(clamp(skyDir.y,-1.,1.))/3.14159265);
            vec3 room=texture2D(jewelSky,probe,1.71*(1.-silk)).rgb;
            vec3 cafe=normalize(vec3(4.71,1.62,10.9)-vec3(0.,2.13,0.));
            float dim=1.-smoothstep(.056,.231,length((skyDir-cafe)*vec3(1.2,1.91,.88)));
            room*=1.-.77*dim*(1.-clamp(cafeReflection,0.,1.));
            // 球背是浓密树心，天顶被枝叶打碎。把距枝干的方位与远方街景混合。
            float trunk=dot(normalize(p.xz+vec2(.001)),R.xz);
            float shade=smoothstep(.14,.86,-trunk+.34*R.y+.16*sin(11.*phi+4.*R.y));
            room=mix(room,vec3(.018,.053,.028)*(.86+.42*frost),shade*.96);
            float glints=0.;
            if(halo>.001&&distance(cameraPosition,p)<7.9){
              for(int j=0;j<8;j++){
                vec4 lamp=texture2D(jewelWicks,vec2((float(j)+.5)*.125,sparkleKey));
                vec3 d=(lamp.xyz-.5)*4.-q*ext;
                float alignment=max(.0,dot(R,normalize(d)));
                float shiny=mix(22.,clamp(dot(d,d)*760.,54.,672.),silk);
                glints+=lamp.w*(1.83*pow(alignment,shiny)+.21*pow(alignment,16.));
              }
            }
            float glow=pow(max(0.,dot(R,normalize(vec3(-.213,.494,.866)))),143.);
            vec3 coating=mix(vec3(.733,.767,.814),.13+1.24*pigment,.39+.49*foil);
            result=pigment*(.172+.53*cold+warm*halo*(.188+max(.0,N.y)*.682));
            float fresnel=.641+.36*rim;
            float dip=.924+.068*N.y-.119*max(.0,-N.y);
            result*=dip*(1.-.183*foil);
            result+=room*(.41+.83*rim+.361*foil)*silk*coating;
            glints*=1.-smoothstep(4.91,7.85,distance(cameraPosition,p));
            result+=vec3(1.,.797,.44)*(.62*glow*halo+.73*key+1.03*glints*halo)*(.19+.81*silk);
            result+=vec3(.341,.188,.069)*mark*keep*foil*fresnel*step(.29,variant);
            // 球帽与玻璃之间的一小圈压暗和压印瓷釉的微起伏。
            float band=smoothstep(.851,.996,q.y);
            float edgeLight=smoothstep(.311,.741,etch)*step(.29,variant);
            result*=1.-.424*band;
            result+=edgeLight*vec3(.096,.064,.016)*(.45+grain);
          #elif PIECE == 2
            float pulse=.649+.139*sin(origin*17.+p.x*1.7)+.069*sin(3.1*clock+origin*79.)+.043*cos(1.4*clock+p.x*21.);
            // 玻璃近看有反射、内部雾化的灯芯和灯头下缘的遮光带。
            float near=1.-smoothstep(.65,2.7,distance(cameraPosition,p));
            float falloff=1.-smoothstep(.287,.874,q.y);
            float profile=abs(dot(N,E));
            float occlusion=1.-smoothstep(.59,.821,q.y);
            vec3 bulbShadow=mix(vec3(.2,.166,.138),vec3(1.),occlusion);
            result=pigment*(cold*.24+halo*pulse*(.67+1.11*profile+.49*falloff));
            result+=vec3(.43,.283,.116)*halo*falloff+.41*key;
            if(near>.0){
              vec2 sampleAt=vec2(.5+atan(R.x,R.z)/6.2831853,.5+asin(clamp(R.y,-1.,1.))/3.14159265);
              vec3 film=texture2D(jewelSky,sampleAt,1.).rgb;
              float glint=pow(max(.0,dot(R,normalize(vec3(.742,.228,.711)))),74.);
              float cloud=texture2D(iceD,st*vec2(5.3,1.83)).g;
              float core=(1.-smoothstep(.085,.634,length(q*vec3(1.316,1.08,1.316)-q.y*vec3(0.,.51,0.)-E*.976)));
              float cover=near*(.33+.731*rim);
              result*=mix(1.,.749+.181*cloud-.342*rim,near);
              result+=near*vec3(.72,.739,.821)*(glint+.328*key)+film*cover;
              result+=core*halo*near*vec3(.461,.273,.119);
              float footprint=clamp(length(fwidth(q))*.36,.008,.123);
              float detail=(1.-smoothstep(.47,1.36,distance(cameraPosition,p)))*(1.-smoothstep(.041,.112,footprint));
              if(detail>.0){
                vec3 ray=normalize(refract(-E,dot(E,N)>.0?N:-N,.821)/max(ext,vec3(.001)));
                vec3 side=vec3(cos(origin*7.741),.0,sin(origin*7.741));
                vec3 joint=vec3(0.,.334,0.);
                vec3 base=vec3(0.,.794,0.);
                vec3 left=vec3(0.,-.149,.0)-.212*side;
                vec3 right=vec3(0.,-.149,.0)+.212*side;
                vec3 tip=vec3(.0,-.238,.0);
                float a=pearlWire(q,ray,joint-.056*side,left);
                float b=pearlWire(q,ray,joint+.056*side,right);
                float wire=1.-smoothstep(.009,.022+footprint,min(a,b));
                float stand=pearlWire(q,ray,base,joint);
                float bead=1.-smoothstep(.074,.13+footprint,stand);
                float footGlint=1.-smoothstep(.006,.028+footprint,abs(stand-.112));
                float dist=min(pearlWire(q,ray,left,tip),pearlWire(q,ray,right,tip));
                float filament=1.-smoothstep(.012,.037+footprint,dist);
                float spill=1.-smoothstep(.026,.339,dist);
                float clarity=detail*(.38+.62*profile)*occlusion;
                result*=1.-clarity*(.133+.143*bead+.47*wire+.526*filament*(1.-halo));
                result+=clarity*(vec3(.197,.17,.132)*footGlint+.031*bead);
                result+=clarity*halo*vec3(1.,.614,.257)*(.437*spill+1.326*filament);
              }
            }
            result*=bulbShadow;
          #elif PIECE == 3
            float phi=atan(q.x,q.z);
            float rib=1.-smoothstep(.116,.306,abs(q.y));
            float flange=.842+.091*mix(.412,1.,rib)*cos(phi*14.);
            float seam=1.-smoothstep(.011,.045,abs(abs(q.y)-.327));
            float brush=texture2D(iceN,vec2(phi*1.277,q.y*3.2)).g-.5;
            float shine=pow(max(.0,dot(R,normalize(vec3(.94,.48,-.28)))),27.);
            result=pigment*(cold+warm*halo*direct)*(flange+.219*brush-.288*seam);
            result+=.73*key+.053*rim+.18*shine+.102*(1.-seam)*abs(N.y);
            float closeRange=1.-smoothstep(.717,1.941,distance(cameraPosition,p));
            if(closeRange>.001){
              vec2 stNear=vec2(.5+atan(R.x,R.z)/6.2831853,.5+asin(clamp(R.y,-1.,1.))/3.14159265);
              vec3 reflection=texture2D(jewelSky,stNear,1.286).rgb;
              float grain=texture2D(iceD,vec2(phi*1.8,q.y*1.95)).r;
              float ridges=smoothstep(.35,.957,cos(18.*phi+brush*.287))*rib;
              result*=1.-closeRange*(.151+.168*ridges-.116*grain);
              result+=closeRange*(.047+reflection)*vec3(.463,.29,.113)*(.77+.418*rim);
            }
          #elif PIECE == 4
            float braid=sin(atan(q.x,q.z)*2.+q.y*ext.y*421.);
            float thread=1.-smoothstep(.001,.0083,fwidth(q.y)*ext.y);
            result=pigment*(cold+halo*warm*.57)*(1.+thread*.187*braid);
            result+=.094*key+.031*rim*thread;
          #elif PIECE == 5
            float wire=pow(max(.0,dot(R,L)),5.);
            result=pigment*(cold+halo*warm*.53)+wire*vec3(.59,.41,.19)*(.173+.781*step(.196,c.r));
            float shine=pow(max(.0,dot(R,normalize(vec3(.94,.48,-.28)))),41.);
            result+=vec3(.611,.473,.296)*(.23*rim+.71*shine);
          #elif PIECE == 6 || PIECE == 10
            #if PIECE == 10
              vec3 pt=(q-vec3(0.,.502,0.))*ext;
            #else
              vec3 pt=q;
            #endif
            vec2 uv=vec2(pt.x+.7*pt.z,pt.y+.47*pt.z);
            float tooth=texture2D(iceN,uv*6.3).r;
            float weft=texture2D(iceD,uv*3.8).g;
            float edges=min(.5*ext.x-abs(pt.x),.5*ext.z-abs(pt.z));
            float contrast=.627+.41*weft+.19*tooth;
            float stamp=sin(34.*uv.x+4.*sin(28.*uv.y))*.081;
            float tilt=6.31*(uv.x+uv.y);
            float fw=max(.006,fwidth(tilt));
            float ink=(1.-smoothstep(max(.0,.017-.55*fw),.017+.55*fw,abs(fract(tilt)-.43)))*(1.-smoothstep(.065,.28,fw));
            float fleck=texture2D(iceD,uv*24.).g;
            float clean=step(.057,c.g)*step(.207,c.r);
            // 烫印先沿纸面折过盒角。仅在图案可辨识时保留细小的分叉。
            float redPaper=step(.208,c.r)*(1.-step(.067,c.g));
            vec2 tile=uv*vec2(4.73,5.067);
            tile.x+=.5*floor(tile.y);
            vec2 cell=fract(tile)-.5;
            float radius=length(cell);
            float a=abs(mod(atan(cell.y,cell.x)+.523599,1.04719755)-.523599);
            vec2 arm=radius*vec2(cos(a),sin(a));
            float axis=abs(arm.y)+max(0.,arm.x-.172)*.84;
            float barb=abs(arm.x-arm.y-.073)*.707+max(.0,arm.x-.13);
            float pen=min(axis,barb);
            float widen=.5*fw;
            float trace=1.-smoothstep(max(.0,.007-widen),.007+widen,pen);
            trace*=1.-smoothstep(.037,.176,fw);
            float satin=(1.-smoothstep(.016,.026+widen,radius))*(1.-smoothstep(.054,.28,fw));
            float print=mix(ink*.217,trace*.419,redPaper);
            print=mix(print,satin*.633,clean);
            pigment=mix(c,vec3(.643,.351,.094),print);
            pigment*=.783+.26*fleck;
            vec2 lane=abs(pt.xz);
            float strapShade=1.-smoothstep(.054,.091,min(lane.x/ext.x,lane.y/ext.z));
            result=pigment*contrast*(cold+.086+warm*halo*(.38+.37*max(.0,N.y)+stamp));
            result+=.078*key+.019*rim;
            result*=.54+.46*smoothstep(.006,.231,p.y);
            result*=1.-.26*strapShade;
            float lip=smoothstep(.687,.903,pt.y/ext.y+.502);
            result*=1.-.387*lip*step(.131,ext.y);
            result*=1.-.125*max(.0,1.-7.8*abs(.886-pt.y/ext.y-.502))*step(.131,ext.y);
            result+=vec3(.16,.096,.044)*print*pow(max(.0,dot(N,normalize(E+L))),7.);
            result*=1.-.238*(1.-smoothstep(.037,.164,length(pt.xz)))*max(.0,N.y);
            #if PIECE == 10
              float shadow=smoothstep(0.,.093,abs(.439-q.y));
              result*=.81+.17*shadow;
            #endif
            #if PIECE == 6
              float outside=smoothstep(1.7,2.83,length(p.xz));
              float ripples=texture2D(iceD,p.xz*1.821).r;
              float grain=texture2D(iceN,p.xz*4.85).r;
              float shelter=1.-smoothstep(.061,.338,abs(p.x));
              float dust=smoothstep(.891,1.077,grain*.313+.764*ripples+.128*outside-1.44*edges-.24*shelter);
              result=mix(result,vec3(.49,.566,.697),dust*smoothstep(.67,.91,N.y));
            #endif
          #elif PIECE == 7
            float top=abs(dot(N,L));
            float silk=.323+.436*top+.111*sin(st.x*17.)+.094*max(.0,N.y);
            float grain=texture2D(iceN,st*vec2(3.,.58)).r;
            float edge=abs(st.y-.5);
            float hem=smoothstep(.399,.471,edge);
            float line=(1.-smoothstep(.0,.019+fwidth(edge),abs(edge-.378)))*(1.-smoothstep(.026,.153,fwidth(edge)));
            float threads=sin(207.34*st.y)*.098*(1.-smoothstep(.004,.022,fwidth(st.y)));
            float fiber=texture2D(iceD,st*vec2(3.,.42)).g-.51;
            float tip=pow(abs(dot(normalize(E+L),N)),15.);
            float pleat=.571+.429*smoothstep(.0,.117,q.y);
            float bias=.74+.261*sin(st.y*4.973+.48*st.x);
            vec3 dim=mix(vec3(.277,.286,.361),cold,.816);
            result=(.759+.336*grain+threads)*pigment*(dim+warm*halo*silk+.043);
            result=mix(result,result*.592+.091*warm,.72*hem);
            result+=warm*(.226*tip*pleat+.136*fiber+.081*line+.053*hem*abs(N.y));
            result+=.317*key+.059*rim;
            result*=mix(1.,bias,.63)*(.669+.331*smoothstep(.0,.13,p.y));
          #elif PIECE == 8
            vec3 print=texture2D(tagMap,st).rgb;
            result=print*print*(cold*.721+halo*.483*warm+.091);
            result*=.852+.221*texture2D(iceN,st*vec2(3.16,1.41)).g;
          #elif PIECE == 11
            float powder=texture2D(iceD,p.xz*4.117).g;
            float grains=texture2D(iceN,p.xz*10.41).r;
            result=vec3(.64,.72,.88)*(.59+.41*powder+.13*grains)*(.42+.51*cold+.121*warm*halo);
          #elif PIECE == 13
            vec2 uv=vec2(q.x+q.z*.87,q.y-.42*q.z);
            float vein=texture2D(iceD,uv*2.43).r;
            float pitting=texture2D(iceN,uv*6.06).g;
            float light=smoothstep(12.437,14.467,heightLit);
            vec2 g=vec2(.5+atan(R.x,R.z)/6.2831853,.5+asin(clamp(R.y,-1.,1.))/3.14159265);
            vec3 streetGlass=texture2D(jewelSky,g,.649).rgb;
            if(c.r>1.51){
              float backing=.43+.43*pow(max(.0,1.-length(q.xy)),1.62);
              float bevel=.38+.632*abs(dot(N,normalize(vec3(.646,.231,.726))));
              float channel=.313+.687*smoothstep(.031,.069,abs(q.z));
              float grade=bevel*backing*(.907+.18*vein+.092*pitting);
              float warmEdge=.594+.281*bevel+.114*max(-.5,N.y);
              result=vec3(.683,.467,.201)*(cold*.536+.067+key*.591);
              result+=channel*light*vec3(1.,warmEdge,.368)*(.594+1.65*grade);
              result+=streetGlass*(.105+.279*rim);
            }else{
              float polish=pow(max(.0,dot(R,normalize(vec3(-.868,.34,.758)))),24.);
              float tip=smoothstep(.286,.547,c.r);
              float spill=light*(.18+.647*(1.-tip)*abs(N.z));
              result=c*(.26+.57*cold+spill*warm)*(.784+.191*vein+.171*pitting);
              result+=streetGlass*c*(.329+.236*rim);
              result+=vec3(.711,.5,.291)*(.142*rim+.482*key+.721*polish);
            }
          #elif PIECE == 12
            vec2 uv=vec2(p.x+.13*p.z,p.y-.27*p.z);
            float age=texture2D(iceD,uv*3.).r;
            float scratches=texture2D(iceN,uv*10.22).g;
            float brass=smoothstep(.091,.331,c.r);
            float gloss=pow(max(.0,dot(R,normalize(vec3(-.754,.31,.48)))),16.);
            float shade=.31+.69*smoothstep(.006,.196,p.y);
            result=c*(cold+.21+halo*warm*(.22+.38*max(.0,N.y)))*(.81+.47*age+.26*scratches);
            result+=vec3(.947,.718,.438)*(.04+.47*brass)*(gloss+.52*key)+vec3(.046,.053,.074)*rim;
            result*=shade;
          #elif PIECE == 9
            result=c*(.46+.72*halo)+halo*warm*(.31+.42*abs(N.y));
          #endif
          gl_FragColor=vec4(result,1.);
        }
      `,
    });
  }
  const rich=new T.SphereGeometry(1,24,15),glazed=new T.SphereGeometry(1,12,8);
  const far=new T.SphereGeometry(1,7,4),farBulb=new T.SphereGeometry(1,5,3);
  const cable=new T.CylinderGeometry(1,1,1,6,1,true);
  const wick=new T.CylinderGeometry(1,.87,1,11);
  const loop=new T.TorusGeometry(1,.122,5,14);
  const string=holder("garland",4,cable,cable,null,6,23);
  const bulb=holder("bulb",2,glazed,far,farBulb,4,10);
  const cap=holder("caps",3,wick,cable,null,3.6,12);
  const hook=holder("hook",5,loop,null,null,5,6);
  const bauble=holder("glaze",1,rich,glazed,far,4.1,11);
  // 金线从球帽的提耳中折回，末梢缠紧在竖线周围。提耳在局部 XY 面内，
  // 回线穿过中心孔，承重时落在金属环内侧的正上方。
  function eyeLoop(){
    const path=[V(0,1.53,0),V(.012,1.39,.152),V(.021,1.178,.226),V(.007,.972,.244),
      V(-.013,.821,.126),V(-.034,.787,.011),V(-.038,.846,-.177),V(-.06,1.113,-.246),
      V(-.063,1.333,-.203)];
    for(let i=0;i<=23;i++){
      const a=tau*i/11.7-.372;
      path.push(V(.207*S(a),1.405+.0271*i,-.207*C(a)));
    }
    const clasp=new T.TubeGeometry(new T.CatmullRomCurve3(path),38,.087,6,false);
    const ring=new T.TorusGeometry(1,.122,7,29);
    const g=new T.BufferGeometry();
    for(const name of ["position","normal","uv"]){
      const a=ring.attributes[name],b=clasp.attributes[name];
      g.setAttribute(name,new T.Float32BufferAttribute([...a.array,...b.array],a.itemSize));
    }
    const cut=ring.attributes.position.count;
    g.setIndex([...ring.index.array,...Array.from(clasp.index.array,v=>v+cut)]);
    return g;
  }
  const hookEye=holder("hook",5,eyeLoop(),new T.TorusGeometry(1,.127,4,12),null,1.972,8.257);
  // 灯玻璃有收口，压花黄铜圈扣住上沿。仅贴近单个灯头时使用细分车削截面。
  function closer(store,geo,d){
    const part={geo,mesh:null};store.parts.push(part);store.close=part;store.near=d;
  }
  closer(bulb,lathe([[0,-1],[.222,-.98],[.448,-.914],[.691,-.79],[.857,-.611],[.967,-.388],
    [1,-.114],[.991,.078],[.92,.279],[.792,.469],[.608,.638],[.466,.738],[.443,.816],
    [.443,.939],[.416,.984],[0,.984]],23),1.37);
  closer(cap,lathe([[0,-.5],[.879,-.5],[.956,-.483],[1,-.444],[1,-.411],[.919,-.371],
    [.886,-.352],[.875,-.192],[.828,.144],[.862,.176],[.926,.212],[.914,.28],
    [.866,.313],[.744,.37],[.493,.413],[.431,.5],[0,.5]],19),1.24);
  closer(bauble,new T.SphereGeometry(1,38,26),1.375);
  closer(hook,new T.TorusGeometry(1,.122,7,27),1.465);
  closer(string,new T.CylinderGeometry(1,1,1,10,1,true),1.274);
  let lastO=[],anchors=[];
  const falls=[];
  for(let row=0;row<22;row+=2) {
    const ring=master.branches.filter(b=>b.j===row);
    const phase=pi+.46*S(row*.46);
    ring.sort((a,b)=>((a.angle+phase)%tau)-((b.angle+phase)%tau));
    for(const b of ring){
      const knot=b.prototype.socket.clone().applyMatrix4(b.matrix);
      jointA=jointB=b.prototype.loaded;
      let end=knot.clone().add(V(0,-.057,0));
      tube(string,knot,end,.005,cord);
      place(hook,knot,.019,metal,new T.Quaternion().setFromAxisAngle(axisY,b.angle));
      end.lag=jointA;anchors.push(end);
    }
  }
  const lamps=[];
  function dress(p,index) {
    const color=[0xffdc91,0xffac4e,0xf2c260,0xff7127,0xffedb3,0xffc56d,0xdf8c39,0xffd174][index%8];
    const size=.775+.278*rnd()+.065*S(index);
    const at=p.clone().add(V(0,-.0336-size*.043,0));
    lamps.push({at,p,color,size,power:(.765+.486*rnd())*size,lag:jointA});
  }
  // 先排好玻璃球和吊线，再在其余挂点装灯。留出球帽及电缆下方的空间。
  function fitLamps(){
    for(const {at,p,color,size,power,lag} of lamps){
      if(led.some(other=>other.distanceToSquared(at)<.0121))continue;
      if(lastO.some(([ball,r,pin])=>{
        if(ball.distanceToSquared(at)<(r+size*.059+.024)**2)return true;
        if(at.y<ball.y+.012||at.y>pin.y+.059)return false;
        return Math.hypot(at.x-pin.x,at.z-pin.z)<.089;
      }))continue;
      jointA=jointB=lag;
      place(cap,p.clone().add(V(0,-.017,0)),V(.0222,.049,.0222),0xb68245);
      at.lag=lag;led.push(at);
      place(bulb,at,V(.042*size,.054*size,.042*size),color);
      glow(tree,at.x,at.y,at.z,power,color);
    }
  }
  function ballOn(point,idx) {
    const size=point.y<1.65?.079+.033*rnd():.081+.062*rnd();
    const len=point.y<1.65?.104+.087*rnd():.142+.191*rnd();
    const center=point.clone().add(V(0,-len-size,0));
    if(center.y-size<.846||center.z>2.55&&abs(center.x)<.67&&center.y-size<1.17||
        lastO.some(([c,r])=>c.distanceToSquared(center)<(size+r+.089)**2))return;
    if(center.y-size<1.32&&parcels.some(p=>p.y+p.h+.23*min(p.w,p.d)+.072>center.y-size&&
        Math.hypot(p.x-center.x,p.z-center.z)<.517*Math.hypot(p.w,p.d)+size))return;
    lastO.push([center,size,point]);
    const color=[0xaf1029,0xd8a142,0xd62a29,0xf9d88a,0xac0d1e,0xc92316,0xeec06b][idx%7];
    const top=point.clone().add(V(0,-len+.053,0));
    suspension=point.y;
    tube(string,point,top.clone().add(V(0,.0283,0)),.0026,metal);
    place(hookEye,top,.022,metal,new T.Quaternion().setFromAxisAngle(axisY,Math.atan2(point.x,point.z)+.57*S(idx)+.13*rnd()));
    place(cap,center.clone().add(V(0,size+.012,0)),V(.03,.043,.03),metal);
    place(hook,center.clone().add(V(0,size+.009,0)),.032,metal,new T.Quaternion().setFromAxisAngle(V(1,0,0),pi*.5));
    place(bauble,center,size,color);
    suspension=0;
  }
  for(let i=1;i<anchors.length;i++){
    const a=anchors[i-1],b=anchors[i];
    const dist=a.distanceTo(b),num=max(2,Math.ceil(dist/(.277+.111*rnd())));
    let prev=a,previous=0;
    for(let j=1;j<=num;j++){
      const f=j===num?1:(j+.163*S(j*2.123+i*.72)+.071*C(j*7.3))/num;
      const base=a.clone().lerp(b,f);
      base.y-=4*f*(1-f)*(.065+dist*(.093+.026*S(i*2.43)));
      jointA=mix(a.lag,b.lag,previous);
      const next=mix(a.lag,b.lag,f);
      jointB=next;
      tube(string,prev,base,.0058,cord);
      if(j===Math.ceil(num*.47)&&i%3!==0){
        jointA=jointB=.5*(jointA+next);
        ballOn(prev.clone().lerp(base,.5),i);
      }
      jointA=jointB=next;
      previous=f;
      if((dist>.511||i%2)&&C(i*3.164+j*2.58)<.985)dress(base,i*13+j);
      prev=base;
    }
    if(i%3===1||b.z>2.55&&b.y<2.8)ballOn(b,i);
  }
  fitLamps();
  jointA=jointB=0;
  forestPainter.supply(led);


  // 电源从树脚卷盘沿主干抬高，经主枝抵达灯串的第一个接点。
  const standBase=holder('stand',12,treeStand(true),treeStand(false),null,4.813,13.6,false);
  place(standBase,V(),1,0xffffff);
  const feed=[V(-.234,1.183,.094),V(-.245,1.69,.108),anchors[0]];
  for(let j=1;j<feed.length;j++){
    jointB=j===feed.length-1?anchors[0].lag:0;
    tube(string,feed[j-1],feed[j],.0136,cord);
  }
  jointB=0;

  // 带边框的空心星灯。支架、正反面玻璃与灯座始终存在，亮芯按点灯高度显示。
  function starShape(scale){
    const s=new T.Shape();
    for(let i=0;i<10;i++){
      const a=tau*i/10,r=(i%2?.434:1)*scale;
      s[i?'lineTo':'moveTo'](r*S(a),r*C(a));
    }
    s.closePath();return s;
  }
  const starNear=starCasing(starShape,true),starFar=starCasing(starShape,false);
  const crown=holder('star',13,starNear,starFar,starFar,5.93,16.,false);
  place(crown,V(0,13.54,0),1,0xffffff);
  const band=new T.ExtrudeGeometry(starShape(.93),{depth:.076,bevelEnabled:false});
  mesh(world,band,new T.MeshLambertMaterial({color:0xcb9449}),0,13.54,-.038);
  mesh(tree,new T.ExtrudeGeometry(starShape(.94),{depth:.089,bevelEnabled:false}),
    basic(0xffce76),0,13.54,-.044);
  glow(tree,0,13.54,.24,6.43);glow(tree,0,13.54,-.24,6.43);

  const {fabric,bow,clasp,tucked,labelFold,tie}=wrappedFabric();
  // 薄薄的积雪沿最外侧的盒角和盖边架桥，在折到竖面以前结束。
  function spill(n) {
    const v=[],idx=[];
    for(let i=0;i<=n;i++){
      const f=i/n;
      const radius=.244+.071*S(f*7.1)+.023*C(f*31.);
      const a=f*pi*.5;
      for(let j=0;j<5;j++){
        const u=j*.25;
        const x=u*radius*C(a),z=u*radius*S(a);
        let h=(.91+.13*S(f*17.+u*12.))*(1.-u*u);
        h*=.53+.48*S(pi*u);
        v.push(.486-x,.978*h-.17*u,.485-z);
        if(i&&j){let k=i*5+j;idx.push(k-6,k-5,k-1,k-1,k-5,k);}
      }
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute("position",new T.Float32BufferAttribute(v,3));geo.setIndex(idx);geo.computeVertexNormals();
    return geo;
  }
  const crownDust=holder("snowTuck",11,spill(15),spill(7),null,3.6,7,false);
  const body=holder('parcel',6,roundStock,roundStock,box,4,13,false);
  const folds=holder('fold',10,tucked(),null,null,4,5,false);
  const lid=holder('lid',6,roundStock,box,box,4,10,false);
  const straps=holder('band',7,clasp(),clasp(true),null,3.28,13.8,false);
  const bows=holder('bow',7,bow(24,true),bow(12,true),null,3.63,15,false);
  const knot=holder('knot',7,tie(17),tie(7),null,3,14,false);
  const knotThread=holder("twine",3,cable,null,null,5,6,false);
  const cards=holder('tag',8,labelFold(),null,null,7,8,false);
  function parcel({x,y,z,angle,roll,w,h,d,paper,ribbon,special,bearing,ground}){
    const a=V(x,y,z);
    const turn=(a)=>new T.Quaternion().setFromAxisAngle(axisY,a);
    const rot=turn(angle).multiply(new T.Quaternion().setFromAxisAngle(V(0,0,1),roll));
    const spin=theta=>rot.clone().multiply(turn(theta));
    const local=(x,y,z)=>V(x,y,z).applyQuaternion(rot).add(a);
    place(body,local(0,h*.502,0),V(w,h,d),paper,rot);
    place(folds,a,V(w,h,d),paper,rot);
    place(lid,local(0,h*.945,0),V(w*1.023,h*.115,d*1.024),paper,rot);
    place(straps,a,V(w,h,d),ribbon,rot);
    place(straps,a,V(d,h*1.007,w),ribbon,spin(pi*.5));
    if(!bearing&&!special&&x*x+z*z>4.39&&S(z*21.+x*11.)>-.34){
      const flip=roll?roll>0:C(x*18.)>.61;
      place(crownDust,local(0,h*1.001,0),V(w,.014+.006*C(x*24.),d),
        0xffffff,spin(flip?pi:0));
    }
    const span=min(w,d)*.956;
    const tip=local(0,h*1.006,0);
    if(!bearing)for(let i=0;i<4;i++){
      let s=span*(.77+.29*rnd());
      place(bows,tip,V(s,s,s),ribbon,spin([.527,pi-.589,pi+.552,-.617][i]+.077*rnd()));
    }
    if(!bearing)place(knot,local(0,h*1.012+.057*span,0),V(span*.107,span*.075,span*.106),ribbon,rot);
    if(!special&&rnd()>.24){
      const q=rot.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(-.064,.048,-.385)));
      const center=local(w*.18,h*.675,d*.551);
      const tagSize=min(.216,w*.58);
      place(cards,center,V(tagSize,tagSize*.439,.018),0xffffff,q);
      const tagHole=V(-tagSize*.366,0,.003).applyQuaternion(q).add(center);
      const knotEnd=local(.018,h*.826,d*.541);
      tube(knotThread,local(.009,h*1.025,d*.518),knotEnd,.0031,bronzeBow);
      tube(knotThread,knotEnd,tagHole,.0031,bronzeBow);
    }
    if(ground)shade(x,z,.824*Math.hypot(w,d));
  }
  parcels.forEach(parcel);

  for(const d of fittings)for(const f of d.parts){
    const m=new T.InstancedMesh(f.geo,d.base,max(1,d.frames.length));
    m.userData.foliage=d.label;
    m.instanceMatrix.setUsage(T.DynamicDrawUsage);
    m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(max(1,d.frames.length)*3),3).setUsage(T.DynamicDrawUsage);
    m.count=0;m.frustumCulled=false;m.visible=false;
    f.mesh=m;world.add(m);
  }
  for(let d of fittings) {
    d.bounds=new T.Sphere();
    for(let item of d.frames)d.bounds.union(item.s);
  }
  function submit(eye,mirror,scale) {
    const stream=forestPainter.submitter;
    for(const d of fittings){
      for(const f of d.parts)stream.restart(f.mesh);
      const minDist=d.bounds.distanceToPoint(eye.position)*scale;
      const limit=d.far?Infinity:d.mid?d.d2:d.d1;
      if(minDist>limit||!viewCull.intersectsSphere(d.bounds)) {
        for(let f of d.parts)f.mesh.visible=false;
        continue;
      }
      for(const item of d.frames){
        if(!viewCull.intersectsSphere(item.s))continue;
        const d2=item.p.distanceToSquared(eye.position)*scale*scale;
        const part=d.close&&d2<d.near*d.near?d.close:d2<d.d1*d.d1?d.hi:d2<d.d2*d.d2?d.mid:d.far;
        if(!part)continue;
        const m=part.mesh;
        stream.add(m,item.matrix,item.c);
      }
      for(const f of d.parts)stream.commit(f.mesh);
    }
  }
  function windLights(m){
    const phase=new Float32Array(m.geometry.attributes.position.count);
    for(let i=0;i<led.length;i++)phase[i]=led[i].lag;
    m.geometry.setAttribute("lag",new T.BufferAttribute(phase,1));
    m.material.uniforms.clock=optics.clock;
    m.material.uniforms.wetWind=optics.wetWind;
    m.material.vertexShader=forestPainter.gustCode+"attribute float lag;uniform float clock,wetWind;"+
      m.material.vertexShader.replace("vec4 v=modelViewMatrix*vec4(position,1.);",`
        vec3 p=spruceWind(position,vec2(.0),13.,lag,clock,wetWind);
        vec4 v=modelViewMatrix*vec4(p,1.);
        v.xyz+=normalize(-v.xyz)*.044;
      `);
  }
  return {submit,anchors,led,starShape,windLights,prepareGlaze,parcels};
})();
const star=treeJewels.starShape(1);
for(let i=0;i<1620;i++)rand();


function wrappedFabric(){
  if(wrappedFabric.pool)return wrappedFabric.pool;
  function fabric(path,coarse=false){
    let points=[],tex=[],ind=[];
    // 顶面微拱，滚边向下包一层后沿背面闭合。结芯附近带宽压紧，弯折处翻转。
    const cross=coarse?[[-1,0],[.18,.49],[1,0]]:[[-.95,0],[-.54,.36],[.46,.32],[.96,0],[1,-.83],[.94,-1.57],[0,-1.34],[-.94,-1.57],[-1,-.83]];
    for(let j=0;j<path.length;j++){
      const [mid,across,sag]=path[j];
      const axis=path[min(j+1,path.length-1)][0].clone().sub(path[max(0,j-1)][0]).normalize();
      const orth=V().crossVectors(axis,across).normalize();
      for(let k=0;k<cross.length;k++){
        const [f,h]=cross[k];
        let p=mid.clone().addScaledVector(across,f).addScaledVector(orth,h*.00197);
        if(sag)p.y+=sag*(1-f*f);
        points.push(...p.toArray());tex.push(j/(path.length-1),.5+.5*f);
        if(j){
          const count=cross.length;
          let a=j*count+k,b=j*count+(k+1)%count;
          if(!coarse||k!==cross.length-1)ind.push(a-count,a,b-count,b-count,a,b);
        }
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(points,3));
    g.setAttribute('uv',new T.Float32BufferAttribute(tex,2));g.setIndex(ind);
    g.computeVertexNormals();return g;
  }
  // 织带绕到底面，在盒盖外沿转角。回环两条布边扭向不同方向，结芯将带宽压窄。
  function bow(n,parcel=false) {
    const path=[];
    if(parcel){
      // 扯紧的丝带在结芯下压窄，外沿先翻上、再带半圈转折。两端都埋在包结内。
      const knots=[V(.014,.056,-.009),V(.086,.077,-.006),V(.188,.241,.032),V(.28,.18,.041),
        V(.388,.112,.054),V(.307,.053,.018),V(.224,.039,-.009),
        V(.115,.022,-.031),V(.087,.041,-.001),V(.017,.035,.003)];
      const spans=[0,3,6].map(i=>new T.CubicBezierCurve3(...knots.slice(i,i+4)));
      for(let i=0;i<=n;i++){
        const t=i/n,k=min(2,Math.floor(3*t)),u=t*3-k;
        const mid=spans[k].getPoint(u);
        const tangent=spans[k].getTangent(u);
        const across=V(0,0,1).addScaledVector(tangent,-tangent.z).normalize();
        const twist=.52*S(t*tau-.66)+.111*C(3*t*tau);
        across.applyAxisAngle(tangent,twist).multiplyScalar(.019+.042*S(pi*t));
        path.push([mid,across,.004*C(3*t*tau)]);
      }
      return fabric(path,n<16);
    }
    for(let i=0;i<=n;i++){
      const t=i/n,a=t*tau;
      const mid=V(.162*(1-C(a)),.021+.124*S(a*.5)+.084*S(a)+.008*C(3*a),.045*S(a*.5)+.086*S(a));
      const twist=.26+2.83*t+.37*C(3*a);
      const across=V(-.021*C(a)*S(twist),.049*S(twist),.063*C(twist)).multiplyScalar(.43+.57*S(pi*t));
      path.push([mid,across,.007*C(a)]);
    }
    return fabric(path,n<16);
  }
  // 结芯是横向反折的束带。两端向内翻，下侧压扁，边缘扭向回环的根部。
  function tie(n){
    const p=[],uv=[],j=[];
    const profile=n<10?[[.73,.006],[.907,.91],[.67,.984],[0,.876]]:
      [[.626,.002],[.747,.38],[.707,.658],[.884,.763],[.967,.919],[.964,.988],
       [.872,1.],[.746,.961],[.497,.803],[.191,.828],[0,.824]];
    const section=profile.map(([x,r])=>[-x,r]).concat(profile.slice(0,-1).reverse());
    for(let i=0;i<section.length;i++){
      const [across,height]=section[i];
      for(let k=0;k<=n;k++){
        const phase=tau*k/n;
        const a=phase+.33*across+.129*C(phase*3.+across);
        const wobble=.083*S(a*3-across*2.18)+.032*C(6*a+across);
        const r=height*(.945+wobble);
        const y=S(a)*r;
        const z=C(a)*r*(1.-.095*S(3*a));
        p.push(.894*across+.148*z,max(-.769,y)+.069*across,z-.106*y);
        uv.push(k/n,.5+.49*across);
        const v=p.length/3-1;
        if(k&&i)j.push(v-n-2,v-1,v-n-1,v-n-1,v-1,v);
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(p,3));
    g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    g.setIndex(j);g.computeVertexNormals();return g;
  }
  function clasp(coarse=false){
    const path=[];
    for(let [z,y] of [[-.52,.11],[-.522,.879],[-.519,.983],[-.503,1.008],[-.434,1.013],[.44,1.013],[.504,1.008],[.522,.98],[.522,.838],[.519,.123],[.511,.007],[.494,-.006],[-.495,-.006],[-.519,.009],[-.52,.11]])
      path.push([V(0,y,z),V(.058,0,0),.001]);
    return fabric(path,coarse);
  }
  function tucked(){
    const P=[],UV=[],J=[];
    function leaf(a,b,c,s,z){
      const center=[(a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3];
      const area=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
      if(area*s<0)[b,c]=[c,b];
      const off=P.length/3;
      let ring=0;
      for(let [margin,lift] of [[0,-.0025],[.006,-.0004],[.018,.00033],[.041,0]]){
        for(let [u,v] of [a,b,c]){
          const x=mix(u,center[0],margin),y=mix(v,center[1],margin);
          P.push(x,y,(z+lift)*s);UV.push(x,y);
        }
        if(ring){
          for(let k=0;k<3;k++){
            const h=off+3*(ring-1)+k,l=off+3*(ring-1)+(k+1)%3;
            J.push(h,l,h+3,h+3,l,l+3);
          }
        }
        ring++;
      }
      J.push(off+9,off+10,off+11);
    }
    for(let s of [-1,1]){
      for(let side of [-1,1])leaf([.484*side,.041],[.484*side,.889],[.012*side,.438],s,.5031);
      leaf([-.48,.877],[.48,.877],[.053,.481],s,.5067);
      leaf([-.48,.02],[.48,.02],[.053,.497],s,.5095);
    }
    const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(P,3));
    g.setAttribute("uv",new T.Float32BufferAttribute(UV,2));g.setIndex(J);g.computeVertexNormals();return g;
  }
  function labelFold(){
    const g=new T.BufferGeometry(),a=[0,.5,0,.5,-.5,.17,.5,.5,.17,-.38,.5,0,-.5,0,0,-.38,-.5,0];
    g.setAttribute('position',new T.Float32BufferAttribute(a,3));
    g.setAttribute('uv',new T.Float32BufferAttribute([.5,1,1,0,1,1,.12,1,0,.5,.12,0],2));
    g.setIndex([0,1,2,0,3,5,0,5,1,3,4,5]);g.computeVertexNormals();return g;
  }
  return wrappedFabric.pool={fabric,bow,clasp,tucked,labelFold,tie};
}

// 行人、雪橇上用的同款包裹。局部原点取盒底中心，闭合的织带压在掌心。
function parcelParts(w,h,d,paper=0x91232a,ribbon=0xd2a764){
  const kit=wrappedFabric(),parts=[];
  if(!kit.shared)kit.shared={
    bow:kit.bow(19),strap:kit.clasp(),corners:kit.tucked(),core:kit.tie(9),
    colors:new Map(),cases:new Map()
  };
  const stock=kit.shared;
  function casing(width,height,depth){
    const key=[width,height,depth].join();
    if(stock.cases.has(key))return stock.cases.get(key);
    const g=roundStock.clone(),p=g.attributes.position,n=g.attributes.normal;
    const r=min(.006,height*.126);
    for(let j=0;j<p.count;j++){
      const sign=v=>v<0?-1:1;
      p.setXYZ(j,sign(p.getX(j))*(.5*width-r)+r*n.getX(j),
        sign(p.getY(j))*(.5*height-r)+r*n.getY(j),
        sign(p.getZ(j))*(.5*depth-r)+r*n.getZ(j));
    }
    p.needsUpdate=true;g.computeBoundingSphere();stock.cases.set(key,g);return g;
  }
  const rotation=a=>new T.Quaternion().setFromAxisAngle(V(0,1,0),a);
  function add(geometry,color,position,scale=V(1,1,1),angle=0,metallic=false){
    const key=String(color)+String(metallic);
    if(!stock.colors.has(key))stock.colors.set(key,new T.MeshStandardMaterial({
      color,roughness:metallic?.347:.773,metalness:metallic?.224:.037,side:T.DoubleSide
    }));
    parts.push({geometry,material:stock.colors.get(key),color,position,quaternion:rotation(angle),scale});
  }
  const low=.0067*h;
  add(casing(w,h*.99,d),paper,V(0,h*.5,0));
  add(casing(w*1.023,h*.115,d*1.024),paper,V(0,h*.9425,0));
  const flapColor=new T.Color(paper).multiplyScalar(.86).getHex();
  add(stock.corners,flapColor,V(0,low,0),V(w,h*.995,d));
  add(stock.strap,ribbon,V(0,low,0),V(w,h*.991,d),0,true);
  add(stock.strap,ribbon,V(0,low,0),V(d,h*.998,w),pi*.5,true);
  const width=.957*min(w,d);
  for(let i=0;i<4;i++){
    let extent=width*(.953+.063*C(i*2.46));
    add(stock.bow,ribbon,V(0,h*1.009,0),V(extent,extent,extent),i*.5*pi+.21+.08*S(i),true);
  }
  add(stock.core,ribbon,V(0,h+.036*width,0),V(width*.11,width*.066,width*.098),.4,true);
  return parts;
}
function wrappedParcel(w,h,d,paper=0x91232a,ribbon=0xd2a764){
  const group=new T.Group();
  for(let part of parcelParts(w,h,d,paper,ribbon)){
    const m=new T.Mesh(part.geometry,part.material);
    m.position.copy(part.position);m.scale.copy(part.scale);m.quaternion.copy(part.quaternion);
    group.add(m);
  }
  return group;
}

