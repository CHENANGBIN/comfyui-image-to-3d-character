# 3D 建模参考图 AI 生图提示词规范与模板

**简体中文** | [English](prompt_guide_en.md)

本规范专为 **`Step01 (TRELLIS.2 / Pixal3D) → Step02 (Hi3D 1536) → Step03 (LODTailor + Bake Forger + UltraTex PBR)`** 3D 角色生成管线编写。

在单图生成 3D 流程中，**参考图直接决定了约 70% 的最终成品质量**：
- **几何精度**取决于参考图的轮廓清晰度、无遮挡姿态与 3D 实体感；
- **PBR 材质质感**（金属光泽、粗糙度区分、皮肤细节）主要由 UltraTex 从参考图的**分辨率、锐度与材质对比度**反推得出。

---

## 一、通用硬性规范（所有角色 / 道具必遵守）

| 维度 | 规范要求 | 原因说明 |
| :--- | :--- | :--- |
| **画幅与分辨率** | **1:1 正方形**，推荐 **`2048×2048`**（最低不低于 `1024×1024`） | 分辨率越高，UltraTex 反推的金属/粗糙度贴图越锐利，不易发灰偏哑光 |
| **镜头与视角** | **严格正面平视**、长焦/类正交视角（无广角透视畸变） | 减少五官变形与肢体近大远小，保证左右对称 |
| **构图留白** | 主体完整居中，四周留白约 **8%–12%**，不裁切任何肢体/发梢 | 防止裁剪后边缘缺失，最大化模型在 1024 空间内的有效像素占比 |
| **背景规范** | **首选**：抠成干净**透明底 PNG**（工作流自动抠图开关保持 `false`）<br>**次选（不透明图）**：使用**深炭灰 `#2B2B2B` 或高对比纯色背景**（开关设 `true`） | **严禁浅灰/纯白背景直接送自动抠图**，BiRefNet 易将浅底人头下方误判为白色衣物/肩膀；严禁地面投影、倒影、烟雾与光效 |
| **光照规范** | **均匀漫射棚拍光**（Neutral even studio lighting） | 严禁强烈单侧阴影、彩色霓虹光、逆光、景深虚化，避免把死阴影烤进漫反射贴图 |
| **渲染风格** | 清晰锐利的 **3D 游戏资产渲染质感**（PBR 材质区分明确） | 避免柔焦磨皮、朦胧油画或 2D 扁平线稿，否则 3D 表面缺乏体块与光泽层次 |

---

## 二、角色拆分避坑规范（推荐头身分离制作）

对于需要高精五官的游戏角色，推荐采用业界通用的 **「独立头模 + 独立身体」** 分开生成、在 Blender 中嵌套组合的方案，并遵守以下结构要点：

### 1. 独立头模（Head Only）
- **发不过领**：短发、束发或盘发收在耳下/脖颈以上，避免长发垂落导致后期与盔甲穿模、绑骨粘连。
- **实体雕刻感**：强调 3D 实体发束（sculpted hair clumps）与扎实五官体块，避免过细的半透明散乱发丝（易导致 Hi3D 出现破洞或毛刺）。
- **干净圆柱脖颈**：脖颈自然向下延伸并水平切齐，**不带任何衣领、T 恤或肩膀**，便于无缝插入身体领口。

### 2. 独立身体 / 盔甲（Body / Armor Only）
- **标准 A-Pose**：双臂自然斜下张开 **30°–45°**，双腿略微分开；严禁叉腰、抱胸、贴身垂臂。
- **手部防六指 / 粘连铁律**：**必须明确要求掌心朝向镜头（`palms facing forward`）、五指清晰张开互不重叠（`all five fingers clearly spread apart and individually visible`）**。侧掌或握拳会产生严重深度自遮挡，极易导致单图 3D 模型长出 6 根手指或手指粘连。
- **无头中空立领**：颈部位置明确留出干净的中空立领（`hollow open standing collar, no head, no neck`），用于自然隐藏头身嵌套接缝。
- **软关节 + 硬甲片**：腋下、肘窝、腹股沟、膝盖等活动关节处采用深色软质内衬/皮革/链甲，胸甲与护胫采用硬质金属板甲，可大幅降低后续自动绑骨时的硬甲拉伸变形。

---

## 三、即拷即用提示词模板

> 使用方式：将 `[方括号]` 内的角色设定替换为你的实际需求，直接输入至主流文生图模型（如 Nano Banana / Flux / Midjourney / 即梦等）。

### 模板 A：独立 3D 角色头模（Head Only）

**英文提示词（推荐，模型遵循度最高）：**
```text
3D game character asset render of a standalone floating human head and neck only, [young male/female knight, realistic European/Asian facial features, short sculpted brown hair neatly above the neck, calm neutral expression, looking straight ahead]. Strict front-facing orthographic view, perfectly symmetrical, centered in a 1:1 square frame with 10% margin. Clean cylindrical neck ending smoothly at the base, NO shoulders, NO torso, NO collar, NO clothing. Solid 3D ZBrush/Unreal Engine 5 Metahuman sculpt feel, crisp facial anatomy, solid sculpted hair clumps without stray transparent strands, realistic skin pores and sharp eye details. Neutral even studio lighting, no harsh shadows, no depth of field, solid dark charcoal gray studio background (#2B2B2B), ultra sharp 2K PBR texture look.
```

**中文提示词参考：**
```text
3D 游戏角色资产渲染，仅包含独立的头部与脖颈，[年轻男性/女性骑士，写实五官，短发发丝呈扎实的 3D 实体块面且位于脖颈以上，平静自然表情，目视正前方]。严格正面平视正交视角，左右对称，1:1 正方形居中构图，四周留白 10%。脖颈呈干净的圆柱状自然切齐，无肩膀、无身体、无衣领、无任何衣物。Unreal Engine 5 / ZBrush 高精 3D 雕塑实体质感，皮肤毛孔与眼部细节清晰锐利，无半透明碎发。均匀柔和棚拍光，无强烈阴影，无景深虚化，纯深炭灰色背景（#2B2B2B），2K 高清锐利写实 PBR 材质。
```

---

### 模板 B：独立 3D 角色身体 / 盔甲（Body Only，防六指 + 中空领口）

**英文提示词（推荐）：**
```text
3D game character asset render of a headless medieval armor body only, [polished brushed steel plate armor with subtle engraved silver trim, dark leather straps, chainmail and padded fabric at shoulders, elbows, waist and knees for flexible joints, crimson fabric inner collar]. Hollow open standing collar at the top of the neck, completely NO head and NO human neck. Strict front-facing orthographic view, standard symmetrical A-pose with arms raised 35 degrees away from torso, palms facing directly forward toward the camera, all five fingers on each hand clearly spread apart and individually visible without overlapping. Legs slightly apart, feet flat on the ground, full body centered in a 1:1 square frame with 10% margin. Unreal Engine 5 AAA game asset quality, crisp metallic specular highlights, distinct material contrast between brushed steel, matte leather and fabric. Neutral even studio lighting, no ground shadow, no reflections, no fog or effects, solid dark charcoal gray background (#2B2B2B).
```

**中文提示词参考：**
```text
3D 游戏角色资产渲染，无头中世纪盔甲身体模型，[拉丝精钢板甲搭配精致浮雕纹饰、深色皮革束带，肩部/肘部/腰部/膝盖关节处为链甲与软质布料内衬，深红色布质立领]。领口上方为干净的中空立领结构，完全无头部、无脖颈。严格正面平视正交视角，标准对称 A-Pose，双臂向两侧自然张开约 35 度，双手掌心完全朝向正前方镜头，每只手的五根手指清晰自然张开且互不重叠遮挡。双腿略微分开平站，全身完整居中于 1:1 正方形画幅并留白 10%。UE5 次世代游戏资产精度，金属拉丝高光、哑光皮革与织物材质反差鲜明。均匀柔和棚拍光，无地面阴影与倒影，无特效烟雾，纯深炭灰色背景（#2B2B2B）。
```

---

### 模板 C：单人完整角色（Full Body，不拆分头身）

```text
3D game character asset render of a full-body [character description, e.g., fantasy paladin / sci-fi trooper, short hair above shoulders, detailed PBR outfit and armor]. Strict front-facing orthographic view, symmetrical A-pose with arms 35 degrees away from body, palms facing forward toward the camera, all five fingers clearly spread apart and individually visible without overlapping, legs slightly apart, full body from head to boots centered in a 1:1 square frame with 10% margin. Unreal Engine 5 AAA game asset quality, sharp crisp textures, clear PBR distinction between metal, leather, cloth and skin. Neutral even studio lighting, no cast shadows on floor, no props or weapons, solid dark charcoal gray background (#2B2B2B).
```

---

### 通用负面提示词（Negative Prompt）

```text
white background, light gray background, gradient background, drop shadow, floor reflection, dramatic lighting, harsh shadows, rim light, neon light, bokeh, depth of field, motion blur, wide angle distortion, side view, three-quarter view, dynamic pose, crossed arms, clenched fist, overlapping fingers, extra fingers, weapon, cape, floating particles, smoke, text, watermark, 2D illustration, flat shading, blurry, low resolution
```

---

## 四、送入 Step01 前的 30 秒自检清单

在把生成好的图片上传到 ComfyUI 前，逐项核对以下 6 点，可避免 90% 的建模翻车：

- [ ] **构图完整**：主体居中，头顶、脚底、指尖均未贴边或被裁切。
- [ ] **手部清点**（身体图）：放大检查左右手，确认**掌心朝前、正好 5 根手指、指缝清晰无粘连**。
- [ ] **领口干净**（头身分离）：头模下缘无残留衣领/肩膀；身体领口中空无残留半截脖子。
- [ ] **无死阴影与杂物**：脸上/盔甲上无大块黑影，脚下无地面投影，背景无噪点或水印。
- [ ] **材质足够锐利**：放大 100% 查看五官和盔甲纹理清晰无糊边（优先使用 `2048×2048` 原图）。
- [ ] **背景与开关匹配**：
  - 已抠成**透明底 PNG** → 工作流「开关：自动抠图」保持 **`false`**（最推荐）；
  - 未抠图的**深色纯底 JPG/PNG** → 工作流「开关：自动抠图」切为 **`true`**。
