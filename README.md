# 3D 二次元原创少女角色建模 — 星野 铃（Suzu Hoshino）

> **分支**：`feat/anime-girl-3d` · **状态**：**`V7 FINAL PASSED`**
> **协作模式**：双 AI 纯原创 3D 角色生产与严审项目（遵循 `AGENTS.md` 与 `COLLAB_PLAYBOOK.md`）

![星野铃 V7 终版英雄海报](previews/final/suzu_hero_render.png)

## 项目概览

本项目从零设计并构建了一位对标现代一线二游审美标准的原创 3D 二次元少女角色——**星野 铃（Suzu Hoshino）**，历经 V1→V7 七代迭代与 32 轮视觉总监“整体一票优先 + 局部同侧实检”零妥协严审。在开源日系美少女基底 `AliceChan v1.0.2`（CC-BY-SA 4.0）之上，V7 最终交出以下五大核心品质：

1. **15 岁清纯元气星眸少女颜与 6 组联动表情**：守住原生短中庭幼态脸廓，精绘带眼白顶部阴影的深邃夜空暗蓝紫→暖桃橙香槟金双星宝石眼与暖深棕羽翼睫毛；全 6 组表情（自然微笑 / 笑眼联动元气张口笑 / 治愈眯眼笑 / 可爱惊讶 / 开心上弧 Wink / 极纤细温柔闭眼）全部灵动自然；
2. **20.0 秒真实人类 120fps 光学动捕女团偶像舞**：彻底告别手写脚本晃动，精准重定向真实人类 120fps 光学动捕 `apt.bvh`（`46.0s→66.0s`，600 帧 @ 30fps），呈现爆发力斜向挥臂、单腿踢踏小跳、高抬膝俏皮 Wink、交叉步、宽步弹性律动与甜酷叉腰定格，600 帧全角度 0 穿模；
3. **360° 蓬松立体分层动漫秀发**：90 组体积精雕发束（后脑纵深 `19.83 cm`），银紫→冰蓝丝滑渐变、冷靛紫描边与后侧高马尾/三件套发饰；
4. **侧面 90° 小蛮腰 S 曲线与低跟玛丽珍鞋**：胸 `36.53 cm` → 腰 `26.32 cm (-27.9%)` → 钟形百褶裙摆 `34.40 cm (+30.7%)`，平滑脚踝与金扣低跟漆皮玛丽珍鞋；
5. **纯离线 Three.js 3D Web 检视器**：支持 20.00s 真实动捕舞蹈播放/拖动与 6 组 V7 表情切换，本地无头 Chrome Playwright 11/11 态实测 0 报错、0 外链。

## 快速打开 3D Web 检视器（纯离线）

```bash
python3 viewer/start.py
```

浏览器将自动打开 `http://127.0.0.1:8765/viewer/`（Windows 可直接双击 [`start-viewer.cmd`](start-viewer.cmd)）。

## 最终交付物与核心文档

- **[`DELIVERY.md`](DELIVERY.md)** — V7 最终交付总览、全量资产 SHA-256 校验清单、本地启动与复现指南
- **[`assets/suzu_final.glb`](assets/suzu_final.glb)** / **[`assets/suzu_final.blend`](assets/suzu_final.blend)** — V7 终版生产级 3D 模型与贴图全打包 Blender 工程（186 骨骼 + 58/57 形态键 + 20.0s 真实动捕女团舞）
- **[`previews/final/suzu_hero_render.png`](previews/final/suzu_hero_render.png)** — V7 `1800×2400` 终极高清英雄封面海报
- **[`reviews/r32_v7_final_hero_vs_ref.png`](reviews/r32_v7_final_hero_vs_ref.png)** — V7 终版海报与原创设定图 1:1 同高 10% 网格终验铁证图
- **[`previews/final/turntable_final_1080p.mp4`](previews/final/turntable_final_1080p.mp4)** — 1080p 30fps 12.0s V7 360° 全身转盘视频
- **[`previews/final/motion_final_1080p.mp4`](previews/final/motion_final_1080p.mp4)** / **[`previews/final/dance_multiangle_1080p.mp4`](previews/final/dance_multiangle_1080p.mp4)** — 1080p 30fps **20.0s（600 帧）** 真实人类动捕女团舞正面与 2×2 四视角同步实拍视频
- **[`previews/final/viewer_web_live.png`](previews/final/viewer_web_live.png)** / **[`previews/final/viewer_mobile_live.png`](previews/final/viewer_mobile_live.png)** — 桌面端与移动端实时 WebGL 检视器实拍图
- **[`USER_BRIEF.md`](USER_BRIEF.md)** — 视觉圣经、比例色板规范与门禁标准
- **[`references/`](references/)** — 导演原创三张跨视角对齐参考图（`01_hero_concept.jpg`、`02_turnaround_4view.jpg`、`03_face_expressions_props.jpg`）
- **[`REVIEW_LOG.md`](REVIEW_LOG.md)** — 艺术总监 32 轮全链路审查日志（`Round 0.5 → Round 32 V7 FINAL PASSED`）
- **[`CREDITS.md`](CREDITS.md)** — 开源基底、动捕数据与依赖许可声明（`AliceChan` CC-BY-SA 4.0 / `tulay-hub/dance-dataset` `apt.bvh` / Three.js r180 MIT / Playwright Apache-2.0）
- **[`DEV_STATUS.md`](DEV_STATUS.md)** — 编码 / 3D 生产 AI（`6.2astra`）最终 V7 工程与复现说明（[`tools/v7/`](tools/v7/)）
