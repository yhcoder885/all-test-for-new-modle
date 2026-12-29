// 如果部件重新排序或更换几何，不允许把旧烘焙按序号套到新模型上。先用模型名和顶点数双重匹配。
{
 const expected=/* @LABELS@ */,items=new Map();
 const v=atob('/* @HOMES@ */');
 let cursor=0;
 for(let [name,n] of expected) {
   items.set(name,[cursor,n]);cursor+=4*n;
 }
 if(cursor!==v.length)throw new Error('房间照明数据长度错误');
 den.traverse(o=>{
  if(!o.userData.home)return;
  const tag=items.get(o.name),a=o.geometry.attributes.illum;
  if(!tag||tag[1]!==a.count){console.warn('房间照明等待更新 '+o.name);return}
  for(let i=0;i<a.array.length;i++)a.array[i]=v.charCodeAt(tag[0]+i);
 });
 loadSurface('deskMask','data:image/png;base64,/* @TABLE@ */');
 denUniform.tableCast.value=pavements.deskMask.value;
 denUniform.hasBake.value=1;
}
