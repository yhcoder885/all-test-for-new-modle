// 同住一屋的人把包裹堆在一起。低盒承重时不系蝴蝶结，上盒底面落在织带上。
// 倚靠的纸盒一条底棱压进雪里，上边缘靠在旁边高盒的侧面。
function winterParcels(){
  const out=[];
  const papers=[0x8d192c,0x194735,0xb86b38,0x702337,0xb99c5c,0x285341,0x9e3027,0x223f43];
  const ribbons=[0xc59756,0xb21f23,0xe1c07c,0x984133];
  function group(x,z,angle){
    return function pack(u,v,yaw,w,h,d,color,lace,more={}){
      const roll=more.roll||0;
      const px=x+u*C(angle)+v*S(angle),pz=z-u*S(angle)+v*C(angle);
      const support=more.stacked;
      const y=support?support.y+1.014*support.h:-.033+.5*w*abs(S(roll));
      const p={x:px,z:pz,y,angle:angle+yaw,roll,w,h,d,paper:papers[color],ribbon:ribbons[lace],
        special:!!more.special,bearing:!!more.bearing,ground:!support};
      out.push(p);return p;
    };
  }
  function lean(pack,anchor,s,w,h,d,col,rib,slip){
    const angle=s*slip;
    const x=s*(.521*anchor.w+.519*w*C(slip)+1.007*h*S(slip)+.0014);
    pack(x,.03,0,w,h,d,col,rib,{roll:angle});
  }
  group(0,3.07,.036)(0,0,0,.957,.937,.691,0,0,{special:true});
  let pack=group(-1.32,2.04,.175);
  let base=pack(0,0,0,.84,.428,.676,1,2,{bearing:true});
  pack(-.121,.023,-.165,.49,.291,.409,6,0,{stacked:base});
  pack(-.735,.039,-.142,.34,.72,.468,4,1);
  pack(.02,.672,-.42,.418,.218,.374,0,2);

  pack=group(1.681,1.676,-.36);
  base=pack(0,0,0,.594,.783,.574,7,0);
  lean(pack,base,1,.281,.608,.358,4,1,.323);
  pack(-.203,.697,-.158,.684,.291,.389,0,0);
  pack(-.74,.031,.296,.576,.332,.541,3,2);

  pack=group(2.347,-.119,.43);
  base=pack(0,0,0,.914,.303,.749,3,0,{bearing:true});
  pack(-.025,-.034,-.182,.71,.224,.461,4,1,{stacked:base});
  pack(.02,.73,.14,.497,.527,.41,6,2);
  pack(-.843,.017,-.09,.512,.614,.595,5,0);

  pack=group(1.076,-2.423,2.74);
  base=pack(0,0,0,.974,.572,.723,5,0,{bearing:true});
  pack(.08,.07,.152,.49,.345,.469,0,2,{stacked:base});
  pack(.794,.03,-.096,.371,.462,.553,2,1);
  lean(pack,base,-1,.349,.474,.382,6,0,.227);

  pack=group(-1.263,-2.116,-2.651);
  base=pack(0,0,0,.466,.822,.648,0,0);
  lean(pack,base,-1,.321,.638,.526,1,2,.34);
  base=pack(.746,.004,.024,.743,.318,.674,4,1,{bearing:true});
  pack(.697,.014,.227,.46,.271,.392,7,2,{stacked:base});

  pack=group(-2.194,.27,-1.471);
  pack(0,0,0,1.092,.398,.698,2,3);
  pack(.88,.044,.07,.418,.757,.474,1,0);
  pack(.083,.742,-.22,.491,.244,.531,0,2);
  return out;
}

