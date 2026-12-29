import bpy,os,math
from pathlib import Path
from mathutils import Vector, Euler
base=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.environ['SS'])
sc.render.resolution_x=sc.render.resolution_y=int(os.environ['SIZE'])
sc.frame_set(int(os.environ['START']))
yaw,pitch=[math.radians(float(os.getenv(k,0))) for k in ('YAW','PITCH')]
z=float(os.getenv('HEIGHT',375))
sc.camera.data.ortho_scale=float(os.getenv('SCALE',840))
view=Euler((math.pi/2-pitch,0,yaw))
sc.camera.location=Vector((0,0,z))+view.to_matrix()@Vector((0,0,1800))
sc.camera.rotation_euler=view
sc.render.filepath=str(base/('qa/'+os.environ['STEM']+'.png'))
bpy.ops.render.render(write_still=True)
