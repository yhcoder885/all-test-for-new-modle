# 星野铃 V8 · 第一关候审

[正面舞蹈 1080p](dance_v8_front_1080p.mp4) · [四视角舞蹈 1080p](dance_v8_multiangle_1080p.mp4) · [高抬腿同相前后对比](skirt_hair_physics_before_after.png)

两条视频都是 20.000 秒、30 fps、600 帧，无调速。对比图的第 404 帧从 0 起算，对应 Blender 第 405 帧。

## 原始工程与网页模型

两种原件都在 [无损分卷](../../assets/v8_gate1_exact/manifest.json) 中。克隆本分支后在仓库根执行：

```sh
python tools/v8/physics/pack_gate1_assets.py restore --parts assets/v8_gate1_exact --out assets
```

会校验每一份分卷与原文件的 SHA-256，生成独立可打开的 `assets/suzu_v8_gate1.blend` 和 `assets/suzu_v8_gate1.glb`。两份原件的内置项目内容不需要外链资源。

## 审片要点

- 腰到裙摆的原生实布路径最大变化 0.401%，蕾丝衬裙 0.739%；末段裙骨局部平移为 0。正面和四视角是实际求值后的同一套动作及布料。
- 膝、踝、肘的左右六个修正跟随真实弯曲角。可见袜面和衣袖同步修正，V7 原动态表情时码逐条复用。
- 深色袜边的浅点用实际像素和射线交叉确认：源模型内部保留物理净空；成片用空间超采样，避开软件实时预览的 MSAA 亮点，不隐藏网格，不改图。
- 低速窗用未滤波动捕事先固定，实测本地角抖动下降 50.83%、世界角抖动下降 50.32%；指定动作及全片峰值角速度均保留至少 93.94%。替代基准详见[量测](gate1_evidence.json)。

这是第一关完整候审件；九种游戏动作待本关签收后制作。
