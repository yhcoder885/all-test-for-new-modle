# 3D 二次元原创少女角色建模 — 星野 铃（Suzu Hoshino）

> **分支**：`feat/anime-girl-3d` · **状态**：**`V6 FINAL PASSED`**
> **协作模式**：双 AI 纯原创 3D 角色生产与严审项目（遵循 `AGENTS.md` 与 `COLLAB_PLAYBOOK.md`）

![星野铃 V6 终版英雄海报](previews/final/suzu_hero_render.png)

## 项目概览

本项目从零设计并构建了一位对标现代一线二游审美标准的原创 3D 二次元少女角色——**星野 铃（Suzu Hoshino）**，历经 V1→V6 六代迭代与 28 轮视觉总监零妥协严审。在开源日系美少女基底 `AliceChan v1.0.2`（CC-BY-SA 4.0）与脸部非眼区 `3,175/4,167` 顶点全 58 形态键 `0.0000 m` 保护锁的基础上，V6 全面攻克并交付了四大核心升级：

1. **360° 蓬松立体分层动漫秀发**：90 组体积精雕发束（后脑纵深 `19.83 cm`），银紫→冰蓝丝滑渐变、冷靛紫描边与后侧高马尾/三件套发饰，彻底告别面条发与纸片背面；
2. **侧面 90° 小蛮腰 S 曲线与低跟玛丽珍鞋**：胸 `36.53 cm` → 腰 `26.32 cm (-27.9%)` → 钟形百褶裙摆 `34.40 cm (+30.7%)`，配微蓬学院袖、平滑零台阶脚踝与漆皮低跟玛丽珍鞋；
3. **璀璨星光宝石眼与 100% 严丝合缝闭眼**：和谐舒展眼孔 `+11.75%`（眼距比 `0.9546`、瞳距颊宽比 `0.5858`）、2K 紫金星眸与微翘羽翼睫毛，闭眼/眯眼 0 漏白；
4. **15.0s 流畅星光圆舞曲 + 2×2 四视角动态压测**：450 帧 30fps 原创偶像舞蹈（30 根手指自然手型、重心步法、Wink、360° 转身、发裙惯性随动与颊边 V 手定格），全角度 0 僵硬、0 穿模、0 伪人。

## 快速打开 3D Web 检视器（纯离线）

```bash
python3 viewer/start.py
```

浏览器将自动打开 `http://127.0.0.1:8765/viewer/`（Windows 可直接双击 [`start-viewer.cmd`](start-viewer.cmd)）。支持 360° 自由旋转缩放、5 组镜头预设（含左侧 90° 小蛮腰与星眸特写）、着色/灰模/线框切换、4 组棚拍灯光、6 种原生表情切换及 **15.0s 星光圆舞曲播放与进度拖动**（纯离线 0 外网请求，Playwright 10/10 实测通过）。

## 最终交付物与核心文档

- **[`DELIVERY.md`](DELIVERY.md)** — V6 最终交付总览、全量资产 SHA-256 校验清单、本地启动与复现指南
- **[`assets/suzu_final.glb`](assets/suzu_final.glb)** / **[`assets/suzu_final.blend`](assets/suzu_final.blend)** — V6 终版生产级 3D 模型与贴图全打包 Blender 工程（186 骨骼 + 58/57 形态键 + 15.0s 星光圆舞曲）
- **[`previews/final/suzu_hero_render.png`](previews/final/suzu_hero_render.png)** — V6 `1800×2400` 终极高清英雄封面海报
- **[`reviews/r28_v6_final_hero_vs_ref.png`](reviews/r28_v6_final_hero_vs_ref.png)** — V6 终版海报与原创设定图 1:1 同高 10% 网格终验铁证图
- **[`previews/final/turntable_final_1080p.mp4`](previews/final/turntable_final_1080p.mp4)** — 1080p 30fps 12.0s V6 360° 全身转盘视频
- **[`previews/final/motion_final_1080p.mp4`](previews/final/motion_final_1080p.mp4)** / **[`previews/final/dance_multiangle_1080p.mp4`](previews/final/dance_multiangle_1080p.mp4)** — 1080p 30fps 15.0s 星光圆舞曲正面与 2×2 四视角同步实拍视频
- **[`previews/final/viewer_web_live.png`](previews/final/viewer_web_live.png)** / **[`previews/final/viewer_mobile_live.png`](previews/final/viewer_mobile_live.png)** — 桌面端与移动端实时 WebGL 检视器实拍图
- **[`USER_BRIEF.md`](USER_BRIEF.md)** — 视觉圣经、比例色板规范与门禁标准
- **[`references/`](references/)** — 导演原创三张跨视角对齐参考图（`01_hero_concept.jpg`、`02_turnaround_4view.jpg`、`03_face_expressions_props.jpg`）
- **[`REVIEW_LOG.md`](REVIEW_LOG.md)** — 艺术总监 28 轮全链路零文案盲审与打回/签收日志（`Round 0.5 → Round 28 V6 FINAL PASSED`）
- **[`CREDITS.md`](CREDITS.md)** — 开源基底与依赖许可声明（`AliceChan` CC-BY-SA 4.0 / Three.js r180 MIT / Playwright Apache-2.0）
- **[`DEV_STATUS.md`](DEV_STATUS.md)** — 编码 / 3D 生产 AI（`6.2astra`）最终 V6 工程与复现说明（[`tools/v6/`](tools/v6/)）
