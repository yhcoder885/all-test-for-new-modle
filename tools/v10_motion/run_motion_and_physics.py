#!/usr/bin/env python3
"""
Milestone 4 — Real-World Grounded Run-Stop-Wave Kinematics, Multi-Substep Hair/Skirt Physics
(with Analytical Thigh & Hand-to-Skirt Local Contact), Physics OFF vs ON Fixed-World-Camera MP4,
300% Tracked Shoe-Ground Contact Strip, Full-Body Clothed 360° Turntable, and Final Animated GLB!
"""
import json
import math
import os
import subprocess
import sys
import time
import numpy as np
import bpy
from mathutils import Vector, Matrix


def smoothstep(e0, e1, x):
    d = e1 - e0
    if abs(d) < 1e-9:
        return 0.0
    t = max(0.0, min(1.0, (x - e0) / d))
    return t * t * (3.0 - 2.0 * t)


def rot_bone_world(arm_obj, bname, world_axis, deg):
    pb = arm_obj.pose.bones.get(bname)
    if not pb or abs(deg) < 1e-6:
        return
    pb.rotation_mode = "QUATERNION"
    m = pb.bone.matrix_local.to_3x3()
    loc_ax = (m.inverted() @ Vector(world_axis).normalized()).normalized()
    q = Matrix.Rotation(math.radians(deg), 3, loc_ax).to_quaternion()
    pb.rotation_quaternion = pb.rotation_quaternion @ q


def clear_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def build_grid_floor():
    """Create a crisp 0.25m minor / 1.0m major studio reference ground plane at exact Z=0.000."""
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object
    fl.name = "Suzu_Ground_Grid"
    mat = bpy.data.materials.new("GroundGridMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.15

    # Procedural crisp 0.25m + 1.0m grid using Object/World coordinates via Brick textures!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Combine X and Y modulo distances for minor (0.25m) and major (1.0m) grid lines
    def grid_mask(spacing, width):
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "PINGPONG"; mx.inputs[1].default_value = spacing * 0.5
        my = nt.nodes.new("ShaderNodeMath"); my.operation = "PINGPONG"; my.inputs[1].default_value = spacing * 0.5
        nt.links.new(sep.outputs["X"], mx.inputs[0])
        nt.links.new(sep.outputs["Y"], my.inputs[0])
        lx = nt.nodes.new("ShaderNodeMath"); lx.operation = "LESS_THAN"; lx.inputs[1].default_value = width
        ly = nt.nodes.new("ShaderNodeMath"); ly.operation = "LESS_THAN"; ly.inputs[1].default_value = width
        nt.links.new(mx.outputs["Value"], lx.inputs[0])
        nt.links.new(my.outputs["Value"], ly.inputs[0])
        comb = nt.nodes.new("ShaderNodeMath"); comb.operation = "MAXIMUM"
        nt.links.new(lx.outputs["Value"], comb.inputs[0])
        nt.links.new(ly.outputs["Value"], comb.inputs[1])
        return comb.outputs["Value"]

    m_minor = grid_mask(0.25, 0.0045)
    m_major = grid_mask(1.00, 0.011)

    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = (0.14, 0.16, 0.20, 1.0)
    mix1.inputs["B"].default_value = (0.24, 0.27, 0.34, 1.0)
    nt.links.new(m_minor, mix1.inputs["Factor"])

    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = (0.46, 0.52, 0.64, 1.0)
    nt.links.new(m_major, mix2.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])

    nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    fl.data.materials.append(mat)
    return fl


def setup_motion_studio(res_x=540, res_y=720, samples=12):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 0.08
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.08

    world = bpy.data.worlds.new("MotionStudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.15, 0.17, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 0.58

    def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()
        return lo

    c = (0.0, -0.20, 0.85)
    add_area("Key",  ( 2.2,  2.6, 2.5), c, 195.0, 1.8, (1.00, 0.97, 0.94))
    add_area("Fill", (-2.4,  1.8, 1.5), c,  88.0, 2.0, (0.90, 0.94, 1.00))
    add_area("Rim",  (-0.5, -2.8, 2.0), c, 165.0, 1.6, (0.96, 0.98, 1.00))

    cam_d = bpy.data.cameras.new("MotionCam")
    cam_d.lens = 68.0
    cam_o = bpy.data.objects.new("MotionCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    scene.camera = cam_o
    return cam_o


def aim(cam, loc, target, lens=68.0):
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def eval_shoe_ground_z(shoe_obj, dg):
    """Evaluate exact world-space heel Z and forefoot Z of a Mary Jane shoe mesh."""
    eo = shoe_obj.evaluated_get(dg)
    me = eo.to_mesh()
    mw = eo.matrix_world
    z_all = []
    z_heel = []
    z_fore = []
    # Also find mean world Y to split heel vs forefoot dynamically
    ys = [(mw @ v.co).y for v in me.vertices]
    y_mid = 0.5 * (min(ys) + max(ys))
    for v in me.vertices:
        p = mw @ v.co
        z_all.append(p.z)
        if p.y < y_mid:
            z_heel.append(p.z)
        else:
            z_fore.append(p.z)
    eo.to_mesh_clear()
    return min(z_all), min(z_heel), min(z_fore), y_mid


def apply_base_kinematics(arm, frame, fps=24.0):
    """
    Smooth C2 analytical Run-Stop-Wave + Hand-to-Skirt Contact (48 frames @ 24fps = 2.00s):
      - Frames 0..18  (0.00..0.75s): Smooth forward run along +Y across ground grid (-0.62 -> +0.18m)
      - Frames 18..28 (0.75..1.17s): Smooth C2 brake stop & grounded 2-foot flat settle
      - Frames 28..47 (1.17..2.00s): Still grounded stance + Left-hand wave + Right-hand skirt graze!
    """
    t = frame / fps
    clear_pose(arm)

    # Smooth C2 velocity profile: 0.90 m/s -> smooth brake 0.62..1.14s -> exact 0.00 m/s!
    def vel(tau):
        return 0.90 * (1.0 - smoothstep(0.62, 1.14, tau))

    dt_int = 1.0 / 240.0
    steps = max(1, int(round(t / dt_int)))
    y_pos = -0.62
    for s_i in range(steps):
        y_pos += vel((s_i + 0.5) * dt_int) * dt_int
    v_now = vel(t)
    v_prev = vel(max(0.0, t - 0.02))
    a_now = (v_now - v_prev) / 0.02 if t > 0.01 else 0.0

    # Normalized locomotion envelope (1 during run, smoothly 0 by t=1.16s)
    run_env = 1.0 - smoothstep(0.66, 1.16, t)
    phase = 2.0 * math.pi * 2.05 * t

    def leg_angles(ph, env):
        s = math.sin(ph)
        c = math.cos(ph)
        thigh = (30.0 * s + 5.0) * env
        knee = (36.0 * max(0.0, -c) + 18.0 * max(0.0, s) + 5.0) * env
        push = max(0.0, -s - 0.15) * env
        ankle = -20.0 * push + 9.0 * max(0.0, s) * env
        toe = 22.0 * push
        return thigh, knee, ankle, toe

    th_l, kn_l, an_l, to_l = leg_angles(phase, run_env)
    th_r, kn_r, an_r, to_r = leg_angles(phase + math.pi, run_env)

    pb_hips = arm.pose.bones["J_Bip_C_Hips"]
    m_hips_inv = pb_hips.bone.matrix_local.to_3x3().inverted()
    bob_z = -0.026 * abs(math.sin(phase)) * run_env
    pb_hips.location = m_hips_inv @ Vector((0.0, y_pos, bob_z))

    lean_fwd = 8.0 * run_env + 3.5 * smoothstep(0.75, 1.02, t) * (1.0 - smoothstep(1.02, 1.28, t))
    rot_bone_world(arm, "J_Bip_C_Spine", (-1, 0, 0), lean_fwd * 0.55)
    rot_bone_world(arm, "J_Bip_C_Chest", (-1, 0, 0), lean_fwd * 0.45)
    rot_bone_world(arm, "J_Bip_C_Chest", (0, 0, 1), -7.0 * math.sin(phase) * run_env)
    rot_bone_world(arm, "J_Bip_C_Neck",  (1, 0, 0), lean_fwd * 0.45)
    rot_bone_world(arm, "J_Bip_C_Head",  (1, 0, 0), lean_fwd * 0.35)

    rot_bone_world(arm, "J_Bip_L_UpperLeg", ( 1, 0, 0), th_l)
    rot_bone_world(arm, "J_Bip_L_LowerLeg", (-1, 0, 0), kn_l)
    rot_bone_world(arm, "J_Bip_L_Foot",     ( 1, 0, 0), an_l)
    rot_bone_world(arm, "J_Bip_L_ToeBase",  ( 1, 0, 0), to_l)

    rot_bone_world(arm, "J_Bip_R_UpperLeg", ( 1, 0, 0), th_r)
    rot_bone_world(arm, "J_Bip_R_LowerLeg", (-1, 0, 0), kn_r)
    rot_bone_world(arm, "J_Bip_R_Foot",     ( 1, 0, 0), an_r)
    rot_bone_world(arm, "J_Bip_R_ToeBase",  ( 1, 0, 0), to_r)

    arm_sw = 25.0 * math.sin(phase) * run_env
    # Left arm: run swing -> smooth cute shoulder-height WAVE in frames 28..47 (t=1.17..2.00s)
    wave_env = smoothstep(1.16, 1.46, t)
    wave_osc = math.sin(2.0 * math.pi * 2.5 * max(0.0, t - 1.35)) * smoothstep(1.35, 1.52, t)

    rot_bone_world(arm, "J_Bip_L_Shoulder", (0,  1, 0), 14.0 * wave_env)
    rot_bone_world(arm, "J_Bip_L_UpperArm", (0,  1, 0), 72.0 * wave_env)
    rot_bone_world(arm, "J_Bip_L_UpperArm", (1,  0, 0), (-arm_sw) + 22.0 * wave_env)
    rot_bone_world(arm, "J_Bip_L_LowerArm", (1,  0, 0), 26.0 * run_env + 82.0 * wave_env)
    rot_bone_world(arm, "J_Bip_L_LowerArm", (0,  1, 0), 14.0 * wave_osc * wave_env)
    rot_bone_world(arm, "J_Bip_L_Hand",     (0,  1, 0), 16.0 * wave_osc * wave_env)

    # Right arm: run swing -> gentle HAND-TO-SKIRT GRAZE (t=1.22..1.92s) brushing right skirt pleats!
    graze_env = smoothstep(1.20, 1.48, t) * (1.0 - smoothstep(1.70, 1.96, t))
    rot_bone_world(arm, "J_Bip_R_UpperArm", (1,  0, 0), (arm_sw) + 14.0 * graze_env)
    rot_bone_world(arm, "J_Bip_R_UpperArm", (0,  1, 0), 16.0 * graze_env)
    rot_bone_world(arm, "J_Bip_R_LowerArm", (1,  0, 0), 26.0 * run_env + 24.0 * graze_env)
    rot_bone_world(arm, "J_Bip_R_LowerArm", (0,  1, 0), 14.0 * graze_env)

    # Subtle happy smile expression during wave!
    face_obj = bpy.data.objects.get("Suzu_V10_Face")
    if face_obj and face_obj.data.shape_keys:
        kbs = face_obj.data.shape_keys.key_blocks
        for name, target in [("Fcl_MTH_Up", 0.45), ("Fcl_MTH_Fun", 0.18), ("Fcl_EYE_Joy", 0.14), ("Fcl_BRW_Fun", 0.12)]:
            if name in kbs:
                kbs[name].value = target * wave_env

    # Exact analytical ground contact snap: ensure lowest shoe sole kisses Z = 0.0000m cleanly!
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    shoe_l = bpy.data.objects["Suzu_V10_Shoe_L"]
    shoe_r = bpy.data.objects["Suzu_V10_Shoe_R"]
    zl_min, zl_heel, zl_fore, _ = eval_shoe_ground_z(shoe_l, dg)
    zr_min, zr_heel, zr_fore, _ = eval_shoe_ground_z(shoe_r, dg)
    z_lowest = min(zl_min, zr_min)
    # Snap pelvis Z by -z_lowest so stance shoe ALWAYS sits flush at Z = 0.000m (zero hover, zero sink!)
    pb_hips.location += m_hips_inv @ Vector((0.0, 0.0, -z_lowest))
    bpy.context.view_layer.update()

    # Re-evaluate ground metrics after exact snap
    dg = bpy.context.evaluated_depsgraph_get()
    zl_min, zl_heel, zl_fore, _ = eval_shoe_ground_z(shoe_l, dg)
    zr_min, zr_heel, zr_fore, _ = eval_shoe_ground_z(shoe_r, dg)

    return {
        "frame": frame,
        "t": t,
        "y_pos": y_pos,
        "v_y": v_now,
        "a_y": a_now,
        "run_env": run_env,
        "th_l": th_l,
        "th_r": th_r,
        "graze_env": graze_env,
        "zl_min": zl_min, "zl_heel": zl_heel, "zl_fore": zl_fore,
        "zr_min": zr_min, "zr_heel": zr_heel, "zr_fore": zr_fore,
    }


class SpringDynamicsSolver:
    """
    Real multi-substep second-order angular spring-damper solver for our 16 Skirt + 13 Hair dynamics bones
    with analytical thigh-capsule collision, real hand-to-skirt local cloth contact, and back-hair torso clamp!
    """
    SKIRT_DIRS = {
        "F":  ( 0.000,  1.000),
        "FR": ( 0.707,  0.707),
        "R":  ( 1.000,  0.000),
        "BR": ( 0.707, -0.707),
        "B":  ( 0.000, -1.000),
        "BL": (-0.707, -0.707),
        "L":  (-1.000,  0.000),
        "FL": (-0.707,  0.707),
    }

    def __init__(self):
        # State: {bone_name: [theta_rad, omega_rad_s]} (radial flare/swing angle)
        self.state = {}
        for d in self.SKIRT_DIRS:
            for seg in (1, 2):
                self.state[f"Dyn_Skirt_{d}_{seg}"] = [0.0, 0.0]
        for col in ("L", "C", "R"):
            for seg in (1, 2, 3):
                self.state[f"Dyn_Hair_Back_{col}_{seg}"] = [0.0, 0.0]
        for seg in (1, 2, 3):
            self.state[f"Dyn_Hair_Pony_{seg}"] = [0.0, 0.0]
        for side in ("L", "R"):
            self.state[f"Dyn_Hair_Side_{side}_1"] = [0.0, 0.0]
        self.prev_v_y = 1.05

    def step_and_apply(self, arm, kin, dt_frame=1.0 / 24.0, substeps=8):
        dt = dt_frame / substeps
        v_y = kin["v_y"]
        a_y = kin["a_y"]
        th_l = kin["th_l"]
        th_r = kin["th_r"]

        # Read actual world positions of Pelvis & Right/Left Hands for real analytical hand-skirt contact!
        dg = bpy.context.evaluated_depsgraph_get()
        arm_e = arm.evaluated_get(dg)
        mw = arm_e.matrix_world
        pelvis_p = mw @ arm_e.pose.bones["J_Bip_C_Hips"].head
        r_hand_p = mw @ arm_e.pose.bones["J_Bip_R_Hand"].tail
        l_hand_p = mw @ arm_e.pose.bones["J_Bip_L_Hand"].tail

        # Compute exact local hand-to-skirt penetration for each radial skirt chain!
        hand_deflect = {}
        r_skirt_hem = 0.218
        for d, (dx, dy) in self.SKIRT_DIRS.items():
            # Expected skirt hem point in world space around pelvis
            hem_p = Vector((pelvis_p.x + dx * r_skirt_hem, pelvis_p.y + dy * r_skirt_hem, pelvis_p.z - 0.14))
            defl = 0.0
            for hp in (r_hand_p, l_hand_p):
                if abs(hp.z - hem_p.z) < 0.14:
                    # Distance of hand from pelvis centerline projected onto this chain's radial direction
                    rel = Vector((hp.x - pelvis_p.x, hp.y - pelvis_p.y, 0.0))
                    r_hand = rel.length
                    if r_hand > 1e-4:
                        align = (rel.x * dx + rel.y * dy) / r_hand
                        if align > 0.72 and r_hand < r_skirt_hem + 0.035:
                            # Smooth inward local push when hand brushes into skirt hem!
                            pen = (r_skirt_hem + 0.035 - r_hand) / 0.085
                            defl = min(defl, -0.34 * max(0.0, min(1.0, pen)) * ((align - 0.72) / 0.28))
            hand_deflect[d] = defl

        # Integrate 8 substeps!
        for _ in range(substeps):
            # 1. Skirt 8 radial chains (outer/inner skirt share these cleanly!)
            for d, (dx, dy) in self.SKIRT_DIRS.items():
                # Aerodynamic drag during forward run (+v_y pushes front skirt BACK/inward and back skirt OUT/back)
                # + Inertia during sudden stop (-a_y > 0 swings front skirt FORWARD/OUT and back skirt forward!)
                # Positive theta = radial OUTWARD flare along (dx, dy)!
                aero_eq = (-dy) * 0.22 * (v_y / 1.05) + (dy) * 0.20 * max(-1.2, min(1.8, -a_y / 2.2))

                # Analytical thigh clearance: front chains clear forward-swinging thighs, back chains clear trailing thighs!
                thigh_clear = 0.0
                if dy > 0.2:
                    if dx <= 0.1:
                        thigh_clear = max(thigh_clear, math.radians(max(0.0, th_l - 8.0) * 0.85))
                    if dx >= -0.1:
                        thigh_clear = max(thigh_clear, math.radians(max(0.0, th_r - 8.0) * 0.85))
                if dy < -0.2:
                    if dx <= 0.1:
                        thigh_clear = max(thigh_clear, math.radians(max(0.0, -th_l - 6.0) * 0.75))
                    if dx >= -0.1:
                        thigh_clear = max(thigh_clear, math.radians(max(0.0, -th_r - 6.0) * 0.75))

                # Real local hand-to-skirt indentation!
                local_hand = hand_deflect[d]

                for seg in (1, 2):
                    bn = f"Dyn_Skirt_{d}_{seg}"
                    th, om = self.state[bn]
                    k = 68.0 if seg == 1 else 46.0
                    c = 8.2 if seg == 1 else 6.4
                    target = aero_eq * (0.75 if seg == 1 else 1.15) + local_hand * (0.65 if seg == 1 else 1.25)
                    # Enforce thigh clearance minimum floor!
                    if seg == 1:
                        target = max(target, thigh_clear)
                    else:
                        target = max(target, thigh_clear * 0.35)
                    acc = -k * (th - target) - c * om
                    om += acc * dt
                    th += om * dt
                    # Safety clamp: never collapse into legs, never explode!
                    lo_lim = -0.32 if local_hand < -0.02 else -0.06
                    th = max(lo_lim, min(0.72, th))
                    self.state[bn] = [th, om]

            # 2. Hair 13 bones (Back waterfall L/C/R + High Side Ponytail + Front Side Locks)
            # Restrained cumulative gains -> silky natural S-curve cascade (ZERO stiff shelf flip!)
            hair_drive = 0.20 * (v_y / 0.90) + 0.08 * (a_y / 2.2)

            for col_idx, col in enumerate(("L", "C", "R")):
                phase_off = 0.025 * (col_idx - 1) * math.sin(kin["t"] * 9.0) * kin["run_env"]
                for seg in (1, 2, 3):
                    bn = f"Dyn_Hair_Back_{col}_{seg}"
                    th, om = self.state[bn]
                    k = [58.0, 42.0, 32.0][seg - 1]
                    c = [7.4,  6.2,  5.2][seg - 1]
                    gain = [0.42, 0.48, 0.54][seg - 1]
                    target = (hair_drive + phase_off) * gain
                    acc = -k * (th - target) - c * om
                    om += acc * dt
                    th += om * dt
                    # STRICT anti-clipping & graceful curve clamp
                    th = max(-0.02, min(0.24, th))
                    self.state[bn] = [th, om]

            # High side ponytail (silky lively bounce with smooth curve!)
            for seg in (1, 2, 3):
                bn = f"Dyn_Hair_Pony_{seg}"
                th, om = self.state[bn]
                k = [48.0, 34.0, 26.0][seg - 1]
                c = [6.2,  5.0,  4.2][seg - 1]
                gain = [0.55, 0.65, 0.72][seg - 1]
                target = (hair_drive + 0.045 * math.sin(kin["t"] * 10.5) * kin["run_env"]) * gain
                acc = -k * (th - target) - c * om
                om += acc * dt
                th += om * dt
                th = max(-0.08, min(0.32, th))
                self.state[bn] = [th, om]

            # Front side locks
            for side in ("L", "R"):
                bn = f"Dyn_Hair_Side_{side}_1"
                th, om = self.state[bn]
                target = hair_drive * 0.35
                acc = -62.0 * (th - target) - 8.0 * om
                om += acc * dt
                th += om * dt
                th = max(-0.04, min(0.20, th))
                self.state[bn] = [th, om]

        # Apply solved physical angles cleanly to the armature bones!
        for d, (dx, dy) in self.SKIRT_DIRS.items():
            # Outward flare axis perpendicular to radial (dx, dy, 0) and downward (0, 0, -1):
            # (0, 0, -1) x (dx, dy, 0) = (dy, -dx, 0) -> positive rotation around (dy, -dx, 0) flares hanging bone OUTWARD along (dx, dy)!
            # Check F (0, +1): axis = (+1, 0, 0) -> (+1,0,0) x (0,0,-1) = (0,+1,0) = +Y outward! EXACT!
            ax = Vector((dy, -dx, 0.0)).normalized()
            for seg in (1, 2):
                bn = f"Dyn_Skirt_{d}_{seg}"
                deg = math.degrees(self.state[bn][0])
                rot_bone_world(arm, bn, ax, deg)

        for col in ("L", "C", "R"):
            for seg in (1, 2, 3):
                bn = f"Dyn_Hair_Back_{col}_{seg}"
                # Positive theta trails hair BACKWARD (-Y): (-1, 0, 0) x (0, 0, -1) = (0, -1, 0) = -Y! EXACT!
                rot_bone_world(arm, bn, (-1, 0, 0), math.degrees(self.state[bn][0]))

        for seg in (1, 2, 3):
            bn = f"Dyn_Hair_Pony_{seg}"
            # Ponytail trails backward (-Y) and gently flares outward (-X)!
            rot_bone_world(arm, bn, (-0.95, 0.30, 0.0), math.degrees(self.state[bn][0]))

        for side in ("L", "R"):
            bn = f"Dyn_Hair_Side_{side}_1"
            rot_bone_world(arm, bn, (-1, 0, 0), math.degrees(self.state[bn][0]))

        bpy.context.view_layer.update()
        return {
            "skirt_R_2_deg": round(math.degrees(self.state["Dyn_Skirt_R_2"][0]), 2),
            "skirt_F_1_deg": round(math.degrees(self.state["Dyn_Skirt_F_1"][0]), 2),
            "hair_back_C_3_deg": round(math.degrees(self.state["Dyn_Hair_Back_C_3"][0]), 2),
            "hair_pony_3_deg": round(math.degrees(self.state["Dyn_Hair_Pony_3"][0]), 2),
        }


def compute_image_centroid_x(img_path):
    """Compute foreground silhouette horizontal centroid (pixels) to verify zero settled jitter!"""
    im = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.float32)
    # Background is dark slate (~40,45,55) -> foreground diff from top-left border
    bg = im[:12, :12].mean(axis=(0, 1))
    diff = np.linalg.norm(im - bg, axis=2)
    mask = diff > 22.0
    if not np.any(mask):
        return 0.0
    xs = np.where(mask)[1]
    return float(xs.mean())


def main():
    t0 = time.time()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) < 2:
        print("Usage: blender -b --python run_motion_and_physics.py -- <clothed.blend> <out_dir> [part1|part2|all]")
        sys.exit(1)

    clothed_blend = os.path.abspath(argv[0])
    out_dir = os.path.abspath(argv[1])
    stage = argv[2] if len(argv) >= 3 else "all"
    os.makedirs(out_dir, exist_ok=True)
    for sub in ("frames_off", "frames_on", "frames_split", "frames_shoe", "frames_hand", "frames_360"):
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=clothed_blend)
    arm = bpy.data.objects["Suzu_V10_Armature"]
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start = 0
    scene.frame_end = 47

    # Normalize Suzu_V10_Hair to glTF-2.0-portable silky silver-lavender PBR so Blender EEVEE & Three.js WebGL2 match 1:1!
    hair_obj = bpy.data.objects.get("Suzu_V10_Hair")
    if hair_obj:
        for slot in hair_obj.material_slots:
            m = slot.material
            if not m:
                continue
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            out_n = nt.nodes.new("ShaderNodeOutputMaterial")
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            if any(k in m.name.lower() for k in ("tip", "deep", "shadow", "dark")):
                bsdf.inputs["Base Color"].default_value = (0.48, 0.54, 0.78, 1.0)
            else:
                bsdf.inputs["Base Color"].default_value = (0.58, 0.63, 0.82, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.42
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.38
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 0.0
            nt.links.new(bsdf.outputs["BSDF"], out_n.inputs["Surface"])

    # Normalize glossy dark-navy patent-leather shoe material for 1:1 WebGL2 parity (keeping gold brass buckles untouched!)
    for sname in ("Suzu_V10_Shoe_L", "Suzu_V10_Shoe_R"):
        so = bpy.data.objects.get(sname)
        if not so:
            continue
        for slot in so.material_slots:
            m = slot.material
            if not m:
                continue
            ml = m.name.lower()
            if any(k in ml for k in ("brass", "gold", "buckle", "metal", "stitch")):
                continue
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            out_n = nt.nodes.new("ShaderNodeOutputMaterial")
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            if "sole" in ml or "heel" in ml or "welt" in ml:
                bsdf.inputs["Base Color"].default_value = (0.012, 0.018, 0.045, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.34
            else:
                bsdf.inputs["Base Color"].default_value = (0.015, 0.028, 0.082, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.14
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.65
            nt.links.new(bsdf.outputs["BSDF"], out_n.inputs["Surface"])

    build_grid_floor()
    cam = setup_motion_studio(res_x=440, res_y=580, samples=8)

    LOCKED_CAM_LOC = (3.45, -0.20, 0.94)
    LOCKED_CAM_TGT = (0.00, -0.20, 0.80)
    LOCKED_LENS = 48.0
    N_FRAMES = 48
    shoe_frames = [4, 10, 16, 22, 30, 42]
    hand_frames = [28, 32, 36, 40, 44, 47]
    meta_path = os.path.join(out_dir, "_m4_kin_phys_cache.json")

    if stage in ("part1", "all"):
        final_blend = os.path.join(out_dir, "Suzu_V10_Final.blend")
        final_glb = os.path.join(out_dir, "Suzu_V10_Final.glb")
        if not (os.path.exists(final_glb) and os.path.exists(meta_path)):
            print(f"[M4 PART1] Purging legacy actions & baking 48-frame Physics-ON Action ...", flush=True)
            for old_act in list(bpy.data.actions):
                bpy.data.actions.remove(old_act)

            if not arm.animation_data:
                arm.animation_data_create()
            action = bpy.data.actions.new(name="Suzu_V10_RunStop_Wave")
            arm.animation_data.action = action

            solver = SpringDynamicsSolver()
            kin_log = []
            phys_log = []

            for f in range(N_FRAMES):
                scene.frame_set(f)
                kin = apply_base_kinematics(arm, f, fps=24.0)
                pinfo = solver.step_and_apply(arm, kin, dt_frame=1.0 / 24.0, substeps=8)
                kin_log.append(kin)
                phys_log.append(pinfo)
                for pb in arm.pose.bones:
                    pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
                    if pb.name == "J_Bip_C_Hips":
                        pb.keyframe_insert(data_path="location", frame=f)

            with open(meta_path, "w", encoding="utf-8") as mf:
                json.dump({"kin_log": kin_log, "phys_log": phys_log}, mf)

            studio_objs = [o for o in bpy.data.objects if o.name in ("Suzu_Ground_Grid", "Key", "Fill", "Rim", "MotionCam")]
            for o in studio_objs:
                o.hide_viewport = True
                o.hide_render = True

            scene.frame_set(0)
            bpy.ops.export_scene.gltf(
                filepath=final_glb,
                export_format="GLB",
                export_apply=False,
                use_visible=True,
                export_animations=True,
                export_frame_range=True,
                export_force_sampling=True,
            )
            print(f"[EXPORTED] {final_glb} ({os.path.getsize(final_glb)/(1024*1024):.2f} MB)", flush=True)

            for o in studio_objs:
                o.hide_viewport = False
                o.hide_render = False
            bpy.ops.wm.save_as_mainfile(filepath=final_blend)
            print(f"[SAVED] {final_blend} ({os.path.getsize(final_blend)/(1024*1024):.2f} MB)", flush=True)
        else:
            print(f"[M4 PART1] Resuming renders (already baked & exported {final_glb})", flush=True)

        print(f"[M4 PART1] Rendering missing Physics-ON & zoomed Shoe/Hand audit frames ...", flush=True)
        if arm.animation_data:
            arm.animation_data.action = None
        solver_on = SpringDynamicsSolver()
        for f in range(N_FRAMES):
            kin = apply_base_kinematics(arm, f, fps=24.0)
            solver_on.step_and_apply(arm, kin, dt_frame=1.0 / 24.0, substeps=8)

            fp_on = os.path.join(out_dir, "frames_on", f"f_{f:03d}.png")
            if not os.path.exists(fp_on):
                scene.render.resolution_x = 440
                scene.render.resolution_y = 580
                scene.eevee.taa_render_samples = 8
                aim(cam, LOCKED_CAM_LOC, LOCKED_CAM_TGT, lens=LOCKED_LENS)
                scene.render.filepath = fp_on
                bpy.ops.render.render(write_still=True)

            if f in shoe_frames:
                fp_sh = os.path.join(out_dir, "frames_shoe", f"shoe_f{f:02d}.png")
                if not os.path.exists(fp_sh):
                    yp = kin["y_pos"]
                    scene.render.resolution_x = 520
                    scene.render.resolution_y = 520
                    scene.eevee.taa_render_samples = 12
                    aim(cam, (1.18, yp, 0.14), (0.02, yp, 0.10), lens=72.0)
                    scene.render.filepath = fp_sh
                    bpy.ops.render.render(write_still=True)
            if f in hand_frames:
                fp_hn = os.path.join(out_dir, "frames_hand", f"hand_f{f:02d}.png")
                if not os.path.exists(fp_hn):
                    yp = kin["y_pos"]
                    scene.render.resolution_x = 520
                    scene.render.resolution_y = 520
                    scene.eevee.taa_render_samples = 12
                    aim(cam, (0.85, yp + 0.72, 0.86), (0.14, yp + 0.02, 0.80), lens=85.0)
                    scene.render.filepath = fp_hn
                    bpy.ops.render.render(write_still=True)

        print(f"[M4 PART1 DONE] Elapsed: {time.time() - t0:.1f}s", flush=True)

    if stage in ("part2", "all"):
        print(f"[M4 PART2] Rendering 48-frame Physics-OFF locked-world-camera sequence ...", flush=True)
        if arm.animation_data:
            arm.animation_data.action = None
        scene.render.resolution_x = 440
        scene.render.resolution_y = 580
        scene.eevee.taa_render_samples = 8
        aim(cam, LOCKED_CAM_LOC, LOCKED_CAM_TGT, lens=LOCKED_LENS)

        for f in range(N_FRAMES):
            fp_off = os.path.join(out_dir, "frames_off", f"f_{f:03d}.png")
            if os.path.exists(fp_off):
                continue
            apply_base_kinematics(arm, f, fps=24.0)
            bpy.context.view_layer.update()
            scene.render.filepath = fp_off
            bpy.ops.render.render(write_still=True)
        print(f"[M4 PART2 DONE] Elapsed: {time.time() - t0:.1f}s", flush=True)

    if stage in ("part3", "all"):
        print(f"[M4 PART3] Rendering 36-frame Full-Body Clothed 360° Turntable ...", flush=True)
        if arm.animation_data:
            arm.animation_data.action = None
        clear_pose(arm)
        face_obj = bpy.data.objects.get("Suzu_V10_Face")
        if face_obj and face_obj.data.shape_keys:
            for kb in face_obj.data.shape_keys.key_blocks:
                kb.value = 0.0
        bpy.context.view_layer.update()
        scene.render.resolution_x = 540
        scene.render.resolution_y = 720
        scene.eevee.taa_render_samples = 10
        N_TURN = 36
        for k in range(N_TURN):
            fp_t = os.path.join(out_dir, "frames_360", f"t_{k:03d}.png")
            if os.path.exists(fp_t):
                continue
            ang = 2.0 * math.pi * (k / N_TURN)
            r_cam = 4.25
            aim(cam, (r_cam * math.sin(ang), r_cam * math.cos(ang), 0.83), (0.0, 0.0, 0.81), lens=85.0)
            scene.render.filepath = fp_t
            bpy.ops.render.render(write_still=True)
        print(f"[M4 PART3 DONE] Elapsed: {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
