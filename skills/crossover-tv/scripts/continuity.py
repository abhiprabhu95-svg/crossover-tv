#!/usr/bin/env python
"""Continuity sheet: put the clips of one scene side by side before anything is sent.

  continuity.py clipA.mp4 clipB.mp4 clipC.mp4 [-o sheet.jpg]
  continuity.py clipA.mp4@0:3.6 clipB.mp4@5.7:8        (only the part of each clip the edit will use)

One row per clip, in story order: first frame, middle frame, last frame of the part used.
Read the sheet across each row and down the cut points (last frame of a row against the first frame of
the next) and check: same room, same camera setup for the same person, opposite eyelines, props,
wardrobe state, light direction.
"""
import argparse
import io
import subprocess
from pathlib import Path


def secs(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def frame(path, t, w):
    from PIL import Image
    p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                        "-vf", f"scale={w}:-1", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGB") if p.stdout else None


def main():
    from PIL import Image, ImageDraw
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="+")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    w, pad = 560, 26
    rows = []
    for spec in a.clips:
        path, _, span = spec.partition("@") if "@" in spec and not Path(spec).exists() else (spec, "", "")
        path = Path(path)
        dur = secs(path)
        start, end = 0.0, dur
        if span:
            s, _, e = span.partition(":")
            start, end = float(s or 0), float(e or dur)
        end = min(end, dur)
        times = [start + 0.04, (start + end) / 2, max(start, end - 0.10)]
        rows.append((f"{path.name}  {start:.1f}-{end:.1f}s", [(t, frame(path, t, w)) for t in times]))

    h = max(im.height for _, fr in rows for _, im in fr if im)
    sheet = Image.new("RGB", (3 * w, len(rows) * (h + pad)), (25, 25, 25))
    draw = ImageDraw.Draw(sheet)
    for r, (label, frames) in enumerate(rows):
        y = r * (h + pad)
        draw.text((6, y + 6), label, fill="white")
        for c, (t, im) in enumerate(frames):
            if im:
                sheet.paste(im, (c * w, y + pad))
            draw.text((c * w + w - 60, y + 6), f"{t:.2f}s", fill=(200, 200, 200))
    out = Path(a.out) if a.out else Path(a.clips[0].split("@")[0]).with_name("continuity-sheet.jpg")
    sheet.save(out, quality=90)
    print(out)


if __name__ == "__main__":
    main()
