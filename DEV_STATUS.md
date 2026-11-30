# 星野铃 · V5 终版送审

[1800 × 2400 英雄海报](previews/final/suzu_hero_render.png) · [360° 转台](previews/final/turntable_final_1080p.mp4) · [11.4 秒连续动作](previews/final/motion_final_1080p.mp4) · [桌面检视](previews/final/viewer_web_live.png) · [手机检视](previews/final/viewer_mobile_live.png)

[Blender 工程](assets/suzu_final.blend) · [GLB](assets/suzu_final.glb) · [离线检视器](viewer/) · [来源与许可](CREDITS.md)

- 素体：AliceChan 原生面部 4167 个顶点，57 个形态键及 Basis 保留原坐标。对最终 GLB 逐个形态键复验，双向最大坐标偏差为 0.000000123 m；原生面部 Blender 哈希与批准的素体一致。
- 着装与最终姿态：深蓝短外套、十六片百褶、叠层衬里和玛丽珍鞋。海报使用不对称重心、屈指和实际肘后偏；动作工程包含 186 根骨骼，其中 61 根用于头发和裙片。
- 动画与检视：双视频从同一终版 GLB 实际渲染，1920 × 1080、30 fps。连续动作包含眨眼、呼吸、表情、抬手招呼和回到站姿。检视器可切换视角、灯光、着色／灰模／线框和表情，也可播放或拖动同一动作。

## 本地打开与复现

Windows 双击 `start-viewer.cmd`；也可运行 `python3 viewer/start.py`。在本机打开的网页不依赖外网。完整重建使用 Blender 4.3 与 [复现脚本](tools/v5/rebuild_final.sh)；要重新生成动画视频，先安装 FFmpeg 与 Python Playwright，并把 Chromium 可执行文件路径置于 `SUZU_CHROMIUM`。

```bash
bash tools/v5/rebuild_final.sh
python3 viewer/start.py --no-browser
```

另一终端运行浏览器复验：

```bash
npm ci --prefix tools/v5
SUZU_CHROMIUM=/path/to/chromium node tools/v5/check_viewer.mjs
```

[桌面与模拟移动端交互复验记录](previews/final/viewer-qa.json)：鼠标旋转、缩放和平移，移动端双指缩放和平移，视角、显示、灯光、表情、播放／暂停和进度拖动通过；页面、网络和 WebGL 错误均为零。
