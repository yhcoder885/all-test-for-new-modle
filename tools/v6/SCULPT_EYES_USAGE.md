# 星野铃 V6 Gate 3：星眸局部精修复现

在仓库根运行，原 Gate 2 的 `assets/suzu_v6_gate2.blend`、`.glb` 均为只读输入。依赖实测 Blender 4.3.2 的 Python、NumPy 与 Pillow；不需要外部图片、网络或人工烘焙。

```bash
blender -b --python-exit-code 7 --python tools/v6/sculpt_eyes.py -- --input assets/suzu_v6_gate2.blend --out-dir /tmp/suzu_v6_gate3
```

程序只在 Face 的原虹膜、反射、眼白、眉、眼线、睫毛及物理眼孔邻接域处理实际坐标。锁定原 4,167 点拓扑、UV 角坐标、形态键名和相对键绑定；剩余脸颊、下颌、下巴、鼻嘴均没有坐标变化。局部眼裂以原上下边组成的实际面面积计算等效线性开口；宽、高分别公布。所有局部处理传播到 58 个原生键（含 Basis）；闭眼只使用原 `Close`、`Joy` 自身的几何，不叠加隐藏键或改透明度。已签身体、衣物、头发与旧动作不变。

原 2K 双眼 UV 岛未经重排；`iris_atlas.py` 明确在真实 U/V 内做星夜紫上弧、紫罗兰晶丝、熔金新月、中心色及三点高光。高光的 2K 层继续由原 `EyeHighlight` 几何承担，旧 Highlight Hide 键仍可用。审片附件 `previews/v6_gate3/textures/EyeIris_complete_2K.png` 是未放大的原像素彩色合成，其分层原片与皮肤/睫毛图均由入口生成并随两模型嵌入。脸颊/鼻点/微笑线改变的是旧皮肤 UV 色，不移动五官。

```bash
blender -b /tmp/suzu_v6_gate3/suzu_v6_gate3.blend --python-exit-code 7 --python tools/v6/gate3_scope_delta.py -- --locked-baseline assets/suzu_v6_gate2.blend --out /tmp/suzu_face_scope.json
blender -b /tmp/suzu_v6_gate3/suzu_v6_gate3.blend --python-exit-code 7 --python tools/v6/gate3_eye_visibility.py -- --out /tmp/suzu_lid_clearance.json --pupil-uv previews/v6_gate3/qa/production_uv_pupil_centers.json --pitch-mm .25 --angles=-75,-55,-35,-18,0,18,35,55,75
python tools/v6/verify_glb_motion.py assets/suzu_v6_gate2.glb assets/suzu_v6_gate3.glb
```

同高板与独立 512 微距由 `render_gate3_face.py` 使用固定物理正交机位实渲，未从低分辨率小图放大。
