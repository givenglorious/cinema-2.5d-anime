# Blender 5.3 EEVEE Playbook for 2.5D Cinema Anime

Battle-tested rules discovered while rendering 4,512+ Full HD (`1080×1920`) frames across 9 distinct 3D anime environments.

## 1. Eliminate `O(N²)` Scene-Build Stalls (1,600× Faster)
Calling `bpy.ops.mesh.primitive_*_add()` 1,500 times (sakura petals, blossoms, books, railings, fireworks) forces a full depsgraph rebuild on every call (`> 130s` per scene).
- Always cache unit primitive template meshes in `_MESH_CACHE` (cleared inside `clear_scene()`).
- Append one `None` material slot to each template mesh, instantiate via `obj = bpy.data.objects.new(name, mesh)`, link via `bpy.context.collection.objects.link(obj)`, and assign per-object materials with:
  ```python
  obj.material_slots[0].link = "OBJECT"
  obj.material_slots[0].material = mat
  ```
- Only copy the mesh (`mesh.copy()`) when attaching a Bevel modifier.

## 2. Fast-Animation EEVEE Settings (Zero Visual Loss, Prevents I/O Stalls)
```python
scene.render.engine = "BLENDER_EEVEE"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - High Contrast"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.compression = 1       # Prevents OneDrive / zlib-15 write stalls!

eevee = scene.eevee
eevee.taa_render_samples = 6                      # 6-8 for 1080p animation, 16-28 for hero stills
eevee.use_raytracing = True
eevee.raytracing_options.resolution_scale = "4"
eevee.use_shadows = True
eevee.shadow_pool_size = "1024"                   # Prevents 'Shadow buffer full (2048)' stalls!
eevee.shadow_ray_count = 1
eevee.shadow_step_count = 4
eevee.use_volumetric_shadows = False
eevee.volumetric_tile_size = "8"
```
Also set every `ShaderNodeAmbientOcclusion.samples = 4` across all materials before starting an animation loop.

## 3. World-Meter PBR Texture Mapping
Never map tiling floor/wall textures with `TexCoord -> Object` on scaled boxes (causes severe stretching on 44m courtyards vs 1m tables).
- Always use `ShaderNodeNewGeometry -> Position` → `ShaderNodeMapping (Scale = tile_scale)` → `ShaderNodeTexImage (projection='BOX', projection_blend=0.18)`.
- Use `UV` only for exact hero cards (diary cover, vending machine front, café chalkboard).

## 4. 2D Character Shader Rules (Zero Dither Holes, Zero Lightbulb Faces)
1. **Binary Alpha Clip (CRITICAL):** EEVEE `DITHERED` alpha lets bright background neon signs/fireworks speckle through dark hair pixels with `alpha = 253/255`. Always route `Image.Alpha` → `ShaderNodeMath(GREATER_THAN, 0.45)` → `BSDF.Alpha`.
2. **2.5D Rounded Normal Rim:** Plug baked `*_normal.png` (`Non-Color`) into `ShaderNodeNormalMap` → `BSDF.Normal` AND split `RGB` (`SeparateColor`) to compute tight directional warm sunset rim + opposite cool sky fill strictly along the outer silhouette (`MapRange(nz: 0.72 -> 0.18)`).
3. **Never Wash Out White Chibi Faces:**
   - Set `CompositorNodeGlare` `Threshold = 1.65` (only true emissive lights/fireworks bloom, never white faces).
   - Keep `ambient_boost` in `0.12–0.20` and `CharKey` AREA light gentle (`13–32 W`), targeting final graded `face_luma = 175–225`.
   - Never place a cross-axis `ShadowCaster` plane intersecting a visible 2D character face (creates a harsh vertical split down the nose).

## 5. Chiaroscuro Depth & Zero Whitespace
- Keep world `Background.Strength` low (`0.32–0.65`) so directed `SUN` / `SPOT` beams carve dramatic light-vs-shadow pools instead of flat bright lighting.
- Always enclose all 4 depth layers:
  1. **Layer 1 (FG Bokeh):** Doorway pillars, overhanging sakura branches, brass Edison lamps, foreground desk/table props.
  2. **Layer 2 (Characters & Props):** Grounded contact shadows (`z = foot_z + 0.004`), reflective floor tiles/wet planks.
  3. **Layer 3 (Midground Architecture):** Multi-pane windowed buildings, fences, benches, bicycles, vending machines, utility poles + sagging catenary power lines.
  4. **Layer 4 (Background & Sky):** Distant town silhouettes, layered hills/mountains, and sculpted 3D cumulus clouds (warm lit tops + cool violet undersides).

## 6. LUT-Accelerated Filmic Color Grading (`cinema_grade.py`)
For `1080×1920` sequences (`4,000+` frames), avoid per-pixel float `np.power()` and full-res large-sigma blurs:
- Precompute the S-curve + black-crush tone curve in a cached 256-entry `float32` LUT (`rgb = lut[bgr_c[:, :, ::-1]]`).
- Compute anamorphic highlight streak & glow on a `4×` downscaled image (`W//4 × H//4`) with **threshold `0.88`** (strictly HDR highlights, zero halo on white chibi faces!).
- Cache the vignette grid via `@lru_cache`.
- Return `np.ascontiguousarray(...)` (reversed `[::-1]` slices are non-contiguous and break OpenCV drawing calls like `cv.rectangle`/`cv.putText`).
- **Color-space rule:** `caption_sleek()` and `overlay_quote_and_fade()` operate natively on **BGR** frames; never swap to RGB before calling them (otherwise gold `#ffe382` highlights invert to cyan!).
