# 针对橱窗光照、陈设与显示柜的替换片段
def furnish(rep,section,fragment):
    section("const roomMaterial = new T.ShaderMaterial({","function interior(g, w, h, shop, level, index) {",fragment("Cards")+fragment("Relief")+fragment("Room")+fragment("RoomLOD")+fragment("Wax")+fragment("Fire"))
    rep('    const ii = geo.index?.array;',"""    const farBase=typeof farIdx==="undefined"?-1:farIdx.length;
    const ii = geo.index?.array;""")
    rep('      idx.push(base + (ii ? ii[j] : j));',"""      idx.push(base + (ii ? ii[j] : j));
    if(farBase>=0)roomRings(farIdx,farBase,base,geo,type,a,b,d);""")
    rep("    kind = [],\n    idx = [],","""    kind = [],
    pattern=[],
    roomDim=shop&&!level?1:((index*11+level*7)%5===2?.064:.41+.11*((index+level)%4)),
    idx = [],""")
    rep("      tv.fromBufferAttribute(p, j).applyMatrix4(matrix);","""      tv.fromBufferAttribute(p,j);
      const tex=geo.attributes.uv;
      let u=tex?tex.getX(j):tv.x,v=tex?tex.getY(j):tv.y;
      if(type===0){
       let ax=Math.abs(N.getX(j)),ay=Math.abs(N.getY(j));
       let X=tv.x*a,Y=tv.y*b,Z=tv.z*d;
       if(ax>.7){u=Z;v=Y;}else if(ay>.7){u=X;v=Z;}else{u=X;v=Y;}
       if(b>Math.max(a,d)){let q=u;u=v;v=q;}
       u=u*.57+.689*x;
       v=v*1.73+.931*z+.47*y;
      }
      pattern.push(u,v,roomDim);
      tv.applyMatrix4(matrix);""")
    rep('...roomMaterial.uniforms,lampState:cafePower','...roomMaterial.uniforms,lampState:cafePower,cafeLayer:{value:1}')
    rep('      color = new T.Color(c);','      color = typeof c==="number"?c:new T.Color(c).getHex();')
    rep('      dye.push(color.r, color.g, color.b);','      dye.push(color>>>16&255,color>>>8&255,color&255,type);')
    section('  for (let [attr, arr, n] of [\n    ["position", pos, 3],\n    ["normal", norm, 3],\n    ["dye", dye, 3],','  geo.setIndex(idx);','  geo.setAttribute("position",new T.Float32BufferAttribute(pos,3));\n')
    rep('  const room = mesh(g, geo, mat, 0, base, 0);','''  lightCharts(geo,shop&&!level?shop:"");
  roomPacket(geo,norm,dye,pattern);
  const room = mesh(g, geo, mat, 0, base, 0);''')
    rep("  rooms.push(room);","""  if(cafe){cafetierFlames(room,ax);grateFlame(room);}
  for(let w of room.userData.portals)w.heat*=Math.max(.098,roomDim);
  rooms.push(room);""")
    rep('        if(level||name!=="CAFÉ")glow(side, u, y + 0.2, d + 0.14, level ? 0.87 : 1.034, 0xffb163);','')
    section('  // 内隔墙、书柜和黄铜壁灯','  pot(0x321f14,',fragment("Furnish"))
    rep('    add(shadeGeo, 0xe89840, x, 2.192, 1.62, 0.224, 0.184, 0.224, 4);','''    add(shop&&!level?pendantShade:shadeGeo, 0xedac62, x,2.192,1.62,.224,.184,.224,11);
    pot(0x5a351f,x,2.29,1.62,.086,.051,.086,4);
    if(shop&&!level)add(new T.TorusGeometry(.221,.006,5,27),bronzeC,x,2.105,1.62,1,1,1,4,pi/2);''')
    rep("  orb3(0xffbd61, 0, 2.208, 0, 0.161, 0.124, 0.15, 2);","""  orb3(0xffd286,0,2.187,0,.114,.089,.114,2);
  add(shop&&!level?pendantShade:shadeGeo,0xe49a4d,0,2.252,0,.237,.132,.237,11);
  pot(0x68411d,0,2.323,0,.106,.033,.106,4);""")
    section('    if(shop==="CAFÉ"&&!level){\n      pot(0x59331c,','    slab(oak, x, 0.51,',fragment("Chair"))
    section('  function pack(x, y, z, s, c) {','  if (!shop || level || shop === "CAFÉ" || shop === "NOËL") {',fragment('Products')+fragment('Toys'))
    section('      slab(oak, x, 0.522, 1.85,','  const geo = new T.BufferGeometry();',fragment('Display'))
    section('    // 火塘、木柴、壁炉台与铜制烛台','  }\n  for (let b of [-1, 1]) {',fragment("Hearth"))
    section('  function mug(x,y,z){','    pot(bone, x, y + 0.086',fragment('Porcelain'))
    section("        pot(bone,x-.294,.876,1.243,","      }else mug(x-.294,.87,1.243);","        saucer(x-.294,1.243);\n")
    section('        slab(0xe3c79c,x-.12,.874,1.57,','        for(let i=0;i<5;i++)slab(0x66321c',fragment('Linen'))
    rep('      pot(0x754324, x, 0.827, 1.31, 0.529, 0.081, 0.529);','''      if(cafe){
        add(lathe([[.001,-.038],[.481,-.038],[.495,-.015],[.515,-.013],[.526,-.009],[.53,.021],[.524,.035],[.513,.041]],40),0x82482a,x,.827,1.31,1,1,1);
        add(new T.CircleGeometry(.513,40).rotateX(-pi*.5),0x82482a,x,.868,1.31,1,1,1);
        add(new T.TorusGeometry(.514,.003,4,39),bronzeC,x,.864,1.31,1,1,1,4,pi*.5);
        add(lathe([[.001,.06],[.294,.061],[.297,.083],[.279,.113],[.148,.143],[.082,.203],[.095,.243],[.064,.297],[.064,.637],[.096,.73],[.168,.767],[.216,.788]],24),0x583321,x,0,1.31,1,1,1);
      }else pot(0x754324, x, 0.827, 1.31, 0.529, 0.081, 0.529);''')
    rep("      pot(ebony, x, 0.435, 1.31, 0.066, 0.837, 0.066);","      if(!cafe)pot(ebony, x, 0.435, 1.31, 0.066, 0.837, 0.066);")
    rep("      pot(0x4d2821, x, 0.127, 1.31, 0.314, 0.131, 0.314);","      if(!cafe)pot(0x4d2821, x, 0.127, 1.31, 0.314, 0.131, 0.314);")
    rep("        for(let i=0;i<5;i++)slab(0x66321c,x+.05,.89+i*.029,1.009,.248,.025,.191,0,0,.12*i);","""        for(let i=0;i<2;i++){
          // 书芯夹在两片硬封之间，按真实书脊方向包边，封面和书页不交叠。
          let hue=i?0x245245:0x66321c,turn=.111*i,X=x+.109,Z=.986;
          let w=i?.204:.225,d=i?.156:.172,h=i?.035:.041,y=.868+(i?.041:0);
          const bind=(c,dx,dy,dz,W,H,D,m)=>slab(c,X+dx*C(turn)+dz*S(turn),y+dy,Z+dz*C(turn)-dx*S(turn),W,H,D,m,0,turn);
          for(let u of [.0024,h-.0024])bind(hue,0,u,0,w,.0048,d,8);
          bind(0xd2ae74,0,h*.5,.001,w-.008,h-.0094,d-.008,39);
          bind(hue,0,h*.5,-d*.5+.003,w,.032,.006,8);
          if(i)bind(0x96241c,.036,h*.42,d*.5+.003,.009,.00094,.021,13);
        }""")
    section("      pot(0xe8bf79, x, 0.926, 1.145,", "      leaves(x + b * 0.607", "      pourCandle(add,x,1.145,cafe);\n")
    rep("  smoke.count = j;","""  for(let c of warmCups)if(c.distanceToSquared(cam.position)<65){
    for(let n=0;n<3;n++){
      const age=(t*.677+c.z+8+n/3)%1;
      let loc=V(c.x+.03*S(5*age+2*t)*age,c.y+.023+age*.247,c.z+.028*C(age*4+t)*age);
      puff(loc,(.018+.039*age)*S(pi*age));
    }
  }
  smoke.count = j;""")
    rep("chimneys.length * 6 + 21 + 2 * people.length + 8,","chimneys.length * 6 + 21 + 2 * people.length + 8 + 3 * warmCups.length,")
