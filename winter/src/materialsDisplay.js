      // 窗前展示柜。侧板夹住立柱，底部留踢脚阴影。
      let caseTone=housePaint[shop]?.[0]||oak;
      slab(caseTone,x,.522,1.85,1.627,.911,.75);
      slab(shop==="POST"?0x70402d:shop==="TOYS"?0x7d5535:0xa56737,x,1.021,1.85,1.695,.096,.805);
      for(let j of [-1,1]){
       slab(ebony,x+j*.736,.576,2.234,.073,.931,.054);
       slab(0x653723,x+j*.363,.591,2.232,.645,.667,.027);
       slab(caseTone,x+j*.363,.591,2.248,.594,.617,.017);
      }
      slab(0x5a2f1a,x,.982,2.249,1.704,.025,.022);
      slab(0xbd8643,x,1.016,2.253,1.689,.009,.008,4);
      // 围布压在商品下。桌边弧面接软垂褶，后角不会穿进窗框。
      if(shop==="NOËL"||shop==="FLORA"||shop==="TOYS"){
       const cloth=new T.PlaneGeometry(1,1,22,8),cp=cloth.attributes.position;
       const edge=[[1.536,1.072],[2.167,1.072],[2.229,1.072],[2.251,1.069],[2.262,1.062],[2.269,1.039],[2.271,1.012],[2.28,.967],[2.286,.906]];
       for(let j=0;j<cp.count;j++){
        let k=Math.floor(j/23),u=cp.getX(j),fall=smooth((k-4)*.25),[z,y]=edge[k];
        cp.setXYZ(j,u*(shop==="TOYS"?1.057:1.536),y-.018*fall*S(17.12*u+x),z+fall*(.019*S(65*u)+.013*C(42*u)));
       }
       cloth.computeVertexNormals();
       add(cloth,shop==="NOËL"?0x8c222d:shop==="FLORA"?0x709461:0xa87643,x,0,0,1,1,1,31);
      }
      if(shop==="BAKERY")baker(x,1.069,b);
      else if(shop==="TOYS"){
       woodenTrain(x,1.069,2.054);
       plush(x+b*.288,1.069,1.556);
       giftBox(x-b*.462,1.069,1.623,.344,.261,.339,pick());
       giftBox(x-b*.413,1.33,1.62,.206,.191,.175,pick());
      }else if(shop==="FLORA"){
       for(let j=-2;j<=2;j++){
        let offset=1+((j+6+b)%3);
        leaves(x+.308*j,1.069,1.906+.182*S(9.01*j+b),offset);
       }
      }else if(shop==="POST")letterOffice(x,1.069,1.953,b);
      else{
       for(let j=0;j<5;j++){
        let h=.143+.164*R(),xx=x+(j-2)*.257;
        giftBox(xx,1.069,2.028,.181+R()*.056,h,.208,pick());
        let y=1.623+.134*C(j*1.891+b);
        if(j%2===0){
         orb3(j?red:bronzeC,xx,y,1.858,.104,.109,.104,14);
         roll(.103,.005,0xe4b977,xx,y,1.858,4,pi/2);
         pot(bronzeC,xx,y+.111,1.858,.031,.033,.031,4);
        }else{
         spun([[.009,.115],[.04,.076],[.049,.035],[.056,-.014],[.099,-.069],[.098,-.086],[.084,-.086],[.058,-.038],[.035,.029]],18,bronzeC,xx,y,1.858);
         orb3(0x754125,xx,y-.081,1.858,.032,.031,.033,4);
        }
        let lead=top-.179-y-.105;
        pot(bronzeC,xx,y+.105+.5*lead,1.858,.0023,lead,.0023,4);
       }
      }
    }
  }
