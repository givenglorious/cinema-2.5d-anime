<p align="center">
  <img src="./assets/banner.png" alt="Cinema 2.5D Anime Banner" width="100%" />
</p>

<h1 align="center">Cinema 2.5D Anime</h1>

<p align="center">
  <strong>End-to-end Antigravity Skill for vertical 9:16 1080×1920 Full HD 2.5D animated anime films &amp; Shorts</strong><br />
  Real 3D Blender 5.3 EEVEE PBR worlds + articulated 2D HD walking character puppets + studio soundtrack mastering.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Blender-5.3%20EEVEE-E87D0D?style=for-the-badge&logo=blender&logoColor=white" alt="Blender 5.3 EEVEE" />
  <img src="https://img.shields.io/badge/Output-1080%C3%971920%20Full%20HD-111827?style=for-the-badge" alt="1080x1920 Full HD" />
  <img src="https://img.shields.io/badge/Framerate-24%20%2F%2030%20FPS-4F46E5?style=for-the-badge" alt="24 / 30 FPS" />
  <img src="https://img.shields.io/badge/Audio--14.0%20LUFS%20Master-10B981?style=for-the-badge" alt="-14 LUFS Master" />
  <img src="https://img.shields.io/badge/Format-Antigravity%20Skill-F59E0B?style=for-the-badge" alt="Antigravity Skill" />
</p>

---

## Overview

`cinema-25d-anime` packages a battle-tested, production-verified 2.5D animation workflow into a reusable Antigravity Skill. Instead of flat AI slideshows or stiff static cutouts, it orchestrates:

- **Real 3D Blender 5.3 EEVEE Worlds:** 4-layer frame-in-frame depth (foreground bokeh, reflective PBR floors, midground architecture & overhead power lines, sculpted sunset/sunrise clouds & mountains) with `_MESH_CACHE` instancing for instant scene builds and zero whitespace.
- **Articulated 2.5D HD Walking Puppets:** 4× HD denoised extraction from official character sheets (`< 1%` proportion spread), hip-pivoted non-crossing 3/4 walk strides locked to 3D world travel distance (zero moonwalking), shoulder-pivoted swinging/waving/pointing arms, natural closed-lid eye blinking, baked hemisphere 2.5D normal maps, and anti-sticker cylindrical billboarding.
- **Smooth Multi-Angle Camera & Cross-Dissolves:** Native `animation-engine` splines verified quantitatively (`iso_jerk < 5%`, `iso_rot < 0.1°`) with handle-frame cosine S-curve cross-dissolves so 3D cameras keep gliding smoothly across scene changes.
- **LUT Filmic Color Grading & Sleek Captions:** 256-entry LUT chiaroscuro S-curve grading, HDR-only anamorphic flares (`threshold = 0.88` so white chibi faces stay razor-sharp), 6-thread parallel encoding (`libx264` CRF 14), and word-timed captions.
- **Studio Soundtrack & Voice Mastering:** Direct audio-mapped multi-act song arrangement (Intro → Verse → Viral Reff → Solo Guitar Drop → Outro), silence-gap musical transitions, lookahead `words.json` ducking, dynamic `700 Hz–4.2 kHz` vocal EQ pocket, and `-14.0 LUFS-I` / `< -1.0 dBTP` mastering.

---

## Repository Structure

```text
cinema-25d-anime/
├── assets/
│   └── banner.png                       # 1600×640 cinema hero banner from real 1080p Blender renders
├── SKILL.md                             # Main Antigravity Skill instructions (7-step production runbook)
├── references/
│   ├── blender-eevee-playbook.md        # Blender 5.3 instancing, PBR world-meter mapping, anti-washout & speed rules
│   ├── puppet-rigging-spec.md           # Articulated 2D puppet slicing, 3/4 walk kinematics, blink & billboarding math
│   └── audio-music-mastering.md         # Multi-act music edit, vocal EQ pocket, lookahead ducking & -14 LUFS guide
├── scripts/
│   └── check_25d_quality.py             # Parallel PNG corruption scanner + MP4 contrast/rim/resolution validator
└── README.md
```

---

## Installation

### Global Antigravity Skill (Recommended — Available in All Workspaces)
```powershell
git clone https://github.com/givenglorious/cinema-25d-anime.git "$HOME\.gemini\config\skills\cinema-25d-anime"
```

### Project-Local Skill (Single Workspace Only)
```powershell
git clone https://github.com/givenglorious/cinema-25d-anime.git ".agents\skills\cinema-25d-anime"
```

---

## Quick Usage

In any Antigravity chat session, invoke the skill naturally:

> *"Pakai skill `cinema-25d-anime` untuk buat film animasi 2.5D vertikal 1080×1920 dari storyboard dan character sheet ini..."*

### Running the Bundled Quality Validator
```powershell
# 1) Scan rendered PNG frames before final compose (auto-delete truncated frames for clean resume)
python scripts/check_25d_quality.py --scan-dir "path/to/hd_frames" --expect-res 1080x1920 --delete-bad

# 2) Verify final MP4 resolution, chiaroscuro contrast (>= 3.8x), and rim lighting (>= +20%)
python scripts/check_25d_quality.py --video "path/to/output.mp4" --expect-res 1080x1920 --samples 9
```

---

## Quality Gates Enforced by This Skill

| Gate | Target Metric | Verification |
| :--- | :--- | :--- |
| **Camera Smoothness** | `iso_jerk < 5%`, `iso_rot < 0.1°` | `engine.camera.metrics()` across all shots |
| **Puppet Proportions** | Spread `< 2%` (`head_h * 2.18`) | Verified on 6-pose walk/wave/blink sheet |
| **Chiaroscuro Contrast** | `P95 / max(12, P10) >= 3.8x` | `scripts/check_25d_quality.py --video` |
| **2.5D Rim & Face Clarity** | Rim `>= +20%`, Face luma `155–238` | Glare `1.65`, HDR flare `0.88`, binary alpha clip |
| **Frame Integrity** | `0` corrupt/truncated PNGs | `scripts/check_25d_quality.py --scan-dir` |
| **Broadcast Audio** | `-14.0 LUFS-I`, `< -1.0 dBTP` | `engine.review.decode()` + direct listening |
