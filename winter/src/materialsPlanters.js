      // 实木边条在四角搭接。衬土与花盆外圈留出排水空隙。
      beam(world,0x423025,x,.421,pz,.482,.611,.684);
      beam(world,0x40291e,x,-.034,pz,.533,.254,.72);
      beam(world,0x684533,x,.074,pz,.563,.067,.751);
      plate(world,0x493d34,x,.103,pz,.558,.017,.749);
      for(let q of [-1,1]){
       for(let j=-2;j<=2;j++){
        beam(world,j%2?0x753d26:0x884827,x+q*.243,.403,pz+.144*j,.047,.691,.139);
        for(let h of [.151,.647])stud(world,x+q*.272,h,pz+.144*j,.009,0x684b34);
       }
       for(let j=-1;j<=1;j++)beam(world,j%2?0x884827:0x713d26,x+.163*j,.403,pz+q*.349,.16,.693,.044);
       for(let h of [.149,.647]){
        plate(world,0x473b34,x+q*.27,h,pz,.014,.035,.747);
        plate(world,0x604a35,x,h,pz+q*.372,.55,.035,.013);
       }
       beam(world,0x915634,x+.257*q,.749,pz,.079,.076,.829);
       beam(world,0x794529,x,.749,pz+.377*q,.44,.076,.081);
       for(let k of [-1,1]){
        beam(world,0x543119,x+.17*q,-.014,pz+.281*k,.107,.243,.123);
        plate(world,0x49372c,x+.17*q,.039,pz+.281*k,.119,.021,.131);
        part(world,snowGeo(q*k+1),snow,x+.224*q,-.014,pz+.338*k,.286,.083,.263,0,q+k*.27,0,snowSkin);
        part(world,headBolt,0x212022,x+.086*q,.113,pz+.372*k,.016,.004,.016,pi/2,0,0,castMetal);
       }
       capSnow(world,x+.256*q,.783,pz+.07*S(z),.116,.634,.056,z+q);
      }
      beam(world,0x312520,x,.717,pz,.456,.041,.675);
      capSnow(world,x,.739,pz,.481,.659,.062,pz);
