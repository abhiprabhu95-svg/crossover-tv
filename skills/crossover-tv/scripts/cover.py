#!/usr/bin/env python
"""Vertical cover from a 16:9 frame, keeping the real pixels of the people.

  cover.py pad   crop.png canvas.png [--size 1440x2560] [--top 470] [--grey 128]
  cover.py paste generated.png canvas-core.png cover.png [--size 1440x2560] [--feather 70]

pad    scales the crop to the canvas width and places it on a grey canvas, --top pixels from the top (centred
       when --top is left out). It also writes <canvas>-core.png: the scaled crop on its own, needed by paste.
       Give canvas.png to an image model as a reference and ask it to fill the grey bands above and below.
paste  finds where the original crop sits inside the generated picture (feature matching), tones the generated
       picture to the original where they overlap, and blends the original back over the middle with soft top
       and bottom edges. The faces in the result are the frame's own pixels, never redrawn ones.

Needs opencv-python and numpy (paste) and Pillow (pad).
"""
import argparse
import sys
from pathlib import Path


def size_of(text):
    w, _, h = text.lower().partition("x")
    return int(w), int(h)


def cmd_pad(a):
    from PIL import Image
    W, H = size_of(a.size)
    src = Image.open(a.image).convert("RGB")
    core = src.resize((W, round(src.height * W / src.width)), Image.LANCZOS)
    if core.height >= H:
        sys.exit(f"the crop is {core.height}px tall at this width, which already fills the {H}px canvas: crop it wider")
    top = (H - core.height) // 2 if a.top is None else a.top
    if top < 0 or top + core.height > H:
        sys.exit(f"--top {top} puts the {core.height}px crop outside the {H}px canvas")
    canvas = Image.new("RGB", (W, H), (a.grey,) * 3)
    canvas.paste(core, (0, top))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    core_path = out.with_name(out.stem + "-core.png")
    core.save(core_path)
    print(f"{out}  ({W}x{H}; frame at y={top}..{top + core.height}; {top}px to fill above, {H - top - core.height}px below)")
    print(core_path)


def cmd_paste(a):
    import cv2
    import numpy as np
    W, H = size_of(a.size)
    gen = cv2.imread(a.generated)
    core = cv2.imread(a.core)
    if gen is None or core is None:
        sys.exit("could not read the generated picture or the core picture")
    # bring the generated picture to the working canvas (cover, centre crop)
    s = max(W / gen.shape[1], H / gen.shape[0])
    gen = cv2.resize(gen, (round(gen.shape[1] * s), round(gen.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
    x0, y0 = (gen.shape[1] - W) // 2, (gen.shape[0] - H) // 2
    gen = gen[y0:y0 + H, x0:x0 + W]

    sift = cv2.SIFT_create(6000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(core, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(gen, cv2.COLOR_BGR2GRAY), None)
    pairs = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [p[0] for p in pairs if len(p) == 2 and p[0].distance < 0.7 * p[1].distance]
    if len(good) < 40:
        sys.exit(f"only {len(good)} matching points: the generated picture does not contain the original frame. "
                 "Regenerate with 'keep the middle band exactly as it is'.")
    src = np.float32([k1[m.queryIdx].pt for m in good])
    dst = np.float32([k2[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None:
        sys.exit("could not place the original frame inside the generated picture")
    scale = float(np.hypot(M[0, 0], M[1, 0]))
    print(f"matches {len(good)}, inliers {int(inl.sum())}, scale {scale:.4f}, shift ({M[0, 2]:.1f}, {M[1, 2]:.1f})")
    if not 0.85 < scale < 1.18:
        print("WARNING: the model resized the frame noticeably; the people will be a different size than planned")

    ch, cw = core.shape[:2]
    warped = cv2.warpAffine(core, M, (W, H), flags=cv2.INTER_LANCZOS4)
    solid = cv2.warpAffine(np.ones((ch, cw), np.float32), M, (W, H))

    # tone the generated picture to the original where they overlap (per-channel gain and offset)
    inner = solid > 0.99
    g = gen.astype(np.float32)
    for c in range(3):
        x, y = g[..., c][inner], warped[..., c][inner].astype(np.float32)
        gain = float(np.clip(y.std() / max(x.std(), 1e-3), 0.9, 1.1))
        off = float(np.clip(y.mean() - x.mean() * gain, -12, 12))
        g[..., c] = g[..., c] * gain + off
    g = np.clip(g, 0, 255)

    # soft edges: fade the original out at top and bottom, and at a side only if it does not reach that side
    f = max(2, a.feather)
    m = np.ones((ch, cw), np.float32)
    ramp = np.linspace(0, 1, f, dtype=np.float32)
    m[:f] *= ramp[:, None]
    m[-f:] *= ramp[::-1][:, None]
    corners = cv2.transform(np.float32([[[0, 0]], [[cw, 0]]]), M).reshape(-1, 2)
    if corners[0, 0] > 2:
        m[:, :f] *= ramp[None, :]
    if corners[1, 0] < W - 2:
        m[:, -f:] *= ramp[::-1][None, :]
    mask = cv2.warpAffine(m, M, (W, H))[..., None]
    out = g * (1 - mask) + warped.astype(np.float32) * mask
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(a.out, np.clip(out, 0, 255).astype(np.uint8))
    print(a.out, "- now look at the joins at full size")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("pad"); s.add_argument("image"); s.add_argument("out"); s.add_argument("--size", default="1440x2560")
    s.add_argument("--top", type=int); s.add_argument("--grey", type=int, default=128); s.set_defaults(fn=cmd_pad)
    s = sub.add_parser("paste"); s.add_argument("generated"); s.add_argument("core"); s.add_argument("out")
    s.add_argument("--size", default="1440x2560"); s.add_argument("--feather", type=int, default=70); s.set_defaults(fn=cmd_paste)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
