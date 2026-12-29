"""雪夜来信人物巡检。将原页停在受控时钟，每个样本都从 WebGL 读回真实的一帧。
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel pursuit --fps 5
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel arrival sphere film detail
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel follow encounter skate letter cafe coach
"""
import argparse
import base64
import json
import sys
from pathlib import Path

# 使用与整片采样器相同的 Chromium、Three.js 页面和离线加载方式。
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from shoot import launch, page, sync_playwright

ranges = {
    "pursuit": (22, 80), "arrival": (22, 18), "sphere": (22, 18),
    "film": (23, 15), "detail": (46, 18),
    "follow": (12, 13), "encounter": (16, 7), "skate": (11, 7),
    "lines": (81.5, 4), "harness": (27, 4), "driver": (32.5, 4), "runner": (33, 4),
    "antlers": (26.25, 5), "wake": (34, 5), "wing": (31, 5),
    "cargo": (33, 4), "rack": (19.5, 4), "platform": (32.5, 3), "seated": (6.5, 3), "band": (26.5, 3),
    "fixed": (17, 3), "temple": (44, 2.25), "sip": (17.86, 2.5), "palm": (18.11, 1.75),
    "normalStep": (13, 3.25), "ribbon": (22.3, 3), "crown": (15,3), "tea": (21,2.5),
    "step": (11.5, 4), "snap": (25, 5), "meet": (22.3, 3), "drop": (19.1, 2.25),
    "cuff": (17.56, 2.75), "neck": (20.3, 3), "glance": (15.4, 5),
    "letter": (8.7, 5.5), "cafe": (15.5, 6.5), "coach": (4, 4),
}

def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html")
    parser.add_argument("output", type=Path)
    parser.add_argument("jobs", nargs="+", choices=ranges)
    parser.add_argument("--fps", type=int, default=5)
    parser.add_argument("--width", type=int, default=448)
    parser.add_argument("--height", type=int, default=272)
    parser.add_argument("--quality", type=float, default=.91)
    args = parser.parse_args()
    if not 1 <= args.fps <= 120:
        parser.error("帧率须在 1–120 之间")
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = launch(driver)
        try:
            pg = page(browser, args.html, args.width, args.height)
            def check_shaders():
                if pg.evaluate("()=>renderer.info.programs?.some(p=>p.diagnostics&&!p.diagnostics.runnable)"):
                    raise RuntimeError("WebGL 程序编译失败，详情见控制台上文")
            check_shaders()
            pg.evaluate(Path(__file__).with_name("watch.js").read_text(encoding="utf8"))
            for job in args.jobs:
                start, span = ranges[job]
                folder = args.output/job
                folder.mkdir(exist_ok=True)
                n = int(round(span*args.fps))
                with (folder/"samples.jsonl").open("w", encoding="utf8") as log:
                    for k in range(n+1):
                        t = start + k/args.fps
                        sample = pg.evaluate("arg => window.castFrame(...arg)",
                            [job, k, t, k/args.fps, 1/args.fps, args.quality])
                        image = base64.b64decode(sample.pop("jpg").split(",",1)[1])
                        (folder/f"{k:04d}.jpg").write_bytes(image)
                        log.write(json.dumps(sample, ensure_ascii=False)+"\n")
                        if k%(args.fps*2)==0 or k==n:
                            check_shaders()
                            log.flush()
                            print(job, k, n, sample["mode"], round(sample["time"],3),
                                  sample["visible"], sample["size"], flush=True)
        finally:
            browser.close()

if __name__ == "__main__":
    run()
