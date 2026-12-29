      const px=35.2*S(a),pz=35.2*C(a);
      beam(world,j%9===1?0x917768:0x817378,px,.284,pz,.953,.602,.532,0,a,0,masonry);
      beam(world,j%3?0x695e55:0x78665e,px,.623,pz,.936,.095,.591,0,a,0,sandstone);
      // 墙端突出的门墩、压顶滴水槽和藏在矮墙内侧的泄水管。
      if(j%5===3||j===0||j===M-1){
       let end=j===0||j===M-1;
       beam(world,end?0x857160:0x605145,px,.297,pz,end?.821:.256,.625,.611,0,a,0,sandstone);
       beam(world,0x8e7461,px,.624,pz,end?.854:.363,.105,.661,0,a,0,sandstone);
       beam(world,0x59473f,px,.107,pz,end?.866:.389,.218,.682,0,a,0,sandstone);
       if(end)capSnow(world,px,.682,pz,.818,.636,.081,j+1);
      }else if(j%4===1){
       const X=34.921*S(a),Z=34.921*C(a);
       part(world,turnedWheel,0x44372b,X,.254,Z,.059,.051,.059,pi*.5,a,0,castMetal);
       part(world,turnedWheel,0x19151a,X-.024*S(a),.254,Z-.024*C(a),.043,.007,.043,pi*.5,a,0,castMetal);
      }
