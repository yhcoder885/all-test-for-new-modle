# 星野铃 V6 · 终版候审

[封面海报](previews/final/suzu_hero_render.png) · [360° 转台](previews/final/turntable_final_1080p.mp4) · [《星光圆舞曲》](previews/final/motion_final_1080p.mp4) · [同期四角](previews/final/dance_multiangle_1080p.mp4)

[Blender](assets/suzu_final.blend) · [GLB](assets/suzu_final.glb) · [离线检视器说明](viewer/README.md) · [桌面截图](previews/final/viewer_web_live.png) · [手机截图](previews/final/viewer_mobile_live.png)

## 模型与动作

1. [发型](previews/v6_gate1/hair_360_audit.png)：圆润实心分层发束，后披与高位侧马尾保留独立丝束。
2. [身形与衣鞋](previews/v6_gate2/body_silhouette_360.png)：西装腰部、钟形百褶裙、柔顺袜口及有真实足弓和低跟的玛丽珍鞋。
3. [星眸和表情](previews/v6_gate3/face_eyes_250px_grid.png)：2K 虹膜、连续上睫、原生表情及真实 512 像素微距。
4. [舞蹈动作峰](previews/v6_gate4/dance_stress_audit.png)：15.000 秒、30 fps、450 帧固定机位实渲；四角同步显示。终版模型及两条成片与已签收的 Stage 4A 工件逐字节一致。

## 查看与复现

Windows 解压后双击 start-viewer.cmd，需可用的 Python 3。也可在目录下运行 python3 viewer/start.py。检视器在本机网页播放舞蹈和独立表情，无需联网。Blender 工程里的星光舞蹈位于第 1–450 帧。

[动作重建](tools/v6/dance/README.md) · [视频采集](tools/v6/CAPTURE_DANCE_USAGE.md) · [连续性核验](previews/v6_gate4/video_integrity.json) · [来源与许可](CREDITS.md)

独立评审记录见 [REVIEW_LOG.md](REVIEW_LOG.md)。
