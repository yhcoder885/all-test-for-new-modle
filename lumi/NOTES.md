# 动作、物理和检查方法

动作由本项目手工设计，在 Blender 里保存为常规动作曲线。动画时间基准为每秒 24 帧。

* 1–168 帧是静候。呼吸轻微带动胸廓和肩部，眼球先转，头颈跟上。两次眨眼的闭合约用 2.2 帧，张开约用 4.5 帧，两眼略错开。
* 169–336 帧是招手。先看向一侧，抬肘、翻腕、展指，微笑后再单眼眨眼，收手时弯眼轻点头。第 337 帧仅供循环衔接。
* 笑与闭眼分别控制。合眼时虹膜坐标按头部局部位置计算，睫毛和眉毛用另外的形态键。屈腕时用手部的 Clearance 属性撑开袖口，减少手指与袖褶的相交。
* 主体位姿在 src/motion.py 的 primary() 内。毛发和衣摆在骨架空间解算，由 src/secondary.py 进行 144 Hz 的 XPBD 约束投影。静态垂坠已经在造型内，重力项只模拟附加负载。腰围固定，裙面沿 12 条经向骨链布置纬向和斜向约束，尾根留出开口。头发、呆毛、袖摆、垂坠饰品的阻尼、回弹与限位各不相同。
* 解算结果烘焙在动作曲线上。打开工程即可逐帧看和渲染，播放时无需运行脚本。改编大幅动作时需重新解算并检查网格。碰撞器是骨骼跟随的胶囊，解算范围是引导网格和骨链。鳞尾和翼指另有手工设定的相位延迟。
* 逐帧核对使用 Blender 变形后的网格，按对象分层建立包围盒树，逐帧更新包围盒，对近邻三角形进行分离轴测试。qa/all-frames.json 内保留分组规则、帧号和结果。包边、嵌缝、固定扣等安装位置保留搭接。qa/geometry.json 另查单体网格，qa/posecheck.json 专门检查转头与表情。

## 制作参考

- [人眼自然眨眼的高速摄影研究](https://pubmed.ncbi.nlm.nih.gov/19157026/) 与 [Animation Mentor 的眼神、眨眼示范](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/) 用于安排开闭时间、错相和视线。
- [XPBD](https://mmacklin.com/xpbd.pdf) 和 [Small Steps in Physics Simulation](https://doi.org/10.1145/3309486.3340247) 给出柔度与时间步长的关系。这里对每条边使用柔度除以子步时长平方，累积约束乘子。
- [PositionBasedDynamics 的布料碰撞示例](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/master/pyPBD/examples/cloth_collision.py) 用于参考解算步骤。当前工程包含可重跑的实现，未导入外部模型、动作文件或二进制插件。
