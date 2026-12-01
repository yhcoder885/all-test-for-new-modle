# 星野铃 V8 · 可移植关节形态键

- `build_joint_psd.py`：在实际原生 601 姿上测真实关节角，保存样条式权重环和局部形态。始终在克隆上执行；指定真实输入 SHA。最终分支为 `--style matched-c`。关节形态以临时真实 DQ 网格差分求生，发行资产仍是标准 LBS。`--delta-npz` 的 `weights` 是独立验收基准，`angle_deg` 存解剖角及本地旋转角作核对。
- `apply_hidden_stocking_clearance.py`：在同源成品上应用 R33.9 内层物理净空。最终参数 `--depth-mm 5.9 --upper-z-m .552`，只动被深色袜覆盖的真实 Body 原生表面，原 186 骨、形态位移、物料、可见袜与鞋均不动。出新的 Blender 文件，不原位改。
- `audit_psd_stockings.py`：直接 `blender -b assets/suzu_v8_gate1.blend -t 2 --python-exit-code 3 -P tools/v8/psd/audit_psd_stockings.py -- --out stockings.json --frames all` 取真实全 601 帧。暖色旧袜口接缝和被覆盖的 Body 三角面分开，避免把旧共面沿误判成新增穿皮。
- `check_grazing_pixel_depth.py`：对给定光学像素按原四机分别回投 53 条子像素射线，使用嵌入 GLB 的真实材质背面设置及该姿态法线确认真实遮挡先后。只在固定镜头归因验证中使用；不是最终画面的绘制手段。
- `sample_psd_native.py` + `verify_psd_glb_skin.py`：独立解读 GLB JSON 与 BIN 中的真实 sparse POSITION、逆绑定矩阵、骨权重和 601 形态采样，并用真实原生姿态空间顶点独立对照，非比较截图配色。普通 Python 需 NumPy 和 SciPy。
