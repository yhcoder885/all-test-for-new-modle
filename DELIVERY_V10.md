# 星野铃（Hoshino Suzu）V10 · 全里程碑生产交付清单

- **分支**：`feat/anime-girl-3d`（仓库 `yhcoder885/all-test-for-new-modle`）
- **交付范围**：完整接管并一次性走通 **Milestone 1 → Milestone 4**，满足全部 Stage A-2 用户门禁、纯 glTF 2.0 LBS + Morph Targets 跨引擎可移植性规范与无头 Chrome Three.js WebGL2 冷启 1:1 实测。

## 一、核心交付文件与 SHA-256 校验

| 交付项 | 仓库路径 | 规格摘要 | SHA-256 |
| --- | --- | --- | --- |
| 最终 Blender 工程 | [`assets/suzu_v10_final.blend`](assets/suzu_v10_final.blend) | 51 MB（无损压缩）；全套打包贴图 + 82 骨骼 + 6 组关节修正驱动 + 58 原生表情 + 烘焙 `Suzu_V10_RunStop_Wave` 物理动作 | `8f86e4c8e79694a0f29da8bb5256318886f20af2490935c554d6a708f0be63b6` |
| 最终动画 GLB | [`assets/suzu_v10_final.glb`](assets/suzu_v10_final.glb) | 62 MB；纯 glTF 2.0 LBS（零 DQS）、82 骨骼、480 形态键图元、内置 `Suzu_V10_RunStop_Wave` 动作；Chrome WebGL2 零报错实测通过 | `b3141f6599d85841ab68abc047ef280f894303c7abd7ec51ecae18f77e7df112` |
| 原创 V3.1 手部工程/GLB | [`previews/v10_hands/Suzu_V10_Hands_LR.blend`](previews/v10_hands/Suzu_V10_Hands_LR.blend) / [`.glb`](previews/v10_hands/Suzu_V10_Hands_LR.glb) | 11,328 纯四边面（0 三角/0 非流形）、17 骨独立绑定、左右手各自独立 360° 转台验证 | `13cb2716...` / `e50cff5c...` |
| 素体绑定 GLB | [`previews/v10_body/Suzu_V10_Body_Rig.glb`](previews/v10_body/Suzu_V10_Body_Rig.glb) | 5.39 MB；签收 R59.1 D 闭口素体 + 嫁接 V3.1 双手 + 58 表情 Face + 暖瓷白 Skin D + 53 骨 VRM + 6 组关节修正形态键 | `db6e778976501a60613e14293b441f83b49a4bd3b917bae4dda161fc06aff6c5` |
| Physics OFF vs ON 对比视频 | [`previews/v10_final/Suzu_V10_RunStop_Phys_OFF_vs_ON.mp4`](previews/v10_final/Suzu_V10_RunStop_Phys_OFF_vs_ON.mp4) | 48 帧 @ 24 fps 锁定世界机位分屏（0.25m/1.0m 网格地面实测位移 `0.788 m`） | `d7667956977f768a795c40c36205d423d2632889380a359839fe86bb122549ef` |
| 全身着装 360° 转台视频 | [`previews/v10_final/Suzu_V10_Clothed_360_720p24.mp4`](previews/v10_final/Suzu_V10_Clothed_360_720p24.mp4) | 36 帧 @ 24 fps 完整全身着装 360° 展示 | `d138c2a90efac6032453554521b7a527891e6f64edb84a9c4ef70a7634ae958d` |

完整校验清单见 [`SHA256SUMS_V10.txt`](SHA256SUMS_V10.txt)。

## 二、全里程碑实测指标与盲审证据

| 验证项 | 实测结果 | 证据文件 |
| --- | --- | --- |
| **M1 原创动漫双手** | 左右手各 `11,328` 纯四边面（`0` 三角面、`0` 非流形），解析 `smin` SDF 拟合中位误差 `0.000 mm`；左右手分别独立渲染 48 帧 360° 转台视频 | [`previews/v10_hands/audit_hands_LR_v31.jpg`](previews/v10_hands/audit_hands_LR_v31.jpg), [`Suzu_Hand_L_360_720p24.mp4`](previews/v10_hands/Suzu_Hand_L_360_720p24.mp4), [`Suzu_Hand_R_360_720p24.mp4`](previews/v10_hands/Suzu_Hand_R_360_720p24.mp4) |
| **M2 素体与 6 组关节修正** | `65°/118°` 深弯膝 300% 放大零腘窝尖刺台阶、`130°` 高举臂与 `105°` 屈肘零肩部跳变、`112°` 深蹲自然无穿插 | [`previews/v10_body/audit_m2_final.jpg`](previews/v10_body/audit_m2_final.jpg) |
| **M3 全身学院制服 + 刚性鞋 + 丝滑发** | 外西装/白衬衫/暗里衬严格分层零穿模；16 褶外裙与象牙白蕾丝衬裙间隔 `≥5.5 mm`；24 mm 粗跟玛丽珍鞋 `Y ≤ +0.062` 100% `Foot` 刚性权重零香蕉弯折；穿袜 118° 深弯膝零漏肤；鞋内脚背无缝衔接深蓝长袜 | [`previews/v10_clothed/audit_m3_final.jpg`](previews/v10_clothed/audit_m3_final.jpg) |
| **M4 落地运动 + 物理 OFF/ON + 抗抖动** | 真实位移 `0.788 m`；全序列接地误差 `0.000 mm`；急停驻足双跟/前掌离地 `0.000 mm`；驻足质心二阶抖动 `0.179 px`（`< 1.0 px` 门禁）；后发柔顺 S 弧飘动与裙摆动态防腿穿插 | [`previews/v10_final/strip_phys_off_vs_on.jpg`](previews/v10_final/strip_phys_off_vs_on.jpg), [`strip_shoe_ground_300pct.jpg`](previews/v10_final/strip_shoe_ground_300pct.jpg), [`m4_motion_qa_report.json`](previews/v10_final/m4_motion_qa_report.json) |
| **M4 手部触裙局部布料形变** | 右掌轻压右前裙褶 `21.3 mm` 触发局部 `R = -1.6° / FR = -5.3°` 凹陷并弹性回弹，对侧 `L = 0.0° / B = 0.0°` 完全静止，零手指穿插与安全裤露底 | [`previews/v10_final/strip_hand_skirt_final.jpg`](previews/v10_final/strip_hand_skirt_final.jpg), [`hand_skirt_contact_log.json`](previews/v10_final/hand_skirt_contact_log.json) |
| **M4 无头 Chrome Three.js WebGL2 冷启** | `passed = True`；`0` 控制台报错 / `0` 页面报错 / `0` 网络错误 / `0` WebGL2 错误；82 骨骼、480 形态键与原生 `Suzu_V10_RunStop_Wave` 实时播放、深蓝漆皮鞋与丝滑银紫发 1:1 一致 | [`previews/v10_final/webgl2_parity_sheet.jpg`](previews/v10_final/webgl2_parity_sheet.jpg), [`webgl2_parity_report.json`](previews/v10_final/webgl2_parity_report.json) |

## 三、完整可复现代码路径

- **Milestone 1（原创手部）**：[`tools/v10_hands/build_anime_hands.py`](tools/v10_hands/build_anime_hands.py)
- **Milestone 2（素体与绑定）**：[`tools/v10_body/build_v10_body_rig.py`](tools/v10_body/build_v10_body_rig.py)
- **Milestone 3（全身着装与精修）**：[`tools/v10_clothed/assemble_v10_clothed.py`](tools/v10_clothed/assemble_v10_clothed.py), [`tools/v10_clothed/polish_v10_clothed_v31.py`](tools/v10_clothed/polish_v10_clothed_v31.py)
- **Milestone 4（落地动作/多子步物理/局部接触/WebGL2 实测）**：[`tools/v10_motion/run_motion_and_physics.py`](tools/v10_motion/run_motion_and_physics.py), [`tools/v10_motion/compose_m4_deliverables.py`](tools/v10_motion/compose_m4_deliverables.py), [`tools/v10_motion/verify_hand_skirt_local_contact.py`](tools/v10_motion/verify_hand_skirt_local_contact.py), [`tools/v10_motion/verify_webgl2_parity.py`](tools/v10_motion/verify_webgl2_parity.py)
