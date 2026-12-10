#!/usr/bin/env python3
"""Compose Milestone 4 MP4 videos, 300% shoe-ground / hand-skirt / Physics OFF vs ON / 360 strips, and run automated anti-jitter scan."""
import json
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw


def compute_image_centroid_x(img_path):
    im = np.asarray(Image.open(img_path).convert("RGB"), dtype=np.float32)
    bg = im[:12, :12].mean(axis=(0, 1))
    diff = np.linalg.norm(im - bg, axis=2)
    mask = diff > 22.0
    if not np.any(mask):
        return 0.0
    return float(np.where(mask)[1].mean())


def main():
    out_dir = os.path.abspath(sys.argv[1])
    with open(os.path.join(out_dir, "_m4_kin_phys_cache.json"), "r", encoding="utf-8") as mf:
        cache = json.load(mf)
    kin_log = cache["kin_log"]
    phys_log = cache["phys_log"]
    N_FRAMES = len(kin_log)
    shoe_frames = [4, 10, 16, 22, 30, 42]
    hand_frames = [28, 32, 36, 40, 44, 47]

    os.makedirs(os.path.join(out_dir, "frames_split"), exist_ok=True)
    centroids_on = []
    for f in range(N_FRAMES):
        p_off = os.path.join(out_dir, "frames_off", f"f_{f:03d}.png")
        p_on  = os.path.join(out_dir, "frames_on",  f"f_{f:03d}.png")
        centroids_on.append(compute_image_centroid_x(p_on))
        im_off = Image.open(p_off).convert("RGB")
        im_on  = Image.open(p_on).convert("RGB")
        W, H = im_off.size
        comp = Image.new("RGB", (W * 2 + 4, H), (20, 22, 28))
        comp.paste(im_off, (0, 0))
        comp.paste(im_on, (W + 4, 0))
        d = ImageDraw.Draw(comp)
        d.rectangle([0, 0, 210, 28], fill=(16, 18, 26))
        d.text((10, 7), f"PHYSICS OFF  f={f:02d}", fill=(255, 195, 175))
        d.rectangle([W + 4, 0, W + 260, 28], fill=(16, 18, 26))
        d.text((W + 14, 7), f"PHYSICS ON   f={f:02d}  y={kin_log[f]['y_pos']:+.2f}m", fill=(170, 245, 200))
        comp.save(os.path.join(out_dir, "frames_split", f"s_{f:03d}.png"))

    # Anti-jitter check on settled stance frames (32..47)
    settled_c = np.array(centroids_on[32:47], dtype=np.float64)
    ddx_settled = np.abs(np.diff(settled_c, n=2))
    max_ddx_settled = float(ddx_settled.max()) if len(ddx_settled) else 0.0

    max_ground_err_mm = max(abs(min(k["zl_min"], k["zr_min"])) * 1000.0 for k in kin_log)
    settled_heel_mm = max(max(abs(k["zl_heel"]), abs(k["zr_heel"])) * 1000.0 for k in kin_log[30:])
    settled_fore_mm = max(max(abs(k["zl_fore"]), abs(k["zr_fore"])) * 1000.0 for k in kin_log[30:])

    mp4_phys = os.path.join(out_dir, "Suzu_V10_RunStop_Phys_OFF_vs_ON.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "24",
        "-i", os.path.join(out_dir, "frames_split", "s_%03d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
        mp4_phys
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    mp4_360 = os.path.join(out_dir, "Suzu_V10_Clothed_360_720p24.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-framerate", "24",
        "-i", os.path.join(out_dir, "frames_360", "t_%03d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
        mp4_360
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 1. Physics OFF vs ON 6-keyframe strip
    key_fs = [4, 12, 20, 28, 36, 44]
    pw, ph = 520, 342
    sh_phys = Image.new("RGB", (pw * 3, ph * 2), (18, 20, 26))
    for i, kf in enumerate(key_fs):
        im = Image.open(os.path.join(out_dir, "frames_split", f"s_{kf:03d}.png")).resize((pw, ph), Image.LANCZOS)
        r, c = divmod(i, 3)
        sh_phys.paste(im, (c * pw, r * ph))
    sh_phys.save(os.path.join(out_dir, "strip_phys_off_vs_on.jpg"), quality=92)

    # 2. 300% Tracked Shoe-Ground Contact Strip
    sh_shoe = Image.new("RGB", (480 * 3, 480 * 2), (18, 20, 26))
    d_s = ImageDraw.Draw(sh_shoe)
    for i, kf in enumerate(shoe_frames):
        fp = os.path.join(out_dir, "frames_shoe", f"shoe_f{kf:02d}.png")
        kinfo = kin_log[kf]
        im = Image.open(fp).convert("RGB").resize((480, 480), Image.LANCZOS)
        r, c = divmod(i, 3)
        sh_shoe.paste(im, (c * 480, r * 480))
        d_s.rectangle([c * 480, r * 480, c * 480 + 380, r * 480 + 28], fill=(16, 18, 26))
        d_s.text((c * 480 + 8, r * 480 + 7),
                 f"f={kf:02d} zMin={min(kinfo['zl_min'], kinfo['zr_min'])*1000:+.1f}mm heelL={kinfo['zl_heel']*1000:+.1f}mm",
                 fill=(235, 242, 255))
    sh_shoe.save(os.path.join(out_dir, "strip_shoe_ground_300pct.jpg"), quality=92)

    # 3. Hand-to-Skirt Local Contact Strip
    sh_hand = Image.new("RGB", (480 * 3, 480 * 2), (18, 20, 26))
    d_h = ImageDraw.Draw(sh_hand)
    for i, kf in enumerate(hand_frames):
        fp = os.path.join(out_dir, "frames_hand", f"hand_f{kf:02d}.png")
        im = Image.open(fp).convert("RGB").resize((480, 480), Image.LANCZOS)
        r, c = divmod(i, 3)
        sh_hand.paste(im, (c * 480, r * 480))
        d_h.rectangle([c * 480, r * 480, c * 480 + 330, r * 480 + 28], fill=(16, 18, 26))
        d_h.text((c * 480 + 8, r * 480 + 7),
                 f"f={kf:02d} Skirt_R_2={phys_log[kf]['skirt_R_2_deg']:+.1f} deg",
                 fill=(235, 242, 255))
    sh_hand.save(os.path.join(out_dir, "strip_hand_skirt_contact.jpg"), quality=92)

    # 4. Clothed 360° 12-angle Strip
    sh_360 = Image.new("RGB", (300 * 6, 400 * 2), (18, 20, 26))
    d_3 = ImageDraw.Draw(sh_360)
    for i in range(12):
        idx = i * 3
        im = Image.open(os.path.join(out_dir, "frames_360", f"t_{idx:03d}.png")).convert("RGB").resize((300, 400), Image.LANCZOS)
        r, c = divmod(i, 6)
        sh_360.paste(im, (c * 300, r * 400))
        d_3.rectangle([c * 300, r * 400, c * 300 + 84, r * 400 + 24], fill=(16, 18, 26))
        d_3.text((c * 300 + 8, r * 400 + 5), f"{idx * 10:3d} deg", fill=(235, 242, 255))
    sh_360.save(os.path.join(out_dir, "strip_clothed_360.jpg"), quality=92)

    report = {
        "frames": N_FRAMES,
        "fps": 24,
        "world_y_travel_m": round(kin_log[-1]["y_pos"] - kin_log[0]["y_pos"], 3),
        "max_ground_error_mm": round(max_ground_err_mm, 3),
        "settled_heel_z_mm": round(settled_heel_mm, 3),
        "settled_forefoot_z_mm": round(settled_fore_mm, 3),
        "settled_max_centroid_ddx_px": round(max_ddx_settled, 3),
        "max_hand_skirt_deflect_deg": round(min(p["skirt_R_2_deg"] for p in phys_log[28:]), 2),
        "max_hair_trail_deg": round(max(p["hair_pony_3_deg"] for p in phys_log), 2),
    }
    with open(os.path.join(out_dir, "m4_motion_qa_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("[M4 COMPOSE REPORT]", json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
