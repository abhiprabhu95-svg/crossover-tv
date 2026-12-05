#!/usr/bin/env python
"""Real-face sheet: large crops of one person's face from source footage, laid out as one reference image.

  facesheet.py candidates <video> <out_dir> --times 9.2 10.1 12.0 [--x 0.1 0.8] [--y 0 0.86]
  facesheet.py sheet <out.jpg> crop1.jpg crop2.jpg ... (3 or 6 crops)

candidates  finds the largest face in each frame (inside the --x / --y fractions of the frame, to keep other
            people and watermarks out) and saves a 640 px square crop per time, plus _all.jpg to look at.
sheet       joins the crops you picked, three per row. Use it as the identity reference in every plate and clip:
            a face rebuilt from an earlier generated plate drifts younger and smoother.
"""
import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np


def grab(video, t):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    if not raw:  # time past the end of the video
        return None
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)


def cmd_candidates(a):
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    front = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    prof = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
    made = []
    for t in a.times:
        img = grab(a.video, t)
        if img is None:
            continue
        h, w = img.shape[:2]
        region = img[int(h * a.y[0]):int(h * a.y[1]), int(w * a.x[0]):int(w * a.x[1])]
        grey = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        m = max(60, int(min(grey.shape) * a.min_face))
        faces = list(front.detectMultiScale(grey, 1.1, 5, minSize=(m, m))) or list(prof.detectMultiScale(grey, 1.1, 4, minSize=(m, m)))
        if not faces:
            flipped = prof.detectMultiScale(cv2.flip(grey, 1), 1.1, 4, minSize=(m, m))
            faces = [(grey.shape[1] - x - fw, y, fw, fh) for x, y, fw, fh in flipped]
        if not faces:
            print(f"no face at {t}")
            continue
        x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
        cx, cy, half = x + fw / 2, y + fh / 2 - fh * 0.08, max(fw, fh) * 0.95
        l, r = int(max(0, cx - half)), int(min(region.shape[1], cx + half))
        tp, bt = int(max(0, cy - half)), int(min(region.shape[0], cy + half))
        crop = cv2.resize(region[tp:bt, l:r], (640, 640), interpolation=cv2.INTER_LANCZOS4)
        name = out / f"{Path(a.video).stem}-{t:06.1f}.jpg"
        cv2.imwrite(str(name), crop, [cv2.IMWRITE_JPEG_QUALITY, 95])
        made.append((name, crop))
        print(name.name, "face px", fw)
    if made:
        cols = 6
        sheet = np.full((((len(made) + cols - 1) // cols) * 320, cols * 320, 3), 20, np.uint8)
        for i, (name, crop) in enumerate(made):
            small = cv2.resize(crop, (320, 320))
            cv2.putText(small, name.stem[-6:], (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 230, 255), 2)
            sheet[(i // cols) * 320:(i // cols) * 320 + 320, (i % cols) * 320:(i % cols) * 320 + 320] = small
        cv2.imwrite(str(out / f"_all-{Path(a.video).stem}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])


def cmd_sheet(a):
    crops = [cv2.resize(cv2.imread(c), (640, 640)) for c in a.crops]
    rows = [np.hstack(crops[i:i + 3]) for i in range(0, len(crops), 3)]
    width = max(r.shape[1] for r in rows)
    rows = [np.hstack([r, np.full((640, width - r.shape[1], 3), 20, np.uint8)]) if r.shape[1] < width else r for r in rows]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(a.out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(a.out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("candidates"); s.add_argument("video"); s.add_argument("out_dir")
    s.add_argument("--times", type=float, nargs="+", required=True)
    s.add_argument("--x", type=float, nargs=2, default=[0.0, 1.0]); s.add_argument("--y", type=float, nargs=2, default=[0.0, 0.86])
    s.add_argument("--min-face", type=float, default=0.12, dest="min_face"); s.set_defaults(fn=cmd_candidates)
    s = sub.add_parser("sheet"); s.add_argument("out"); s.add_argument("crops", nargs="+"); s.set_defaults(fn=cmd_sheet)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
