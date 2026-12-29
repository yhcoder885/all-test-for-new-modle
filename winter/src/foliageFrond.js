// 中距仍然逐根保留小枝朝向。两张正交图从该枝上各束真针投影得到，
// 同轮的左右侧梢各自占独立深度，不能靠整根主枝对折近似受光面。
function frondAtlas(){
  const W=1024,N=64,atlas=document.createElement("canvas");
  atlas.width=atlas.height=W;
  const c=atlas.getContext('2d',{willReadFrequently:true});
  c.lineCap='round';
  let count=0;
  for(let m of models){
    const fronds=newBuffer();
    const rev=m.veins.map(l=>({chain:l,parts:[]}));
    const extra=m.L<.91?1:m.L<1.9?2:3;
    for(let k=0;k<extra;k++){
      let i=Math.floor(k*(m.spine.length-1)/extra),j=Math.floor((k+1)*(m.spine.length-1)/extra);
      rev.push({chain:m.spine.slice(i,j+1),parts:[]});
    }
    for(let twig of m.twigs){
      const i=twig.index<0?m.veins.length+clamp(Math.floor(twig.a.z*extra/m.L),0,extra-1):twig.index;
      rev[i].parts.push(twig);
    }
    for(const {chain,parts} of rev){
      const Z=chain.at(-1).clone().sub(chain[0]).normalize();
      const X=V().crossVectors(up,Z).normalize(),Y=V().crossVectors(Z,X).normalize();
      // 将曲折主轴和针簇都纳入边界，不能为省面积裁掉倾斜梢端。
      let minZ=Infinity,maxZ=-Infinity;
      const needleLines=[];
      const entries=[];
      const include=(p,r)=>{
        minZ=min(minZ,p.dot(Z)-r);maxZ=max(maxZ,p.dot(Z)+r);
        entries.push([p,r]);
      };
      for(let p of chain)include(p,.018);
      for(let twig of parts){
        include(twig.a,twig.width*1.35);
        include(twig.b,twig.width*1.53);
        for(let i=0;i<needles3D.leaves.length;i+=2){
          const n=needles3D.leaves[i];
          const a=n.start.clone().applyMatrix4(twig.tr);
          const b=n.end.clone().applyMatrix4(twig.tr);
          needleLines.push([a,b,n.pigment*twig.cover,n.frosty]);
        }
      }
      for(let axis=0;axis<2;axis++){
        const slot=count++,flat=axis?Y:X,normal=axis?X:Y;
        const ox=(slot%16)*N,oy=(slot>>4)*N;
        let u0=Infinity,u1=-Infinity,depth=0;
        for(let [p,r] of entries){
          u0=min(u0,p.dot(flat)-r);u1=max(u1,p.dot(flat)+r);
          depth+=p.dot(normal);
        }
        depth/=entries.length;
        const kx=(N-4)/(u1-u0),ky=(N-4)/(maxZ-minZ);
        c.save();c.translate(ox,oy);c.beginPath();c.rect(1,1,N-2,N-2);c.clip();
        const line=(a,b,color,width)=>{
          c.strokeStyle=color;c.lineWidth=width;
          c.beginPath();
          c.moveTo(2+(a.dot(flat)-u0)*kx,2+(a.dot(Z)-minZ)*ky);
          c.lineTo(2+(b.dot(flat)-u0)*kx,2+(b.dot(Z)-minZ)*ky);c.stroke();
        };
        for(let i=1;i<chain.length;i++)line(chain[i-1],chain[i],"rgb(0,81,222)",2.116-.951*i/chain.length);
        for(let twig of parts)line(twig.a,twig.b,"rgb(0,84,116)",.789);
        for(let [a,b,age,frost] of needleLines){
          const light=Math.floor(age*112),r=Math.floor(frost*73);
          line(a,b,"rgb("+r+","+light+",0)",.73+.283*age);
        }
        c.restore();
        for(let j=0;j<2;j++)for(let i=0;i<2;i++){
          const p=flat.clone().multiplyScalar(i?u1:u0).addScaledVector(normal,depth)
            .addScaledVector(Z,j?maxZ:minZ);
          const n=normal.clone().multiplyScalar(axis?.63:.85).addScaledVector(flat,i?.54:-.54).normalize();
          const h=fronds.vert(p,n,(2+i*(N-4))/N,(2+j*(N-4))/N,2,.842+.248*j,m.loaded,slot);
          if(i&&j)fronds.quad(h-3,h-2,h-1,h);
        }
      }
    }
    m.forms.push(fronds.geo());
  }
  if(count>256)throw new Error("云杉分枝图集越界");
  return reduceNeedles(c,W,16,count);
}

