# V6 Gate 2：场景重建和姿态复验

从已签的 Gate 1 原件出发。用 Blender 4.3.2 在仓库根运行；入口不联网，不依赖工作区临时文件。两个 Gate 1 资产保持原 SHA-256，不会被重写。

```bash
blender -b --python-exit-code 7 --python tools/v6/sculpt_body.py -- --input assets/suzu_v6_gate1.blend --out-dir /tmp/suzu_v6_gate2 --review-pose
```

- `suzu_v6_gate2.blend` 和 `.glb` 是原动作模型：不改旧骨骼、任何 342 帧的关键值、Face 的 4,167×58、已签头发和发质。仅授权的四角星与两金夹整体前移/外提 2 mm，原新月以自身中心转 9°。
- `--review-pose` 还生成单独的 `suzu_v6_gate2_inspection.blend`，只有暂时的骨骼垂臂姿态，供同机位板图复验；不写回主模型，不把新姿态插进原动作。对应关节矩阵与两份文件指纹在 `gate2_neutral_pose.json`。
- 真面截面以 +Y 为前、+Z 为上，米制。白衬、后摆、腰带、百褶实体及其金边遵循成组空间变形；裙摆和袖泡不是渲染或相机变形。鞋口为开口实体，漆皮鞋面、足弓底桥、独立 25 mm 低跟和侧扣各为可独立检查的三维物体。

```bash
python tools/v6/verify_glb_motion.py assets/suzu_v6_gate1.glb assets/suzu_v6_gate2.glb
blender -b --python-exit-code 7 --python tools/v6/verify_glb_face.py -- assets/suzu_v6_gate1.glb assets/suzu_v6_gate2.glb
blender -b /tmp/suzu_v6_gate2/suzu_v6_gate2_inspection.blend --python-exit-code 7 --python tools/v6/gate2_sections.py -- --out /tmp/suzu_v6_gate2_sections.json
blender -b assets/suzu_v6_gate2.blend --python-exit-code 7 --python tools/v6/gate2_ankle_rays.py -- --out /tmp/suzu_v6_gate2_ankle.json
```

动画对比核所有 559 个旧单轨通道，包含实际关键时刻、值、原插值。Blender 保存容器可因运行状态不同而改变文件字节；看场景锁定数据与输出质检，不靠版本名猜内容。
