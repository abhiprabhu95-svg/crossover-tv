#!/usr/bin/env python
"""Eyelines, decided from geometry and measured before and after any paid video. Free, local.

  eyeline.py plan  eyelines.json                       every clip: who looks where, in degrees off the lens
  eyeline.py gate  eyelines.json [--clip 5] [--src FILE] [--takes]   PASS/FAIL per clip: plates BEFORE paying, --takes after
  eyeline.py check IMAGE_OR_VIDEO [--face left|right|only|N] [--expect DEG] [--tol 12] [--from S --to S] [--sheet out.jpg]

Sign: NEGATIVE = screen-left of the lens, POSITIVE = screen-right, 0 = into the lens.
eyelines.json: {"seats": {name: [x, y]}, "setups": {S: {"cam": [x, y]}}, "clips": [{"clip","setup","speaker","to":[names]}]}
Map seen from above: x grows to the wide shot's screen-right, y grows away from the wide camera.
check measures head yaw (insightface) plus where the iris sits in the eye. It is a gate against gross errors (looking at the
wrong person), not a protractor: tinted glasses and profiles are unreliable, so always look at the crops as well (2026-11-30: it once
measured a blurred extra instead of the lead; blur and half-of-frame filters were added, still check the crops).
"""
import argparse, json, math, sys
from pathlib import Path


def off_lens(cam, spk, lis):
    """Signed degrees from the lens to the listener, as seen on screen."""
    fx, fy = spk[0] - cam[0], spk[1] - cam[1]
    n = math.hypot(fx, fy); fx, fy = fx / n, fy / n
    rx, ry = fy, -fx                                # the camera's right
    bx, by = lis[0] - spk[0], lis[1] - spk[1]
    return math.degrees(math.atan2(bx * rx + by * ry, -(bx * fx + by * fy)))


def words(d):
    side = "screen-left" if d < 0 else "screen-right"
    a = abs(d)
    if a < 4: return "straight ahead, beside the lens (pick a side, never into it)"
    if a < 20: return f"almost straight ahead, just {side} of the lens"
    if a < 50: return f"three-quarter to {side}"
    if a < 75: return f"well off to {side}"
    return f"profile to {side}"


def plan(path):
    d = json.loads(Path(path).read_text(encoding="utf8"))
    for c in d["clips"]:
        cam, spk = d["setups"][c["setup"]]["cam"], d["seats"][c["speaker"]]
        parts = []
        for t in c["to"]:
            a = off_lens(cam, spk, d["seats"][t]); parts.append(f"{t} {a:+.0f} deg = {words(a)}")
        print(f"{c['clip']:>4} [{c['setup']}] {c['speaker']}: " + " | ".join(parts))


def target(d, c):
    """One number per clip: its explicit target, else the middle of the people spoken to."""
    if "target" in c: return float(c["target"])
    cam, spk = d["setups"][c["setup"]]["cam"], d["seats"][c["speaker"]]
    v = [off_lens(cam, spk, d["seats"][t]) for t in c["to"]]
    return sum(v) / len(v)


def verdict(med, t):
    """Near the lens: within 10 deg. Off to a side: same side, at least 15 deg off the lens."""
    return abs(med - t) <= 10 if abs(t) < 20 else (med * t > 0 and abs(med) >= 15)


def gate(a):
    d = json.loads(Path(a.json).read_text(encoding="utf8")); base = Path(a.json).parent; bad = 0
    for c in d["clips"]:
        if a.clip and c["clip"] != a.clip: continue
        src = Path(a.src) if a.src else base / c["take" if a.takes else "plate"] if c.get("take" if a.takes else "plate") else None
        t = target(d, c)
        if src is None or not src.exists(): print(f"{c['clip']:>4}  needs {t:+.0f}  no {'take' if a.takes else 'plate'}: NOT READY"); bad += 1; continue
        med = gaze(src, c["face"], c.get("from", 0.0), c.get("until"))
        ok = med is not None and verdict(med, t); bad += not ok
        print(f"{c['clip']:>4}  {c['speaker']:<9} -> {'+'.join(c['to']):<15} needs {t:+4.0f}  measured {'none' if med is None else format(med, '+.0f'):>4}  {'PASS' if ok else 'FAIL: do not pay for video from this' if not a.takes else 'FAIL'}  {src.name}")
    return 1 if bad else 0


def gaze(src, face, start, until):
    import numpy as np
    g = []
    for t, im in read(src, start, until, .3):
        fs = faces(im)
        f = pick(fs, face, im.shape[1])
        if f is not None: y, i = measure(f, im); g.append(y + 70 * i)
    return float(np.median(g)) if g else None


def read(src, start, until, step):
    import cv2, numpy as np
    src = Path(src)
    if src.suffix.lower() not in (".mp4", ".mov", ".webm"):
        return [(0.0, cv2.imdecode(np.fromfile(str(src), dtype=np.uint8), 1))]
    cap = cv2.VideoCapture(str(src)); fps = cap.get(5) or 25; end = until or cap.get(7) / fps; out = []; t = start
    while t < end:
        cap.set(1, int(t * fps)); ok, im = cap.read()
        if not ok: break
        out.append((t, im)); t += step
    return out


_app = None
def faces(img):
    global _app
    if _app is None:
        import contextlib, io
        from insightface.app import FaceAnalysis
        with contextlib.redirect_stdout(io.StringIO()):
            _app = FaceAnalysis(name="buffalo_l", allowed_modules=["detection", "landmark_3d_68", "landmark_2d_106"],
                                providers=["CPUExecutionProvider"]); _app.prepare(ctx_id=-1, det_size=(960, 960))
    import cv2, numpy as np
    f = [x for x in _app.get(img)]
    if not f: return []
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    def sharp(x):                                   # background extras are out of focus: normalise size, then Laplacian
        x0, y0, x1, y1 = [max(0, int(v)) for v in x.bbox]; c = g[y0:y1, x0:x1]
        return cv2.Laplacian(cv2.resize(c, (160, 200), interpolation=cv2.INTER_AREA), cv2.CV_64F).var() if c.size else 0
    big = max((x.bbox[3] - x.bbox[1]) for x in f); sh = [sharp(x) for x in f]
    f = [x for x, v in zip(f, sh) if x.bbox[3] - x.bbox[1] > .6 * big and v > .3 * max(sh) and x.det_score > .6]
    return sorted(f, key=lambda x: x.bbox[0])


def pick(fs, face, width):
    """The named person, or None. left/right must also sit in that half, so a missing lead never becomes someone else."""
    if not fs: return None
    if face == "only": return max(fs, key=lambda x: x.bbox[3] - x.bbox[1])
    if face not in ("left", "right"): return fs[int(face)] if int(face) < len(fs) else None
    x = fs[0] if face == "left" else fs[-1]; c = (x.bbox[0] + x.bbox[2]) / 2 / width
    return x if (c < .5) == (face == "left") else None


def measure(f, im):
    """Head yaw, and iris offset in the eye opening (-1 = screen-left corner, +1 = screen-right corner), from pixels."""
    import cv2, numpy as np
    p = f.landmark_2d_106; iris = []
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    for idx in (range(33, 43), range(87, 97)):
        e = p[list(idx)]; x0, x1 = e[:, 0].min(), e[:, 0].max(); w = x1 - x0
        if w < 12: continue
        S = 120 / w
        M = np.float32([[S, 0, -x0 * S + 20], [0, S, -(e[:, 1].mean()) * S + 40]])
        c = cv2.warpAffine(g, M, (160, 80), flags=cv2.INTER_CUBIC)
        m = np.zeros_like(c); q = (e @ M[:, :2].T + M[:, 2]).astype(np.int32)
        cv2.fillConvexPoly(m, cv2.convexHull(q), 255)
        ys, xs = np.nonzero(m)
        if len(xs) < 200: continue
        v = c[ys, xs].astype(float); keep = (xs > 34) & (xs < 126)
        xs, v = xs[keep], v[keep]
        if len(xs) < 100: continue
        wgt = np.clip(np.percentile(v, 35) - v, 0, None)
        if wgt.sum() < 1: continue
        iris.append(float((xs * wgt).sum() / wgt.sum() - 80) / 60)
    return float(f.pose[1]), float(np.mean(iris)) if iris else 0.0


def check(a):
    import cv2, numpy as np
    frames = read(a.src, a.start, a.to, a.step)
    rows, crops = [], []
    for t, im in frames:
        fs = faces(im)
        f = pick(fs, a.face, im.shape[1])
        if f is None: print(f"{t:5.2f}s  lead face not found"); continue
        yaw, iris = measure(f, im); g = a.yaw_sign * yaw + a.iris_gain * iris
        rows.append((t, g, yaw, iris))
        x0, y0, x1, y1 = [int(v) for v in f.bbox]; w = x1 - x0
        c = im[max(0, y0 - w // 4):y1 + w // 4, max(0, x0 - w // 3):x1 + w // 3]
        if c.size: crops.append(cv2.putText(cv2.resize(c, (260, 320)), f"{t:.1f}s {g:+.0f}", (6, 24), 0, .8, (0, 255, 255), 2))
    for r in rows: print(f"{r[0]:5.2f}s  gaze {r[1]:+6.1f}  (yaw {r[2]:+6.1f}, iris {r[3]:+.2f})")
    if a.sheet and crops:
        k = 8; crops += [np.zeros((320, 260, 3), np.uint8)] * (-len(crops) % k)
        cv2.imencode(".jpg", np.vstack([np.hstack(crops[i:i + k]) for i in range(0, len(crops), k)]))[1].tofile(a.sheet)
    if not rows: print("NO FACE MEASURED: judge by eye"); return 2
    med = float(np.median([r[1] for r in rows])); print(f"median gaze {med:+.1f} deg = {words(med)}")
    if a.expect is not None:
        ok = abs(med - a.expect) <= a.tol; print(f"expected {a.expect:+.0f} +/- {a.tol:.0f}: {'PASS' if ok else 'FAIL'}")
        return 0 if ok else 1
    return 0


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = ap.add_subparsers(dest="cmd", required=True)
p = sp.add_parser("plan"); p.add_argument("json")
c = sp.add_parser("check"); c.add_argument("src"); c.add_argument("--face", default="only"); c.add_argument("--expect", type=float)
c.add_argument("--tol", type=float, default=12); c.add_argument("--from", dest="start", type=float, default=0.0)
c.add_argument("--to", type=float); c.add_argument("--step", type=float, default=.25); c.add_argument("--sheet")
c.add_argument("--yaw-sign", type=float, default=1.0); c.add_argument("--iris-gain", type=float, default=70.0)  # eye opening half-width ~15 mm over eyeball radius ~12 mm
g = sp.add_parser("gate"); g.add_argument("json"); g.add_argument("--clip"); g.add_argument("--src"); g.add_argument("--takes", action="store_true")
a = ap.parse_args()
sys.exit({"plan": lambda: plan(a.json), "check": lambda: check(a), "gate": lambda: gate(a)}[a.cmd]())
