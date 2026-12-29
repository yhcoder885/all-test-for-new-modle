        // 两层折叠餐巾。压过茶匙的地方放平，右下角沿斜向折起，逐层收边。
        {
         let z=1.565,turn=.159,center=x-.119;
         for(let fold=0;fold<=1;fold++){
          const mesh=new T.BufferGeometry(),pos=[],tex=[],seq=[];
          const w=15,h=19,n=w*h;
          for(let upper=0;upper<=1;upper++)for(let j=0;j<h;j++)for(let i=0;i<w;i++){
           let u=2*i/(w-1)-1,v=2*j/(h-1)-1;
           let wave=.78*S(6*v+3*b)+.22*C(21*v+13*u);
           let q=smooth((u+v-1.284)*1.331);
           let spread=smooth((u+.98)/.46)*smooth((.993-u)/.43);
           let crease=.5+.5*S(9.7*u+1.11*wave+.67*v);
           let ox=u*.081+.002*wave-.027*q*fold;
           let oz=v*.124+.00123*C(9*u+.7*wave)-.029*q*fold;
           let y=.00348*(upper+fold)-.00015;
           if(upper+fold>0)y+=.00181*crease*(1.-spread)+.00041*wave;
           if(fold)y+=.0213*q+.0011*upper*smooth((u-.13)*4.)*S(v*14)-.00007;
           pos.push(ox,y,oz);
           tex.push((u+1)*.5,(v+1)*.5);
           let k=upper*n+j*w+i;
           if(i&&j)upper?seq.push(k-w-1,k-1,k,k-w-1,k,k-w):seq.push(k-w-1,k,k-1,k-w-1,k-w,k);
          }
          const edge=(a,b)=>seq.push(a,b+n,b,a,a+n,b+n);
          for(let j=1;j<h;j++){edge(j*w,(j-1)*w);edge(j*w-1,(j+1)*w-1)}
          for(let i=1;i<w;i++){edge(i-1,i);edge(n-w+i,n-w+i-1)}
          mesh.setAttribute('position',new T.Float32BufferAttribute(pos,3));
          mesh.setAttribute('uv',new T.Float32BufferAttribute(tex,2));
          mesh.setIndex(seq);mesh.computeVertexNormals();
          add(mesh,0xe7d6b9,center,.868,z,1,1,1,45,0,turn);
         }
         const silver=0xba9881;
         // 浅茶匙的外底和尾柄接触布面，匙窝有连续厚度和一圈磨亮的卷边。
         const bowl=lathe([[0,0],[.31,.00031],[.669,.00191],[.916,.00466],[1,.00619],[.997,.00669],[.949,.00672],[.871,.00559],[.627,.00327],[.291,.00164],[0,.00121]],26);
         let axis=turn+.063*b,dx=center-.068*S(axis),dz=z-.068*C(axis);
         add(bowl,silver,dx,.87469,dz,.0154,1,.024,46,0,axis);
         const spoon=lathe([[.00338,0],[.00417,.006],[.00279,.019],[.00341,.038],[.00417,.089],[.00491,.11],[.00691,.133],[.00691,.143],[.00432,.148],[0,.1496]],14);
         const v=spoon.attributes.position;
         for(let i=0;i<v.count;i++){
          let u=v.getY(i)/.1496;
          v.setZ(i,v.getZ(i)*.219+.00439*smooth(u*1.165)-.00193*S(pi*u));
         }
         spoon.computeVertexNormals();
         add(spoon,silver,dx+.022*S(axis),.88057,dz+.022*C(axis),1,1,1,46,pi/2,axis);
        }
