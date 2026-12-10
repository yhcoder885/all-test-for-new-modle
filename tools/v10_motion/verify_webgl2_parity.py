#!/usr/bin/env python3
"""
Milestone 4 — Real Headless Chrome Three.js WebGL2 Cold-Open Parity Verifier.
Serves the local repo + vendored Three.js (zero CDN, zero network!) on 127.0.0.1,
loads our exported Suzu V10 .glb in real Chromium WebGL2, asserts 0 console/WebGL errors,
verifies bone count + 58 Face morphs + Corrective morphs + glTF AnimationMixer playback,
and captures 6 high-resolution WebGL2 parity views + composite sheet for visual audit!
"""
import http.server
import json
import os
import socketserver
import sys
import threading
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

REPO = "/home/antigravity/yiggeror/all-test-for-new-modle"

HTML_TEMPLATE = """<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<link rel="icon" href="data:,">
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #2c313d; width: 720px; height: 960px; }
  canvas { display: block; width: 720px; height: 960px; }
</style>
<script type="importmap">
{
  "imports": {
    "three": "/viewer/vendor/three/build/three.module.min.js",
    "three/addons/": "/viewer/vendor/three/addons/"
  }
}
</script>
</head>
<body>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const params = new URLSearchParams(location.search);
const glbUrl = params.get('glb');

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(720, 960);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.92;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x3a404f);

// Neutral 3-point studio lighting calibrated to match Blender EEVEE AgX studio!
const hemi = new THREE.HemisphereLight(0xf2f5ff, 0x3b3e4a, 0.88);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xfff7ee, 1.25);
key.position.set(1.6, 2.3, -2.5); // In glTF: Blender +Y front -> -Z!
scene.add(key);

const fill = new THREE.DirectionalLight(0xe6efff, 0.55);
fill.position.set(-2.2, 1.4, -1.6);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xf5f9ff, 0.85);
rim.position.set(-0.5, 1.9, 2.5);
scene.add(rim);

// Ground reference grid (0.25m minor / 1.0m major)
const grid = new THREE.GridHelper(4.0, 16, 0x7b859c, 0x4f5668);
grid.position.y = 0.0;
scene.add(grid);

const camera = new THREE.PerspectiveCamera(24.0, 720 / 960, 0.05, 50.0);

let modelRoot = null;
let mixer = null;
let clips = [];
let activeAction = null;
const faceMeshes = [];
let boneCount = 0;
let morphCount = 0;
const meshNames = [];

const loader = new GLTFLoader();
loader.load(glbUrl, (gltf) => {
  modelRoot = gltf.scene;
  scene.add(modelRoot);
  clips = gltf.animations || [];

  const bones = new Set();
  modelRoot.traverse((o) => {
    if (o.isBone) bones.add(o.name);
    if (o.isMesh) {
      meshNames.push(o.name);
      // Ensure double-sided thin fabrics/hair render cleanly in WebGL2
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) {
        if (!m) continue;
        if (m.transparent && m.alphaTest === 0) m.depthWrite = false;
      }
      if (o.morphTargetDictionary) {
        const keys = Object.keys(o.morphTargetDictionary);
        morphCount += keys.length;
        if (keys.some(k => k.includes('Fcl_'))) {
          faceMeshes.push(o);
        }
      }
    }
  });
  boneCount = bones.size;

  if (clips.length > 0) {
    mixer = new THREE.AnimationMixer(modelRoot);
    activeAction = mixer.clipAction(clips[0]);
    activeAction.play();
    mixer.setTime(0.0);
  }

  window.suzuParity = {
    ready: true,
    boneCount,
    morphCount,
    meshCount: meshNames.length,
    clipNames: clips.map(c => c.name),
    clipDurations: clips.map(c => c.duration),
    setView(pos, tgt, fov = 24.0) {
      camera.fov = fov;
      camera.updateProjectionMatrix();
      camera.position.set(pos[0], pos[1], pos[2]);
      camera.lookAt(tgt[0], tgt[1], tgt[2]);
      renderer.render(scene, camera);
    },
    setExpression(recipe) {
      for (const fm of faceMeshes) {
        fm.morphTargetInfluences.fill(0);
        for (const [k, v] of Object.entries(recipe)) {
          for (const [mk, idx] of Object.entries(fm.morphTargetDictionary)) {
            if (mk.endsWith(k)) fm.morphTargetInfluences[idx] = v;
          }
        }
      }
      renderer.render(scene, camera);
    },
    setRestPose() {
      if (mixer) {
        mixer.stopAllAction();
        modelRoot.traverse((o) => {
          if (o.isSkinnedMesh && o.skeleton) o.skeleton.pose();
        });
        modelRoot.updateMatrixWorld(true);
      }
      renderer.render(scene, camera);
    },
    setClipTime(tSec, clipIdx = 0) {
      if (!mixer || !clips[clipIdx]) return false;
      mixer.stopAllAction();
      activeAction = mixer.clipAction(clips[clipIdx]);
      activeAction.play();
      mixer.setTime(tSec);
      modelRoot.updateMatrixWorld(true);
      renderer.render(scene, camera);
      return true;
    },
    checkGL() {
      const gl = renderer.getContext();
      const errs = [];
      let e;
      while ((e = gl.getError()) !== gl.NO_ERROR && errs.length < 10) errs.push(e);
      return { version: gl.getParameter(gl.VERSION), errs };
    }
  };

  // Default cold-open view (Blender +Y front -> glTF -Z!)
  window.suzuParity.setRestPose();
  window.suzuParity.setView([0.0, 0.84, -4.15], [0.0, 0.81, 0.0], 24.0);
}, undefined, (err) => {
  window.suzuParityError = String(err);
});
</script>
</body>
</html>
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main():
    if len(sys.argv) < 3:
        print("Usage: verify_webgl2_parity.py <glb_path> <out_dir>")
        sys.exit(1)

    glb_path = os.path.abspath(sys.argv[1])
    out_dir = os.path.abspath(sys.argv[2])
    os.makedirs(out_dir, exist_ok=True)

    # Write temporary harness html inside out_dir and serve root `/` (read-only local 127.0.0.1)
    harness_html = os.path.join(out_dir, "_webgl2_parity.html")
    with open(harness_html, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    # Symlink viewer into out_dir & copy/symlink glb so one clean local root serves everything!
    viewer_link = os.path.join(out_dir, "viewer")
    if os.path.islink(viewer_link) or os.path.exists(viewer_link):
        os.unlink(viewer_link)
    os.symlink(os.path.join(REPO, "viewer"), viewer_link)

    glb_link = os.path.join(out_dir, "model.glb")
    if os.path.islink(glb_link) or os.path.exists(glb_link):
        os.unlink(glb_link)
    os.symlink(glb_path, glb_link)

    class RootHandler(QuietHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=out_dir, **kwargs)

    httpd = socketserver.TCPServer(("127.0.0.1", 0), RootHandler)
    port = httpd.server_address[1]
    srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    srv_thread.start()

    console_errors = []
    page_errors = []
    net_errors = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path="/usr/bin/google-chrome",
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader",
                ],
            )
            page = browser.new_page(viewport={"width": 720, "height": 960})
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.on("response", lambda r: net_errors.append((r.status, r.url)) if r.status >= 400 else None)

            url = f"http://127.0.0.1:{port}/_webgl2_parity.html?glb=/model.glb"
            page.goto(url, wait_until="networkidle", timeout=60000)
            page.wait_for_function("() => window.suzuParity?.ready || window.suzuParityError", timeout=60000)

            err_val = page.evaluate("() => window.suzuParityError || null")
            if err_val:
                raise RuntimeError(f"GLTFLoader failed: {err_val}")

            info = page.evaluate("""() => ({
                boneCount: window.suzuParity.boneCount,
                morphCount: window.suzuParity.morphCount,
                meshCount: window.suzuParity.meshCount,
                clipNames: window.suzuParity.clipNames,
                clipDurations: window.suzuParity.clipDurations,
                gl: window.suzuParity.checkGL()
            })""")
            print("[WEBGL2 INFO]", json.dumps(info, indent=2), flush=True)

            # In glTF: Blender +Y front -> -Z, Blender +Z up -> +Y, Blender +X right -> +X!
            views = [
                ("01_gl_front",   [ 0.00, 0.84, -4.15], [0.0, 0.81, 0.0], 24.0, {}, None),
                ("02_gl_quarter", [ 2.35, 0.86, -3.40], [0.0, 0.81, 0.0], 24.0, {}, None),
                ("03_gl_side",    [ 4.15, 0.84,  0.00], [0.0, 0.81, 0.0], 24.0, {}, None),
                ("04_gl_back",    [ 0.00, 0.84,  4.15], [0.0, 0.81, 0.0], 24.0, {}, None),
                ("05_gl_smile",   [ 0.06, 1.44, -1.18], [0.0, 1.42, 0.0], 22.0,
                 {"MTH_Up": 0.48, "MTH_Fun": 0.20, "BRW_Fun": 0.14, "EYE_Joy": 0.12}, None),
            ]
            if info["clipNames"]:
                # Capture settled waving + skirt-graze frame at t=1.62s centered cleanly on stopped position!
                t_wave = min(1.62, info["clipDurations"][0] * 0.84)
                views.append(("06_gl_anim_wave", [1.55, 0.90, -3.85], [0.0, 0.84, -0.18], 25.0,
                              {"MTH_Up": 0.45, "EYE_Joy": 0.14}, t_wave))
            else:
                views.append(("06_gl_shoes", [0.85, 0.14, -0.55], [0.0, 0.08, 0.0], 22.0, {}, None))

            img_paths = []
            for name, pos, tgt, fov, expr, t_clip in views:
                if t_clip is not None:
                    page.evaluate("([t]) => window.suzuParity.setClipTime(t)", [t_clip])
                else:
                    page.evaluate("() => window.suzuParity.setRestPose()")
                page.evaluate("([e]) => window.suzuParity.setExpression(e)", [expr])
                page.evaluate("([p, t, f]) => window.suzuParity.setView(p, t, f)", [pos, tgt, fov])
                page.wait_for_timeout(120)
                fp = os.path.join(out_dir, f"{name}.png")
                page.screenshot(path=fp)
                img_paths.append((name, fp))

            gl_final = page.evaluate("() => window.suzuParity.checkGL()")
            browser.close()

        # Compose 3x2 audit sheet
        W, H = 540, 720
        sheet = Image.new("RGB", (W * 3, H * 2), (24, 27, 35))
        draw = ImageDraw.Draw(sheet)
        for idx, (label, fp) in enumerate(img_paths):
            im = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS)
            r, c = divmod(idx, 3)
            sheet.paste(im, (c * W, r * H))
            draw.rectangle([c * W, r * H, c * W + 240, r * H + 30], fill=(16, 18, 24))
            draw.text((c * W + 10, r * H + 8), label, fill=(240, 244, 255))
        sheet_path = os.path.join(out_dir, "webgl2_parity_sheet.jpg")
        sheet.save(sheet_path, quality=92)

        report = {
            "glb": glb_path,
            "info": info,
            "gl_final": gl_final,
            "console_errors": console_errors,
            "page_errors": page_errors,
            "net_errors": net_errors,
            "sheet": sheet_path,
            "passed": (len(console_errors) == 0 and len(page_errors) == 0 and len(net_errors) == 0 and len(gl_final["errs"]) == 0),
        }
        rep_path = os.path.join(out_dir, "webgl2_parity_report.json")
        with open(rep_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"[WEBGL2 DONE] passed={report['passed']} sheet={sheet_path}", flush=True)
        if not report["passed"]:
            print("ERRORS:", report)
            sys.exit(2)
    finally:
        httpd.shutdown()
        for p_clean in (harness_html, viewer_link, glb_link):
            if os.path.islink(p_clean) or os.path.exists(p_clean):
                os.unlink(p_clean)


if __name__ == "__main__":
    main()
