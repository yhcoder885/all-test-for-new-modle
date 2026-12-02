# 星野铃 V9 · 第一关 D2 完整送审

- [Blender 原生模型](../../../../assets/suzu_v9_gate1.blend) · [GLB 便携模型](../../../../assets/suzu_v9_gate1.glb)
- Blender 用同一场景和骨架，第 1 帧是站姿，第 25 帧是深蹲。GLB 保留两姿的骨骼与衣料变形，直接来自该原生资产，不是两张静态人像。
- 原生文件 SHA-256：`37e149130332fc12ed1cef2b6580d5a84d771004c2b35e8ebd9f640c783f8327`
- GLB 文件 SHA-256：`86260857282471d258d5ae497b5629d4514d8ecaf3380b415a5e0296a1f12dd3`

## 全身五视角

| 姿态 | 正面 | 斜前 45° | 左侧 | 右侧 | 背面 |
| --- | --- | --- | --- | --- | --- |
| 站姿 · Blender Cycles 128 | [正](native/stand_front.png) | [45°](native/stand_threequarter.png) | [左](native/stand_left.png) | [右](native/stand_right.png) | [背](native/stand_back.png) |
| 站姿 · 离线 WebGL | [正](web/stand_front.png) | [45°](web/stand_threequarter.png) | [左](web/stand_left.png) | [右](web/stand_right.png) | [背](web/stand_back.png) |
| 深蹲 · Blender Cycles 128 | [正](native/crouch_front.png) | [45°](native/crouch_threequarter.png) | [左](native/crouch_left.png) | [右](native/crouch_right.png) | [背](native/crouch_back.png) |
| 深蹲 · 离线 WebGL | [正](web/crouch_front.png) | [45°](web/crouch_threequarter.png) | [左](web/crouch_left.png) | [右](web/crouch_right.png) | [背](web/crouch_back.png) |

## 六组近景

1. 生理屈肘及腕入内翻袖：[左肘](details/01_elbow_L.png) · [右肘](details/01_elbow_R.png) · [左腕](details/01_wrist_L.png) · [右腕](details/01_wrist_R.png)
2. 真焊接肩袖：[左肩](details/02_shoulder_L.png) · [右肩](details/02_shoulder_R.png)
3. 双膝 125° 同模型技术压力：[左膝](details/03_bent_hosiery_L.png) · [右膝](details/03_bent_hosiery_R.png)。这是同一绑架与下装网格的独立技术复现，在非正式压力姿势检视袜面和接缝。
4. 不透明安全裤实物：[正面](details/04_shorts_front.png) · [斜前](details/04_shorts_threequarter.png)。同一原生件技术隔离拍摄；它在正式深蹲的实测贴身余量为 1.536–2.486 mm。
5. 深蹲裙褶、两条共织金线和米白镂空花边：[斜前](details/05_skirt_gilt_lace_front45.png) · [斜后](details/05_skirt_gilt_lace_rear45.png)
6. 衣领、颈肩及右侧胸口：[正面](details/06_collar_front.png) · [斜前](details/06_collar_threequarter.png) · [右侧](details/06_collar_right.png)

## 冷开检查

原生与 GLB 均已独立重开。GLB 在 Blender 冷导回两姿，受检表面最大世界坐标偏差不到 0.010 mm；8 张签版脸部 PNG 原字节未变。两姿实测各 76 组几何接触均为 0；所见两个侧视灰小面是两腿之间的真实背景。深蹲双肘约 +76°、+75°；站姿指尖至裙边约 9.6、10.6 mm。详见[几何核验](geometry_checks.json)和[图像字节清单](image_manifest.json)。

这些是第一关的模型与两种姿势送审，不是动作库。请用两件原文件执行独立验收。
