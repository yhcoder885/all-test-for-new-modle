# 星野铃 V8 · Gate 2 送审

- [九动作实拍总览](game_locomotion_showcase_1080p.mp4)：四个同步物理视角，1920×1080、30 fps、932 帧（31.067 秒）。移动镜头使用 1 米主刻度，标题独立放在底栏。
- [九宫格](game_actions_contact_sheet.png)：9 张各来自本次实拍的原始画格。
- [逐动作证据](gate2_evidence.json)：源样本指纹与范围、真实接地、衣料长度、关节矫正、原帧与两件完整资产。未播放每条的独立右端状态。
- [完整 Blend 与 GLB 无损分卷](../../assets/v8_gate2_exact/manifest.json)：同一个可选动作角色，九条新动作和签收的 `Dance_20s`。旧舞本体保留原样。

## 恢复原件

在仓库根目录运行：

```sh
python tools/v8/physics/pack_gate1_assets.py restore --parts assets/v8_gate2_exact --out restored-v8-gate2
```

程序逐片校验并在恢复后核对整件 SHA-256。原生冷验使用 Blender 4.3.2，便携件为标准 glTF 2.0。两件可独立打开，不依赖原始动捕文件。

本段是逐条展示，不是在演示游戏的实时状态机。同一游戏动作内没有改变原播帧数。若仓库播放副本受大小限制重新编码，另有 [播放副本校验](review_video_transport.json)；逐相验收使用原影片和真实 30 Hz 画格。

动作来源：José Luis Pontón / JLPM22 MotionMatching MIT 项目内含示例、Bandai Namco Research Inc. Motiondataset 1 CC BY-NC 4.0；具体版本、起讫帧和来源条款见证据文件。不随包分发原始 BVH/动捕样本。
