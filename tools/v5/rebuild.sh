#!/usr/bin/env bash
# The licensed Alice asset is fetched verbatim and never edited in place.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
work="${1:-$PWD/build/v5}"
mkdir -p "$work/inputs"
cd "$work"
name=Alice.Chan.Uniform.ver.1.0.2.vrm
if [ ! -f "inputs/$name" ]; then
 curl -fL "https://github.com/yuna0x0/AliceChan/releases/download/v1.0.4/$name" -o "inputs/$name"
fi
printf '%s  inputs/%s\n' f04f0585aa73d47843ffe1a3042e776d679e345a3d7301c349f4d81e641b19bd "$name" | sha256sum -c -
cp "inputs/$name" source-alice.glb
blender -b --python-exit-code 1 --python "$here/import_locked.py"
python3 "$here/palette.py"
blender -b alice-pristine.blend --python-exit-code 1 --python "$here/looks.py"
blender -b v5-palette.blend --python-exit-code 1 --python "$here/render_check.py" -- wip
blender -b v5-palette.blend --python-exit-code 1 --python "$here/hair_and_ornaments.py"
blender -b v5-styled.blend --python-exit-code 1 --python "$here/render_check.py" -- views
blender -b v5-styled.blend --python-exit-code 1 --python "$here/render_check.py" -- expr
blender -b v5-styled.blend --python-exit-code 1 --python "$here/grid_landmarks.py"
reference="$here/../../references/03_face_expressions_props.jpg"
if [ ! -f inputs/03_face_expressions_props.jpg ]; then cp "$reference" inputs/; fi
python3 "$here/grid_review.py"
blender -b v5-styled.blend --python-exit-code 1 --python "$here/export_locked.py"
blender -b v5-styled.blend --python-exit-code 1 --python "$here/verify_locked.py" -- blend
blender -b alice-pristine.blend --python-exit-code 1 --python "$here/verify_locked.py" -- glb
mkdir -p release/assets
cp v5-styled.blend release/assets/suzu_v5_step1.blend
cp step1-native.glb release/assets/suzu_v5_step1.glb
