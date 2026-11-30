# 星野铃 V6 · 星光圆舞曲 · Stage 4A

`Suzu V6 | Starlight Step` 是 15.000 秒、30 Hz 的独立舞蹈。Blender 播放帧 1–450。glTF 时间 (n−1)/30 秒，另附 15.000 秒传输结点，只重复最后展示姿态以保存精确时长。模型正面 +Y，左侧 −X，地面 0 m。动作不靠运镜、补帧或复制静帧。这里不替换最终历史资产。

## 复现模型与实拍审图（Round 26.8）

从仓库根运行（Blender 4.3.2，Python 3 内置，PNG 静帧使用 Blender/Cycles）：

```bash
mkdir -p work/suzu4a
blender -b --python-exit-code 99 --python tools/v6/dance/build_starlight_step.py -- \
  --input assets/suzu_v6_gate3.blend --out-dir work/suzu4a/approved_b
blender -b work/suzu4a/approved_b/suzu_v6_gate4.blend --python-exit-code 99 \
  --python tools/v6/dance/apply_round268.py -- --out-dir work/suzu4a
blender -b work/suzu4a/suzu_v6_gate4.blend --python-exit-code 99 \
  --python tools/v6/dance/export_starlight_glb.py -- --out-dir work/suzu4a
blender -b --python-exit-code 99 --python tools/v6/dance/verify_round268.py -- \
  --approved-F work/suzu4a/approved_b/suzu_v6_gate4.blend \
  --polished-G work/suzu4a/suzu_v6_gate4.blend --output work/suzu4a/cold_overlay_scope.json
blender -b work/suzu4a/suzu_v6_gate4.blend --python-exit-code 99 \
  --python tools/v6/dance/verify_stance.py -- --output work/suzu4a/sole_audit.json
blender -b work/suzu4a/suzu_v6_gate4.blend --python-exit-code 99 \
  --python tools/v6/dance/render_native_dance.py -- --out work/suzu4a/round265 \
  --views front,left_3q,left,back --frames 178,274 --size 660x780 --samples 32 --stage
(cd tools/v6/dance && python -m unittest -v test_choreography)
```

`approved_b/motion_pose_ledger.json` 记录批准版的脚承重、地面锚点、指节、头部与表情。`round268_overlay.json` 和冷读 `cold_overlay_scope.json` 记录两处后续调整。Gate 3 输入 SHA 固定，本机真重建已经配对既审 B 的模型及动作内容指纹；压缩 Blend 的容器元数据可能不同。原源文件、186 绑定骨和 58 个 Face 形态键均不写回。旧动作仍完整存在于 .blend；.glb 只带这一舞轨（不能让 Blender 将未激活的旧动作混合）。

## 实际运动

- 0–3.5s 前两手交替点星，足底支撑与对侧真实脚尖轻点交换，膝髋不是跟着全身平移。
- 3.5–7.5s 清晰右移、挑起另一脚、左宽步、对角线深屈膝并用原生左眼 Wink。
- 7.5–11.5s 从预备、0°、纯侧、纯背和另一侧回到 360°。脚尖为转身定锚，摆足绕开双鞋和小腿；腿部以各自鞋的真实方位确定膝向并计算胫骨转轴。
- 11.5–15.0s 脚尖交替踏音；收在右腿承担、左脚趾点地、脸侧 V 手、另一手低位的斜肩落点。双手30个已存在骨节分别屈展，分配兰花、点星、柔合、V、松握；手腕不是垂直硬折。
- 抬臂肩带联动在相应帧约 9.5°–16°；后披、马尾、裙褶、蝴蝶结的响应有独立 3–6 帧滞后。裙褶朝真实腿位抬离，后发保持在背部实际空间；严格保留原发、裙、袜、鞋表面源造型。物理修正仅作本关的下段绑权、袜内不可见皮肤和裙内旧截边延续。

`verify_stance.py` 在冷读取模型后按真实显式鞋Mesh/BVH逐帧验证，不依赖生产宣告。套件的独立几何检查见 `tools/v6/capture_dance_pose_qa.py`。实体壳筛查中的袖口内皮与衣口重叠是预期的袖口连接，必须区别于皮肤从中段表布穿出。审图必须以实际捕捉的同一帧和同一比例为准。

Round 26.8 在获批 WIP B 上只做两处：F165–195 的左侧马尾、邻束相对固定根加 10.4° / 8.8° 的平滑外甩；F310 画面右侧实际支撑腿在骨架名为 `J_Bip_L`，保留原鞋世界位置和朝向，将膝相对鞋尖平面偏角收 6.5°。未改裙的世界轨迹、其他脚落点、帧率、脸、身体定型或阶段历史。十四个不加权、不挂实物的旧外套辅助骨正常继承大腿姿态，不影响渲染。

**Round 26.8 只放行 Stage 4A 完整验证。Stage 4B 和 `previews/final` 仍不变。**
