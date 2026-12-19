# Chibi / Stylized Figurine 2-Step Pipeline (Showcase & Prompt Guide)

[简体中文](chibi_guide.md) | **English** | [Back to Main README](../README_EN.md)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CHENANGBIN/comfyui-image-to-3d-character/blob/main/ImageTo3D_Chibi_Colab_L4.ipynb)
[![FLUX model license](https://img.shields.io/badge/FLUX%20model-Non--Commercial-orange.svg)](../README_EN.md#6-license--credits)

> [!CAUTION]
> UltraTex uses FLUX.2 Klein base 9B under the [FLUX Non-Commercial License v2.1](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B/blob/main/LICENSE.md). Sections 1(c) and 2(a)–(b) restrict use of the model and its derivatives. Commercial production and end-user generation services require separate authorization. Section 2(d) permits commercial use of outputs subject to the other restrictions. Check Section 2(e) for content review and disclosure obligations, plus the licenses and rights covering other models and inputs.

This streamlined 2-step ComfyUI workflow targets **Pixar-style chibi figurines, stylized mascots, and casual game characters**. It reuses the exact same 7 custom nodes as the main pipeline while **dropping Pixal3D / MoGe (~6.25 GB saved, or ~11.86 GB if you also skip the Q4 backup) and skipping the noisy Hi3D 1536 pass**, producing cleaner rounded forms faster.

---

## 1. Showcase

The example GLB is a static mesh. Rigging, skinning, facial shapes and animation are separate steps.

![Chibi Dinosaur Showcase](images/chibi_hero.jpg)

| 360° Turntable Preview | Asset Stats (`new_dino.glb`) |
| :---: | :--- |
| ![Chibi Dinosaur Turntable](images/chibi_turntable.gif) | • **Reference**: [examples/dino_front_cutout.png](../examples/dino_front_cutout.png) (`2048×2048` transparent PNG)<br>• **Triangles**: **14,978 tris** (target `15000`)<br>• **Vertices**: **12,905 verts**<br>• **File Size**: **11.02 MB** (1 mesh / 1 material)<br>• **Textures**: Embedded 2K **Base Color / Metallic-Roughness / Normal** |

### Embedded 2K PBR Maps
![Chibi PBR Maps](images/chibi_pbr_maps.jpg)

---

## 2. Comparison vs. the 3-Step Realistic Pipeline

| Aspect | Realistic 3-Step Pipeline (Main) | Chibi / Figurine 2-Step Pipeline (This Guide) |
| :--- | :--- | :--- |
| **Workflows** | `workflows/zh/` or `en/`: `Step01_CM` / `Step01_CM_Pixal3D` → `Step02_HD` → `Step03_Tex` | `workflows/chibi/zh/` or `en/`: `Step01_HD_PixarQ` → `Step02_Tex_PixarQ` |
| **Colab Notebook** | [ImageTo3D_Character_Colab_L4.ipynb](../ImageTo3D_Character_Colab_L4.ipynb) | [ImageTo3D_Chibi_Colab_L4.ipynb](../ImageTo3D_Chibi_Colab_L4.ipynb) |
| **Models Downloaded** | 16 public weights | **13 by default on Colab** (14 if optional `Q4_0` backup enabled; omits Pixal3D / MoGe) |
| **Max Sculpt Resolution** | Hi3D `512 → 1024 → 1536` | Hi3D **`512 → 1024` (25 steps / `pad=1.2`, skips `1536`)** |
| **Default Target Tris** | `20000` (split: `~15K head + 25K body`) | **`15000` (`symmetry=False`)** |
| **Best For** | Realistic/semi-realistic characters & detailed armor | **2.8–3.0 head-tall chibi characters, collectible figurines, cute creatures** |

### Parameter Cheat Sheet

| Stage & File | Key Settings | Output Path | Purpose |
| :--- | :--- | :--- | :--- |
| **`Step01_HD_PixarQ.json`** | TRELLIS.2 (`20 / 30 / 20` steps) → `#100 MemoryCleaner` → Double `RemeshMesh (1024, solid, fill=10)` → `#107` crop **`pad=1.2` white BG** → Hi3D **`512 → 1024` (25 steps)** | `output/step01_hd/pixar_hd_1024_*.glb` | Single-upload sculpt pipeline; skips 1536 to prevent unwanted micro-noise on smooth stylized surfaces |
| **`Step02_Tex_PixarQ.json`** | `#335 LODTailor`: **`15000` tris, `symmetry=False`**; `#341 Bake Forger`: Normal only, `4` samples; `#358 Albedo`: `10` views, `20` steps, `45° +12`; `#364 MR`: `6` views, `16` steps; `#377 Baker`: `2048` + `surface_fill` + `sharp_anchor_v2` | `output/step02_tex/pixar_final_*.glb` | Clean 15K-tri low-poly mesh with crisp matte-satin 2K PBR textures ready for Blender / Unity / Unreal / Godot |

> [!TIP]
> **Windows Local Setup**: Run `.\scripts\setup_windows.ps1 -Profile chibi` to download 14 weights including the Q4 backup, skipping Pixal3D and MoGe. Set node `324` in `Step02_Tex_PixarQ.json` to your local `blender.exe`. *Untested end-to-end on a high-VRAM local Windows GPU.*

---

## 3. Reference Image Guidelines

In single-image 3D generation, **the reference image drives most of the final quality**. Follow these 7 rules:

| Aspect | Guideline | Why It Matters |
| :--- | :--- | :--- |
| **Proportions** | **2.8–3.0 heads tall** (Pixar / blind-box figurine style) | Big heads and expressive eyes remain crisp and readable even at small viewport sizes |
| **Resolution** | **1:1 square**, **`2048×2048`** preferred (`1024×1024` min) | Keeps UltraTex 2K skin, scale, and fabric projections sharp |
| **View & Symmetry** | **Strict straight-on front orthographic view** (no 3/4 turn, no wide-angle distortion) | Node `#375` aligns with `alignment='front'`; angled views misalign front textures |
| **Pose (A-Pose)** | **Symmetrical A-Pose**: arms angled **35°–40°** outward; digits separated; legs slightly apart, feet flat forward | Prevents torso/arm fusion and extra fingers; makes auto-rigging much easier |
| **Framing** | Centered with **~10% uniform margin** on all sides (no clipped tips/feet) | Matches TRELLIS.2 (`pad=1.05`) and Hi3D (`pad=1.2`) crop settings |
| **Background** | **Preferred**: clean **transparent PNG** (Auto Cutout `#57/#507` = **`false`**)<br>**Generation**: flat **dark charcoal `#2B2B2B`**, zero floor shadow | Avoids white-on-white clipping and floor shadows turning into mesh blobs |
| **Surface & Props** | **Rounded chunky forms + minimal folds + soft diffuse light**; avoid one-sided bags, watches, or held props | Tiny wrinkles turn noisy at low poly; asymmetric props break rigging — attach props in-engine instead |

---

## 4. Ready-to-Use 2D Prompt Templates

### Template A: Stylized Chibi Humanoid Figurine
```text
Pixar / Disney stylized 3D collectible chibi figurine character render, cute 2.8 to 3 heads tall proportion, clean warm smooth skin with soft rosy blush on cheeks, big clear expressive dark brown eyes with crisp white catchlights, clean sculpted layered hair clumps (no stray thin hair strands), gentle friendly closed-mouth smile, no glasses, no watch or wrist accessories. Wearing [a simple matte crew-neck t-shirt with clean minimal folds, classic casual straight pants, and clean minimalist low-top sneakers]. Strict straight-on front orthographic view, perfectly symmetrical A-pose with arms extended 35-40 degrees away from torso, open relaxed hands with all five fingers clearly separated, legs slightly apart, feet planted flat pointing forward. Full body centered in a 1:1 square frame with 10% margin on all sides. Soft even neutral 3D studio diffuse lighting, no harsh shadows, no cast ground shadow, no depth of field, solid flat uniform dark charcoal gray background (#2B2B2B), clean stylized matte-satin PBR materials.
```

### Template B: Cute Chibi Creature / Mascot (Dino Example Style)
```text
Pixar stylized 3D cute collectible chibi [baby green dinosaur / creature description] character render, 2.8 to 3 heads tall adorable rounded proportions, [soft matte pastel green skin with subtle fine pebble scales, cream-yellow segmented belly, soft blush cheeks, rounded orange dorsal spikes, cute beige claws], big expressive glossy dark brown eyes with crisp white catchlights and warm gentle smile. Strict straight-on front orthographic view, head, chest, belly and feet facing directly forward (zero 3/4 turn), symmetrical A-pose with arms extended 35-40 degrees away from torso, digits clearly separated, straight symmetrical legs slightly apart, feet flat pointing forward, [short cute tail peeking gently out behind the lower right leg]. Full body centered in a 1:1 square frame with 10% margin on all sides. Soft even neutral studio diffuse lighting, zero cast floor shadow, no props, solid uniform dark charcoal gray background (#2B2B2B).
```

### Template C: Negative Prompt
```text
white background, light gray background, gradient background, floor shadow, drop shadow, contact shadow, floor reflection, dramatic lighting, harsh shadows, rim glow, neon light, depth of field, bokeh, wide angle lens distortion, three-quarter view, side view, dynamic pose, arms touching torso, clenched fist, overlapping fingers, extra fingers, wristwatch, accessories, props, weapon, cape, realistic skin pores, noisy micro wrinkles, grunge, dirty stains, 2D flat illustration, lineart, blurry, text, watermark
```

---

## 5. Pre-Flight Checklist

- [ ] Background and contact shadow removed cleanly, saved as **`2048×2048` RGBA PNG** (~10% margin).
- [ ] Head, torso, and feet face straight forward (no 3/4 turn).
- [ ] Clear gaps under arms, between fingers/claws, and between legs.
- [ ] Cutout switch matches input: transparent PNG → **`false`**; opaque dark-BG image → **`true`**.
- [ ] Identical reference image uploaded to both `Step01_HD_PixarQ.json` and `Step02_Tex_PixarQ.json`.

---

## 6. Built-In UltraTex Prompts (`Step02_Tex_PixarQ.json`)

Both `UTXTextEncode` nodes are pre-filled with generic chibi templates. `guidance=4.0` (CFG) activates only when positive and negative prompts differ, keeping unseen back/side materials consistent:

- **`#357` Positive**:
  ```text
  clean Pixar stylized 3D figurine character, smooth soft matte surface, clean colors, subtle soft shading, even diffuse studio lighting, crisp details, consistent material from all angles
  ```
- **`#376` Negative**:
  ```text
  realistic skin pores, noisy micro wrinkles, dirty stains, grunge, metallic glare, oily plastic shine, harsh shadows, dark artifacts, blurry seams
  ```
- **Back-side hint rule**: Avoid repeating visible front colors; only append 3–6 words for hidden back features (e.g., `, matching dorsal spikes down the back` or `, matching hoodie hood on back`).

---

## 7. Real-Time Engine Import Tips (Optional)

- Keep native smooth normals and the tangent-space normal map.
- If a matte figurine looks too glossy, clamp `metallic` low (e.g., `<= 0.15`) or nudge roughness slightly upward.
- Pair with soft ambient lighting, subtle rim light, and conservative exposure to preserve soft matte-satin shading.
- Clean up any slight "gluey" eye seam inside Blender using quick normal/texture touch-ups.
