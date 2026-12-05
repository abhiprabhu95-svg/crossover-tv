#!/usr/bin/env python
"""Replace what is playing on a screen in a generated take with real footage, by planar tracking (no generation).

  screen_replace.py take.mp4 out.mp4 --corners TLx TLy TRx TRy BRx BRy BLx BLy --content reel.mp4
                    [--content-start 0] [--crt] [--debug dbg.mp4]

--corners   the screen's inner corners on the take's FIRST frame (pixels, clockwise from top left).
How it works: good features on the screen's bezel and the furniture around it (the picture inside the screen is
masked out, because it changes) are tracked frame to frame with pyramidal Lucas-Kanade; a RANSAC homography from
frame 0 to each frame moves the four corners. Features that drift away are re-seeded and mapped back to frame-0
coordinates, so long shots and zooms keep tracking. The content is warped into the quad with sub-frame motion blur
(five sub-steps between the previous and current corners), matched to the original screen's brightness, given a
dark CRT rim, faint scanlines, softness and glow, and the original screen's highlights are kept as reflections.
Audio is copied from the take untouched.
"""
import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate", "-of", "json", str(path)], capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(num) / float(den)


def read_frames(path, w=None, h=None):
    W, H, fps = probe(path)
    w, h = w or W, h or H
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()


def track(frames, corners, a_grow=1.35, smooth=2, restarts=None):
    """Return one 4x2 corner array per frame. restarts = {frame: 8 numbers}: hand-set corners where the take jumps
    (generated crash zooms can skip several frames of motion), tracking resumes from there."""
    restarts = restarts or {}
    c0 = np.float32(corners).reshape(4, 2)
    lk = dict(winSize=(31, 31), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.01))
    out, H = [], np.eye(3)
    prev_g, pts_now, pts_ref = None, None, None

    def region_mask(g, Hm):
        quad = cv2.perspectiveTransform(c0[None], Hm)[0]
        ctr = quad.mean(0)
        big = ctr + (quad - ctr) * a_grow        # bezel and cart around the screen, not the people near it
        inner = ctr + (quad - ctr) * 0.92       # the changing picture
        m = np.zeros(g.shape, np.uint8)
        if a_grow <= 0:   # global: the whole static room, for zooms where the screen itself smears
            m[:] = 255
        else:
            cv2.fillConvexPoly(m, big.astype(np.int32), 255)
        cv2.fillConvexPoly(m, inner.astype(np.int32), 0)
        return m

    for i, f in enumerate(frames):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if i in restarts:
            c0 = np.float32(restarts[i]).reshape(4, 2); H = np.eye(3)
        if i == 0 or i in restarts:
            p = cv2.goodFeaturesToTrack(g, 400 if a_grow > 0 else 1500, 0.01, 7, mask=region_mask(g, H), blockSize=7)
            p = p if p is not None else np.zeros((0, 1, 2), np.float32)
            pts_now, pts_ref = p.reshape(-1, 2), p.reshape(-1, 2).copy()
        else:
            if len(pts_now) == 0:
                out.append(cv2.perspectiveTransform(c0[None], H)[0]); prev_g = g; continue
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pts_now.reshape(-1, 1, 2), None, **lk)
            back, st2, _ = cv2.calcOpticalFlowPyrLK(g, prev_g, nxt, None, **lk)
            ok = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm(back.reshape(-1, 2) - pts_now, axis=1) < 1.0)
            pts_now, pts_ref = nxt.reshape(-1, 2)[ok], pts_ref[ok]
            if len(pts_now) >= 6:
                # rigid fit (shift, rotation, uniform zoom): a fixed TV filmed handheld; a full homography lets
                # far corners swing when the features sit on one side of the screen
                A, inl = cv2.estimateAffinePartial2D(pts_ref, pts_now, method=cv2.RANSAC, ransacReprojThreshold=1.5)
                if A is not None:
                    H = np.vstack([A, [0, 0, 1]])
                    keep = inl.ravel() == 1
                    pts_now, pts_ref = pts_now[keep], pts_ref[keep]
            if len(pts_now) < (120 if a_grow > 0 else 500):   # re-seed and map the new points back to frame-0 coordinates
                p = cv2.goodFeaturesToTrack(g, 400 if a_grow > 0 else 1500, 0.01, 7, mask=region_mask(g, H), blockSize=7)
                if p is not None:
                    p = p.reshape(-1, 2)
                    ref = cv2.perspectiveTransform(p[None], np.linalg.inv(H))[0]
                    pts_now = np.vstack([pts_now, p]); pts_ref = np.vstack([pts_ref, ref])
        out.append(cv2.perspectiveTransform(c0[None], H)[0])
        prev_g = g
    if smooth:  # light centred moving average to remove sub-pixel jitter, keeps real camera moves
        arr = np.array(out); sm = arr.copy()
        cuts = sorted(restarts)
        for i in range(len(arr)):
            lo, hi = max(0, i - smooth), min(len(arr), i + smooth + 1)
            for c in cuts:
                if lo < c <= i: lo = c
                if i < c < hi: hi = c
            sm[i] = arr[lo:hi].mean(0)
        out = list(sm)
    return out


def crt(content, quad_w, target_mean, target_std):
    c = content.astype(np.float32)
    # match the original screen's exposure
    m, s = c.mean(), c.std() + 1e-6
    c = (c - m) / s * (target_std * 0.95) + target_mean
    # softness of a CRT seen through a camera, plus a little glow
    sig = max(0.6, 960.0 / max(quad_w, 1) * 0.9)
    c = cv2.GaussianBlur(c, (0, 0), sig)
    glow = cv2.GaussianBlur(np.clip(c - 170, 0, None), (0, 0), sig * 6)
    c = c + glow * 0.35
    # faint scanlines, about 240 per screen
    h = c.shape[0]
    lines = 0.93 + 0.07 * np.cos(np.arange(h) / h * 240 * 2 * np.pi)
    c *= lines[:, None, None]
    # edge falloff of the tube
    yy, xx = np.mgrid[0:h, 0:c.shape[1]]
    r = np.sqrt(((xx / c.shape[1]) - 0.5) ** 2 + ((yy / h) - 0.5) ** 2)
    c *= (1.0 - 0.35 * np.clip(r - 0.32, 0, None) / 0.4)[..., None]
    return np.clip(c, 0, 255)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take"); ap.add_argument("out")
    ap.add_argument("--corners", type=float, nargs=8, required=True)
    ap.add_argument("--content", required=True)
    ap.add_argument("--content-start", type=float, default=0.0)
    ap.add_argument("--rim", type=float, default=0.012, help="dark rim around the picture, as a share of the screen width")
    ap.add_argument("--reflect", type=float, default=0.12, help="how much of the original screen's highlights to keep")
    ap.add_argument("--grow", type=float, default=1.35, help="tracking area around the screen, x screen size; 0 = whole frame (zooms)")
    ap.add_argument("--smooth", type=int, default=2)
    ap.add_argument("--restart", nargs=9, type=float, action="append", metavar="N",
                    help="frame index then 8 corner numbers, where a generated move jumps; repeatable")
    ap.add_argument("--corners-file", help="use these per-frame corners (JSON list of 4x2) instead of tracking")
    ap.add_argument("--hblur", action="append", default=[], metavar="FRAME:PX",
                    help="extra sideways motion blur on a frame where the take jumps, e.g. 60:45; repeatable")
    ap.add_argument("--debug")
    a = ap.parse_args()

    W, H, fps = probe(a.take)
    frames = list(read_frames(a.take))
    restarts = {int(r[0]): r[1:] for r in (a.restart or [])}
    hblur = {int(x.split(':')[0]): int(x.split(':')[1]) for x in a.hblur}
    if a.corners_file:
        corners = [np.float32(c) for c in json.load(open(a.corners_file))]
    else:
        corners = track(frames, a.corners, a.grow, a.smooth, restarts)
    if not a.corners_file:
        json.dump([c.tolist() for c in corners], open(Path(a.out).with_suffix(".corners.json"), "w"))

    # content frames at the take's frame rate, starting at content-start
    cw, ch = 960, 720
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a.content_start), "-i", a.content, "-vf", f"fps={fps},scale={cw}:{ch}",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    content = np.frombuffer(raw, np.uint8).reshape(-1, ch, cw, 3)

    # the original screen's look on frame 0 sets exposure
    m0 = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(m0, corners[0].astype(np.int32), 255)
    vals = frames[0][m0 > 0].astype(np.float32)
    t_mean, t_std = float(vals.mean()), float(vals.std())

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                            "-i", "-", "-i", a.take, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "14",
                            "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy", a.out], stdin=subprocess.PIPE)
    dbg = None
    if a.debug:
        dbg = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W//2}x{H//2}",
                                "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "20", a.debug], stdin=subprocess.PIPE)
    src = np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]])
    for i, f in enumerate(frames):
        q = corners[i]
        qprev = corners[i - 1] if i and i not in restarts else q  # no blur across a jump
        ctr = q.mean(0)
        rim_q = ctr + (q - ctr) * (1 + a.rim)               # a dark rim slightly larger than the original screen
        pic_q = ctr + (q - ctr) * (1 - a.rim * 0.6)
        qw = float(np.linalg.norm(q[1] - q[0]))
        frame = f.astype(np.float32)
        if cv2.pointPolygonTest(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), tuple(map(float, ctr)), False) < 0 and \
                not any(0 <= x < W and 0 <= y < H for x, y in q):
            enc.stdin.write(f.tobytes()); continue
        img = crt(content[min(i, len(content) - 1)], qw, t_mean, t_std)
        # sub-frame motion blur: average the warp over five sub-steps between the previous and this frame
        acc = np.zeros((H, W, 3), np.float32); macc = np.zeros((H, W), np.float32)
        steps = int(np.clip(np.ceil(np.abs(q - qprev).max() / 3.0), 1, 48))  # one sub-step per ~3 px of travel
        for k in range(steps):
            t = (k + 1) / steps
            qq = qprev + (q - qprev) * t
            cc = qq.mean(0)
            pq = cc + (qq - cc) * (1 - a.rim * 0.6)
            M = cv2.getPerspectiveTransform(src, np.float32(pq))
            acc += cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_LINEAR)
            mk = np.zeros((H, W), np.float32); cv2.fillConvexPoly(mk, pq.astype(np.int32), 1.0)
            macc += mk
        acc /= steps; macc /= steps
        if i in hblur:  # the take itself smears sideways here (a jump), so smear the picture to match
            k = np.ones((1, hblur[i]), np.float32) / hblur[i]
            acc = cv2.filter2D(acc, -1, k); macc = cv2.filter2D(macc, -1, k)
        macc = cv2.GaussianBlur(macc, (0, 0), 1.0)
        rim = np.zeros((H, W), np.float32); cv2.fillConvexPoly(rim, rim_q.astype(np.int32), 1.0)
        rim = cv2.GaussianBlur(rim, (0, 0), 1.2)
        rim_col = np.float32([14, 13, 12])
        out = frame * (1 - rim[..., None]) + rim_col * rim[..., None]
        picture = acc / np.maximum(macc[..., None], 1e-3)
        out = out * (1 - macc[..., None]) + picture * macc[..., None]
        # keep the original screen's bright reflections
        hi = np.clip(frame - cv2.GaussianBlur(frame, (0, 0), 12), 0, None)
        out += hi * a.reflect * rim[..., None]
        o8 = np.clip(out, 0, 255).astype(np.uint8)
        enc.stdin.write(o8.tobytes())
        if dbg:
            d = o8.copy(); cv2.polylines(d, [q.astype(np.int32)], True, (0, 0, 255), 2)
            dbg.stdin.write(cv2.resize(d, (W // 2, H // 2)).tobytes())
    enc.stdin.close(); enc.wait()
    if dbg:
        dbg.stdin.close(); dbg.wait()
    print(a.out)


if __name__ == "__main__":
    main()
