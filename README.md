# 雪夜来信 · 冬夜重制

在木桌上的水晶球前进入雪松镇。看完约 42 秒的序幕后，从广场开始步行。到车站、湖畔和钟楼收集邮戳，再回到红邮筒寄出祝福。

本分支 `feat/snow-night-letter` 收录可离线重建的工程。项目文件都在 [winter](winter/) 下，构建时无需从网络下载素材。若只需要这一个项目，可以单独克隆本分支。

```sh
git clone --single-branch --branch feat/snow-night-letter https://github.com/yhcoder885/all-test-for-new-modle.git snow-night-letter
cd snow-night-letter
```

## 构建与游玩

在仓库根目录使用 Python 3.10 或更新版本，运行下面的命令。Windows 上可以用 `py -3` 替代 `python3`。

```sh
python3 winter/build.py
```

用支持 WebGL 2、WebAssembly 和音频播放的浏览器打开生成的 `winter/雪夜来信.html`，建议开启硬件加速。初次解码和编译需要等待。点击「进入圣诞夜」后开始播放。电脑用 WASD 移动、鼠标拖动环顾、E 互动、M 打开地图、G 返回球外。手机用左下摇杆行走，拖动画面转向。

## 复查与接续

- [玩法、手机访问、开发与复测说明](winter/README.md)
- [原始制作要求](winter/制作指令.md) 和 [各模块制作笔记](winter/notes/)
- [第三方资源及许可](winter/THIRD-PARTY.txt)。旧版音轨及部分贴图的授权范围仍待核实，使用前请核对。
- 可选预检需要 Node.js，运行 `python3 winter/preflight.py winter/雪夜来信.html`。在 Linux 上运行 `sha256sum -c winter/BUILD.sha256` 可比对本次归档的交付版。

云端软件渲染的实测速度很慢。实际手机帧率、发热和内存压力仍需在真机上检验。制作期间的录像、浏览器日志和打包产物不随本分支分发。

---

# all-test-for-new-modle

本仓库用于承载多项独立创意与工程实验项目，采用**双 AI 协作模式**（由艺术/产品总监负责审美定锚、严格盲审与终版交付，指挥另一编码 AI 完成工程实现）。

## 开启新项目必读

1. **[`AGENTS.md`](AGENTS.md)** — 仓库全局协作规则。
2. **[`COLLAB_PLAYBOOK.md`](COLLAB_PLAYBOOK.md)** — **双 AI 纯原创项目协作与严审作战手册**（媒介中立，**不默认做像素画或循环动画**；包含纯原创 `Gate 0 → Gate 3` 门禁、零文案盲审、反偷懒与反“QA 剧场”审片铁律、远程轮询守护与干净发布规范）。

> **新项目启动方式**：从 `main` 切出新的独立功能分支（如 `feat/<your-new-project>`），按用户在新对话中指定的题材、媒介与技术栈全新立项，不污染既有归档分支。

## 历史独立项目分支索引（仅供归档与按需参考工程基建）

- **`feat/lofi-seasons-v2`** — *Rainroji Lo-Fi 四季像素短片*（已终审交付 `v2.9-rainroji-lofi-1080p`，内含完整 34 轮 `REVIEW_LOG.md`、GitHub Actions 干净发布工作流与 Google Drive 同源交付范例）。
- **`monet-*`** — 早期莫奈风格视觉实验归档分支。
