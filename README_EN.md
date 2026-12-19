# Image-to-3D Game Character Pipeline

[简体中文](README.md) | **English**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CHENANGBIN/comfyui-image-to-3d-character/blob/main/ImageTo3D_Character_Colab_L4.ipynb)
[![License: MIT](https://img.shields.io/badge/Code%20%26%20Workflows-MIT-blue.svg)](LICENSE)
[![FLUX model license](https://img.shields.io/badge/FLUX%20model-Non--Commercial-orange.svg)](#6-license--credits)

> [!CAUTION]
> UltraTex uses FLUX.2 Klein base 9B under the [FLUX Non-Commercial License v2.1](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B/blob/main/LICENSE.md). Sections 1(c) and 2(a)–(b) restrict use of the model and its derivatives. Commercial production and end-user generation services require separate authorization. Section 2(d) permits commercial use of outputs subject to the other restrictions. Check Section 2(e) for content review and disclosure obligations, plus the licenses and rights covering other models and inputs.

A modular ComfyUI workflow suite and **Google Colab L4** deployment notebook for prototyping 3D character assets, available in both Chinese and English:

**Single Reference Image → 1024 Coarse Mesh (TRELLIS.2 / Pixal3D) → Hi3D 1536 High-Detail Sculpt → Decimation + 2K PBR Baking & Texturing**

Both workflows export **static GLB meshes**. Animation requires separate rigging, skinning and deformation tests.

![Female Paladin Showcase](docs/images/hero.jpg)

---

## Preface

- **Background & Scope**: I'm a **game backend developer**, not a professional artist, TA, or 3D modeler. Exploring and packaging this pipeline is purely a **hobby and personal learning project** — it is **not production-ready** and should not be treated as a studio-grade asset pipeline.
- **Why Google Colab**: My **local GPU does not have enough VRAM** to run the full TRELLIS.2 / Pixal3D + Hi3D 1536 + UltraTex stack, so all actual testing was performed on cloud **Colab L4 (24 GB)** instances.
- **Windows Local Support**: A mirrored Windows one-click setup script ([scripts/setup_windows.bat](scripts/setup_windows.bat)) is included for users with 16 GB+ local VRAM.

---

### Final Model 360° Turntables

| Face Close-up | Body & Armor |
| :---: | :---: |
| ![Face Close-up Turntable](docs/images/demo_face_closeup.gif) | ![Armor Body Turntable](docs/images/demo_armor_body.gif) |

---

## 1. Key Highlights

Built upon [PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D), with these core features:

1. **Modular 3-Stage Pipeline**: Split into `Step01 → Step02 → Step03` so each stage can be inspected and refined (e.g., fingers, hair, eye seams, clipping) in Blender before continuing.
2. **Alpha-Mask Bypass Switch**: All 3 stages include `InvertMask` + `Switch: Auto Cutout` (default `false`), allowing transparent PNGs to bypass BiRefNet and prevent false shoulder/shirt artifacts or hollowed faces.
3. **Dedicated Coarse Engines**: Separate **TRELLIS.2** (`Step01_CM.json`) and **Pixal3D + MoGe** (`Step01_CM_Pixal3D.json`) workflows with `pad_factor = 1.05` to maximize effective subject resolution.
4. **Bilingual Workflows & Clean Outputs**: Chinese (`workflows/zh/`) and English (`workflows/en/`) workflows; `Step03_Tex.json` is organized into 6 stage groups and exports only `step03_final_*.glb` under `step01/ → step02/ → step03/`.
5. **One-Click Cloud Setup**: [ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) configures headless Blender 5.0 (EGL), 7 pinned custom nodes, and 16 public weights (no `HF_TOKEN`), with optional Google Drive output sync.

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

The single pass uses about 25K triangles and one 2K texture set. The split version uses about 42K triangles and two 2K sets. Both geometry and texture budgets change in this comparison.

### 2K PBR Texture Maps from Step03
`step03_final_*.glb` includes 2K base color, metallic-roughness and normal maps. Bake Forger node `341` bakes normals by default. Ambient occlusion (AO) is disabled.
![PBR Maps](docs/images/pbr_maps.jpg)

---

## Companion Variant: Chibi / Stylized Figurine 2-Step Pipeline

For 2.8–3.0 head-tall chibi characters, collectible figurines, and cute mascots, the repo also ships a streamlined **`Step01_HD_PixarQ → Step02_Tex_PixarQ`** workflow (omits Pixal3D / MoGe and skips the noisy Hi3D 1536 pass, saving ~6.25 GB in model downloads):

- **Showcase & Prompt Guide**: [docs/chibi_guide_en.md](docs/chibi_guide_en.md) ([中文版](docs/chibi_guide.md))
- **Colab L4 Notebook**: [ImageTo3D_Chibi_Colab_L4.ipynb](ImageTo3D_Chibi_Colab_L4.ipynb)

![Chibi Figurine Showcase](docs/images/chibi_hero.jpg)

---

## 3. Repository Structure

```text
.
├── ImageTo3D_Character_Colab_L4.ipynb   # Colab L4 3-step realistic notebook
├── ImageTo3D_Chibi_Colab_L4.ipynb       # Colab L4 2-step chibi notebook
├── scripts/
│   ├── setup_windows.bat                # Windows installer launcher
│   ├── setup_windows.ps1                # Windows setup arguments (-Profile chibi)
│   ├── setup_windows.py                 # Windows installation and launch
│   ├── setup_assets.py                  # Shared Git revisions and verified downloads
│   ├── sync_notebooks.py                # Update standalone Colab cells
│   └── run_windows.bat                  # Windows ComfyUI launcher
├── workflows/
│   ├── zh/                              # Realistic 3-step Chinese workflows
│   │   ├── Step01_CM.json
│   │   ├── Step01_CM_Pixal3D.json
│   │   ├── Step02_HD.json
│   │   └── Step03_Tex.json
│   ├── en/                              # Realistic 3-step English workflows
│   │   ├── Step01_CM.json
│   │   ├── Step01_CM_Pixal3D.json
│   │   ├── Step02_HD.json
│   │   └── Step03_Tex.json
│   └── chibi/                           # Chibi 2-step workflows (zh / en)
│       ├── zh/ (Step01_HD_PixarQ.json, Step02_Tex_PixarQ.json)
│       └── en/ (Step01_HD_PixarQ.json, Step02_Tex_PixarQ.json)
├── docs/
│   ├── prompt_guide.md                  # Prompt Guide (Chinese)
│   ├── prompt_guide_en.md               # Prompt Guide (English)
│   ├── chibi_guide.md                   # Chibi Guide (Chinese)
│   ├── chibi_guide_en.md                # Chibi Guide (English)
│   └── images/                          # Renders & 360° GIFs
├── examples/                            # Sample transparent PNGs
│   ├── paladin_full_cutout.png
│   ├── paladin_head_cutout.png
│   ├── paladin_body_cutout.png
│   └── dino_front_cutout.png
├── LICENSE
├── README.md                            # Chinese README
└── README_EN.md                         # English README
```

---

## 4. Quick Start (Google Colab L4)

1. Click **Open in Colab** above (or upload [ImageTo3D_Character_Colab_L4.ipynb](ImageTo3D_Character_Colab_L4.ipynb) manually).
2. Select **Runtime → Change runtime type → L4 GPU (24 GB)**.
3. Click **Run all** (about 46.9 GB of model downloads on the first run).
4. Open the printed ComfyUI URL (switch `ACCESS_MODE` to `cloudflared` if the Colab proxy disconnects).

### Optional: Windows Local One-Click Setup (16 GB+ VRAM Recommended)
1. Install **Git for Windows**, **Python 3.11 / 3.12** (added to `PATH`), and an up-to-date NVIDIA driver (~80 GB free disk space recommended).
2. Double-click [scripts/setup_windows.bat](scripts/setup_windows.bat) — it creates an isolated ComfyUI `venv` with CUDA PyTorch, installs portable Blender 5.0, clones the 7 pinned custom node commits, downloads all 16 public models (no `HF_TOKEN`), and copies both `zh/` and `en/` workflows into ComfyUI's sidebar.
   - *Optional flags via PowerShell: `.\scripts\setup_windows.ps1 -InstallRoot D:\AI -Profile chibi` (or `-SkipModels`).*
3. The launcher remembers the last successful install directory in `scripts/.install-root`. Launch ComfyUI via [scripts/run_windows.bat](scripts/run_windows.bat).
4. **Important**: In `Step03_Tex.json` or `Step02_Tex_PixarQ.json`, update node `324` (`Blender path`) to the local `blender.exe` path printed at the end of setup.

Use a dedicated install directory. Setup pins ComfyUI `3345662d7ab1`, seven custom nodes and all model revisions. Windows uses PyTorch 2.8.0 (CUDA 12.8) and [Triton for Windows 3.4](https://github.com/woct0rdho/triton-windows). Use a compatible NVIDIA driver. Setup stops if an existing `blender` folder lacks `blender.exe`. Choose another `-InstallRoot` to keep that folder intact.

Both platforms verify SHA-256 for new Blender archives and all selected weights, including cached models. Rerun setup after an interruption. A verified replacement preserves any mismatched original with a `.bak` suffix.

> *Note: Because my local GPU lacks sufficient VRAM, the Windows script mirrors the tested Colab L4 commits and weights (without the Linux-only EGL patch), and **has not been tested end-to-end on a local high-VRAM Windows machine**.*

> Windows saves results in `ComfyUI/output/` under the install directory. Colab writes directly to `/MyDrive/ComfyUI_Hi3D_Output/` by default or to `/content/ComfyUI/output/` with Drive disabled.

| Stage | Workflow (`zh/` or `en/`) | Required Input | Output Path | Next Step |
| :--- | :--- | :--- | :--- | :--- |
| **Step 01 (pick one)** | `Step01_CM.json` (TRELLIS.2)<br>`Step01_CM_Pixal3D.json` (Pixal3D) | 1:1 transparent PNG (`Auto Cutout = false`)<br>or opaque dark-BG JPG (`true`) | `step01/step01_TRELLIS2_*.glb`<br>`step01/step01_Pixal3D_*.glb` | Feed to **Step 02** |
| **Step 02** | `Step02_HD.json` | Step 01 mesh + **same reference image** | `step02/step02_512_*.glb`<br>`step02/step02_1024_*.glb`<br>**`step02/step02_1536_*.glb`** | Feed **`step02_1536_*.glb`** to **Step 03** |
| **Step 03** | `Step03_Tex.json` | `step02_1536_*.glb` + **same reference image** | **`step03/step03_final_*.glb`** | **Final asset** (low-poly + UVs + 2K PBR) |

---

## 5. Practical Tips & Known Issues

### 1. UltraTex Quantization: `Q8_0` vs `Q4_0`
Node `354` in `Step03_Tex.json` defaults to **`FLUX.2-klein-base-9B Q8_0`**, with **`Q4_0`** also pre-installed (both ungated and switchable via dropdown):
- In our limited test samples, the visual difference between `Q8_0` and `Q4_0` was subtle and not strongly differentiated due to small sample size.
- **Recommendation**: Use **`Q4_0`** when VRAM is tight (~7–8 GB); keep **`Q8_0`** when VRAM is sufficient (e.g., Colab L4 24 GB) for better theoretical fidelity.

### 2. Known Issue: "Gluey" Eye Seam Artifact
- **Symptom**: Final textured characters often show a slightly **"gluey" or blobby seam** where the eyeball texture meets the eyelid/socket mesh (a common single-image texturing artifact on glossy recessed geometry).
- Inspect the eye normals and base color in Blender. Correct shading or texture seams locally. Fused eyelids or eyeballs may need mesh edits before animation.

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
> - **Files authored in this repository** (workflows, docs, Colab notebook, scripts, renders): [MIT License](LICENSE).
> - **Upstream models & weights keep their own separate licenses**:
>   - **FLUX.2 Klein base 9B** is used by UltraTex in both pipelines. See the [model and output terms](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B/blob/main/LICENSE.md), especially Sections 1(c) and 2.
>   - **Hi3D** nodes & weights (AeroX / OCEANO HK HOLDING LIMITED): **Hi3D Open License Agreement v1.0**.
>   - **TRELLIS.2 / Pixal3D / MoGe / DINOv3**: governed by their respective official licenses (DINOv3: Meta DINOv3 License).
> - This is not legal advice.

### Maintenance and testing

After editing `scripts/setup_assets.py`, run `python scripts/sync_notebooks.py` to update both standalone notebooks. Run `python -m unittest discover -s tests -v` for offline installer, notebook and workflow checks.

### Credits
- Base workflow inspiration: [PixelArtistry-Hi3D](https://github.com/pixelartistry/PixelArtistry-Hi3D)
- Hi3D ComfyUI nodes & weights: [Aero-Ex/Aero-Ex-ComfyUI-Hi3D](https://github.com/Aero-Ex/Aero-Ex-ComfyUI-Hi3D)
- Decimation, baking, merging & UltraTex nodes: [Mstafa-awad](https://github.com/Mstafa-awad) (`LODTailor` / `Bake Forger` / `FastMergeByDistance` / `UltraTex-ComfyUI-nodes` / `ComfyUI-Memory-Cleaner`)
- UltraTex model: [Yibo-Zhang/UltraTex](https://github.com/Yibo-Zhang/UltraTex)
- GGUF loader: [city96/ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF)
