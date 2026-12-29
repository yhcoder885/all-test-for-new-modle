"""Pose rig for Pearl. Rig controls use only native constraints, transforms
and simple expressions. There are no script, camera or external-file drivers."""
group('00   Pearl  /  armature')
# A small flexible root at the ahoge and separate lock chains. Split the
# cheek from the long sections; only the long sections reach the hem.
def change_group(o,old,new):
 g=o.vertex_groups.get(old)
 if g:g.name=new
for side_s,side in pair():
 last='Head'
 for j,(z,h) in enumerate([(495,391),(391,296),(296,190),(190,98)]):
  last=bone('Lock.%02d'%int(j+1)+side,(side_s*(104+13*j),87+25*j,z),(side_s*(117+13*j),112+25*j,h),last,(0,-1,0),j>0)
 cheekbone=bone('Tendril.01'+side,(side_s*132,-30,480),(side_s*111,-46,390),'Head',(0,-1,0))
 cheekbone=bone('Tendril.02'+side,(side_s*111,-46,390),(side_s*99,-86,330),cheekbone,(0,-1,0),True)
 for part in parts:
  if part.name.startswith('Cheek •') and part.name.endswith(side):
   for i in [1,2]:change_group(part,'Lock.0'+str(i)+side,'Tendril.0'+str(i)+side)
bone('Silk crest',(-2,-84,661),(-8,-67,727),'Head',(0,-1,0))
for ob0 in parts:
 if ob0.name.startswith('Forelock •'):
  ob0.vertex_groups.clear()
  weights(ob0,vertical([(664,'Head'),(692,'Silk crest')]))
# Explicit IK poles derived from neutral bend planes. IK blends are independent
# for each arm and leg. The zero blend always leaves normal FK keys available.
ik_table=[]
for s,a in pair():
 for armkind in [True,False]:
  first=('Upper arm' if armkind else 'Thigh')+a
  second=('Forearm' if armkind else 'Shin')+a
  tip=('Hand' if armkind else 'Foot')+a
  H,M=bones[first][:2];E,F=bones[tip][:2]
  axis=(E-H).normalized()
  axis2=M-H-axis*(M-H).dot(axis)
  pole=M+axis2.normalized()*(105 if armkind else 142)
  ctrl=bone('IK '+tip,E,F,'Master',bones[tip][3],deform=False)
  label=bone(('Pole elbow' if armkind else 'Pole knee')+a,pole,pole+V((0,0,21)),'Master',deform=False)
  ik_table.append((first,second,tip,ctrl,label))
rigdata=D.armatures.new('Pearl • A')
rig=D.objects.new('Pearl • Controls',rigdata)
collection.objects.link(rig)
rig.show_in_front=True;rig.data.display_type='OCTAHEDRAL'
bpy.context.view_layer.objects.active=rig
for o0 in bpy.context.selected_objects:o0.select_set(False)
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(p,q,parent,z,connect,deform) in bones.items():
 e=rigdata.edit_bones.new(name);e.head=p;e.tail=q;e.use_deform=deform
 if parent:
  e.parent=rigdata.edit_bones[parent]
  if connect:
   assert (e.parent.tail-e.head).length<.001,(name,e.parent.name)
   e.use_connect=True
 if z is not None and V(z).cross((q-p).normalized()).length>.001:e.align_roll(V(z))
bpy.ops.object.mode_set(mode='OBJECT')
PC=rig.pose.bones
def prop(obj,key,v=0.,minimum=0.,maximum=1.,description=''):
 obj[key]=float(v)
 obj.id_properties_ui(key).update(min=float(minimum),max=float(maximum),soft_min=float(minimum),soft_max=float(maximum),default=float(v),description=description)
def drive(obj,key,expr,variables,ctrl='Face',index=None):
 fc=obj.driver_add(key) if index is None else obj.driver_add(key,index)
 d=fc.driver;d.type='SCRIPTED'
 for var,k in variables.items():
  x=d.variables.new();x.name=var;x.type='SINGLE_PROP'
  o=x.targets[0];o.id=rig;o.data_path='pose.bones["'+ctrl+'"]["'+k+'"]'
 d.expression=expr
 return fc
# Every setting lives in an obvious place in the N-panel of Pose Mode.
gloss={'Gaze':'Horizontal saccade / 眼神左右','Blush':'Peach cheek tint / 面颊升温','Smile':'Lip corners / 嘴角弧度','Voice':'Open-mouth vowel / 开口','Brow lift':'Brow height / 眉高','Curious':'Uneven brow tilt / 挑眉','Blink':'Eyelid travel / 闭眼','Joy':'Lift the closed lid arch / 弯眼笑','Squint':'Raise the cheek against the eye / 眼下缘抬起'}
for name,(lo,hi,val) in control_specs.items():
 prop(PC['Face'],name,val,lo,hi,gloss.get(name.split('.')[0],''))
for pb in PC:pb.rotation_mode='QUATERNION'
for key,expr,VARS in shape_specs:drive(key,'value',expr,VARS)
for mat in eyesmat.values():drive(mat.node_tree.nodes['Look'].inputs['Scale'],'default_value','x',{'x':'Gaze'})
drive(skinmat.node_tree.nodes['Blush'].inputs[1],'default_value','x',{'x':'Blush'})
# Length-aware finger curl. The bend axis is local Z, aligned to the hand in
# the source profiles. Spread, twist and heel roll remain directly keyable.
for s,a in pair():
 pb=PC['Hand'+a]
 prop(pb,'Curl',0,-.3,1,'Combined grip / 握力')
 prop(pb,'Clearance',0.,0.,1.,'Retract scalloped cuff along the forearm / 袖口提起')
 prop(pb,'Fan',0,-.65,1,'Finger spread / 分指')
 for j,dname in enumerate(('Index','Middle','Ring','Little','Thumb')):
  prop(pb,dname,0,-.35,1.,'Additional curl / 独立屈曲')
  for k in [1,2] if j==4 else [1,2,3]:
   finger=PC[dname+' '+str(k)+a]
   finger.rotation_mode='XYZ'
   k0=s*radians(((30,48,29) if j<4 else (18,27))[k-1])
   amp=(.69,.91,.98,1.,.72)[j]
   drive(finger,'rotation_euler','%.8f*max(-0.35,min(1,g*%.3f+d))'%(k0,amp),{'g':'Curl','d':dname},pb.name,2)
   if k==1:
    drive(finger,'rotation_euler','%.8f*x'%radians((-6,-1,4,10,-12)[j]),{'x':'Fan'},pb.name,0)
# Calibrate each bend direction with the actual solver at zero pose, before
# binding the meshes. The final IK toggle is only driven after this test.
ik_sanity={}
for first,second,tip,ctrl,pole in ik_table:
 con=PC[second].constraints.new('IK')
 con.name='Two link • '+tip;con.target=rig;con.subtarget=ctrl
 con.pole_target=rig;con.pole_subtarget=pole
 con.chain_count=2;con.use_stretch=False;con.iterations=250
 PC[first].ik_stretch=0.;PC[second].ik_stretch=0.
 prop(PC[ctrl],'Space',0.,description='0 FK   /   1 IK')
 def get_joint(angle):
  con.pole_angle=angle;bpy.context.view_layer.update()
  return rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones[first].tail.copy()
 H,M=bones[first][:2];E=bones[tip][0];d=(E-H).normalized()
 def proj(x):return (x-H)-d*(x-H).dot(d)
 calc=proj(get_joint(0));expect=proj(M)
 angle=atan2(d.dot(calc.cross(expect)),calc.dot(expect))
 estimates=[]
 for t in [0,angle,-angle]:
  estimates.append(((get_joint(t)-M).length,t))
 err,t=min(estimates)
 for attempt in range(3):
  v=proj(get_joint(t));residual=atan2(d.dot(v.cross(expect)),v.dot(expect))
  for l in [t+residual,t-residual]:
   newerr=(get_joint(l)-M).length
   if newerr<err:err,t=newerr,l
 con.pole_angle=t
 con.influence=0.
 ik_sanity[tip]=[round(err,6),round(t,6)]
 drive(con,'influence','k',{'k':'Space'},ctrl)
 con2=PC[tip].constraints.new('COPY_ROTATION')
 con2.name='Orient • '+tip;con2.target=rig;con2.subtarget=ctrl
 con2.target_space='POSE';con2.owner_space='POSE';con2.influence=0.
 drive(con2,'influence','k',{'k':'Space'},ctrl)
bpy.context.view_layer.update()
log('IK',ik_sanity)
# Controllers are grouped so that the viewport need never show every joint.
palette={
 '01  Main':('THEME04',True),'02  Expression':('THEME09',True),'03  FK limbs':('THEME03',True),
 '04  IK targets':('THEME02',False),'05  Fingers':('THEME05',False),'06  Feet':('THEME06',False),
 '07  Dragon':('THEME12',True),'08  Hair':('THEME11',False),'09  Dress':('THEME08',False)}
def cat(n):
 if n=='Face':return 2
 if n.startswith(('IK ','Pole ')):return 4
 if n.startswith(('Thumb','Index','Middle','Little','Ring')):return 5
 if n.startswith(('Toe ','Ball')):return 6
 if n.startswith(('Wing','Tail')):return 7
 if n.startswith(('Lock.','Tendril.','Silk crest')):return 8
 if n.startswith(('Sleeve','Hem ','Watch','Chatelaine')):return 9
 if n.startswith(('Upper arm','Forearm','Hand','Thigh','Shin','Foot','Collar')):return 3
 return 1
for cidx,(label,(color,enable)) in enumerate(palette.items(),1):
 bucket=rigdata.collections.new(label)
 for b0 in rigdata.bones:
  if cat(b0.name)==cidx:
   bucket.assign(b0);b0.color.palette=color
 bucket.is_visible=enable
# Simple wire widgets are ordinary mesh datablocks, not external add-ons.
group('98   Widgets  /  viewport only')
def widget(name,pts):
 m=D.meshes.new('WGT '+name)
 edges=[]
 for i in range(1,len(pts)):edges.append((i-1,i))
 m.from_pydata(pts,edges,[])
 o=D.objects.new('WGT '+name,m);collection.objects.link(o);o.hide_render=True
 o.hide_set(True)
 return o
def circle(name,t=1):
 return widget(name,[(sin(u),t*cos(u),0) for u in np.linspace(0,2*pi,49)])
ring=circle('Oval',.68)
crossdiamond=widget('Diamond',[(0,1,0),(1,0,0),(0,-1,0),(-1,0,0),(0,1,0),(0,.74,0),(.74,0,0),(0,-.74,0),(-.74,0,0),(0,.74,0)])
anchor=widget('Master',[(0,0,1.2),(-.16,0,.84),(-1,0,.84),(-1,0,-.8),(1,0,-.8),(1,0,.84),(.16,0,.84),(0,0,1.2)])
smilewidget=widget('Face',[(-1,-.7,0),(-1,.7,0),(1,.7,0),(1,-.7,0),(-1,-.7,0),(-.65,-.7,0),(-.5,-.22,0),(-.28,-.4,0),(.28,-.4,0),(.5,-.22,0)])
def use_shape(name,shape,r,move=(0,0,0)):
 pb=PC[name];pb.custom_shape=shape;pb.use_custom_shape_bone_size=False
 pb.custom_shape_scale_xyz=(r,r,r)
 pb.custom_shape_translation=move
use_shape('Master',anchor,189)
use_shape('Head',ring,164,(0,123,0))
use_shape('Center',crossdiamond,28)
use_shape('Face',smilewidget,29,(238,35,0))
for s,a in pair():
 for n in ('Hand','Foot'):use_shape('IK '+n+a,crossdiamond,23.7)
 for n in ('Pole elbow','Pole knee'):use_shape(n+a,crossdiamond,16.)
# Armature deformation before the non-destructive limit surface and ink.
# Per-object bind stacks never reference the turntable camera.
for ob0 in parts:
 if ob0.get('Cuff hand'):
  drive(ob0.data.shape_keys.key_blocks['Cuff • wrist clearance'],'value','u',{'u':'Clearance'},ob0['Cuff hand'])
 for g in ob0.vertex_groups:
  assert g.name in PC,(ob0.name,g.name)
 mod=ob0.modifiers.new('Pearl • DQ skin','ARMATURE')
 mod.object=rig;mod.use_deform_preserve_volume=True;mod.use_vertex_groups=True
 if len(ob0.modifiers)>1 and ob0.modifiers[0].type!='NODES':ob0.modifiers.move(len(ob0.modifiers)-1,0)
 ob0.parent=rig
rig['Notes']='Face custom properties • Hand curl and spread • IK Space 0→1 • secondary chains grouped by bone collection'
rig['Basis']='A / community character / CC BY-NC-SA 4.0'
rigdata.bones.active=rigdata.bones['Face']
rigdata.bones.active.select=True
rigdata.show_names=False
bpy.context.view_layer.update()
log('bones',len(PC),'shapes',len(shape_specs))
(base/'qa'/'skeleton.json').write_text(json.dumps({'bone_count':len(PC),'driven_shapes':len(shape_specs),'controls':control_specs,'ik_rest_error_mm_and_angle_rad':ik_sanity,'bones':{k:{'head':list(v[0]),'tail':list(v[1]),'parent':v[2],'deform':v[5]} for k,v in bones.items()}},indent=1))
