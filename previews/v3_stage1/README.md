# 星野铃 · V3 Stage 1 送审
- [全身四视与比例](body_proportions_4view.png)
- [发型五视与设定对照](head_hair_vs_ref.png)
- [四组表情](expressions_v3.png)
- [Blender 可编辑模型](../../assets/suzu_v3_stage1.blend)
- [GLB 检视模型](../../assets/suzu_v3_stage1.glb)

Round 9.8 后保留体型和星眸。主发面改为连续的宽弧冠片，前缘分出尖束，后披和 S 形侧马尾用宽片，恢复新月、星卡与蓝结。采用嵌入的 2K 银紫冷蓝贴图及可随 GLB 加载的细发缘网格。全周视角与表情供独立验收。净高 1.620 m、裸头 6.77 头身；不计呆毛的主发顶 1.631 m，按发顶到下巴及地面计 6.52 头身。Blender 58 形态键块含 Basis；GLB 57 变形目标、154 骨，已在新 Blender 进程导入并实拨闭眼键。

复建入口：`bash tools/v3_stage1/rebuild.sh "$PWD" /tmp/suzu-stage1`（Blender 4.3、Python/Pillow/NumPy）。源与许可见 [CREDITS](../../CREDITS.md)。本阶段不包含制服或视频，等待独立验收。
