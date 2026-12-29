// 冬季花箱。白色圣诞玫瑰留给花店和一户朝南的住宅，红枝与冬青为带芽的冬剪枝。
function winterPots(){
  const places=[],entries=[];
  const radial=a=>V(S(a),0,C(a));
  function build(family,level){
    const b=newBuffer(),detail=!level,mid=level===1,coarse=level===2;
    const die=dice(961071+family*211);
    const clay=family===0;
    const foliage=family===1;
    const rose=family===2;
    const redStem=family===3;
    const berry=family===4;
    const stone=family===5;
    const node=detail?6:mid?4:3;
    function stem(chain,r,colour,cover=.86){
      const pts=coarse&&chain.length>2?[chain[0],chain[chain.length>>1],chain[chain.length-1]]:chain;
      wood(b,pts,t=>r*(1-.68*t),node,cover,colour,.13*family);
    }
    function curved(chain,steps,r,colour,cover=.86,tip=.32){
      if(!detail)return stem(chain,r,colour,cover);
      const count=(chain.length-1)*steps;
      const line=new T.CatmullRomCurve3(chain).getPoints(count);
      wood(b,line,t=>r*(1.-(1.-tip)*t),node,cover,colour,.13*family);
    }
    function bud(base,dir,len,r,id,shade,pigment){
      const small=r<.0027;
      const n=detail?(small?5:7):mid?5:4;
      const v=dir.clone().normalize(),a=V().crossVectors(abs(v.x)<.924?right:axisZ,v).normalize(),c=V().crossVectors(v,a);
      const levels=detail&&small?[[0,.038],[.26,.878],[.646,.956],[.987,.026]]:detail?[[0,.059],[.18,.789],[.391,.982],[.568,1],[.808,.813],[.974,.39],[.997,.014]]:
        mid?[[0,.013],[.324,.93],[.74,.927],[1,.024]]:[[0,.037],[.47,1],[1,.012]];
      for(let i=0;i<levels.length;i++)for(let j=0;j<=n;j++){
        const [t,width]=levels[i],spin=j*tau/n,ray=a.clone().multiplyScalar(C(spin)).addScaledVector(c,S(spin));
        const corner=base.clone().addScaledVector(v,len*t).addScaledVector(ray,r*width);
        const normal=ray.clone().multiplyScalar(width).addScaledVector(v,t*2-1).normalize();
        const k=b.vert(corner,normal,j/n,t,id,shade,pigment);
        if(i&&j)b.quad(k-n-2,k-n-1,k-1,k);
      }
    }
    // 把叶脉、下垂和轻微的卷边放在同一个局部坐标架里。
    // 近处的叶片沿中肋折起，尖端一侧逐渐翻转。锯齿只留在后半部的边缘。
    function blade(start,dir,normal,l,w,mode,mottled,curl,twist){
      const along=dir.clone().normalize(),across=V().crossVectors(along,normal).normalize();
      const high=V().crossVectors(across,along);
      const broad=mode===1.77,flower=mode===2.12,closed=mode===2.151;
      const n=detail?(flower||closed?12:broad?8:11):mid?5:3;
      const m=detail?(flower||closed?6:4):2;
      const seed=mottled*12.916;
      for(let i=0;i<=n;i++){
        const u=i/n;
        const pulse=S(pi*u);
        const radius=(.013+pow(max(0,pulse),flower||closed?.52:.642))*(.763+.438*u);
        const bend=curl*(u*u*.88+.12*u);
        const lean=twist*u+.14*S(seed+4.4*u);
        const side=across.clone().multiplyScalar(C(lean)).addScaledVector(high,S(lean));
        const face=high.clone().multiplyScalar(C(lean)).addScaledVector(across,-S(lean));
        const centre=start.clone().addScaledVector(along,l*u).addScaledVector(high,bend*l)
          .addScaledVector(across,.14*w*S(3.47*u+seed)*u);
        for(let j=0;j<=m;j++){
          const v=j*2/m-1;
          const teeth=(1-(broad?.025:.061)*((i+Math.sign(v))&1)*Math.abs(v)*min(1,2*u));
          const bowl=flower||closed?.317*v*v:.169*abs(v)+.061*v*v;
          const lip=.047*S(seed+3.34*v+11*u)*v*v;
          const p=centre.clone().addScaledVector(side,v*w*radius*teeth)
            .addScaledVector(face,w*radius*(bowl+lip));
          if(flower)p.addScaledVector(along,-.146*w*v*v*radius);
          const no=face.clone().addScaledVector(side,-v*(flower?.644:.426)-.123*C(seed+u*11)*v*v)
            .addScaledVector(along,-curl*(1.76*u+.12)+.041*S(19*u+v)).normalize();
          const q=b.vert(p,no,.5+.5*v,u,mode,.699+.232*u,mottled);
          if(i&&j)b.quad(q-m-2,q-m-1,q-1,q);
        }
      }
    }
    // 圣诞玫瑰的可见白片是五枚萼片。花茎稍倒，黄蕊从花托下缘向外弯。
    function flower(base,angle,h,scale,closed){
      const out=radial(angle),snap=radial(angle+pi*.5);
      const top=base.clone().addScaledVector(out,.083*scale).addScaledVector(up,h);
      const face=out.clone().addScaledVector(up,closed?-.423:.53+.45*S(3*angle)).normalize();
      const vert=V().crossVectors(face,snap).normalize();
      const bend=top.clone().addScaledVector(face,-.033*scale);
      const lower=point(base,bend,.43).addScaledVector(snap,.013);
      const upper=point(lower,bend,.717).addScaledVector(out,-.021);
      // 花梗在靠萼处渐弯，朝花底展开。靠下的青色苞片包在节上。
      const arch=point(bend,top,.431).addScaledVector(up,.0046*scale);
      const back=point(upper,bend,.716).addScaledVector(out,-.0038);
      curved([base,lower,upper,back,bend,arch,top],3,.0034*scale,1.51,1.03,.681);
      if(!coarse){
        const sheath=lower.clone().addScaledVector(up,-.0022);
        const axis=snap.clone().multiplyScalar(.4).addScaledVector(up,1.).addScaledVector(out,-.37);
        blade(sheath,axis,out,.048*scale,.0093*scale,1.825,.729,-.367,.28);
        blade(sheath,axis.addScaledVector(snap,-1.18),out,.036*scale,.0079*scale,1.827,.69,-.168,-.339);
      }
      const seat=top.clone().addScaledVector(face,-.007*scale);
      bud(seat,face,.015*scale,.0061*scale,1.53,.75,1.);
      for(let j=0;j<5;j++){
        const a=tau*j/5;
        const offset=vert.clone().multiplyScalar(C(a)).addScaledVector(snap,S(a));
        const axis=offset.clone().multiplyScalar(closed?.39:1.).addScaledVector(face,closed?1.022:.682+.22*S(6*j+angle)).normalize();
        const lip=top.clone().addScaledVector(face,.00071*(j%2));
        if(!coarse||!closed)blade(lip,axis,face,scale*(closed?.022:.038),scale*(closed?.0103:.0181),
          closed?2.151:2.12,.473+.32*C(3*j+angle),closed?.246:-.38,.239*S(angle+j*4.513));
        if(closed||coarse)continue;
        for(let k=0;k<(detail?4:1);k++){
          const f=angle+2.417*j+k*2.426;
          const ray=offset.clone().multiplyScalar(.46+.26*C(f)).addScaledVector(snap,.24*S(f)).addScaledVector(face,1).normalize();
          const start=top.clone().addScaledVector(offset,.0035*scale);
          const tip=start.clone().addScaledVector(ray,(.011+.0031*S(f))*scale);
          stem([start,tip],.00058*scale,2.27,.94);
          bud(tip,ray,.00261*scale,.00093*scale,2.28,1.,.89);
        }
      }
      if(!closed){
        bud(top,face,.011*scale,.0048*scale,2.276,1.,.69);
        if(detail)for(let k=0;k<4;k++){
          const ray=vert.clone().multiplyScalar(.24*S(4.71*k)).addScaledVector(snap,.29*C(4.71*k)).add(face);
          stem([top,top.clone().addScaledVector(ray,.015*scale)],.00081,1.53,.97);
        }
      }
    }
    if(rose){
      for(let j=0;j<7;j++){
        const a=j*2.4+.29,out=radial(a);
        const base=V(.034*C(4.84*j),-.036,.023*S(j*3.96));
        const center=base.clone().addScaledVector(up,.129+.042*S(a)).addScaledVector(out,.078);
        const corner=point(base,center,.51).addScaledVector(up,.025);
        stem([base,corner,center],.0039,1.522);
        for(let k=-3;k<=3;k++){
          if(coarse&&abs(k)%2)continue;
          const dir=radial(a+k*.512).addScaledVector(up,.24+.32*S(k*3.02-j));
          const shift=point(center,corner,.017*abs(k));
          blade(shift,dir,up,.116-.0121*abs(k),.0225-.0021*abs(k),1.814,
              .51+.486*S(k*4.41+j),-.381,-.41*S(j+2.43*k));
        }
      }
      flower(V(-.062,-.023,.024),-.616,.319,1.13,false);
      flower(V(.041,-.031,.046),.62,.267,.976,false);
      flower(V(.033,-.029,-.03),1.8,.371,.93,false);
      flower(V(.017,-.041,-.07),2.917,.292,.933,true);
    }
    if(foliage){
      // 沿雪边伸出的白珠树。越冬叶互生，顶端成簇，迎风叶偏铜红。
      for(let i=0;i<9;i++){
        const angle=i*2.411;
        const out=radial(angle);
        const base=out.clone().multiplyScalar(.043+.038*S(i)).setY(-.032);
        const bend=base.clone().addScaledVector(out,.034).addScaledVector(up,.097);
        const tip=base.clone().addScaledVector(out,.072+.042*C(i)).addScaledVector(up,.123+.03*C(3*i));
        stem([base,bend,tip],.0031,1.254);
        for(let k=0;k<6;k++){
          if(coarse&&k%2)continue;
          const alpha=angle+(k%2?-.923:.891)+.262*k;
          const dir=radial(alpha).addScaledVector(up,.097+.143*k);
          const at=point(bend,tip,.194*k);
          const pigment=.426+.367*C(i*11.58+k);
          blade(at,dir,up,.057+.009*S(i+k*3.92),.0171,1.77,pigment,-.17,.37*C(i-k*1.67));
        }
      }
    }
    if(redStem||berry){
      const n=berry?4:7;
      for(let j=0;j<n;j++){
        const a=2.389*j+family;
        const outward=radial(a);
        const side=radial(a+1.57);
        const root=V(.055*S(a),-.039,.071*C(a));
        const h=(berry?.434:.774)*(.724+.361*die());
        const x=berry?.116+.108*die():.047+.134*die();
        const p=[];
        for(let i=0;i<=8;i++){
          const t=i*.125;
          p.push(root.clone().addScaledVector(up,h*t).addScaledVector(outward,x*Math.pow(t,1.16))
              .addScaledVector(side,.027*t*S(t*6+a)+.008*S(t*14.16-a)));
        }
        curved(p,2,berry?.0037:.0054,berry?1.192:1.371,.67+.24*die());
        for(let i=3;i<=8;i++){
          const paired=berry?1:2;
          for(let fork=0;fork<paired;fork++){
            const d=radial(a+fork*pi+1.33*i);
            let end=p[i].clone().addScaledVector(d,.034+.049*die()).addScaledVector(up,.046+.129*die());
            const kink=point(p[i],end,.32).addScaledVector(d,.019);
            const sprout=berry?.812:.914;
            const open=die()<(berry?.63:.46);
            let origin=p[i];
            if(open){
              const mid=point(kink,end,.6).addScaledVector(side,.007);
              curved([origin,kink,mid,end],2,berry?.0021:.0028,berry?1.192:1.366,sprout);
              if(detail){
                const buddir=d.clone().addScaledVector(up,1.13).normalize();
                bud(end,buddir,.0072,.00226,1.123,.663,.32);
                bud(mid,buddir,.0065,.00241,1.117,.64,.34);
                if(!berry){
                  const spur=point(mid,end,.87).addScaledVector(d,-.031);
                  stem([mid,spur],.00182,1.344,.821);
                }
              }
              origin=kink;
            }else if(detail){
              bud(origin,d.clone().addScaledVector(up,.96),.0091,.00266,1.124,.794,.147);
            }
            if(!berry)continue;
            // 冬青是落叶枝。红果沿短梗成簇，果梗和花萼留在两端，不把果实挂到红瑞木上。
            for(let k=0;k<3;k++){
              const s=a+2.386*k+.53*i;
              const dir=radial(s).setY(.67*S(i+3.768*k)).normalize();
              const from=origin.clone().addScaledVector(dir,.008);
              const radius=.0047+.00146*die();
              if(coarse&&k>0)continue;
              if(!coarse)stem([origin,from],.00093,1.217);
              bud(coarse?origin:from,dir,(coarse?3.1:2)*radius,radius,4.923,.96,.689+.248*C(s));
              if(detail)bud(from.clone().addScaledVector(dir,radius*1.897),dir,.00111,.00126,1.16,.594,.651);
            }
          }
        }
      }
    }
    if(clay||stone){
      // 陶盆的翻唇和底足从同一条拉坯剖面车出。下缘埋进门槛的旧雪，内壁下转到植土。
      function wheel(profile,n){
        for(let j=0;j<profile.length;j++){
          const [r,h,mode,shade]=profile[j];
          const [r0,h0]=profile[max(0,j-1)],[r1,h1]=profile[min(j+1,profile.length-1)];
          const nY=r0-r1,nX=h1-h0;
          for(let i=0;i<=n;i++){
            const u=i/n,t=u*tau;
            const warp=(.00074*S(3*t+h)+.00091*C(6*t+9*h))*min(.985,r*18);
            let q=r+warp;
            let y=h-.372+.00125*S(2*t+h*3);
            if(mode===3.082){
              y+=.011*S(2*t)+.0048*C(8*t)+.008*C(t*3+46*r);
              y-=.023*(1.-smooth((r-.079)*12.));
            }
            const no=V(nX*S(t),nY,nX*C(t)).normalize();
            const index=b.vert(V(q*S(t),y,q*C(t)),no,u,h,mode,shade,.471+.26*C(3*t));
            if(i&&j)b.quad(index-n-2,index-n-1,index-1,index);
          }
        }
      }
      const finish=stone?2.486:2.411;
      const body=detail?[[.06,-.048],[.123,-.042],[.132,-.024],[.134,.051],
          [.146,.057],[.15,.069],[.148,.084],[.138,.093],[.17,.288],[.174,.294],[.184,.297],
          [.186,.303],[.174,.31],[.179,.326],[.191,.333],[.201,.339],[.205,.35],[.205,.37],[.202,.379],
          [.198,.381],[.182,.382],[.177,.379],[.173,.372],[.168,.34],[.131,.116],[.0,.112]]:
          [[.104,-.04],[.144,.064],[.142,.094],[.179,.33],[.205,.341],[.203,.372],[.18,.381],[.168,.335]];
      const n=detail?45:coarse?12:24;
      wheel(body.map(([r,y])=>[r,y,finish,.666+.347*smooth(y*5)]),n);
      wheel([[.164,.352,4.797,.533],[.142,.368,4.797,.61],[.0001,.367,4.797,.412]],n);
      wheel([[.193,.36,3.082,.665],[.179,.376,3.082,.902],[.147,.39,3.082,1.035],
          [.105,.398,3.082,.928],[.073,.358,3.082,.671]],n);
    }
    const g=b.geo(),meta=g.attributes.tag;
    for(let i=0;i<meta.count;i++)meta.setW(i,clay||stone?-51:-21);
    return g;
  }
  const family=[];
  for(let m=0;m<6;m++){
    const choices=[];
    for(let level=0;level<=2;level++){
      const g=build(m,level);
      const model=batch(g,0,1,'garden',24);
      choices.push(model);
    }
    family.push(choices);
  }
  function set(kind,x,y,z,angle,scale,lean=0){
    const rotation=new T.Quaternion().setFromEuler(new T.Euler(lean,angle,0,"YXZ"));
    const height=[.43,.172,.412,.988,.64,.43][kind]*scale;
    const mat=new T.Matrix4().compose(V(x,y,z),rotation,V(scale,scale,scale));
    const bound=family[kind][0].geometry.boundingSphere.clone().applyMatrix4(mat);
    bound.radius+=.062;
    const tint=new T.Color(x,z,2*Math.floor(50*(height+y)));
    places.push({kind,x,y,z,mat,bound,tint});
  }
  function planter(x,y,z,a,scale,layout,porch=false){
    const at=(kind,dx,dz,turn,size)=>{
      set(kind,x+scale*(dx*C(a)+dz*S(a)),y,z+scale*(dz*C(a)-dx*S(a)),a+turn,size*scale,porch&&kind===3?.264:0);
    };
    if(layout===0){
      at(3,0,-.026,.29,1.116);
      at(4,.024,.051,1.46,.819);
      at(1,-.016,.022,-.44,.979);
    }else if(layout===1){
      at(2,.011,.03,.196,.981);
    }else{
      at(3,.039,-.023,.25,.732);
      at(1,-.029,.056,1.864,.972);
    }
  }
  // 摊位前以花箱的实际落点为准。街区旋转时，长边沿橱窗，矮叶下垂在街侧。
  for(const sign of [-1,1]){
    const group=closeForest.filter(t=>t.y>.62&&t.h<2&&Math.sign(t.x)===sign).sort((a,b)=>a.z-b.z);
    for(let i=0;i<group.length;i++){
      const {x,y,z}=group[i],a=-pi*.5*sign;
      if((sign>0&&i===2)||(sign<0&&i===1)){
        const fresh=sign>0;
        group[i].crop=true;
        group[i].branches=[];
        if(fresh){
          planter(x-.037,y+.031,z-.086,a,.979,1);
          set(3,x+.043,y+.031,z+.134,-.72,.774);
          set(1,x-.089,y+.031,z+.228,.75,.842);
        }else{
          planter(x+.044,y+.03,z-.076,a,1.154,0);
          set(1,x+.088,y+.024,z+.236,1.125,.956);
        }
      }else{
        const bias=(i%2?1:-1);
        set(1,x-sign*.113,y+.029,z+.208*bias,2.135*i,.946);
        if(i===0)set(1,x-sign*.084,y+.019,z-.185*bias,-1.632,.866);
      }
    }
  }
  // 门阶侧方的冬季陶盆。避开开门扇、遮雨篷、柴堆和紧靠墙体的大树。
  for(let [id,side,design,scale] of [[6,-1,0,.872],[8,1,2,1.031],[10,1,0,.913],
       [11,-1,2,.906],[13,-1,1,1.047],[14,-1,2,.961],[17,1,0,.81]]){
    const house=townHouses[id];
    if(!house||house.name)continue;
    const g=house.g,a=g.rotation.y;
    const u=side*(1.119+.033*S(id)),v=3.378+.031*C(id);
    const x=g.position.x+u*C(a)+v*S(a),z=g.position.z+v*C(a)-u*S(a);
    const angle=a+.22*S(id*3.46);
    set(design!==2?0:5,x,.372*scale,z,angle,scale);
    planter(x,.372*scale,z,angle,scale,design,true);
    entries.push({id,x,z,a,design,scale});
  }
  function submit(eye,scale){
    for(const {bound,mat,tint,kind} of places){
      if(!viewCull.intersectsSphere(bound))continue;
      const d=bound.distanceToPoint(eye.position)*scale;
      if(d>27.6||typeof behindMasonry==="function"&&behindMasonry(bound))continue;
      add(family[kind][d<1.868?0:d<6.25?1:2],mat,tint);
    }
  }
  const room=(x,z)=>!entries.some(k=>abs(x-k.x)<.42&&abs(z-k.z)<.42&&Math.hypot(x-k.x,z-k.z)<.208*k.scale+.139);
  return {entries,places,submit,room,family};
}
