# Articulated 2.5D HD Walking Puppet Specification

How to convert a static official character sheet into living, walking, waving, blinking 2.5D puppets inside Blender 5.3 without AI distortion or stiff cardboard cutouts.

## 1. 4× HD Extraction & Consistency Rules
1. Denoise source JPEG BEFORE upscaling (`cv.fastNlMeansDenoisingColored(h=6, hColor=6)`), upscale `4×` with `cv.INTER_LANCZOS4`, smooth cel fills with `cv.bilateralFilter(d=7, sigmaColor=24, sigmaSpace=24)`, pull dark ink strokes (`luma < 78`) deeper, and trim 2px outer light fringe to dark ink `(22, 19, 25)` so characters never show white halos against dark night scenes.
2. Anchor EVERY pose's full height to `head_h * 2.18` (measured from top of hair to chin of white face oval). Verify proportion spread across all poses is `< 2%` (target `< 0.5%`).
3. Keep outfits 100% consistent across expressions — never lazily recolor jackets/skirts across scenes.

## 2. Multi-Layer Rig Anatomy (`assets/puppet_hd/`)
Export separate razor-sharp HD PNGs + baked 2.5D `*_normal.png` maps + normalized `rig_meta.json` (coordinates normalized to `full_h_px = 1.0`, origin at ground shoe sole center):
- **`<expr>_upper.png`** (front layer, `local Y = 0.0`): Head + flowing hair + blazer/skirt or gakuran jacket, **with legs omitted below the hem**.
- **`<expr>_upper_blink.png`**: For every open-eyed expression, cleanly erase the detected eye/upper-lid band inside the inner face oval (preserving eyebrows & bangs!) and draw crisp curved closed anime eyelashes (`︶ ︶` for cheerful/gentle, relaxed `— —` for stoic).
- **`<role>_leg_L.png`, `<role>_leg_R.png`** (mid-back layer, `local Y = +0.012 m`): Hip-pivoted articulated legs + loafer shoes with rounded hip caps tucked `0.12–0.14 * head_h` INSIDE the pleated skirt / trouser pelvis so swinging never reveals a hip gap.
- **`<role>_arm_L.png`, `<role>_arm_R.png`** (back layer, `local Y = +0.020 m`): Shoulder-pivoted slim arms + rounded chibi hands tucked snugly inside shoulder collar (`sh_dx = tw * 0.42–0.44`) so shoulders never show a white gap and swinging arms never slash across chest buttons.
  - Preserve authentic signature upper-body gestures intact (`membaca` holding diary, `sedih` clasping hands, `menangis`/`menghela` hand behind head, `terkejut` arms flung out) while still animating their separate legs, breathing, pitch, and blinking.

## 3. Blender Hierarchical Rig & Anti-Sticker Billboarding
```text
RigRoot (world foot location Z = ground; Z-yaw = atan2(cam_x - fx, -(cam_y - fy)))
 ├── ContactShadow (local Z = +0.004m; width pulses subtly with stride)
 └── BodyPivot (vertical walk bob + idle breath + gentle pitch_cam + expressive pitch)
      ├── ArmL_Pivot -> ArmL_Mesh
      ├── ArmR_Pivot -> ArmR_Mesh
      ├── LegL_Pivot -> LegL_Mesh
      ├── LegR_Pivot -> LegR_Mesh
      └── UpperPivot (hip-midpoint stride roll + lean) -> Upper_<expr> & Upper_<expr>_blink
```
- Always recompute cylindrical camera-facing yaw `atan2(cam_x - fx, -(cam_y - fy))` every frame so 2D puppets never foreshorten sideways like flat stickers.

## 4. Authentic 3/4 Walk Cycle Kinematics (Zero X-Crossing, Zero Moonwalking!)
- **Distance-Locked Stride Phase:** Drive walk phase strictly from 3D world distance traveled (`phase = (walk_dist / 1.15) * 2π`) via smoothstep `walk_lerp(t, t0, t1, p0, p1)` with `0.65s` start/stop blend ramps. Characters never skate or moonwalk.
- **3/4 Non-Crossing Leg Swing:** Unlike flat side-profile walks, front/3-quarter chibi legs MUST NOT scissor across each other into an `X`:
  ```python
  l_step = max(0.0, sin(phase)) * wb
  r_step = max(0.0, -sin(phase)) * wb
  leg_l_deg = (14.5 * l_step - 3.5 * r_step) * wb
  leg_r_deg = (-14.5 * r_step + 3.5 * l_step) * wb
  lift_l = 0.036 * H * l_step    # Stepping shoe visibly lifts off the ground!
  lift_r = 0.036 * H * r_step
  scale_z_l = 1.0 - 0.12 * l_step  # Subtle foreshortening toward camera
  ```
- **Walk Bounce & Roll:** Double-frequency bounce `abs(cos(phase)) * 0.032 * H * wb` + gentle torso roll `sin(phase) * 3.4° * wb`.
- **Visible Waving & Pointing:** For `wave_R` (`-(104° + 18° * sin(t * 8.2))`) and `point_R` (`-(124° + 5° * sin(t * 2.2))`), shift `ArmR_Pivot` outward `+0.045 * H` and forward to `local Y = -0.008 m` so long flowing hair never hides the waving arm.
- **Natural Blinking:** Trigger a crisp `0.16s` blink when `(t + blink_offset) % blink_period < 0.16` (stagger offsets between characters so they never blink in robotic unison).
