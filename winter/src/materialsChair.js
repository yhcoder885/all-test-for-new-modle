    if(shop==="CAFÉ"&&!level){
      // 弯木靠背前后两根曲梁，弯折连续。上沿离地约 88cm。
      const bent=(pts,r,spans=18)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(pts),spans,r,7),0x65311c,x,0,z,1,1,1);
      pot(0x935d34,x,.478,z,.21,.036,.21,13);
      add(new T.TorusGeometry(.209,.024,7,29),roomWood,x,.476,z,1,1,1,0,pi/2);
      for(let a of [-1,1]){
       bent([V(a*.165,.048,-dir*.179),V(a*.138,.285,-dir*.152),V(a*.142,.474,-dir*.139)],.019,6);
       bent([V(a*.146,.291,-dir*.152),V(a*.172,.25,0),V(a*.148,.294,dir*.164)],.011,8);
      }
      for(let j=0;j<2;j++){
       let high=j?.93:.831,o=j?1:.763,z0=j?.234:.178;
       const rear=(x,y,k)=>V(x,y,dir*k);
       bent([rear(-.17*o,j?.048:.464,j?.213:.177),rear(-.155*o,.478,.158),rear(-.189*o,.728,z0),rear(-.157*o,high-.042,z0+.025),rear(0,high,z0+.038),rear(.157*o,high-.042,z0+.025),rear(.189*o,.728,z0),rear(.155*o,.478,.158),rear(.17*o,j?.048:.464,j?.213:.177)],j?.019:.013,30);
      }
      return;
    }
