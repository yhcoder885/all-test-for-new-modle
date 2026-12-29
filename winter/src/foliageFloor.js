// 雪下的林缘。只在二道林带的根际长出少量幼树和越冬果枝，避开湖上的镜头、路轨和建筑。
// 用与主枝相同的批次提交幼树细梢。近看能看见倒木折口、球果木鳞和果萼，远处合并。
function edgeGrowth(){
  const families=[],shrubs=[],airY=V(0,1,0);
  function build(kind,detail,tiny=false){
    const buf=newBuffer();
    const rnd=dice(264481+kind*731);
    const grain=dice(17453+kind*37);
    function dry(chain,r,w=.719,id=1){
      if(tiny&&r<.004) return;
      wood(buf,tiny&&chain.length>2?[chain[0],chain[chain.length>>1],chain[chain.length-1]]:chain,u=>r*(1.-.816*u),detail?6:tiny?3:4,w,id,kind*.421+chain[0].z);
    }
    function pebble(x,z,r,h,type){
      const warp=grain()*tau;
      const slices=detail?39:tiny?6:13;
      const tune=type*5.788;
      // 裸石有斜层、崩口和断裂纹。薄雪从肩部折回岩面，风化的下缘伸入硬雪。
      // 石面和雪各自按真实相邻曲面求法线，不直接拿截面的径向量照明。
      const wall=(layers,group)=>{
        const ice=group<4;
        if(tiny)layers=[layers[0],layers[Math.floor(layers.length*.61)],layers[layers.length-1]];
        else if(!detail)layers=layers.filter((p,i)=>!(i%2)||i===layers.length-1);
        const ring=layers.map(([span,lift,angle])=>{
          const row=[];
          for(let j=0;j<slices;j++){
            const a=tau*j/slices;
            const split=S(a*3+warp-lift*.634);
            const dent=pow(max(0,C(a*2+4.36*warp)),14);
            const wave=.092*C(3*a+warp+.67*lift)+.069*S(5*a-warp)+.048*S(2*a+tune);
            const chip=.023*S(9*a-3.61*lift)+.021*S(13*a+tune+2.63*lift)-dent*.067;
            const wide=span*(1.+wave+chip*(ice?.416:1));
            const crown=.132*C(a+warp)+.057*C(3*a+tune)+.062*S(6*a+tune);
            const bend=(ice?.082*S(a-1.51)+.051*C(4*a+tune):.045*split+.049*C(9*a+tune));
            const y=lift+span*(crown+bend+angle*.082*S(4*a+3.6*lift));
            const at=V(x+r*(wide*S(a)+.103*lift),h*y,z+.743*r*wide*C(a));
            row.push(at);
          }
          return row;
        });
        for(let k=0;k<layers.length;k++)for(let j=0;j<=slices;j++){
          const [span,lift,angle]=layers[k],a=tau*j/slices;
          const across=ring[k][(j+1)%slices].clone().sub(ring[k][(j+slices-1)%slices]);
          const along=ring[min(k+1,layers.length-1)][j%slices].clone().sub(ring[max(0,k-1)][j%slices]);
          const n=V().crossVectors(across,along).normalize();
          const bias=V(S(a)*angle,1.-angle,C(a)*angle).normalize();
          n.lerp(bias,ice?.328:.103).normalize();
          const at=ring[k][j%slices];
          const q=buf.vert(at,n,x+j/slices,at.y/h,group,.682+.286*lift,.41+.19*type);
          if(j&&k)buf.quad(q-slices-2,q-slices-1,q-1,q);
        }
      };
      wall([[.548,-.77,1],[.731,-.146,1],[.861,-.064,1],[.917,.038,.982],[.971,.223,.97],
          [.994,.318,.937],[.991,.413,.873],[.937,.521,.764],[.934,.637,.701],[.793,.739,.674],
          [.61,.891,.48],[.001,1.063,.02]],4.66);
      wall([[.629,.412,1],[.881,.435,1],[.973,.468,.974],[1.016,.537,.962],[1.032,.624,.934],
          [1.025,.718,.866],[.977,.822,.687],[.881,.907,.497],[.729,1.044,.296],[.418,1.152,.083],
          [.181,1.18,.041],[.001,1.188,0]],3.1);
    }
    // 翘起的老鳞片交错包住果轴，最顶端几层压紧。低处边缘埋进雪内。
    function cone(at,dir,r) {
      if(tiny)return;
      const tall=2.986*r;
      const front=dir.clone().normalize(),side=V().crossVectors(front,up).normalize();
      const high=V().crossVectors(front,side);
      const spin=grain()*tau;
      const across=a=>side.clone().multiplyScalar(C(a)).addScaledVector(high,S(a));
      const m=detail?8:6;
      for(let i=0;i<=6;i++)for(let j=0;j<=m;j++){
        const u=i/6,a=spin+tau*j/m;
        const k=[.18,.63,.74,.721,.616,.439,.006][i];
        const N=across(a);
        const pos=at.clone().addScaledVector(front,u*tall).addScaledVector(N,k*r);
        const v=buf.vert(pos,N,j/m,u,4.79,.422+.177*u,.155+.18*C(a+2*u));
        if(i&&j)buf.quad(v-m-2,v-m-1,v-1,v);
      }
      if(detail)for(let i=0;i<53;i++){
        const u=.055+.812*i/53,a=spin+i*2.4;
        const out=across(a),cross=across(a+pi*.5);
        const k=r*(.729+.358*S(pi*pow(u,.752)));
        const off=at.clone().addScaledVector(front,u*tall);
        let wear=.61+.25*grain();
        for(let j=0;j<3;j++)for(let s=-1;s<2;s++){
          const curl=[.378,.726,1][j];
          const width=[.2,.463,.337][j];
          const v=off.clone().addScaledVector(front,(.113+.099*j-.046*abs(s))*tall)
            .addScaledVector(out,k*(curl-.09*abs(s))).addScaledVector(cross,k*width*s);
          const n=out.clone().addScaledVector(cross,s*.61).addScaledVector(front,.14*j-.561).normalize();
          const q=buf.vert(v,n,s*.5+.5,j*.5,4.79,wear*(.56+.39*j),.2+j*.35);
          if(j&&s>-1)buf.quad(q-4,q-3,q-1,q);
        }
      }
    }
    function fruit(at,dir,size){
      if(tiny)return;
      const base=dir.clone().normalize();
      const side=V().crossVectors(base,right).normalize(),front=V().crossVectors(side,base);
      const color=grain();
      const m=detail?8:5;
      const profile=detail?[[0,.06],[.19,.69],[.54,1.],[.764,.91],[.976,.61],[1.074,.26],[1.022,.03]]:
        [[0,.053],[.521,1.],[.911,.704],[1.047,.04]];
      for(let i=0;i<profile.length;i++){
        const [height,width]=profile[i];
        for(let j=0;j<=m;j++){
          const a=tau*j/m,radial=side.clone().multiplyScalar(S(a)).addScaledVector(front,C(a));
          const v=at.clone().addScaledVector(base,height*size*2.23).addScaledVector(radial,width*size);
          const n=radial.clone().multiplyScalar(width).addScaledVector(base,height*1.97-1.).normalize();
          const w=buf.vert(v,n,j/m,height,4.91,.803+height*.198,color);
          if(i&&j)buf.quad(w-m-2,w-m-1,w-1,w);
        }
      }
      if(detail){
        const tip=at.clone().addScaledVector(base,size*2.378);
        dry([tip.clone().addScaledVector(base,-.23*size),tip.clone().addScaledVector(base,.28*size)],size*.238,.466);
      }
    }
    pebble(-.148,.042,.112,.083,kind);
    pebble(-.274,-.031,.073,.052,kind+3);
    if(kind===1){
      // 叶片脱落的越冬蔷薇，果枝在果萼上方回弯。细果梗从分叉的茎节长出。
      const root=V(.073,-.054,.057);
      for(let k=0;k<5;k++){
        const bend=tau*k/5+.437;
        const axial=V(C(bend),0,S(bend));
        const tip=root.clone().addScaledVector(axial,.128+.073*rnd()).addScaledVector(up,.27+.233*rnd());
        const stem=[root];
        for(let j=1;j<=5;j++)stem.push(point(root,tip,j*.2)
          .addScaledVector(axial,-.064*S(.734*j)+.019*C(2.31*j+k)));
        dry(stem,.0068);
        for(let j=2;j<=5;j++){
          const outset=stem[j].clone();
          const az=bend+1.141*j+1.12*rnd();
          const ray=V(C(az),.879+.534*rnd(),S(az)).normalize();
          const end=outset.clone().addScaledVector(ray,.079+.063*rnd());
          const fork=point(outset,end,.542).addScaledVector(up,.019);
          dry([outset,fork,end],.0034);
          if(j===4&&k%2){
            const nod=V(S(az),.243,C(az)).normalize();
            const bud=fork.clone().addScaledVector(nod,.033);
            dry([fork,bud],.00193,.672);
            fruit(bud,nod,.0086);
          }
          const forward=end.clone().sub(fork);
          if(j>3||rnd()<.27){
            fruit(end.clone().addScaledVector(forward,-.047),forward,.007+.005*rnd());
          }
          if(detail)for(let s of [-1,1]){
            const aux=fork.clone().addScaledVector(ray,.021).add(V(s*.013,.029,-.013*s));
            dry([fork,aux],.0018,.71);
          }
        }
      }
    }else if(!kind){
      const chain=[];
      for(let j=0;j<=13;j++){
        const t=j/13;
        chain.push(V(-.284+t*.632,-.017+.112*S(3.036*t)+.017*S(t*9)-.013*t,-.061+.122*S(3.426*t+.16)));
      }
      wood(buf,tiny?chain.filter((p,j)=>!(j%3)||j===13):chain,u=>.026-.018*u,detail?12:tiny?4:7,.846,4.23,.411);
      dry(chain.slice(2,10).map(p=>p.clone().add(V(.002,.014,0))),.011,.873,3.08);
      for(let [j,dx,h,dz] of [[3,.058,.072,-.08],[5,.103,.022,.126],
        [8,-.042,.081,.039],[9,.211,.076,-.088],[11,.126,.16,-.156]]){
        const p=chain[j],a=2.4*j;
        const head=p.clone().add(V(dx,h,dz));
        const mid=point(p,head,.53).add(V(.017,.017,.022*S(a)));
        const fold=point(mid,head,.624).add(V(-.012,-.008,.009*C(a)));
        dry([p,mid,fold,head],.006+.004*S(a));
        const spur=mid.clone().add(V(.04*C(a),.077*S(a),.031));
        dry([mid,spur],.0034);
        if(detail){
          const fork=point(mid,head,.371);
          dry([fork,fork.clone().add(V(.033*C(a),.025,.049*S(a)))],.0028,.721);
        }
      }
      const brace=chain[8].clone().add(V(.021,-.052,-.024));
      dry([chain[8],brace,brace.clone().add(V(.007,-.097,.006))],.0123,.768,4.23);
      cone(V(.17,.027,.136),V(.83,.049,-.437),.032);
      cone(V(.076,.022,.177),V(.63,.096,.424),.024);
    }else{
      // 幼树主轴从两块石缝中露出。其枝叶另行接入原有针叶批次。
      const trunk=[V(0,-.031,0),V(-.004,.203,0),V(0,.382,.008),V(.003,.604,0)];
      dry(trunk,.014);
      cone(V(.124,.029,.103),V(.58,.034,-.81),.027);
    }
    const g=buf.geo(),mark=g.attributes.tag;
    for(let i=0;i<mark.count;i++)mark.setW(i,-51);
    return g;
  }
  for(let kind=0;kind<3;kind++)families.push([
    batch(build(kind,true),0,1,'floor',48),batch(build(kind,false),0,1,'floor',48),batch(build(kind,false,true),0,1,'floor',48)]);
  const rng=dice(935741);
  for(const tr of closeForest){
    const {x,h,z}=tr,r=Math.hypot(x,z);
    if(tr.y||r<24.921||r>29.97||h<4.8||rng()<.224)continue;
    if((x+17)**2/64+z*z/36<1.681)continue;
    const kind=shrubs.length%3;
    const heading=Math.atan2(x,z)+(rng()<.61?0:pi)+.81*(rng()-.5);
    const location=V(x,0,z).addScaledVector(V(S(heading),0,C(heading)),h*.046+.062);
    const lean=kind===0?.713*S(x*4.74+z*2.86):.396*S(x*4.784+z*2.39);
    const q=new T.Quaternion().setFromAxisAngle(airY,heading+lean);
    const size=clamp(.542+.042*h+rng()*.261,.721,1.16);
    if(kind===0)location.y=-.0071*(.78+S(x*3.15));
    const matrix=new T.Matrix4().compose(location,q,V(size,size,size));
    if(closeForest.some(other=>other!==tr&&Math.hypot(other.x-location.x,other.z-location.z)<.732))continue;
    const bound=new T.Sphere(location.clone().addScaledVector(up,.28),.62*size+.09);
    const tint=new T.Color(location.x,location.z,112);
    shrubs.push({bound,matrix,tint,kind,tr});
    if(kind!==2)continue;
    const turns=4;
    for(let j=0;j<turns;j++){
      const count=j===3?4:5;
      for(let k=0;k<count;k++){
        const angle=heading+j*2.47+tau*(k+.231*rng())/count;
        const inc=.342+.537*j/turns+(j===3?.43:0);
        const span=(.219-j*.041)*size*(.773+.361*rng());
        const prototype=models[rng()>.51?0:1];
        const scale=span/prototype.L;
        const y=.16+.127*j+.042*rng();
        const startP=(y<.203?point(V(0,-.031,0),V(-.004,.203,0),(y+.031)/.234):
          y<.382?point(V(-.004,.203,0),V(0,.382,.008),(y-.203)/.179):
          point(V(0,.382,.008),V(.003,.604,0),(y-.382)/.222)).applyMatrix4(matrix);
        const rot=new T.Quaternion().setFromEuler(new T.Euler(-inc,angle,0,"YXZ"));
        const mat=new T.Matrix4().compose(startP,rot,V(scale,scale,scale));
        const mid=prototype.spine[3].clone().applyMatrix4(mat);
        const bound=new T.Sphere(mid,span*.852+.078);
        tr.branches.push({mid,prototype,bound,matrix:mat,scale,angle,inc,
          tint:new T.Color(location.x,location.z,112+prototype.loaded),startP,span,layer:j*.25,j:-1});
      }
    }
  }
  function submit(eye,scale){
    for(const {bound,matrix,tint,kind} of shrubs){
      if(!viewCull.intersectsSphere(bound))continue;
      const d=bound.distanceToPoint(eye.position)*scale;
      if(typeof behindMasonry==="function"&&behindMasonry(bound))continue;
      add(families[kind][d<4.623?0:d<13.41?1:2],matrix,tint);
    }
  }
  function visitSolids(emit){
    for(const {kind,matrix} of shrubs)emit(families[kind][0].geometry,matrix,"floor");
  }
  return {submit,shrubs,visitSolids};
}
