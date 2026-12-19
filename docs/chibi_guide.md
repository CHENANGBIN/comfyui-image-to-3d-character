# Q 版 / 潮玩手办两步精简建模流程（展示与提示词指南）

**简体中文** | [English](chibi_guide_en.md) | [返回主文档](../README.md)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CHENANGBIN/comfyui-image-to-3d-character/blob/main/ImageTo3D_Chibi_Colab_L4.ipynb)
[![FLUX model license](https://img.shields.io/badge/FLUX%20model-Non--Commercial-orange.svg)](../README.md#六协议与致谢--license--credits)

> [!CAUTION]
> UltraTex 使用的 FLUX.2 Klein base 9B 受 [FLUX Non-Commercial License v2.1](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B/blob/main/LICENSE.md) 约束。第 1(c)、2(a)–(b) 条限制模型及衍生模型的使用，商业生产或面向终端用户提供生成服务需另行取得相应授权。第 2(d) 条允许在遵守其他限制的前提下将输出用于商业用途。请同时核对第 2(e) 条的内容审核与披露要求，以及其他上游许可和素材权利。

本方案是面向**皮克斯 / 潮玩手办 / Q 版角色**的两步精简版 ComfyUI 工作流：共用主仓库相同的 7 个自定义节点与底层引擎，**去掉了写实角色所需的 Pixal3D / MoGe 权重与容易产生多余噪点的 Hi3D 1536 阶段**，下载体积节省约 6.25 GB（另省略 Q4 备份时合计约 11.86 GB），出模速度更快、表面更圆润干净。

---

## 一、成品效果展示

示例 GLB 为静态网格。若要驱动角色，还需另做骨骼、蒙皮、表情和动画。

![Chibi Dinosaur Showcase](images/chibi_hero.jpg)

| 360° 动态旋转预览 | 成品关键规格（`new_dino.glb`） |
| :---: | :--- |
| ![Chibi Dinosaur Turntable](images/chibi_turntable.gif) | • **参考输入**：[examples/dino_front_cutout.png](../examples/dino_front_cutout.png)（`2048×2048` 透明底 PNG）<br>• **三角面数**：**14,978 tris**（目标 `15000`）<br>• **顶点数量**：**12,905 verts**<br>• **文件体积**：**11.02 MB**（单网格 / 单材质）<br>• **贴图通道**：内置 2K **Base Color / Metallic-Roughness / Normal** |

### 内置 2K PBR 贴图通道
![Chibi PBR Maps](images/chibi_pbr_maps.jpg)

---

## 二、与写实三步流程的差异

| 对比维度 | 写实角色三步流程（主文档） | Q 版 / 手办两步精简流程（本文） |
| :--- | :--- | :--- |
| **工作流文件** | `workflows/zh/` 或 `en/`：`Step01_CM` / `Step01_CM_Pixal3D` → `Step02_HD` → `Step03_Tex` | `workflows/chibi/zh/` 或 `en/`：`Step01_HD_PixarQ` → `Step02_Tex_PixarQ` |
| **Colab 部署笔记** | [ImageTo3D_Character_Colab_L4.ipynb](../ImageTo3D_Character_Colab_L4.ipynb) | [ImageTo3D_Chibi_Colab_L4.ipynb](../ImageTo3D_Chibi_Colab_L4.ipynb) |
| **模型下载数量** | 16 个公开权重 | Colab 默认 **13 个必需模型**（可选勾选 `Q4_0` 备份共 14 个，省略 Pixal3D / MoGe） |
| **雕刻最高分辨率** | Hi3D `512 → 1024 → 1536` | Hi3D **`512 → 1024`（官方 25 步 / `pad=1.2`，跳过 `1536`）** |
| **默认目标面数** | `20000`（头身分离约 `15K + 25K`） | **`15000`（`symmetry=False`）** |
| **适用风格** | 写实 / 半写实游戏主角、复杂盔甲 | **2.8–3.0 头身 Q 版角色、盲盒手办、卡通萌宠** |

### 两步流程参数速查

| 阶段与工作流 | 关键节点与实测参数 | 输出路径 | 设计意图 |
| :--- | :--- | :--- | :--- |
| **`Step01_HD_PixarQ.json`** | TRELLIS.2 (`20 / 30 / 20` 步) → `#100 MemoryCleaner` → 双次 `RemeshMesh (1024, solid, fill=10)` → `#107` 裁剪 **`pad=1.2` 白底** → Hi3D **`512 → 1024`（25 步）** | `output/step01_hd/pixar_hd_1024_*.glb` | 单次上传直出干净高精白模；跳过 1536 避免在光滑 Q 版皮肤/表面雕出多余高频噪点 |
| **`Step02_Tex_PixarQ.json`** | `#335 LODTailor`：**`15000` 面、`symmetry=False`**；`#341 Bake Forger`：仅烘 Normal、`4` 采样；`#358 Albedo`：`10` 视角、`20` 步、`45° +12`；`#364 MR`：`6` 视角、`16` 步；`#377 Baker`：`2048` + `surface_fill` + `sharp_anchor_v2` | `output/step02_tex/pixar_final_*.glb` | 兼顾轻量面数、干净的哑光微绒材质与无死角接缝，可直接导入 Blender / Unity / Unreal / Godot 等引擎 |

> [!TIP]
> **Windows 本地使用**：在仓库根目录运行 `.\scripts\setup_windows.ps1 -Profile chibi` 会下载 14 个权重（含 Q4 备份，跳过 Pixal3D 和 MoGe），并在 `Step02_Tex_PixarQ.json` 节点 `324` 填入本地 `blender.exe` 路径。*注：Windows 脚本尚未在高显存实机完整端到端跑测。*

---

## 三、Q 版参考图生成与构图规范

单图生成 3D 时，**输入参考图直接决定大半成品质量**。为获得稳定的 Q 版造型与干净拓扑，建议满足以下 7 条标准：

| 维度 | 推荐规范 | 原因说明 |
| :--- | :--- | :--- |
| **头身比例** | **2.8 ~ 3.0 头身**（皮克斯 Q 版 / 盲盒手办比例） | 大头大眼在游戏远景、缩略图或小尺寸窗口下辨识度远高于写实比例 |
| **画幅与分辨率** | **1:1 正方形**，推荐 **`2048×2048`**（最低 `1024×1024`） | 保证 UltraTex 2K 反推的皮肤、鳞片与衣物纹理足够锐利 |
| **视角与对称性** | **严格正面平视、类正交视角**（无广角畸变、无 3/4 斜转） | `Step02_Tex_PixarQ.json` 节点 `#375` 按 `alignment='front'` 对齐正前视角；斜视易导致贴图错位（尾巴类非对称结构只需在身后微露） |
| **站姿（A-Pose）** | **标准对称 A-Pose**：双臂斜下外展 **35°–40°** 与躯干留出空隙；手指/爪尖微张不重叠；双腿微开平踩朝前 | 防止生成时手臂与躯干粘连或长出多余手指，并利于后续自动绑骨 |
| **构图留白** | 主体居中，**四周均匀留白约 10%**（主体占画幅 ~80%），严禁裁切头饰、指尖或脚底 | 匹配 TRELLIS.2（`pad=1.05`）与 Hi3D 官方配方（`pad=1.2`） |
| **背景与阴影** | **首选**：干净**透明底 PNG**（抠图开关 `#57/#507` 保持 **`false`**）<br>**生图阶段**：要求 **纯深炭灰背景 `#2B2B2B` + 零地面阴影** | 避免浅底/白底配脚底投影导致浅色鞋底/爪尖被误抠、投影变成脚底泥块 |
| **表面语言与配饰** | **大块面圆润造型 + 简洁低频衣褶 + 柔光漫反射**；尽量避免单侧挎包、手表或手持道具 | 细碎写实褶皱容易发脏；单侧凸起配饰会破坏对称与蒙皮，建议作为独立挂件在引擎中挂载 |

---

## 四、即拷即用 AI 生图提示词模板

### 模板 A：Q 版拟人角色 / 手办（文生图 或 角色设定图风格化）

**英文提示词（推荐，模型遵循度最高）：**
```text
Pixar / Disney stylized 3D collectible chibi figurine character render, cute 2.8 to 3 heads tall proportion, clean warm smooth skin with soft rosy blush on cheeks, big clear expressive dark brown eyes with crisp white catchlights, clean sculpted layered hair clumps (no stray thin hair strands), gentle friendly closed-mouth smile, no glasses, no watch or wrist accessories. Wearing [a simple matte crew-neck t-shirt with clean minimal folds, classic casual straight pants, and clean minimalist low-top sneakers]. Strict straight-on front orthographic view, perfectly symmetrical A-pose with arms extended 35-40 degrees away from torso, open relaxed hands with all five fingers clearly separated, legs slightly apart, feet planted flat pointing forward. Full body centered in a 1:1 square frame with 10% margin on all sides. Soft even neutral 3D studio diffuse lighting, no harsh shadows, no cast ground shadow, no depth of field, solid flat uniform dark charcoal gray background (#2B2B2B), clean stylized matte-satin PBR materials.
```

**中文提示词参考：**
```text
皮克斯/迪士尼电影级 3D 潮玩手办风格 Q 版角色全身渲染，采用约 2.8~3 头身的可爱比例。温润光滑的柔和肤色配淡淡脸颊红晕，清澈有神的大圆深棕色眼睛带锐利白色眼神光，立体块面感发型（无细碎半透明散毛），自然亲和微笑，不戴眼镜、手表或任何手腕配饰。服装为[简洁哑光圆领短袖 T 恤（低频干净大褶皱）、简约休闲直筒长裤、干净的极简低帮运动鞋]。严格正对镜头的正面平视正交视角，标准左右对称 A-Pose（双臂向下向外张开 35~40 度与身体留出空隙，五指自然分开无重叠；双腿微开，双脚平踩地面接近平行朝前）。1:1 正方形居中构图，头顶到鞋底完整入画且四周留白 10%。柔和均匀的中性影棚漫反射光，无强烈阴影、无地面投影、无景深虚化，纯平深炭灰色背景（#2B2B2B），干净柔和的哑光微绒 PBR 质感。
```

### 模板 B：Q 版萌宠 / 卡通生物（小恐龙示例同款思路）

```text
Pixar stylized 3D cute collectible chibi [baby green dinosaur / creature description] character render, 2.8 to 3 heads tall adorable rounded proportions, [soft matte pastel green skin with subtle fine pebble scales, cream-yellow segmented belly, soft blush cheeks, rounded orange dorsal spikes, cute beige claws], big expressive glossy dark brown eyes with crisp white catchlights and warm gentle smile. Strict straight-on front orthographic view, head, chest, belly and feet facing directly forward (zero 3/4 turn), symmetrical A-pose with arms extended 35-40 degrees away from torso, digits clearly separated, straight symmetrical legs slightly apart, feet flat pointing forward, [short cute tail peeking gently out behind the lower right leg]. Full body centered in a 1:1 square frame with 10% margin on all sides. Soft even neutral studio diffuse lighting, zero cast floor shadow, no props, solid uniform dark charcoal gray background (#2B2B2B).
```

### 模板 C：通用负面提示词（Negative Prompt）

```text
white background, light gray background, gradient background, floor shadow, drop shadow, contact shadow, floor reflection, dramatic lighting, harsh shadows, rim glow, neon light, depth of field, bokeh, wide angle lens distortion, three-quarter view, side view, dynamic pose, arms touching torso, clenched fist, overlapping fingers, extra fingers, wristwatch, accessories, props, weapon, cape, realistic skin pores, noisy micro wrinkles, grunge, dirty stains, 2D flat illustration, lineart, blurry, text, watermark
```

---

## 五、送入 ComfyUI 前的自检清单

- [ ] 背景与脚底接触阴影已彻底去除，边缘无白边/黑边残留，保存为 **`2048×2048` 透明底 RGBA PNG**（四周留白约 10%）。
- [ ] 头、躯干、双脚正对镜头，无明显 3/4 偏转。
- [ ] 腋下、指缝/爪缝、双腿内侧均有清晰空隙，手指数/爪数正确。
- [ ] 抠图开关匹配：透明底 PNG → `#57` 与 `#507` 保持 **`false`**；深灰纯底不透明图 → 切为 **`true`**。
- [ ] `Step01_HD_PixarQ.json` 与 `Step02_Tex_PixarQ.json` 上传的是**同一张**参考图，保证白模轮廓与正面投影对齐。

---

## 六、`Step02_Tex_PixarQ.json` 内置 UltraTex 提示词

工作流已预填 Q 版通用正负提示词，仅当正负词不同时 `guidance=4.0`（CFG）才会生效，用于约束单图看不见的背面与侧面材质一致性：

- **`#357` 正向词（默认通用）**：
  ```text
  clean Pixar stylized 3D figurine character, smooth soft matte surface, clean colors, subtle soft shading, even diffuse studio lighting, crisp details, consistent material from all angles
  ```
- **`#376` 负向词（默认通用）**：
  ```text
  realistic skin pores, noisy micro wrinkles, dirty stains, grunge, metallic glare, oily plastic shine, harsh shadows, dark artifacts, blurry seams
  ```
- **背面补词建议**：不要写死正面已有颜色；只有背面存在正面看不见的特殊结构时，在 `#357` 末尾追加 3～6 个词即可，例如：
  - `, matching dorsal spikes down the back`
  - `, matching hoodie hood on back`
  - `, clean layered short hair on back of head`

---

## 七、引擎导入调参参考（可选）

将 `pixar_final_*.glb` 导入实时引擎（如 Godot / Unity / Unreal / Blender）展示柔和 Q 版质感时，可参考以下通用思路：
- 保留原生平滑法线与切线法线贴图；
- 若出现轻微“塑料反光”，可适当压低 `metallic` 上限（如 `≤ 0.15`）或微调粗糙度；
- 配合柔和环境光、轻微轮廓光（Rim）与适中曝光（避免高光过曝）即可呈现温润微绒手办质感；
- 眼部若出现轻微“胶水状”粘连，可在 Blender 中对眼周做简单法线与贴图修整。
