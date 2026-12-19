# Image-to-3D Game Character Pipeline

**简体中文** | [English](README_EN.md)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CHENANGBIN/comfyui-image-to-3d-character/blob/main/ImageTo3D_Character_Colab_L4.ipynb)
[![License: MIT](https://img.shields.io/badge/Code%20%26%20Workflows-MIT-blue.svg)](LICENSE)
[![FLUX model license](https://img.shields.io/badge/FLUX%20model-Non--Commercial-orange.svg)](#六协议与致谢--license--credits)

> [!CAUTION]
> UltraTex 使用的 FLUX.2 Klein base 9B 受 [FLUX Non-Commercial License v2.1](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B/blob/main/LICENSE.md) 约束。第 1(c)、2(a)–(b) 条限制模型及衍生模型的使用，商业生产或面向终端用户提供生成服务需另行取得相应授权。第 2(d) 条允许在遵守其他限制的前提下将输出用于商业用途。请同时核对第 2(e) 条的内容审核与披露要求，以及其他上游许可和素材权利。

一套面向**游戏角色资产学习与原型制作**的 ComfyUI 分步式工作流与 **Google Colab L4** 一键部署方案，提供中/英双语工作流与文档：

**单张参考图 → 1024 粗模（TRELLIS.2 / Pixal3D） → Hi3D 1536 高精雕刻 → 智能减面 + 2K PBR 烘焙上色**

两套流程交付的都是**静态 GLB 网格**。用于动画前，还需完成骨骼绑定、蒙皮和形变测试。

![Female Paladin Showcase](docs/images/hero.jpg)

---

## 前言

- **关于作者与定位**：本人本职是**游戏后端开发**，并非专业美术、TA 或 3D 建模师。整理和验证这套工作流纯粹是**一时兴趣与个人学习爱好**，流程与成品均**不具备直接投入商业/生产环境的标准**，欢迎交流指正。
- **为什么采用 Google Colab 方案**：因为**个人本地显卡显存不足**以支撑 TRELLIS.2 / Pixal3D + Hi3D 1536 + UltraTex 的完整测试，所以整套验证都是在云端 **Colab L4 (24 GB)** 上跑通的。
- **关于 Windows 本地脚本**：已参考 Colab 笔记同步提供了一份 Windows 一键搭建脚本（见下方 [scripts/setup_windows.bat](scripts/setup_windows.bat)），方便显存充足（建议 16 GB+）的朋友本地复用。

---

### 最终成品 360° 动态预览

| 头部与五官特写 | 身体与盔甲 |
| :---: | :---: |
| ![Face Close-up Turntable](docs/images/demo_face_closeup.gif) | ![Armor Body Turntable](docs/images/demo_armor_body.gif) |

---

## 一、核心亮点

本项目基于 [PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D) 构建，核心特点如下：

1. **分步解耦、可质检**：拆分为 `Step01 → Step02 → Step03` 三个独立阶段，每步均可先验收，遇到局部瑕疵（如手指、发丝、眼部衔接或穿模）可先在 Blender 修整再进入下一步。
2. **透明通道直通抠图开关**：3 个阶段均内置 `InvertMask` + `开关：自动抠图`（默认 `false`）。使用透明底 PNG 时直接绕过 BiRefNet，避免浅色背景被误判为多余衣物/肩膀或脸部破损。
3. **独立粗模引擎**：提供纯 **TRELLIS.2**（`Step01_CM.json`）与纯 **Pixal3D + MoGe**（`Step01_CM_Pixal3D.json`）两份工作流，统一 `pad_factor = 1.05` 提高主体有效像素占比。
4. **双语工作流与规范化输出**：提供 `workflows/zh/` 与 `workflows/en/` 双语版本；`Step03_Tex.json` 按 6 个阶段分组并仅输出 `step03_final_*.glb`；产物统一归档至 `step01/ → step02/ → step03/`。
5. **一键云端环境**：[ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) 自动配置 Blender 5.0 无头 EGL 环境、7 个锁定 commit 的自定义节点及 16 个免 Token 公开模型，支持挂载 Google Drive 自动保存产出。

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

对照图中的全身直出约 25K 三角面、1 套 2K 贴图，头身分离约 42K 三角面、2 套 2K 贴图。两者的几何和贴图预算均不同，无法单独衡量拆分带来的收益。

### 3. Step03 产出的 2K PBR 贴图通道
`step03_final_*.glb` 包含 2K 基础色、金属度与粗糙度打包贴图，以及法线贴图。Bake Forger 节点 `341` 默认仅烘焙法线，环境光遮蔽（AO）已关闭。
![PBR Maps](docs/images/pbr_maps.jpg)

---

## 拓展方案：Q 版 / 潮玩手办两步精简版

针对 2.8–3.0 头身 Q 版角色、盲盒手办与卡通萌宠，仓库同步提供精简版两步流程 **`Step01_HD_PixarQ → Step02_Tex_PixarQ`**（跳过 Hi3D 1536 阶段，省去 Pixal3D 和 MoGe 两份权重，减少约 6.25 GB 下载量）：

- **展示文档与生图提示词**：[docs/chibi_guide.md](docs/chibi_guide.md)（[English](docs/chibi_guide_en.md)）
- **Colab L4 一键笔记**：[ImageTo3D_Chibi_Colab_L4.ipynb](ImageTo3D_Chibi_Colab_L4.ipynb)

![Chibi Figurine Showcase](docs/images/chibi_hero.jpg)

---

## 三、仓库结构

```text
.
├── ImageTo3D_Character_Colab_L4.ipynb   # Colab L4 写实三步部署笔记
├── ImageTo3D_Chibi_Colab_L4.ipynb       # Colab L4 Q 版两步精简部署笔记
├── scripts/
│   ├── setup_windows.bat                # Windows 一键安装入口
│   ├── setup_windows.ps1                # Windows 参数入口（支持 -Profile chibi）
│   ├── setup_windows.py                 # Windows 安装和启动逻辑
│   ├── setup_assets.py                  # Git 版本与下载校验
│   ├── sync_notebooks.py                # 同步两份独立 Colab 笔记
│   └── run_windows.bat                  # Windows 启动 ComfyUI 脚本
├── workflows/
│   ├── zh/                              # 写实三步中文版工作流
│   │   ├── Step01_CM.json
│   │   ├── Step01_CM_Pixal3D.json
│   │   ├── Step02_HD.json
│   │   └── Step03_Tex.json
│   ├── en/                              # 写实三步英文版工作流
│   │   ├── Step01_CM.json
│   │   ├── Step01_CM_Pixal3D.json
│   │   ├── Step02_HD.json
│   │   └── Step03_Tex.json
│   └── chibi/                           # Q 版两步精简工作流（zh / en）
│       ├── zh/ (Step01_HD_PixarQ.json, Step02_Tex_PixarQ.json)
│       └── en/ (Step01_HD_PixarQ.json, Step02_Tex_PixarQ.json)
├── docs/
│   ├── prompt_guide.md                  # 提示词规范与模板（中文）
│   ├── prompt_guide_en.md               # Prompt Guide (English)
│   ├── chibi_guide.md                   # Q 版展示与提示词指南（中文）
│   ├── chibi_guide_en.md                # Chibi Guide (English)
│   └── images/                          # 展示图与 360° GIF
├── examples/                            # 示例透明底参考图
│   ├── paladin_full_cutout.png
│   ├── paladin_head_cutout.png
│   ├── paladin_body_cutout.png
│   └── dino_front_cutout.png
├── LICENSE
├── README.md                            # 简体中文文档
└── README_EN.md                         # English Documentation
```

---

## 四、快速上手（Google Colab L4）

### Step 0：准备云端环境
1. 点击顶部 **Open in Colab** 徽章（或手动上传 [ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) 到 Colab）。
2. 顶部菜单：**代码执行程序 (Runtime) → 更改运行时类型**，选择 **L4 GPU (24 GB)**。
3. 点击 **全部运行 (Run all)**，首次需下载约 46.9 GB 模型，耗时取决于网络与磁盘速度。
4. 点击第 4 个单元格输出的代理链接打开 ComfyUI（如遇代理断连，可将 `ACCESS_MODE` 切为 `cloudflared`）。

> 也可直接使用 `examples/` 目录中的示例透明底 PNG 进行首次测试。

### 备选：Windows 本地一键部署（16 GB+ 显存推荐）
1. 确保本地已安装 **Git for Windows**、**Python 3.11 / 3.12**（勾选加入 `PATH`）及 NVIDIA 驱动（建议留出约 80 GB 磁盘空间）。
2. 双击运行 [scripts/setup_windows.bat](scripts/setup_windows.bat)，脚本会自动安装独立 `venv` 的 ComfyUI、CUDA PyTorch、便携版 Blender 5.0、7 个锁定 commit 的自定义节点、16 个公开权重（免 `HF_TOKEN`），并将双语工作流复制到 ComfyUI 侧边栏。
   - *如需跳过模型下载、仅下载 Q 版权重或自定义安装目录，可用 PowerShell 运行 `.\scripts\setup_windows.ps1 -InstallRoot D:\AI -Profile chibi`（或 `-SkipModels`）。*
3. 安装成功后会把安装目录记录在本机 `scripts/.install-root`。双击 [scripts/run_windows.bat](scripts/run_windows.bat) 启动 ComfyUI。
4. **注意**：在 Windows 上使用 `Step03_Tex.json` 或 `Step02_Tex_PixarQ.json` 时，请将节点 `324` 的 Blender 路径改为安装结束时打印的本地 `blender.exe` 路径。

建议使用独立的安装目录。安装程序固定了 ComfyUI `3345662d7ab1`、七个节点及所有模型版本。Windows 默认安装 PyTorch 2.8.0（CUDA 12.8）和 [Triton for Windows 3.4](https://github.com/woct0rdho/triton-windows)，请使用兼容的 NVIDIA 驱动。已有 `blender` 目录却找不到 `blender.exe` 时，安装会停止并保留原目录，可改用其他 `-InstallRoot`。

Windows 和 Colab 都会校验新下载的 Blender 安装包以及所有选定模型的 SHA-256，包括已缓存的模型。下载中断后可重新运行安装步骤。若原模型校验失败，替代文件通过校验后才会将原文件备份为 `.bak`。

> *注：由于本人本地显卡显存不足，该 Windows 脚本严格对齐 Colab L4 笔记本的节点版本与权重列表编写（已移除 Linux 专属的 EGL 补丁），**尚未在高显存 Windows 实机上完整端到端跑测**。*

### Step 1 → Step 2 → Step 3 执行与产物衔接

> 所有产出在 Windows 上保存在安装目录下的 `ComfyUI/output/`。Colab 默认直接写入 `/MyDrive/ComfyUI_Hi3D_Output/`，关闭 Drive 挂载后写入 `/content/ComfyUI/output/`。

| 阶段 | 拖入工作流（`zh/` 或 `en/`） | 输入要求 | 输出路径与命名 | 下一步怎么接 |
| :--- | :--- | :--- | :--- | :--- |
| **Step 01（二选一）** | `Step01_CM.json`（TRELLIS.2）<br>`Step01_CM_Pixal3D.json`（Pixal3D） | 1:1 透明底 PNG（开关保持 `false`）<br>或不透明深底 JPG（开关设为 `true`） | `step01/step01_TRELLIS2_*.glb`<br>`step01/step01_Pixal3D_*.glb` | 送入 **Step 02** |
| **Step 02** | `Step02_HD.json` | Step 01 粗模 + **同一张参考图**（开关保持一致） | `step02/step02_512_*.glb`<br>`step02/step02_1024_*.glb`<br>**`step02/step02_1536_*.glb`** | 优先将 **`step02_1536_*.glb`** 送入 **Step 03** |
| **Step 03** | `Step03_Tex.json` | `step02_1536_*.glb` + **同一张参考图**（开关保持一致） | **`step03/step03_final_*.glb`** | **最终成品**（已打包低模、UV 与 2K PBR 贴图） |

---

## 五、实用参数、已知问题与避坑经验

### 1. UltraTex 上色模型选择：`Q8_0` vs `Q4_0`
`Step03_Tex.json` 节点 `354` 默认使用 **`FLUX.2-klein-base-9B Q8_0`**，环境同时预装 **`Q4_0`**（均免 `HF_TOKEN`，下拉框直接切换）：
- 在当前有限的测试样本下，`Q8_0` 与 `Q4_0` 的肉眼差异不明显，可能受样本量限制尚未完全拉开差距。
- **建议**：显存紧张时优先选用 **`Q4_0`**（约 7–8 GB）；显存充裕时（如 Colab L4 24 GB）仍建议使用精度更高的 **`Q8_0`**。

### 2. 常见瑕疵与处理建议：眼球“胶水状”粘连
- **现象**：成品模型的**眼睛部分**经常会出现眼球贴图与眼眶底模衔接不佳，呈现轻微的**“胶水状”反光粘连、发白或糊边**（单图 AI 上色在凹陷眼窝与高光球面处的典型通病）。
- 在 Blender 中分别检查法线与基础色贴图，按问题位置修正着色或贴图接缝。若眼睑和眼球几何粘连，制作动画前可能需要局部改模。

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
> - **本仓库自有内容**（工作流、文档、Colab 笔记、部署脚本、展示图）：基于 [MIT License](LICENSE) 开源。
> - **上游模型与权重保留各自独立许可**：
>   - 两套工作流均通过 UltraTex 使用 **FLUX.2 Klein base 9B**。请分别核对[许可原文](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B/blob/main/LICENSE.md)第 1(c) 条和第 2 条中的模型使用与输出使用条件。
>   - **Hi3D** 节点与权重（AeroX / OCEANO HK HOLDING LIMITED）：遵循 **Hi3D Open License Agreement v1.0**（如将 Hi3D 本身集成至产品/服务需遵循其署名与体量限制）。
>   - **TRELLIS.2 / Pixal3D / MoGe / DINOv3** 等模型各自遵循对应官方许可（其中 DINOv3 遵循 Meta DINOv3 License）。
> - 本说明不构成法律意见，使用前请自行核对各上游仓库最新协议。

### 维护与自检

修改 `scripts/setup_assets.py` 后运行 `python scripts/sync_notebooks.py`，将版本信息和下载逻辑同步到两份独立笔记。运行 `python -m unittest discover -s tests -v` 可离线检查安装逻辑、笔记和工作流。

### 特别致谢
- 基础管线灵感与原版工作流：[PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D)
- Hi3D ComfyUI 节点与权重：[Aero-Ex/Aero-Ex-ComfyUI-Hi3D](https://github.com/Aero-Ex/Aero-Ex-ComfyUI-Hi3D)
- 减面、烘焙、焊接与 UltraTex 节点：[Mstafa-awad](https://github.com/Mstafa-awad)（`LODTailor` / `Bake Forger` / `FastMergeByDistance` / `UltraTex-ComfyUI-nodes` / `ComfyUI-Memory-Cleaner`）
- UltraTex 模型：[Yibo-Zhang/UltraTex](https://github.com/Yibo-Zhang/UltraTex)
- GGUF 加载器：[city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF)
