#!/usr/bin/env python
"""Measure every clip of a cut and work out a per-clip colour correction that brings them to one look.

  match_grade.py clips.json [--target ref.mp4] [-o grade.json]

clips.json: [{"name": "intro", "file": "2k/01-intro.mp4", "in": 0, "out": 10.4}, ...]
For each clip it samples frames and measures, on the picture itself:
  - black and white points (1st and 99th percentile of luma) and the mid-tone (median)
  - white balance from the near-neutral pixels (walls, blinds, paper): their R/G and B/G
  - saturation of the mid-tones
The target is the median of the clips, or the same measurements taken from --target (a reference film).
It writes an ffmpeg filter string per clip: channel gains for white balance, levels, gamma, saturation.
Corrections are clamped so one odd shot cannot be pushed far; read the printed table before trusting it.
"""
import argparse
import io
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def secs(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def frames(path, t0, t1, n=8, vf=None):
    out = []
    for i in range(n):
        t = t0 + (t1 - t0) * (i + 0.5) / n
        chain = "scale=480:-1" + ("," + vf if vf else "")
        p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                            "-vf", chain, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if p.stdout:
            out.append(np.asarray(Image.open(io.BytesIO(p.stdout)).convert("RGB")).astype(np.float32) / 255.0)
    return np.concatenate([f.reshape(-1, 3) for f in out], axis=0)


def measure(px):
    y = px @ LUMA
    p1, p50, p99 = np.percentile(y, [1, 50, 99])
    mx, mn = px.max(axis=1), px.min(axis=1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    neutral = (sat < 0.14) & (y > np.percentile(y, 35)) & (y < np.percentile(y, 97))
    if neutral.sum() < 500:
        neutral = sat < np.percentile(sat, 20)
    nr, ng, nb = px[neutral].mean(axis=0)
    mid = (y > np.percentile(y, 20)) & (y < np.percentile(y, 85))
    return {"black": float(p1), "mid": float(p50), "white": float(p99),
            "rg": float(nr / ng), "bg": float(nb / ng), "sat": float(sat[mid].mean()),
            "neutral_share": float(neutral.mean())}


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def correction(m, tgt):
    """ffmpeg filter that moves measurement m to target tgt."""
    r_gain = clamp((tgt["rg"] / m["rg"]), 0.92, 1.08)
    b_gain = clamp((tgt["bg"] / m["bg"]), 0.92, 1.08)
    # levels: map this clip's black/white to the target's, limited to a gentle move
    imin = clamp(m["black"] - tgt["black"], -0.04, 0.04)
    span = clamp((tgt["white"] - tgt["black"]) / max(m["white"] - m["black"], 1e-3), 0.92, 1.08)
    # mid-tone after the level move, then gamma to land on the target mid
    mid_after = clamp((m["mid"] - m["black"]) * span + tgt["black"], 0.05, 0.95)
    gamma = clamp(np.log(tgt["mid"]) / np.log(mid_after), 0.94, 1.06) if 0 < tgt["mid"] < 1 else 1.0
    sat = clamp(tgt["sat"] / max(m["sat"], 1e-3), 0.90, 1.08)
    lo = max(0.0, m["black"] - tgt["black"]) if imin > 0 else 0.0
    parts = [f"colorchannelmixer=rr={r_gain:.4f}:bb={b_gain:.4f}",
             f"colorlevels=rimin={lo:.4f}:gimin={lo:.4f}:bimin={lo:.4f}:rimax={clamp(lo + (1 - lo) / span, 0.85, 1.0):.4f}:"
             f"gimax={clamp(lo + (1 - lo) / span, 0.85, 1.0):.4f}:bimax={clamp(lo + (1 - lo) / span, 0.85, 1.0):.4f}",
             f"eq=gamma={1 / gamma:.4f}:saturation={sat:.4f}"]
    return ",".join(parts), {"r_gain": round(r_gain, 3), "b_gain": round(b_gain, 3), "span": round(span, 3),
                             "gamma": round(float(1 / gamma), 3), "sat": round(sat, 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips")
    ap.add_argument("--target")
    ap.add_argument("-o", "--out", default="grade.json")
    a = ap.parse_args()
    spec_path = Path(a.clips).resolve()
    base = spec_path.parent
    clips = json.loads(spec_path.read_text(encoding="utf-8"))
    rows = []
    for c in clips:
        f = (base / c["file"]).resolve()
        t0 = float(c.get("in", 0)); t1 = min(float(c.get("out", 1e9)), secs(f))
        rows.append((c, measure(frames(f, t0, t1))))
    keys = ("black", "mid", "white", "rg", "bg", "sat")
    if a.target:
        tgt = measure(frames(Path(a.target), 1.0, secs(a.target) - 1.0, n=24))
        # saturation depends on what is in the shot: keep the clips' own median for it
        tgt["sat"] = float(np.median([m["sat"] for _, m in rows]))
    else:
        tgt = {k: float(np.median([m[k] for _, m in rows])) for k in keys}
    print(f"{'clip':<22}" + "".join(f"{k:>8}" for k in keys))
    print(f"{'TARGET':<22}" + "".join(f"{tgt[k]:>8.3f}" for k in keys))
    result = {"target": tgt, "clips": {}}
    for c, m in rows:
        vf, info = correction(m, tgt)
        print(f"{c['name']:<22}" + "".join(f"{m[k]:>8.3f}" for k in keys) + "   " + json.dumps(info))
        result["clips"][c["name"]] = {"measured": m, "vf": vf, "moves": info}
    out = (base / a.out)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
