"""Blender 4.3 build for the white dragon study. Geometry units match the reference sheet."""
import bpy,math,os,sys,json,time,hashlib
from pathlib import Path
import numpy as np
from math import sin,cos,pi,sqrt,exp,radians,atan2,hypot
from mathutils import Vector as V, Matrix,Quaternion,Euler
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
t0=time.time()
def log(*args):print('%.2fs'%(time.time()-t0),*args,flush=True)
def load(n):
 path=base/'src'/(n+'.py')
 log(n)
 exec(compile(path.read_text(),str(path),'exec'),globals())
os.chdir(base)
(base/'cache').mkdir(exist_ok=True)
(base/'output').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data;sc=bpy.context.scene
sc.name='白龙 · A   /   Pearl'
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.max_bounces=0;sc.cycles.use_light_tree=False
sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=48
sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
sc.render.resolution_x=sc.render.resolution_y=1200
sc.render.resolution_percentage=100
sc.render.fps=24
sc.world=D.worlds.new('Porcelain studio');sc.world.color=(1,1,1)
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.001
sc.frame_start=1;sc.frame_end=144
bpy.context.preferences.filepaths.save_version=0
imgfile=base/'refs'/'A.png'
assert hashlib.sha256(imgfile.read_bytes()).hexdigest()=='6d9b9d8bb8d85dc2ba35838694bed8e5ae57664637822b136301bed3091d7d7e'
art=D.images.load(str(imgfile));art.name='A • ZipZipPipe • CC BY-NC-SA 4.0';art.pack()
load('common')
stages=os.getenv('LAYERS','skull eyes locks ornament fall body dress cloak sleeves shoes wings tail tonepass rig motion finish').split()
for block in stages:
 if (base/'src'/(block+'.py')).is_file():load(block)
for ob in parts:
 if ob.get('line',0):outline(ob,ob['line'])
for m in D.materials:
 if m.use_nodes:m.cycles.emission_sampling='NONE'
group('99  Studio')
cd=D.cameras.new('Turntable • orthographic');cd.type='ORTHO';cd.ortho_scale=848;cd.clip_start=1;cd.clip_end=5400
cam=D.objects.new('Portrait',cd);collection.objects.link(cam);sc.camera=cam
cam.location=(0,-1800,375);cam.rotation_euler=(pi/2,0,0)
for scr in D.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.clip_start=.25;space.clip_end=12000
   space.overlay.show_overlays=False
   space.region_3d.view_location=(0,0,375);space.region_3d.view_distance=1220
   space.region_3d.view_perspective='ORTHO';space.region_3d.view_rotation=Euler((pi/2,0,0)).to_quaternion()
   space.shading.type='SOLID';space.shading.light='FLAT';space.shading.color_type='VERTEX'
sc.frame_set(1);bpy.context.view_layer.update()
log('parts',len(parts),'vertices',sum(len(o.data.vertices) for o in parts))
if not os.getenv('NOSAVE'):
 bpy.ops.wm.save_as_mainfile(filepath=str(base/os.getenv('BLEND','output/Pearl.blend')),compress=True)
 log('saved')
if os.getenv('SHOTS'):load('draw')
