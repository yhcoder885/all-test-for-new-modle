"""由 live.py 完成日常游玩后执行。固定摄影机、实机渲染。标记脚印和时间的诊断输入不写入发行页。"""
def snap(name,code):
 shot(pg,code,out/(name+'.jpg'))
def eye(name,pos,aim,fov=56,pre='',post=''):
 v=lambda p:'V('+','.join(map(str,p))+')'
 snap(name,f'{pre};mode="inspect";t+=.12;focus.value=3;frame({v(pos)},{v(aim)},{fov});draw(.12);{post}')
print('profile',pg.evaluate('''()=>{let top={};scene.traverse(m=>{if(!m.geometry||!m.visible)return;
 let g=m.geometry,c=(g.index?.count||g.attributes.position?.count||0)/3*(m.isInstancedMesh?m.count:1);
 let k=g.type+g.id;top[k]=(top[k]||0)+c;});return Object.entries(top).sort((a,b)=>b[1]-a[1]).slice(0,16)}'''),flush=True)
pg.set_viewport_size(dict(width=688,height=388))
snap('cocoa','arrive(point("cocoa"));ctxButton.click();t+=1;draw(.15)')
snap('friend','arrive(point("friend"));ctxButton.click();t+=.83;draw(.15)')
snap('rail-car','arrive(point("rail"));ctxButton.click();t+=8;draw(.14)')
snap('rail-door','railYaw=1.83;t+=2;draw(.14)')
snap('rail-seat','railYaw=3.02;t+=1;draw(.14)')
snap('rail-far','railYaw=.037;t+=20;draw(.14)')
snap('station','leaveTrain();t+=.2;draw(.14)')
pg.keyboard.press('h')
print('hide',pg.evaluate('getComputedStyle(bar).visibility'),flush=True)
pg.keyboard.press('h')
# 包括偏离中点的平移、推至限位后拉回及两次转向
pg.keyboard.press('g')
for i in range(17):
 a=i if i<=8 else 16-i
 snap('orb%02d'%i,'orbit.a='+str(a*.78539816)+';orbit.b='+str(.185 if i<9 else .62)+';t+=.39;draw(.1)')
for i,c in enumerate(['zoom(1.79);pan(-33,21)','zoom(.37,346,183)','zoom(.49)','zoom(.042)','zoom(400)']):
 snap('zoom%d'%i,c+';t+=.1;draw(.1)')
pg.keyboard.press('g')
pg.evaluate('detailTour()')
for i,dt in enumerate([.05,1.9,3.11,3.4,5.68,5.9,7,8.42,8.55,10.71,10.9,12.3,13.9,15.22,16.7,17.9,18.2]):
 snap('detail%02d'%i,'t=detailStart+'+str(dt)+';draw(.1)')
# 同一窗的外部光、倒影、透射；最后一张关闭后期并改成中性光
for i,(x,y,z) in enumerate([(1,1.4,10.87),(2.6,1.8,12.2),(3.4,1.51,12.02),(4.15,1.24,13.26),(4.3,.67,12.25)]):
 eye('glass%d'%i,(x,y,z),(5.75,1.39,12.85 if i else 10.87),64)
for i,value in enumerate([1,.42,0]):
 eye('light%d'%i,(3.74,1.51,12.24),(5.94,1.35,12.54),58,f'cafeSwitch={value};cafePower.value={value}')
eye('neutral',(3.74,1.51,12.24),(5.94,1.35,12.54),58,'cafePower.value=1;cafeSwitch=true',
    '''let col=sun.color.clone();sun.color.set(0xffffff);renderer.setRenderTarget(null);renderer.clear();renderer.render(scene,cam);sun.color.copy(col)''')
# 时间、空间分离验证。先让玩家走，记录真实落点，固定同一组脚印作远摄。
pg.evaluate('''()=>{mode="walk";clearInput();yaw=pitch=0;user.set(2.87,1.65,14.11);keys.KeyW=1;
 sceneWeather=weatherBlend=0;for(let i=0;i<29;i++){t+=.1;step(.1)};keys.KeyW=0;pitch=-.847;yaw=pi;draw(.1);}''')
print('player',pg.evaluate('[user.toArray(),tracks.slice(-4).map(p=>[p.x,p.z,p.pressure]),stampGrid.size]'),flush=True)
for i,d0 in enumerate([2,4,6,12,20,2]):
 eye('track%d'%i,(2.86,1.19,11.65+d0),(2.86,0,11.65),min(62,240/d0))
for i,(x,z) in enumerate([(.08,7),(.08,4.8),(.08,3.11),(.43,4.01),(-14.8,5.1),(-13.51,6.59),(-13.36,7.4)]):
 eye('fir%d'%i,(x,1.39,z),(0 if i<4 else -13.31,1.8,0 if i<4 else 9.15))
for i,(p0,p1) in enumerate([
 ((-15.32,.27,5),(-18,.47,1)),((-11.79,.14,1.81),(-9.4,.16,1.89)),((-24.7,.46,-1.69),(-14,.28,1.4)),
 ((3.14,.255,13.8),(3.65,.36,14)),((3.59,2.2,13.41),(3.65,3.52,14)),((4.41,2.8,14.4),(3.65,3.3,14)),
 ((10.18,7.4,13.77),(7.9,6.13,10.6)),((13.31,2.2,9.74),(8.75,3.55,10.9)),((10.3,2.08,14.08),(7,2.3,14.6)),
 ((8.5,21.6,-13),(8,18,-9)),((6,13,-14.9),(8,13,-8.6)),((0,.43,31.31),(1,.24,32.52))]):
 eye('angle%02d'%i,p0,p1,66)
for i,(quality,snow) in enumerate([('low',0),('auto',0),('high',0),('high',2),('auto',2),('low',2)]):
 eye('tier%d'%i,(1.07,1.38,9.6),(1,3,1),64,'chosenQuality="'+quality+'";sceneWeather=weatherBlend='+str(snow)+';resize()')
# 在相邻两圈保持固定外部观察关系，按 1.25 秒采样环线。检查位置、尾迹、着色器是否重置。
pg.evaluate('chosenQuality="auto";sceneWeather=weatherBlend=1;resize()')
for i in range(65):
 snap('air%02d'%i,'''mode='inspect';t=123+'''+str(1.25*i)+''';{
  let {p,d}=flightPose(t),a=p.clone().addScaledVector(d,4);
  let q=a.clone().addScaledVector(V(-d.z,0,d.x).normalize(),11);q.y+=3.7;
  frame(q,a,58);focus.value=11;draw(.15);
 }''')
print('FINAL',pg.evaluate('[t,stampGrid.size,renderer.info.memory]'),flush=True)
