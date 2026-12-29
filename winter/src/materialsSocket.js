  // 检修盖叠在下端凹槽的挡口，内侧黑缝、嵌框和开启耳片不共面。
  plate(world,blackIron,x,.39,z+.174,.136,.292,.029,-.073);
  plate(world,0x181515,x,.39,z+.191,.12,.272,.009,-.073);
  plate(world,0x67513a,x,.39,z+.197,.112,.26,.011,-.073);
  for(let h of [.287,.493]){
   let v=z+.209-.079*(h-.39);
   part(world,headBolt,bronze,x,h,v,.012,.013,.012,pi/2-.079,0,0,castMetal);
   plate(world,0x2f221b,x,h,v+.006,.015,.002,.002,-.077,0,.51);
  }
  for(let i=-2;i<=2;i++)plate(world,0x41352d,x,.393+.019*i,z+.205-.00154*i,.074,.009,.005,-.08);
  for(let i=0;i<6;i++){
    let a=tau*i/6,px=x+.245*S(a),pz=z+.245*C(a);
    part(world,lockWasher,0x4d433d,px,.106,pz,.032,.009,.032,0,a,0,castMetal);
    part(world,foundryNut,0xb17b41,px,.114,pz,.028,.026,.028,0,a+.131*S(3*i+z),0,castMetal);
    part(world,boltThread,0x5b4633,px,.115,pz,.014,.038,.014,0,a,0,castMetal);
  }
  part(world,floorDisc,0x493e38,x,-.047,z,.321,.156,.321,0,x,0,castMetal);
  // 路缘背风侧残雪，顺坡覆住基脚，与检修盖留出净距。
  let a=.25+.117*C(x+z);
  part(world,snowGeo(Math.floor(abs(x+z)*7)%5),snow,x-.221*S(a),.019,z-.244*C(a),.541,.058,.22,0,a,0,snowSkin);
