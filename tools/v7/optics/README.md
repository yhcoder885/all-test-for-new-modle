# Suzu V7: 2B final hero and true 360° studio orbit

The only model input is the exact canonical animated V7 Blender asset (SHA-256
8f0c53a68204bd4dccf6ebaa56065a9ba9bb51d5a6a4c41fc4a3a010a84b19e3).
The optical standing base is the Round 30.5-approved file (SHA-256
b95865a87073b8c906684306c2733df47d37585374824c9caddca89ad0f9b68b).
The scripts compare all 58 native face shapes and the packed V7 iris/top lid/upper lash/skin
textures against that lock. The animation is disabled only in the render process; the
production file is never written. Both optics use the same reset approved
standing rig/bone bases and the approved native natural smile.

The hero is Blender Cycles (CPU), photographed at 1800×2400 without resampling. The
turntable is a native 1920×1080 software-WebGL raster of the canonical Blend's evaluated
179 meshes (207 render primitives), with one genuine camera pose per degree. The private
static local optical bridge is an exact posed geometry export, not a production asset:
it contains neither animation, hidden rig nor external URLs. Three.js renders all 360
angles at the actual output dimensions, with 4× MSAA and one physical shadow map of
the stationary key illuminating the real geometry. No interpolation, painted actor,
duplicate frame, or 3D-to-2D camera trick. Both use a pale lavender in-studio background.

## Reproduce locally

Requirements: Blender 4.3.2, Node plus Playwright and existing offline locked
Three.js r180 vendor directory and Chromium binary, FFmpeg/ffprobe, Python 3
with Pillow and NumPy. Use fresh output directories. The --rest argument is the
JSON produced by the first command from exact signed R30.5, not any V6 rest pose.

    LOCKED_BLEND=/path/to/approved/suzu_v7_gate1.blend
    FINAL=/path/to/canonical/suzu_final.blend
    EXPECTED=8f0c53a68204bd4dccf6ebaa56065a9ba9bb51d5a6a4c41fc4a3a010a84b19e3
    THREE=/path/to/viewer/vendor/three
    CHROME=/path/to/chrome-headless-shell
    mkdir -p evidence out
    blender -b "$LOCKED_BLEND" -t 1 --python-exit-code 7 -P scene_probe.py -- evidence/approved_gate1_rest.locked.json
    blender -b "$FINAL" -t 2 --python-exit-code 7 -P render_v7_hero_turntable.py -- --out out --expected-sha "$EXPECTED" --rest evidence/approved_gate1_rest.locked.json --mode hero --engine cycles --samples 28 --final
    blender -b "$FINAL" -t 2 --python-exit-code 7 -P export_turntable_optic.py -- --out evidence/v7_turntable_optics.glb --expected-sha "$EXPECTED" --rest evidence/approved_gate1_rest.locked.json
    node capture_v7_turntable.mjs --optic evidence/v7_turntable_optics.glb --proof evidence/v7_turntable_optics.json --three "$THREE" --chrome "$CHROME" --out turn_capture --jobs 2
    OPTIC=$(sha256sum evidence/v7_turntable_optics.glb | cut -d' ' -f1)
    python assemble_turntable.py --capture turn_capture --out out --expected-blend-sha "$EXPECTED" --expected-optic-sha "$OPTIC"

out/hero_manifest.json and out/turntable_verified.json bind the exact output bytes.
turntable_12_true_angles.png is an optional inspection board; it is not any of the
movie's input frames. Do not publish the optical GLB or the uncompressed scratch
sequence.
