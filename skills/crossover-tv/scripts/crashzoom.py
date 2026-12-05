#!/usr/bin/env python
"""Post zoom onto an object in a take (no generation): a documentary-style "crash zoom" that lands on a tracked target.

  crashzoom.py take.mp4 out.mp4 --box X Y W H --at 5.2 --dur 0.9 --scale 2.6 [--box-time 5.2] [--blur]

--box       the target (e.g. a game case) in pixels on the frame at --box-time (default: --at)
--at, --dur the zoom starts at this time and takes this long (ease in and out); it then holds to the end
--scale     final magnification; the crop ends centred on the target (clamped to the frame)
The target is followed with template matching, so the zoom stays on it if the hand drifts. At the fastest part of
the move each frame averages a few sub-steps, which gives the push a little real motion blur. Audio is copied.
"""
import argparse
import json
import subprocess

import cv2
import numpy as np


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                          "-of", "json", path], capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d)


def ease(t):  # smootherstep: slow start, fast middle, soft landing
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (t * 6 - 15) + 10)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take"); ap.add_argument("out")
    ap.add_argument("--box", type=float, nargs=4, required=True)
    ap.add_argument("--box-time", type=float)
    ap.add_argument("--at", type=float, required=True)
    ap.add_argument("--dur", type=float, default=0.9)
    ap.add_argument("--scale", type=float, default=2.5)
    ap.add_argument("--blur", action="store_true")
    a = ap.parse_args()
    W, H, fps = probe(a.take)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.take, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    n = len(frames)
    bt = a.box_time if a.box_time is not None else a.at
    fi0 = int(round(bt * fps))
    x, y, w, h = map(int, a.box)
    tmpl = cv2.cvtColor(frames[fi0], cv2.COLOR_BGR2GRAY)[y:y + h, x:x + w]
    # follow the target's centre through the zoom and hold
    centres = {}
    cx, cy = x + w / 2, y + h / 2
    for i in range(fi0, n):
        g = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
        sx0, sy0 = int(max(0, cx - w)), int(max(0, cy - h))
        win = g[sy0:int(min(H, cy + h)), sx0:int(min(W, cx + w))]
        if win.shape[0] > h and win.shape[1] > w:
            r = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED)
            _, mv, _, ml = cv2.minMaxLoc(r)
            if mv > 0.4:
                cx, cy = sx0 + ml[0] + w / 2, sy0 + ml[1] + h / 2
        centres[i] = (cx, cy)
    for i in range(0, fi0):
        centres[i] = centres[fi0]
    # light smoothing of the followed centre
    cs = np.array([centres[i] for i in range(n)])
    k = 5
    sm = np.array([cs[max(0, i - k):i + k + 1].mean(0) for i in range(n)])

    def crop(img, s, c):
        cw, ch = W / s, H / s
        # move the crop centre from the frame centre to the target as the zoom grows
        p = (s - 1) / max(a.scale - 1, 1e-6)
        tx = W / 2 + (c[0] - W / 2) * p
        ty = H / 2 + (c[1] - H / 2) * p
        x0 = min(max(tx - cw / 2, 0), W - cw); y0 = min(max(ty - ch / 2, 0), H - ch)
        M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4)

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                            "-i", "-", "-i", a.take, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", a.out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / fps
        s = 1 + (a.scale - 1) * ease((t - a.at) / a.dur)
        if s <= 1.0001:
            enc.stdin.write(frames[i].tobytes()); continue
        if a.blur:
            s_prev = 1 + (a.scale - 1) * ease((t - 1 / fps - a.at) / a.dur)
            steps = int(np.clip(abs(s - s_prev) * 260, 1, 32))  # enough sub-steps that the blur is smooth, not ghosted
            acc = np.zeros((H, W, 3), np.float32)
            for j in range(steps):
                ss = s_prev + (s - s_prev) * (j + 1) / steps
                acc += crop(frames[i], ss, sm[i])
            out = acc / steps
        else:
            out = crop(frames[i], s, sm[i]).astype(np.float32)
        if s > 1.3:  # gentle unsharp mask to offset the enlargement
            out = cv2.addWeighted(out, 1.35, cv2.GaussianBlur(out, (0, 0), 1.6), -0.35, 0)
        enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(a.out)


if __name__ == "__main__":
    main()
