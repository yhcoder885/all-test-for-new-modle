#!/usr/bin/env python3
"""Exercise the exact Stage 4B offline bundle in real Chromium with no external network."""
from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
from struct import unpack
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

G_SHA="c487e99304f3b11984d174fd52b34f91342eed2b574c74e167e94b232ba8e603"
G_NAME="Suzu V6 | Starlight Step"
WEB="viewer_web_live.png"
MOB="viewer_mobile_live.png"
FRAME_KEYS=("full","back","face","laugh","joy","backlight","clay","wire","scrub")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def check(x, msg):
    if not x:
        raise AssertionError(msg)


def glb_witness(file):
    complete=file.read_bytes()
    check(sha_bytes(complete)==G_SHA,"not the exact authorized Stage 4B renamed G asset")
    magic,version,total,n,t=unpack("<4sIIII",complete[:20])
    check((magic,version,total,t)==(b"glTF",2,len(complete),0x4E4F534A),"Malformed GLB")
    index=json.loads(complete[20:20+n])
    data=complete[28+n:]
    animations=index["animations"]
    check(len(animations)==1 and animations[0]["name"]==G_NAME,"Export has wrong or extra dance clip")
    check(len(index["skins"][0]["joints"])==186,"GLB bone count not 186")
    anim=animations[0]
    weights=[anim["samplers"][ch["sampler"]] for ch in anim["channels"] if ch["target"]["path"]=="weights"]
    check(len(weights)==1,"expected one native face weight track")
    mat=next(m for m in index["meshes"] if m.get("extras",{}).get("targetNames"))
    keys=[k.removeprefix("Fcl_") for k in mat["extras"]["targetNames"]]
    check(len(keys)==57,"57 original native morphs required")
    def read(i):
        ac=index["accessors"][i]
        b=index["bufferViews"][ac["bufferView"]]
        at=b.get("byteOffset",0)+ac.get("byteOffset",0)
        check(ac["type"]=="SCALAR" and ac["componentType"]==5126 and not ac.get("sparse"),"unexpected animation data")
        return unpack(f"<{ac['count']}f",data[at:at+ac["count"]*4])
    time=read(weights[0]["input"])
    vals=read(weights[0]["output"])
    check(float(time[0])==0.0 and float(time[-1])==15.0 and len(vals)==len(time)*len(keys),"native face time not 0–15 seconds")
    def interpolate(t):
        import bisect
        left=max(0,bisect.bisect_right(time,t)-1)
        right=min(len(time)-1,left+1)
        a=(t-time[left])/(time[right]-time[left]) if right!=left else 0.
        values=[(1-a)*vals[left*len(keys)+j]+a*vals[right*len(keys)+j] for j in range(len(keys))]
        return {n:v for n,v in zip(keys,values) if abs(v)>.0001}
    source={"file":file.name,"bytes":len(complete),"sha256":sha_bytes(complete),"clip":anim["name"],
            "native_morph_count":len(keys),"native_bone_count":len(index["skins"][0]["joints"]),
            "clip_time":[float(time[0]),float(time[-1])],"channels":len(anim["channels"])}
    return source,interpolate


@contextmanager
def launch(root):
    cmd=[sys.executable,str(root/"viewer/start.py"),"--port","0","--no-browser"]
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=root)
    try:
        startup=proc.stdout.readline()
        m=re.search(r"https?://127\.0\.0\.1:\d+/viewer/",startup)
        if not m:
            raise RuntimeError(f"Independent extracted offline launcher didn't start: {startup} {proc.poll()}")
        yield m.group(0)
    finally:
        proc.terminate()
        try:
            proc.communicate(timeout=6)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()


def observe(browser, mobile, base):
    device={"viewport":{"width":390,"height":844},"device_scale_factor":2,"is_mobile":True,"has_touch":True} if mobile else {
        "viewport":{"width":1440,"height":900},"device_scale_factor":1}
    c=browser.new_context(**device,service_workers="block",locale="zh-CN",reduced_motion="reduce")
    event={"console_errors":[],"page_errors":[],"failed_requests":[],"external_requests":[],"http_errors":[],"console_warnings_seen":[]}
    origin=urlparse(base).netloc
    hits=set()
    def routing(r):
        u=urlparse(r.request.url)
        if (u.scheme,u.netloc)==("http",origin):
            hits.add(u.path)
            r.continue_()
        elif u.scheme in ("blob","data") and (u.scheme=="data" or u.netloc in ("",origin)):
            r.continue_()
        else:
            event["external_requests"].append(r.request.url)
            r.abort()
    c.route("**/*",routing)
    page=c.new_page()
    page.on("console",lambda x:event["console_errors" if x.type=="error" else "console_warnings_seen"].append(x.text) if x.type in ("error","warning") else None)
    page.on("pageerror",lambda e:event["page_errors"].append(str(e)))
    page.on("requestfailed",lambda r:event["failed_requests"].append(str(r.url)+" "+str(r.failure)))
    page.on("response",lambda r:event["http_errors"].append(f"{r.status} {r.url}") if r.status>=400 else None)
    page.on("websocket",lambda socket:event["external_requests"].append("unexpected websocket: "+socket.url))
    page.goto(base+"?check=1",wait_until="networkidle")
    page.wait_for_function("window.suzuViewer?.getState().ready && document.querySelector('.ready').dataset.state === 'ready'",timeout=40000)
    check(page.locator("#scene").bounding_box()["height"]>280,"canvas missing/too short")
    return c,page,event,hits


def state(page):
    return page.evaluate("window.suzuViewer.getState()")


def flush(page):
    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")


def click(page, selector, touch=False):
    loc=page.locator(selector)
    check(loc.count()==1,f"Cannot find unique preserved viewer control {selector}")
    (loc.tap if touch else loc.click)()
    flush(page)


def time_to(page,x):
    page.locator("#timeline").evaluate("(e,value) => {e.value=String(value);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}",x)
    flush(page)
    check(abs(float(state(page)["time"])-x)<.0051,f"scrub to {x} did not stick")


def is_authored(page, t, expected):
    s=state(page)
    check(s["expressionMode"]=="timeline","Seeking should restore the animation's native facial tracks")
    actual=s["morphWeights"]
    target=expected(t)
    check(set(actual)==set(target),"missing or excess native morphs at %.2f: %s vs %s"%(t,actual,target))
    check(all(abs(number-actual[name])<1e-5 for name,number in target.items()),"native facial weights mismatched")
    return actual


def check_native_panel(page):
    check(
      page.locator('[data-view="side"]').count()==1
      and page.locator('[data-expression="joy"]').count()==1
      and page.locator('[data-expression="wink"]').count()==1
      and page.locator('[data-expression="closed"]').count()==1,
      "Round27 needs true side90, Joy, Wink, and complete closure buttons (V5 misses these)")
    st=state(page)
    check(st["duration"]==15.0 and st["clipName"]==G_NAME and st["boneCount"]==186 and st["morphTargetCount"]==57,
          "must read the 15.000s final V6 clip, 186 bones and all 57 morph targets")
    check(page.locator("#timeline").get_attribute("max")=="15.00" and page.locator("#duration").inner_text()=="15.00",
          "browser slider mislabeled video endpoint")


def basic_hud(page,touch=False):
    result={}
    for key,selector in (
        ("full",'[data-view="full"]'),("back",'[data-view="back"]'),("face",'[data-view="face"]'),
        ("laugh",'[data-expression="laugh"]'),("joy",'[data-expression="joy"]'),("backlight",'[data-light="back"]'),
        ("clay",'[data-mode="clay"]'),("wire",'[data-mode="wire"]'),("scrub",None)):
        if key=="scrub":
            time_to(page,6.0)
        else:
            click(page,selector,touch)
            check(page.locator(selector).get_attribute("aria-pressed")=="true",f"state not active: {selector}")
        result[key]={"canvas_sha256":sha_bytes(page.locator("#scene").screenshot(animations="disabled")),
                     "state":state(page)}
    unique=len({v["canvas_sha256"] for v in result.values()})
    check(unique==9,f"UNIQUE_STATES: {unique}/9")
    return result


def vector_horizontal(s):
    p,t=s["cameraPosition"],s["orbitTarget"]
    a=(p[0]-t[0],p[2]-t[2]);n=math.hypot(*a);return [x/n for x in a]


def extras(page,touch,interp):
    for mode,v in (("mode","shaded"),("light","front")):
        click(page,f'[data-{mode}="{v}"]',touch)
    time_to(page,0.0)
    click(page,'[data-view="full"]',touch); front=state(page)
    click(page,'[data-view="back"]',touch); back=state(page)
    click(page,'[data-view="side"]',touch); side=state(page)
    f,b,s=map(vector_horizontal,(front,back,side))
    dot=lambda a,b:sum(x*y for x,y in zip(a,b))
    check(dot(f,b)<-.99999 and abs(dot(f,s))<.0001 and s[0]<-.995,"side/back cameras not true anatomical axes")
    click(page,'[data-view="half"]',touch)
    check(state(page)["view"]=="half","former optional half-body control lost")
    click(page,'[data-view="face"]',touch)
    face=state(page)
    fd=math.dist(face["cameraPosition"],face["orbitTarget"])
    hd=math.dist(front["cameraPosition"],front["orbitTarget"])
    check(fd < .47*hd,"eye inspection camera is not a true optical macro")
    macro_centers={}
    for t in (0,4.83,9.10,14.75):
        time_to(page,t)
        points=state(page).get("irisViewportNDC",[])
        check(len(points)==2 and all(abs(p[0])<.60 and abs(p[1])<.55 and .0<=p[2]<=1.0 for p in points),
              f"true moving macro crops one or both irises at {t:.2f}s: {points}")
        distance_px=abs(points[1][0]-points[0][0])*page.locator("#scene").bounding_box()["width"]/2
        check(distance_px>72,"eye macro too small or collapsed")
        macro_centers[str(t)]={"ndc":points,"eye_distance_css_px":distance_px}
    time_to(page,0)
    result={"camera_dots":{"front_back":dot(f,b),"front_side":dot(f,s)},"macro_orbit_distance_ratio":fd/hd,
            "actual_native_iris_projections":macro_centers}
    look={}
    for label in ("smile","laugh","joy","wink","closed"):
        click(page,f'[data-expression="{label}"]',touch)
        a=state(page)
        check(a["expressionMode"]=="manual" and a["expression"]==label and not a["playing"],"manual morph did not freeze playback")
        look[label]={"weights":a["morphWeights"],"canvas_sha256":sha_bytes(page.locator("#scene").screenshot(animations="disabled"))}
    check(look["closed"]["weights"]=={"EYE_Close":1},f"Closing test needs isolated native Close=1, got {look['closed']}")
    check(look["smile"]["weights"]=={"MTH_Fun":.20,"MTH_Up":.35},"restore approved Round25.8 natural smile")
    check(look["joy"]["weights"].get("EYE_Joy")==1.0 and look["wink"]["weights"].get("EYE_Close_L")==1.0,"joy or unilateral wink not native")
    check(len({v["canvas_sha256"]for v in look.values()})==5,"5 morph presets must look different")
    result["manual_native_expressions"]=look
    click(page,'[data-expression="neutral"]',touch);is_authored(page,0.0,interp)
    click(page,'[data-view="full"]',touch)
    time_to(page,6.0);authored={"6.0s":is_authored(page,6.0,interp)}
    time_to(page,8.2);authored["8.2s"]=is_authored(page,8.2,interp)
    time_to(page,14.6)
    click(page,"#play",touch)
    page.wait_for_function("window.suzuViewer.getState().time >= 15 && !window.suzuViewer.getState().playing",timeout=8000)
    check(float(state(page)["time"])==15 and page.locator("#now").inner_text()=="15.00","wrong exact terminal sample or endpoint")
    authored["15.0s"]=is_authored(page,15.0,interp)
    click(page,"#play",touch)
    page.wait_for_function("window.suzuViewer.getState().playing && window.suzuViewer.getState().time > .1 && window.suzuViewer.getState().time < 3")
    click(page,"#play",touch)
    hold=state(page)["time"]
    page.wait_for_timeout(170)
    check(not state(page)["playing"] and state(page)["time"]==hold,"pause time drifting")
    # Real pointer/keyboard behavior on the DOM slider in addition to deterministic test stops.
    slider=page.locator("#timeline")
    if touch:
        slider.scroll_into_view_if_needed()
        bb=slider.bounding_box()
        page.touchscreen.tap(bb["x"]+bb["width"]*.62,bb["y"]+bb["height"]*.5)
    else:
        slider.focus()
        slider.press("End")
        check(float(state(page)["time"])==15,"keyboard cannot reach end exactly")
        slider.press("Home")
        check(float(state(page)["time"])==0,"keyboard cannot reach beginning")
        bb=slider.bounding_box()
        page.mouse.move(bb["x"]+bb["width"]*.08,bb["y"]+bb["height"]*.5)
        page.mouse.down()
        page.mouse.move(bb["x"]+bb["width"]*.62,bb["y"]+bb["height"]*.5,steps=8)
        page.mouse.up()
    flush(page)
    reached=state(page)["time"]
    check(7.0<reached<11.5,"pointer/touch cannot drive the actual DOM range")
    result.update(authored_clip_morphs=authored,pointer_selected_seconds=reached,play_restart_from_exact_terminal=True,paused_seconds=hold)
    return result


def screenshots(page, dest, touch=False):
    if not touch:
        time_to(page,4.83)
        click(page,'[data-view="full"]')
        label=WEB
    else:
        time_to(page,4.83)
        click(page,'[data-view="face"]',True)
        click(page,'[data-expression="smile"]',True)
        label=MOB
    page.evaluate("window.scrollTo(0,0)")
    flush(page)
    path=dest/label
    raw=page.screenshot(path=str(path),animations="disabled",full_page=touch)
    check(len(raw)>25000 and raw[:8]==b"\x89PNG\r\n\x1a\n", "screenshot not a live PNG")
    return {"path":label,"sha256":sha_bytes(raw),"bytes":len(raw),"state":state(page)}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,required=True,help="repository/extracted distribution with viewer/ and assets/suzu_final.glb")
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--chrome",type=Path,default=Path("/usr/bin/google-chrome"))
    a=ap.parse_args()
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    src,interp=glb_witness(a.root/"assets"/"suzu_final.glb")
    check(a.chrome.is_file(),f"No Chromium binary at {a.chrome}, use --chrome")
    report={"schema":"suzu_v6_round27_offline_live_viewer_QA","asset":src,
            "exact_packaged_dependencies_copied":True,"desktop":None,"mobile":None}
    with TemporaryDirectory(prefix="suzu-v6-viewer-extract-") as root:
        clean=Path(root);shutil.copytree(a.root/"viewer",clean/"viewer")
        (clean/"assets").mkdir();shutil.copy2(a.root/"assets"/"suzu_final.glb",clean/"assets"/"suzu_final.glb")
        with launch(clean) as base,sync_playwright() as p:
            browser=p.chromium.launch(executable_path=str(a.chrome.resolve()),headless=True,args=[
              "--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--disable-background-networking",
              "--disable-component-update","--disable-sync","--metrics-recording-only"])
            report["chromium"]=browser.version
            for mobile in (False,True):
                context,page,errors,requested=observe(browser,mobile,base)
                try:
                    check_native_panel(page)
                    steps=basic_hud(page,touch=mobile)
                    d=extras(page,mobile,interp)
                    shot=screenshots(page,out,touch=mobile)
                    check(page.evaluate("document.documentElement.scrollWidth===innerWidth"),"viewport horizontally overflows")
                    for k in ("console_errors","page_errors","failed_requests","external_requests","http_errors"):
                        check(not errors[k],f"{k}: {errors[k]}")
                    check("/assets/suzu_final.glb" in requested, "browser didn't request final asset")
                    name="mobile" if mobile else "desktop"
                    report[name]={"unique_states":9,"canonical_legacy_9":steps,"extra_v6":d,"live_screenshot":shot,
                                  "request_log":sorted(requested),**errors}
                    print(name,"UNIQUE_STATES: 9/9","CONSOLE_ERRORS: []","PAGE_ERRORS: []","FAILED_REQUESTS: []",
                          "EXTERNAL_REQUESTS: []",shot["sha256"],flush=True)
                finally:context.close()
            browser.close()
    temp=out/"viewer_live_qa.partial.json"
    temp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    temp.replace(out/"viewer_live_qa.json")

if __name__=="__main__":
    main()
