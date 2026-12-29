   const {neck,eyes}=team[i];
   const push=.5+.5*S(a-.521);
   neck.rotation.set(.021*S(a*.52),.052*S(t*.73+i),.036*S(a-.471)-.022);
   head.rotation.set(.042*S(a*.5),.075*C(t+i),.086*S(a-1.02)-.048);
   tail.rotation.z=.237*S(a-.79)-.073;
   const blink=smooth(1-abs((i*.837+t)%(4.34+.416*C(i))-.313)/.113);
   for(let k=0;k<2;k++){
     const side=k*2-1;
     eyes[k].scale.y=1.-.88*blink;
     ears[k].rotation.set(side*(.906+.112*S(t*2.37+i*4.5+k)+.095*S(a-.68*k)),side*.723,.628+.064*S(.74*t+i),'ZXY');
   }
   for(let {thigh,shin,pastern,hoof,s,side} of legs){
     const front=side>0;
     const b=a+.469*s+(front?0:pi+.193);
     const lift=.5+.5*C(b-.54);
     const extend=.5+.5*C(b-1.87);
     const recovery=smooth((lift-.13)/.797);
     // 前腿先收腕再伸蹄，后腿跗关节向后折，趾骨有短暂的滞后。
     thigh.rotation.z=(front?.151:-.179)+.616*S(b-.09);
     thigh.rotation.x=s*.042*S(b-.383);
     shin.rotation.z=front?.357*lift+.167*S(b-.427):-.513*lift+.18*S(b+.131);
     pastern.rotation.z=front?-.041-1.488*recovery+.072*S(b-.955):.113+1.055*recovery-.097*S(b-.716);
     hoof.rotation.z=front?-.219-.385*lift+.223*extend:-.339-.225*extend-.254*lift;
   }
 }
