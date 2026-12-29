uniform float interior,skyTime,enchantment;
uniform sampler2D selene;
varying vec3 p;
const vec3 moon=vec3(-.28114,.38658,-.87859);
float polarHash(vec2 v){
 vec3 z=fract(v.xyx*vec3(.132186,.103167,.192947));
 z+=dot(z,z.yzx+37.861);
 return fract((z.x+z.z)*z.y);
}
float vapor(vec2 p0){
 vec2 ip=floor(p0),d=fract(p0);d=d*d*(3.-2.*d);
 return mix(mix(polarHash(ip),polarHash(ip+vec2(1.,0.)),d.x),
    mix(polarHash(ip+vec2(0.,1.)),polarHash(ip+vec2(1.)),d.x),d.y);
}
// 星光按投影面积滤波。像素大于投影恒星时，维持亮度积分，只有微小的大气闪烁。
vec3 pinpricks(vec2 uv,float seed,float threshold,float time){
 vec2 texel=fwidth(uv);
 float footprint=.5*dot(texel,texel);
 vec2 i=floor(uv),cell=fract(uv)-.5;
 float m=polarHash(i+seed);
 float weight=smoothstep(threshold,1.,m);
 float size=.0019+.006*weight;
 float variance=size+.21*footprint;
 vec2 shift=.416*(vec2(polarHash(i+17.46),polarHash(i-6.18))-.5);
 float d=dot(cell-shift,cell-shift);
 float base=exp(-d/variance)*size/variance;
 float halo=.063*exp(-d/(.037+footprint*.21))*(.037/(.037+.21*footprint));
 vec3 spectral=mix(vec3(.551,.731,1.),vec3(1.,.839,.599),smoothstep(.461,.768,polarHash(i+.917)));
 return spectral*weight*(base+halo)*(.966+.093*sin(8.11*time+176.8*m+dot(i,vec2(3.78,1.434))));
}
vec3 moonFace(vec3 n,float d){
 float radius=.0338;
 float penumbra=max(.000116,fwidth(d)*.64);
 float edge=1.-smoothstep(radius-penumbra,radius+penumbra,d);
 vec3 glow=vec3(.835,.831,.761)*(.083*exp(-5.98*d)+.121*exp(-23.37*d)+.132*exp(-42.8*abs(d-.0304)));
 if(edge<=0.)return glow;
 vec3 tangent=normalize(cross(moon,vec3(.0,1.,.0)));
 vec3 normal=normalize(cross(tangent,moon));
 vec2 face=vec2(dot(n,tangent),dot(n,normal))/radius;
 face=mat2(.967,-.254,.254,.967)*face;
 float z=sqrt(max(.0001,1.-dot(face,face)));
 vec3 q=normalize(vec3(face,z));
 vec2 ll=vec2(.5+.159154943*atan(q.x,q.z),.5+.318309886*asin(q.y));
 vec3 tex=texture2D(selene,ll,-.312).rgb;
 float albedo=clamp(pow(max(.23,dot(tex,vec3(.31,.53,.16))),2.442),.055,.783);
 // 近满月。保留球面漫反射的掠射亮度与很窄的欠照边缘。
 float incidence=dot(q,normalize(vec3(.259,.197,.936)));
 float scatter=clamp(incidence/(max(.0,incidence)+z+.031),.0,.86);
 float solar=(.217*max(.0,incidence)+1.413*scatter)*smoothstep(-.061,.036,incidence);
 float intensity=(.096+2.16*solar)*albedo;
 return glow+edge*intensity*vec3(1.,.916,.791);
}
// 沿两片不同高度和方位的发光帘求出视线穿越点，按相对高度积分低空和高空的发光分量。
// 方向保持在世界坐标，发光帘基部复杂的横向褶皱向上逐渐扩散。
vec3 curtain(vec2 dir,float h,float tt,float index){
 vec2 basis=index>.5?vec2(.764,.645):vec2(.931,-.365);
 float east=dot(dir,basis);
 float north=dot(dir,vec2(-basis.y,basis.x));
 float p0=tt*(index>.5?.763:1.171)+4.681*index;
 float large=east+.263*sin(1.7*north+.376*tt);
 float ridge=.443+.128*index+.119*sin(3.77*large+1.61*north-.317*p0)+.062*cos(7.34*large-.63*p0);
 float y=h-ridge;
 float u=large+.106*y*sin(11.27*large+tt*.867)+.067*sin(7.51*large+1.318*p0);
 float fold=.0134*sin(u*29.27+north*2.69-p0)+.0153*sin(17.1*u-2.416*p0)+.0061*cos(u*47.97+p0);
 y-=fold;
 float distance=max(0.,y);
 float high=exp(-10.7*distance);
 float fine=sin(9.17*u-1.421*p0);
 float base=smoothstep(-.058,.012,y);
 float strand=u*65.+tt*2.073+2.087*index;
 float braid=vapor(vec2(strand,.578*tt+distance*.586));
 float filament=vapor(vec2(strand*3.887+5.,tt*.936+distance*1.84));
 float detail=1.-smoothstep(.741,2.131,fwidth(strand*3.887));
 float weight=.33+.528*braid+.155*detail*(2.*filament-1.)+.129*fine;
 weight*=.587+.413*sin(5.437*u+1.136*p0+2.354*north+.548*fine);
 float peak=.186+.814*smoothstep(-.38,.814,-north+.46*sin(4.618*large+p0));
 float fall=smoothstep(.044,.177,y+.14*index);
 vec3 green=mix(vec3(.012,.176,.121),vec3(.021,.135,.161),index);
 vec3 purple=vec3(.103,.046,.181);
 vec3 body=mix(green,purple,fall);
 float haze=.063*exp(-abs(y+.028)*5.231);
 return peak*weight*(base*high*body+body*haze)*smoothstep(.024,.263,h)*(1.-smoothstep(.793,.993,h));
}
uniform sampler2D alpineDistance;
// 从实际离开天空几何体的位置继续视线。只在前山之外叠两道地平线，二者的视差不同。
// 这些远峰的天空和积雪已按真实地形遮挡关系离线投影成双通道角度图。
vec3 horizonLine(vec3 origin,vec3 backing,float radius,float second,float wet){
 vec3 d=normalize(p-origin);
 vec2 heading=d.xz*inversesqrt(.000001+dot(d.xz,d.xz));
 float along=dot(p.xz,heading);
 float t=sqrt(max(.0,along*along+radius*radius-dot(p.xz,p.xz)))-along;
 vec2 q=p.xz+t*heading;
 float y=p.y+17.+t*d.y/max(.007,length(d.xz));
 float turn=atan(q.x,q.y)*.1591549431;
 vec2 st=vec2(turn+.00012207,y*.0302+.096);
 #if __VERSION__ >= 300
 vec2 dx=dFdx(st),dy=dFdy(st);
 dx.x=fract(dx.x+.5)-.5;dy.x=fract(dy.x+.5)-.5;
 vec4 ink=textureGrad(alpineDistance,st,dx,dy);
 #else
 vec4 ink=texture2D(alpineDistance,st);
 #endif
 float sampleH=mix(ink.x,ink.y,second);
 float shape=mix(ink.z,max(.0,ink.w*2.008-1.008),second);
 sampleH/=max(.03,shape);
 shape*=smoothstep(.041,.29,length(d.xz));
 float extreme=smoothstep(42.,54.84,length(cross(d,origin)))*smoothstep(42.,67.,length(origin));
 shape*=1.-extreme;
 shape*=.57+.43*smoothstep(-3.88,1.98,y);
 float color=smoothstep(.261,1.,sampleH);
 vec3 rock=mix(vec3(.018,.042,.089),vec3(.054,.092,.172),second);
 vec3 snow=mix(vec3(.157,.206,.291),vec3(.189,.221,.32),second);
 float thin=smoothstep(-.76,11.64,y);
 float weight=(.296+.397*thin)*(1.-.52*wet);
 vec3 distant=mix(rock,snow,color*(.763+.181*thin));
 vec3 mist=mix(vec3(.097,.143,.226),vec3(.088,.137,.251),second);
 return mix(backing,mix(mist,distant,weight),shape);
}

void main(){
 // 球外观众看到的是整个天穹。进入城镇后，恒星和月亮趋于无穷远，步行时不再跟着脚步产生大视差。
 vec3 origin=cameraPosition-vec3(0.,17.,0.);
 float interiorStep=1.-smoothstep(32.,91.,length(origin));
 vec3 n=normalize(p-origin*interiorStep);
 float h=n.y;
 float t=skyTime*.074;
 float moonAngle=distance(n,moon);
 vec3 horizon=vec3(.106,.173,.321);
 vec3 sky=mix(horizon,vec3(.0091,.019,.061),smoothstep(-.147,.437,h));
 sky=mix(sky,vec3(.0019,.004,.0231),smoothstep(.287,.94,h));
 vec2 dom=n.xz/max(.59,1.+h);
 vec2 dir=n.xz*inversesqrt(.00001+dot(n.xz,n.xz));
 vec3 lights=moonFace(n,moonAngle);
 float clear=smoothstep(.031,.284,h);
 lights+=clear*(1.336*pinpricks(dom*72.,.137,.972,t)+.536*pinpricks(dom*164.,.456,.922,t));
 float power=1.229+1.638*enchantment;
 lights+=power*(curtain(dir,h,t,0.)+.774*curtain(dir,h,t,1.));
 // 薄卷云和较低的破碎云，加在月亮、星点和极光之前，共用同一个透射率。
 vec2 layer=n.xz/(.143+max(h,-.027));
 vec2 uv=layer*1.784+vec2(.147*t,-.069*t);
 vec2 detail=mat2(.706,.707,-.707,.706)*uv+vec2(1.11,.297*t);
 float wind=.573*vapor(uv)+.266*vapor(detail*2.207)+.161*vapor(uv*5.874);
 float low=vapor(uv*1.35-.286*t);
 float ice=smoothstep(.419,.889,wind)*(.29+.382*low);
 float cirrus=vapor(uv*vec2(1.872,5.734)+vec2(17.86,3.31)+.181*t);
 ice+=.113*smoothstep(.41,.911,cirrus+.141*wind);
 ice*=smoothstep(-.061,.26,h);
 vec3 vapour=mix(vec3(.121,.161,.222),vec3(.046,.062,.116),smoothstep(.09,.846,h));
 vapour*=.53+.458*wind;
 vapour+=vec3(.401,.423,.52)*exp(-6.15*moonAngle);
 vec3 color=mix(sky+lights,vapour,ice);
 float roll=vapor(uv*.77+.946*t);
 float moisture=smoothstep(.328,.957,roll+.108*wind);
 color=horizonLine(origin,color,116.,1.,moisture);
 color=horizonLine(origin,color,77.5,.0,moisture);
 gl_FragColor=vec4(color,interior);
}
