#!/usr/bin/env bash
# Rebuild the static dress check only. No hero pose or animation is part of this stage.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${1:-$PWD/build/v5}"
mkdir -p "$dest"; dest="$(cd "$dest" && pwd)"
if [ ! -f "$dest/v5-styled.blend" ]; then bash "$here/rebuild.sh" "$dest"; fi
cd "$dest"
for n in 01_hero_concept.jpg 02_turnaround_4view.jpg 03_face_expressions_props.jpg; do
 if [ ! -f "inputs/$n" ]; then cp "$here/../../references/$n" inputs/; fi
done
blender -b v5-styled.blend --python-exit-code 1 --python "$here/wardrobe2a.py"
blender -b v5-step2a.blend --python-exit-code 1 --python "$here/dress_outline.py"
blender -b v5-step2a-lined.blend --python-exit-code 1 --python "$here/render_step2a.py" -- views
blender -b v5-step2a-lined.blend --python-exit-code 1 --python "$here/render_check.py" -- views
blender -b v5-step2a-lined.blend --python-exit-code 1 --python "$here/render_check.py" -- expr
blender -b v5-step2a-lined.blend --python-exit-code 1 --python "$here/grid_landmarks.py"
python3 "$here/grid_review.py"
python3 "$here/dress_grid.py"
SUZU_GLB=step2a-native.glb blender -b v5-step2a-lined.blend --python-exit-code 1 --python "$here/export_locked.py"
SUZU_GLB=step2a-native.glb blender -b alice-pristine.blend --python-exit-code 1 --python "$here/verify_locked.py" -- glb
blender -b v5-step2a-lined.blend --python-exit-code 1 --python "$here/verify_locked.py" -- blend
mkdir -p release/assets
cp step2a-native.glb release/assets/suzu_v5_step2a.glb
cp v5-step2a-lined.blend release/assets/suzu_v5_step2a.blend
