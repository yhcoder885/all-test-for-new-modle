# 白龙娘 A 版 · Blender 角色工程

**[直接下载 360° 离线包（48.8 MiB）](https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/Pearl-360.zip)**　·　[同尺度原稿对照](qa/compare.jpg)　·　[288 个视角和连续环视抽帧](qa/all-angles/)

[八页中文检查图册](https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/Pearl.pdf)　·　[14 秒环绕与表情近景](https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/study.mp4)　·　[镜头抽帧](qa/study-review.jpg)

解压后用浏览器打开 `index.html`。手机上若启动较慢或不支持 WebGL，可用 `light.html` 在五种高度逐格检查，或直接播放 `motion.mp4` 和 `orbit.mp4`。两个网页各自包含数据，断网也能打开。保留解压后的目录结构，即可在网页内切换版本和视频。

[下载动画工程](https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/Pearl.blend)　·　[查看原图](refs/A.png)　·　[四机位复查](qa/review.jpg)　·　[表情](qa/moods.png)　·　[制作记录](PROGRESS.md)

![从保存的动画工程中用 Cycles 渲染的正面全身像](qa/Beauty.png)

[静态绑定底稿](https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/Pearl-Rig.blend)　·　[实时三维单页](https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/Pearl-360.html)

手机或电脑请将 HTML 下载到本地后用系统浏览器打开。单独的 HTML 自带角色、动画、骨骼、表情和原稿。它的轻量页和视频入口需相应的同目录文件。

![手机上的完整角色、招手时的姿态、打底层和后发](qa/phone.jpg)

## 先看角色

`output/Pearl.blend` 在 Blender 4.3.2 制作，图像已打包。打开工程按空格播放，按 F12 查看完整材质。工作视图已启用带虹膜的实体色。最终渲染会加入细描边、随眼神移动的虹膜与脸颊暖色。剧本和模拟已存为常规动作曲线，播放无需插件、网络和自动运行脚本。

按 Shift + Alt + Z 打开叠加层。选中骨架，按 Ctrl + Tab 进入姿态模式，选择 Face，在 N 面板的「项目」内编辑表情。资产浏览器中选择「当前文件」并搜索 Face，可找到八个带缩略图的姿势。双击调用或拖动混合。想保留改动时，给面部属性插入关键帧。

| 播放范围 | 内容 |
|---|---|
| 1–168 帧 | 呼吸、眼神转移、眨眼和尾梢摆动 |
| 169–336 帧 | 先看向一侧，再展指、翻腕招手、眨单眼，最后微笑点头 |
| 337 帧 | 循环闭合点，正常播放范围不含此帧 |

两段也分别保存在动作编辑器的 Pearl 01 和 Pearl 02 中。单段的播放范围调为 1–168。骨架分组、指控、IK、服装和烘焙说明可看 [工程内置手册](src/manual.txt)。解算参数、参考资料及复查范围见 [动作与物理](NOTES.md)。

## 如何看不同角度

交互页会载入 741 个对象的网格、原始边、表情和骨骼动作。旋转镜头时用同一组顶点和同一个姿态。点击「完整角色」可单看五官、发型、发扣、龙角、内层与关节、衣裙、裙摆、鞋履、双翼或鳞尾。选择「对照」可拖动分界线比较原稿与三维模型。右上角的说明里可以直接跳到录屏中的机位。

| 复查内容 | 角度或图片 |
|---|---|
| 侧脸与发饰固定 | [277.5° / +2°](qa/side277.png) · [面部近照](qa/faceside.png) |
| 侧仰时的下巴、太阳穴与耳朵 | [275° / −20°](qa/low275.png) · [相邻视角](qa/faceslope.png) |
| 低角度的整体结构 | [285° / −53°](qa/under285.png) |
| 后发、披肩、尾巴 | [187.5° / +2°](qa/nape187.png) · [头顶分束](qa/plait.png) · [尾根](qa/vent.png) |
| 左右手、腰链、袖摆 | [服装细节](qa/trim.png) · [动作分解](qa/motion-review.jpg) |
| 眨眼与微笑 | [八种表情](qa/moods.png) · [表情过渡](qa/expression-review.jpg) |
| 翼膜与描边 | [动作中变化最大的相邻帧](qa/wing-review.png) |

[查看十个分层中的局部截图](qa/layers.jpg)

## 结构与检查范围

- 身体底模由 5,424 个四边形连成一片，包含肩窝、指蹼、腕部、膝、足背和脚趾。完整角色有 507,388 个编辑顶点，499,190 个多边形，其中 498,272 个是四边形。151 根骨骼，每个编辑顶点最多受四根骨骼影响。
- [网格检查](qa/geometry.json) 覆盖权重和、非流形边、孤立顶点、法线方向、退化面、UV 层和每个部件自身的相交。轮廓壳在渲染时生成。身体与着装使用各自的网格。
- [绑定检查](qa/posecheck.json) 包含转头、相机切换、IK 中立位置、表情和驱动器。固定姿态切换四个相机方向时，全部变形顶点的坐标散列一致。
- [动作碰撞](qa/all-frames.json) 对 336 帧逐帧计算 715 个对象中的 146,641 组配对与自交条件。指定的检测组内未报告交叉。发扣底座、翼座、尾座、滚边和嵌饰等固定连接处有安装搭接。发束间的覆叠、安装件和任意新动作不在这项结论内。
- [翼缘视频检查](qa/wing-review.json) 逐帧解码成片，先找两处翼缘窗口的单帧亮度变化，再检查前后帧 4 像素内是否存在同色移动边界。这项局部筛查保留了零散的单像素差异。
- [恢复记录](qa/recovery.json) 来自第 8 次工程归档的独立解压、重新建模、蒙皮、物理烘焙和复读。逐帧比较主动作 357 条曲线，结果相同。10 帧的顶点坐标最大差异小于 0.0001 毫米。
- [重开检查](qa/reopen.json) 核验姿势资产、打包图像、分段动作曲线和代表帧的完整几何。另有 [网页几何对照](qa/web-mesh.json)，检查压缩后的网页网格与 Blender 变形结果。

## 形象与取舍

沿用 [A 版](refs/A.png) 的半垂眼、淡紫虹膜、白发、六股发扣、螺旋角、下垂衣摆和鳞尾。虹膜、上睫毛和局部刘海保留原图的局部色彩信息，分别贴在对应的几何表面。其余造型由立体网格、顶点色、局部遮挡和轮廓组成。原稿侧视与正面手的位置冲突，站姿取侧视的自然下垂。原稿正背面的尾梢都朝画面右边，模型保留正面的方向，转到背面时尾梢朝画面左边。背发分缕、尾尖抬高量和裙褶按立体空间和活动间隙调整。

布料和发束沿骨链及引导网格解算，腰围、下摆和发束有独立约束。大幅修改动作、重裁裙摆或增加长发后，应重新解算并复查接触。[物理参数和结果](qa/secondary.json) 分别记录各组的响应幅度。

## 从源码恢复

完整分支中的成品在 `lumi/output/`。从云盘第 11 份存档恢复时，先解压源码包，再将同目录单列的 `Pearl-360.zip`、`study.mp4` 与检查图册放进 `output/`，图册命名为 `Pearl.pdf`。进入含 README.md 的项目目录，运行 `bash verify-delivery`，只读取并比对所有成品、离线包内容和原稿的 SHA-256。这个检查仅使用 Bash 和 Python 3 标准库，无需渲染或联网。

直接打开随附的 .blend 即可编辑。以下命令仅供重建和回归测试，在本目录运行。测试环境为 Linux、Bash、Blender 4.3.2、G++（支持 C++17）、Python 3、NumPy、Pillow、SciPy、ImageMagick 及 FFmpeg。视频检查需 DejaVu 字体或 Pillow 默认字体。建议在新目录还原，避免覆盖自行修改的材料和检验记录。

```bash
# 恢复静态绑定底稿 cache/Rig.blend 及动画 cache/Motion.blend
bash finalrig
bash posecheck
# 从保存的动画工程中检查原始网格、完整 336 帧
bash audit
bash verify-motion
# 从原图和造型脚本一次性重建独立副本
BLEND=cache/Recreated.blend bash build
REBUILT=cache/Motion.blend bash compare-build
# 对照 Cycles 原生渲染和录屏复查机位
SIZE=1480 SS=12 STEM=Beauty bash native
bash record-check
# 生成离线网页、两个基础视频和 288 视角的离线包
bash deliver
python3 src/inspect_media.py motion orbit light
python3 src/wing_review.py
bash compare-sheet
bash check-package
# 可选的运镜与表情近景
SIZE=960 SS=3 bash film study
python3 src/inspect_media.py study
cp cache/study.mp4 output/study.mp4
# 重新生成图册需 Python Playwright、Chromium 及 Noto Sans CJK SC
python3 src/folio.py
# 以下操作更新本地成品校验清单，仅用于重新发布
bash check-package
bash verify-delivery
```

修改表演时请编辑 `src/motion.py` 中的 `primary`。修改造型从 `src/main.py` 的模块顺序进入。修改网页可在导出后只运行 `python3 src/pack.py player light zip`。检查用中间文件保存在 `cache/`。前期造型记录保存在 `qa/`，较早的图像与当前成品存在差异。

原稿由 ZipZipPipe 创作，属于非官方同人形象。角色与改编图像遵循 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)，须署名、非商业使用、相同方式共享。详见 [出处与许可](CREDITS.md)。
