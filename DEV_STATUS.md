# 星野铃 · V3 终版送审

[英雄海报](previews/final/suzu_hero_render.png) · [360° 转盘](previews/final/turntable_final_1080p.mp4) · [11.4 秒连续动作](previews/final/motion_final_1080p.mp4) · [桌面检视](previews/final/viewer_web_live.png) · [移动检视](previews/final/viewer_mobile_live.png)

[Blender 工程](assets/suzu_final.blend) · [GLB](assets/suzu_final.glb) · [离线检视器](viewer/) · [来源与许可](CREDITS.md)

## V3 制作检查点

| 阶段 | 可打开资产 | 核验与复现入口 |
| --- | --- | --- |
| Stage 1 | [素体 Blender](assets/suzu_v3_stage1.blend) · [GLB](assets/suzu_v3_stage1.glb) | [四视、头发、表情](previews/v3_stage1/) · [原始重建脚本](tools/v3_stage1/r10/rebuild.sh) |
| Stage 2 | [着装、动作 Blender](assets/suzu_v3_stage2.blend) · [GLB](assets/suzu_v3_stage2.glb) | [八视、五种光照、动作](previews/v3_stage2/)；工程时间轴第 1 至 342 帧，30 fps |
| Stage 3 | [终版 Blender](assets/suzu_final.blend) · [GLB](assets/suzu_final.glb) | [海报渲染脚本](tools/v3_stage3/render_hero.py) · [浏览器交互复测](tools/v3_stage3/check_viewer.mjs) |

终版维持 183 根骨骼、57 个原生形态键（另有 Basis）和内嵌的 11.4 秒动作。重裁翻领后方的白衬衫上沿并修顺袖山，袖管和过膝袜外壳增加约 0.9 mm 净距。GLB 的面部实时光压低高亮，保留桃粉腮红和微笑；检视器对皮肤层设置正向深度偏移。两条影片从最终 GLB 渲染，分辨率 1920×1080，30 fps。

## 本地查看与重渲

在仓库根目录执行 `python3 viewer/start.py`，Windows 也可双击 `start-viewer.cmd`。浏览器将打开本机地址 `http://127.0.0.1:8765/viewer/`；模型与依赖均在包内。

用 Blender 4.3 打开第二阶段工程可检查修改前的同一套服装、动作和骨骼。打开终版工程可重渲海报姿势：

```bash
blender -b assets/suzu_final.blend --python tools/v3_stage3/render_hero.py -- build/hero_raw.png --size 1800 2400 --samples 68 --az 4 --elev 3.5 --scale 1.794
python3 tools/v3_stage3/denoise_render.py build/hero_raw.png build/hero.png --oidn /path/to/oidnDenoise
```

## 浏览器复测

先启动 `python3 viewer/start.py --no-browser`，另开终端：

```bash
npm ci --prefix tools/v3_stage3
SUZU_CHROMIUM=/path/to/chromium node tools/v3_stage3/check_viewer.mjs
```

测试检查旋转、缩放、平移、镜头预设、显示、灯光、表情、播放／暂停、进度拖动，并复测移动端双指缩放和双指平移。所有检视器资源请求限定到本机。
