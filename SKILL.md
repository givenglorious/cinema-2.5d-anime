---
name: cinema-25d-anime
description: >-
  End-to-end production workflow for creating vertical 9:16 1080x1920 Full HD 2.5D animated
  anime films and Shorts (60s–3:00) combining real 3D Blender 5.3 EEVEE PBR worlds with
  articulated 2D HD walking character puppets, animation-engine camera splines, LUT filmic
  chiaroscuro color grading, smooth cosine cross-dissolves, sleek word-timed captions, and
  beat-aligned multi-act soundtrack mastering. Use when the user asks to create a 2.5D anime
  video, animated story, TikTok/Reels/Shorts anime edit with 2D characters in real 3D
  environments, or replicate the Mayo Official / I Want to Eat Your Pancreas production pipeline.
---

# Cinema 2.5D Anime Production Pipeline

Produce luxury **9:16 vertical 1080×1920 Full HD 2.5D animated films** (Shorts `~60s` or full `03:00` stories) by combining **real 3D Blender 5.3 EEVEE PBR worlds** with **articulated 2D HD official character puppets** driven by `animation-engine` camera splines.

Talk to the user in short, plain sentences. Visually inspect every contact sheet and listen to audio masters before finalizing.

## Architecture & Companion References
Read detailed specs on demand when executing each phase:
- **Blender 5.3 EEVEE rules, lighting, instancing & anti-washout:** [blender-eevee-playbook.md](./references/blender-eevee-playbook.md)
- **Articulated 2.5D walking puppet rig, blinking & billboarding:** [puppet-rigging-spec.md](./references/puppet-rigging-spec.md)
- **Full-song music architecture, vocal EQ pocket & `-14 LUFS` mastering:** [audio-music-mastering.md](./references/audio-music-mastering.md)
- **Quantitative frame & PNG integrity checker:** [check_25d_quality.py](./scripts/check_25d_quality.py)
- **Reference production codebase (working implementation):** `c:\Users\given\OneDrive\Documents\Mayo Official\stories\pancreas\` (`official_rig.py`, `puppet_rig.py`, `puppet_blender.py`, `pbr_textures.py`, `blender_3d_cinema.py`, `cinema_grade.py`, `film3m_plan.py`, `blender_anim_3m.py`).

## Prerequisites & Environment Rules
- **Blender 5.3 CLI:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --factory-startup --background`
- **Engine Python (`animation-engine`):** `C:\Users\given\animation-engine\.venv\Scripts\python.exe` (working directory `C:\Users\given\animation-engine` for `PY -m engine ...`).
- **FFmpeg:** Always resolve via `imageio_ffmpeg.get_ffmpeg_exe()` or `engine.audio.ffmpeg()` (never assume global `ffmpeg` in `PATH`).
- **Shell hygiene (Windows PowerShell 5.1):** Use `;` (never `&&`) and write `.py` scripts instead of inline `-c` with nested quotes. Never print or commit `.env` API keys. Run only **one heavy Blender process at a time**.

---

## Step-by-Step Workflow

### Step 1 · Lock Scope, Storyboard, Voice & Soundtrack
1. Confirm **target duration** (e.g., `60s` Short vs `03:00` full film with breathing pacing) and **frame rate** (`24 fps` for cinematic 3-minute anime films; `30 fps` for fast 60s Shorts).
2. Lock `voice.mp3` + `words.json` (`[{"w":"Word","s":0.12,"e":0.52}]`) FIRST. Never stretch or distort voice timing to fit visuals.
   - If ElevenLabs API rejects library voices/STT (`HTTP 401/402`), have the user download `voice.mp3` directly and generate `words.json` locally from 16 kHz RMS clause boundaries + syllable weighting.
   - For a `03:00` film built from shorter narration clauses, space each original uncut clause into its `15–30s` storyboard scene and export shifted `words_3m.json`.
3. **Actually listen to the soundtrack** with `read_file(AudioOptions)` across intro, verse, viral chorus/reff, emotional drop, and outro. Record exact musical timestamps (`0.1s` accuracy) before designing shots. See [audio-music-mastering.md](./references/audio-music-mastering.md).

### Step 2 · Build Articulated 2.5D HD Character Puppets
1. **Never generate inconsistent AI faces** when the user provides a character reference sheet. Extract verbatim at 4x HD (`fastNlMeansDenoisingColored` → `LANCZOS4` → `bilateralFilter` → ink pull → dark-ink fringe trim).
2. Lock uniform proportions (`head_h * 2.18`, `< 1%` spread across all expressions) and consistent outfits.
3. Build **multi-part articulated 2.5D puppets** (never rigid static cutouts!) using [puppet-rigging-spec.md](./references/puppet-rigging-spec.md):
   - Separate hip-pivoted `leg_L` & `leg_R` behind skirt/pelvis (3/4 non-crossing stride + vertical knee lift).
   - Separate shoulder-pivoted `arm_L` & `arm_R` tucked behind collar/hair (opposite-phase walk swing, plus outward/front shift when waving or pointing).
   - Closed-eyelid `*_blink.png` variants for open-eyed poses (crisp `0.16s` blink every `3–4s`).
   - Baked hemisphere 2.5D tangent-space `*_normal.png` maps for every layer so 3D sunlight & rim lighting wrap organically.
4. **Gate:** Render a 6-pose walking/waving/blinking preview sheet (`puppet_walk_sheet.png`) and visually inspect with `read_file` to verify zero shoulder/hip gaps, zero ghost arm slivers, and clean blinks.

### Step 3 · Build 1024×1024 Photo-PBR Textures & Real 3D Blender Worlds
1. Generate tileable `1024×1024` Albedo + Bump + Roughness (+ Emissive) maps (floor tiles, paving bricks, stucco, walnut wood, wet deck, bark, hero props like diaries/signs/facades).
2. Build dense **4-layer frame-in-frame 3D environments** (foreground bokeh framing, midground action, background architecture/power lines/skyline, sculpted clouds/mountains — **zero empty whitespace**).
3. Follow every rule in [blender-eevee-playbook.md](./references/blender-eevee-playbook.md):
   - Mandatory `_MESH_CACHE` instancing (`bpy.data.objects.new` + `slot.link = 'OBJECT'`) — eliminates Blender's `O(N²)` build stall (`134s → 0.08s`).
   - World-meter texture mapping (`ShaderNodeNewGeometry -> Position`), binary alpha clip (`GREATER_THAN 0.45`), Glare `Threshold = 1.65`, fast PNG write (`compression = 1`), and `shadow_pool_size = "1024"`.
   - Live environmental animation per world (drifting sakura petals, floating dust motes, billowing curtains, expanding 3D fireworks with pulsing reflections, falling slanted rain streaks).

### Step 4 · Plan & Verify Multi-Angle Camera Splines (`animation-engine`)
1. Wrap native `engine.camera.Shot` (`BlenderShot`: Z-up `(x, y, z)` ↔ Y-up `(x, z, -y)`). Avoid exact straight linear 3-keyframe lines (add subtle `0.04m` arc curvature so `isolated_jerk_pct` stays `< 1%`).
2. Design **2–3 distinct camera angles per scene** (wide walking tracking shot → medium 2-shot → intimate close-up) with **cross-dissolve handle frames (`7–16` frames on each side of scene boundaries)** so BOTH 3D cameras keep gliding smoothly through transitions.
3. **Gate:** Run `engine.camera.metrics()` across ALL shots. Every shot must pass `isolated_jerk_pct < 5%` and `isolated_rotation_deg < 0.1 deg`.

### Step 5 · Fast All-Scene Preview Grid Gate (~20 Seconds!)
1. Render **1 midpoint still per 3D scene** (`--preview`) and stitch a graded contact grid (`all_9_scenes_check.jpg`).
2. **Gate:** Inspect every panel with `read_file(MediaResolution="high")`. Fix any overexposure, whitespace, edge clipping, or face bloom BEFORE rendering animation sequences.

### Step 6 · Render 10–12s `1080×1920` Full HD Walking Test Shot
1. Render a 10–12s `1080×1920` slice (`--trange`) covering the hardest walking + expression-shift scene (`--skip-existing` so all test frames are reused in the full render!).
2. Compose with LUT-accelerated `cinema_grade`, sleek captions, and soundtrack; generate 1-fps contact sheet via `PY -m engine sheet`.
3. **Gate:** Visually inspect sheet + run [check_25d_quality.py](./scripts/check_25d_quality.py). Confirm walking strides, visible waving, eye blinking, face luma (`155–238`), rim (`>= +20%`), contrast (`>= 3.8x`), and audio (`-14 LUFS`, `< -1 dBTP`). Get user OK before launching a long full-film render.

### Step 7 · Full 1080×1920 Render, Integrity Scan, Parallel Compose & Final Verification
1. Render all remaining shots (`--shots all --res 1080x1920 --samples 6 --skip-existing`). Keep one Blender process alive per world group.
2. **Mandatory PNG Integrity Scan:** Before composing, run [check_25d_quality.py](./scripts/check_25d_quality.py) `--scan-dir` across all rendered PNGs to auto-detect/delete any truncated frame (common if a long render was resumed), then re-render only missing frames with `--skip-existing`.
3. **Audio Check:** Generate the full mastered WAV and **listen to transition boundaries with `read_file(AudioOptions)`** to confirm zero vocal clashes, smooth crossfades, and clean voice entry/exit.
4. **Parallel Compose (`ThreadPoolExecutor(max_workers=6)`):** Apply LUT-accelerated `cinema_grade` (HDR flare threshold `0.88`), cosine S-curve cross-dissolves across handle frames, BGR-native `caption_sleek`, sky-positioned closing quote + fade-to-black, and stream to FFmpeg (`libx264`, `-preset fast`, `-crf 14`, `bt709`, `yuv420p`, `aac 256k`, `+faststart`).
5. **Final Delivery Gate:** Run `PY -m engine sheet` on the final MP4, inspect the complete 1-fps contact sheet with `read_file`, run [check_25d_quality.py](./scripts/check_25d_quality.py) `--video`, and deliver clickable `file:///` paths for the MP4, contact sheet, audio master, and full check table.
