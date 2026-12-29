// 枝头失去承托的松雪。释放瞬间取枝端当时的风摆位置，脱离后只受惯性、重力和风。
function preparePowder(){
  const rng=dice(34071),p=[],a=[],drop=[];
  for(let tr of closeForest){
    if(Math.hypot(tr.x,tr.z)>31||tr.h<2.1)continue;
    for(let br of tr.branches){
      if(!br.prototype.loaded||br.mid.y<1.45||rng()>(tr.hero?.36:.079))continue;
      const chain=br.prototype.snow;
      if(!chain.length)continue;
      const part=chain[min(10,Math.floor(chain.length*.68*rng()+2))];
      if(!part)continue;
      const pivot=part[0].clone().lerp(part[1],rng()).applyMatrix4(br.matrix);
      const offset=V(C(br.angle),0,-S(br.angle)).multiplyScalar((rng()<.5?-1:1)*part[2]*.79*br.scale);
      pivot.add(offset);
      const phase=rng()*39;
      for(let j=0;j<27;j++){
        p.push(pivot.x,pivot.y,pivot.z);
        a.push(tr.x,tr.z,br.tint.b,phase);
        drop.push(rng(),rng(),rng(),rng());
      }
    }
  }
  let g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(p,3));
  g.setAttribute('source',new T.Float32BufferAttribute(a,4));
  g.setAttribute('grain',new T.Float32BufferAttribute(drop,4));
  const mat=new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:{clock:U.clock,wetWind:U.wetWind,heightLit:U.heightLit,pointScale:{value:270}},
    vertexShader:gustCode+`
      attribute vec4 source,grain;
      uniform float clock,wetWind,heightLit,pointScale;
      varying vec4 fog;
      void main(){
        float t=mod(clock+source.w,39.)-.144*grain.w;
        float t0=clock-t;
        float age=clamp(t/1.28,0.,1.);
        vec3 p=position;
        float d=distance(p,cameraPosition);
        if(t<0.||age>=1.||d>17.||wetWind<.1){
          gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;
        }
        p=spruceWind(p,source.xy,.01*floor(.5*source.z),mod(source.z,2.),t0,wetWind);
        float span=.012+.254*t;
        p.xz+=vec2(.35,-.134)*t*t*wetWind+span*(grain.xy-.5);
        p.y-=(.136+grain.z*.231)*t+(1.17+.63*grain.x)*t*t;
        vec4 view=viewMatrix*vec4(p,1.);
        gl_Position=projectionMatrix*view;
        gl_PointSize=clamp(pointScale*(.018+.035*grain.y+.087*t*grain.w)/max(.08,-view.z),1.1,37.);
        float alpha=smoothstep(.148,.285,p.y)*(.54-.24*grain.x)*smoothstep(0.,.068,t)*(1.-smoothstep(.27,1.,age));
        alpha*=1.-smoothstep(9.,16.,d);
        float lit=smoothstep(position.y-.33,position.y+.37,heightLit)*(1.-step(.02,length(source.xy)));
        fog=vec4(vec3(.46,.57,.81)+lit*vec3(.49,.23,.081),alpha);
      }
    `,
    fragmentShader:`
      varying vec4 fog;
      void main(){
        vec2 p=gl_PointCoord*2.-1.;
        float w=max(.0,1.-dot(p,p));
        gl_FragColor=vec4(fog.rgb,fog.a*w*w);
      }
    `
  });
  const m=new T.Points(g,mat);
  m.frustumCulled=false;m.visible=false;m.renderOrder=2;
  world.add(m);return m;
}

