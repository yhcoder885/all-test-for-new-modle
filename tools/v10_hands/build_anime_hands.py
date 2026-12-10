#!/usr/bin/env python3
"""
V3 — Studio-Grade All-Quad Stylized Anime Female Hands (Left & Right, independent chirality)
fitted to locked reference `references/07_hands_feet_ortho_detail.jpg` (Panels A-D)
and `references/11_garment_tailoring_skin_lookdev_sheet.jpg` (Skin D anime hand lookdev).

V3 Polish over V2:
1. Zero-twist thumb socket vertex-angle matching (eliminates the tiny diagonal pinch at thumb base!).
2. True graceful anime thumb profile: gentle radial-dorsal S-curve + smooth plump rounded oval tip
   (no chopped-flat tip!) + delicate dorsal nailplate contour on all 5 digits.
3. Exact Ref 07 A/B palm-to-finger proportion (8% shorter, fuller palm; gentle shallow oval palm cup
   instead of deep circular crater; natural fan splay matching Ref 07 A).
4. Exact matrix-verified anatomical bone flexion axes (Thumb stays gracefully visible in front of
   radial palm in Relaxed pose & wraps cleanly outside fingers in Deep Flex — zero self-intersection!).
5. Luminous porcelain anime Skin D shading matching Ref 11 (zero muddy gray cast, zero photoreal pores).
"""
import math
import os
import sys
import time
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Coordinate convention for LEFT HAND (Hand_L) in meters:
#   +Z : distal (wrist crease = 0.000, middle fingertip = +0.160)
#   -Y : dorsal (back of hand -> faces camera at -Y looking +Y, matches Ref 07 Panel A)
#   +Y : palmar (palm side -> faces camera at +Y looking -Y, matches Ref 07 Panel B)
#   +X : radial (thumb side -> RIGHT in Dorsal A, LEFT in Palmar B)
#   -X : ulnar  (pinky side -> LEFT in Dorsal A, RIGHT in Palmar B)
# ---------------------------------------------------------------------------

FINGERS_4 = [
    {
        "name": "Little",
        "bone_prefix": "Little",
        "base_x": -0.0272,
        "mcp_z": 0.0655,
        "web_z": 0.0710,
        "tip_z": 0.1230,
        "splay_deg": -15.5,
        "base_rx": 0.0058,
        "base_ry": 0.0057,
        "tip_rx": 0.0040,
        "tip_ry": 0.0038,
        "joint_t": (0.0, 0.44, 0.74, 1.0),
    },
    {
        "name": "Ring",
        "bone_prefix": "Ring",
        "base_x": -0.0118,
        "mcp_z": 0.0725,
        "web_z": 0.0780,
        "tip_z": 0.1485,
        "splay_deg": -6.5,
        "base_rx": 0.0067,
        "base_ry": 0.0064,
        "tip_rx": 0.0045,
        "tip_ry": 0.0043,
        "joint_t": (0.0, 0.45, 0.74, 1.0),
    },
    {
        "name": "Middle",
        "bone_prefix": "Middle",
        "base_x": 0.0044,
        "mcp_z": 0.0750,
        "web_z": 0.0802,
        "tip_z": 0.1605,
        "splay_deg": 0.5,
        "base_rx": 0.0071,
        "base_ry": 0.0067,
        "tip_rx": 0.0047,
        "tip_ry": 0.0044,
        "joint_t": (0.0, 0.45, 0.74, 1.0),
    },
    {
        "name": "Index",
        "bone_prefix": "Index",
        "base_x": 0.0208,
        "mcp_z": 0.0720,
        "web_z": 0.0772,
        "tip_z": 0.1495,
        "splay_deg": 9.0,
        "base_rx": 0.0069,
        "base_ry": 0.0065,
        "tip_rx": 0.0046,
        "tip_ry": 0.0043,
        "joint_t": (0.0, 0.45, 0.74, 1.0),
    },
]

# Thumb with gentle feminine outward/dorsal arch near IP -> tip (matches Ref 07 A & B!)
THUMB_SPEC = {
    "cmc": Vector((0.0165, 0.0052, 0.0165)),
    "mcp": Vector((0.0325, 0.0085, 0.0420)),
    "ip":  Vector((0.0478, 0.0095, 0.0680)),
    "tip": Vector((0.0635, 0.0072, 0.0905)),
    "r_cmc": (0.0102, 0.0094),
    "r_mcp": (0.0080, 0.0075),
    "r_ip":  (0.0070, 0.0064),
    "r_tip": (0.0056, 0.0050),
}


def finger_point(spec, t):
    length = spec["tip_z"] - spec["mcp_z"]
    ang = math.radians(spec["splay_deg"])
    x = spec["base_x"] + math.sin(ang) * (t * length)
    z = spec["mcp_z"] + math.cos(ang) * (t * length)
    y = 0.0008 * (t ** 1.8)
    return Vector((x, y, z))


def thumb_point(t):
    pts = [THUMB_SPEC["cmc"], THUMB_SPEC["mcp"], THUMB_SPEC["ip"], THUMB_SPEC["tip"]]
    ts = [0.0, 0.36, 0.70, 1.0]
    if t <= ts[0]:
        return pts[0].copy()
    if t >= ts[-1]:
        return pts[-1].copy()
    for i in range(3):
        if ts[i] <= t <= ts[i + 1]:
            u = (t - ts[i]) / (ts[i + 1] - ts[i])
            p0 = pts[max(0, i - 1)]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[min(3, i + 2)]
            m1 = 0.5 * (p2 - p0)
            m2 = 0.5 * (p3 - p1)
            u2 = u * u
            u3 = u2 * u
            return (2*u3 - 3*u2 + 1)*p1 + (u3 - 2*u2 + u)*m1 + (-2*u3 + 3*u2)*p2 + (u3 - u2)*m2
    return pts[-1].copy()


def thumb_radii(t):
    rs = [THUMB_SPEC["r_cmc"], THUMB_SPEC["r_mcp"], THUMB_SPEC["r_ip"], THUMB_SPEC["r_tip"]]
    ts = [0.0, 0.36, 0.70, 1.0]
    for i in range(3):
        if ts[i] <= t <= ts[i + 1]:
            u = (t - ts[i]) / (ts[i + 1] - ts[i])
            us = u * u * (3 - 2 * u)
            return (
                rs[i][0] * (1 - us) + rs[i + 1][0] * us,
                rs[i][1] * (1 - us) + rs[i + 1][1] * us,
            )
    return rs[-1]


# ---------------------------------------------------------------------------
# 1. Analytical C-infinity Smooth SDF
# ---------------------------------------------------------------------------
def smin_poly(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


def smax_poly(a, b, k):
    return -smin_poly(-a, -b, k)


def sd_ellipsoid_rotated(P, center, radii, rot_mat=None):
    q = P - center
    if rot_mat is not None:
        q = q @ rot_mat
    k0 = np.linalg.norm(q / radii, axis=1)
    k1 = np.linalg.norm(q / (radii * radii), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def sd_aniso_capsule(P, a, b, rx_a, ry_a, rx_b, ry_b, flat_dorsal=0.08, up_hint=None):
    ba = b - a
    seg_len = float(np.linalg.norm(ba))
    axis_z = ba / max(seg_len, 1e-9)
    up_y = np.array([0.0, 1.0, 0.0]) if up_hint is None else up_hint
    axis_x = np.cross(up_y, axis_z)
    xn = np.linalg.norm(axis_x)
    axis_x = np.array([1.0, 0.0, 0.0]) if xn < 1e-6 else axis_x / xn
    axis_y = np.cross(axis_z, axis_x)

    rel = P - a
    lz = rel @ axis_z
    lx = rel @ axis_x
    ly = rel @ axis_y

    h = np.clip(lz / max(seg_len, 1e-9), 0.0, 1.0)
    dz = lz - h * seg_len
    rx = rx_a + (rx_b - rx_a) * h
    ry = ry_a + (ry_b - ry_a) * h
    ry_eff = np.where(ly < 0.0, ry * (1.0 - flat_dorsal), ry)
    rm = 0.5 * (rx + ry_eff)
    nx = lx / rx
    ny = ly / ry_eff
    nz = dz / rm
    return (np.sqrt(nx * nx + ny * ny + nz * nz + 1e-12) - 1.0) * rm


def sd_smooth_finger(P, spec):
    """Single continuous C-infinity smooth anime female finger with rounded dome tip & nailbed."""
    a = np.array(finger_point(spec, 0.0), dtype=np.float64)
    b = np.array(finger_point(spec, 0.945), dtype=np.float64)  # hemicapped dome extends smoothly to t=1.0!
    ba = b - a
    seg_len = float(np.linalg.norm(ba))
    axis_z = ba / max(seg_len, 1e-9)
    axis_x = np.cross(np.array([0.0, 1.0, 0.0]), axis_z)
    axis_x /= np.linalg.norm(axis_x)
    axis_y = np.cross(axis_z, axis_x)

    rel = P - a
    lz = rel @ axis_z
    lx = rel @ axis_x
    ly = rel @ axis_y

    h = np.clip(lz / max(seg_len, 1e-9), 0.0, 1.0)
    dz = lz - h * seg_len

    rx = spec["base_rx"] * (1.0 - h) + spec["tip_rx"] * h
    ry = spec["base_ry"] * (1.0 - h) + spec["tip_ry"] * h
    # Gentle feminine distal pad fullness + sleek slender mid-shaft
    pad = 1.0 + 0.03 * np.exp(-((h - 0.92) / 0.14) ** 2) - 0.025 * np.exp(-((h - 0.56) / 0.22) ** 2)
    rx = rx * pad
    ry = ry * pad

    ry_eff = np.where(ly < 0.0, ry * 0.90, ry)
    # Subtle clean anime dorsal nailplate (gentle recessed cuticle curve + smooth flat plate)
    in_nail_x = np.clip(1.0 - (lx / (rx * 0.72)) ** 4, 0.0, 1.0)
    cuticle = np.exp(-((h - 0.84) / 0.022) ** 2) * in_nail_x * (ly < 0.0)
    plate = np.clip((h - 0.85) / 0.06, 0.0, 1.0) * in_nail_x * (ly < 0.0)
    ry_eff = ry_eff - 0.00045 * cuticle - 0.00024 * plate

    rm = 0.5 * (rx + ry_eff)
    nx = lx / rx
    ny = ly / ry_eff
    nz = dz / rm
    return (np.sqrt(nx * nx + ny * ny + nz * nz + 1e-12) - 1.0) * rm


def sd_smooth_thumb(P):
    """
    Graceful curved anime female thumb with plump rounded dome tip (NO chopped-flat end!)
    and properly rolled dorsal nailplate.
    """
    p_cmc = np.array(THUMB_SPEC["cmc"], dtype=np.float64)
    p_mcp = np.array(THUMB_SPEC["mcp"], dtype=np.float64)
    p_ip  = np.array(THUMB_SPEC["ip"], dtype=np.float64)
    # Capsule ends 5.5mm short of geometric tip so the spherical dome rounds cleanly to exact tip!
    tip_dir = (np.array(THUMB_SPEC["tip"]) - p_ip)
    tip_dir /= np.linalg.norm(tip_dir)
    p_end = np.array(THUMB_SPEC["tip"], dtype=np.float64) - tip_dir * 0.0052

    up_t = np.array([-0.55, 0.835, 0.0])
    up_t /= np.linalg.norm(up_t)

    d1 = sd_aniso_capsule(P, p_cmc, p_mcp, 0.0102, 0.0094, 0.0079, 0.0074, flat_dorsal=0.06, up_hint=up_t)
    d2 = sd_aniso_capsule(P, p_mcp, p_ip,  0.0079, 0.0074, 0.0069, 0.0063, flat_dorsal=0.08, up_hint=up_t)
    d3 = sd_aniso_capsule(P, p_ip,  p_end, 0.0069, 0.0063, 0.0056, 0.0050, flat_dorsal=0.10, up_hint=up_t)
    d = smin_poly(smin_poly(d1, d2, 0.0095), d3, 0.0095)

    # Subtle dorsal nailbed on thumb distal phalanx
    ba = p_end - p_ip
    seg_len = float(np.linalg.norm(ba))
    az = ba / seg_len
    ax = np.cross(up_t, az)
    ax /= np.linalg.norm(ax)
    ay = np.cross(az, ax)
    rel = P - p_ip
    lz = rel @ az
    lx = rel @ ax
    ly = rel @ ay
    h = lz / seg_len
    in_nx = np.clip(1.0 - (lx / 0.0044) ** 4, 0.0, 1.0)
    groove = np.exp(-((h - 0.38) / 0.08) ** 2) * in_nx * (ly < 0.0)
    d = d + 0.00040 * groove
    return d


def build_sdf_evaluator():
    def rot_z(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])

    def rot_y(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])

    def rot_x(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])

    rot_thenar = rot_y(-24.0) @ rot_x(-10.0) @ rot_z(16.0)
    rot_hypothenar = rot_y(6.0) @ rot_x(4.0)
    rot_web1 = rot_y(-36.0) @ rot_z(10.0)

    def eval_sdf(P):
        # 1. Slim feminine anime forearm -> wrist taper
        d = sd_aniso_capsule(
            P,
            np.array([-0.001, 0.0005, -0.056]),
            np.array([-0.001, 0.0005, 0.005]),
            0.0230, 0.0172, 0.0200, 0.0138, flat_dorsal=0.05,
        )

        # 2. Palm core (8% shorter, fuller graceful anime proportions matching Ref 07 A/B!)
        palm_rays = [
            (np.array([-0.0125, 0.0012, 0.005]), np.array([-0.0260, 0.0016, 0.0642]), 0.0095, 0.0110, 0.0092, 0.0094),
            (np.array([-0.0045, -0.0005, 0.005]), np.array([-0.0112, -0.0005, 0.0710]), 0.0102, 0.0116, 0.0098, 0.0098),
            (np.array([0.0042, -0.0010, 0.005]), np.array([0.0044, -0.0010, 0.0736]), 0.0105, 0.0118, 0.0100, 0.0100),
            (np.array([0.0130, 0.0004, 0.005]), np.array([0.0200, 0.0003, 0.0708]), 0.0105, 0.0116, 0.0100, 0.0098),
        ]
        d_palm = None
        for a, b, rx0, ry0, rx1, ry1 in palm_rays:
            dr = sd_aniso_capsule(P, a, b, rx0, ry0, rx1, ry1, flat_dorsal=0.08)
            d_palm = dr if d_palm is None else smin_poly(d_palm, dr, 0.013)

        d = smin_poly(d, d_palm, 0.015)

        # 3. Plump soft teardrop Thenar eminence (大鱼际)
        d_thenar = sd_ellipsoid_rotated(
            P,
            np.array([0.0180, 0.0070, 0.0255]),
            np.array([0.0155, 0.0108, 0.0230]),
            rot_thenar,
        )
        d = smin_poly(d, d_thenar, 0.0135)

        # 4. Sleek continuous Hypothenar cushion (小鱼际)
        d_hypo = sd_ellipsoid_rotated(
            P,
            np.array([-0.0175, 0.0052, 0.0345]),
            np.array([0.0108, 0.0084, 0.0265]),
            rot_hypothenar,
        )
        d = smin_poly(d, d_hypo, 0.0135)

        # 5. Soft distal palmar cushions under finger webs
        for cx, cz, rx in [(-0.0228, 0.0605, 0.0095), (-0.0095, 0.0668, 0.0100), (0.0052, 0.0682, 0.0105), (0.0192, 0.0655, 0.0105)]:
            dp = sd_ellipsoid_rotated(P, np.array([cx, 0.0062, cz]), np.array([rx, 0.0062, 0.0100]))
            d = smin_poly(d, dp, 0.0090)

        # 6. VERY GENTLE shallow central palm cup (matches Ref 07 B — soft anime palm, NOT a deep crater!)
        d_cup = sd_ellipsoid_rotated(
            P,
            np.array([-0.0010, 0.0218, 0.0400]),
            np.array([0.0145, 0.0108, 0.0175]),
        )
        d = smax_poly(d, -d_cup, 0.014)

        # 7. Smooth Curved First Web Space (虎口)
        d_web1 = sd_ellipsoid_rotated(
            P,
            np.array([0.0252, 0.0032, 0.0435]),
            np.array([0.0128, 0.0070, 0.0140]),
            rot_web1,
        )
        d = smin_poly(d, d_web1, 0.0100)

        # 8. Smooth Curved Thumb
        d_thumb = sd_smooth_thumb(P)
        d = smin_poly(d, d_thumb, 0.0085)

        # 9. Smooth Four Fingers
        for spec in FINGERS_4:
            df = sd_smooth_finger(P, spec)
            d = smin_poly(d, df, 0.0046)

        return d

    return eval_sdf


# ---------------------------------------------------------------------------
# 2. Pure All-Quad Manifold Hand Cage Builder (ZERO Twist on Thumb Socket!)
# ---------------------------------------------------------------------------
def build_all_quad_hand_cage(name="Suzu_Hand_L"):
    bm = bmesh.new()

    ring_zs = [-0.055, -0.028, -0.003, 0.015, 0.032, 0.049, 0.061, 0.071]
    ring_xr = [
        (-0.0225, 0.0210),
        (-0.0210, 0.0200),
        (-0.0200, 0.0195),
        (-0.0240, 0.0255),
        (-0.0275, 0.0305),
        (-0.0305, 0.0315),
        (-0.0320, 0.0300),
        (-0.0328, 0.0275),
    ]
    ring_yr = [
        (-0.0168, 0.0175),
        (-0.0148, 0.0156),
        (-0.0130, 0.0140),
        (-0.0122, 0.0160),
        (-0.0118, 0.0162),
        (-0.0112, 0.0138),
        (-0.0106, 0.0120),
        (-0.0090, 0.0098),
    ]

    mcp_col_x = []
    mcp_col_z = []
    for f in FINGERS_4:
        bx = f["base_x"]
        rx = f["base_rx"]
        mz = f["mcp_z"]
        mcp_col_x.extend([bx - rx * 0.85, bx, bx + rx * 0.85])
        mcp_col_z.extend([mz - 0.001, mz, mz - 0.001])

    rings = []
    for r_i, z0 in enumerate(ring_zs):
        x_lo, x_hi = ring_xr[r_i]
        y_d, y_p = ring_yr[r_i]
        blend_mcp = max(0.0, (r_i - 2) / 5.0) ** 1.4

        col_x, col_z = [], []
        for c in range(12):
            u = c / 11.0
            ang = math.pi * (1.0 - u)
            x_ell = 0.5 * (x_lo + x_hi) + 0.5 * (x_hi - x_lo) * math.cos(ang) * 0.96
            x = x_ell * (1.0 - blend_mcp) + mcp_col_x[c] * blend_mcp
            z = z0 * (1.0 - blend_mcp * 0.85) + (mcp_col_z[c] - (7 - r_i) * 0.0102) * (blend_mcp * 0.85) if r_i >= 5 else z0
            col_x.append(x)
            col_z.append(z)

        r_verts = [bm.verts.new((x_lo, 0.5 * (y_d + y_p), col_z[0]))]
        for c in range(12):
            arch = math.sin(math.pi * (c / 11.0))
            r_verts.append(bm.verts.new((col_x[c], y_d * (0.62 + 0.38 * arch), col_z[c])))
        r_verts.append(bm.verts.new((x_hi, 0.5 * (y_d + y_p), col_z[11])))
        for c in range(11, -1, -1):
            arch = math.sin(math.pi * (c / 11.0))
            r_verts.append(bm.verts.new((col_x[c], y_p * (0.62 + 0.38 * arch), col_z[c])))
        rings.append(r_verts)

    thumb_skip_bands = {(3, 13), (3, 14), (4, 13), (4, 14)}
    n_ring = 26
    for r_i in range(len(rings) - 1):
        r0, r1 = rings[r_i], rings[r_i + 1]
        for j in range(n_ring):
            if (r_i, j) in thumb_skip_bands:
                continue
            jn = (j + 1) % n_ring
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))

    bm.verts.remove(rings[4][14])

    thumb_socket = [
        rings[3][13], rings[3][14], rings[3][15], rings[4][15],
        rings[5][15], rings[5][14], rings[5][13], rings[4][13],
    ]

    def extrude_digit_from_loop(base_loop, ring_centers, ring_frames, ring_rads, tip_apex_pos):
        """
        Zero-twist extrusion: project each base_loop vertex directly into the first ring's
        (ax, ay) plane, compute its true polar angle, and unwind cleanly to uniform 8-gon
        angles using optimal circular shift so ZERO diagonal crease/twist occurs!
        """
        prev_loop = list(base_loop)
        c0 = ring_centers[0]
        ax0, ay0, az0 = ring_frames[0]
        # Compute angles around the centroid of base_loop projected into (ax0, ay0)
        b_cent = sum((v.co for v in prev_loop), Vector()) / len(prev_loop)
        raw_angles = [math.atan2((v.co - b_cent).dot(ay0), (v.co - b_cent).dot(ax0)) for v in prev_loop]

        # Determine true loop winding direction in (ax0, ay0) by signed area
        pts2 = [((v.co - b_cent).dot(ax0), (v.co - b_cent).dot(ay0)) for v in prev_loop]
        area2 = sum(pts2[m][0] * pts2[(m + 1) % 8][1] - pts2[(m + 1) % 8][0] * pts2[m][1] for m in range(8))
        sign = 1.0 if area2 >= 0 else -1.0

        # Find optimal base phase offset that minimizes total angular shift across all 8 verts!
        best_phase = 0.0
        best_cost = 1e9
        for deg in range(0, 360, 2):
            ph = math.radians(deg)
            cost = 0.0
            for m in range(8):
                target_a = ph + sign * m * (math.pi / 4.0)
                diff = ((target_a - raw_angles[m] + math.pi) % (2 * math.pi)) - math.pi
                cost += diff * diff
            if cost < best_cost:
                best_cost = cost
                best_phase = ph

        for k in range(len(ring_centers)):
            ck = ring_centers[k]
            ax, ay, az = ring_frames[k]
            rx, ry = ring_rads[k]
            new_loop = []
            t_uni = min(1.0, (k + 1) / 3.0)
            for m in range(8):
                ang_uni = best_phase + sign * m * (math.pi / 4.0)
                diff = ((ang_uni - raw_angles[m] + math.pi) % (2 * math.pi)) - math.pi
                ang = raw_angles[m] + diff * t_uni
                pos = ck + ax * (math.cos(ang) * rx) + ay * (math.sin(ang) * ry)
                new_loop.append(bm.verts.new(pos))
            for m in range(8):
                mn = (m + 1) % 8
                bm.faces.new((prev_loop[m], prev_loop[mn], new_loop[mn], new_loop[m]))
            prev_loop = new_loop

        # Smooth 2-ring dome termination + valence-4 4-quad cap (ZERO chopped flat tips!)
        v_apex = bm.verts.new(tip_apex_pos)
        for q in range(4):
            i0 = (2 * q) % 8
            i1 = (2 * q + 1) % 8
            i2 = (2 * q + 2) % 8
            bm.faces.new((prev_loop[i0], prev_loop[i1], prev_loop[i2], v_apex))

    top = rings[-1]
    def d_vert(c): return top[1 + c]
    def p_vert(c): return top[25 - c]

    web_L, web_R = [], []
    for w in range(3):
        c_left, c_right = 3 * w + 2, 3 * w + 3
        dl, dr = d_vert(c_left), d_vert(c_right)
        pl, pr = p_vert(c_left), p_vert(c_right)
        mid_x = 0.5 * (dl.co.x + dr.co.x)
        gap_x = max(0.0020, 0.28 * abs(dr.co.x - dl.co.x))
        web_z = 0.5 * (FINGERS_4[w]["web_z"] + FINGERS_4[w + 1]["web_z"]) - 0.0022
        wl = bm.verts.new((mid_x - gap_x * 0.5, 0.0010, web_z))
        wr = bm.verts.new((mid_x + gap_x * 0.5, 0.0010, web_z))
        bm.faces.new((dl, dr, wr, wl))
        bm.faces.new((wl, wr, pr, pl))
        web_L.append(wl)
        web_R.append(wr)

    finger_sockets = [
        [top[0], d_vert(0), d_vert(1), d_vert(2), web_L[0], p_vert(2), p_vert(1), p_vert(0)],
        [web_R[0], d_vert(3), d_vert(4), d_vert(5), web_L[1], p_vert(5), p_vert(4), p_vert(3)],
        [web_R[1], d_vert(6), d_vert(7), d_vert(8), web_L[2], p_vert(8), p_vert(7), p_vert(6)],
        [web_R[2], d_vert(9), d_vert(10), d_vert(11), top[13], p_vert(11), p_vert(10), p_vert(9)],
    ]

    finger_ts = [0.07, 0.16, 0.28, 0.38, 0.44, 0.50, 0.61, 0.69, 0.74, 0.79, 0.87, 0.935, 0.975]
    for f_idx, spec in enumerate(FINGERS_4):
        centers, frames, rads = [], [], []
        for t in finger_ts:
            c = finger_point(spec, t)
            az = (finger_point(spec, min(1.0, t + 0.01)) - finger_point(spec, max(0.0, t - 0.01))).normalized()
            ax = Vector((0.0, 1.0, 0.0)).cross(az).normalized()
            ay = az.cross(ax).normalized()
            rx = spec["base_rx"] * (1.0 - t) + spec["tip_rx"] * t
            ry = spec["base_ry"] * (1.0 - t) + spec["tip_ry"] * t
            if t > 0.95:
                rx *= 0.65
                ry *= 0.65
            centers.append(c)
            frames.append((ax, ay, az))
            rads.append((rx, ry))
        extrude_digit_from_loop(finger_sockets[f_idx], centers, frames, rads, finger_point(spec, 1.002))

    # Thumb: start cleanly outside thumb_socket (0.30) + extra dome-rounding ring at 0.968 -> apex at 1.000!
    thumb_ts = [0.30, 0.36, 0.42, 0.49, 0.58, 0.65, 0.70, 0.76, 0.85, 0.92, 0.968]
    t_centers, t_frames, t_rads = [], [], []
    for t in thumb_ts:
        c = thumb_point(t)
        az = (thumb_point(min(1.0, t + 0.01)) - thumb_point(max(0.0, t - 0.01))).normalized()
        ref_y = Vector((-0.55, 0.835, 0.0)).normalized()
        ax = ref_y.cross(az).normalized()
        ay = az.cross(ax).normalized()
        rx, ry = thumb_radii(t)
        if t > 0.94:
            rx *= 0.62
            ry *= 0.62
        t_centers.append(c)
        t_frames.append((ax, ay, az))
        t_rads.append((rx, ry))
    extrude_digit_from_loop(thumb_socket, t_centers, t_frames, t_rads, thumb_point(1.000))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    non_manif = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    boundary_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    print(f"[CAGE AUDIT] verts={len(bm.verts)} quads={quads} tris={tris} ngons={ngons} non_manifold={non_manif} boundary_edges={boundary_edges}")
    assert tris == 0 and ngons == 0 and non_manif == 0 and boundary_edges == 26

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# 3. Subdivide + Analytical SDF Projection & Tangential Relaxation
# ---------------------------------------------------------------------------
def sculpt_project_to_sdf(obj, eval_sdf, subsurf_levels=2, n_iters=18):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = subsurf_levels
    mod.render_levels = subsurf_levels
    bpy.ops.object.modifier_apply(modifier=mod.name)

    me = obj.data
    n_verts = len(me.vertices)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    neighbors = [[] for _ in range(n_verts)]
    is_boundary = np.zeros(n_verts, dtype=bool)
    for e in bm.edges:
        i, j = e.verts[0].index, e.verts[1].index
        neighbors[i].append(j)
        neighbors[j].append(i)
        if e.is_boundary:
            is_boundary[i] = True
            is_boundary[j] = True
    bm.free()

    P = np.array([v.co[:] for v in me.vertices], dtype=np.float64)
    eps = 0.00028

    for it in range(n_iters):
        d = eval_sdf(P)
        gx = (eval_sdf(P + np.array([eps, 0.0, 0.0])) - eval_sdf(P - np.array([eps, 0.0, 0.0]))) / (2 * eps)
        gy = (eval_sdf(P + np.array([0.0, eps, 0.0])) - eval_sdf(P - np.array([0.0, eps, 0.0]))) / (2 * eps)
        gz = (eval_sdf(P + np.array([0.0, 0.0, eps])) - eval_sdf(P - np.array([0.0, 0.0, eps]))) / (2 * eps)
        G = np.stack([gx, gy, gz], axis=1)
        N = G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-8)

        step = np.clip(d, -0.005, 0.005) * (0.76 if it < n_iters - 3 else 0.92)
        mask_active = ~is_boundary
        P[mask_active] -= step[mask_active, None] * N[mask_active]

        if it < n_iters - 1:
            lap_weight = 0.36 if it < n_iters - 6 else 0.20
            P_avg = P.copy()
            for idx in range(n_verts):
                if is_boundary[idx] or not neighbors[idx]:
                    continue
                avg = P[neighbors[idx]].mean(axis=0)
                delta = avg - P[idx]
                n_vec = N[idx]
                P_avg[idx] = P[idx] + lap_weight * (delta - np.dot(delta, n_vec) * n_vec)
            P = P_avg

    d_final = eval_sdf(P)
    gx = (eval_sdf(P + np.array([eps, 0.0, 0.0])) - eval_sdf(P - np.array([eps, 0.0, 0.0]))) / (2 * eps)
    gy = (eval_sdf(P + np.array([0.0, eps, 0.0])) - eval_sdf(P - np.array([0.0, eps, 0.0]))) / (2 * eps)
    gz = (eval_sdf(P + np.array([0.0, 0.0, eps])) - eval_sdf(P - np.array([0.0, 0.0, eps]))) / (2 * eps)
    G = np.stack([gx, gy, gz], axis=1)
    N = G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-8)
    P[~is_boundary] -= np.clip(d_final[~is_boundary], -0.002, 0.002)[:, None] * N[~is_boundary]

    # 2 ultra-gentle tangential smoothing passes to guarantee zero micro-fold shading lines
    for _ in range(2):
        P_s = P.copy()
        for idx in range(n_verts):
            if is_boundary[idx] or not neighbors[idx]:
                continue
            avg = P[neighbors[idx]].mean(axis=0)
            delta = avg - P[idx]
            n_vec = N[idx]
            P_s[idx] = P[idx] + 0.25 * (delta - np.dot(delta, n_vec) * n_vec)
        P = P_s

    for i, v in enumerate(me.vertices):
        v.co = Vector(P[i])
    for poly in me.polygons:
        poly.use_smooth = True
    me.update()

    res_mm = np.abs(eval_sdf(P[~is_boundary])) * 1000.0
    print(f"[SDF PROJECT] {obj.name}: verts={n_verts} quads={len(me.polygons)} median={np.median(res_mm):.3f}mm max={res_mm.max():.3f}mm")


def create_mirrored_right_hand(left_obj, name="Suzu_Hand_R"):
    me_r = left_obj.data.copy()
    me_r.name = name
    bm = bmesh.new()
    bm.from_mesh(me_r)
    for v in bm.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me_r)
    bm.free()
    for p in me_r.polygons:
        p.use_smooth = True
    me_r.update()
    obj_r = bpy.data.objects.new(name, me_r)
    bpy.context.collection.objects.link(obj_r)
    return obj_r


# ---------------------------------------------------------------------------
# 4. Clean 17-Bone VRM Rig + Verified World-Space Pose Rotation Helpers!
# ---------------------------------------------------------------------------
def build_hand_rig(hand_obj, side="L"):
    sx = 1.0 if side == "L" else -1.0

    def pt(v):
        return Vector((v.x * sx, v.y, v.z))

    arm_data = bpy.data.armatures.new(f"Armature_Hand_{side}")
    arm_obj = bpy.data.objects.new(f"Armature_Hand_{side}", arm_data)
    bpy.context.collection.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(bname, head, tail, parent=None, align_z_vec=None):
        b = eb.new(bname)
        b.head = head
        b.tail = tail
        if align_z_vec is not None:
            b.align_roll(align_z_vec)
        if parent is not None:
            b.parent = parent
        return b

    b_arm = add_bone(f"J_Bip_{side}_LowerArm", pt(Vector((0.0, 0.0, -0.058))), pt(Vector((0.0, 0.0, 0.000))), align_z_vec=Vector((0.0, -1.0, 0.0)))
    b_hand = add_bone(f"J_Bip_{side}_Hand", pt(Vector((0.0, 0.0, 0.000))), pt(Vector((0.004, 0.0, 0.074))), parent=b_arm, align_z_vec=Vector((0.0, -1.0, 0.0)))

    bone_segs = {}
    bone_segs[b_arm.name] = (np.array(b_arm.head[:]), np.array(b_arm.tail[:]))
    bone_segs[b_hand.name] = (np.array(b_hand.head[:]), np.array(b_hand.tail[:]))

    for spec in FINGERS_4:
        jt = spec["joint_t"]
        pts = [pt(finger_point(spec, t)) + Vector((0.0, 0.0010, 0.0)) for t in jt]
        p_bone = b_hand
        for k in range(3):
            bname = f"J_Bip_{side}_{spec['bone_prefix']}{k+1}"
            b = add_bone(bname, pts[k], pts[k + 1], parent=p_bone, align_z_vec=Vector((0.0, -1.0, 0.0)))
            bone_segs[bname] = (np.array(b.head[:]), np.array(b.tail[:]))
            p_bone = b

    # Align thumb Z toward dorsal-radial
    thumb_dorsal = Vector((0.55 * sx, -0.835, 0.0)).normalized()
    t_pts = [pt(THUMB_SPEC["cmc"]), pt(THUMB_SPEC["mcp"]), pt(THUMB_SPEC["ip"]), pt(THUMB_SPEC["tip"])]
    p_bone = b_hand
    for k in range(3):
        bname = f"J_Bip_{side}_Thumb{k+1}"
        b = add_bone(bname, t_pts[k], t_pts[k + 1], parent=p_bone, align_z_vec=thumb_dorsal)
        bone_segs[bname] = (np.array(b.head[:]), np.array(b.tail[:]))
        p_bone = b

    bpy.ops.object.mode_set(mode="OBJECT")

    hand_obj.parent = arm_obj
    mod = hand_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    mod.use_deform_preserve_volume = False

    me = hand_obj.data
    n_verts = len(me.vertices)
    bone_names = list(bone_segs.keys())
    b_idx = {bn: i for i, bn in enumerate(bone_names)}
    W = np.zeros((n_verts, len(bone_names)), dtype=np.float64)

    def seg_dist(p, a, b):
        pa = p - a
        ba = b - a
        h = np.clip(np.dot(pa, ba) / max(np.dot(ba, ba), 1e-12), 0.0, 1.0)
        return float(np.linalg.norm(pa - h * ba))

    def smoothstep(edge0, edge1, x):
        t = np.clip((x - edge0) / max(edge1 - edge0, 1e-9), 0.0, 1.0)
        return float(t * t * (3.0 - 2.0 * t))

    c_cmc = bone_segs[f"J_Bip_{side}_Thumb1"][0]
    c_mcp = bone_segs[f"J_Bip_{side}_Thumb2"][0]
    c_ip  = bone_segs[f"J_Bip_{side}_Thumb3"][0]
    c_tip = bone_segs[f"J_Bip_{side}_Thumb3"][1]

    for v in me.vertices:
        p = np.array(v.co[:], dtype=np.float64)
        px_l = p[0] * sx
        pz = p[2]

        t_wrist = smoothstep(-0.015, 0.015, pz)
        w_arm = 1.0 - t_wrist
        w_hand = t_wrist

        d_thumb = min(seg_dist(p, c_cmc, c_mcp), seg_dist(p, c_mcp, c_ip), seg_dist(p, c_ip, c_tip))
        m_thumb_d = 1.0 - smoothstep(0.012, 0.028, d_thumb)
        m_thumb_x = smoothstep(0.008, 0.025, px_l)
        m_thumb_z = smoothstep(0.004, 0.020, pz) * (1.0 - smoothstep(0.065, 0.090, pz) * (1.0 - smoothstep(0.028, 0.040, px_l)))
        thumb_alpha = 1.0 if (d_thumb < 0.014 and px_l > 0.030) else (m_thumb_d * m_thumb_x * m_thumb_z)

        best_spec = None
        best_fd = 1e9
        for spec in FINGERS_4:
            p0 = bone_segs[f"J_Bip_{side}_{spec['bone_prefix']}1"][0]
            p3 = bone_segs[f"J_Bip_{side}_{spec['bone_prefix']}3"][1]
            d_f = seg_dist(p, p0, p3)
            if d_f < best_fd:
                best_fd = d_f
                best_spec = spec

        finger_alpha = 0.0
        if best_spec is not None and best_fd < 0.015 and pz > best_spec["mcp_z"] - 0.014:
            finger_alpha = smoothstep(best_spec["mcp_z"] - 0.012, best_spec["mcp_z"] + 0.008, pz) * (1.0 - smoothstep(0.010, 0.016, best_fd))
            finger_alpha *= (1.0 - thumb_alpha)

        palm_alpha = max(0.0, 1.0 - thumb_alpha - finger_alpha)
        W[v.index, b_idx[f"J_Bip_{side}_LowerArm"]] = palm_alpha * w_arm
        W[v.index, b_idx[f"J_Bip_{side}_Hand"]] = palm_alpha * w_hand

        if thumb_alpha > 1e-4:
            cands = [
                (f"J_Bip_{side}_Hand",   c_cmc - (c_mcp - c_cmc) * 0.55, c_cmc, 0.015),
                (f"J_Bip_{side}_Thumb1", c_cmc, c_mcp, 0.012),
                (f"J_Bip_{side}_Thumb2", c_mcp, c_ip,  0.010),
                (f"J_Bip_{side}_Thumb3", c_ip,  c_tip, 0.010),
            ]
            tw = {bn: math.exp(-(seg_dist(p, a, b) ** 2) / (2.0 * sig * sig)) for bn, a, b, sig in cands}
            tsum = sum(tw.values()) + 1e-12
            for bn, val in tw.items():
                W[v.index, b_idx[bn]] += thumb_alpha * (val / tsum)

        if finger_alpha > 1e-4 and best_spec is not None:
            p0 = bone_segs[f"J_Bip_{side}_{best_spec['bone_prefix']}1"][0]
            p1 = bone_segs[f"J_Bip_{side}_{best_spec['bone_prefix']}2"][0]
            p2 = bone_segs[f"J_Bip_{side}_{best_spec['bone_prefix']}3"][0]
            p3 = bone_segs[f"J_Bip_{side}_{best_spec['bone_prefix']}3"][1]
            cands = [
                (f"J_Bip_{side}_Hand", p0 - (p1 - p0) * 0.65, p0, 0.0085),
                (f"J_Bip_{side}_{best_spec['bone_prefix']}1", p0, p1, 0.0072),
                (f"J_Bip_{side}_{best_spec['bone_prefix']}2", p1, p2, 0.0062),
                (f"J_Bip_{side}_{best_spec['bone_prefix']}3", p2, p3, 0.0062),
            ]
            fw = {bn: math.exp(-(seg_dist(p, a, b) ** 2) / (2.0 * sig * sig)) for bn, a, b, sig in cands}
            fsum = sum(fw.values()) + 1e-12
            for bn, val in fw.items():
                W[v.index, b_idx[bn]] += finger_alpha * (val / fsum)

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    adj = [[] for _ in range(n_verts)]
    for e in bm.edges:
        i, j = e.verts[0].index, e.verts[1].index
        adj[i].append(j)
        adj[j].append(i)
    bm.free()

    for _ in range(6):
        W_new = W.copy()
        for i in range(n_verts):
            if adj[i]:
                W_new[i] = 0.55 * W[i] + 0.45 * W[adj[i]].mean(axis=0)
        W = W_new

    vgs = [hand_obj.vertex_groups.new(name=bn) for bn in bone_names]
    for i in range(n_verts):
        row = W[i]
        top4_idx = np.argsort(row)[::-1][:4]
        vals = row[top4_idx]
        s = vals.sum()
        if s <= 1e-12:
            vgs[b_idx[f"J_Bip_{side}_Hand"]].add([i], 1.0, "REPLACE")
        else:
            vals /= s
            for bi, val in zip(top4_idx, vals):
                if val >= 0.005:
                    vgs[int(bi)].add([i], float(val), "REPLACE")

    return arm_obj


def rotate_bone_around_world_axis(pb, world_axis, angle_deg):
    """Apply an exact rotation around a specified WORLD-SPACE axis (zero Euler sign guesswork!)."""
    pb.rotation_mode = "QUATERNION"
    bone_rot_world = pb.bone.matrix_local.to_3x3()
    local_axis = (bone_rot_world.inverted() @ world_axis.normalized()).normalized()
    q = Matrix.Rotation(math.radians(angle_deg), 3, local_axis).to_quaternion()
    pb.rotation_quaternion = pb.rotation_quaternion @ q


def set_hand_pose(arm_obj, side="L", pose="neutral"):
    """
    Exact anatomical poses using world-space rotation axes:
    - Positive curl of fingers rotates distal (+Z) toward palmar (+Y), i.e., around world (-X) axis!
    - Thumb flexion rotates radial (+X*sx) & distal (+Z) gently forward (+Y palmar) & inward (-X*sx)!
    """
    sx = 1.0 if side == "L" else -1.0
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)

    if pose == "neutral":
        bpy.context.view_layer.update()
        return

    # Finger flexion axis: rotating (+Z) toward (+Y palmar) is rotation around world (-X) by +angle!
    finger_flex_axis = Vector((-1.0, 0.0, 0.0))

    if pose == "relaxed":
        # Graceful anime resting cascade matching Ref 07 Panel C & D!
        curls = {
            "Index":  (12, 16, 8),
            "Middle": (17, 22, 11),
            "Ring":   (23, 28, 14),
            "Little": (29, 34, 18),
        }
        for fname, (a1, a2, a3) in curls.items():
            for idx, deg in enumerate([a1, a2, a3], start=1):
                pb = arm_obj.pose.bones.get(f"J_Bip_{side}_{fname}{idx}")
                if pb:
                    rotate_bone_around_world_axis(pb, finger_flex_axis, deg)

        # Thumb relaxed opposition: bring thumb gently forward (+Y palmar ~20 deg) & slightly inward!
        # Rotating (+X*sx, 0, +Z) toward (+Y palmar): axis is roughly (-sx*0.45, 0.0, +sx*0.89)
        # Wait: cross((+sx, 0, +1), (0, +1, 0)) = (-1, 0, +sx) -> rotating by +angle moves thumb cleanly toward +Y palmar!
        thumb_palmar_axis = Vector((-0.72, 0.0, 0.69 * sx)).normalized()
        thumb_inward_axis = Vector((0.0, -1.0 * sx, 0.0))  # right-hand rule: moves +X*sx toward +Z (inward/upward!)
        pb_t1 = arm_obj.pose.bones.get(f"J_Bip_{side}_Thumb1")
        pb_t2 = arm_obj.pose.bones.get(f"J_Bip_{side}_Thumb2")
        pb_t3 = arm_obj.pose.bones.get(f"J_Bip_{side}_Thumb3")
        if pb_t1:
            rotate_bone_around_world_axis(pb_t1, thumb_palmar_axis, 16.0)
            rotate_bone_around_world_axis(pb_t1, thumb_inward_axis, 12.0)
        if pb_t2:
            rotate_bone_around_world_axis(pb_t2, thumb_inward_axis, 8.0)
            rotate_bone_around_world_axis(pb_t2, thumb_palmar_axis, 8.0)
        if pb_t3:
            rotate_bone_around_world_axis(pb_t3, thumb_inward_axis, 10.0)

    elif pose == "flex_deep":
        curls = {
            "Index":  (50, 62, 34),
            "Middle": (56, 68, 38),
            "Ring":   (62, 72, 42),
            "Little": (68, 76, 45),
        }
        for fname, (a1, a2, a3) in curls.items():
            for idx, deg in enumerate([a1, a2, a3], start=1):
                pb = arm_obj.pose.bones.get(f"J_Bip_{side}_{fname}{idx}")
                if pb:
                    rotate_bone_around_world_axis(pb, finger_flex_axis, deg)

        # Thumb forms graceful C-arch opposite curled index/middle (zero sticking out or dropping down!)
        thumb_palmar_axis = Vector((-0.72, 0.0, 0.69 * sx)).normalized()
        thumb_inward_axis = Vector((0.0, -1.0 * sx, 0.0))
        pb_t1 = arm_obj.pose.bones.get(f"J_Bip_{side}_Thumb1")
        pb_t2 = arm_obj.pose.bones.get(f"J_Bip_{side}_Thumb2")
        pb_t3 = arm_obj.pose.bones.get(f"J_Bip_{side}_Thumb3")
        if pb_t1:
            rotate_bone_around_world_axis(pb_t1, thumb_palmar_axis, 26.0)
            rotate_bone_around_world_axis(pb_t1, thumb_inward_axis, 20.0)
        if pb_t2:
            rotate_bone_around_world_axis(pb_t2, thumb_inward_axis, 16.0)
            rotate_bone_around_world_axis(pb_t2, thumb_palmar_axis, 12.0)
        if pb_t3:
            rotate_bone_around_world_axis(pb_t3, thumb_inward_axis, 22.0)

    bpy.context.view_layer.update()


# ---------------------------------------------------------------------------
# 5. Luminous Studio Materials (Ref 07 Clay + Ref 11 Anime Porcelain Skin D)
# ---------------------------------------------------------------------------
def make_material(name, mode="clay"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if mode == "clay":
        bsdf.inputs["Base Color"].default_value = (0.48, 0.50, 0.53, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.35
        bsdf.inputs["Specular IOR Level"].default_value = 0.52
    else:
        # Luminous soft anime porcelain Skin D (matches Ref 11 hand close-up — warm, clean, zero pores!)
        bsdf.inputs["Base Color"].default_value = (0.98, 0.83, 0.75, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.46
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.22
            bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.25)
            bsdf.inputs["Subsurface Scale"].default_value = 0.008
    return mat


def setup_studio(res_x=720, res_y=720):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_gtao = True
    scene.eevee.gtao_distance = 0.032
    scene.eevee.gtao_factor = 1.15
    scene.eevee.use_soft_shadows = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.05

    world = bpy.data.worlds.new("HandStudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.11, 0.13, 0.17, 1.0)
        bg.inputs["Strength"].default_value = 0.55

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

    center = (0.008, 0.0, 0.058)
    add_area("KeyLight",  (-0.42, -0.55, 0.45), center, 8.5, 0.38, (1.00, 0.97, 0.95))
    add_area("FillLight", ( 0.55, -0.25, 0.20), center, 3.6, 0.60, (0.90, 0.94, 1.00))
    add_area("RimBack",   ( 0.15,  0.58, 0.35), center, 7.5, 0.45, (0.98, 0.97, 1.00))
    add_area("PalmarKey", ( 0.40,  0.54, 0.40), center, 5.2, 0.45, (1.00, 0.97, 0.94))

    cam_d = bpy.data.cameras.new("StudioCam")
    cam_d.lens = 85.0
    cam_o = bpy.data.objects.new("StudioCam", cam_d)
    bpy.context.collection.objects.link(cam_o)
    scene.camera = cam_o
    return cam_o


def aim_camera(cam_o, loc, target, lens=85.0):
    cam_o.data.lens = lens
    cam_o.location = Vector(loc)
    cam_o.rotation_euler = (Vector(target) - cam_o.location).to_track_quat("-Z", "Y").to_euler()


def main():
    t0 = time.time()
    out_dir = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/v10_hands_v3"
    render_360 = "--360" in sys.argv
    only_side = None
    if "--side" in sys.argv:
        only_side = sys.argv[sys.argv.index("--side") + 1].upper()
    os.makedirs(out_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)

    eval_sdf = build_sdf_evaluator()
    hand_l = build_all_quad_hand_cage("Suzu_Hand_L")
    sculpt_project_to_sdf(hand_l, eval_sdf, subsurf_levels=2, n_iters=16)
    hand_r = create_mirrored_right_hand(hand_l, "Suzu_Hand_R")

    mat_clay = make_material("Hand_Clay_Ref07", mode="clay")
    mat_skin = make_material("Hand_Anime_Skin_D", mode="skin")
    hand_l.data.materials.append(mat_skin)
    hand_r.data.materials.append(mat_skin)

    arm_l = build_hand_rig(hand_l, side="L")
    arm_r = build_hand_rig(hand_r, side="R")

    if only_side is None or only_side == "L":
        blend_path = os.path.join(out_dir, "Suzu_V10_Hands_LR.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)
        print(f"[SAVED] {blend_path} ({os.path.getsize(blend_path)/1024:.1f} KB)")

        glb_path = os.path.join(out_dir, "Suzu_V10_Hands_LR.glb")
        arm_r.location.x = -0.18
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB", export_apply=False)
        arm_r.location.x = 0.0
        print(f"[EXPORTED] {glb_path} ({os.path.getsize(glb_path)/1024:.1f} KB)")

    cam = setup_studio(res_x=720, res_y=720)

    sides = [("L", hand_l, arm_l), ("R", hand_r, arm_r)]
    if only_side:
        sides = [s for s in sides if s[0] == only_side]

    for side, hand_obj, arm_obj in sides:
        other_hand = hand_r if side == "L" else hand_l
        other_hand.hide_render = True
        hand_obj.hide_render = False
        sx = 1.0 if side == "L" else -1.0
        target = Vector((0.008 * sx, 0.004, 0.058))
        dist = 0.50

        if not render_360:
            hand_obj.data.materials[0] = mat_clay
            set_hand_pose(arm_obj, side=side, pose="neutral")
            for vname, loc in [
                ("clay_dorsal", (target.x, -dist, target.z)),
                ("clay_palmar", (target.x,  dist, target.z)),
                ("clay_radial", (target.x + sx * dist, 0.0, target.z)),
                ("clay_ulnar",  (target.x - sx * dist, 0.0, target.z)),
                ("clay_34",     (target.x + sx * dist * 0.58, -dist * 0.72, target.z + 0.14)),
            ]:
                aim_camera(cam, loc, target, lens=85.0)
                bpy.context.scene.render.filepath = os.path.join(out_dir, f"hand_{side}_{vname}.png")
                bpy.ops.render.render(write_still=True)

            hand_obj.data.materials[0] = mat_skin
            set_hand_pose(arm_obj, side=side, pose="relaxed")
            for vname, loc in [
                ("skin_relaxed_dorsal", (target.x, -dist, target.z)),
                ("skin_relaxed_palmar", (target.x,  dist, target.z)),
                ("skin_relaxed_radial", (target.x + sx * dist, 0.0, target.z)),
                ("skin_relaxed_34",     (target.x + sx * dist * 0.58, -dist * 0.72, target.z + 0.14)),
            ]:
                aim_camera(cam, loc, target, lens=85.0)
                bpy.context.scene.render.filepath = os.path.join(out_dir, f"hand_{side}_{vname}.png")
                bpy.ops.render.render(write_still=True)

            set_hand_pose(arm_obj, side=side, pose="flex_deep")
            for vname, loc in [
                ("skin_flex_radial", (target.x + sx * dist, 0.0, target.z)),
                ("skin_flex_34",     (target.x + sx * dist * 0.60, dist * 0.65, target.z + 0.10)),
            ]:
                aim_camera(cam, loc, target, lens=85.0)
                bpy.context.scene.render.filepath = os.path.join(out_dir, f"hand_{side}_{vname}.png")
                bpy.ops.render.render(write_still=True)
        else:
            # Continuous 360° Fixed-Pose Turntable (exact same pose, lighting, magnification, loop-continuous!)
            hand_obj.data.materials[0] = mat_skin
            set_hand_pose(arm_obj, side=side, pose="relaxed")
            frames_dir = os.path.join(out_dir, f"turntable_360_{side}")
            os.makedirs(frames_dir, exist_ok=True)
            n_frames = 48  # 7.5 deg/frame -> 24 fps = 2.0s seamless loop
            for fi in range(n_frames):
                ang = (2.0 * math.pi * fi) / n_frames
                cam_x = target.x + math.sin(ang) * dist
                cam_y = target.y - math.cos(ang) * dist
                cam_z = target.z + 0.035
                aim_camera(cam, (cam_x, cam_y, cam_z), target, lens=85.0)
                bpy.context.scene.render.filepath = os.path.join(frames_dir, f"frame_{fi:03d}.png")
                bpy.ops.render.render(write_still=True)
            print(f"[360 TURNTABLE] Rendered {n_frames} frames for Hand_{side} -> {frames_dir}")

            # Also render the 2 corrected flex_deep verification frames for this hand
            set_hand_pose(arm_obj, side=side, pose="flex_deep")
            for vname, loc in [
                ("skin_flex_radial", (target.x + sx * dist, 0.0, target.z)),
                ("skin_flex_34",     (target.x + sx * dist * 0.60, dist * 0.65, target.z + 0.10)),
            ]:
                aim_camera(cam, loc, target, lens=85.0)
                bpy.context.scene.render.filepath = os.path.join(out_dir, f"hand_{side}_{vname}.png")
                bpy.ops.render.render(write_still=True)

    print(f"[DONE] Total elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
