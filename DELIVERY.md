# 最终交付文档（V5 终版）— 3D 二次元原创少女角色：星野 铃（Suzu Hoshino）

> **分支**：`feat/anime-girl-3d`
> **验收状态**：**`V5 FINAL PASSED`**（历经 22 轮视觉总监零妥协严审、彻底废除 V2–V4 畸形形变链并切换经本地 Blender 实测验真的 `AliceChan v1.0.2` 零形变美少女基底；已通过 `0.000000000 m` 脸部顶点零形变核验、1:1 同高网格盲审、双 1080p 视频全帧抽检、`trimesh`/`Blender 4.0.2` 资产验尸及无头 Chrome `Playwright` 9 控件实机测试）

---

## 一、核心交付物清单（V5 Final Inventory & Checksums）

| 类别 | 文件路径 | 规格 / 说明 | 大小 | SHA-256（前 16 位） |
| :--- | :--- | :--- | ---: | :--- |
| **V5 终极英雄海报** | [`previews/final/suzu_hero_render.png`](previews/final/suzu_hero_render.png) | `1800×2400` 终版高清主视觉渲染（1:1 对齐原画比例、歪头美少女颜、自然手肘） | 3.5 MB | `c81ce1409e9b6747` |
| **V5 360° 终版转盘** | [`previews/final/turntable_final_1080p.mp4`](previews/final/turntable_final_1080p.mp4) | `1920×1080` · 30fps · 7.6s（228 帧）全身 360° 匀速展示 | 2.0 MB | `294ae55902890779` |
| **V5 连续动作表情演示** | [`previews/final/motion_final_1080p.mp4`](previews/final/motion_final_1080p.mp4) | `1920×1080` · 30fps · 11.4s（342 帧）待机/眨眼/4 表情/挥手/自然回落 | 2.2 MB | `e8547bc66b6ca3ec` |
| **桌面端 Web 实机图** | [`previews/final/viewer_web_live.png`](previews/final/viewer_web_live.png) | 着色全身 / 哑光灰模 / 实时线框 / 彩色描边特写四联实机图 | 705 KB | `d6373e62c96a9a25` |
| **移动端 Web 实机图** | [`previews/final/viewer_mobile_live.png`](previews/final/viewer_mobile_live.png) | 响应式移动端实机布局与双指交互验证图 | 121 KB | `e142a00c8eaea88e` |
| **V5 生产级 3D GLB** | [`assets/suzu_final.glb`](assets/suzu_final.glb) | 186 骨骼 / 57 原生面部表情 / 11.4s 连续动画 / 全身背面剔除彩色描边 | 7.7 MB | `3ba801c333f410db` |
| **V5 Blender 工程源文件** | [`assets/suzu_final.blend`](assets/suzu_final.blend) | `Face` 4,167 顶点 × 58 形态键 `0.000m` 零形变锁 / 186 骨骼 / 贴图 100% 打包 | 6.7 MB | `73dfebaebe40f6f6` |
| **离线 3D Web 检视器** | [`viewer/`](viewer/) + [`start-viewer.cmd`](start-viewer.cmd) | Three.js r180 纯离线交互检视器（0 外网请求、9/9 控件 Playwright 实测通过） | — | — |
| **原创多视角蓝图** | [`references/`](references/) | `01_hero_concept.jpg` · `02_turnaround_4view.jpg` · `03_face_expressions_props.jpg` | — | — |
| **审查与对比铁证** | [`REVIEW_LOG.md`](REVIEW_LOG.md) · [`reviews/r22_v5_hero_vs_ref.png`](reviews/r22_v5_hero_vs_ref.png) | 22 轮全链路零文案盲审日志、V5 1:1 同高网格对比图与 [`CREDITS.md`](CREDITS.md) | — | — |

---

## 二、V5 彻底重构核心突破与实测指标

- **原生零形变一线日系美少女颜（彻底终结“大妈睿智脸 / 伪人”）**：基于开源美少女基底 `AliceChan v1.0.2`（`yuna0x0`，CC-BY-SA 4.0）实施 **SHA-256 脸部顶点与 58 形态键硬锁**（本地 Blender 实测 `raw_delta = 0.000000000 m`、`max_sk_rigid = 0.000000000 m`），仅在其原 UV 上精绘 2K 星夜紫→暖琥珀金星眸、深紫棕猫眼羽翼上睫毛、银紫眉与清透白瓷粉嫩肌，配背面剔除暖棕下颌细描边（`#6E4242`）；在 `250 px` 同高 25px 网格 50% 叠图中与 [`03_face_expressions_props.jpg`](references/03_face_expressions_props.jpg) 正面/3/4/90° 侧颜毫米级贴合。
- **14 缕立体分层银紫→冰蓝发型与手办级三件套发饰**：14 缕独立分层空气刘海 + 饱满弯钩呆毛 + 后披瀑布长发 + 角色左侧高位 5 缕 S 浪单马尾（配清晰 `#524E76` 冷靛紫背面剔除描边与下段冰蓝渐变），搭配 3D 倒角鎏金新月、多面蓝宝石四角星双发夹与 34 段柔和折褶深蓝缎面蝴蝶结。
- **黄金 6.5 头身修长少女身材与星象学院高定制服**：`32.3 mm` 秀气短脖（0 长颈鹿脖）、`252.9 mm` 柔美窄溜肩（0 垫肩）、柔和微蓬西装袖、饱满双金星领结与立体星盘胸针、双金边钟形百褶裙 + 白荷叶衬裙、严丝合缝贴腿右大腿金星袜环、零露白光滑漆皮玛丽珍鞋，以及全身统一的暖棕/冷靛紫/深绀背面剔除细描边。
- **186 骨骼原生表演动画与自然解剖姿态**：英雄海报与 11.4s 连续动作视频中手肘严格朝后 `+Y`（0 反关节折臂）、手指自然柔和微曲、举手挥手与回落全程 0 穿模。

---

## 三、如何启动离线交互式 3D Web 检视器

在仓库根目录（`feat/anime-girl-3d` 分支）执行：

```bash
python3 viewer/start.py
```

- 默认启动本地回环服务并自动打开 `http://127.0.0.1:8765/viewer/`（Windows 用户可直接双击 [`start-viewer.cmd`](start-viewer.cmd)）。
- **纯离线运行**：Three.js r180、OrbitControls、GLTFLoader 及模型资产全部随仓库打包，实机 Playwright 验证运行时 `0` 外网请求、`0` 控制台报错、`9/9` 交互状态真实生效。
- **支持交互**：自由 360° 旋转/缩放/平移、4 组镜头预设（全身/半身/脸部特写/背面）、3 种显示模式（二次元着色/哑光灰模/随动线框）、4 组棚拍灯光、4 种 GLB 原生表情 Morph Target 实时切换与清除、11.4s 连续动作播放/暂停/拖动，以及一键下载 `suzu_final.glb`。

---

## 四、V5 完整可复现构建链与合规声明

所有 V5 模块化构建、零形变校验、渲染与浏览器自动化测试脚本均已完整入库 [`tools/v5/`](tools/v5/)，详见 [`DEV_STATUS.md`](DEV_STATUS.md) 与 [`CREDITS.md`](CREDITS.md)：

- **头部锁定与发型发饰（Step 1）**：[`tools/v5/rebuild.sh`](tools/v5/rebuild.sh) · [`assets/suzu_v5_step1.blend`](assets/suzu_v5_step1.blend)
- **星象学院制服与同高四视（Step 2A）**：[`tools/v5/rebuild_step2a.sh`](tools/v5/rebuild_step2a.sh) · [`assets/suzu_v5_step2a.blend`](assets/suzu_v5_step2a.blend)
- **终版全量重建与验尸（Step 3 Final）**：[`tools/v5/rebuild_final.sh`](tools/v5/rebuild_final.sh) · [`tools/v5/verify_locked.py`](tools/v5/verify_locked.py) · [`tools/v5/check_viewer.mjs`](tools/v5/check_viewer.mjs)
