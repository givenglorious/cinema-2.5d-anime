# Soundtrack Arrangement, Voice Sync & Studio Mastering Guide

How to pair Indonesian narration with an emotional vocal soundtrack (e.g., *Panaginip — Nicole*) so the music feels consistent, unhurried, and cinematic without drowning out speech or pumping abruptly.

## 1. Map Real Song Structure First (Listen Directly!)
Never guess chorus or drop timestamps from duration alone.
1. Inspect the song's energy curve (4s RMS buckets via FFmpeg PCM) AND **listen directly** with `read_file(AudioOptions)` across intro, verse, chorus 1, bridge/final climax, and outro.
2. Identify natural musical anchors:
   - **Opening Intro:** Shimmering pad / clean arpeggio → lead melody bloom.
   - **Verse:** Intimate quiet pocket for character introduction and dialogue/narration.
   - **Viral Reff / Chorus:** Full-band emotional swell for montage / happy memories / climax.
   - **Emotional Drop:** Exact bar where full drums/guitars vanish into solo guitar/piano — lock this exact timestamp onto the story's tragedy/turning point (e.g., Rainy Café).

## 2. Minimize Cuts & Align Transitions to Natural Breaths
- **For a 3-Minute (`03:00`) Film:** Keep edits minimal (ideally **1 seamless equal-power `2.4s` sin/cos crossfade** between two long unbroken acts):
  - Act 1 (`00:00 → 01:48`): Unbroken original Intro → Verse 1 → Viral Reff 1.
  - Act 2 (`01:48 → 03:00`): Unbroken Final Climax → exact zero-cut natural Solo Guitar Drop at the tragedy scene → natural Outro chord fade.
- **For a 60–65s Short:** Align every crossfade boundary strictly inside a **natural silence gap (`> 0.6s`) between spoken clauses in `words.json`** so the Reff or Solo Guitar Drop blooms wide open right between sentences.
- Pre-normalize each musical act's RMS gently (`0.16–0.23`) so dense rock choruses don't blast over narration and intimate solo outros don't vanish.

## 3. Clean Voice Entry/Exit & Non-Pumping Dynamic Vocal EQ Pocket
1. **Voice Cleanup:** High-pass filter narration at `85 Hz` (`scipy.signal.butter(2, 85, 'highpass')`), fade each spoken clause in over `60 ms` and out over `180 ms`, and hard-taper silence after the final word so the closing epilogue is pure clean music.
2. **Lookahead `words.json` Ducking (NOT Short-Window RMS Sidechain!):**
   - Merge consecutive words separated by `< 0.65s` into continuous spoken phrases (eliminates annoying mid-sentence volume pumping!).
   - Build a lookahead mask starting `0.35–0.45s` BEFORE each phrase enters and holding `0.55–0.70s` AFTER each phrase exits, smoothed with `uniform_filter1d(size = int(sr * 0.9–1.1))`.
   - Keep music rich (`0.56–0.64` breathing between lines → `0.30–0.34` softly under narration).
3. **Dynamic Vocal-Presence EQ Carve (Prevents Vocal Clash During Reff!):**
   ```python
   sos_bp = butter(2, [700.0, 4200.0], btype="bandpass", fs=sr, output="sos")
   mus_mid = sosfiltfilt(sos_bp, mus, axis=0).astype(np.float32)
   mus = mus - mus_mid * (0.50 * duck_envelope)[:, None]
   ```
   This carves a velvet pocket strictly around human speech frequencies ONLY while the narrator speaks, keeping bass, drums, and atmosphere full while the narrator cuts through effortlessly — and immediately re-opens full song vocals in every breathing pause!
4. **Fade Envelopes Order Bug to Avoid:** Always add any climax/epilogue gain swells **BEFORE** multiplying by the intro fade-in and `3.3–3.8s` outro fade-out curve so the track ends at exact `0.000` synchronized with visual fade-to-black.

## 4. Mastering & Mandatory Listening Gate
- Iterate loudness normalization to **`-14.0 LUFS-I ± 0.4`** with smooth peak limiting (`< -1.5 dBTP`, strictly `< -1.0 dBTP`).
- Save `master_mix.wav` alongside the render and **listen to it with `read_file(AudioOptions)`** before final delivery (remuxing an adjusted WAV onto an already-encoded MP4 with `-c:v copy -c:a aac -b:a 256k` takes `< 1 second`).
