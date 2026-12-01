# 星野铃 V8 · 终审预览

- [十轨检视器实机：奔跑暂停 0.44 秒](viewer_v8_09_paused_source_speed.png) · [正在奔跑](viewer_v8_10_moving_speed.png) · [串联演示](viewer_v8_07_game_chain.png) · [手机布局](viewer_v8_08_mobile.png)
- [十轨同机位复拍](glb_ten_tracks_optical.jpg) · [四个关键动作独立 A/B](optimized_glb_optical_ab.jpg) · [Playwright 实机报告](viewer_v8_playwright.json)
- [正面偶像舞](../final/motion_final_1080p.mp4) · [四视角舞蹈](../final/dance_multiangle_1080p.mp4) · [九轨总览](../final/game_locomotion_showcase_1080p.mp4) · [360° 转台](../final/turntable_final_1080p.mp4)

- [离线检视器实机短片：待机 → 奔跑 → 急停 → Wink](viewer_v8_interaction.mp4)（同一实际网页、逐帧定时渲染，共 141 帧）

## Round 36 短西装腰线修正

- [奔跑 0.830000 秒四角同帧对照](r36_waist_same_frame_four_views.png) · [修后原幅实机](viewer_v8_10_moving_speed.png)。右下角仍为 2.07 m/s。
- 本次仅固定九个游戏动作的八根短西装下摆骨。GLB **29,935,592 B**，Blender **33,083,996 B**。舞蹈、视图、原 RGB16 衣料图集及原检视器逻辑不变。
- [全部 941 个真实姿态、每姿 360 个切面](r36_waist_native_geometry.json) · [GLB 实际变化通道](r36_changed_tracks.json)。932 个播放样本和九个独立结束姿态均无腰部透空。[932 帧四机位游戏总览](../final/game_locomotion_showcase_1080p.mp4)已用同一修后资产重新渲染，两处视频为同一文件。

## Round 35 轻量化与检视器实测记录

- Blender 原件 33,586,682 B，沿用第二关签收文件。轻量 GLB 29,838,648 B，内嵌十份原 Blender RGB16 衣料图集的原始字节，随包 Three.js 解码。 [结构校验](glb_native_structural_parity.json) · [来源与体积](glb_size_and_provenance.json)
- 对照 Blender 全部 1,542 个动作姿态，预蒙皮坐标最大差 1.340 µm、法向最大夹角 0.134°。[逐轨数值](glb_native_parity_all1542.json)；九条游戏动作检测了 941 个姿态（含各自真实结束样本），[测试范围内无衣身或裙层穿插](glb_contacts_941.json)。
- 冷读 GLB 到首条裙料解码的独立 Chrome/Three.js 试验为 1.195 和 1.990 秒。完整检视页面另做冷起测试，有真实角色首绘：软件渲染测试约 4.15 秒，自导航到可操作约 4.52 秒。两组不同口径均保留原记录：[文件直读](glb_live_switches.json) · [完整页面](viewer_v8_playwright.json)。
- 右下角显示实际源动作当前相位的瞬时地速。暂停、拖动及切换倍速不改变同一相位的读数；播放倍速仍实际影响播放时钟和地面网格。

通用 GLB 工具可选择恢复 [已锁定的 Gate 2 标准格式全轨原件](../../assets/v8_gate2_exact/manifest.json)。轻量版的动态衣面使用随包离线解码器。上节原分类测试保留 Round 35 指纹；现场的腰线修正以 Round 36 为准。
