// 一匹雪橇上的彩绘板、镀铜边、钢底滑条、支架和绗缝座椅采用同一套本地坐标。
// 木板沿上下两根样条放样，纵边做圆角，内舷与箱底有厚度。
function cutterShell(){
 const body=accessories();
 const {add,ribbon}=body;
 const varnish=0x8b2025,mahogany=0x4e211b,bronze=0xc38a45,gilt=0xeab76d,seat=0x632421,leather=0x5a3023;

 function edgeStrip(pts,dye,half,guide=[0,0,1],id=9,width=half,n=40,k=9){
   ribbon(pts,dye,width,half,guide,id,n,k);
 }
 function fasten(p,r=.017,dye=gilt){add(small,dye,9,V(...p),V(r,r,r*.67));}
 function slat(pos,size,color=mahogany,round=.018,id=12,orientation=new T.Euler(),tuft=0){
   let L=size[0]/2,H=size[1]/2,D=size[2]/2;
   const geom=new T.BoxGeometry(1,1,1,tuft?15:4,tuft?13:4,tuft?22:4);
   const p=geom.getAttribute('position');
   let colors=[];
   const brim=(u,scale)=>Math.sign(u)*scale*(1.-(1.-2.*abs(u))**2);
   for(let j=0;j<p.count;j++){
     let x=brim(p.getX(j),L),y=brim(p.getY(j),H),z=brim(p.getZ(j),D);
     const radius=min(round,L*.92,H*.91,D*.92);
     const ax=clamp(x,-L+radius,L-radius),ay=clamp(y,-H+radius,H-radius),az=clamp(z,-D+radius,D-radius);
     const n=V(x-ax,y-ay,z-az).normalize().multiplyScalar(radius);
     let a=ax+n.x,b=ay+n.y,c=az+n.z;
     const press=(tuft===1?x:y);
     let tone=.965+.027*C(4.19*press+12.7*c);
     if(tuft){
       const d=Math.cos(31.*c+21.*press),e=Math.cos(31.*c-21.*press);
       let pad=.011*(.5-.5*d)*(.5-.5*e)-.014*Math.exp(-4*(2.-d-e));
       let fade=smooth(.05*(tuft===1?y/H:x/L)+.95);
       pad*=fade;tone+=7.9*pad;
       // 绗缝在驾驶者两腿和腰背下轻微压陷，转折处保留接触暗部。
       const weight=tuft===1?Math.exp(-((x+.026)**2)/.107-(c*c)/.031):Math.exp(-((y+.11)**2)/.093-(c*c)/.042);
       const sink=weight*(tuft===1?smooth((y+.018)/.054):smooth((x+.022)/.048));
       pad-=.0126*sink;tone*=1.-.73*sink;
       if(tuft===1)b+=pad;else a+=pad;
     }
     colors.push(tone,tone,tone);
     p.setXYZ(j,a,b,c);
   }
   geom.computeVertexNormals();
   geom.setAttribute('color',new T.Float32BufferAttribute(colors,3));
   add(geom,color,id,V(...pos),V(1,1,1),orientation);
 }
 const top=new T.CatmullRomCurve3(tub.map(([x,l,h,b])=>V(x,h,b)));
 const bottom=new T.CatmullRomCurve3(tub.map(([x,l,h,b])=>V(x,l,b-.148)));
 const section=Array.from({length:55},(_,k)=>[top.getPoint(k/54),bottom.getPoint(k/54)]);
 for(let s of [-1,1]){
    function shellPoint(k,y,offset){
       let [a,b]=section[k],p=b.clone().lerp(a,y);
       p.z=s*(p.z+offset+.013*S(y*pi));
       return p.toArray();
    }
    const yard=[[0,-.026],[.012,-.008],[.029,-.003],[.087,0],[.236,0],[.419,0],[.761,0],[.968,-.001],[.989,-.004],[1,-.021],[1,-.044],[.978,-.059],[.918,-.061],[.778,-.061],[.233,-.062],[.027,-.06],[.009,-.056],[.001,-.045]];
    const panel=atelier(section,yard.length,([a,b],u,j)=>{
       const index=Math.round((u+pi)*yard.length/tau)%yard.length;
       const [y,offset]=yard[index];
       const p=shellPoint(j,y,offset);
       const tone=(index>10?.77:1.)*(.966-.379*Math.exp(-((y-.072)**2)/.015));
       return [...p,tone,tone,tone];
    });
    panel.computeVertexNormals();add(panel,varnish,12);
    const band=(y,bias)=>section.map((p,j)=>shellPoint(j,y,bias));
    // 黑檀槽、黄铜包角和金漆双线围合一圈。
    edgeStrip(band(.988,-.03),bronze,.033,[0,0,1],9,.044,83,12);
    edgeStrip(band(.899,-.003),mahogany,.014,[0,0,1],12,.017,67,8);
    edgeStrip(band(.899,.009),gilt,.0067,[0,0,1],9,.01,75,8);
    edgeStrip(band(.081,-.013),mahogany,.032,[0,0,1],12,.038,78,10);
    edgeStrip(band(.081,.019),bronze,.0127,[0,0,1],9,.0081,72,8);
    edgeStrip(band(.153,.001),gilt,.0053,[0,0,1],9,.0062,73,6);
    for(let j=4;j<52;j+=6){
       const p=shellPoint(j,.611,.022);
       const m=V(...p);
       add(new T.TorusGeometry(.049,.008,6,17),bronze,9,m,V(1,1,1),new T.Euler(-.183*s,0,0));
       add(small,mahogany,12,m,V(.047,.047,.027));
       bead(sleigh,p[0],p[1],p[2]+s*.023,.03,cream,.413);
       for(let k of [.228,.812])fasten(shellPoint(j,k,.004),.011);
    }
    for(let [index,h] of [[6,.321],[23,.321],[40,.324]]){
       const leaves=[[0,0],[1.61,.087],[4,.147],[5.34,.109],[5.61,.034],[4.81,-.009],[4.33,.04],[4.69,.08]];
       for(let side of [-1,1]){
         const ornament=leaves.map(([i,y])=>shellPoint(Math.round(index+i*side),h+y,.009));
         ribbon(ornament,bronze,.0067,.0057,[0,0,1],9,16,7,u=>1.1-.51*u);
       }
       fasten(shellPoint(index,h,.012),.022);
    }
    const rail=[[-1.945,-.58],[-1.591,-.717],[-.87,-.742],[.34,-.756],[.784,-.735],[1.244,-.616],[1.548,-.399],[1.669,-.168],[1.629,-.028],[1.536,.042],[1.419,.023],[1.344,-.079]];
    const skid=(d,z)=>rail.map(([x,y])=>[x,y+d,z*s]);
    edgeStrip(skid(0,.592),0x63351f,.054,[0,0,1],12,.068,84,14);
    edgeStrip(skid(-.057,.592),0xb8c3bd,.012,[0,0,1],9,.059,86,10);
    edgeStrip(skid(.021,.66),bronze,.006,[0,0,1],9,.008,83,6);
    fasten([1.344,-.07,.592*s],.059);
    const arm=[[-1.438,.78,.63*s],[-1.13,.927,.673*s],[-.792,.919,.686*s],[-.468,.737,.679*s],[-.101,.338,.677*s],[.275,.241,.651*s],[.643,.292,.653*s],[.942,.492,.612*s]];
    edgeStrip(arm,mahogany,.035,[0,0,1],12,.041,62,11);
    edgeStrip(arm.map(([x,y,z])=>[x,y+.034,z]),gilt,.008,[0,0,1],9,.029,61,8);
    for(let k=1;k<6;k++){
       let [x,y,z]=arm[k],foot=top.getPointAt(clamp((x+1.54)/2.52));
       if(y<foot.y+.055)continue;
       edgeStrip([[x,y,z],[x-.053,(y+foot.y)*.5,z+.011*s],[x,foot.y,foot.z*s]],bronze,.018,[0,0,1],9,.017,9,8);
    }
    for(let dir of [-1,1]){
       const anchor=[[.49*dir,-.386,.455*s],[.51*dir,-.497,.49*s],[.609*dir,-.598,.537*s],[.856*dir,-.684,.593*s]];
       edgeStrip(anchor,0x915e36,.052,[0,0,1],9,.046,14,8);
       const brace=[[.92*dir,-.362,.465*s],[.816*dir,-.481,.524*s],[.723*dir,-.581,.565*s],[.449*dir,-.691,.594*s]];
       edgeStrip(brace,mahogany,.044,[0,0,1],12,.043,14,8);
       edgeStrip(brace.map(([x,y,z])=>[x,y,z+.041*s]),bronze,.009,[0,0,1],9,.011,14,6);
       fasten([.68*dir,-.575,.604*s],.033);
       for(let x of [.446,.872])fasten([x*dir,-.747,.658*s],.016);
    }
 }
 // 舟底的九块白蜡木板沿滑行方向铺设，横梁上的黄铜托板和包箍承受弯木架的推力。
 const treeRing=[0x80472c,0x663521,0x734529,0x613119,0x844b2f];
 for(let j=-4;j<=4;j++)slat([-.267,-.383,j*.1147],[2.326,.076,.1144],treeRing[(j+5)%5],.006,14);
 for(let s of [-1,1]){
   const cross=s*.68;
   slat([cross,-.432,0],[.178,.029,1.213],0x905735,.007,9);
   for(let d of [-1,1]){
     const z=d*.329;
     slat([cross,-.515,z],[.144,.167,.066],bronze,.012,9);
     add(cyl,0xa97251,9,V(cross,-.599,z),V(.022,.016,.022));
     add(small,0xc39161,9,V(cross,-.608,z),V(.016,.009,.016));
   }
   // 护沿镶铜，鞋跟和前掌下各一条带沟槽的硬木踩条。
   slat([-.278,-.428,.451*s],[2.21,.039,.073],0x47241b,.007,14);
   slat([-.278,-.447,.451*s],[2.207,.009,.019],0xb17e45,.004,9);
   for(let i=0;i<6;i++)add(small,0xb88153,9,V(-1.291+.396*i,-.427,.385*s),V(.013,.007,.013));
 }
 slat([.493,-.287,0],[.482,.118,.642],0x552b1c,.014,14);
 slat([.493,-.229,0],[.487,.012,.653],0x43231a,.005,14);
 for(let x of [.34,.688])slat([x,-.222,0],[.017,.006,.645],bronze,.002,9);
 for(let s of [-1,1]){
   slat([.493,-.222,.312*s],[.482,.008,.015],bronze,.003,9);
   for(let j=0;j<9;j++)slat([.493,-.223,(.039+j*.021)*s],[.313,.004,.008],0x301914,.002,14);
 }

 slat([-1.421,.228,0],[.112,.991,1.218],varnish,.026,12,new T.Euler(0,0,.129));
 slat([.889,.075,0],[.087,.793,1.171],varnish,.034,12,new T.Euler(0,0,-.175));
 for(let [x,y] of [[-1.477,.724],[.967,.467]])edgeStrip([[x,y,.621],[x-.012,y+.032,0],[x,y,-.621]],bronze,.031,[0,1,0],9,.027,24,10);
 for(let z of [-.54,.54]){
   edgeStrip([[-1.565,.738,z],[-1.533,.404,z],[-1.48,.047,z],[-1.426,-.285,z]],gilt,.017,[0,0,1],9,.016,15,9);
 }
 slat([-.056,.021,0],[.546,.204,1.121],0x593020,.029);
 slat([-.012,.155,0],[.566,.138,1.098],seat,.049,11,new T.Euler(),1);
 slat([-.31,.477,0],[.134,.667,1.031],seat,.048,11,new T.Euler(0,0,.131),2);
 edgeStrip([[.266,.163,-.53],[.271,.161,0],[.266,.163,.53]],0xac713b,.006,[0,1,0],11,.007,12,7);
 edgeStrip([[-.333,.806,-.477],[-.344,.811,0],[-.333,.806,.477]],0x996442,.005,[0,1,0],11,.006,12,7);
 for(let side of [-1,1])slat([.68*side,-.518,0],[.131,.153,1.248],0x673324,.025);
 slat([-.939,-.044,0],[.889,.564,.921],leather,.061,11);
 const bay=[[-1.412,.036,-.419],[-1.388,.663,-.428],[-1.326,.737,-.439],[-.928,.767,-.446],[-.689,.732,-.427],[-.489,.558,-.399]];
 for(let side of [-1,1])ribbon(bay.map(([x,y,z])=>[x,y,z*side]),leather,.019,.004,[0,0,1],11,27,7);
 const ropes=[[.313,-.51],[.267,-.478],[.083,-.475],[-.261,-.473]];
 for(let s of [-1,1])edgeStrip(ropes.map(([y,z])=>[-1.494-.124*y,y,z*s]),bronze,.023,[1,0,0],9,.006,9,6);
 // 尾门外有薄板、锁钩、系绳和星纹包角，滑条末端留出能在背后辨认的发光喷口。
 const rear=(z,y,lift=0)=>[-1.477-.129*(y-.228)-lift,y,z];
 const brassWire=(shape,dye,r=.008,n=23)=>edgeStrip(shape,dye,r,[1,0,0],9,r,n,7);
 for(let h of [-.162,-.117,.588,.633]){
   const line=[-.559,-.317,0,.317,.559].map(z=>rear(z,h,.006));
   brassWire(line,h<.6&&h>-.158?bronze:gilt,.009);
 }
 const badge=new T.TorusGeometry(.164,.011,7,42);
 add(badge,bronze,9,V(...rear(0,.216,.012)),V(1,1,1),new T.Euler(0,.5*pi,.129,'ZXY'));
 add(new T.TorusGeometry(.142,.005,6,36),gilt,9,V(...rear(0,.216,.021)),V(1,1,1),new T.Euler(0,.5*pi,.129,'ZXY'));
 for(let k=0;k<8;k++){
   const a=k*pi*.25,L=k%2?.081:.137;
   const shape=[[.017,.021],[.049,.025],[L,0],[.049,-.025],[.017,-.021]].map(([r,d])=>rear(r*S(a)+d*C(a),.216+r*C(a)-d*S(a),.02));
   brassWire(shape,gilt,.0067,12);
 }
 add(small,0xdb9252,9,V(...rear(0,.216,.031)),V(.022,.03,.03));
 for(let s of [-1,1]){
    const curl=[[.173,.227],[.262,.369],[.431,.384],[.479,.278],[.412,.209],[.353,.252],[.374,.311]];
    brassWire(curl.map(([z,y])=>rear(z*s,y,.014)),bronze,.01,26);
    brassWire(curl.map(([z,y])=>rear(z*s,.431-y,.014)),gilt,.006,24);
    brassWire([[.528,-.229],[.528,.029],[.528,.298],[.528,.684]].map(([z,y])=>rear(z*s,y,.014)),gilt,.013,22);
    for(let h of [-.073,.493])add(small,bronze,9,V(...rear(s*.468,h,.01)),V(.013,.022,.022));
    const reinforcement=[[-1.353,-.302,.551*s],[-1.36,-.476,.576*s],[-1.507,-.621,.583*s],[-1.68,-.653,.59*s]];
    edgeStrip(reinforcement,bronze,.025,[0,0,1],9,.033,23,10);
    edgeStrip(reinforcement.map(([x,y,z])=>[x-.004,y,z+.029*s]),gilt,.006,[0,0,1],9,.008,19,6);
    for(let j of [0,1,2]){
      add(new T.TorusGeometry(.063-j*.004,.011,7,20),j===1?bronze:gilt,9,V(-1.923-.018*j,-.588+.004*j,.592*s),V(.98,.926,1),new T.Euler(0,.5*pi,-.226,'ZXY'));
    }
    add(sphere,0xf7c470,9,V(-1.955,-.579,.592*s),V(.019,.052,.049));
    bead(sleigh,-1.973,-.576,.592*s,.033,cream,.387);
    const front=[[.364,.333],[.417,.219],[.353,.168],[.297,.182],[.283,.246],[.319,.266]];
    const point=(y,z)=>[.935+.181*(y-.075),y,z*s];
    brassWire(front.map(([z,y])=>point(y,z)),gilt,.006,16);
    edgeStrip([[1.018,.426,.473*s],[1.095,.213,.537*s],[1.246,-.123,.58*s],[1.392,-.064,.591*s]],bronze,.021,[0,0,1],9,.028,13,7);
 }
 // 四个底盒压在皮箱上，较高的一盒跨在四角。双皮带绕过盒盖，避开丝带花结。
 const x0=-.956;
 const hitch=[[.236,-.476],[.619,-.469],[.67,-.433],[.687,-.406],
   [.687,-.238],[.706,-.201],[1.082,-.195],[1.121,-.191],[1.127,-.131],[1.127,.131],
   [1.121,.191],[1.082,.195],[.706,.201],[.687,.238],[.687,.406],[.67,.433],[.619,.469],[.236,.476]];
 for(let side of [-1,1]){
   const x=x0+.123*side;
   ribbon(hitch.map(([y,z])=>[x,y,z]),0x653924,.019,.005,[1,0,0],11,56,8);
   for(let d of [-1,1]){
     const rim=hitch.map(([y,z])=>[x+.012*d,y+.0037,z+.0037*Math.sign(z)]);
     ribbon(rim,0xa07546,.0018,.0018,[1,0,0],11,54,5);
     add(new T.TorusGeometry(.026,.0043,6,16),gilt,9,V(x,.844,.205*d),V(.84,1.21,1));
     add(cyl,bronze,9,V(x,.849,.209*d),V(.0037,.045,.0037),new T.Euler(0,0,pi*.5));
   }
 }
 // 一条折叠格毯搭在靠背上，压痕沿坐垫转角，边缘加厚，短穗落在车内。
 const fold=[[-.442,.584],[-.438,.707],[-.427,.789],[-.403,.823],[-.354,.838],[-.303,.835],[-.269,.823],[-.241,.781],[-.22,.64],[-.201,.475],[-.179,.394],[-.162,.342]];
 const curve=new T.CatmullRomCurve3(fold.map(([x,y])=>V(x,y,-.356)));
 const lengths=Array.from({length:37},(_,i)=>{
   const k=i/36,p=curve.getPointAt(k),t=curve.getTangentAt(k);
   return [p,V(-t.y,t.x,0),k];
 });
 const lap=(p,n,u,v,offset)=>{
   const z=v*.121;
   const crease=.0097*S(v*9.976+u*.146)+.0041*C(16*v+.79*u)+.0037*S(4*v-1.47*u);
   const tassel=.0127*(S(5.43*v+.5)+.326*C(16*v+.31))*smooth((u-.76)/.238);
   return p.clone().addScaledVector(n,offset+crease).add(V(.009*v*v,tassel,z+.016*S(7*u)));
 };
 const blanket=atelier(lengths,40,([p,n,u],q)=>{
   const edge=S(q),v=C(q),thickness=.0124*Math.sign(v)*Math.pow(abs(v),.346);
   const point=lap(p,n,u,edge,thickness);
   const shade=.934+.063*S(edge*9.976+u*.146)+.104*C(16*edge+.79*u);
   return [point.x,point.y,point.z,shade,shade,shade];
 });
 add(blanket,0x364f51,15);
 const [last,w]=lengths.at(-1);
 for(let j=-12;j<=12;j++){
    const left=lap(last,w,1,j/12,0);
    const middle=left.clone().add(V(.008,-.022,.0017*S(j)));
    const drop=left.clone().add(V(.013+.006*C(j),-.044+.007*S(j*43.7),.003*S(j)));
    ribbon([left.toArray(),middle.toArray(),drop.toArray()],0xb78f62,.0029,.0023,[1,0,0],5,4,5,u=>1-.5*u);
 }
 const shell=body.build();
 shell.userData.bothSides=true;
 tailor(sleigh,shell,0xffffff,0,0,0,1,1,1);
}
cutterShell();
for(let j=0;j<5;j++){
 const pack=group(sleigh,j===4?-.956:-1.188+(j%2)*.464,.455+(j===4?.438:0),j===4?0:(j<2?-.238:.238));
 pack.rotation.y=(j===4?.009:.029)*S(j*13.);
 let paper=[0x9c281b,0x214b36,0x912332,0x763425,0x225064][j];
 if(!sharedParcel(pack,.377,.433,.368,paper,trim)){
   B(pack,paper,0,0,0,.384,.452,.385);
   B(pack,paper,0,.187,0,.402,.087,.403);
   B(pack,trim,0,0,0,.071,.47,.409);B(pack,trim,0,0,0,.408,.471,.049);
   const bow=group(pack,0,.104,0);giftBow(bow);
 }
}
