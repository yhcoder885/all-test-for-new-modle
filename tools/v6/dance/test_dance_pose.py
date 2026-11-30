"""Cold acceptance smoke; run on the Blender file, not a producer JSON."""
import bpy, math, sys
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
name='Suzu V6 | Starlight Step'
assert rig.animation_data is not None and rig.animation_data.action is not None
assert rig.animation_data.action.name==name,'the previous 342-frame performance is not this dance'
assert scene.render.fps==30 and (scene.frame_start,scene.frame_end)==(1,450)
frames={1,27,54,91,106,128,146,166,178,220,274,310,366,443,450}
wr=[]; headings=[]
for f in range(1,451):
 scene.frame_set(f);bpy.context.view_layer.update()
 d=rig.pose.bones['J_Bip_R_UpperLeg'].head-rig.pose.bones['J_Bip_L_UpperLeg'].head
 headings.append(math.degrees(math.atan2(d.y,d.x)))
 if f in frames:wr.append(tuple(rig.pose.bones['J_Bip_R_Hand'].head))
turn=sum((b-a+180)%360-180 for a,b in zip(headings[230:326],headings[231:327]))
assert 355.<turn<365., ('no actual full signed hip turn',turn)
assert abs(headings[273])>160.,'no actual rear-facing forensic pose'
assert max(math.dist(a,b)for a,b in zip(wr,wr[1:]))>.15, 'pose does not articulate'
assert len(rig.data.bones)==186
assert len(bpy.data.objects['Face'].data.shape_keys.key_blocks)==58
print('Native 450-frame animation smoke passed', turn)
