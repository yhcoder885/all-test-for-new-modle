#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "$1")
dest=$(mkdir -p "$2"; realpath "$2")
cp "$here"/*.py "$dest/"
export SUZU_REPO="$repo"
mkdir -p "$dest/r10-submit/assets"
bash "$repo/tools/v3_stage1/rebuild.sh" "$repo" "$dest/base"
cd "$dest"
B=(blender -b -t "${SUZU_THREADS:-6}" --python-exit-code 1)
"${B[@]}" "$dest/base/r98_remounted.blend" -P r10_layers.py
"${B[@]}" r10_silk_study.blend -P r10_hull.py
"${B[@]}" r10_hull_probe.blend -P r10_export.py
"${B[@]}" --python reopen_r10.py
