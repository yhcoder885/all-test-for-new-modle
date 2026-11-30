# 星野铃 Gate 4A：真实正交舞蹈捕获与验片

只读取舞蹈资产。镜头、浅星夜渐变、采样时钟与柔鞋底影均固定；不改模型、动画、纹理、锁定资产、历史预览或 Stage 4B。

## 依赖与约定

- Node.js 20+、Three.js **0.180.0**、Playwright **1.62.1** 与支持 WebGL2 的 Chromium。仅依赖初始化需网络；实际捕获只访问脚本建的本机 HTTP 页面，不走 CDN，不访问工作仓库或账户。也可选择同版本依赖及离线解包的 Chrome for Testing。复制独立浏览器可执行文件时要一并复制其所在包的 ANGLE、Vulkan 和 locale。
- Blender 4.x、Python 3.12 + Pillow/NumPy、FFmpeg（libx264 和 drawtext）及 Noto Sans CJK／DejaVu Sans。用仓库根作为当前目录，Blender 的 Python 有自己的配置。使用原值资产 SHA256。
- 原生 Blender F1–F450 和 GLB f0–f449，绝对 t=f/30 秒，F450 是最后一个可见采样，GLB 的 15.000 s 可含同姿收尾，不多输出一帧。可移植只许一条 **Suzu V6 | Starlight Step**。捕获前在所有采样上实测骨盆方向、腕脚移动，拒绝“旧躯体加新脸但改了 clip 名字”的错导。
- 坐标：Blender +Y 真正面，−X 左侧，−Y 背面（GLB Y-up 后 +Y → −Z）。四相机分别正0°、左45°、左90°、背180°，共同3°俯视、高度2.04m、同心.83m。没有跟踪、逐姿势缩放或变形。正面为原生1920×1080；左上取同正面减半，其他三块为真正960×540的相机渲染，同一真实求值。默认无音频，不构成完整听审。
- WIP 及媒体技术通过不代替服装、手、腿的逐帧艺术验收；BVH 三角交集并非都可见，实际视频和物理结果分别说明。

一次性安装示例：

```sh
deps="$(pwd)/.capture-deps"
npm install --prefix "$deps" playwright@1.62.1 three@0.180.0
export NODE_PATH="$deps/node_modules"
"$deps/node_modules/.bin/playwright" install chromium
```

## Round 26.5：只出两张 WIP，等待复核后再跑视频

冻结候选的 .blend 和 .glb 后，设置变量：

```sh
glb=assets/suzu_v6_gate4.glb
blend=assets/suzu_v6_gate4.blend
root=/tmp/suzu_r265_wip
glbsha="$(sha256sum "$glb" | cut -d' ' -f1)"
blendsha="$(sha256sum "$blend" | cut -d' ' -f1)"
mkdir -p "$root"
blender --background "$blend" --factory-startup -t 2 --python tools/v6/capture_dance_native_witness.py -- \
  --source-sha "$blendsha" --out "$root/native_motion_witness.json"
node tools/v6/capture_dance.mjs --glb "$glb" --source-sha "$glbsha" --three "$deps/node_modules/three" \
  --out "$root/raw_poses" --wip-plan pose_plan.json --jobs 2
python tools/v6/capture_dance_wip.py --capture "$root/raw_poses/capture_manifest.json" --source-glb "$glb" \
  --source-blend "$blend" --native-witness "$root/native_motion_witness.json" --out "$root/boards"
```

可另传 `--chromium /path/to/chrome-headless-shell`。WIP 计划 JSON 为 `{"hero":[...],"checks":[...]}`：hero 恰8项 `{"frame":273,"view":"front","title":"转身","note":"复核背膝"}`；checks 恰2项 `{"frame":273,"title":"转身峰","note":"四格同一真实姿态"}`。两表可共用相位，不许表内重复。frame 是 GLB 0-based f；Blender F274 就是 f273。两图文件名 `dance_peak_scout_v2.jpg`、`dance_4view_check.jpg`，附 `render_manifest.json`。WIP 绝不编码视频；旧版本测试必须标 `--internal-negative-control` 并用明确的 internal 目录。

独立几何诊断读取实际 Blend：

```sh
blender --background "$blend" --factory-startup -t 2 --python tools/v6/capture_dance_pose_qa.py -- \
  --source-sha "$blendsha" --stride 1 --out "$root/physical_450.json"
```

三角交集报告逐相位列出潜在接触（裾边、衬裙、真袖、发束、袜口下、两鞋外表、真实鞋底），保留空间范围。不要自动把内侧缝线或皮肤刚进入袜口当作可见穿模，也不能对明显露肤以指标掩盖。

## 正式四机位影片：只在 WIP 获准后运行

```sh
node tools/v6/capture_dance.mjs --glb "$glb" --source-sha "$glbsha" --three "$deps/node_modules/three" \
  --out "$root/whole" --count 450 --jobs 2
python tools/v6/capture_dance_media.py encode --capture "$root/whole/capture_manifest.json" \
  --source-glb "$glb" --out "$root/media"
python tools/v6/capture_dance_media.py verify --capture "$root/whole/capture_manifest.json" \
  --source-glb "$glb" --source-blend "$blend" --native-witness "$root/native_motion_witness.json" \
  --out "$root/media" --report "$root/media/video_integrity.json"
node tools/v6/capture_dance.mjs --glb "$glb" --source-sha "$glbsha" --three "$deps/node_modules/three" \
  --out "$root/peaks" --only-peaks --peaks exact_12_peak_plan.json --jobs 2
python tools/v6/capture_dance_media.py board --capture "$root/peaks/capture_manifest.json" \
  --main-capture "$root/whole/capture_manifest.json" --source-glb "$glb" \
  --out "$root/media/dance_stress_audit.png"
```

峰值计划是12个不同的 `{"frame":n,"view":"front|left45|left90|back","title":"姿势","note":"审查点"}`。由真实解码观看后挑选，并保留既往失败相位作对证。每张重新于1920×1080物理成像，不能从四宫格切片冒充1080p。工具核对与影片使用同一姿态指纹，排版只使用统一裁切。

测试：

```sh
node --test tools/v6/test_capture_dance.mjs
python -m unittest discover -s tools/v6 -p 'test_capture_dance_media.py'
```

### Round 26.8：两处微调与旧 WIP B 的复核

使用已签 WIP B 源和同一候选 G，比较 450 个原生骨架样本：

```sh
blender --background "$blend" --factory-startup -t 2 --python tools/v6/capture_dance_r268_scope.py -- \
  --baseline /path/to/approved_wip_b.blend --baseline-sha "$wipsha" \
  --candidate "$blend" --candidate-sha "$blendsha" --hair-window 165:195 --knee-window 306:317 \
  --hair-bones "$hair_bone_list" --knee-bones "$knee_bone_list" --out "$root/scope.json"
```

骨列表以签审微调代码的实际骨列表为准，逗号分隔。承重点是画面右／解剖左脚。脚踝、脚尖及三条原裙根的世界矩阵与两窗口外姿态均另外检查；只载入文件，不保存源。

正式 450 帧允许优先取既定审阅窗：向正式捕获命令增加 `--priority 164-194,292-321`。不能重排交付影片，这只改变计算顺序；完整清单仍按 f0–449。早看片另名另路径，例如：

```sh
python tools/v6/capture_dance_early.py --raw "$root/whole" --source-glb "$glb" \
  --source-blend "$blend" --native-witness "$root/native_motion_witness.json" \
  --frame-range 165:195 --out "$root/early_hair_1080p.mp4"
```

核对完正式 MP4 的流格式、严格解码、逐帧 PTS 后，可额外实播测试兼容性：

```sh
node tools/v6/capture_dance_playout.mjs --media-dir "$root/media" --report "$root/media/playout_1x.json"
```

播放只访问本地 HTTP，记录 1× 放到片尾、真实画幅、播放墙钟和硬件／软件播放器报告的丢帧；不把网页显示回调节奏当作源 PTS，也不替代逐帧解码。
