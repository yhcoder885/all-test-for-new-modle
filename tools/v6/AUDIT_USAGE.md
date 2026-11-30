# V6 Gate 1 实渲与同高网格

以下命令从仓库根运行。工具只读打开 `.blend`，同一帧转动正交观察相机，不旋转或缩放角色，不保存任何场景改动。`render_manifest.json` 记录 `.blend` 与每张 PNG 的 SHA-256、相机矩阵、实际世界包围盒和每米像素；输出目录已绑定旧资产、画幅或采样时应换目录，禁止混入旧图。

优先出左侧／背面实际原图（同一个 1.880 m 竖向取景），可用这两张单独进行第一轮检查：

```bash
blender -b assets/suzu_v6_gate1.blend -t 4 --python-exit-code 1 --python tools/v6/render_hair.py -- --out previews/v6_gate1/wip/real --views left,back --size 360x620 --samples 8
python tools/v6/audit_board.py --renders previews/v6_gate1/wip/real --wip --output previews/v6_gate1/wip/side_back_same_scale.png
```

最终两行五列（图中未经变形的水平正交实渲）使用独立目录。`audit_board.py` 需要 Pillow 和 Noto Sans CJK 字体；可通过 `SUZU_AUDIT_FONT` 指向自己的中文字体。

```bash
blender -b assets/suzu_v6_gate1.blend -t 6 --python-exit-code 1 --python tools/v6/render_hair.py -- --out previews/v6_gate1/orthographic --size 608x1040 --samples 32 --engine CYCLES
python tools/v6/audit_board.py --renders previews/v6_gate1/orthographic --reference references/02_turnaround_4view.jpg --output previews/v6_gate1/hair_360_audit.png
```

六个水平镜头全部保留固定世界坐标、焦点高度、竖向跨度和原输出像素。角色 +Y 为正、−X 为解剖左、+X 为右、−Y 为背。横向相机无俯仰、正交无景深，各角分别真实重渲，不用前一张变换。改纵横尺度或 PNG、姿态、角度和实际相机矩阵不符会拒绝出板。骨骼、颜色、身体和衣服均由现有资产自身决定；工具只在临时场景设置同一套中性审查灯及颜色管理，不写回资产。默认 Eevee；若需要对全组固定使用其他渲染器，可选择 `--engine CYCLES`，不要混用不同批次的照明／相机记录。

同高对照以可见发顶到鞋底为 0–100%，所有水平图用一组 10% 测量线。原图 `1376×768` 的三个窗来自同一 `02_turnaround_4view.jpg`，使用相同的 `(y29, y746)` 锚和唯一等比系数，平移是为放在格子里；不使用分方向缩放、模型贴图或比例矫正。独立 `+Z` 俯视发顶使用 `.610 m` 竖跨度且正面朝上，不参与全身标尺。没有叠格、标签或调色的原 PNG 均在渲染目录，可以直接核对。

简洁测试：`cd tools/v6 && python -m unittest -v test_audit_board`。


本次交付整板用 Cycles 32 样本，无后处理去噪。V6 场景中真实发束的摄像机采样读取双色赛璐璐顶点色。原始 RGBA 及逐张 SHA-256 在 `orthographic/`；同级 `hair_360_audit.json` 记录十格的比例、原图高度与笔直实拍轴。通过下面的命令可读取真实网格与 PNG，独立重算证据。最后一个命令需 NumPy；默认的整帧碰撞检查覆盖第 1–342 帧。

```bash
blender -b assets/suzu_v6_gate1.blend -t 2 --python-exit-code 1 --python tools/v6/physical_capture_qa.py -- --out /tmp/suzu_hair_head.json
blender -b assets/suzu_v6_gate1.blend -t 2 --python-exit-code 1 --python tools/v6/posed_hair_clearance.py -- --out /tmp/suzu_hair_342.json
python tools/v6/audit_hair_pixels.py previews/v6_gate1/orthographic --out /tmp/suzu_hair_palette.json
```
