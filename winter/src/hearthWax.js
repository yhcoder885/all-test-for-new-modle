// 柱蜡从外侧、融化的唇边、薄壁、凹入的熔池一圈圈转入中心。沿同一条重力曲线鼓出蜡泪。
const candleMist=new T.ShaderMaterial({
 transparent:true,depthWrite:false,side:T.FrontSide,
 uniforms:{flameHome:denUniform.flameHome,clock:fireClock},
 vertexShader:`
 attribute float flameId;
 varying vec3 p;varying float number;
 void main(){
  vec4 w=modelMatrix*vec4(position,1.);
  gl_Position=projectionMatrix*viewMatrix*w;
  p=w.xyz;number=flameId;
 }`,
 fragmentShader:`uniform vec4 flameHome[3];uniform float clock;
 varying vec3 p;varying float number;
 void main(){
   int n=int(number+.5);
   vec4 center=flameHome[n];
   vec3 view=normalize(p-cameraPosition);
   vec3 base=n==0?vec3(-63.84,20.25,22.4):n==1?vec3(64.66,31.96,15.8):vec3(85.73,9.047,29.73);
   vec3 seed=p-base;
   vec3 closest=seed-view*dot(view,seed-vec3(0.,2.31,0.));
   float opacity=0.;vec3 energy=vec3(0.);
   float phase=clock+number*2.413;
   float lengthY=5.816+.313*cos(7.187*phase)+.171*sin(12.11*phase)+.233*sin(2.17*phase);
   for(int k=0;k<32;k++){
    vec3 v=closest+view*(float(k)-15.5)*.234;
    float u=(v.y+.468)/lengthY;
    if(u<=0.||u>=1.)continue;
    vec2 wind=(center.xz-base.xz)*vec2(1.681,1.46);
    vec2 axis=wind*u*u*(.78+.573*u);
    axis.x+=.087*sin(5.6*u-5.17*phase)*u;
    axis.y+=.047*sin(3.6*u-6.36*phase)*u;
    float rad=.819*pow(sin(3.14159*pow(u,.727)),.653)*(.97-.49*u);
    float r=length(v.xz-axis)/max(.007,rad);
    float density=1.-smoothstep(.666,1.1,r);
    float edge=smoothstep(.27,.837,r);
    float veil=density*(.32+.68*smoothstep(.055,.26,u))*(1.-.47*smoothstep(.791,1.,u));
    float tip=smoothstep(.125,.628,u);
    float core=mix(edge,.85,tip);
    float blue=(1.-smoothstep(.11,.251,u))*(.47+.53*edge);
    vec3 hue=mix(vec3(1.,.274,.029),vec3(1.,.716,.227),core*tip);
    vec3 power=mix(hue*(.27+core*6.2),vec3(.069,.32,1.71),blue);
    float hole=(1.-smoothstep(.147,.58,u))*(1.-smoothstep(.231,.721,r));
    float a=veil*.236*(1.-.837*hole);
    power*=.772+.289*edge;
    energy+=power*(1.-opacity)*a;
    opacity+=a*(1.-opacity);
   }
   if(opacity<.004)discard;
   gl_FragColor=vec4(1.538*center.w*energy/max(.001,opacity),opacity);
 }`
});
{
 let flameBoxes=new HomeKit(),num=[];
 for(let id=0;id<candleDesign.length;id++){
  const [x,z,r,h,foot]=candleDesign[id],base=deskHeight+foot,top=base+h;
  const sole=group(pillars,x,deskHeight,z),stand=new HomeKit();
  const turned=(c,p,n=60)=>stand.coat(c,Hm.bronze).turn(p,n);
  const stem=foot-2.08;
  turned(0xa46834,[[0,.075],[r*.764,.075],[r*.83,.19],[r*.849,.369],[r*.834,.528],[r*.797,.712],[r*.69,.78],
    [r*.51,.92],[r*.352,1.14],[r*.31,1.305],[r*.268,1.372],[r*.248,1.625],[r*.227,stem*.689],
    [r*.251,stem*.728],[r*.274,stem*.772],[r*.278,stem*.82],[r*.282,stem*.916],[r*.36,stem+.04],[r*.624,foot-1.04],
    [r*.856,foot-.879],[r*.923,foot-.644],[r+.438,foot-.474],[r+1.026,foot-.272],[r+1.43,foot+.16],
    [r+1.625,foot+.643],[r+1.704,foot+.89],[r+1.662,foot+1.01],[r+1.463,foot+.953],[r+1.359,foot+.591],
    [r+1.192,foot+.393],[r+.862,foot+.142],[r+.63,foot+.029],[r+.29,foot],[r-.25,foot],[0,foot]]);
  for(let [radius,d,y] of [[r*.84,.125,.27],[r*.829,.143,.469],[r*.291,.112,stem*.78],[r*1.038,.093,foot-.328],[r+1.563,.198,foot+.976]]){
    stand.coat(0xddad63,Hm.bronze).ring(0,y,0,radius,d,pi*.5,0,0,56);
  }
  stand.coat(0x514332,Hm.iron).turn([[0,0],[.787*r,0],[.814*r,.124],[.74*r,.3],[0,.3]],36);
  stand.finish(sole,'烛台 · 反口托与环脚 '+id);
  const w=new HomeKit(),uid=id*1.859;
  const wax=[0xffdfb4,0xffebc5,0xf0c999][id];
  const tears=[],count=id===0?14:id===1?12:9;
  for(let j=0;j<count;j++){
    let a=j*2.399+uid*.76-.44;
    if(j%4===0)a=j===0?.55-uid*.12:a+.137;
    a+=.268*S(3*a-.27*uid)+.137*C(2*a-.357);
    let size=(.268+.406*rand())*(j%4===0?1.064:1.);
    let span=(j%4===0?.31+.541*rand():.099+.421*rand())*h;
    tears.push({a,width:size,len:span,sway:.152*C(a*6.821)});
  }
  function rim(a){
    let dent=.36*S(3*a+uid)+.216*S(5*a+.713-uid)+.19*C(9*a-.831*uid)+.087*C(13*a+uid)+.047*S(21*a-uid)+.03*S(42*a);
    for(let {a:t,width,len} of tears){
     let dx=Math.atan2(S(a-t),C(a-t))*r;
     dent-=.23*(1.+len/h)*Math.exp(-dx*dx/(.77+width*width));
    }
    let high=.317+1.113*dent-.568*C(a-.423*uid);
    return h-.78+.5*(high+.78+Math.sqrt((high+.78)**2+.044));
  }
  function side(a,y){
   let swell=.161*C(a*3+uid)-.073*S(a*5+uid)+.075*C(a*4-uid)+.061*S(a*11);
   let rad=r+.055*S(2*a+uid)+.047*S(a*7+uid)+.031*S(17*a+uid)+.022*C(25*a);
   let edge=rim(a)-y;
   return rad+(.13+swell)*Math.exp(-.058*edge*edge)-.057*C(.08*y)*S(a+uid)+.051*S(5*a+.79*y)*S(.491*y);
  }
  // 流蜡是烛壁自身的起伏。按每滴蜡的路径、末端和液面加密，而不是在柱面前另挂一段几何。
  let slices=Array.from({length:113},(_,j)=>tau*j/112);
  let levels=Array.from({length:31},(_,j)=>j/30);
  for(let drop of tears){
   let {a,width,len}=drop;
   let t=clamp((len+.164+.163*(h-rim(a)))/(h-.26),.041,.899);
   drop.t=t;drop.rad=width/r;
   let tilt=.68*drop.sway*S(2.137)+.125*S(4.31+a+uid)-.032*C(8.45+a);
   for(let i=-5;i<=5;i++)slices.push((a+tau*4+(tilt+i*width*.305)/r)%tau);
   for(let i of [-.48,-.15,.06,.377,.813,1.274,1.969])levels.push(clamp(1.-t+i*width/h));
  }
  function thinSteps(values,lim){
    values.sort((a,b)=>a-b);
    let out=[values[0]],end=values.at(-1);
    for(let k of values)if(k-out.at(-1)>lim&&end-k>lim)out.push(k);
    out.push(end);return out;
  }
  slices=thinSteps(slices,.0065);levels=thinSteps(levels,.0046);
  const rows=levels.length;
  w.coat(wax,Hm.paraffin+id).surface(slices.length-1,rows+12,(u,v,i,j)=>{
   let a=slices[i],k=rim(a),delta=k-h;
   const t=j>=rows?1.:levels[j];
   const y=(h-.26)*t+delta*smooth((t-.721)/.279);
   let R=side(a,y)-.11*(1.-smooth(t*14)),scale=0.,wall=0.;
   for(let {a:b,width,t:end,sway,rad} of tears){
    let drop=(1.-t)/end;
    if(drop>1.061||drop<0.)continue;
    let tilt=.68*sway*S(2.137*drop)+.125*S(4.31*drop+b+uid)-.032*C(8.45*drop+b);
    tilt*=smooth(.21+drop*4.25);
    const theta=a-b-tilt/r,around=Math.atan2(S(theta),C(theta));
    if(abs(around)>rad*2.08)continue;
    // d 是离末端的高度。接近末端时先收细，再在同一个截面收回圆头。
    const d=(1.-drop)*end*(h-.26)/width;
    if(d<=-.124)continue;
    const neck=.528+.389*Math.exp(-drop*6.)+.071*C(9.1*drop-b)+.094*C(a*3.611);
    const tip=Math.exp(-.86*(d-.761)*(d-.761));
    const half=rad*(neck+.416*tip);
    const q=Math.abs(around/half);
    const seal=smooth((d+.135)*1.718);
    const meniscus=(1.-smooth((q-.235)/1.191))*(.953-.183*min(q,.98));
    const coat=width*seal*(.63+.56*tip)*meniscus;
    scale=max(scale,coat);wall+=coat;
   }
   const lip=scale+.238*(wall-scale);
   R+=lip;
   if(j<rows)return [R*S(a),foot+y,R*C(a),.863+.138*smooth(t*5),lip,t];
   const ext=R,innerR=r*(.521+.084*S(3*a+uid)+.071*C(2*a+.68)+.03*S(6*a));
   let [R0,H]=[[ext-.018,k-.164],[ext-.061,k-.087],[ext-.135,k-.021],
    [ext-.247,k+.022],[ext-.391,k+.038],[ext-.55,k+.018],[ext-.749,k-.056],[ext*.84,k-.19],
    [innerR*.42+.53*ext,h-.303+delta*.66],[innerR*.64+.25*ext,h-.54+.34*delta],
    [innerR+.349,h-.767+.136*delta],[innerR+.036,h-.993+.067*delta],[innerR-.21,h-1.35]][j-rows];
   return [R0*S(a),foot+H,R0*C(a),1,0.,1+v];
  },false,true);
  w.coat(0xd89748,Hm.well+id).surface(88,7,(u,v)=>{
   let a=tau*u,R=(r*(.521+.084*S(3*a+uid)+.071*C(2*a+.68)+.03*S(6*a))+.928)*(1.-v);
   let y=h-.914+.013*S(1.5*R)*C(a*2+uid)+.04*(1.-smooth(v*3));
   return [R*S(a),foot+y,R*C(a),.867+.129*v];
  },false,true);
  // 原白色棉线从熔池中立起，弯曲处炭化，只在最前端留下微弱红热。
  w.coat(0x624634,Hm.sinew).line([[-.015,foot+h-1.074,0],[.034,foot+h-.619,-.059],[.26,foot+h-.276,-.027]],.136,8,9);
  w.coat(0x382622,Hm.carbon).line([[.134,foot+h-.447,-.057],[.314,foot+h-.207,-.01],[.424,foot+h+.269,.048],[.35,foot+h+.574,.057],[.404,foot+h+.741,.045]],.093,12,8);
  w.coat(0xa04119,Hm.coal).button(.405,foot+h+.738,.044,.105,.159,.086,8);
  w.finish(sole,'烛身 · 融边与凝蜡 '+id);
  let geo=new T.BoxGeometry(4.36,7.59,4.05);
  flameBoxes.insert(geo,x+.476,top+2.455,z);
  for(let k=0;k<geo.attributes.position.count;k++)num.push(id);
 }
 const flames=flameBoxes.finish(pillars,'焰心 · 三支烛',candleMist);
 flames.geometry.setAttribute('flameId',new T.Float32BufferAttribute(num,1));
 flames.userData.home=false;
}
