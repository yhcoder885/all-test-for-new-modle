#!/usr/bin/env bash
set -euo pipefail
# Build from an independently authorized local BVH; never fetch/re-publish it.
# Run from repo root: bash tools/v7/mocap/rebuild.sh /private/apt.bvh /out/work [assets/suzu_v7_gate1.blend]
if (( $# < 2 || $# > 3 )); then
  printf '%s\n' 'Usage: rebuild.sh AUTHORIZED_BVH EMPTY_WORKDIR [SIGNED_GATE1_BLEND]' >&2
  exit 2
fi
ORIGINAL=$(realpath "$1")
mkdir -p "$2"
OUT=$(realpath "$2")
BASE=$(realpath "${3:-assets/suzu_v7_gate1.blend}")
S=$(cd "$(dirname "$0")" && pwd)
BLENDER=${BLENDER:-blender}
THREADS=${BLENDER_THREADS:-4}
if [[ -e "$OUT/native/final_render.blend" || -e "$OUT/assets/suzu_final.blend" ]];then
  echo 'Choose an output directory without an existing final asset.' >&2
  exit 2
fi
mkdir -p "$OUT"/{native,private,proof,assets}
run() { local src=$1; local script=$2; shift 2; "$BLENDER" -b "$src" -t "$THREADS" --python-exit-code 1 --python "$S/$script" -- "$@"; }
python3 "$S/source_bvh.py" "$ORIGINAL" --cache "$OUT/private/selected.npz" --audit "$OUT/private/source.json" --short-bvh "$OUT/private/source_import_only.bvh"
"$BLENDER" -b -t "$THREADS" --python-exit-code 1 --python "$S/verify_blender_import.py" -- --bvh "$OUT/private/source_import_only.bvh" --cache "$OUT/private/selected.npz" --out "$OUT/proof/blender_raw_readback.json"
run "$BASE" retarget.py --cache "$OUT/private/selected.npz" --source-audit "$OUT/private/source.json" --pass-name refined --output "$OUT/native/h.blend" --proof "$OUT/private/h.json"
run "$OUT/native/h.blend" refine_skirt.py --out "$OUT/native/refined.blend" --proof "$OUT/proof/refined.json"
run "$OUT/native/refined.blend" freeze_v7_2b.py --endpoint "$OUT/private/h.endpoint.json" --scope "$OUT/proof/refined.json" --out "$OUT/native/final_render.blend" --proof "$OUT/proof/native.json"
run "$OUT/native/h.blend" audit_scope_2b.py --final "$OUT/native/final_render.blend" --endpoint "$OUT/private/h.endpoint.json" --proof "$OUT/proof/native.json" --out "$OUT/proof/scope.json"
run "$OUT/native/final_render.blend" audit_stress.py --frames all --out "$OUT/proof/mesh_all600.json"
run "$OUT/native/final_render.blend" export_v7_final.py --blend-proof "$OUT/proof/native.json" --output "$OUT/assets/suzu_final.glb" --proof "$OUT/proof/glb.json"
run "$OUT/native/final_render.blend" roundtrip_v7_glb.py --glb "$OUT/assets/suzu_final.glb" --proof "$OUT/proof/glb.json" --out "$OUT/proof/glb_real_import.json"
zstd -q -dc "$OUT/native/final_render.blend" >"$OUT/private/native_unchanged_bytes"
zstd -q -T1 -19 --long=26 "$OUT/private/native_unchanged_bytes" -o "$OUT/assets/suzu_final.blend"
cmp <(zstd -q -dc "$OUT/assets/suzu_final.blend") "$OUT/private/native_unchanged_bytes"
"$BLENDER" -b "$OUT/assets/suzu_final.blend" -t 1 --python-exit-code 1 --python-expr 'import bpy; a=bpy.data.objects["Armature"]; assert len(a.data.bones)==186 and tuple(a.animation_data.action.frame_range)==(1.,601.) and bpy.context.scene.frame_end==600'
sha256sum "$OUT/assets/suzu_final.blend" "$OUT/assets/suzu_final.glb" "$OUT/private/native_unchanged_bytes"
