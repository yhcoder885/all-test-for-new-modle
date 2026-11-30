"""Measure the source scene's realized poses; emit evidence, not pass labels."""
import argparse,bpy,json,math,sys
from pathlib import Path
from mathutils import Vector

def qdist(a,b):
    return math.degrees(2*math.acos(min(1.,abs(a.dot(b)))))

a=argparse.ArgumentParser()
a.add_argument('--json',required=True)
a.add_argument('--start',type=int,default=1);a.add_argument('--end',type=int,default=450)
opts=a.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
b=rig.pose.bones
pts={}
bones=('Hips','Spine','Chest','Head','L_Hand','R_Hand','L_Foot','R_Foot','L_ToeBase','R_ToeBase','L_LowerArm','R_LowerArm','L_LowerLeg','R_LowerLeg')
def bone(n):return b['J_Bip_'+(n if n[1:2]=='_' else 'C_'+n)]
def angle(a,c,d):
    x=a-c;y=d-c
    return math.degrees(x.angle(y)) if x.length>1e-8 and y.length>1e-8 else None
prior=None;turn=0.;quant={n:0. for n in bones};trace=[]
for frame in range(opts.start,opts.end+1):
    s.frame_set(frame)
    state={n:((rig.matrix_world@bone(n).head),bone(n).matrix.to_quaternion()) for n in bones}
    h=state['Hips'][1];facing=h@Vector((0,0,1))
    head=state['Hips'][0]
    if prior:
        for n in bones:quant[n]=max(quant[n],qdist(prior[n][1],state[n][1]))
        old=prior['Hips'][1]@Vector((0,0,1))
        if abs(old.xy.length)>1e-5 and abs(facing.xy.length)>1e-5:
            turn+=math.degrees(math.atan2(old.x*facing.y-old.y*facing.x,old.x*facing.x+old.y*facing.y))
    row={'frame':frame,'hips_xyz_m':list(head),'relative_heading_degrees':turn}
    for side in ('L','R'):
        row.update({side+'_ankle':list(state[side+'_Foot'][0]),side+'_toe':list(state[side+'_ToeBase'][0])})
        for bones3,label in [(('UpperArm','LowerArm','Hand'),'elbow_deg'),(('UpperLeg','LowerLeg','Foot'),'knee_deg')]:
            row[side+'_'+label]=angle(*(rig.matrix_world@bone(side+'_'+x).head for x in bones3))
    trace.append(row);prior=state
out={'used_range':[opts.start,opts.end],'samples':len(trace),'fps':s.render.fps/s.render.fps_base,
     'max_bone_world_angular_delta_deg':quant,'trace':trace}
Path(opts.json).write_text(json.dumps(out,separators=(',',':'))+'\n')
print('DANCE RIG MEASURED',len(trace),'frames, head angular max',quant['Head'])
