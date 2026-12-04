# R60.10 · 全段真人急停物理压力测试（WIP）

与给用户的原视频字节完全一致。CMU Graphics Lab 第16组第57条真实跑停，完整268个真人120Hz样本；Blender 实模按原时钟渲染。1280×720，30fps，先完整正面67帧，再同源完整真90°侧面67帧，4.466667秒，不补帧、不跟摄、不逐帧裁。地面0.25m/1m格固定在同一世界。仅镜头间切换；身体实际前移和减速。当前仅为物理开启测试，开/关同源对照另行验证。

实际画面仍有米白衬层局部穿过外裙折谷，肩袖、上一版145帧抬臂及整头发外观还未过。此为 Stage A-2 隔离验证，不是验收、不推进 Stage B。裙内层结构仍只用脱体服装试验，视频为正常穿着机位。

从本目录下载两段，以 00、01 顺序二进制拼接，不解压、不重新编码：

    cat RunStop_Front_Then_TrueSide_Physics_ON_WIP.mp4.part-00 RunStop_Front_Then_TrueSide_Physics_ON_WIP.mp4.part-01 > RunStop_Physics_ON_WIP.mp4
    sha256sum RunStop_Physics_ON_WIP.mp4

原件：1,422,710 B，SHA256 9758e9ce66f6628c6ff1fa6150e045aa71f6214d7a8a9952dac6e671cac59081  
00（711,355 B）：58d22c34870000f7a57b0f3b520349844b8090e4c29fa1e2a9a2856b38e4989d  
01（711,355 B）：2d8056a78a5011a68ae34df77385043f159ef196c6222b41951926cfa443fd2b

源： [CMU Graphics Lab Motion Capture Database](https://mocap.cs.cmu.edu/search.php?subjectnumber=16)，[Bruce Hahne BVH 转换说明](https://mocap.cs.cmu.edu/resources.php)。附加T姿仅用于绑骨，不进入播放；本目录无原始动捕数据。
