# V7 动捕双视轨复现

本工具只渲染最终 `assets/suzu_final.glb` 中的 `Suzu V7 | Optical Mocap Dance`，不创建或修补动作。逐帧取 `0/30 … 599/30`，对应源的零编号 `5520…7916`（步进 4）；GLB 保留的 20.000 秒右端点不进入视频。舞蹈导出不需要原始 BVH。

## 环境

- Node.js，Playwright 1.57.0，Chrome for Testing headless shell 或 Playwright 自带 Chromium；
- 使用仓库固定的 Three.js r180（`viewer/vendor/three/`）；Chrome 仅访问本机临时端口，不请求外网；
- Python 3.10+、numpy、Pillow，FFmpeg/FFprobe（带 libx264）。

从仓库根执行。先取交付中的 `assets/suzu_final.glb` SHA-256，替换命令中的 `<GLB_SHA_256>`：

```sh
node tools/v7/capture_gate2b.mjs \
  --glb assets/suzu_final.glb --sha <GLB_SHA_256> \
  --clip 'Suzu V7 | Optical Mocap Dance' --three viewer/vendor/three \
  --chrome /path/to/chrome-headless-shell --out build/gate2b_capture --jobs 2 --priority

python tools/v7/gate2b_movie.py \
  --capture build/gate2b_capture --glb-sha <GLB_SHA_256> \
  --media build/final --audit build/final_qa
```

`--out` 必须未存在，避免混入旧帧；约 1.2 GB 临时 PNG。单独启动 `--scout 1,127,404` 只生成明确标记的镜头试片，正式打包脚本会拒绝。不同图形驱动的栅格细节可能不尽一致；时间、机位和骨骼条件仍需全部通过。下载浏览器与安装依赖后可以离线渲染。

## 相机与验收

正面原生 1920×1080；四格中的前视是同一原生帧缩至 960×540，其余三格用固定物理机位独立渲染。每组共享正交投影、动作时间和实几何的地面阴影。摄影棚提供浅薰衣草白渐变，不自动追踪角色或变焦。视频为 H.264 High、8-bit 4:2:0、BT.709 limited，30 fps、600 帧、20.000 秒，有快启索引，无新增音轨。

完整收据重新核对 1200 张原始光学 PNG 哈希和两条视频的逐帧时间戳，并检查四个小格的可见轮廓。独立从 MP4 实解全 600 帧记录时序像素 MAD，附正面 40 个等间隔真帧、F395–F420 连续 26 帧、高潮 10 fps 三取一四视片。10 fps 片保留原速，不插帧，不是新的舞步录制。

单元验证：`cd tools/v7 && python -m unittest -v test_gate2b_movie.py`。

可再用实际 Chromium 以 1× 播放两条编码结果，单独记录设备的显示回调与到达片尾情况。逐帧文件的权威时序仍以 FFprobe/FFmpeg 解码审计为准。

```sh
node tools/v7/verify_gate2b_playout.mjs --media-dir build/final \
  --report build/final_qa/dance_browser_1x_playout.json \
  --chromium /path/to/chrome-headless-shell
```
