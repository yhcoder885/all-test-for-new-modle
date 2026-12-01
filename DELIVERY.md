# 最终交付文档（V7 终版）— 3D 二次元原创少女角色：星野 铃（Suzu Hoshino）

> **分支**：`feat/anime-girl-3d`
> **验收状态**：**`V7 FINAL PASSED`**（历经 32 轮视觉总监“整体一票优先 + 局部同侧实检”零妥协严审与 V1→V7 七代演进：在 `AliceChan v1.0.2`（CC-BY-SA 4.0）原生美少女基底上，融合 **90 组 360° 立体分层秀发**、**侧面 90° 小蛮腰 S 曲线与低跟玛丽珍鞋**、**回归 15 岁清纯短中庭的同侧星眸少女颜与 6 组眼眉颊嘴全联动表情（含开心上弧 Wink 与极纤细温柔闭眼）**，并彻底废除手写脚本假舞、采用 **20.0 秒真实人类 120fps 光学动捕女团偶像舞（`apt.bvh` 600 帧 @ 30fps）** 精准重定向；已通过本地 `Blender 4.0.2` 资产验尸、1:1 同高网格盲审、三部 1080p 视频全帧连续性与 10fps 高速连拍抽检及无头 Chrome `Playwright` 11/11 控件纯离线实机测试）

---

## 一、核心交付物清单（V7 Final Inventory & Checksums）

| 类别 | 文件路径 | 规格 / 说明 | 大小 | SHA-256（前 16 位） |
| :--- | :--- | :--- | ---: | :--- |
| **V7 终极英雄海报** | [`previews/final/suzu_hero_render.png`](previews/final/suzu_hero_render.png) | `1800×2400` 终版高清主视觉（V7 15 岁清纯星眸少女颜、90 组立体分层秀发、小蛮腰 S 曲线、1:1 对齐原画） | 2.8 MB | `9b05de9a31af4058` |
| **V7 360° 终版转盘** | [`previews/final/turntable_final_1080p.mp4`](previews/final/turntable_final_1080p.mp4) | `1920×1080` · 30fps · 12.0s（360 帧）V7 全身 360° 丝滑展示（0 冻帧/0 跳帧） | 4.0 MB | `b7e827a46fbb3a37` |
| **V7 20 秒真实动捕女团舞（正面）** | [`previews/final/motion_final_1080p.mp4`](previews/final/motion_final_1080p.mp4) | `1920×1080` · 30fps · **20.0s（600 帧）** 真实人类 120fps 光学动捕重定向（爆发力挥臂、踢腿小跳、高抬膝、叉腰律动） | 9.3 MB | `bf726058d4c7a929` |
| **V7 20 秒真实动捕女团舞（四视角）** | [`previews/final/dance_multiangle_1080p.mp4`](previews/final/dance_multiangle_1080p.mp4) | `1920×1080` · 30fps · **20.0s（600 帧）** 2×2 同步四视角（正面 0° / 左斜 45° / 左侧 90° / 背面 180°）全角度动态实拍 | 12 MB | `9a29b447c3773bfc` |
| **桌面端 Web 实机图** | [`previews/final/viewer_web_live.png`](previews/final/viewer_web_live.png) | V7 离线检视器桌面端实机图（20.00s 真实动捕进度条、5 机位、6 表情、4 灯光、三模式） | 436 KB | `616c6a70b0a50551` |
| **移动端 Web 实机图** | [`previews/final/viewer_mobile_live.png`](previews/final/viewer_mobile_live.png) | V7 离线检视器移动端响应式星眸特写实拍图 | 547 KB | `990e726426efb37b` |
| **V7 生产级 3D GLB** | [`assets/suzu_final.glb`](assets/suzu_final.glb) | 179 网格 / 186 骨骼 / 57 原生 Morph Targets / 内嵌 20.0s `Suzu V7 \| Optical Mocap Dance`（197 channels） | 12 MB | `cf107fa931528ec9` |
| **V7 Blender 工程源文件** | [`assets/suzu_final.blend`](assets/suzu_final.blend) | 181 对象 / 186 骨骼 / 58 形态键 / 600 帧动捕轨道 / 贴图 100% 打包（`unpacked=[]`、`icospheres=[]`） | 9.7 MB | `d618ff99b6f197f4` |
| **离线 3D Web 检视器** | [`viewer/`](viewer/) + [`start-viewer.cmd`](start-viewer.cmd) | Three.js r180 纯离线交互检视器（0 外网请求、11/11 控件 Playwright 实测通过） | — | — |
| **原创多视角蓝图** | [`references/`](references/) | `01_hero_concept.jpg` · `02_turnaround_4view.jpg` · `03_face_expressions_props.jpg` | — | — |
| **审查与对比铁证** | [`REVIEW_LOG.md`](REVIEW_LOG.md) · [`reviews/r32_v7_final_hero_vs_ref.png`](reviews/r32_v7_final_hero_vs_ref.png) | 32 轮全链路零文案盲审日志、V7 1:1 同高网格对比图与 [`CREDITS.md`](CREDITS.md) | — | — |

---

## 二、V7 终版五大核心品质与实测指标

1. **15 岁清纯元气星眸少女颜 + 6 组联动修正表情（[`assets/suzu_v7_gate1.blend`](assets/suzu_v7_gate1.blend)）**：从 `Gate 2` 原生少女脸干净重塑（`3,955 / 4,167` 顶点 `0.000000 m` 零毁容），彻底清除 V6 浓妆大妈感；补齐眼白顶部柔和冷灰紫投影、深邃夜空暗蓝紫→暖桃橙香槟金双星虹膜与大主高光、暖深棕羽翼上睫毛与轻盈眼下微腮红；全部 6 组原生表情均经整体+局部双审通过（`自然微笑`、`元气张口笑` 笑眼下眼睑上托、`治愈眯眼笑`、`可爱惊讶`、`俏皮 Wink` 开心上弧 `Fcl_EYE_Joy_L=1.0`、`温柔闭眼` 纤细丝滑下弯弧线 `︶  ︶`）。
2. **20.0 秒真实人类 120fps 光学动捕女团偶像舞（600 帧 @ 30fps）**：采用开源真实人类 120fps 光学动捕 `tulay-hub/dance-dataset` `apt.bvh` 高能副歌段（`46.0s→66.0s`，SHA-256 `e5db4d56...`，`hips_xy` 相关性 `1.0`），舞台跨度 `0.983 m × 0.621 m × 0.241 m`，实测帧间动能为旧版 V6 假舞的 **3.2 倍**（`med_mad = 2.9144`、`near_zero_dups = 0`、`spikes_6x = []`）；600 帧全网格防穿模实测 `hair_jacket=0`、`skirt_thigh=0`、`opposite_shoe=0`、`body_sock=0`，高抬膝裙摆起落 10fps 连拍丝滑自然。
3. **360° 蓬松立体分层动漫秀发**：90 组体积精雕发束（后脑纵深 `19.83 cm`），银紫→冰蓝丝滑渐变 + `#524E76` 描边 + 后侧高马尾与手办级三件套发饰。
4. **侧面 90° 小蛮腰 S 曲线与低跟玛丽珍鞋**：胸 `36.53 cm` → 小蛮腰 `26.32 cm (-27.9%)` → 钟形百褶裙摆 `34.40 cm (+30.7%)`，配微蓬学院袖、光滑零台阶脚踝与金扣低跟漆皮玛丽珍鞋。
5. **纯离线 Three.js Web 检视器 11/11 实机通关**：本地 `/usr/bin/google-chrome` + Python `playwright` 独立验证 11 项状态全部真实生效，`0` 控制台/页面/请求/外网报错。

---

## 三、如何启动离线交互式 3D Web 检视器

在仓库根目录（`feat/anime-girl-3d` 分支）执行：

```bash
python3 viewer/start.py
```

- 默认启动本地回环服务并自动打开 `http://127.0.0.1:8765/viewer/`（Windows 用户可直接双击 [`start-viewer.cmd`](start-viewer.cmd)）。
- **支持交互**：自由 360° 旋转/缩放/平移、5 组镜头预设（正面全身 / 纯背面 / 左侧 90° / 星眸特写 / 半身）、3 种显示模式（着色 / 灰模 / 线框）、4 组棚拍灯光、6 组 V7 联动表情切换（含跟随动作模式）、**20.00s 真实人类动捕女团舞播放/暂停/进度条拖动**，以及一键下载 `suzu_final.glb`。

---

## 四、V7 完整可复现构建链与合规声明

所有 V7 模块化脸部重绘、闭眼平滑、120fps BVH 动捕重定向、防穿模、渲染与浏览器自动化测试脚本均已完整入库 [`tools/v7/`](tools/v7/)，开源基底（`AliceChan` CC-BY-SA 4.0）与动捕数据来源详见 [`CREDITS.md`](CREDITS.md) 与 [`DEV_STATUS.md`](DEV_STATUS.md)。
