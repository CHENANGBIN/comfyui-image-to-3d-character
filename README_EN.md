# Image-to-3D Game Character Pipeline (ComfyUI + Colab L4, Bilingual Modular Edition)

[简体中文](README.md) | **English**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CHENANGBIN/comfyui-image-to-3d-character/blob/main/ImageTo3D_Character_Colab_L4.ipynb)
[![License: MIT](https://img.shields.io/badge/Code%20%26%20Workflows-MIT-blue.svg)](LICENSE)
[![Non-Commercial Warning](https://img.shields.io/badge/Usage-Personal%20Learning%20Only-red.svg)](#6-license--credits)

> [!CAUTION]
> **STRICTLY FOR PERSONAL LEARNING AND RESEARCH — NO COMMERCIAL USE!**
> While the workflows and deployment scripts authored in this repository are MIT-licensed, **the texturing stage (`Step03` / UltraTex) relies on `FLUX.2 Klein base 9B`, which is NOT permissively open-source** — it is governed by Black Forest Labs' **`FLUX Non-Commercial License v2.1`**. Therefore, textured outputs from this pipeline must **only be used for personal learning, evaluation, and non-commercial exploration**.

A modular ComfyUI workflow suite and **Google Colab L4 (24 GB)** one-click deployment notebook for generating game-ready 3D characters (with **both Chinese and English workflows & docs**):

**Single Reference Image → 1024 Coarse Mesh (TRELLIS.2 / Pixal3D) → Hi3D 1536 High-Detail Sculpt → Decimation + 2K PBR Baking & Texturing**

![Female Paladin Showcase](docs/images/hero.jpg)

---

## Preface

- **Background & Scope**: I'm a **game backend developer**, not a professional artist, TA, or 3D modeler. Exploring and packaging this pipeline is purely a **hobby and personal learning project** — it is **not production-ready** and should not be treated as a studio-grade asset pipeline.
- **Why Google Colab**: My **local GPU does not have enough VRAM** to run the full TRELLIS.2 / Pixal3D + Hi3D 1536 + UltraTex stack, so all actual testing was performed on cloud **Colab L4 (24 GB)** instances.
- **Windows Local Support**: A mirrored Windows one-click setup script ([scripts/setup_windows.bat](scripts/setup_windows.bat)) is included for users with 16 GB+ local VRAM.

---

### Final Model 360° Turntables (Modular Head + Body Assembly)

| Face & Hair Close-up (with Twin Braids) | Body & Armor (Steel Plates / Belts / Tabard) |
| :---: | :---: |
| ![Face Close-up Turntable](docs/images/demo_face_closeup.gif) | ![Armor Body Turntable](docs/images/demo_armor_body.gif) |

---

## 1. Key Improvements Over the Original All-in-One Flow

Adapted from [PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D), this repository keeps the proven core generation parameters while adding 5 practical production improvements:

1. **Modular 3-Stage Pipeline**: Decoupled into `Step01 → Step02 → Step03` so you can visually inspect each stage and fix local defects (extra fingers, eye seams, clipping) in Blender before proceeding — no more losing 30 minutes to a single late failure.
2. **Unified Alpha-Mask Bypass (No BiRefNet Hallucinations)**: All 3 stages include `InvertMask` + `Switch: Auto Cutout` (default `false`). Transparent PNGs bypass BiRefNet entirely, preventing light backgrounds from being misclassified as white shirts/shoulders or hollowing out faces.
3. **Clean Single-Engine Coarse Workflows**: Split into dedicated **TRELLIS.2** (`Step01_CM.json`) and **Pixal3D + MoGe** (`Step01_CM_Pixal3D.json`) files with `pad_factor = 1.05` to maximize effective subject resolution.
4. **Bilingual Workflows & Organized Outputs**: Identical Chinese (`workflows/zh/`) and English (`workflows/en/`) workflows; `Step03_Tex.json` is reorganized into 6 clean stage groups and trimmed to save only `step03_final_*.glb`. Outputs follow `step01/ → step02/ → step03/`.
5. **Zero-Token Colab L4 Setup**: [ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) installs headless Blender 5.0 (EGL), pins 7 verified custom node commits, downloads 16 public weights (no `HF_TOKEN` needed), and optionally syncs outputs to Google Drive.

---

## 2. Visual Progression

### Pipeline Stages
![Pipeline Stages](docs/images/pipeline_stages.jpg)

### Pro Tip: Full-Body Single Pass vs. Modular Head/Body Split
For hero characters where facial sharpness matters, follow the modular **"Head First → Body Second → Blender Tuck-In Assembly"** workflow so both parts get their own full `1024/1536` sculpt and `2K PBR` texture budget:

1. **Step A (Head First)**: Run `Step01 → Step02 → Step03` on a clean transparent head-only reference (e.g., `examples/paladin_head_cutout.png`, hair clear of collar, clean cylindrical neck). Recommended `target_tris ≈ 15000` (this example: **17.1K** tris).
2. **Step B (Body Second)**: Run the same pipeline on a headless A-Pose body reference with a hollow standing collar (e.g., `examples/paladin_body_cutout.png`, palms forward with spread fingers). Recommended `target_tris ≈ 25000` (this example: **24.9K** tris).
3. **Step C (Blender Tuck-In Assembly)**: Keep head and body as **separate (unwelded) meshes** per standard AAA character pipelines, tucking the neck inside the hollow collar to conceal the seam (~**42.0K** tris total, making subsequent rigging weight isolation much cleaner).

![Split Head Body Workflow](docs/images/split_head_body_workflow.jpg)

![Split vs Single](docs/images/split_vs_single.jpg)

### 2K PBR Texture Maps from Step03
`step03_final_*.glb` embeds Base Color, Metallic, Roughness, and Bake Forger Normal/AO maps, ready for Blender / Unity / Unreal learning projects:
![PBR Maps](docs/images/pbr_maps.jpg)

---

## 3. Repository Structure

```text
.
├── ImageTo3D_Character_Colab_L4.ipynb   # One-click Colab L4 notebook (no HF_TOKEN)
├── scripts/
│   ├── setup_windows.bat                # Windows one-click installer launcher
│   ├── setup_windows.ps1                # Windows environment & models setup script
│   └── run_windows.bat                  # Windows ComfyUI launcher
├── workflows/
│   ├── zh/                              # Chinese ComfyUI workflows
│   │   ├── Step01_CM.json
│   │   ├── Step01_CM_Pixal3D.json
│   │   ├── Step02_HD.json
│   │   └── Step03_Tex.json
│   └── en/                              # English ComfyUI workflows (identical parameters)
│       ├── Step01_CM.json
│       ├── Step01_CM_Pixal3D.json
│       ├── Step02_HD.json
│       └── Step03_Tex.json
├── docs/
│   ├── prompt_guide.md                  # AI Reference Image Prompt Guide (Chinese)
│   ├── prompt_guide_en.md               # AI Reference Image Prompt Guide (English)
│   └── images/                          # Renders & 360° animated GIFs
├── examples/                            # Ready-to-test transparent PNG samples
│   ├── paladin_full_cutout.png
│   ├── paladin_head_cutout.png
│   └── paladin_body_cutout.png
├── LICENSE
├── README.md                            # Chinese README
└── README_EN.md                         # English README
```

---

## 4. Quick Start (Google Colab L4)

1. Click **Open in Colab** above (or upload [ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) manually).
2. Select **Runtime → Change runtime type → L4 GPU (24 GB)**.
3. Click **Run all** (~6–9 minutes).
4. Open the printed ComfyUI URL (switch `ACCESS_MODE` to `cloudflared` if the Colab proxy disconnects).

### Optional: Windows Local One-Click Setup (16 GB+ VRAM Recommended)
1. Install **Git for Windows**, **Python 3.11 / 3.12** (added to `PATH`), and an up-to-date NVIDIA driver (~50 GB free disk space recommended).
2. Double-click [scripts/setup_windows.bat](scripts/setup_windows.bat) — it creates an isolated ComfyUI `venv` with CUDA PyTorch, installs portable Blender 5.0, clones the 7 pinned custom node commits, downloads all 16 public models (no `HF_TOKEN`), and copies both `zh/` and `en/` workflows into ComfyUI's sidebar.
   - *Optional flags via PowerShell: `.\scripts\setup_windows.ps1 -InstallRoot D:\AI -SkipModels`.*
3. Launch ComfyUI via [scripts/run_windows.bat](scripts/run_windows.bat).
4. **Important**: In `Step03_Tex.json`, update node `324` (`Blender path`) to the local `blender.exe` path printed at the end of setup.

> *Note: Because my local GPU lacks sufficient VRAM, the Windows script mirrors the tested Colab L4 commits and weights (without the Linux-only EGL patch), and **has not been tested end-to-end on a local high-VRAM Windows machine**.*

> Outputs are saved under `/content/ComfyUI/output/` (or `/MyDrive/ComfyUI_Hi3D_Output/` if Google Drive is mounted in Cell 1).

| Stage | Workflow (`zh/` or `en/`) | Required Input | Output Path | Next Step |
| :--- | :--- | :--- | :--- | :--- |
| **Step 01 (pick one)** | `Step01_CM.json` (TRELLIS.2)<br>`Step01_CM_Pixal3D.json` (Pixal3D) | 1:1 transparent PNG (`Auto Cutout = false`)<br>or opaque dark-BG JPG (`true`) | `step01/step01_TRELLIS2_*.glb`<br>`step01/step01_Pixal3D_*.glb` | Feed to **Step 02** |
| **Step 02** | `Step02_HD.json` | Step 01 mesh + **same reference image** | `step02/step02_512_*.glb`<br>`step02/step02_1024_*.glb`<br>**`step02/step02_1536_*.glb`** | Feed **`step02_1536_*.glb`** to **Step 03** |
| **Step 03** | `Step03_Tex.json` | `step02_1536_*.glb` + **same reference image** | **`step03/step03_final_*.glb`** | **Final asset** (low-poly + UVs + 2K PBR) |

---

## 5. Practical Tips & Known Issues

### 1. UltraTex Quantization: `Q8_0` vs `Q4_0`
Node `354` in `Step03_Tex.json` defaults to **`FLUX.2-klein-base-9B Q8_0`**, and the notebook also pre-downloads **`Q4_0`** (both ungated and switchable via dropdown):
- In our limited test samples, the visual gap between `Q8_0` and `Q4_0` (as well as `FP8`) was subtle and not strongly differentiated due to small sample size.
- **Recommendation**: **Use `Q4_0` when VRAM is tight** (~7–8 GB); **keep `Q8_0` when VRAM is sufficient** (e.g., Colab L4 24 GB) for better theoretical fidelity and headroom.

### 2. Known Issue: "Gluey" Eye Seam Artifact (Easy AI Fix)
- **Symptom**: Final textured characters often show a slightly **"gluey" or blobby seam** where the eyeball texture meets the eyelid/socket mesh (a common single-image texturing artifact on glossy recessed geometry).
- **Fix**: Very easy to resolve — import `step03_final_*.glb` into Blender and use an AI assistant (e.g., Blender MCP or a quick script) to clean up eye normals, smoothing, and local texture/material contrast in a couple of minutes.

### 3. Reference Image & Prompt Guide
- Prefer **transparent PNGs** (`Auto Cutout = false`). If using opaque images (`true`), choose a **dark solid charcoal background (`#2B2B2B`)**.
- Full prompt templates (including A-Pose anti-six-finger rules and modular head/body guidelines): [docs/prompt_guide_en.md](docs/prompt_guide_en.md) ([中文版](docs/prompt_guide.md)).

### 4. Quick FAQ
- **Tiny pinholes on the Step 01 coarse mesh?** Completely normal for `1024` voxel decoding — the double watertight Remesh in `Step02_HD.json` seals them automatically.
- **Blender path in Step 03?** Pre-set to `/content/blender/blender` for Colab; change node `324` to your local `blender.exe` on Windows.
- **Triangle budget?** Defaults to `target_tris = 20000` (node `335`). For modular splits, `15000` for head and `25000` for body works well.

---

## 6. License & Credits

> [!IMPORTANT]
> - **Files authored in this repository** (workflow modifications, bilingual notes, Colab notebook, prompt guides, renders): [MIT License](LICENSE).
> - **Upstream models & weights keep their own separate licenses (NOT all permissive/commercial)**:
>   - **FLUX.2 Klein base 9B** (used by UltraTex in `Step03_Tex.json`, Black Forest Labs): governed by **`FLUX Non-Commercial License v2.1`** — **non-commercial learning & research only**.
>   - **Hi3D** nodes & weights (AeroX / OCEANO HK HOLDING LIMITED): **Hi3D Open License Agreement v1.0**.
>   - **TRELLIS.2 / Pixal3D / MoGe / DINOv3**: governed by their respective official licenses (DINOv3: Meta DINOv3 License).
> - This is not legal advice.

### Credits
- Base workflow inspiration: [PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D)
- Hi3D ComfyUI nodes & weights: [Aero-Ex/Aero-Ex-ComfyUI-Hi3D](https://github.com/Aero-Ex/Aero-Ex-ComfyUI-Hi3D)
- Decimation, baking, merging & UltraTex nodes: [Mstafa-awad](https://github.com/Mstafa-awad) (`LODTailor` / `Bake Forger` / `FastMergeByDistance` / `UltraTex-ComfyUI-nodes` / `ComfyUI-Memory-Cleaner`)
- UltraTex model: [Yibo-Zhang/UltraTex](https://github.com/Yibo-Zhang/UltraTex)
- GGUF loader: [city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF)
