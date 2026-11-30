#!/usr/bin/env bash
# Input is the V5 Step 2A locked avatar produced by rebuild_step2a.sh.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${1:-$PWD/build/v5}"
mkdir -p "$dest"; dest="$(cd "$dest" && pwd)"
test -f "$dest/v5-step2a-lined.blend" || bash "$here/rebuild_step2a.sh" "$dest"
cd "$dest"
B=(blender -b)
"${B[@]}" v5-step2a-lined.blend --python-exit-code 1 --python "$here/final_polish.py"
"${B[@]}" v5-final-neutral.blend --python-exit-code 1 --python "$here/pose_contact.py"
"${B[@]}" v5-final-fit.blend --python-exit-code 1 --python "$here/finish_contacts.py" -- v5-hero-fit.blend
"${B[@]}" v5-final-fit.blend --python-exit-code 1 --python "$here/perform_v5.py"
"${B[@]}" v5-performance.blend --python-exit-code 1 --python "$here/finish_contacts.py" -- v5-performance-fit.blend
mkdir -p release/assets release/previews/final
cp v5-performance-fit.blend release/assets/suzu_final.blend
SUZU_GLB=v5-motion-fit-raw.glb SUZU_MOTION=1 "${B[@]}" v5-performance-fit.blend --python-exit-code 1 --python "$here/export_locked.py"
python3 "$here/mux_glb.py" v5-motion-fit-raw.glb release/assets/suzu_final.glb
"${B[@]}" v5-performance-fit.blend --python-exit-code 1 --python "$here/verify_locked.py" -- blend
SUZU_GLB=release/assets/suzu_final.glb "${B[@]}" alice-pristine.blend --python-exit-code 1 --python "$here/verify_locked.py" -- glb
"${B[@]}" v5-hero-fit.blend --python-exit-code 1 --python "$here/hero_v5.py" -- release/previews/final/suzu_hero_render.png 1800 2400 62
cp -R "$here/../../viewer" release/
if [[ -n "${SUZU_CHROMIUM:-}" ]]; then
 python3 "$here/capture_v5.py" turn
 python3 "$here/capture_v5.py" motion
fi
