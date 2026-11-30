# 星野铃 V5 · Step 1 构建
依赖：Blender 4.3、Python 3 + Pillow/NumPy、curl；网格图使用 Noto Sans CJK。仓库根目录运行：
```bash
bash tools/v5/rebuild.sh "$PWD/build/v5"
```
入口校验官方 AliceChan SHA-256，再生成妆容贴图、独立发片、发饰和下颌外轮廓。源 Face 不参与发型修改。可编辑文件按 4167 点/58 形态键的原序列做 SHA-256 比较，GLB 独立冷打开并按每个形态键核对双向最近顶点距离。详见 [署名与许可](../../CREDITS.md)。
