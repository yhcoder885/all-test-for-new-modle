"""Make the native files easy to animate, with pose assets and previews.
A fallback per-point paint layer helps users see the irises in Solid mode.
Materials still use their original high-resolution image and UV attributes.
"""
import bpy,os
from pathlib import Path
def ready_for_editing():
 import numpy as np,json
 root=Path(__file__).resolve().parents[1]
 d=bpy.data;scene=bpy.context.scene
 arm=next(o for o in scene.objects if o.type=='ARMATURE')
 meta=d.texts.get('00 • 使用说明') or d.texts.new('00 • 使用说明')
 meta.clear();meta.write((root/'src/manual.txt').read_text());meta.cursor_set(0)
 for screen in d.screens:
  for area in screen.areas:
   if area.type=='TEXT_EDITOR':area.spaces.active.text=meta
   if area.type=='VIEW_3D':
    view=area.spaces.active
    view.shading.type='SOLID';view.shading.light='FLAT';view.shading.color_type='VERTEX'
    view.shading.background_type='VIEWPORT';view.shading.background_color=(.835,.824,.91)
    view.shading.show_object_outline=False
    view.shading.show_cavity=True;view.shading.cavity_type='SCREEN'
    view.shading.curvature_ridge_factor=.43;view.shading.curvature_valley_factor=1.15
 scene.display.shading.color_type='VERTEX';scene.display.shading.light='FLAT'
 art=next(i for i in d.images if i.name.startswith('A •'))
 w,h=art.size;pixel=np.empty(w*h*4,'f');art.pixels.foreach_get(pixel)
 T=pixel.reshape(h,w,4)[:,:,:3]
 T=np.where(T<=.04045,T/12.92,((T+.055)/1.055)**2.4)
 mapped=0
 for m in d.meshes:
  attrs=m.attributes
  if 'Use print' not in attrs:continue
  n=len(m.vertices)
  def column(name,tag,k):
   out=np.empty((n,k),'f');attrs[name].data.foreach_get(tag,out.ravel());return out
  u,v=column('ArtUV','vector',3)[:,:2].T
  u=np.clip(u*w-.5,0,w-1.001);v=np.clip(v*h-.5,0,h-1.001)
  x=u.astype(int);y=v.astype(int);a=(u-x)[:,None];b=(v-y)[:,None]
  pigment=(T[y,x]*(1-a)+T[y,x+1]*a)*(1-b)+(T[y+1,x]*(1-a)+T[y+1,x+1]*a)*b
  C=column('Tint','color',4);factor=column('Use print','value',1)
  C[:,:3]=C[:,:3]*(1-factor)+pigment*factor
  name='Pearl • Solid'
  layer=m.color_attributes.get(name) or m.color_attributes.new(name,'FLOAT_COLOR','POINT')
  layer.data.foreach_set('color',C.ravel());m.color_attributes.active_color=layer
  m.color_attributes.render_color_index=m.color_attributes.find(name)
  mapped+=1
 # Previews are small, in-file images taken from the actual posed meshes.
 image=root/'qa/moods.png'
 contact=None
 if image.exists():
  tmp=d.images.load(str(image),check_existing=False)
  tmp.scale(512,256);contact=np.empty(512*256*4,'f');tmp.pixels.foreach_get(contact)
  contact=contact.reshape(256,512,4)
  if tmp.is_float:contact[:,:,:3]=np.where(contact[:,:,:3]>.0031308,1.055*np.maximum(contact[:,:,:3],0)**(1/2.4)-.055,12.92*contact[:,:,:3])
  d.images.remove(tmp)
 face=arm.pose.bones['Face']
 props=[k for k in face.keys() if type(face[k])==float]
 assert len(props)==12,props
 for i,(title,label,values) in enumerate(json.loads((root/'src/faces.json').read_text())):
  name='Face %02d  •  %s  /  %s'%(i+1,title,label)
  act=d.actions.get(name)
  if not act:
   act=d.actions.new(name);act.id_root='OBJECT';act.use_fake_user=True
   for key in props:
    curve=act.fcurves.new(face.path_from_id()+'["'+key+'"]',index=0,action_group='Face')
    curve.keyframe_points.insert(1,float(values.get(key,0)))
   act.asset_mark()
   act.asset_data.description='白龙 A · '+title+'    |    Face — 12 controls'
   act.asset_data.tags.new('Face')
   act.asset_data.tags.new('Pearl')
  if contact is not None:
   cx=i%4;cy=1-i//4
   pixels=contact[cy*128:(cy+1)*128,cx*128:(cx+1)*128]
   p=act.preview_ensure();p.image_size=(128,128)
   rgba=np.ascontiguousarray(np.rint(np.clip(pixels,0,1)*255),'u1').view('i4')
   p.image_pixels=rgba.ravel().tolist()
 # Preserve the existing combined action and the exact integer-frame keys.
 src=arm.animation_data.action if arm.animation_data else None
 if src and len(src.fcurves)>20:
  for offset,label in [(0,'Pearl 01  •  静候  /  Breathe'),(168,'Pearl 02  •  招手  /  Greeting')]:
   if label in d.actions:continue
   clip=d.actions.new(label);clip.id_root='OBJECT';clip.use_fake_user=True
   for curve in src.fcurves:
    fc=clip.fcurves.new(curve.data_path,index=curve.array_index,action_group=curve.group.name if curve.group else 'Pearl')
    times=range(1,170)
    co=np.array([(f,curve.evaluate(f+offset)) for f in times],'f')
    fc.keyframe_points.add(len(times));fc.keyframe_points.foreach_set('co',co.ravel())
    for k in fc.keyframe_points:k.interpolation='LINEAR'
    fc.update()
   for bone in arm.pose.bones:
    if not bone.name.startswith('IK '):continue
    path=bone.path_from_id()+'["Space"]'
    if not clip.fcurves.find(path):
     fc=clip.fcurves.new(path,index=0,action_group=bone.name)
     fc.keyframe_points.insert(1,float(bone['Space']))
   clip.use_frame_range=True;clip.frame_start=1;clip.frame_end=169
 scene.frame_set(1)
 bpy.context.view_layer.objects.active=arm
 for obj in bpy.context.selected_objects:obj.select_set(False)
 arm.select_set(True)
 print('ATELIER',mapped,'solid paint layers;',len(d.actions),'actions;',len(props),'channels',flush=True)
ready_for_editing()
if Path(__file__).name=='finish.py':
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['OUTPUT']),compress=True)
