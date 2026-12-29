"""Quantitative Validator & PNG Integrity Scanner for Cinema 2.5D Anime Productions.

Usage:
  # 1) Verify all rendered PNG frames before final compose (deletes truncated/corrupt files if --delete-bad):
  python check_25d_quality.py --scan-dir "path/to/hd3m_frames" --expect-res 1080x1920 [--delete-bad]

  # 2) Run quantitative quality checks on a rendered MP4 across evenly sampled timestamps:
  python check_25d_quality.py --video "path/to/output.mp4" --expect-res 1080x1920 --samples 9
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import cv2 as cv
import numpy as np


def scan_png_dir(root: Path, exp_w: int, exp_h: int, delete_bad: bool = False) -> bool:
    pngs = sorted(root.rglob("*.png"))
    if not pngs:
        print(f"ERROR: No PNG files found under {root}")
        return False

    def _check(p: Path):
        if p.stat().st_size < 10_000:
            return (p, f"tiny({p.stat().st_size}B)")
        im = cv.imread(str(p))
        if im is None:
            return (p, "unreadable_png")
        if im.shape[1] != exp_w or im.shape[0] != exp_h:
            return (p, f"wrong_res({im.shape[1]}x{im.shape[0]})")
        return None

    bad = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_check, pngs):
            if res is not None:
                bad.append(res)

    print(f"PNG_SCAN: checked={len(pngs)} | bad={len(bad)} | expect={exp_w}x{exp_h}")
    for p, reason in bad:
        print(f"  [BAD] {p} -> {reason}")
        if delete_bad:
            p.unlink(missing_ok=True)
            print("        (deleted for clean --skip-existing re-render)")
    return len(bad) == 0


def check_video(mp4: Path, exp_w: int, exp_h: int, n_samples: int = 9) -> bool:
    cap = cv.VideoCapture(str(mp4))
    if not cap.isOpened():
        print(f"ERROR: Could not open video {mp4}")
        return False
    fps = cap.get(cv.CAP_PROP_FPS) or 24.0
    n_fr = int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    W = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
    dur = n_fr / max(1e-3, fps)
    size_mb = mp4.stat().st_size / 1e6
    ok_res = (W >= exp_w and H >= exp_h)
    print(f"VIDEO_CHECK: {mp4.name} | {W}x{H} @ {fps:.1f}fps | {n_fr} fr ({dur:.2f}s) | {size_mb:.2f} MB | res={'PASS' if ok_res else 'FAIL'}")

    all_ok = ok_res
    times = np.linspace(dur * 0.04, dur * 0.95, max(1, n_samples))
    for idx, sec in enumerate(times, 1):
        cap.set(cv.CAP_PROP_POS_FRAMES, min(n_fr - 1, int(sec * fps)))
        ok, bgr = cap.read()
        if not ok:
            print(f"  [FAIL] sample {idx} t={sec:.1f}s could not decode")
            all_ok = False
            continue
        gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY).astype(np.float32)
        p10, p95 = float(np.percentile(gray, 10)), float(np.percentile(gray, 95))
        contrast = p95 / max(12.0, p10)
        # Center-lower subject zone estimate for rim & highlight sanity
        roi = gray[int(0.32 * H) : int(0.84 * H), int(0.14 * W) : int(0.86 * W)]
        body_mid = float(np.percentile(roi, 45))
        rim_peak = float(np.percentile(roi, 98))
        rim_pct = (rim_peak - body_mid) / max(1.0, body_mid) * 100.0
        ok_s = (contrast >= 3.8) and (rim_pct >= 20.0)
        all_ok &= ok_s
        print(f"  [{'PASS' if ok_s else 'WARN'}] #{idx:02d} t={sec:6.1f}s | p10={p10:5.1f} p95={p95:5.1f} | contrast={contrast:5.2f}x | rim=+{rim_pct:5.1f}%")
    cap.release()
    print("OVERALL:", "ALL_PASS" if all_ok else "NEEDS_REVIEW")
    return all_ok


def main():
    ap = argparse.ArgumentParser(description="Validate Cinema 2.5D Anime PNG sequences & final MP4s.")
    ap.add_argument("--scan-dir", type=Path, default=None)
    ap.add_argument("--video", type=Path, default=None)
    ap.add_argument("--expect-res", type=str, default="1080x1920")
    ap.add_argument("--samples", type=int, default=9)
    ap.add_argument("--delete-bad", action="store_true")
    args = ap.parse_args()

    exp_w, exp_h = [int(v) for v in args.expect_res.lower().split("x")]
    ok = True
    if args.scan_dir:
        ok &= scan_png_dir(args.scan_dir, exp_w, exp_h, delete_bad=args.delete_bad)
    if args.video:
        ok &= check_video(args.video, exp_w, exp_h, n_samples=args.samples)
    if not args.scan_dir and not args.video:
        ap.print_help()
        sys.exit(2)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
