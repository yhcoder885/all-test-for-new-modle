# 楼上是海

**The Sea Upstairs**　60 秒　2160 × 1080　30 fps　BT.709　48 kHz 立体声

一只橙色纸船漂在更衣室里。钟走到四点零七分，水已经漫过了长椅脚。门外有第二片海。

镜头从水面上方十几厘米的视角看出去。划过灯影的水滴、上方透下来的光和鲸鱼移动的方向会先后改变观众对重力的判断。全片没有字幕、旁白或配乐。

## 从工程开始

在 Linux 或 WSL 的工程根目录执行。建议使用 64 位 Debian 13、C++17、Embree 4、FFmpeg 与 ffprobe、Python 3.11 以上版本，以及 NumPy、SciPy 和 Pillow。编码需要 FFmpeg 提供 libx264、AAC、FLAC 和 ebur128。每个摄影进程使用一条主渲染线程。双进程建议 8 GB 内存、3 GB 以上可用磁盘。

```bash
sudo apt-get install g++ libembree-dev ffmpeg python3-numpy python3-scipy python3-pil
chmod +x build headers look take make-film
./make-film all
```

编译器默认链接 `libembree4.so.4`。如果机器上已经有这个运行库、只缺开发头文件，Debian 13 x86-64 可以先运行 `./headers`。该命令会从 Debian 下载对应的开发包，核验 SHA-256 后解到工程的 `out/deps`，需要 curl、dpkg-deb 和联网。正常编译、渲染和混音全程离线。

首次运行会计算两次间接光反弹以及海上云层的角度亮度表。工程里没有预渲染天空、外部模型、照片素材或生成图。全部画面都由 C++ 计算。声音输入是 `sound/` 中三段由 Sound 生成的独立音效。近场拟音、路径延时、反射与混音由 Python 生成，详见 [声音设计和重混](SOUND.md)。

## 先看几个画面

```bash
DRAFT=1 WIDTH=960 ./look 1.7 15.0 29.9 38.6 47.6 55.9 59.2
KEEP=1 WIDTH=2160 ./look 38.6 53.4
```

按秒传入时间。输出 `out/aNNNN.ppm` 和 `out/aNNNN.jpg`，后者需要 ImageMagick 的 `convert` 命令（Debian 下可安装 imagemagick）。单帧预览不会沿用上一帧的曝光历史。DRAFT 会减少间接照明和云雾采样，KEEP 会复用已编译的相机。成片使用完整采样。

## 剪辑和运动

| 画面帧号 | 时间 | 关键信息 |
| --- | --- | --- |
| 0–737 | 0 至 24.6 秒 | 对焦从水滴交给纸船。起身经过铁柜、窗光和时钟，进入水淹的游泳馆。 |
| 738–1349 | 24.6 至 45 秒 | 从同一艘船切回水面。最后一滴水落下，下一滴水反向升起。顺着它的轨迹抬头，座头鲸游过天窗。 |
| 1350–1799 | 45 至 60 秒 | 水面透光接到钟下的最后一扇拱门。纸船离开下层海，镜头滚转半圈，纸船在另一片海留下涟漪。 |

每个时刻都有独立求解的机位、注视点、焦距和光圈。两个剪接点在 738 和 1350 帧。输出分成 18 个可恢复的计算区间，区间边界处需要的前四帧会重新计算，不写入成片。遇到剪接时停止沿用旧相机和曝光历史。

贴近纸船的几个焦段会在折边和水珠周围加密到每像素 16 个采样点。计算发生在快门和景深之前。水面与纸片的遮挡由光线求交决定，前一帧的船体位置在纸船的局部坐标中重投影。水面上的细高光、线缆和远处建筑的轮廓另用三点自适应采样。

纸船约在 53.11 秒开始离水。湿折边下的水颈依次断开，水珠飞行时保留折角瞬时速度。船在约 58.04 秒接触上层海。纸船和相机的旋转分别控制，船身会先侧倾、再回正。第二个梯子上端系着救生圈。它在水面上的仰角、倒影和绳索的垂向随海浪变化，整个翻转过程都用它来辨认上层水面。

## 单独重做

```bash
./make-film build
./make-film sound
JOBS=1 ./make-film shots --start 1350 --stop 1800 --force
python3 shoot.py --check
./make-film conform
./make-film check
./make-film package
```

- 默认两个并行摄影进程。设置 `JOBS=1` 可降低峰值内存。中断后再次运行 `./make-film all` 会检查已有段落的规格及帧数，补齐缺段。
- 修改代码后需用 `--force` 重拍受影响的完整区间。可用的起止帧在 `shoot.py` 的 CUTS。若修改建筑或静态照明，请先挪走 `out/light5.cache` 和 `out/draft5.cache`。若修改海上云层积分，请先挪走 `out/dawn1.cache` 和 `out/test-dawn1.cache`。
- 改动相机、折纸或水滴的轨迹后，应重跑 sound。conform 需要所有段落和 `out/mix.wav`。它直接合并相机视频流，写入 320 kb/s AAC 音轨。若原片大于 98 MiB，额外制作一份同分辨率、同帧率的较小拷贝，复用同一条 AAC。默认分两遍对整片分配码率。`python3 master.py web --one-pass` 可以在已有原片的基础上单遍导出受峰值码率限制的版本。
- check 完整解码交付文件，核验每一帧的时间戳、画幅、色彩标记、声音长度、响度、真峰值以及是否有重复帧。每份视频旁会保存检查结果 JSON、逐帧差分 CSV 和 48 格实帧接触表。请结合相邻帧和声音复看两个剪接点。
- 工程 ZIP 附带 `session/`。其中有按同一零点对齐的四条 24 位 FLAC 分轨、无损总混、每帧机位 `walk.csv` 及计算区间 `takes.csv`。在解压后的根目录运行 `sha256sum -c SHA256SUMS` 校验内容。Git 分支只保留源码和混音输入，可以用以上命令重新生成这些文件。

## 怎样调整画面

| 范围 | 主要文件 | 控制内容 |
| --- | --- | --- |
| 摄影 | `src/walk.h`、`src/film.cpp` | 移动、注视、光圈、变焦、滚转与每帧调度 |
| 建筑 | `src/geo.h`、`src/baths.h`、`src/nave.h` | 空间网格、器具、器材和 Embree 光线求交 |
| 介质 | `src/matter.h`、`src/illumination.h`、`src/haze.h`、`src/mist.h` | 釉面、潮痕、锈蚀、52 万个照度采样点、体积光及漂移微粒 |
| 海水 | `src/swell.h`、`src/shade.h` | 五组具有色散的波谱、折射焦散、涟漪、反射和透射 |
| 生物 | `src/migration.h` | 14.73 米座头鲸的连续脊线、胸鳍、尾鳍、喉褶、鳍尖涡和鱼群 |
| 纸船 | `src/boat.h`、`src/spindles.h` | 折面、纸边曲线、落水水冠、上升的水珠和水面转移 |
| 海峡 | `src/strait.h`、`src/mooring.h`、`src/dawn.h`、`src/ebb.h` | 末拱、跳台、两张变形海面、日出云层、金属反射和空气透视 |
| 镜头 | `src/coverage.h`、`src/shutter.h`、`src/lens.h` | 高反差边缘的自适应多重采样、历史重投影、运动快门、前后景弥散圈、光学扩散、显色及颗粒 |

`walk.csv` 使用米、秒、毫米和角度。look_deg_s 是光轴转速，rotation_deg_s 包含滚转。boatU、boatV 和 dropU、dropV 是相对画幅的构图参考点，未计浪高、遮挡与镜头畸变。它们在物体离开视野后仍可超出画幅。

在这次拍摄中，三段镜头的世界空间移动距离分别约 21.2 米、16.6 米和 20.5 米。片段中的最大转速分别是 32.9、19.9 和 57.7 度每秒。可以用 `python3 -c 'import verify; verify.session_info()'` 根据机位表和声音分轨复核。

水的运动采用色散波谱、局部涟漪和水滴轨迹相结合的近似模型。镜头使用景深与快门积分近似。不同处理器、编译器或编码器版本可能造成亚像素及编码字节差异。
