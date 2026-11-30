# V6 Gate 1 模型重建与复验

在仓库根运行，依赖 Blender 4.3.2（制作及两种成品读回的实测版本）。使用原 V5 的 `assets/suzu_final.blend` 和同目录冻结的 `assets/suzu_final.glb`，不需要其他素材或联网。建议输出到新的目录，保留审片原件。

```bash
blender -b --python-exit-code 7 --python tools/v6/sculpt_hair.py -- --input assets/suzu_final.blend --out-dir /tmp/suzu_v6_gate1
```

重建的 `suzu_v6_gate1.blend` 只替换八类 V5 发网格、重置耳后头饰并在原有头部与发辫骨骼上绑权重。头、身体、衣着网格和原来所有骨骼、表情数据及动作曲线接受前后精确指纹检查。立体发束为闭合的 16 边凸透镜截面；两阶冷影、冰蓝下段和天使光带在这些实体面上插值，不使用图像贴片或后期调色。镂空金月牙的母圆直径为 28 mm，开口朝向通过实际侧／斜／正三处可见光线检查。

GLB 使用同一个发网格和顶点色。发布版先核旧单段动作的 559 个通道与新导出关键时刻、数值数据全部逐字节相同，再保留旧段名、插值和通道顺序。同机重建的 GLB 与送审件逐字节相同；Blender 自身 `.blend` 保存容器并不承诺整文件哈希相同，网格数据、证明及输出是可复验的。

```bash
python tools/v6/verify_glb_motion.py assets/suzu_final.glb assets/suzu_v6_gate1.glb
blender -b --python-exit-code 7 --python tools/v6/verify_glb_face.py -- assets/suzu_final.glb assets/suzu_v6_gate1.glb
blender -b assets/suzu_v6_gate1.blend --python-exit-code 7 --python tools/v6/verify_hair_geometry.py -- /tmp/suzu_v6_geometry.json 1 205 208 211 233 280 342
blender -b assets/suzu_v6_gate1.blend --python-exit-code 7 --python tools/v6/posed_hair_clearance.py -- --out /tmp/suzu_v6_pose_clearance.json --stride 1
```

结果均使用真实求值三角面；透过后脑的探针不把脸部开口等同漏发。按 `AUDIT_USAGE.md` 绕模型相同机位重渲验收板。制作不触碰 Gate 2–4。
