# 星野铃 V9 | Gate 1 完整审片

| 项目 | 实际捕获 |
| --- | --- |
| 最终 Blender 深蹲 | [正面与精确45°](01_crouch_front_and_45.jpg) / [90°与背面](02_crouch_profile_and_back.jpg) |
| 最终 Blender 站姿 | [正面、侧面 V8.1→V9](03_native_stand_front_and_profile_ab.jpg) / [斜前、背面 V8.1→V9](04_native_stand_angle_and_back_ab.jpg) |
| 离线 WebGL 棚拍站姿 | [正面与45°](../wip/26_offline_stand_front_and_45.jpg) / [90°与背面](../wip/27_offline_stand_side_and_back.jpg) |
| CrouchBio1 定型／膝踝与支撑 | [实际网格与支撑图](../wip/25_crouchbio1_native_forefoot_support.jpg)；前脚平踩胫骨19.8°，后脚趾29°/抬跟56.5 mm，骨盆下沉32.3 cm |
| 已锁定细节 | [发丝与领缘](../wip/11_hair_fringe_collar_refit_wip.jpg) · [西装毛呢](../wip/12_blazer_wool_bow_ab_wip.jpg) · [208.1 mm 鞋](../wip/13_shoe_proportions_matched_ab.jpg) · [鞋腔四视](../wip/14_shoe_cavity_cad_fourviews.jpg) · [圆弧织带与双金卷口](../wip/17_woven_band_round_section_ab.jpg) · [全身材质基准](../wip/18_woven_band_worn_uniform_3q.jpg) · [棚拍调色对齐](../wip/20_native_webgl_color_match.jpg) |

### 深蹲衣层收尾

主裙前片随大腿上滑、后片垂下；多边形硬切色改为连续薄织纹，描边壳仅相机可见。两道低浮雕金线每圈 1,152 面、原生闭合并贴合求解布面。不透明内衬保留窄米白绣边，去掉先前翻出的亮白团。自然折返处线条有遮挡。

冷核：外裙总围长 +0.07844%，16 个实物单褶弧长最差 1.2828%，192 条经向母线最差 0.8720%；内衬总体 +1.0480%，腰口位移、裙骨平移为 0。外裙、内衬、蕾丝和双金线对九组身体/袜身/饰件指定碰撞目标均为 0；按 Blender 实际渲染三角面，更严格的内部折边仍有少数互触（外裙自身 7 对集中在三个邻近褶区、衣层及缝合面有局部接触），不宣称全层零。完整新姿态使用实测的解剖踝与 toe PSD，锁定 V7 原脸不变。此提交在 Gate 1 范围，没有启动 Gate 2 动作。