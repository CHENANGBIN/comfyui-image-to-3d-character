# Image-to-3D Game Character Pipeline（ComfyUI + Colab L4 中英文双语分步版）

**简体中文** | [English](README_EN.md)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CHENANGBIN/comfyui-image-to-3d-character/blob/main/ImageTo3D_Character_Colab_L4.ipynb)
[![License: MIT](https://img.shields.io/badge/Code%20%26%20Workflows-MIT-blue.svg)](LICENSE)
[![Non-Commercial Warning](https://img.shields.io/badge/Usage-Personal%20Learning%20Only-red.svg)](#六协议与致谢--license--credits)

> [!CAUTION]
> **仅供个人学习与研究使用，禁止用于商业用途！**
> 本仓库自有的工作流与脚本采用 MIT 协议，但 **Step 03 贴图上色环节（UltraTex）所依赖的 `FLUX.2 Klein base 9B` 模型并非宽松开源协议**，其受 Black Forest Labs 的 **`FLUX Non-Commercial License v2.1`（非商业许可）** 约束。因此，整套流程产出的带贴图模型**仅限个人学习、评估与非商业创作，严禁未经授权直接用于任何商业项目或付费服务**。

一套面向**游戏角色资产学习与原型制作**的 ComfyUI 分步式工作流与 **Google Colab L4 (24 GB)** 一键部署笔记（提供**中/英双语工作流与文档**），完整打通：

**单张参考图 → 1024 粗模（TRELLIS.2 / Pixal3D） → Hi3D 1536 高精雕刻 → 智能减面 + 2K PBR 烘焙上色**

![Female Paladin Showcase](docs/images/hero.jpg)

---

## 前言

- **关于作者与定位**：本人本职是**游戏后端开发**，并非专业美术、TA 或 3D 建模师。整理和验证这套工作流纯粹是**一时兴趣与个人学习爱好**，流程与成品均**不具备直接投入商业/生产环境的标准**，欢迎交流指正。
- **为什么采用 Google Colab 方案**：因为**个人本地显卡显存不足**以支撑 TRELLIS.2 / Pixal3D + Hi3D 1536 + UltraTex 的完整测试，所以整套验证都是在云端 **Colab L4 (24 GB)** 上跑通的。
- **关于 Windows 本地脚本**：已参考 Colab 笔记同步提供了一份 Windows 一键搭建脚本（见下方 [scripts/setup_windows.bat](scripts/setup_windows.bat)），方便显存充足（建议 16 GB+）的朋友本地复用。

---

### 最终成品 360° 动态预览（女骑士头身分离成品）

| 头部与五官特写（含双麻花辫） | 身体与盔甲部分（钢甲 / 皮带 / 战裙） |
| :---: | :---: |
| ![Face Close-up Turntable](docs/images/demo_face_closeup.gif) | ![Armor Body Turntable](docs/images/demo_armor_body.gif) |

---

## 一、核心亮点（相对原版一条龙流的工程改进）

本项目改编自开源项目 [PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D)，在保留核心高质量生成参数的基础上，针对真实角色生产与云端运行做了 5 项实用改造：

1. **分步解耦、可中断可质检**：拆分为 `Step01 → Step02 → Step03` 三个独立阶段，每步可先验收，遇到局部瑕疵（如手指、发丝、眼部衔接或穿模）可先在 Blender 修整再进入下一步，避免跑半小时全盘返工。
2. **全链路透明通道直通（防抠图翻车）**：3 个阶段统一新增 `InvertMask` + `开关：自动抠图`（默认 `false`）。使用透明底 PNG 时直接绕过 BiRefNet，彻底解决浅色背景把头模误判成“白衣服/肩膀”或把脸部掏空的问题。
3. **纯引擎拆分，更干净省显存**：将粗模阶段拆为纯 **TRELLIS.2**（`Step01_CM.json`）与纯 **Pixal3D + MoGe**（`Step01_CM_Pixal3D.json`）两份工作流，移除冗余切换分支，统一裁剪边距 `pad_factor = 1.05` 以提高主体有效像素占比。
4. **中英双语工作流 + 规范化输出**：`workflows/zh/` 与 `workflows/en/` 提供功能完全一致的双语版本；`Step03_Tex.json` 重排为 6 个清晰的阶段分组并精简为仅输出最终成品 `step03_final_*.glb`；产物统一按 `step01/ → step02/ → step03/` 归档。
5. **Colab L4 一键免 Token 环境**：[ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) 自动安装 Blender 5.0 无头 EGL 渲染环境、锁定 7 个自定义节点的稳定 commit、预下载 16 个公开权重（全程免 `HF_TOKEN`），并支持挂载 Google Drive 自动保存产出。

---

## 二、流程效果展示

### 1. 全流程阶段演变
![Pipeline Stages](docs/images/pipeline_stages.jpg)

### 2. 进阶玩法：单图全身直出 vs 头身分离建模
对于游戏主角等对五官要求较高的角色，强烈建议采用**「先做独立头部 → 再做独立身体 → Blender 嵌套组装」**的标准模块化流程，让头和身各自独享完整的 `1024/1536` 建模与 `2K PBR` 贴图预算：

1. **Step A（先头部）**：使用干净透明底的独立头模参考图（如 `examples/paladin_head_cutout.png`，发不过领、圆柱脖颈无衣领），按 `Step01 → Step02 → Step03` 单独跑出高精头部（建议 `target_tris = 15000` 左右，本例约 **17.1K** 三角面）。
2. **Step B（再身体）**：使用无头中空立领 + 标准 A-Pose 的身体参考图（如 `examples/paladin_body_cutout.png`，掌心朝前、五指张开防六指），再单独跑出高精身体（建议 `target_tris = 25000` 左右，本例约 **24.9K** 三角面）。
3. **Step C（Blender 嵌套组装）**：遵循 AAA 游戏常用做法，将头部与身体**保持独立网格（不强行焊接）**，把脖颈自然插入中空立领隐藏接缝，合计约 **42.0K** 三角面，且方便后续按部位做绑骨权重隔离。

![Split Head Body Workflow](docs/images/split_head_body_workflow.jpg)

![Split vs Single](docs/images/split_vs_single.jpg)

### 3. Step03 产出的 2K PBR 贴图通道
`step03_final_*.glb` 内置了完整 PBR 贴图（Base Color / Metallic / Roughness + Bake Forger 法线与 AO），可直接导入 Blender / Unity / Unreal 学习使用：
![PBR Maps](docs/images/pbr_maps.jpg)

---

## 三、仓库结构

```text
.
├── ImageTo3D_Character_Colab_L4.ipynb   # Colab L4 一键部署笔记（免 HF_TOKEN）
├── scripts/
│   ├── setup_windows.bat                # Windows 一键安装入口（双击运行）
│   ├── setup_windows.ps1                # Windows 完整环境与模型安装脚本
│   └── run_windows.bat                  # Windows 启动 ComfyUI 脚本
├── workflows/
│   ├── zh/                              # 中文版工作流
│   │   ├── Step01_CM.json
│   │   ├── Step01_CM_Pixal3D.json
│   │   ├── Step02_HD.json
│   │   └── Step03_Tex.json
│   └── en/                              # 英文版工作流（与中文版参数完全一致）
│       ├── Step01_CM.json
│       ├── Step01_CM_Pixal3D.json
│       ├── Step02_HD.json
│       └── Step03_Tex.json
├── docs/
│   ├── prompt_guide.md                  # AI 生图提示词规范与模板（中文）
│   ├── prompt_guide_en.md               # AI Image Prompt Guide & Templates (English)
│   └── images/                          # 展示图与 360° 动态 GIF
├── examples/                            # 开箱即测的女骑士透明底参考图
│   ├── paladin_full_cutout.png
│   ├── paladin_head_cutout.png
│   └── paladin_body_cutout.png
├── LICENSE
├── README.md                            # 简体中文文档
└── README_EN.md                         # English Documentation
```

---

## 四、快速上手（Google Colab L4）

### Step 0：准备云端环境
1. 点击顶部 **Open in Colab** 徽章（或手动上传 [ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) 到 Colab）。
2. 顶部菜单：**代码执行程序 (Runtime) → 更改运行时类型**，选择 **L4 GPU (24 GB)**。
3. 点击 **全部运行 (Run all)**，约 6～9 分钟完成安装与模型下载。
4. 点击第 4 个单元格输出的代理链接打开 ComfyUI（如遇代理断连，可将 `ACCESS_MODE` 切为 `cloudflared`）。

> 也可直接使用 `examples/` 目录中的女骑士透明底 PNG 进行首次跑通测试。

### 备选：Windows 本地一键部署（16 GB+ 显存推荐）
1. 确保本地已安装 **Git for Windows**、**Python 3.11 / 3.12**（勾选加入 `PATH`）及 NVIDIA 驱动（建议留出至少 50 GB 磁盘空间）。
2. 双击运行 [scripts/setup_windows.bat](scripts/setup_windows.bat)，脚本会自动安装独立 `venv` 的 ComfyUI、CUDA PyTorch、便携版 Blender 5.0、7 个锁定 commit 的自定义节点、16 个公开权重（免 `HF_TOKEN`），并将双语工作流复制到 ComfyUI 侧边栏。
   - *如需跳过模型下载或自定义安装目录，可用 PowerShell 运行 `.\scripts\setup_windows.ps1 -InstallRoot D:\AI -SkipModels`。*
3. 安装完成后，双击 [scripts/run_windows.bat](scripts/run_windows.bat) 启动 ComfyUI。
4. **注意**：在 Windows 上使用 `Step03_Tex.json` 时，请将节点 `324` 的 Blender 路径改为安装结束时打印的本地 `blender.exe` 路径。

> *注：由于本人本地显卡显存不足，该 Windows 脚本严格对齐 Colab L4 笔记本的节点版本与权重列表编写（已移除 Linux 专属的 EGL 补丁），**尚未在高显存 Windows 实机上完整端到端跑测**。*

### Step 1 → Step 2 → Step 3 执行与产物衔接

> 所有产出默认保存在 `/content/ComfyUI/output/`（若单元格 1 开启 Google Drive 挂载，会自动同步至 `/MyDrive/ComfyUI_Hi3D_Output/`）。

| 阶段 | 拖入工作流（`zh/` 或 `en/`） | 输入要求 | 输出路径与命名 | 下一步怎么接 |
| :--- | :--- | :--- | :--- | :--- |
| **Step 01（二选一）** | `Step01_CM.json`（TRELLIS.2）<br>`Step01_CM_Pixal3D.json`（Pixal3D） | 1:1 透明底 PNG（开关保持 `false`）<br>或不透明深底 JPG（开关设为 `true`） | `step01/step01_TRELLIS2_*.glb`<br>`step01/step01_Pixal3D_*.glb` | 送入 **Step 02** |
| **Step 02** | `Step02_HD.json` | Step 01 粗模 + **同一张参考图**（开关保持一致） | `step02/step02_512_*.glb`<br>`step02/step02_1024_*.glb`<br>**`step02/step02_1536_*.glb`** | 优先将 **`step02_1536_*.glb`** 送入 **Step 03** |
| **Step 03** | `Step03_Tex.json` | `step02_1536_*.glb` + **同一张参考图**（开关保持一致） | **`step03/step03_final_*.glb`** | **最终成品**（已打包低模、UV 与 2K PBR 贴图） |

---

## 五、实用参数、已知问题与避坑经验

### 1. UltraTex 上色模型选择：`Q8_0` vs `Q4_0`
`Step03_Tex.json` 的节点 `354` 默认使用 **`FLUX.2-klein-base-9B Q8_0`**，Colab 笔记也已同时预装原版 **`Q4_0`**（均免 `HF_TOKEN`，可在下拉框直接切换）：
- 在当前有限的测试样本下，`Q8_0` 与 `Q4_0`（以及同为 8-bit 的 `FP8`）肉眼可见的差异并不明显，可能受样本数量与单图风格影响尚未完全拉开差距。
- **实用建议**：**显存紧张时优先选用 `Q4_0`**（占用约 7–8 GB）；**显存充裕时（如 Colab L4 24 GB）仍建议保持默认 `Q8_0`**，以获得更高的量化保真度与更稳的细节余量。

### 2. 常见瑕疵与一键修复：眼球“胶水状”粘连
- **现象**：成品模型的**眼睛部分**经常会出现眼球贴图与眼眶底模衔接不佳，呈现轻微的**“胶水状”反光粘连、发白或糊边**（单图 AI 上色在凹陷眼窝与高光球面处的典型通病）。
- **解决方式**：**修复非常简单**——将 `step03_final_*.glb` 导入 Blender 后，可以直接借助 AI 助手（如 Blender MCP / 自动化脚本）对眼部区域做法线重算、平滑与局部材质/贴图修正，几分钟即可恢复自然通透的眼神。

### 3. 参考图与抠图开关
- **首选透明底 PNG**（`开关：自动抠图 = false`），避免自动抠图对浅灰/纯白背景产生误判。
- 若直接输入不透明图（`开关：自动抠图 = true`），请尽量使用**深炭灰 `#2B2B2B` 等高对比纯色背景**。
- 完整的生图提示词模板、A-Pose 防六指技巧、头身分离要点见：[docs/prompt_guide.md](docs/prompt_guide.md)（[English Version](docs/prompt_guide_en.md)）。

### 4. 其他常见问题
- **Step 01 粗模表面有细小针孔/噪点？** 正常现象，属于 `1024` 体素解码特性。`Step02_HD.json` 内置的两次 `Remesh` 水密重构会自动补实，无需预先手修。
- **Step 03 的 Blender 路径怎么填？** Colab 环境下节点 `324` 已预设为 `/content/blender/blender`，无需改动；若在本地 Windows 运行，改为本地 `blender.exe` 路径即可。
- **建议面数如何调？** `Step03_Tex.json` 节点 `335` 默认 `target_tris = 20000`；头身分离制作时，一般建议独立头模 `15000` 面、身体 `25000` 面。

---

## 六、协议与致谢 / License & Credits

> [!IMPORTANT]
> - **本仓库自有内容**（分步工作流改动、中英文说明、Colab 笔记、提示词指南、展示图）：基于 [MIT License](LICENSE) 开源。
> - **上游模型与权重保留各自独立许可（并非全部开源商用）**：
>   - **FLUX.2 Klein base 9B**（`Step03_Tex.json` 中的 UltraTex 贴图上色底座，Black Forest Labs）：受 **`FLUX Non-Commercial License v2.1`** 约束（**非宽松开源协议，仅限非商业学习研究**；如需商用必须另行获得商业授权或更换商用协议的贴图模型）。
>   - **Hi3D** 节点与权重（AeroX / OCEANO HK HOLDING LIMITED）：遵循 **Hi3D Open License Agreement v1.0**（如将 Hi3D 本身集成至产品/服务需遵循其署名与体量限制）。
>   - **TRELLIS.2 / Pixal3D / MoGe / DINOv3** 等模型各自遵循对应官方许可（其中 DINOv3 遵循 Meta DINOv3 License）。
> - 本说明不构成法律意见，使用前请自行核对各上游仓库最新协议。

### 特别致谢
- 基础管线灵感与原版工作流：[PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D)
- Hi3D ComfyUI 节点与权重：[Aero-Ex/Aero-Ex-ComfyUI-Hi3D](https://github.com/Aero-Ex/Aero-Ex-ComfyUI-Hi3D)
- 减面、烘焙、焊接与 UltraTex 节点：[Mstafa-awad](https://github.com/Mstafa-awad)（`LODTailor` / `Bake Forger` / `FastMergeByDistance` / `UltraTex-ComfyUI-nodes` / `ComfyUI-Memory-Cleaner`）
- UltraTex 模型：[Yibo-Zhang/UltraTex](https://github.com/Yibo-Zhang/UltraTex)
- GGUF 加载器：[city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF)
