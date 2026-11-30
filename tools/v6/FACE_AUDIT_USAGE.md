# V6 Gate 3 眼脸审核复跑

从仓库根运行。整脸与单眼微距分别使用真实正交光学取景，固定在原 Gate 2 真实世界尺度。整脸主发冠投到 95 px、颏投到 345 px；单眼独立渲染原生 512×512，像素每米为整脸的 4 倍，保留原始 RGBA。每个表达直接启用原生形态键；Round 25.8 自然微笑格单独启用 `Fcl_MTH_Up=0.35`、`Fcl_MTH_Fun=0.20`，上排正脸保持无激活键。完全闭眼和眯眼分别单独启用其原键 1.0，脚本不会启用虹膜隐藏键或写回资产。

```bash
blender -b assets/suzu_v6_gate3.blend -t 6 --python-exit-code 1 --python tools/v6/render_gate3_face.py -- --out /tmp/suzu_gate3_faces
python tools/v6/face_eye_audit_board.py --renders /tmp/suzu_gate3_faces --reference references/03_face_expressions_props.jpg --output /tmp/suzu_face_eyes.png
blender -b assets/suzu_v6_gate3.blend -t 3 --python-exit-code 1 --python tools/v6/gate3_eye_visibility.py -- --out /tmp/suzu_gate3_eyes.json --baseline previews/v6_gate3/qa/gate2_baseline_geometry.json --pupil-uv previews/v6_gate3/qa/pupil_uv.json --pitch-mm .25 --angles=-75,-55,-35,-18,0,18,35,55,75
blender -b assets/suzu_v6_gate3.blend -t 2 --python-exit-code 1 --python tools/v6/gate3_scope_delta.py -- --locked-baseline assets/suzu_v6_gate2.blend --out /tmp/suzu_gate3_non_eye.json
python tools/v6/gate3_lash_pixels.py --renders /tmp/suzu_gate3_faces --eye-geometry /tmp/suzu_gate3_eyes.json --out /tmp/suzu_gate3_lash.json
```

合板与睫毛取样需要 Pillow 和 NumPy；中文出图选择 Noto CJK（亦可设置 `SUZU_AUDIT_FONT`）。参考来自原始正脸设定图；顶点检查仅使用真实眼孔和原始区域，不按候选形状重新挑选脸颊宽。相机、形态键、RGBA 和输出 SHA-256 均有记录。
