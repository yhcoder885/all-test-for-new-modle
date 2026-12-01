# 星野铃 V7 / Gate 1

只重做眼脸、五组静态表情和必要的物理闭合，不动头发、服装、体态、186 骨或原有动作。禁止在这关加入动捕或制作舞蹈。旧动作仅保留为原件兼容，不是送审舞蹈。

## 固定输入

从仓库根目录运行。Round 29 审片提交是 `6c61931bcbd2f050968d814ddab6541acf531b96`，Round 29.5 追加精修是 `2f83f610b3f7b940a3b80253374a80153188018d`。

| 文件 | SHA-256 |
| --- | --- |
| `assets/suzu_v6_gate2.blend` | `6f78602ba1d463be2546ead9571f1172c0fbec68601a1812abc9d6b83e599182` |
| `assets/suzu_v6_gate2.glb` | `1a03c6010d6f4fff243c5826d10882ed55b15b96afdeb669e0e10a288a37a927` |
| `references/03_face_expressions_props.jpg` | `83741e8541695d4684872d1d087f208f32f0f547099f1c113490b92090a2cb49` |

Blender 4.3.2，Blender Python 内需 NumPy／Pillow（当前 NumPy 2.2.4、Pillow 11.1.0）。合板用 Python 3.12 / Pillow 和 Noto Sans CJK（Linux 包 `fonts-noto-cjk`）。场内 packed UV 贴图可由源码离线生成，无网络字体、贴图、动作或渲染服务。

## 从签过的 Gate 2 重造

```bash
mkdir -p build/v7/{assets,proof,texture,base,final,previews}
out=build/v7
blender -b assets/suzu_v6_gate2.blend --python-exit-code 1 \
  --python tools/v7/build_v7_gate1.py -- \
  --output "$out/assets/suzu_v7_gate1.blend" --scratch "$out/texture" --report "$out/proof/face_scope_and_uv.json"

blender -b "$out/assets/suzu_v7_gate1.blend" --python-exit-code 1 \
  --python tools/v7/export_v7_gate1.py -- \
  --reference assets/suzu_v6_gate2.glb --out "$out/assets/suzu_v7_gate1.glb" --proof "$out/proof/portable_proof.json"

blender -b assets/suzu_v6_gate2.blend --python-exit-code 1 \
  --python tools/v7/render_gate1.py -- \
  --out "$out/base" --views neutral_face,natural_face,natural_half,natural_full,eye_anatomical_L,eye_anatomical_R --samples 56

blender -b "$out/assets/suzu_v7_gate1.blend" --python-exit-code 1 \
  --python tools/v7/render_gate1.py -- --out "$out/final" --samples 56 \
  --views closed_face,closed_macro_L,closed_macro_R,natural_half,natural_face,natural_full,eye_anatomical_L,eye_anatomical_R,open_face,healing_face,surprise_face,wink_face,wink_macro_L,closed_left3,healing_left3,wink_left3

python tools/v7/make_audit_boards.py --reference references/03_face_expressions_props.jpg \
  --baseline "$out/base" --candidate "$out/final" --out "$out/previews"
```

模型来源由真实构建命令强校验，不可把 V6 终版或 V6 Gate 3 放进去。跨 Blender/Cycles 版本，模型和 PNG 编码容器不承诺 SHA 字节一致；用原始顶点、UV 与材质、骨与通道值摘要审查内容。

## 审查口径

- 从 `whole_face_and_body_audit.png` 的正常视距先看；原画、大图 Gate2、V7 大图冠顶不含呆毛至颏点为 250px。网格版另存，原生渲染没有网格。半身和全身保持相机真实视距。
- `eye_screen_right_512.png` 是角色解剖左眼（Blender X 负），主配图是 03 右下**独立**画面右眼；`eye_screen_left_512.png` 按原画正面的画面左眼配对，角色解剖右（X 正）。两张均是真原生 512px 的 4 倍相机比例，不是大头图放大，原参考图从不镜像。
- `iris_uv_2k.png` 是主件中实际 packed 的 2048×2048 RGBA 贴图。圆润原虹膜面 X/Z +5.5%；不移动原眼孔、内外眼角、睁眼眼眶、头冠或下颏。不借用遮眼键。旧重复高光角色面仍在，晶莹高光改画在虹膜贴图本身；眼白和虹膜不会因表情改变 opacity。
- 闭合补在原生 Close / Joy 块的真实眼睑与眼球落位；全套原有 58（含 Basis）键不重排。压回嘴两侧穿出的原 V5 描边壳；不移动实际鼻、嘴、中庭、颊、下颌原始顶点。原 559 动作通道时间、数值和插值仅保存，不添加任何动作。
- `pose_presets.json` 给真实的静态键值；元气张口笑的下睑真实抬升用原生 `Fcl_EYE_Joy=.30`。美术验收以正常视距为主，微距用于同侧细节。自然唇的原生抬角控制由 .43 增加到 .473；这是参数增加 10%，不是肉眼像素长度增加 10%。
- 查看送审后的实际文件：`python tools/v7/verify_bundle.py .` 会检查包、镜头、拓扑与实际哈希，不会声称审片通过。

## Round 30.5 · 闭眼与 Wink 的小修

初次验收的资产、同源五表情看板与校验 JSON 固定在 `7284ae9157547a2bc23aa31d47ec8ce4211f5093`。上文的首次整包校验可在这个固定提交运行；当前闭眼补丁的独立核验位于 `previews/v7_gate1/` 下的 R30.5 报告和对照板。

当前 `assets/suzu_v7_gate1.{blend,glb}` 保留前三次审过的整个模型，仅变更三项 Close 睫线原生形态。拍摄 Wink 用 `Fcl_EYE_Joy_L=1`；双眼闭合用精修闭眼键。这些是静态形态配方，不是舞蹈。应用补丁时从初次验收的精确 I Blender 资产或从它继承、尚未改动三项 Close 的制作副本开始；工具会比对 Basis 和三项原坐标。

```bash
blender -b locked-I.blend --python-exit-code 1 \
  --python tools/v7/apply_r305_patch_to_held_copy.py -- \
  --patch tools/v7/native_close_r305_coords_only.npz \
  --sha e4b22b0e90db13f344e15890e210c75e901cb922366611ae02f24c47ef52e06d \
  --out build/v7/suzu_v7_gate1_r305.blend
```
