# Stage 4B：终版封面与真机位转盘

从仓库根执行。输入是 Round 27 通过的同一个 V6 模型，不改模型、绑定骨、表情库或星光圆舞曲动作。`assets/suzu_final.{blend,glb}` 是通过版经哈希验证的同内容复制；也可以用相同字节的 `assets/suzu_v6_gate4.{blend,glb}`。

## 封面

Blender 4.3.2 / Cycles，光学正交全身镜头。软箱固定，足底影来自实际 3D 遮光；淡蓝紫背景没有硬地平线。镜头保持头、鞋和发饰全视。展示姿只用于渲染，未写回资产或替换任意动作。

```sh
mkdir -p work/stage4b
blender -b assets/suzu_final.blend --python-exit-code 99 \
  --python tools/v6/render_stage4b_hero.py -- \
  --output work/stage4b/hero_raw.png --size 1800x2400 --samples 96 --threshold .010
python tools/v6/denoise_render.py work/stage4b/hero_raw.png previews/final/suzu_hero_render.png --oidn /path/to/oidnDenoise
blender -b assets/suzu_final.blend --python-exit-code 99 \
  --python tools/v6/verify_stage4b_static_pose.py -- --output work/stage4b/static_geometry.json
```

`denoise_render.py` 采用 Intel OIDN CPU 色彩去噪，不重构人物、替换脸、放大图像或改轮廓形状。保留 Cycles 光学原始 `hero_raw.png` 与 render log 供验证。

## 360°转盘

本机 Three.js r180 与 Playwright/Chromium，依赖本地文件。捕捉过程只访问脚本自建环回服务器。读取真 `glb` 固定到新封面的同一持姿（按 native Blender 世界关节对照），不播放或混入旧舞步。相机以正面为 0° 实际每帧转 1°，依次经过左侧 90°、背面 180° 和另一侧 270°。0–359° 各一张新光学原图，无多余 360° 重复帧，灯光和脚底接触影固定。

```sh
node tools/v6/capture_stage4b_turntable.mjs --glb assets/suzu_final.glb \
  --pose work/stage4b/hero_static_pose.json --three /path/to/local/three-0.180.0/package \
  --chromium /path/to/chromium --jobs 2 --out work/stage4b/turntable_capture
python tools/v6/finish_stage4b_previews.py \
  --capture work/stage4b/turntable_capture/turntable_capture.json \
  --destination previews/final/turntable_final_1080p.mp4 \
  --out-manifest work/stage4b/turntable_verified.json
```

每张输入 PNG 先验哈希。输出 1920×1080、30 fps、360 真帧、正好 12 秒，兼容 H.264 High / yuv420p / BT.709 / faststart。编码后实解检查时间戳、360 帧去重、相邻变化和末接首。两部星光圆舞曲视频不是此流水线生成，只从已签 Stage 4A 逐字节沿用。
