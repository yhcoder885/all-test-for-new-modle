# 星野铃 V8.1 · 角色与展示

分支：`feat/anime-girl-3d`。前两关的动作与物理验收记录见 [审片日志](REVIEW_LOG.md)；本页的校验值对应本分支的直接交付文件。


V8.1 的十轨单文件、离线时间轴、K 第 53 帧封面与 360° 转台已更新。下表九条游戏动作总览暂列签收的 V8 历史成片；V8.1 的 1,067 帧四视角总览渲染完成后将在两处路径同时替换。原舞保持不变。

## 资产与展示

| 项目 | 文件 | 规格 | 字节 | SHA-256 |
| --- | --- | --- | ---: | --- |
| Blender 工程 | [`suzu_final.blend`](assets/suzu_final.blend) | 单文件；贴图、骨架和动作轨都已打包 | 28,553,016 | `3febc7a3ccb87f43b27a8c8db0e09aeb362eb869c1fe769715d7a9f765881c0b` |
| GLB 模型 | [`suzu_final.glb`](assets/suzu_final.glb) | 单文件；十条动作、11 组关节修正、57 个原生表情 | 32,973,752 | `dfc806129979f5bf49288123f416d54ccd80b5cf66a48d9fa524370238636152` |
| 正面舞蹈 | [`motion_final_1080p.mp4`](previews/final/motion_final_1080p.mp4) | 1080p30 · 20.000 秒 | 8,907,917 | `3cf9f0143ca512ca079e2d007cf1975996c42b4af8ab42fe209609013261b7ef` |
| 四视角舞蹈 | [`dance_multiangle_1080p.mp4`](previews/final/dance_multiangle_1080p.mp4) | 1080p30 · 20.000 秒 | 11,703,734 | `8d74630d526d996ddeb57b2c074ee0ee04184969a57413aed1c670c8cde73923` |
| 九条游戏动作（V8 历史版） | [`game_locomotion_showcase_1080p.mp4`](previews/final/game_locomotion_showcase_1080p.mp4) | 1080p30 · 31.067 秒 | 10,393,416 | `f29764375dc935f6990e073d1e878e06994cc13276ac2f1e2d5324dcf75c478d` |
| 360° 转台 | [`turntable_final_1080p.mp4`](previews/final/turntable_final_1080p.mp4) | 1080p30 · 12.000 秒 | 3,596,897 | `52fab6402efe6f5cc28164eef20e1ec3b607eac289ba6f8332edcc7b2e98680a` |
| 角色封面 | [`suzu_hero_render.png`](previews/final/suzu_hero_render.png) | 1800 × 2400 | 643,451 | `1b35e13f4ec34d4db25cae56bac4d929566f63cf973c693b7df24597eecdf7fd` |

轻量版 GLB 内含原 Blender 工程逐轨打包的 16 位衣料图集。随包检视器读取 `SUZU_physical_surface_cache` 扩展，还原衣面，不额外下载图集；Blender 工程独立自带原始衣料求值。需要通用 glTF 阅读器的原标准动作库可从 [Gate 2 原件清单](assets/v8_gate2_exact/manifest.json) 还原。

## 十条动作

| 轨道 | 动作 | 展示帧数（30 fps） |
| --- | --- | ---: |
| `Dance_20s` | 20 秒偶像舞 | 600 |
| `01_Idle` | 待机 | 255 |
| `02_EasterEgg_Cheer` | 彩蛋：挥手 | 146 |
| `03_EasterEgg_Bow` | 彩蛋：鞠躬 | 204 |
| `04_Walk` | 行走 | 120 |
| `05_Walk_Stop` | 走停 | 75 |
| `06_Walk_to_Run` | 走转跑 | 60 |
| `07_Run` | 奔跑 | 72 |
| `08_Run_to_Walk` | 跑转走 | 60 |
| `09_Run_Stop` | 跑步急停 | 75 |

表中帧数是视频展示长度。各动作的真实结束姿态另存，不计入展示帧数。原始数据的固定版本、取帧窗口和使用条款见 [来源与许可](CREDITS.md)。

## 打开离线检视器

Windows 双击 [`start-viewer.cmd`](start-viewer.cmd)；也可在仓库根目录执行：

```bash
python3 viewer/start.py
```

浏览器打开 `http://127.0.0.1:8765/viewer/`。模型和运行依赖均从本地读取。点击动作或串联演示即可观察切换、角色居中和 1 m 地面网格滚动；保留表情、机位、灯光、着色/灰模/线框、播放速度和暂停。实机截图与测试记录见 [V8 检视器预览](previews/v8_final/)。

## 审查记录

- [偶像舞与身体物理](previews/v8_gate1/)
- [九条游戏动作、适配与碰撞度量](previews/v8_gate2/)
- [Round 35：第二关正式签收](https://github.com/yiggeror/all-test-for-new-modle/commit/71f89099ba11be700e47e75711f67ce840a56814)
- [Round 35.5：检视器界面签收与实时地速完善](https://github.com/yiggeror/all-test-for-new-modle/commit/e2a46a0a43e040f1bd7355ce6d2d606a6dfbe531)
