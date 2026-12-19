# AI Reference Image Prompt Guide & Templates for 3D Modeling

[简体中文](prompt_guide.md) | **English**

Designed for the **`Step01 (TRELLIS.2 / Pixal3D) → Step02 (Hi3D 1536) → Step03 (LODTailor + Bake Forger + UltraTex PBR)`** character pipeline.

In single-image 3D generation, **the reference image drives roughly 70% of final quality**:
- **Geometry accuracy** depends on silhouette clarity, occlusion-free pose, and solid 3D form.
- **PBR material realism** (metallic sheen, roughness separation, skin detail) is inferred primarily by UltraTex from reference image **resolution, sharpness, and material contrast**.

---

## 1. Universal Requirements

| Aspect | Requirement | Why |
| :--- | :--- | :--- |
| **Aspect & Resolution** | **1:1 square**, **`2048×2048` recommended** (min `1024×1024`) | Sharper inputs produce crisper metallic/roughness PBR maps |
| **Camera** | **Strict front-facing orthographic**, eye level, no wide-angle distortion | Minimizes facial/limb distortion and preserves symmetry |
| **Framing** | Centered with **8–12% margin** on all sides, nothing cropped | Maximizes effective voxel density without clipped edges |
| **Background** | **Best**: Clean **transparent PNG** (`Auto Cutout = false`)<br>**Fallback (opaque)**: **Dark charcoal `#2B2B2B`** (`Auto Cutout = true`) | **Never feed light-gray/white backgrounds to BiRefNet** (it may hallucinate white shirts/shoulders below floating heads) |
| **Lighting** | **Neutral even studio lighting** | Avoids baking harsh shadows, neon tints, or rim blowouts into albedo |
| **Style** | Sharp **3D game asset render** with clear PBR material separation | Avoids blurry airbrushing or flat 2D line art |

---

## 2. Modular Head / Body Split Best Practices

For hero characters requiring crisp facial fidelity, generate **Head Only** and **Body Only** separately and assemble in Blender:

### Head Only
- **Hair above the collar**: Short, tied, or braided hair kept clear of shoulder armor to avoid clipping and rigging bleeding.
- **Solid sculpted hair clumps**: Prefer solid 3D masses over thin wispy transparent strands.
- **Clean cylindrical neck**: Straight clean neck cut with **no shirt, no collar, and no shoulders**.

### Body / Armor Only
- **Standard A-Pose**: Arms raised **30°–45°** away from torso, legs slightly apart.
- **Anti-six-finger rule**: Always specify **`palms facing forward toward the camera, all five fingers clearly spread apart and individually visible without overlapping`**. Side-facing palms cause depth self-occlusion that often yields 6 fingers or fused digits.
- **Hollow standing collar**: Request `hollow open standing collar, no head, no human neck` to conceal the tuck-in seam naturally.
- **Soft joints + hard plates**: Dark fabric/leather/chainmail around armpits, elbows, groin, and knees reduces hard-armor stretching during auto-rigging.

---

## 3. Ready-to-Use Prompt Templates

### Template A: Standalone Head Only
```text
3D game character asset render of a standalone floating human head and neck only, [young male/female knight, realistic facial features, short sculpted hair neatly above the neck, calm neutral expression, looking straight ahead]. Strict front-facing orthographic view, perfectly symmetrical, centered in a 1:1 square frame with 10% margin. Clean cylindrical neck ending smoothly at the base, NO shoulders, NO torso, NO collar, NO clothing. Solid 3D ZBrush/Unreal Engine 5 MetaHuman sculpt feel, crisp facial anatomy, solid sculpted hair clumps without stray transparent strands, realistic skin pores and sharp eye details. Neutral even studio lighting, no harsh shadows, no depth of field, solid dark charcoal gray studio background (#2B2B2B), ultra sharp 2K PBR texture look.
```

### Template B: Headless Armor Body Only (Anti-Six-Finger + Hollow Collar)
```text
3D game character asset render of a headless medieval armor body only, [polished brushed steel plate armor with subtle engraved silver trim, dark leather straps, chainmail and padded fabric at shoulders, elbows, waist and knees for flexible joints, dark navy fabric inner collar]. Hollow open standing collar at the top of the neck, completely NO head and NO human neck. Strict front-facing orthographic view, standard symmetrical A-pose with arms raised 35 degrees away from torso, palms facing directly forward toward the camera, all five fingers on each hand clearly spread apart and individually visible without overlapping. Legs slightly apart, feet flat on the ground, full body centered in a 1:1 square frame with 10% margin. Unreal Engine 5 AAA game asset quality, crisp metallic specular highlights, distinct material contrast between brushed steel, matte leather and fabric. Neutral even studio lighting, no ground shadow, no reflections, no fog or effects, solid dark charcoal gray background (#2B2B2B).
```

### Template C: Full Body (Single Pass)
```text
3D game character asset render of a full-body [character description, short hair above shoulders, detailed PBR outfit and armor]. Strict front-facing orthographic view, symmetrical A-pose with arms 35 degrees away from body, palms facing forward toward the camera, all five fingers clearly spread apart and individually visible without overlapping, legs slightly apart, full body from head to boots centered in a 1:1 square frame with 10% margin. Unreal Engine 5 AAA game asset quality, sharp crisp textures, clear PBR distinction between metal, leather, cloth and skin. Neutral even studio lighting, no cast shadows on floor, no props or weapons, solid dark charcoal gray background (#2B2B2B).
```

### Negative Prompt
```text
white background, light gray background, gradient background, drop shadow, floor reflection, dramatic lighting, harsh shadows, rim light, neon light, bokeh, depth of field, motion blur, wide angle distortion, side view, three-quarter view, dynamic pose, crossed arms, clenched fist, overlapping fingers, extra fingers, weapon, cape, floating particles, smoke, text, watermark, 2D illustration, flat shading, blurry, low resolution
```

---

## 4. 30-Second Pre-Flight Checklist

- [ ] Subject centered with clean margin; head, feet, and fingertips uncropped.
- [ ] **Hands checked** (body): palms forward, exactly **5 fingers**, clear gaps between digits.
- [ ] **Collar clean** (split): no leftover collar/shoulders on head; hollow collar with no neck stump on body.
- [ ] Even lighting with no harsh cast shadows, watermarks, or floor reflections.
- [ ] Crisp details at 100% zoom (`2048×2048` preferred).
- [ ] Background matches switch: **transparent PNG → `Auto Cutout = false`**; **dark opaque BG → `true`**.
