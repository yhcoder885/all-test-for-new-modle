    // 加宽底板压入枕面，低处有泄水空间，压脚内端搭在轨底、外端由板肋承托。
    plate(world,0x4c392f,r*sa,.193,r*ca,.167,.026,.345,0,a);
    for(let sign of [-1,1]){
      let b=r+sign*.085;
      let yaw=a+(sign<0?pi:0);
      part(world,footRib,0x473630,r*sa,0,r*ca,1,1,1,0,yaw,0,castMetal);
      part(world,springClip,i%5?0x77513a:0x63402f,r*sa,0,r*ca,1,1,1,0,yaw,0,castMetal);
      part(world,webWasher,0x45352d,b*sa,.242,b*ca,.024,.011,.024,0,a,0,castMetal);
      part(world,plateBolt,0x997652,b*sa,.257,b*ca,.018,.022,.018,0,a+rand(),0,castMetal);
      for(let delta of [-.046,.046]) {
        let h=r+sign*.144;
        part(world,plateBolt,0x694d3c,h*sa+delta*ca,.215,h*ca-delta*sa,.018,.021,.018,0,a+rand(),0,castMetal);
      }
    }
