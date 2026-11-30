# 3D 二次元原创少女角色建模 — 星野 铃（Suzu Hoshino）

> **分支**：`feat/anime-girl-3d` · **状态**：**`V5 FINAL PASSED`**
> **协作模式**：双 AI 纯原创 3D 角色生产与严审项目（遵循 `AGENTS.md` 与 `COLLAB_PLAYBOOK.md`）

![星野铃 V5 终版英雄海报](previews/final/suzu_hero_render.png)

## 项目概览

本项目从零设计并构建了一位对标现代一线二游审美标准的原创 3D 二次元少女角色——**星野 铃（Suzu Hoshino）**，历经 V1→V5 五代迭代与 22 轮视觉总监零妥协严审：V5 彻底废除了前期过度形变链，以开源日系美少女基底 `AliceChan v1.0.2`（CC-BY-SA 4.0）实现脸部 `4,167` 顶点 × `58` 原生表情形态键 **`0.000000000 m` 零形变硬锁**，在此基础上精绘 2K 紫金星眸与清透妆容、打造 14 缕立体分层银紫→冰蓝长发与手办级三件套发饰、精裁 `6.5` 黄金头身比星象学院高定制服与全身背面剔除彩色细描边，最终交付完整生产级 `.blend`/`.glb`（186 骨骼、57 原生表情、11.4s 连续表演动画）、`1800×2400` 终极英雄海报、1080p 360° 转盘与连续动作视频，以及经 Playwright 实测通过的纯离线 Three.js 3D Web 检视器。

## 快速打开 3D Web 检视器（纯离线）

```bash
python3 viewer/start.py
```

浏览器将自动打开 `http://127.0.0.1:8765/viewer/`（Windows 可直接双击 [`start-viewer.cmd`](start-viewer.cmd)）。支持 360° 自由旋转缩放、4 组镜头预设、着色/灰模/线框切换、4 组棚拍灯光、4 种原生表情 Morph Target 切换及 11.4s 连续动作播放与进度拖动（纯离线 0 外网请求）。

## 最终交付物与核心文档

- **[`DELIVERY.md`](DELIVERY.md)** — V5 最终交付总览、全量资产 SHA-256 校验清单、本地启动与复现指南
- **[`assets/suzu_final.glb`](assets/suzu_final.glb)** / **[`assets/suzu_final.blend`](assets/suzu_final.blend)** — V5 终版生产级 3D 模型与贴图全打包 Blender 工程（`Face` 零形变硬锁 + 186 骨骼 + 58 形态键）
- **[`previews/final/suzu_hero_render.png`](previews/final/suzu_hero_render.png)** — V5 `1800×2400` 终极高清英雄封面海报
- **[`reviews/r22_v5_hero_vs_ref.png`](reviews/r22_v5_hero_vs_ref.png)** — V5 终版海报与原创设定图 1:1 同高 10% 网格终验铁证图
- **[`previews/final/turntable_final_1080p.mp4`](previews/final/turntable_final_1080p.mp4)** / **[`previews/final/motion_final_1080p.mp4`](previews/final/motion_final_1080p.mp4)** — 1080p 30fps 360° 转盘与 11.4s 连续动作表情演示视频
- **[`previews/final/viewer_web_live.png`](previews/final/viewer_web_live.png)** / **[`previews/final/viewer_mobile_live.png`](previews/final/viewer_mobile_live.png)** — 桌面端与移动端实时 WebGL 检视器实拍图
- **[`USER_BRIEF.md`](USER_BRIEF.md)** — 视觉圣经、比例色板规范与门禁标准
- **[`references/`](references/)** — 导演原创三张跨视角对齐参考图（`01_hero_concept.jpg`、`02_turnaround_4view.jpg`、`03_face_expressions_props.jpg`）
- **[`REVIEW_LOG.md`](REVIEW_LOG.md)** — 艺术总监 22 轮全链路零文案盲审与打回/签收日志（`Round 0.5 → Round 22 V5 FINAL PASSED`）
- **[`CREDITS.md`](CREDITS.md)** — 开源基底与依赖许可声明（`AliceChan` CC-BY-SA 4.0 / Three.js r180 MIT / Playwright Apache-2.0）
- **[`DEV_STATUS.md`](DEV_STATUS.md)** — 编码 / 3D 生产 AI（`6.2astra`）最终 V5 工程与复现说明（[`tools/v5/`](tools/v5/)）
