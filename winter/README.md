# 雪夜来信 · 冬夜重制

打开单文件 **雪夜来信.html**。推荐直接下载到本地，用打开了硬件加速的现代 Chrome、Edge 或 Safari 浏览器运行。请使用支持 WebGL 2 和 WebAssembly 的浏览器，声音使用 Web Audio。页面不用登录，不读相册，不联网取素材。音乐在按下「进入圣诞夜」后启动。初次解码纹理、生成场景和编译着色器会有等待。

若手机文件管理器只显示文本或静态预览，请选择能执行本地 HTML 的浏览器。若系统禁止本地页面脚本，可在自己的电脑上把 HTML 放在单独目录，运行下面的可选命令，用同一可信局域网下的手机访问终端给出的地址。仅在自己明确希望局域网内这台设备可访问时启动，结束后按 Ctrl+C。没有代管站点。

```sh
python3 phone.py 雪夜来信.html
```

## 玩一趟

1. 看完约 42 秒的序幕。落在广场后即可移动。右上角可以暂停、关闭声音或跳过。设置里还可以重映序幕，或看约 18 秒的近景短片，短片结束回到原位置。
2. 红邮筒里有一封来信。地图可选地标、指路或直接抵达。车站登车、镜湖放灯、钟楼敲钟各得一枚邮戳。乘车可以环顾、鸣笛、提前下车。集齐三枚后回邮筒写下祝福，封存后到广场看天空，再拍一张明信片。
3. 试试热饮摊、雪人礼帽和中央大树。设置里可到咖啡馆窗边，转向玻璃，在水汽上画心。开关室内灯、切换晴夜和大雪、蹲下看鞋印。可隐藏界面，轻点画面恢复。
4. 进度、祝福和脚印只保留在当前页面。重映保留邮戳与祝福。要留念请在关闭或刷新前保存明信片。下载文件是本地 JPEG，手机也可尝试长按预览图。

| 动作 | 手机 | 电脑 |
|---|---|---|
| 走动及环顾 | 左下摇杆，外圈快走，右手拖动 | WASD，左 Shift 快走，鼠标拖动或方向键 |
| 互动 | 靠近后点画面提示 | E 或点提示 |
| 蹲下 | 设置内「观察高度」 | 按住 C 或设置 |
| 地图、球外 | 顶部对应按钮 | M、G |
| 球外旋转、缩放、平移 | 一指拖动，双指捏合或同向移动 | 左键拖、滚轮、右键拖或 Shift 拖 |
| 回到地面 | 「步行」回原处，双击空旷雪地选点 | G 回原处，双击落脚 |
| 取景、变焦、保存 | 相机按钮，双指或加减，白色快门 | P、滚轮、空格，点保存 |
| 暂停、返回、收起界面 | 屏幕按钮或设置 | 空格、Esc、H |

省电档降低内部分辨率和反射开销，关闭部分接触遮蔽。自适应依帧耗时调整分辨率，精细档提升纹理取样画面的像素预算及玻璃反射分辨率。桌面硬件 WebGL 2 路径开启多重采样。三档共享同一个城镇。移动设备和集成显卡建议先试省电，拍照尺寸由实际画布与边框、文字高度决定。

## 从源码离线重建

进入解压出的 winter 文件夹。使用 Python 3.10 以上版本，UTF-8。标准库就能把所有已有资源重新装入一个网页。第二行会调用 Node.js 进行语法预检，单独玩游戏时用不到。Windows 上可把 python3 改为 py -3。

```sh
python3 build.py 雪夜来信.html
python3 preflight.py 雪夜来信.html
```

构建所得 HTML 应与本次发布的单文件相同。文件名不影响运行。没有资源服务器、安装器或云端存档。assets 和 src 都需要保留。角色头部、衣服、树皮、反射探针、照度场、地形、音频、压缩纹理与转码器都已备好。发布时把 HTML 单独拷走即可。重新制作这批资产的可选工具有额外依赖，见 notes、src/actors_tools/README.md、alps 和 bake 目录。外部参考资料不会在游玩时请求。

## 修改入口

- build.py 依次将 src/base.in 与 actors、foliage、materials、core、hearth、alps、codec 合并。改功能前先找相应模块，它们会替换底稿中的原始实现。用 `python3 build.py --template` 可输出 game.in.html 用于检索函数、变量与合并顺序，三处超大资源留空。调试时仍打开正常构建的 HTML。
- 球内按米建模，Y 向上，零偏航朝 −Z。树心在原点一带，车站在正 Z，冰湖在负 X，钟楼在正 X 负 Z。球外在同一个坐标系中按微缩比例观察。逻辑时钟 t 以秒计，draw 推进可见状态，step 负责脚步及碰撞，composite 处理反射、深度与显示。运行时不需联网。
- 人物骨架、步态、皮肤和车内乘客见 actors。近枝、挂件、礼物与微风见 foliage。车轮、各户陈设、后院与钟楼见 materials。角色专项的服务器和分层测试脚本适用于开发过程，常规构建只用已处理的数据。
- core 管理地面、冰湖、积雪、阴影、照度、邮筒、轨道附近的遮挡和反射。hearth 为桌面与屋内，alps 为山谷和夜空。更改房子位置、窗灯、树群、壁炉或桌上物件后须检查对应光照缓存。查考 notes 中各专题，文中的轮次号指制作过程，历史测量未必对应最终成品。
- 独立复现时先用原始依赖版本。预置的 three.min.js 为 r160，源码里的材质扩展依赖其 shader chunk。THIRD-PARTY.txt 记录许可与出处。作品仅交还委托人，原始音轨和原贴图的公开传播资格仍需另行核实。

## 浏览器和采样

以下例子以 Linux 环境为准。复查依赖 Playwright Python、Chromium 和 Pillow。shoot.py 按本次环境使用 /usr/bin/chromium、Mesa 软件光栅和两条 llvmpipe 线程，换成真实硬件计时应先调整 launch。录音及编码另需带 AAC 和 libx264 的 ffmpeg、ffprobe。各脚本可独立使用，下面命令会分别打开新实例，耗时可观。

```sh
export SNOW_LOOP=1
mkdir -p review
python3 live.py 雪夜来信.html review/live --live-only --lifecycle
python3 touchlife.py 雪夜来信.html review/touch
python3 controls.py 雪夜来信.html review/mobile --sequence
python3 -u record.py 雪夜来信.html review/world 8 816 460 main,free,survey > review/capture.log
python3 scan.py review/world > review/frames.json
python3 mix.py 雪夜来信.html review/capture.log main 8 review/main.m4a
python3 encode.py review/world/main 主片与接管.mp4 8 review/main.m4a
python3 mix.py 雪夜来信.html review/capture.log free 8 review/free.m4a
python3 encode.py review/world/free 自由巡检.mp4 8 review/free.m4a
```

SNOW_LOOP=1 只在载入时用一次临时回环服务传输选定的 HTML，页面离线运行。live 让游戏自行计时，脚本只读状态并点击、按键和截图。controls 触摸模拟会控制场景时刻，浏览器不派发隐藏事件时明确返回非零。record 在同一场景逐帧设置时钟，每格导出原始 WebGL 画布，UI 单独截图。route.js 是完整自由机位路径。survey.py 额外检查角色、背面、去后期、开关灯和玻璃。若需独立采图可用以下命令。

```sh
python3 shoot.py 雪夜来信.html review/shot 960 540 'intro;f4.5;f13;f17.7;f33;0,1.39,3.34,0,1.8,0,54'
SNOW_COMPARE=0,1 python3 bench.py 雪夜来信.html review/bench 704 396 'intro;f22.53' 4
```

bench 测量连续提交并在末尾强制读回的耗时。四套静帧对照分别用于检查遮挡、家具细节与反射边界。独立的 budget.py 对 WebGL 上传做字节估算。两种脚本都不能代替玩家实际屏幕帧率。网页使用的离线图像和声音属于作品的一部分，分享前须先阅读素材说明。
