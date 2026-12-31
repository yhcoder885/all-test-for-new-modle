# 天低处　Hollow Weather

一条木道，一扇窗。下一次看见它们时，水面已经移到了别处。

这是一支 78 秒的原创程序影像。19 个镜头，2,340 张独立渲染画面。原生 1920 × 816，30 帧每秒，方形像素，画幅比 40∶17。没有黑边、旁白、片内文字或配乐。推荐耳机和较暗的观看环境。

## 打开工程

如果手里有剪辑包，解压后用 Shotcut 打开 `Edit.mlt`。这是 19 个独立画面片段和五条音轨。用 `Reference.mlt` 能直接听母带。独立的 `Picture.edl` 是视频剪辑表，`Cuts.csv` 和 `Effects.csv` 分别记录剪口和声响位置。

若要调整光照、地形、风雨、机位或镜头视场，请使用这里的源码。渲染器不读取图片、视频、网格或在线素材。声音目录已随附所需的八条无损效果素材。声音制作见 [sound/README.md](sound/README.md)。

## 构建环境

参考环境是 Debian 13、GCC 14、Embree 4.3.3、FFmpeg 7.1、Python 3.12。x86-64 CPU，支持 OpenMP，建议 8 GiB 内存和 14 GiB 可用空间。无需 GPU。CPU 性能会影响耗时。完整制作是数小时级工作，先试一张是检查构建的便捷方法。

Linux 上需要 `g++`、`make`、`libembree-dev` 4.x、`ffmpeg`（含 libx264 及 libx264rgb）、Python 3.11 或以上、NumPy 和 SciPy。标准的 Debian 安装方式如下。

~~~sh
sudo apt-get install g++ make libembree-dev ffmpeg python3 python3-numpy python3-scipy
~~~

已有 libembree4.so.4 运行库、缺少开发头时，`scripts/build-deps.sh` 支持在 Debian x86-64 下载校验过的对应开发包，只解到构建目录。完整系统安装可离线工作。其他平台可在 Makefile 中指定 `EMBREE_INC` 和 `EMBREE_LIB`。

~~~sh
./film build
./film list
./film render --roll sample --first 74 --frames 1 breaker2
ffmpeg -v error -i out/sample/12-breaker2.mkv -frames:v 1 out/test.png
~~~

## 一次重建

~~~sh
export FILM_OUT="$PWD/out"
export FILM_THREADS=2
./film all
~~~

也可以拆开执行。每支渲染器使用相同的命令行接口，参数依次是章内镜头序号、起始帧、结束帧（不含）、宽、高、帧率和质量档位。以时间为自变量构造场景，计算结果不依赖先前帧。更改相机或材料后，重新生成对应镜头和印片即可。不同处理器、数学库和编译器之间可能有舍入差异。

~~~sh
./film render fen hollow breaker deep
./film audio
./film print
./film check
./film edit
~~~

单独运行 `./film preview` 可生成每秒 8 帧的小尺寸运动预览，使用独立的 rushes 目录。正式渲染默认按镜头切换采样。02 的柳叶、08 的飞羽、17 的水线和 18 的水面反光使用 2 档，其他镜头使用 1 档。档位改变光圈、快门或几何的采样方式，全片均为完整 30 帧。每镜有独立日志、参数和文件长度记录。已完成且匹配的镜头可复用。更新一个镜头可执行 `./film render --force fen1` 和 `./film print`。只改声音可执行 `./film audio` 再执行 `./film print --join`。最后刷新剪辑包并执行复核。

## 时间和空间

| 片内时间 | 制作入口 | 空间和运动 |
| --- | --- | --- |
| 0–21 秒 | [fen](src/fen/PRODUCTION.md) | 湿地、柳树、雨滴折射、木板反光、天光与水帘。用两套视锥绘制主视野和倒影。 |
| 21–42 秒 | [hollow](src/hollow/README.md) | 光照到砂层，风在坡上移动细砂。飞鸟骨架和翼羽进入快门时间采样。 |
| 42–59 秒 | [breaker](src/breaker/README.md) | 石阶、涌浪、浅滩、受光的塔窗。破浪、泡沫与追入镜头的水雾分别求解。 |
| 59–78 秒 | [deep](src/deep/README.md) | 夹带空气的水流、桥面、焦散、水线以及透过水膜看见的另一片天空。 |

首尾两个场景共用 [木屋几何](src/shared/house.inc)，分别由光栅和光线追踪路径绘制。其余建模、取样与空气透视依各空间独立设计。[观察记录](references/观察.md) 记载美术研究以及公开参考短片的解析步骤。制作时只用这些材料判断距离、运动和剪切。

## 输出

| 位置 | 内容 |
| --- | --- |
| `Hollow-Weather.mp4` | 高码率 H.264，BT.709，AAC 立体声，建议下载观看 |
| `Hollow-Weather-Web.mp4` | 单文件观看版，画幅、帧率和声音与高码率版相同，可选生成 |
| `Hollow-Weather-444.mkv` | H.264 10 位 4∶4∶4，FLAC 无损立体声，建议以 mpv 或 VLC 软件解码 |
| `Hollow-Weather-Edit/` | 可移植的 Shotcut 工程和媒体，带独立分镜、声音与剪辑表 |
| `shots/` | 每镜原始 RGB 8 位无损中间片 |
| `print/` | 色彩处理后两组独立视频流 |
| `mix.wav` | 48 kHz、24 位立体声母带 |
| `stems/` | 总线处理前的 32 位浮点音轨 |
| `qc/` | 解码和响度检查结果、各帧亮度与运动量 |

高位深输出用于保留后续光学处理和颜色转换产生的精度。场景渲染及照明在浮点空间中计算，各镜头在第一次映射至显示亮度后形成 8 位 RGB 中间片，之后演算使用浮点，编码前交接 16 位 RGB。归档版为有损视频加无损音轨。

## 封面、镜头手记与工程回放

正片不依赖以下工具。若需要重制中文封面及手记，还需 Pillow、PyMuPDF 1.26、fontTools、Noto CJK 字体、Noto Sans Mono 和 Noto Serif Display。脚本使用 Debian 的字体路径。封面用同一套场景单独出 2560 × 1440 画面。手记从归档画面取帧，波形来自五条实际音轨，每秒取 20 组峰值，沿纵轴做平方根压缩。

~~~sh
# 完整出片以后可选
./film cover
./film notes
./film check-edit
~~~

- `Hollow-Weather-Cover.jpg` 是带片名的横版封面。
- `Hollow-Weather-Notes.pdf` 收录四处空间、19 个镜头及五条音轨。时间码为分、秒、帧，30 帧计一秒。镜号从 00 起，与源码及剪辑工程中的视频素材一致。
- `./film check-edit` 需要 MLT 的命令行程序 melt。它打开实际的 Edit.mlt，将每个镜头连同五条声音轨重新输出为一份临时审片文件，逐帧对比正片的亮度缩略图，逐秒对比立体声参考。命令也可接一个刚解压的工程目录。只想核对媒体完整性与五轨相加结果时可用 `./film check-edit --files-only`，这部分无需安装 MLT。

## 单文件观看与分卷

云盘目录中的 01 可直接打开。要看清受风的细叶、水滴和浪花，建议用 02 中的高码率 MP4。在同一个目录内下载下表中所需的一套，保留文件原名。若云盘为多选下载又套了一层 ZIP，先解开外层。用 7-Zip 打开所选一套的 `.001`，执行一次解压。02、03 目录各有一份《先读我》，写有解压命令和校验值。

| 位置 | 下载范围 | 本次交付的文件 |
| --- | --- | --- |
| 02 | `Hollow-Weather.mp4.zip.001` 至 `.004` | 高码率版，374,130,553 字节 |
| 02 | `Hollow-Weather-444.mkv.zip.001` 至 `.007` | 归档版，654,362,157 字节 |
| 03 | `Hollow-Weather-Edit.zip.001` 至 `.005` | 工程包，435,089,944 字节 |
| 04 | 渲染与声音源码 ZIP | 本分支快照，含中文说明与声音材料 |

在本地 `./film all` 成功后，可以根据需要追加以下命令。

~~~sh
export FILM_OUT="${FILM_OUT:-$PWD/out}"
./film web
./film check "$FILM_OUT/Hollow-Weather-Web.mp4"
./film volumes
~~~

- `web` 从归档画面进行两遍 H.264 编码，沿用高码率版的 AAC 音频流。命令在正式输出前检查文件能否放进 100 MiB。
- `volumes` 从剪辑工程的清单核对并生成 ZIP，再分别输出高码率版、归档版和剪辑包的 96 MiB 分卷。输出路径为 `volumes/{view,master,edit}`。每套写完后顺序拼接实际分卷，核对摘要并检验 ZIP 成员。只更新两份解压说明可执行 `./film volumes --guides`。
- 每次重建会更新校验和。压缩包记录文件时间，其他环境的字节数或摘要可能变化。上表仅用于辨认本次交付。
