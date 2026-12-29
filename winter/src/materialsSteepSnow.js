  // 缓坡檐口的雪沿四面不等厚。积雪从第一道折边伸起，迎风的薄处露出铜皮。
  for(let side=0;side<4;side++){
   const g=new T.PlaneGeometry(1,1,38,9);
   const p=g.attributes.position;
   for(let j=0;j<p.count;j++){
    let u=p.getX(j)*2,v=p.getY(j)+.5;
    let edge=smooth((1.-abs(u))*12.)*smooth(v*11.)*smooth((1.-v)*7.);
    let drift=.5+.5*C(u*3.497+side*3.411);
    let peak=.267+.496*drift+.141*S(u*6.771-side)+.036*C(23.4*u+side);
    let y=15.025+v*peak,z=y<=15.062?2.951+.371*(15.062-y):
      y<15.415?2.937-(y-15.062)*1.646:2.356-(y-15.415)*.741;
    let heave=.107+.048*S(u*3.597+v*2.571+side)+.027*S(17.4*u+.417*side)+.019*S(26*u+v*11);
    z+=(heave+.021)*edge-.007;
    const x=u*(z-.083);
    p.setXYZ(j,x,y+.059*edge-.028,z);
   }
   g.computeVertexNormals();
   if(side===0)towerRoofSkin=g;
   part(church,g,snow,0,0,0,1,1,1,0,side*pi*.5,0,snowSkin);
  }
