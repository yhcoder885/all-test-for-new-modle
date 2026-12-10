#!/usr/bin/env python3
"""
Milestone 2 (V2) — Suzu V10 Stage A-2 Full-Body Assembly, Clean 53-Bone VRM Humanoid Rig,
Grafted V3.1 All-Quad L/R Hands, Seamless Face (58 expression shape keys), Skin D Lookdev,
and glTF 2.0 LBS + Corrective Pose Shape Keys for Deep-Angle Joint Contours.

V2 Fixes after ruthless M2 V1 blind audit:
1. Eliminated shoulder/chest shark-fin spikes completely by replacing hard X-cutoff with
   continuous smoothstep anatomical arm-axis weighting + 8-pass topological smoothing.
2. Fixed right-hand-rule test pose signs (Knee 65°/118° true backward flexion, Hip forward lift,
   Hips local-space squat drop) so we audit TRUE 118° deep knee bend & 112° deep squat!
3. Eliminated double-ear silhouette by recessing R59.1 D's redundant ears smoothly inside cranium
   while keeping Face's crisp anime ears flush on the head.
4. Calibrated warm anime porcelain Skin D lighting & shading (matching Ref 11).
"""
import math
import os
import sys
import time
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix

REPO = "/home/antigravity/yiggeror/all-test-for-new-modle"
SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/41f5394e-f04f-47ce-a482-467c4aff7996/scratch"
R59_BLEND = os.path.join(SCRATCH, "r591_work", "blends", "Suzu_R59_A1_ClosedBody.blend")
HANDS_BLEND = os.path.join(REPO, "previews", "v10_hands", "Suzu_V10_Hands_LR.blend")
V9_BLEND = os.path.join(REPO, "assets", "suzu_v9_gate1.blend")


def append_objects_from(blend_path, obj_names):
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in obj_names]
    out = {}
    for o in data_to.objects:
        if o is not None:
            bpy.context.collection.objects.link(o)
            out[o.name] = o
    return out


def smoothstep(e0, e1, x):
    denom = e1 - e0
    if abs(denom) < 1e-9:
        return np.zeros_like(x, dtype=np.float64) if isinstance(x, np.ndarray) else 0.0
    t = np.clip((x - e0) / denom, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def seg_dist_vec(P, a, b):
    pa = P - a
    ba = b - a
    baba = float(np.dot(ba, ba))
    h = np.clip((pa @ ba) / max(baba, 1e-12), 0.0, 1.0)
    return np.linalg.norm(pa - np.outer(h, ba), axis=1), h


def make_skin_d_material(name="Suzu_V10_Skin_D"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    # Warm soft anime porcelain Skin D (matches Ref 11 hand/neck lookdev!)
    bsdf.inputs["Base Color"].default_value = (0.975, 0.805, 0.720, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.46
    bsdf.inputs["Specular IOR Level"].default_value = 0.24
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.20
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.22)
        bsdf.inputs["Subsurface Scale"].default_value = 0.009
    return mat


def build_v10_body_and_hands():
    objs_r59 = append_objects_from(R59_BLEND, ["Suzu | R55 A-1 anatomy cage R57Integrated05HandMotion"])
    body = list(objs_r59.values())[0]
    body.name = "Suzu_V10_Body"
    body.modifiers.clear()
    body.parent = None
    if body.data.shape_keys:
        bpy.context.view_layer.objects.active = body
        body.select_set(True)
        bpy.ops.object.shape_key_remove(all=True)
    body.vertex_groups.clear()

    # Rotate 180 deg around Z -> standard VRM/glTF (+Y front, -X Left, +X Right)
    body.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
    body.data.update()

    # Subdivide Level 1 (~16k clean quads) for smooth joint loops
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    sub = body.modifiers.new("Subsurf_A2", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    bpy.ops.object.modifier_apply(modifier=sub.name)

    el_l, wr_l = Vector((-0.1868, -0.0380, 1.0445)), Vector((-0.2685, -0.0196, 0.8476))
    fa_l = (wr_l - el_l).normalized()
    el_r, wr_r = Vector((+0.1868, -0.0380, 1.0445)), Vector((+0.2685, -0.0196, 0.8476))
    fa_r = (wr_r - el_r).normalized()

    # Trim old R59.1 D low-poly hands just past wrist crease
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.verts.ensure_lookup_table()
    to_del = []
    for v in bm.verts:
        if v.co.x < -0.20 and (v.co - wr_l).dot(fa_l) > 0.002:
            to_del.append(v)
        elif v.co.x > 0.20 and (v.co - wr_r).dot(fa_r) > 0.002:
            to_del.append(v)
    bmesh.ops.delete(bm, geom=to_del, context="VERTS")
    bm.to_mesh(body.data)
    bm.free()
    for p in body.data.polygons:
        p.use_smooth = True
    body.data.update()

    # Load V3.1 Hands + Armatures
    hand_objs = append_objects_from(HANDS_BLEND, ["Suzu_Hand_L", "Suzu_Hand_R", "Armature_Hand_L", "Armature_Hand_R"])
    hand_l, hand_r = hand_objs["Suzu_Hand_L"], hand_objs["Suzu_Hand_R"]
    harm_l, harm_r = hand_objs["Armature_Hand_L"], hand_objs["Armature_Hand_R"]

    def compute_hand_transform(side):
        if side == "L":
            wr, z_axis = wr_l, fa_l.normalized()
            x_hint = Vector((0.20, 0.97, 0.0)).normalized()
            y_axis = z_axis.cross(x_hint).normalized()
            x_axis = y_axis.cross(z_axis).normalized()
        else:
            wr, z_axis = wr_r, fa_r.normalized()
            x_hint = Vector((-0.20, -0.97, 0.0)).normalized()
            y_axis = z_axis.cross(x_hint).normalized()
            x_axis = y_axis.cross(z_axis).normalized()
        rot3 = Matrix((x_axis, y_axis, z_axis)).transposed()
        assert rot3.determinant() > 0.99
        mat = rot3.to_4x4() @ Matrix.Scale(0.88, 4)
        mat.translation = wr + z_axis * 0.004
        return mat

    mat_hl, mat_hr = compute_hand_transform("L"), compute_hand_transform("R")

    hand_bone_world = {}
    for side, hobj, harm, hmat in [("L", hand_l, harm_l, mat_hl), ("R", hand_r, harm_r, mat_hr)]:
        hobj.modifiers.clear()
        hobj.parent = None
        hobj.data.transform(hmat)
        inv_m = hmat.inverted()
        bm = bmesh.new()
        bm.from_mesh(hobj.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (inv_m @ v.co).z < -0.022], context="VERTS")
        bm.verts.ensure_lookup_table()
        for v in bm.verts:
            if v.is_boundary:
                ok, loc, _, _ = body.closest_point_on_mesh(v.co)
                if ok:
                    v.co = loc
        for v in bm.verts:
            lz = (inv_m @ v.co).z
            if -0.022 <= lz < -0.004 and not v.is_boundary:
                alpha = float(smoothstep(-0.004, -0.022, lz))
                ok, loc, _, _ = body.closest_point_on_mesh(v.co)
                if ok:
                    v.co = v.co.lerp(loc, alpha * 0.85)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(hobj.data)
        bm.free()
        for p in hobj.data.polygons:
            p.use_smooth = True
        hobj.data.update()

        for b in harm.data.bones:
            if any(k in b.name for k in ["Thumb", "Index", "Middle", "Ring", "Little"]):
                hand_bone_world[b.name] = (hmat @ b.head_local, hmat @ b.tail_local, b.parent.name if b.parent else f"J_Bip_{side}_Hand")
        bpy.data.objects.remove(harm, do_unlink=True)

    # Load Face (58 expression shape keys) & seat flush onto R59.1 D head with ZERO double-ear rim!
    v9_objs = append_objects_from(V9_BLEND, ["Face"])
    face = v9_objs["Face"]
    face.name = "Suzu_V10_Face"
    face.modifiers.clear()
    face.parent = None
    face.vertex_groups.clear()

    # Align Face cleanly over R59.1 D head (+0.015 Y, -0.012 Z)
    face.location = Vector((0.0, 0.015, -0.012))
    bpy.context.view_layer.objects.active = face
    face.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    # Smoothly recess R59.1 D's front facial mask AND redundant protruding ears cleanly inside Face/cranium!
    for v in body.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # 1. Recess front facial mask behind Face mesh
        if z > 1.355 and y > 0.008:
            a = float(smoothstep(1.355, 1.385, z) * smoothstep(0.008, 0.050, y))
            v.co.y -= 0.018 * a
        # 2. Tuck R59.1 D's redundant ears inward along X so only Face's clean anime ears show!
        if 1.395 <= z <= 1.495 and abs(x) > 0.086 and -0.055 <= y <= 0.035:
            ae = float(smoothstep(0.086, 0.096, abs(x)) * smoothstep(1.395, 1.415, z) * (1.0 - smoothstep(1.475, 1.495, z)))
            v.co.x -= math.copysign(0.022 * ae, x)
    body.data.update()

    mat_skin = make_skin_d_material("Suzu_V10_Skin_D")
    body.data.materials.clear()
    body.data.materials.append(mat_skin)
    hand_l.data.materials.clear()
    hand_l.data.materials.append(mat_skin)
    hand_r.data.materials.clear()
    hand_r.data.materials.append(mat_skin)

    # Harmonize Face skin slot roughness & sheen to match Skin D cleanly
    for m in face.data.materials:
        if m and "Face_00_SKIN" in m.name and m.use_nodes:
            for node in m.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    node.inputs["Roughness"].default_value = 0.46
                    if "Specular IOR Level" in node.inputs:
                        node.inputs["Specular IOR Level"].default_value = 0.24

    return body, hand_l, hand_r, face, hand_bone_world


def build_clean_humanoid_rig(body, hand_l, hand_r, face, hand_bone_world):
    arm_data = bpy.data.armatures.new("Suzu_V10_Armature")
    arm_obj = bpy.data.objects.new("Suzu_V10_Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, align_z=None):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if align_z is not None:
            b.align_roll(Vector(align_z))
        if parent is not None:
            b.parent = parent
        return b

    b_root   = add_bone("Root",              (0.0, 0.0, 0.0),      (0.0, 0.0, 0.12), align_z=(0, 1, 0))
    b_hips   = add_bone("J_Bip_C_Hips",      (0.0, -0.022, 0.855), (0.0, -0.022, 0.945), b_root,   (0, 1, 0))
    b_spine  = add_bone("J_Bip_C_Spine",     (0.0, -0.022, 0.945), (0.0, -0.020, 1.060), b_hips,   (0, 1, 0))
    b_chest  = add_bone("J_Bip_C_Chest",     (0.0, -0.020, 1.060), (0.0, -0.024, 1.170), b_spine,  (0, 1, 0))
    b_uchest = add_bone("J_Bip_C_UpperChest",(0.0, -0.024, 1.170), (0.0, -0.022, 1.295), b_chest,  (0, 1, 0))
    b_neck   = add_bone("J_Bip_C_Neck",      (0.0, -0.022, 1.295), (0.0, -0.018, 1.372), b_uchest, (0, 1, 0))
    b_head   = add_bone("J_Bip_C_Head",      (0.0, -0.018, 1.372), (0.0, -0.015, 1.565), b_neck,   (0, 1, 0))

    hand_bones = {}
    for side, sx in [("L", -1.0), ("R", 1.0)]:
        b_sh = add_bone(f"J_Bip_{side}_Shoulder", (sx*0.026, -0.024, 1.268), (sx*0.125, -0.039, 1.234), b_uchest, (0, 1, 0))
        b_ua = add_bone(f"J_Bip_{side}_UpperArm", (sx*0.125, -0.039, 1.234), (sx*0.187, -0.038, 1.045), b_sh,     (0, 1, 0))
        b_la = add_bone(f"J_Bip_{side}_LowerArm", (sx*0.187, -0.038, 1.045), (sx*0.269, -0.020, 0.848), b_ua,     (0, 1, 0))
        fa_dir = (Vector((sx*0.269, -0.020, 0.848)) - Vector((sx*0.187, -0.038, 1.045))).normalized()
        b_ha = add_bone(f"J_Bip_{side}_Hand",     (sx*0.269, -0.020, 0.848), Vector((sx*0.269, -0.020, 0.848)) + fa_dir*0.072, b_la, (0, 1, 0))
        hand_bones[f"J_Bip_{side}_Hand"] = b_ha

        b_ul = add_bone(f"J_Bip_{side}_UpperLeg", (sx*0.076, -0.020, 0.835), (sx*0.078, -0.015, 0.440), b_hips, (0, 1, 0))
        b_ll = add_bone(f"J_Bip_{side}_LowerLeg", (sx*0.078, -0.015, 0.440), (sx*0.074, -0.018, 0.068), b_ul,   (0, 1, 0))
        b_ft = add_bone(f"J_Bip_{side}_Foot",     (sx*0.074, -0.018, 0.068), (sx*0.077, +0.074, 0.015), b_ll,   (0, 0, 1))
        b_tb = add_bone(f"J_Bip_{side}_ToeBase",  (sx*0.077, +0.074, 0.015), (sx*0.077, +0.135, 0.012), b_ft,   (0, 0, 1))

    created_fb = dict(hand_bones)
    for bname in sorted(hand_bone_world.keys()):
        head, tail, pname = hand_bone_world[bname]
        b = add_bone(bname, head, tail, parent=created_fb.get(pname))
        created_fb[bname] = b

    total_bones = len(eb)
    bpy.ops.object.mode_set(mode="OBJECT")
    print(f"[RIG] Clean VRM humanoid armature: {total_bones} bones")

    face.parent = arm_obj
    fmod = face.modifiers.new("Armature", "ARMATURE")
    fmod.object = arm_obj
    fmod.use_deform_preserve_volume = False
    face.vertex_groups.new(name="J_Bip_C_Head").add(list(range(len(face.data.vertices))), 1.0, "REPLACE")

    for hobj in [hand_l, hand_r]:
        hobj.parent = arm_obj
        hmod = hobj.modifiers.new("Armature", "ARMATURE")
        hmod.object = arm_obj
        hmod.use_deform_preserve_volume = False

    weight_body_continuous_lbs(body, arm_obj)
    return arm_obj


def weight_body_continuous_lbs(body, arm_obj):
    """
    Continuous, zero-spike, anatomically isolated LBS weighting:
    - Arm membership is computed by a CONTINUOUS smoothstep mask along the shoulder-to-elbow
      and elbow-to-wrist cylinders (NEVER a hard X-cutoff that causes chest/shoulder spikes!).
    - Torso/Spine/Neck/Head use smooth Z-height bands.
    - Legs are strictly L/R isolated below crotch with smooth knee/ankle/toe-break transitions.
    - 8-pass topological Laplacian weight smoothing guarantees silky transitions across every joint!
    """
    body.parent = arm_obj
    bmod = body.modifiers.new("Armature", "ARMATURE")
    bmod.object = arm_obj
    bmod.use_deform_preserve_volume = False

    core_names = [
        "J_Bip_C_Hips", "J_Bip_C_Spine", "J_Bip_C_Chest", "J_Bip_C_UpperChest",
        "J_Bip_C_Neck", "J_Bip_C_Head",
        "J_Bip_L_Shoulder", "J_Bip_L_UpperArm", "J_Bip_L_LowerArm", "J_Bip_L_Hand",
        "J_Bip_R_Shoulder", "J_Bip_R_UpperArm", "J_Bip_R_LowerArm", "J_Bip_R_Hand",
        "J_Bip_L_UpperLeg", "J_Bip_L_LowerLeg", "J_Bip_L_Foot", "J_Bip_L_ToeBase",
        "J_Bip_R_UpperLeg", "J_Bip_R_LowerLeg", "J_Bip_R_Foot", "J_Bip_R_ToeBase",
    ]
    b_idx = {n: i for i, n in enumerate(core_names)}
    segs = {n: (np.array(arm_obj.data.bones[n].head_local[:]), np.array(arm_obj.data.bones[n].tail_local[:])) for n in core_names}

    me = body.data
    n_verts = len(me.vertices)
    P = np.array([v.co[:] for v in me.vertices], dtype=np.float64)
    W = np.zeros((n_verts, len(core_names)), dtype=np.float64)

    # Precompute arm projection coordinates for BOTH arms
    arm_data = {}
    for side, sx in [("L", -1.0), ("R", 1.0)]:
        sh_a, sh_b = segs[f"J_Bip_{side}_Shoulder"]
        ua_a, ua_b = segs[f"J_Bip_{side}_UpperArm"]
        la_a, la_b = segs[f"J_Bip_{side}_LowerArm"]
        ha_a, ha_b = segs[f"J_Bip_{side}_Hand"]
        ua_dir = (ua_b - ua_a) / np.linalg.norm(ua_b - ua_a)
        ua_len = float(np.linalg.norm(ua_b - ua_a))
        la_dir = (la_b - la_a) / np.linalg.norm(la_b - la_a)
        la_len = float(np.linalg.norm(la_b - la_a))
        d_ua, h_ua = seg_dist_vec(P, ua_a, ua_b)
        d_la, h_la = seg_dist_vec(P, la_a, la_b)
        d_ha, _    = seg_dist_vec(P, ha_a, ha_b)
        # Signed distance along arm axis past shoulder joint center
        s_ua = (P - ua_a) @ ua_dir
        s_la = (P - la_a) @ la_dir
        # Radial distance to whole arm chain
        d_arm = np.minimum(np.minimum(d_ua, d_la), d_ha)
        arm_data[side] = (sx, ua_a, ua_b, la_a, la_b, ua_len, la_len, s_ua, s_la, d_arm)

    for i in range(n_verts):
        x, y, z = P[i]

        # 1. Compute continuous arm membership alpha (0 on chest/ribs -> 1 on arm!)
        arm_side = "L" if x < 0.0 else "R"
        sx, ua_a, ua_b, la_a, la_b, ua_len, la_len, s_ua, s_la, d_arm = arm_data[arm_side]
        ax_val = x * sx  # positive outward along this arm's side

        # Only vertices near the arm tube (d_arm < 0.072) AND outside the torso core (ax_val > 0.088)
        # ramp smoothly from 0 -> 1 across the deltoid/axilla transition!
        # Below armpit (z < 1.15), torso ribcage sits inside ax_val < 0.125; arm hangs outside ax_val > 0.145
        torso_clear_x = 0.090 + 0.058 * float(smoothstep(1.21, 1.00, z)) + 0.032 * float(smoothstep(1.00, 0.85, z))
        m_arm_rad = 1.0 - float(smoothstep(0.058, 0.095, d_arm[i]))
        m_arm_x   = float(smoothstep(torso_clear_x - 0.030, torso_clear_x + 0.025, ax_val))
        m_arm_z   = float(smoothstep(0.70, 0.78, z)) * (1.0 - float(smoothstep(1.31, 1.36, z)))
        # Ensure forearm/wrist vertices (d_arm < 0.058 and z < 1.15 and ax_val > 0.165) are 100% arm!
        if d_arm[i] < 0.058 and ax_val > 0.165 and 0.72 < z < 1.15:
            arm_alpha = 1.0
        else:
            arm_alpha = m_arm_rad * m_arm_x * m_arm_z

        # Distribute arm_alpha smoothly along Shoulder -> UpperArm -> LowerArm -> Hand!
        if arm_alpha > 1e-4:
            # Top deltoid (s_ua in [-0.085, 0]) smoothly shares Shoulder + UpperArm -> zero shear step at 130 deg!
            t_ua = float(smoothstep(-0.085, +0.055, s_ua[i]))
            # LowerArm ramps from 0->1 across elbow (s_la in [-0.045, +0.045])
            t_la = float(smoothstep(-0.045, +0.045, s_la[i]))
            # Hand ramps from 0->1 across wrist (s_la in [la_len-0.025, la_len+0.015])
            t_ha = float(smoothstep(la_len - 0.025, la_len + 0.015, s_la[i]))

            w_sh = (1.0 - t_ua)
            w_ua = t_ua * (1.0 - t_la)
            w_la = t_ua * t_la * (1.0 - t_ha)
            w_ha = t_ua * t_la * t_ha

            W[i, b_idx[f"J_Bip_{arm_side}_Shoulder"]] += arm_alpha * w_sh
            W[i, b_idx[f"J_Bip_{arm_side}_UpperArm"]] += arm_alpha * w_ua
            W[i, b_idx[f"J_Bip_{arm_side}_LowerArm"]] += arm_alpha * w_la
            W[i, b_idx[f"J_Bip_{arm_side}_Hand"]]     += arm_alpha * w_ha

        # 2. Remaining weight (1 - arm_alpha) goes cleanly to Legs or Torso/Neck/Head!
        body_alpha = max(0.0, 1.0 - arm_alpha)
        if body_alpha > 1e-4:
            if z < 0.875:
                side = "L" if x < 0.0 else "R"
                if z < 0.060 and y > 0.040:
                    t_toe = float(smoothstep(0.056, 0.086, y))
                    W[i, b_idx[f"J_Bip_{side}_Foot"]]    += body_alpha * (1.0 - t_toe)
                    W[i, b_idx[f"J_Bip_{side}_ToeBase"]] += body_alpha * t_toe
                elif z < 0.12:
                    t_ft = float(smoothstep(0.098, 0.046, z))
                    W[i, b_idx[f"J_Bip_{side}_LowerLeg"]] += body_alpha * (1.0 - t_ft)
                    W[i, b_idx[f"J_Bip_{side}_Foot"]]     += body_alpha * t_ft
                elif z < 0.76:
                    # Smooth 12cm knee transition centered right at Z=0.440!
                    t_lo = float(smoothstep(0.500, 0.380, z))
                    W[i, b_idx[f"J_Bip_{side}_UpperLeg"]] += body_alpha * (1.0 - t_lo)
                    W[i, b_idx[f"J_Bip_{side}_LowerLeg"]] += body_alpha * t_lo
                else:
                    t_hip = float(smoothstep(0.755, 0.870, z))
                    W[i, b_idx[f"J_Bip_{side}_UpperLeg"]] += body_alpha * (1.0 - t_hip)
                    W[i, b_idx["J_Bip_C_Hips"]]           += body_alpha * t_hip
            else:
                # Smooth Z-band torso/neck/head weights (plus soft clavicle lift on upper trapezius)
                if z > 1.385:
                    W[i, b_idx["J_Bip_C_Head"]] += body_alpha
                elif z > 1.295:
                    t_hd = float(smoothstep(1.320, 1.385, z))
                    W[i, b_idx["J_Bip_C_Neck"]] += body_alpha * (1.0 - t_hd)
                    W[i, b_idx["J_Bip_C_Head"]] += body_alpha * t_hd
                elif z > 1.170:
                    t_nk = float(smoothstep(1.265, 1.315, z))
                    # Smooth clavicle/trapezius lift up to 80% on outer shoulder cap!
                    w_clav = 0.80 * float(smoothstep(0.042, 0.110, ax_val)) * float(smoothstep(1.18, 1.24, z)) * (1.0 - t_nk)
                    W[i, b_idx[f"J_Bip_{arm_side}_Shoulder"]] += body_alpha * w_clav
                    W[i, b_idx["J_Bip_C_UpperChest"]]         += body_alpha * (1.0 - t_nk - w_clav)
                    W[i, b_idx["J_Bip_C_Neck"]]               += body_alpha * t_nk
                elif z > 1.060:
                    t_uc = float(smoothstep(1.115, 1.195, z))
                    W[i, b_idx["J_Bip_C_Chest"]]      += body_alpha * (1.0 - t_uc)
                    W[i, b_idx["J_Bip_C_UpperChest"]] += body_alpha * t_uc
                elif z > 0.945:
                    t_ch = float(smoothstep(1.005, 1.085, z))
                    W[i, b_idx["J_Bip_C_Spine"]] += body_alpha * (1.0 - t_ch)
                    W[i, b_idx["J_Bip_C_Chest"]] += body_alpha * t_ch
                else:
                    t_sp = float(smoothstep(0.895, 0.975, z))
                    W[i, b_idx["J_Bip_C_Hips"]]  += body_alpha * (1.0 - t_sp)
                    W[i, b_idx["J_Bip_C_Spine"]] += body_alpha * t_sp

    W /= np.maximum(W.sum(axis=1, keepdims=True), 1e-12)

    # 8-pass topological Laplacian weight smoothing (strictly isolating L/R legs and keeping Head 100% rigid!)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    adj = [[] for _ in range(n_verts)]
    for e in bm.edges:
        i, j = e.verts[0].index, e.verts[1].index
        if P[i, 2] < 0.78 and P[j, 2] < 0.78 and (P[i, 0] * P[j, 0] < 0):
            continue
        adj[i].append(j)
        adj[j].append(i)
    bm.free()

    for _ in range(8):
        W_new = W.copy()
        for i in range(n_verts):
            if adj[i] and P[i, 2] < 1.380:
                W_new[i] = 0.52 * W[i] + 0.48 * W[adj[i]].mean(axis=0)
        W = W_new

    vgs = [body.vertex_groups.new(name=bn) for bn in core_names]
    for i in range(n_verts):
        row = W[i]
        top4 = np.argsort(row)[::-1][:4]
        vals = row[top4]
        s = vals.sum()
        if s <= 1e-12:
            vgs[b_idx["J_Bip_C_Hips"]].add([i], 1.0, "REPLACE")
        else:
            vals /= s
            for bi, val in zip(top4, vals):
                if val >= 0.005:
                    vgs[int(bi)].add([i], float(val), "REPLACE")


def add_corrective_pose_shape_keys(body, arm_obj):
    """glTF 2.0-exportable Corrective Pose Shape Keys (Knee/Elbow/Shoulder L+R) for zero-DQS LBS smoothness."""
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    if not body.data.shape_keys:
        body.shape_key_add(name="Basis", from_mix=False)

    me = body.data
    P = np.array([v.co[:] for v in me.vertices], dtype=np.float64)

    for side, sx in [("L", -1.0), ("R", 1.0)]:
        # 1. Knee deep-bend corrective (preserves anterior patella curve & prevents posterior popliteal collapse!)
        sk_knee = body.shape_key_add(name=f"Corrective_Knee{side}_Bend", from_mix=False)
        kc = np.array([sx * 0.078, -0.015, 0.440])
        for i in range(len(me.vertices)):
            p = P[i]
            if (p[0] * sx) < 0.01:
                continue
            dz = p[2] - kc[2]
            if abs(dz) > 0.10:
                continue
            wz = math.exp(-((dz / 0.052) ** 2))
            dy = p[1] - kc[1]  # +Y = anterior (patella), -Y = posterior (back of knee!)
            delta = np.zeros(3)
            if dy > 0.0:
                wa = float(smoothstep(0.0, 0.032, dy))
                delta[1] += 0.0090 * wz * wa
            else:
                wp = float(smoothstep(0.0, 0.030, -dy))
                sign_z = 1.0 if dz >= 0 else -1.0
                delta[1] -= 0.0105 * wz * wp
                delta[2] += 0.0050 * wz * wp * sign_z
                dx = p[0] - kc[0]
                delta[0] += 0.0040 * wz * wp * (1.0 if dx >= 0 else -1.0)
            sk_knee.data[i].co = Vector(p + delta)

        drv = sk_knee.driver_add("value").driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "ang"
        var.type = "ROTATION_DIFF"
        var.targets[0].id = arm_obj
        var.targets[0].bone_target = f"J_Bip_{side}_UpperLeg"
        var.targets[1].id = arm_obj
        var.targets[1].bone_target = f"J_Bip_{side}_LowerLeg"
        drv.expression = "max(0.0, min(1.0, (ang - 0.35) / 1.65))"

        # 2. Elbow deep-bend corrective
        sk_elb = body.shape_key_add(name=f"Corrective_Elbow{side}_Bend", from_mix=False)
        ec = np.array([sx * 0.187, -0.038, 1.045])
        for i in range(len(me.vertices)):
            p = P[i]
            d_e = float(np.linalg.norm(p - ec))
            if d_e > 0.075:
                continue
            we = math.exp(-((d_e / 0.036) ** 2))
            rad = p - ec
            rn = np.linalg.norm(rad)
            if rn > 1e-5:
                sk_elb.data[i].co = Vector(p + (rad / rn) * (0.0055 * we))
        drv_e = sk_elb.driver_add("value").driver
        drv_e.type = "SCRIPTED"
        ve = drv_e.variables.new()
        ve.name = "ang"
        ve.type = "ROTATION_DIFF"
        ve.targets[0].id = arm_obj
        ve.targets[0].bone_target = f"J_Bip_{side}_UpperArm"
        ve.targets[1].id = arm_obj
        ve.targets[1].bone_target = f"J_Bip_{side}_LowerArm"
        drv_e.expression = "max(0.0, min(1.0, (ang - 0.35) / 1.65))"

        # 3. Shoulder high-raise corrective
        sk_sh = body.shape_key_add(name=f"Corrective_Shoulder{side}_Raise", from_mix=False)
        sc = np.array([sx * 0.125, -0.039, 1.234])
        for i in range(len(me.vertices)):
            p = P[i]
            d_s = float(np.linalg.norm(p - sc))
            if d_s > 0.085:
                continue
            ws = math.exp(-((d_s / 0.045) ** 2))
            delta = np.array([0.0, 0.0, 0.0065 * ws])
            if p[2] < sc[2]:
                delta[1] += 0.0035 * ws
            sk_sh.data[i].co = Vector(p + delta)
        drv_s = sk_sh.driver_add("value").driver
        drv_s.type = "SCRIPTED"
        vs = drv_s.variables.new()
        vs.name = "ang"
        vs.type = "ROTATION_DIFF"
        vs.targets[0].id = arm_obj
        vs.targets[0].bone_target = f"J_Bip_{side}_Shoulder"
        vs.targets[1].id = arm_obj
        vs.targets[1].bone_target = f"J_Bip_{side}_UpperArm"
        drv_s.expression = "max(0.0, min(1.0, (ang - 0.40) / 1.70))"


def rot_bone_world(arm_obj, bname, world_axis, deg):
    pb = arm_obj.pose.bones.get(bname)
    if not pb:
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
    bpy.context.view_layer.update()


def setup_body_studio(res_x=720, res_y=960):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 24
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
    scene.view_settings.exposure = -0.18

    world = bpy.data.worlds.new("BodyStudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.16, 0.21, 1.0)
        bg.inputs["Strength"].default_value = 0.52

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

    c = (0.0, 0.0, 0.85)
    add_area("Key",  ( 1.6,  2.4, 2.2), c, 155.0, 1.4, (1.00, 0.96, 0.92))
    add_area("Fill", (-2.2,  1.6, 1.3), c,  65.0, 1.8, (0.90, 0.94, 1.00))
    add_area("Rim",  (-0.6, -2.5, 1.8), c, 130.0, 1.5, (0.96, 0.98, 1.00))

    cam_d = bpy.data.cameras.new("BodyCam")
    cam_d.lens = 85.0
    cam_o = bpy.data.objects.new("BodyCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    scene.camera = cam_o
    return cam_o


def aim(cam, loc, target, lens=85.0):
    cam.data.lens = lens
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def main():
    t0 = time.time()
    out_dir = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/v10_body_m2_v2"
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    body, hand_l, hand_r, face, hand_bone_world = build_v10_body_and_hands()
    arm = build_clean_humanoid_rig(body, hand_l, hand_r, face, hand_bone_world)
    add_corrective_pose_shape_keys(body, arm)

    blend_path = os.path.join(out_dir, "Suzu_V10_Body_Rig.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[SAVED] {blend_path} ({os.path.getsize(blend_path)/(1024*1024):.2f} MB)")

    glb_path = os.path.join(out_dir, "Suzu_V10_Body_Rig.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", export_apply=False)
    print(f"[EXPORTED] {glb_path} ({os.path.getsize(glb_path)/(1024*1024):.2f} MB)")

    cam = setup_body_studio(res_x=720, res_y=960)
    scene = bpy.context.scene

    # 1. Neutral 4-view + Face close-up + Grafted Hand_L close-up
    clear_pose(arm)
    for name, loc, tgt in [
        ("01_front",    ( 0.00,  3.70, 0.85), (0.0, 0.0, 0.83)),
        ("02_quarter",  ( 2.15,  3.00, 0.88), (0.0, 0.0, 0.83)),
        ("03_side",     ( 3.70,  0.00, 0.85), (0.0, 0.0, 0.83)),
        ("04_back",     ( 0.00, -3.70, 0.85), (0.0, 0.0, 0.83)),
        ("05_face_cu",  ( 0.12,  1.05, 1.46), (0.0, 0.0, 1.45)),
        ("06_handL_cu", (-0.52,  0.65, 0.82), (-0.28, 0.0, 0.78)),
    ]:
        aim(cam, loc, tgt, lens=85.0)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # 2. TRUE Backward Knee-Bend Contour Sweep (65 deg & 118 deg! True Side 300% Zoom!)
    # Right-hand rule around +X: +angle moves -Z (hanging leg) toward +Y (FORWARD)!
    # So UpperLeg (+1,0,0) by +hip_deg lifts thigh FORWARD, and LowerLeg (-1,0,0) by +knee_deg bends knee BACKWARD!
    for label, hip_deg, knee_deg in [("07_knee_65", 42, 65), ("08_knee_118", 58, 118)]:
        clear_pose(arm)
        rot_bone_world(arm, "J_Bip_R_UpperLeg", ( 1, 0, 0), hip_deg)
        rot_bone_world(arm, "J_Bip_R_LowerLeg", (-1, 0, 0), knee_deg)
        bpy.context.view_layer.update()
        # Aim true-side directly at the bent right knee (+X side)
        aim(cam, (1.40, 0.16, 0.56), (0.08, 0.16, 0.56), lens=95.0)
        scene.render.filepath = os.path.join(out_dir, f"{label}.png")
        bpy.ops.render.render(write_still=True)

    # 3. High Arm-Raise (130 deg Left upward) + Deep Elbow Bend (105 deg Right forward!) — ZERO pinch check!
    clear_pose(arm)
    rot_bone_world(arm, "J_Bip_L_Shoulder", (0,  1, 0), 22)
    rot_bone_world(arm, "J_Bip_L_UpperArm", (0,  1, 0), 108)
    rot_bone_world(arm, "J_Bip_R_Shoulder", (0, -1, 0), 10)
    rot_bone_world(arm, "J_Bip_R_UpperArm", (0, -1, 0), 55)
    rot_bone_world(arm, "J_Bip_R_LowerArm", (1,  0, 0), 105)
    bpy.context.view_layer.update()
    aim(cam, (0.0, 2.35, 1.24), (0.0, 0.0, 1.20), lens=85.0)
    scene.render.filepath = os.path.join(out_dir, "09_arm_raise_elbow.png")
    bpy.ops.render.render(write_still=True)

    # 4. Deep Squat (112 deg BOTH knees + hips + ankle dorsiflexion, Hips dropped in local Y = world -Z!)
    clear_pose(arm)
    arm.pose.bones["J_Bip_C_Hips"].location = Vector((0.0, -0.34, 0.0))  # Hips bone points +Z -> local Y = world Z!
    for side in ["L", "R"]:
        rot_bone_world(arm, f"J_Bip_{side}_UpperLeg", ( 1, 0, 0), 82)
        rot_bone_world(arm, f"J_Bip_{side}_LowerLeg", (-1, 0, 0), 112)
        rot_bone_world(arm, f"J_Bip_{side}_Foot",     ( 1, 0, 0), 30)
    bpy.context.view_layer.update()
    aim(cam, (2.30, 0.35, 0.58), (0.0, 0.04, 0.55), lens=85.0)
    scene.render.filepath = os.path.join(out_dir, "10_deep_squat_side.png")
    bpy.ops.render.render(write_still=True)

    print(f"[M2 V2 DONE] Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
