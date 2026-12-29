# 冬夜人物与驯鹿的离线预处理

日常构建只读取 `src/actors_*.js`、`actors_tail.glsl` 和 `src/actors.py`。制作好的头像、衣物、鹿身与细节级别索引均已内嵌。普通构建、离线页面和数值检查都无需执行这里的素材下载与预处理。

## 从已交付数据检查动画

在工程根目录运行 `python src/actors_verify.py`。需要 Python 和 Node.js。脚本在内存里加载交付的 Three.js 与人物代码，用一把固定座椅、水平地面和测试摄像机，数值采样步相、接触、避让和飞行。角色的靴底、手指与杯把取自变换后的网格顶点。镜头、皮料、地形、阴影与可见效果仍要看浏览器。

## 需要重新编辑网格时

以下步骤仅供制作人员选择。先安装 Python 3.11 以上和 Node.js，并在本目录独立的虚拟环境内操作。制作时使用 Python 3.12、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0、Node 24 和 meshoptimizer 1.0.1。不同压缩库或数值库可能造成 WebP 编码和极小网格差异。

1. 阅读 `sources.json`。它逐项列出 MakeHuman 官方仓库的数据和社区 CC0 系统素材包的 URL、SHA-256。仅在显式执行 `python fetch.py --download` 时才会补齐本地缺失的源素材。要改用已有副本，可将文件放在清单里的相对位置，执行 `python fetch.py` 仅验证校验和。
2. 在本目录安装制作依赖。npm 只用于生成稀疏索引，页面运行不加载这个库。
3. 在本目录执行下列命令。先保留原文件或在单独的工作副本中进行。不要将临时素材包、虚拟环境、Node 模块和 face*.json 放入交付包。

```sh
python -m pip install numpy scipy pillow
npm install --ignore-scripts --no-audit --no-fund
export OPENBLAS_NUM_THREADS=1
python dermis.py
python build_heads.py
python pack.py
python build_coats.py
python deer.py
```

由 `charts.py` 展开颞部曲面，`edging.py` 为窗边顾客添加鬓角，`dermis.py` 生成薄层、面部短绒和微表面纹理。

`actors_dermis.js`、`actors_heads.js`、`actors_coats.js`、`actors_hinds.js` 写在当前目录。确认结果后复制到上一级 src，再更新由几何拓扑决定的服饰与车辆远景索引。最后两步会用本机 Node.js 计算，无需访问外部服务。

```sh
cp actors_dermis.js actors_heads.js actors_coats.js actors_hinds.js ../
python ../actors_verify.py --indices
node set_indices.mjs
cp actors_indices.js ../
python ../actors_verify.py
```

角色比例和表情基于 MakeHuman 公开的 CC0 数据，头部与手部按冬装比例重新拟合。鹿身在 `deer.py` 以解剖截面和肢节控制连续曲面，在 `nets.py` 提取网格，按节点影响范围及邻接关系扩散权重。源包与仓库数据来自 [MakeHuman 官方仓库的固定版本](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data) 和 [CC0 系统素材包](https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip)。[素材授权说明](https://static.makehumancommunity.org/about/license.html) 与 [制作工具授权问答](https://www.makehumancommunity.org/mpfb/faq/build_other_chargen.html) 区分了应用源代码和模型素材。生成过程仅解析几何、权重、形变与纹理数据。meshoptimizer 的工具源自 [zeux/meshoptimizer](https://github.com/zeux/meshoptimizer)，安装时由 npm 提供其 MIT 许可。

## 重放人物和飞行队巡检镜头

`watch.py` 使用项目的 `shoot.py`、Chromium 与 Playwright，在离线 HTML 上送入固定的相机输入和时刻，逐帧从 WebGL 读回 JPEG。每条镜头各有一份 `samples.jsonl`，含时刻、模式、雪橇世界位置、尾迹时钟、视图、四头鹿和车体的提交标记，以及所跟随的居民位置。提交标记为 1 仅表示通过几何可见性判定，不能据此判断是否被屋顶遮挡。画面与记录结合查看。

在工程根目录运行。将示例的页面路径改为本次构建输出。依赖同 `shoot.py`，使用 `/usr/bin/chromium`。如需减少大页面的加载开销，可另设环境变量 `SNOW_LOOP=1`，由 `loopload.py` 通过回环地址提供这一份 HTML，读入即停止服务并恢复断网。

```sh
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel pursuit --fps 4 --width 384 --height 236
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel arrival sphere film detail --fps 3 --width 400 --height 246
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel temple sip palm cafe letter coach encounter follow skate --fps 4 --width 464 --height 284
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel lines harness driver runner antlers wake wing --fps 5 --width 484 --height 302
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel2 temple sip cuff glance neck palm cafe fixed --fps 5 --width 572 --height 352
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel3 harness rack cargo platform seated band driver runner antlers --fps 4 --width 528 --height 328
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel4 glance sip cuff palm drop temple meet step snap --fps 5 --width 604 --height 376
python src/actors_tools/watch.py 雪夜来信.html /tmp/reel5 harness band neck crown tea ribbon normalStep --fps 4 --width 664 --height 404
```

- `pursuit` 从世界时刻 22 秒跟到 102 秒，跨越两个周回。相机连续改变观察方位，走到尾迹上方再转向侧前方。最前的鹿有一段会穿越画框边缘。可在 `lines` 重看缰绳从楼顶来到星空背景的几秒。
- `arrival` 从湖边仰视，`sphere` 在球外环看，`film` 通过主片的旧出现时刻，`detail` 从世界第 46 秒切入近景。跟拍镜头可以超出步行高度和玩家正常焦距。
- `temple`、`sip`、`palm` 近看老人眉眼、握杯和手腕。用 `cuff`、`glance` 和 `neck` 单独看罗口、眼神和下颌到衣领的过渡。用 `rack` 看额角与冠尖，`band` 看后导环，`cargo` 看包裹和格毯，`platform` 与 `seated` 看车夫及普通乘客的踏面。其余镜头检查取放信件、乘车、避让、抱礼物与蹬冰。咖啡馆组在最后 0.75 秒另切到桌上固定杯，`fixed` 可单独重看。`drop` 单独看手持杯放回托碟的高度，`meet` 绕看抱礼物的人，`step` 看压刃与收腿，`snap` 从侧后逐渐拉开观看雪橇。`crown` 从上方看额发和分缝，`tea` 看釉杯和手指的接触，`ribbon` 沿着抱礼物的孩子的行进方向绕到两侧，`normalStep` 从街面看后跟和前掌。项目之间更换相机、模式和时间，单条序列内按固定步长推进。
- 采样率只表示虚拟时钟的取样间隔。调整 `--fps` 可以检查更密的相邻帧。输入脚本会把 CPU 时间花在逐帧读回上，不能据此估算实时帧率。

## 资源预算和牵绳检查

```sh
python src/actors_verify.py --cost
python src/actors_verify.py --relief
python src/actors_verify.py --mirror /tmp/reel/film/samples.jsonl
python src/actors_verify.py --tack
python src/actors_tools/wire_probe.py /tmp/绳索
python src/actors_tools/wire_probe.py /tmp/绳索 --hard
```

`--cost` 使用与默认验证相同的独立姿态环境，即固定车厢、水平地面、场外灯光和环境渲染停用。按六个视角统计一次普通提交需要的索引三角面、批次及动画 CPU 时间。属性与索引按 ArrayBuffer 去重，不能代表驱动实际显存占用。CPU 时间包含 Node 进程内的运行时任务。墙钟还会受其他程序调度影响。

`--tack` 每秒取样八次，检查整圈内握柄、后导环和肩环对齐情况，以及两侧绳心到各头鹿密集体表顶点的最小距离。以绳半径 12.1 毫米扣减，体表样本略去额外绒毛和下段蹄腿。该检测不取代对鹿角、皮带与金属扣的近景观察。

`--relief` 需另外安装 Pillow。该项读取渲染所用的雪地高程图，调用地表函数逐帧检查鞋底和冰刃下缘的密集顶点。输出两脚下缘与雪地的最小有符号间距，负值表示接触面低于雪层。高程图与路线变化会改变结果。

`--mirror` 读取一次实拍导出的 `samples.jsonl`，在与 `--cost` 相同的轻量场景中重放相机姿态和时钟。对比原先向所有可能出现湖面倒影的方向提交角色，以及按镜湖与反射视线的相对位置筛选。计数限于角色和飞行队，不重建窗口反射、摄像机碰撞、轨道位置、地形与后期。它不能替代浏览器观察。

可选的 `wire_probe.py` 在 Linux 上直接使用 Mesa EGL 和 GLES 3 进行离屏绘制，无需启动 Chromium。需要 libEGL.so.1、libGL.so.1、NumPy 和 Pillow。脚本读取项目绳索的实际顶点、变换与着色器，用单色背景隔离轮廓覆盖。关闭最终色彩转换，各距离将投影竖移一个像素，取十三个位置。比较各像素相对背景的亮度差总量，用极差与均值之比观察亚像素不稳定。普通模式与 `--hard` 模式各保留一张图。后者关掉覆盖计算，仍使用同一条动态圆绳的三维几何。这项实验固定姿势和清屏色，不能代表后期效果或真实星空背景。
