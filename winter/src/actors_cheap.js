// 每种附件在同一组顶点上分两次减少索引。保留角色的原色、轮廓和弯曲方向。
// 近远等级按屏幕上每米的像素数判断，宽角、微距与照片变焦共用。
function lodName(geo){
 let p=geo.attributes.position;
 return p.count+'_'+geo.index.count+'_'+Math.round(p.getY(0)*1e4)+'_'+Math.round(p.getZ(p.count-1)*1e4);
}
function costumeLOD(geo){
 if(!geo.index)return null;
 const data=typeof costumeIndex==='undefined'?null:costumeIndex[lodName(geo)];
 if(!data)return null;
 const meta=geo.userData;
 const size=geo.boundingSphere;
 if(!size)geo.computeBoundingSphere();
 const r=geo.boundingSphere.radius;
 // 以实际可见的细节宽度设置档位。大车和弯曲挽具的轮廓比细小袖边更早需要全密度。
 const density=r>1.?93:r>.539?114:r>.319?147:r>.193?181:r>.093?227:264;
 meta.sparseRange=density;
 meta.tinyRange=r>1.?13:r>.58?22:r>.24?32:r>.093?43:54;
 const id=geo.attributes.uv?.getX(0)||0;
 if(r<.16&&id>5.2&&id<5.4)meta.minProjected=.838;
 if(r<.17&&id>8.9&&id<9.1)meta.minProjected=1.34;
 if(r<.082&&id>4.9&&id<5.1)meta.minProjected=1.082;
 function level(encoded){
   if(!encoded)return null;
   const g=new T.BufferGeometry();
   for(let key in geo.attributes)g.setAttribute(key,geo.attributes[key]);
   g.setIndex(new T.BufferAttribute(actorData(encoded,Uint16Array),1));
   return g;
 }
 if(!Array.isArray(data))return level(data);
 const g=level(data[0]);
 g.userData.tiny=level(data[1]);
 return g;
}
