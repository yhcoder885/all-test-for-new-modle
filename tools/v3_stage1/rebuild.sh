#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(realpath "${1:-$here/../..}")
work=$(mkdir -p "$2"; realpath "$2")
cp -R "$here/"* "$work/"
mkdir -p "$work/submit/assets"
export SUZU_RIBBON_LIB="$repo/tools/v2_phaseB/head" SUZU_PHASEB_SOURCE="$repo/assets/suzu_v2_phaseB.blend"
cd "$work"
B=(blender -b -t "${SUZU_THREADS:-6}" --python-exit-code 1)
python silver_tex/paint_silver.py
"${B[@]}" "$repo/assets/suzu_v2_phaseA.blend" -P stage1_mesh.py
"${B[@]}" stage1_body_face.blend -P reset_normals.py
"${B[@]}" r98_body_clean.blend -P r98_hair.py
"${B[@]}" r98_hair_study.blend -P r98_props.py
"${B[@]}" r98_remounted.blend -P geom_edges.py
"${B[@]}" r98_geometric_ink.blend -P finalize_stage1.py
"${B[@]}" --python reopen_stage1.py
