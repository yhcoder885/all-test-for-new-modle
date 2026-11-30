#!/usr/bin/env python3
"""Encode and independently audit Suzu Gate 4A's frame-exact native captures."""
import argparse
import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path
from struct import unpack
import subprocess as sp
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
VIEWS = ("front", "left45", "left90", "back")
FINAL_CLIP = "Suzu V6 | Starlight Step"
FONT = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
FONT_B = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
FONT_LATIN = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
ENCODER_NAMING = ("front", "multiangle")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def atomic_json(out, value):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".partial")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)


def exact_pts(tick_pts, tb, count):
    return (len(tick_pts) == count
            and all(Fraction(t) * tb == Fraction(i, FPS) for i, t in enumerate(tick_pts)))


def mp4_top_atoms(path):
    atoms = []
    pos = 0
    with Path(path).open("rb") as file:
        total = os.fstat(file.fileno()).st_size
        while pos < total:
            check(total - pos >= 8, f"truncated MP4 box header at {pos}")
            file.seek(pos)
            n, typ = unpack(">I4s", file.read(8))
            minimum = 8
            if n == 1:
                check(total - pos >= 16, f"truncated large box at {pos}")
                n, = unpack(">Q", file.read(8))
                minimum = 16
            elif n == 0:
                n = total - pos
            check(minimum <= n <= total - pos, f"truncated or invalid box {typ!r} at {pos}")
            atoms.append({"atom": typ.decode("ascii"), "offset": pos, "bytes": n})
            pos += n
    names = [a["atom"] for a in atoms]
    fast = all(names.count(n) == 1 for n in ("ftyp", "moov", "mdat")) and (
        names[0] == "ftyp" and names.index("moov") < names.index("mdat"))
    return {"faststart": fast, "top_level_atoms": atoms}


def fig_mask(im, delta=22, labels=False):
    # Corner reference avoids confusing palette RGB with output-range conversion.
    bg = int(np.median(im[:min(7, im.shape[0]), -min(7, im.shape[1]):]))
    mask = np.abs(im.astype(np.int16) - bg) >= delta
    if labels:
        h, w = im.shape
        mask[:max(1, int(0.116*h)), :max(1,int(0.177*w))] = False
        # Fixed grid rules are exactly on tile edges, never on body.
        mask[:2, :] = mask[-2:, :] = mask[:, :2] = mask[:, -2:] = False
    return mask


def figure_bounds(im, labels=False):
    h, w = im.shape
    mask = fig_mask(im, labels=labels)
    ys, xs = np.where(mask)
    if not len(xs):
        return {"pixels": 0, "box": None, "min_border": -1, "border_ltrb": None}
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    margins = [x0, y0, w-1-x1, h-1-y1]
    return {"pixels": len(xs), "box": [x0,y0,x1,y1], "min_border": min(margins),
            "border_ltrb": margins}


def aggregate(data):
    return {k: (None if not len(data) else float(f(data))) for k, f in (
        ("min", np.min), ("median", np.median), ("max", np.max))}


def sync_robustness(front, quad, border=(8, 10, 8, 8)):
    check(len(front) == len(quad) and len(front)>1,"need >1 paired views")
    front, quad = np.stack(front).astype(np.int16), np.stack(quad).astype(np.int16)
    check(front.shape == quad.shape,"comparison shape mismatch")
    l,t,r,b = border
    def mae(a,bp):
        m = (np.abs(a-a[1,-3])>=17) | (np.abs(bp-bp[1,-3])>=17)
        m[:t,:]=False
        if b: m[-b:,:]=False
        m[:,:l]=False
        if r: m[:,-r:]=False
        # Video audit inserts top-left label at x9…81 and y8…23
        # only on quad; scene is safe away from this region.
        h,w=m.shape
        m[:int(h*0.116),:int(w*.177)]=False
        return float(np.abs(a-bp)[m].mean()) if m.any() else float("inf")
    same=np.array([mae(a,bp) for a,bp in zip(front,quad)])
    next_=np.array([mae(a,bp) for a,bp in zip(front[:-1],quad[1:])])
    prev=np.array([mae(a,bp) for a,bp in zip(front[1:],quad[:-1])])
    def beats(candidate, true):
        eligible = np.maximum(candidate,true)>1.25
        eligible_count=int(eligible.sum())
        wins=(candidate[eligible] > true[eligible] + .045).sum()
        return {"eligible_moving_pairs":eligible_count, "same_wins":int(wins),
                "fraction":float(wins/eligible_count) if eligible_count else None}
    return {"paired_active_mae":aggregate(same), "most_different_frames":sorted(
                np.argsort(same)[-5:][::-1].astype(int).tolist(),key=lambda f:-same[f]),
            "lag_separation":{"same_beats_next":beats(next_,same[:-1]),
                              "same_beats_previous":beats(prev,same[1:]),
                              "wrong_next_active_mae":aggregate(next_),
                              "wrong_previous_active_mae":aggregate(prev)}}


def joint_match(captured, native):
    nat=list(native);got=list(captured)
    check(len(got) and len(got)==len(nat),"native/portable frame witness counts disagree")
    errors=[]; morphs=[]
    for a,b in zip(got,nat):
        check(a["frame"]==b["frame"] and a["native_blender_frame"]==b["native_blender_frame"],
              "native/portable frame witness clocks disagree")
        ja,jb=a["joint_world_blender_m"],b["joint_world_blender_m"]
        check(set(ja)==set(jb) and ja,"joint witness sets differ")
        for n in ja:
            errors.append((float(np.linalg.norm(np.subtract(ja[n],jb[n]))*1000),a["frame"],n))
        fa,fb=a["face_morph_weights"],b["face_morph_weights"]
        check(set(fa)==set(fb) and fa,"eye/mouth morph witness sets differ")
        for n in fa:morphs.append((abs(fa[n]-fb[n]),a["frame"],n))
    worst,frame,name=max(errors)
    mw,mf,mn=max(morphs)
    return {"compared_frame_count":len(nat),"joint_witnesses_per_frame":len(ja),
            "face_morphs_per_frame":len(fa),"max_joint_error_mm":worst,
            "max_joint_error_probe":{"frame":frame,"joint":name},"median_joint_error_mm":float(np.median([x[0] for x in errors])),
            "max_morph_weight_error":mw,"max_morph_error_probe":{"frame":mf,"native_morph":mn}}
def run(args, capture=False):
    return sp.run(args, check=True, stdout=sp.PIPE if capture else None)


def read_manifest(path, accept_fixture=False, only_peaks=None, accept_wip=False):
    path=Path(path)
    m=json.loads(path.read_text("utf-8"))
    check(m.get("schema")=="suzu_v6_gate4a_webgl_capture_v1" and
          m.get("fps")==FPS and tuple(m.get("output_pixels",()))==(W,H) and
          tuple(m.get("view_order",()))==VIEWS,"unexpected capture schema/cameras")
    fixture=m["nonfinal_fixture"];wip=m.get("nonfinal_wip",False)
    check(not wip or accept_wip,"still-only WIP cannot enter official video/board pipeline")
    check(not fixture or accept_fixture,"old Stage3 fixture cannot be encoded or signed as a final clip")
    count=m["declared_frames"]
    check(fixture or 420<=count<=480, "Stage4A must be 420–480 frames")
    check(m["workers"] and all(w["info"]["clip"]["name"]==(FINAL_CLIP if not fixture else
            "Suzu V5 native 11.4s performance") for w in m["workers"]),"capture clip mismatch")
    check(fixture or all(w["info"]["clip"]["first"]<1e-5 for w in m["workers"]),
          "production GLB key start not t=0")
    modes=m["sampling"]["only_peaks"]
    if only_peaks is not None:
        check(modes==only_peaks,"wrong capture type for this command")
    frames=m["frames_sampled"]
    check(frames==[r["frame"] for r in m["samples"]],"source frame manifest is incomplete or misordered")
    check(fixture or wip or modes or frames==list(range(count)),"final does not cover all contiguous source samples")
    check(all(r["source_time_fps30"]==[r["frame"],FPS] and
              r["native_blender_frame"]==m["sampling"]["native_blender_first_frame"]+r["frame"] and
              abs(r["actual_mixer_time"]-r["frame"]/FPS)<2e-5 and
              len(r["scene_pose_digest"])==64 for r in m["samples"]),"manifest fixed timing mismatch")
    return m


def check_raw(root, record):
    root=Path(root).resolve()
    path=(root/record["file"]).resolve()
    check(path.is_relative_to(root) and path.parent==root/"frames",
          "PNG path is outside the declared frames directory")
    check(path.stat().st_size==record["bytes"] and sha(path)==record["sha256"],f"stale raw capture: {path}")
    with Image.open(path) as im:
        check(im.size == (W,H), f"wrong PNG dimensions: {path}")
    return path


def snapshot_source(manifest, path):
    if path is not None:
        path=Path(path)
        check(path.stat().st_size==manifest["source"]["bytes"] and sha(path)==manifest["source"]["sha256"],
              "selected GLB doesn't match the captured source bytes")


def labels_filter(font):
    # Labels outside body area; one stationary rule between literal camera tiles.
    filt=[
        "drawbox=x=959:y=0:w=2:h=1080:color=0x8f8298@0.55:t=fill",
        "drawbox=x=0:y=539:w=1920:h=2:color=0x8f8298@0.55:t=fill",
    ]
    for x,y,s,w in (
        (18,16,"FRONT  0°",126),(978,16,"LEFT  45°",126),
        (18,556,"LEFT  90°",126),(978,556,"BACK  180°",147)):
        filt.append(f"drawbox=x={x}:y={y}:w={w}:h=36:color=0x42344e@0.86:t=fill")
        filt.append(f"drawtext=fontfile='{font}':text='{s}':x={x+10}:y={y+9}:fontcolor=white:fontsize=19")
    return filt


def mp4_path(out, fixture, role):
    return Path(out)/f"{'fixture' if fixture else 'dance'}_{role}_1080p.mp4"


def encode(args):
    capture_path=Path(args.capture)
    m=read_manifest(capture_path,args.accept_fixture,False)
    fixture=m["nonfinal_fixture"]
    snapshot_source(m,args.source_glb)
    frames=m["frames_sampled"]
    check(len(frames)>=2 and frames==list(range(frames[0],frames[-1]+1)),
          "to encode fixture, take a contiguous sample sequence")
    out=Path(args.out)
    if fixture:
        check("previews/v6_gate4" not in out.resolve().as_posix(),"fixture output cannot touch formal stage")
    check(10 <= args.crf <= 20, "CRF must be suited to QA clarity")
    for row in m["samples"]:
        check(set(row["files"]).issuperset({"front","multi"}), "missing actual view PNGs")
        for role in ("front","multi"):
            p=check_raw(capture_path.parent,row["files"][role])
            check(p.name==f"{'fixture' if fixture else 'dance'}_{role}_{row['frame']:04d}.png",
                  "frame file numbering provenance mismatch")
    out.mkdir(parents=True,exist_ok=True)
    paths=[mp4_path(out,fixture,x) for x in ENCODER_NAMING]
    for target in paths:
        check(not target.exists(),f"refusing to mix old and new capture: {target}")
    with tempfile.TemporaryDirectory(prefix=".stage4a-",dir=out) as temp:
        for role,target in zip(("front","multi"),paths):
            inp=capture_path.parent/"frames"/f"{'fixture' if fixture else 'dance'}_{role}_%04d.png"
            filters=[]
            if role=="multi":
                check(Path(args.video_font).is_file(),"missing drawtext font")
                check(not any(c in args.video_font for c in (":","'",",",";")),
                      "font path has unsupported filter punctuation")
                filters += labels_filter(args.video_font)
            filters += ["scale=in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int",
                        "format=yuv420p","setsar=1","setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"]
            run(["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-xerror",
                 "-framerate",str(FPS),"-start_number",str(frames[0]),"-i",str(inp),
                 "-map","0:v:0","-vf",",".join(filters),"-frames:v",str(len(frames)),
                 "-c:v","libx264","-preset","fast","-crf",str(args.crf),"-tune","animation",
                 "-threads","4","-profile:v","high","-pix_fmt","yuv420p","-an",
                 "-x264-params","colorprim=bt709:transfer=bt709:colormatrix=bt709",
                 "-color_range","tv","-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
                 "-map_metadata","-1","-movflags","+faststart","-y",str(Path(temp)/target.name)])
        for target in paths:
            (Path(temp)/target.name).replace(target)
    print("\n".join(f"{sha(p)}  {p}" for p in paths))


def strict_file(path, count):
    file_content=mp4_top_atoms(path); check(file_content["faststart"],f"not faststart: {path}")
    a=json.loads(run(["ffprobe","-v","error","-show_streams","-show_frames","-show_format","-of","json",str(path)],True).stdout)
    videos=[s for s in a["streams"] if s["codec_type"]=="video"]
    check(len(videos)==1 and len(a["streams"])==1,
          "exactly one video-only stream expected in this geometric audition")
    v=videos[0]
    check(v["codec_name"]=="h264" and v["profile"]=="High" and v["pix_fmt"]=="yuv420p" and
          (v["width"],v["height"])==(W,H) and v["field_order"]=="progressive" and
          v.get("sample_aspect_ratio") in ("1:1",None) and
          all(v.get(k)=="bt709" for k in ("color_space","color_transfer","color_primaries")) and
          v["color_range"]=="tv", f"unexpected capture mediainfo: {path}")
    check(v["r_frame_rate"]==v["avg_frame_rate"]=="30/1", f"unexpected nominal rate: {path}")
    check(int(v["nb_frames"])==count,"bad decoder frame count metadata")
    tb=Fraction(v["time_base"])
    pts=[int(r["best_effort_timestamp"]) for r in a["frames"]]
    durs=[int(r.get("duration",r.get("pkt_duration",0))) for r in a["frames"]]
    check(exact_pts(pts,tb,count),"video PTS missing/reordered/shifted")
    check(all(tb*n==Fraction(1,FPS) for n in durs), "frame's presentation duration not 1/30")
    check(tb*int(v["duration_ts"])==Fraction(count,FPS),"video ends outside expected duration")
    run(["ffmpeg","-nostdin","-v","error","-xerror","-err_detect","explode","-threads","4",
         "-i",str(path),"-map","0:v:0","-an","-f","null","-"])
    return {"path":Path(path).name,"sha256":sha(path),"bytes":Path(path).stat().st_size,
            "width":W,"height":H,"frame_rate":v["r_frame_rate"],"video_frames":len(pts),
            "video_time_base":v["time_base"],"first_pts":pts[0],"last_pts":pts[-1],
            "duration_ts":v["duration_ts"],"exact_duration":str(Fraction(count,FPS)),"audio_streams":0,
            "codec":v["codec_name"],"profile":v["profile"],"field_order":v["field_order"],
            "pixel_format":v["pix_fmt"],"range":v["color_range"],"matrix":v["color_space"],
            "transfer":v["color_transfer"],"primaries":v["color_primaries"],
            "all_frame_pts_and_durations_exact":True,"strict_full_decode_ok":True,**file_content}


def visual_metrics(front_path, multi_path, count):
    # Evenly downsample already-decoded production videos for threshold audit.
    # RAW per-frame pose still comes from the separately hashed native PNGs.
    ff=["ffmpeg","-nostdin","-v","error","-xerror","-filter_complex_threads","2",
        "-threads","3","-i",str(front_path),"-threads","3","-i",str(multi_path),
        "-filter_complex","[0:v]scale=480:270:flags=area,format=gray,pad=480:540:0:0[f];"
          "[1:v]scale=960:540:flags=area,format=gray[g];[f][g]hstack=inputs=2:shortest=1[v]",
        "-map","[v]","-r","30","-pix_fmt","gray","-threads","2","-f","rawvideo","-"]
    fronts=[]; first_quads=[]; moves={n:[] for n in VIEWS}; bounds={n:[] for n in VIEWS}
    foreground_diff={n:[] for n in VIEWS[1:]}
    consecutive_equivalents={n:[] for n in VIEWS}
    last={}
    with sp.Popen(ff,stdout=sp.PIPE) as p:
        for f in range(count):
            frame=p.stdout.read(1440*540)
            check(len(frame)==1440*540,f"short analysis decode at frame {f}")
            a=np.frombuffer(frame,np.uint8).reshape(540,1440)
            native=a[:270,:480].copy()
            q=(a[:270,480:960],a[:270,960:],a[270:,480:960],a[270:,960:])
            fronts.append(native); first_quads.append(q[0].copy())
            front_mask=fig_mask(q[0],labels=True)
            for n,im in zip(VIEWS,q):
                b=figure_bounds(im,labels=True)
                bounds[n].append(b)
                if n!="front":
                    other=fig_mask(im,labels=True)
                    foreground_diff[n].append(float(np.logical_xor(front_mask,other).sum()/
                         max(1,np.logical_or(front_mask,other).sum())))
                if f:
                    dif=np.abs(im.astype(np.int16)-last[n])
                    moves[n].append(int((dif>4).sum()))
                    if not np.any(dif):
                        consecutive_equivalents[n].append(f)
                last[n]=im.copy()
        check(p.stdout.read(1)==b"","extra analysis frame")
        check(p.wait()==0,"analysis decoder did not exit cleanly")
    for n,data in bounds.items():
        check(all(b["pixels"]>1800 and b["min_border"]>=3 for b in data),
              f"render missing or too close to mask sentinel in {n} at frames "
              + repr([i for i,b in enumerate(data) if b["pixels"]<=1800 or b["min_border"]<3][:20]))
    stats={
        "per_camera":{n:{"minimum_border_downsample_px":min(b["min_border"] for b in seq),
                         "silhouette_pixel_count_downsampled":aggregate([b["pixels"] for b in seq]),
                         "minimum_left_top_right_bottom_margin":np.min([b["border_ltrb"] for b in seq],axis=0).tolist(),
                         "figure_height_fraction_of_fixed_viewport":aggregate([(b["box"][3]-b["box"][1]+1)/270 for b in seq]),
                         "frames_with_dark_silhouette_below_80_percent":[i for i,b in enumerate(seq) if b["box"][3]-b["box"][1]+1<216],
                         "frames_with_dark_silhouette_over_85_percent":[i for i,b in enumerate(seq) if b["box"][3]-b["box"][1]+1>229.5],
                         "bytes_identical_to_previous_after_luma_downsampling":consecutive_equivalents[n],
                         "adjacent_pixels_changing_by_over_4_y":aggregate(moves[n])}
                         for n,seq in bounds.items()},
        "normalized_foreground_mask_difference_from_front":{n:aggregate(seq) for n,seq in foreground_diff.items()},
        "native_front_vs_top_left_tile":sync_robustness(fronts,first_quads),
        "notes":"Independent decode at 480×270 per view. Foreground mask ignores fixed titles/rules; scale comparison is luminance, not a pose or collison verdict."
    }
    check(all(d["median"]>.12 for d in stats["normalized_foreground_mask_difference_from_front"].values()),
          "a review camera looks like a cloned front shot")
    check(stats["native_front_vs_top_left_tile"]["paired_active_mae"]["median"]<3.0 and
          stats["native_front_vs_top_left_tile"]["paired_active_mae"]["max"]<7.0,
          "even-scale front compared with front mosaic tile is visibly off: "
          +repr(stats["native_front_vs_top_left_tile"]["paired_active_mae"]))
    return stats


def verify(args):
    m=read_manifest(args.capture,args.accept_fixture,False)
    snapshot_source(m,args.source_glb)
    count=len(m["samples"])
    fixture=m["nonfinal_fixture"]
    out=Path(args.out)
    front,multi=[mp4_path(out,fixture,r) for r in ENCODER_NAMING]
    a,b=strict_file(front,count),strict_file(multi,count)
    visual=visual_metrics(front,multi,count)
    steps=[r["frame"] for prev,r in zip(m["samples"],m["samples"][1:]) if
           prev["scene_pose_digest"]==r["scene_pose_digest"]]
    if not fixture:
        check(any(n["same_wins"]>=20 and n["fraction"]>=0.90 for n in (
            visual["native_front_vs_top_left_tile"]["lag_separation"]["same_beats_next"],
            visual["native_front_vs_top_left_tile"]["lag_separation"]["same_beats_previous"])),
            "not enough decode evidence to reject a one-frame camera lag")
    binding=None
    if not fixture:
        check(args.native_witness and args.source_blend,"final needs a native Blender per-frame witness and its exact source")
        native_path=Path(args.native_witness)
        neutral=json.loads(native_path.read_text())
        check(neutral["schema"]=="suzu_v6_gate4a_blender_joint_witness_v1" and
              neutral["blend_sha256"]==sha(args.source_blend) and neutral["fps"]==30 and
              neutral["animation"]==FINAL_CLIP,"native source witness mismatch")
        binding=joint_match(m["samples"],neutral["samples"])
        binding.update({"native_witness_sha256":sha(native_path),"source_blend_sha256":neutral["blend_sha256"]})
        check(binding["max_joint_error_mm"]<0.75 and binding["max_morph_weight_error"]<0.0008,
              f"portable playback does not match the Blender body and eye/mouth: {binding}")
    # Optical claims stay separate; pass concerns only these objective media checks.
    result={"schema":"suzu_v6_gate4a_media_qa_v1","nonfinal_fixture":fixture,
            "result":"objective media and synchronization checks passed",
            "glb_source_sha256":m["source"]["sha256"],"capture_manifest_sha256":sha(args.capture),
            "front":a,"multiangle":b,"exact_source_pose_holds":steps,"independent_decoded_luma":visual,
            "native_glb_playback_binding":binding,"technical_not_artistic_signoff":True}
    atomic_json(args.report,result)
    print(json.dumps({s:result[s] for s in ("result","nonfinal_fixture","glb_source_sha256")},
               ensure_ascii=False))


def font(p,sz):
    return ImageFont.truetype(str(p),sz)


def board(args):
    capture_path=Path(args.capture)
    m=read_manifest(capture_path,False,None)
    snapshot_source(m,args.source_glb)
    plan=m["peaks"]
    check(len(plan)==len({p["frame"] for p in plan})==12,"need exact 12 different peak phases")
    mapping={r["frame"]:r for r in m["samples"]}
    main=None
    if args.wip:
        check("wip" in Path(args.out).as_posix().lower() and Path(args.out).name!="dance_stress_audit.png",
              "WIP peak boards require a visibly distinct wip path/name")
    else:
        check(args.main_capture,"final board must bind to the all-frame main capture manifest")
    if args.main_capture:
        main=read_manifest(args.main_capture,False,False)
        check(main["source"]["sha256"]==m["source"]["sha256"],"main and peak captures must use same GLB")
        check(main["declared_frames"]==m["declared_frames"] and
             main["sampling"]["native_blender_first_frame"]==m["sampling"]["native_blender_first_frame"],
             "peak/main frame mapping mismatch")
        check(main["workers"][0]["info"]["stage"]["cameras"]==m["workers"][0]["info"]["stage"]["cameras"],
              "peak camera differs from main montage")
        for p in plan:
            f=p["frame"]
            check(main["samples"][f]["scene_pose_digest"]==mapping[f]["scene_pose_digest"],
                  f"separate peak frame pose doesn't match main at {f}")
    pfont=font(args.font,29); nfont=font(args.font,23); mfont=font(args.font,20)
    jfont=font(args.bold_font,54)
    bg=(242,239,246); ink=(40,31,52); sub=(89,72,105); line=(196,181,212)
    cols,rows=3,4; gap=28; outer=52
    # All tiles use the exact same crop and resampling, never per-frame scaling.
    crop=(360,25,1560,1050); tw,th=720,615
    cap=126; ph=th+cap; header=164; footer=68
    img=Image.new("RGB",(2*outer+cols*tw+(cols-1)*gap,2*outer+header+rows*ph+(rows-1)*gap+footer),bg)
    d=ImageDraw.Draw(img)
    d.text((outer,outer-10),"星野铃 / 星光圆舞曲",font=jfont,fill=ink)
    d.text((outer,outer+64),"SUZU V6  /  STARLIGHT STEP  /  GATE 4A" + (" · WIP" if args.wip else ""),font=pfont,fill=sub)
    d.text((outer,outer+108),"12 个真实舞蹈压力峰 · 同轴正交实渲 · 1080p / 30 fps",font=nfont,fill=sub)
    d.line((outer,outer+145,img.width-outer,outer+145),fill=line,width=2)
    records=[]
    names={"front":"正面 0°","left45":"左斜 45°","left90":"左侧 90°","back":"纯背面 180°"}
    for i,p in enumerate(sorted(plan,key=lambda p:p["frame"])):
        f,angle=p["frame"],p["view"]
        left=outer+(i%cols)*(tw+gap); top=outer+header+(i//cols)*(ph+gap)
        r=mapping[f]
        record=r["files"]["peak_"+angle]; image=check_raw(capture_path.parent,record)
        with Image.open(image) as source:
            source=source.convert("RGB")
            # Reject if crop takes even moderate dark silhouette away.
            y8=np.asarray(source.convert("L"))
            b=figure_bounds(y8)
            check(b["box"] is not None and b["box"][0] >= crop[0] and b["box"][1] >= crop[1]
                  and b["box"][2] < crop[2] and b["box"][3] < crop[3],
                  f"fixed board crop clips visible silhouette in {f}/{angle}: {b}")
            cut=source.crop(crop).resize((tw,th),Image.Resampling.LANCZOS)
        img.paste(cut,(left,top))
        d.rectangle((left,top,left+tw-1,top+ph-1),outline=line,width=2)
        d.text((left+14,top+th+10),p["title"],font=pfont,fill=ink)
        d.text((left+14,top+th+52),f"F{f:03d} / {f/FPS:05.2f}s  ·  {names[angle]}  ·  Blender F{r['native_blender_frame']}",
               font=nfont,fill=sub)
        if p.get("note"):
            note=p["note"]
            check(d.textlength(note,font=mfont)<tw-20, "board note too wide: "+note)
            d.text((left+14,top+th+88),note,font=mfont,fill=sub)
        records.append({**p,"source_sha256":record["sha256"],"pose_digest":r["scene_pose_digest"],
                        "original_pixels":[W,H],"crop_ltrb_exclusive":crop,"output_xywh":[left,top,tw,th],
                        "source_elapsed":str(Fraction(f,FPS)),"source_native_blender_frame":r["native_blender_frame"]})
    d.text((outer,img.height-outer-34),"左右与后方为真实固定机位；未重排动作，未对发、衣、关节作图像修补。",font=nfont,fill=sub)
    d.text((img.width-outer,outer+112),"4A   /   MOTION AUDIT",font=mfont,fill=sub,anchor="ra")
    out=Path(args.out);out.parent.mkdir(parents=True,exist_ok=True)
    temp=out.with_suffix(".partial.png");img.save(temp,compress_level=7);temp.replace(out)
    atomic_json(out.with_suffix(".json"),{"schema":"suzu_v6_gate4a_peak_board_v1",
        "image":out.name,"sha256":sha(out),"dimensions":img.size,
        "sourced_from_actual_GLB":m["source"]["sha256"],"nonfinal_wip":args.wip,"independently_resought_and_rendered":True,
        "peak_pose_fingerprints_match_main_media":bool(main),"capture_manifest_sha256":sha(capture_path),
        "main_capture_manifest_sha256":sha(args.main_capture) if main else None,"panels":records})
    print(sha(out),out)


def cli():
    root=argparse.ArgumentParser(description=__doc__)
    cmds=root.add_subparsers(dest="mode",required=True)
    for mode,h in (("encode",encode),("verify",verify),("board",board)):
        proc=cmds.add_parser(mode)
        proc.add_argument("--capture",required=True)
        proc.add_argument("--source-glb",required=True)
        proc.add_argument("--out",required=True,help="video directory for encode/verify; PNG filename for board")
        proc.set_defaults(run=h)
        if mode!="board":
            proc.add_argument("--accept-fixture",action="store_true")
        if mode=="verify":
            proc.add_argument("--report",required=True)
            proc.add_argument("--native-witness")
            proc.add_argument("--source-blend")
        elif mode=="encode":
            proc.add_argument("--crf",type=int,default=15)
            proc.add_argument("--video-font",default=str(FONT_LATIN))
        else:
            proc.add_argument("--main-capture",help="bind re-sought peaks to all-frame capture, mandatory on final")
            proc.add_argument("--wip",action="store_true",help="early optical peak probe with eligible Stage4A GLB only")
            proc.add_argument("--font",default=str(FONT))
            proc.add_argument("--bold-font",default=str(FONT_B))
    args=root.parse_args()
    args.run(args)


if __name__=="__main__":
    cli()
