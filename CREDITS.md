# 星野铃 · 模型来源与许可

**基底：VRM1_Constraint_Twist_Sample v1.0.1，© 2022 pixiv Inc.**

- [Pixiv 官方原文件（固定版本）](https://github.com/pixiv/three-vrm/blob/f0a0e13ebcb7a70230bb1768dcafc8dbe84ad672/packages/three-vrm/examples/models/VRM1_Constraint_Twist_Sample.vrm)
- [VRM 联盟样例的作者与许可声明](https://github.com/vrm-c/vrm-specification/tree/master/samples/VRM1_Constraint_Twist_Sample)
- [VRM Public License 1.0 完整正文](https://vrm.dev/en/licenses/1.0/) · [官方英文 PDF](https://vrm.dev/licenses/1.0/pdf/en.pdf)。
- 原文件 SHA-256：`12c2b97e95e700783a6a550dc0eee2d7880aeedccef9ae67bc4c5a2f0f2631a2`。

原文件许可设置如下。星野铃改作保留基底的版权与许可标识，基底部分按原许可提供；Phase A 开发改作沿用相同条款。

```json
{
  "authors": ["pixiv Inc."],
  "copyrightInformation": "(c) 2022 pixiv Inc.",
  "licenseUrl": "https://vrm.dev/licenses/1.0/",
  "avatarPermission": "everyone",
  "commercialUsage": "corporation",
  "creditNotation": "unnecessary",
  "allowRedistribution": true,
  "modification": "allowModificationRedistribution",
  "allowExcessivelyViolentUsage": true,
  "allowExcessivelySexualUsage": true,
  "allowPoliticalOrReligiousUsage": true,
  "allowAntisocialOrHateUsage": false
}
```

项目在基底上制作星野铃身材比例、脸部、2K 试妆纹理与表情预设。源模型的角色和测试服装不作为星野铃原创内容。法律条款及免责声明见上列官方许可全文。

## 供体胸廓（Phase A 素体）

**Base_Female，VRoid Project / pixiv Inc.**：原样例以 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 发布。参阅 [Pixiv 官方样模许可分类](https://vroid.pixiv.help/hc/en-us/articles/4402614652569) 与 [样模存档](https://opengameart.org/content/vroid-studio-cc0-models)。只取原始皮肤胸廓，转接至本项目的 Pixiv Twist 素体；不使用供体脸、测试衣物或供体骨架。
供体原文件 SHA-256：`1995f174f6c8f2211f3c56c9e5fe4f9daf27ee5e648f129479582a259238149b`。

## Phase D 网页检视器依赖

- [Three.js r180](https://github.com/mrdoob/three.js/tree/r180)（0.180.0，MIT）：核心、WebGL Renderer、OrbitControls、GLTFLoader 与 BufferGeometryUtils。原作者与许可保留在 [`viewer/vendor/three/LICENSE`](viewer/vendor/three/LICENSE)。运行所需脚本全部随仓库提供，不访问 CDN。
- [Playwright](https://playwright.dev/)（1.56.1，Apache-2.0）仅用于开发验收，不作为检视器的运行依赖。

## V3 终版构建

- [meshoptimizer / gltfpack 1.3.0](https://github.com/zeux/meshoptimizer/tree/v1.3)（MIT）：构建时量化 GLB 顶点与动画，保留命名骨骼、贴图和原生脸部形态键。离线检视器不需要安装 gltfpack。
- [Intel® Open Image Denoise 2.5.1](https://github.com/RenderKit/oidn/releases/tag/v2.5.1)（Apache-2.0）：Blender 海报的离线渲染去噪，不改变模型或离线检视器运行依赖。

## V5 基底与衍生模型

- **Alice Chan (Uniform ver.)**，作者 **yuna0x0**。文件 `Alice.Chan.Uniform.ver.1.0.2.vrm`，来自[官方 v1.0.4 发布页](https://github.com/yuna0x0/AliceChan/releases/tag/v1.0.4)；SHA-256：`f04f0585aa73d47843ffe1a3042e776d679e345a3d7301c349f4d81e641b19bd`。
- 原作品与 V5 AliceChan 衍生模型及其改作纹理遵循 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。改作内容包括虹膜、肤色、眉睫纹理、头发与发饰造型、校服与鞋袜、次级骨骼及动画；Face 顶点及原生形态键坐标保持原样。未借用的其他项目资产不在此许可声明范围内。

## V6 终版

V6 继续使用上文 AliceChan 许可。改作增加独立体积发束、星夜至熔金虹膜和眼区处理、制服与玛丽珍鞋侧廓重做，以及原创 15 秒《星光圆舞曲》骨骼动作。V6 衍生模型及改作纹理依 CC BY-SA 4.0；Three.js 依仓库所附 MIT 许可。两支舞蹈验收视频只有动作画面，无第三方音轨。

## V7 模型、动捕预览与音频

- V7 雕琢及贴图基于上文 Alice Chan (Uniform ver.)。V7 重新制作星眸和面部表情，修正闭眼睫线，沿用项目的体积发束、制服及鞋袜。角色模型与改作贴图继续标注 CC BY-SA 4.0。独立动作来源不受角色底模许可替代。
- 动作输入取自 [tulay-hub/dance-dataset 固定文件](https://github.com/tulay-hub/dance-dataset/blob/f0ee78c67826a282722d93e90a7684065be559ba/raw_bvh/original_bvh/apt.bvh)。原文件 SHA-256：`e5db4d56e73291db9db95111ce27aa1b5176eada5e1e35f2187ae77cc576b7a2`。项目核实的是 BVH 的原始字节、约 120 Hz 的帧间隔及 46.0–66.0 秒采样区间，不据此判定设备或表演者。
- 上游 [README](https://github.com/tulay-hub/dance-dataset/blob/f0ee78c67826a282722d93e90a7684065be559ba/README.md) 提醒公开前核对舞蹈数据的许可、表演者与第三方限制；仓库的[通用软件许可](https://github.com/tulay-hub/dance-dataset/blob/f0ee78c67826a282722d93e90a7684065be559ba/LICENSE)不在此扩张为原始动作数据授权。套件不转存原 BVH，也不包含歌曲或音频。
- V7 离线检视器继续随包提供 Three.js 与其 MIT 许可。角色底模和舞蹈数据的来源分列。
