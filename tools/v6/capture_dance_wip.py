#!/usr/bin/env python3
"""Round 26.5 still-only Stage 4A handoff; eight poses plus two synchronous reviews."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from capture_dance_media import (FPS, FONT, FONT_B, VIEWS, FINAL_CLIP, atomic_json,
    check, check_raw, figure_bounds, font, joint_match, read_manifest, sha, snapshot_source)

POSE_BOARD="dance_peak_scout_v2.jpg"
ANGLE_BOARD="dance_4view_check.jpg"
GRID_NAMES=("正面 0°","左斜 45°","左侧 90°","背面 180°")
ANGLE=dict(zip(VIEWS,GRID_NAMES))
BG=(242,239,246);INK=(42,32,54);HINT=(88,72,106);STROKE=(196,182,211);LIGHT=(250,247,251)
HERO_CROP=(370,0,1550,1080)
STAMP="内部负对照 · DO NOT SUBMIT"

def put_jpg(pic,path):
    target=Path(path)
    temp=target.with_suffix('.pending.jpg')
    pic.save(temp,quality=95,subsampling=0,optimize=True)
    temp.replace(target)


def header(img,d,big,small,subtitle,internal,margin=46):
    d.text((margin,margin-8),big,font=TITLE,fill=INK)
    d.text((margin,margin+58),small,font=MED,fill=HINT)
    d.text((margin,margin+96),subtitle,font=SMALL,fill=HINT)
    d.line((margin,margin+134,img.width-margin,margin+134),fill=STROKE,width=2)
    d.text((img.width-margin,margin+56),STAMP if internal else "V6    /    STAGE 4A    /    WIP B",
           font=SMALL,fill=(128,41,61) if internal else HINT,anchor="ra")


def compose_eight(wip_root,m,mapping,path,internal):
    # Fixed landscape lens, fixed centered crop: never normalize/zoom individual pose.
    tw,th=826,756
    cols,rows=4,2;cap=116;gh=25;outer=46;head=162
    im=Image.new("RGB",(2*outer+cols*tw+(cols-1)*gh,2*outer+head+rows*(th+cap)+(rows-1)*gh+36),BG)
    g=ImageDraw.Draw(im)
    header(im,g,"星野铃  /  星光圆舞曲","八个真实舞姿 · Stage 4A 动作修正复核",
           "同一固定物理比例   /   不调镜头跟踪   /   可检查脚底、手指、发裙和反向扭腰",internal)
    proofs=[]
    for i,r in enumerate(m["peaks"]):
        frame=r["frame"];angle=r["view"];data=mapping[frame]
        wx=outer+(i%cols)*(tw+gh); wy=outer+head+(i//cols)*(th+cap+gh)
        source=data["files"]["peak_"+angle];p=check_raw(wip_root,source)
        with Image.open(p) as raw:
            raw=raw.convert("RGB")
            b=figure_bounds(np.asarray(raw.convert("L")),labels=False)
            check(b["box"] is not None and b["box"][0] >= HERO_CROP[0] and b["box"][1] >= HERO_CROP[1]
                  and b["box"][2] < HERO_CROP[2] and b["box"][3] < HERO_CROP[3],
                  f"fixed hero crop does not keep pose f{frame} ({b})")
            photo=raw.crop(HERO_CROP).resize((tw,th),Image.Resampling.LANCZOS)
        im.paste(photo,(wx,wy))
        g.rectangle((wx,wy,wx+tw-1,wy+th+cap-1),outline=STROKE,width=2)
        g.text((wx+14,wy+th+8),r["title"],font=MED,fill=INK)
        g.text((wx+14,wy+th+47),
               f"Blender F{frame+1:03d}  ·  {frame/FPS:05.2f}s  ·  {ANGLE[angle]}  ·  GLB f{frame:03d}",
               font=SMALL,fill=HINT)
        note=r.get("note","")
        check(g.textlength(note,font=NOTE)<tw-22,f"pose note does not fit: {note}")
        g.text((wx+14,wy+th+80),note,font=NOTE,fill=HINT)
        ymin,ymax=b["box"][1],b["box"][3]
        proofs.append({**r,"native_blender_frame":data["native_blender_frame"],
            "source_pose_fingerprint":data["scene_pose_digest"],"actual_from_1080p_raw_sha256":source["sha256"],
            "silhouette_dark_edge_framing_proxy":{"bbox_ltrb_native_px":b["box"],"figure_height_percent":100*(ymax-ymin+1)/1080,
                "head_margin_percent":100*ymin/1080,"toe_margin_percent":100*(1079-ymax)/1080},
            "source_crop_ltrb":list(HERO_CROP),"panel_photo_xywh":[wx,wy,tw,th]})
    g.text((outer,im.height-outer-21),"脚底阴影由同一原生模型投射；画面无剪贴关节、无逐姿势平移。",font=SMALL,fill=HINT)
    put_jpg(im,path)
    return {"file":path.name,"sha256":sha(path),"size":list(im.size),"panels":proofs}


def compose_angles(wip_root,m,mapping,path,internal):
    width=1936; outer=46;head=156;ph=1160;gap=32
    im=Image.new("RGB",(width+outer*2,2*outer+head+ph*2+gap+34),BG)
    g=ImageDraw.Draw(im)
    header(im,g,"同步四视角  /  两个高难瞬间","正面 · 左斜 45° · 左侧 90° · 背面 180°",
           "每组四格来源为同一骨骼求值 / 1⁄30 秒时码；固定正交机位与尺度，无重排。",internal)
    proofs=[]
    for i,r in enumerate(m["synchronized_wip_check_frames"]):
        f=r["frame"]; sample=mapping[f]
        y=outer+head+i*(ph+gap); x=outer+(width-1920)//2
        source=sample["files"]["multi"];p=check_raw(wip_root,source)
        g.text((x,y),f"{i+1:02d}   {r['title']}  ·  Blender F{f+1:03d}  ·  {f/FPS:05.2f}s",font=MED,fill=INK)
        g.text((x,y+44),r.get("note",""),font=SMALL,fill=HINT)
        photo=(x,y+77)
        with Image.open(p) as real:
            im.paste(real.convert("RGB"),photo)
        for t,name in enumerate(GRID_NAMES):
            ax=photo[0]+(t%2)*960; ay=photo[1]+(t//2)*540
            g.rounded_rectangle((ax+20,ay+19,ax+177,ay+59),radius=10,fill=(58,46,73))
            g.text((ax+32,ay+24),name,font=NOTE,fill=LIGHT)
        g.rectangle((photo[0],photo[1],photo[0]+1919,photo[1]+1079),outline=STROKE,width=2)
        g.line((photo[0],photo[1]+540,photo[0]+1920,photo[1]+540),fill=STROKE,width=2)
        g.line((photo[0]+960,photo[1],photo[0]+960,photo[1]+1080),fill=STROKE,width=2)
        proofs.append({**r,"native_blender_frame":sample["native_blender_frame"],
                       "source_mixer_time":sample["actual_mixer_time"],"one_shared_pose_fingerprint":sample["scene_pose_digest"],
                       "actual_mosaic_raw_sha256":source["sha256"],"four_angles":list(VIEWS),
                       "source_photo_pixels":[1920,1080],"left_top_content_px":list(photo)})
    g.text((outer,im.height-outer-20),"锁定摄影棚机位，不用人物旋转替换四个电影机位置。",font=SMALL,fill=HINT)
    put_jpg(im,path)
    return {"file":path.name,"sha256":sha(path),"size":list(im.size),"panels":proofs}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for a in ('capture','source-glb','source-blend','native-witness','out'):
        ap.add_argument('--'+a,required=True,type=Path)
    ap.add_argument('--internal-negative-control',action='store_true')
    a=ap.parse_args()
    global TITLE,MED,SMALL,NOTE
    TITLE=font(FONT_B,54);MED=font(FONT,35);SMALL=font(FONT,25);NOTE=font(FONT,24)
    if a.internal_negative_control:
        check("internal" in a.out.as_posix(), "negative control may only write in a path marked internal")
    m=read_manifest(a.capture,accept_wip=True)
    check(m["nonfinal_wip"] and m["sampling"]["wip"]=="r26_5" and len(m["peaks"])==8 and
          len(m["synchronized_wip_check_frames"])==2 and not m["nonfinal_fixture"],
          "WIP may contain only the eight poses and two synchronous grids")
    snapshot_source(m,a.source_glb)
    linked=sha(a.source_blend)
    native=json.loads(a.native_witness.read_text())
    check(native["schema"]=="suzu_v6_gate4a_blender_joint_witness_v1" and native["blend_sha256"]==linked
          and native["animation"]==FINAL_CLIP and native["fps"]==FPS,"not the matching native witness")
    mapping={r["frame"]:r for r in m["samples"]}
    bind=joint_match(m["samples"],[native["samples"][f] for f in m["frames_sampled"]])
    check(bind["max_joint_error_mm"]<.75 and bind["max_morph_weight_error"]<.0008,
          f"wrong native vs portable pose or morph at sampled frame: {bind}")
    a.out.mkdir(parents=True,exist_ok=True)
    p=compose_eight(a.capture.parent,m,mapping,a.out/POSE_BOARD,a.internal_negative_control)
    f=compose_angles(a.capture.parent,m,mapping,a.out/ANGLE_BOARD,a.internal_negative_control)
    atomic_json(a.out/"render_manifest.json",
        {"schema":"suzu_v6_gate4a_round26_5_wip_boards_v1","nonfinal_stage4a_stills_only":True,
         "internal_negative_control":a.internal_negative_control,"no_videos":True,"stage4_b_not_started":True,
         "approved_reference_scope":"Round 26.5 poses only; requires reviewer authorization before any 30fps delivery",
         "glb_source_sha256":m["source"]["sha256"],"blend_source_sha256":linked,
         "capture_manifest_sha256":sha(a.capture),"native_witness_sha256":sha(a.native_witness),
         "same_source_native_vs_portable":bind,
         "stage":m["workers"][0]["info"]["stage"],"actual_glb_body_motion":m["workers"][0]["info"]["physical_motion"],
         "photo_outputs":[p,f]})
    print(json.dumps({k:v for k,v in ((POSE_BOARD,p["sha256"]),(ANGLE_BOARD,f["sha256"]))}),flush=True)

if __name__=="__main__":main()
