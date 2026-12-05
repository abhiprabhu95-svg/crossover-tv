#!/usr/bin/env python
"""Reference prep for the crossover skill.

  refs.py fetch <url> --start 71 --end 82 -o sources/yash.mp4     download one section of a video
  refs.py sheet <video> [--every 1] [--start 0 --end 30]          timestamped grid for picking frames
  refs.py still <video> <second> <out.jpg> [--crop iw*0.52:ih:iw*0.48:0]
  refs.py clip  <video> <start> <seconds> <out.mp4> [--mute]      768-wide 24 fps clip + matching .mp3
  refs.py build <recipe.json> [--only michael] [--force]         fetch and cut a whole cast into the library

The library is <home>/_library, where <home> is the CROSSOVER_HOME environment variable or ~/Videos/crossover.
"""
import argparse
import io
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

HOME = Path(os.environ.get("CROSSOVER_HOME", Path.home() / "Videos" / "crossover"))


def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def secs(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def ytdlp():
    """Command that runs yt-dlp. On Windows it can be a Python zipapp behind a .bat shim: run the zipapp
    directly so URLs are not re-parsed by cmd."""
    import importlib.util
    import shutil
    found = shutil.which("yt-dlp")
    if not found:
        if importlib.util.find_spec("yt_dlp"):
            return [sys.executable, "-m", "yt_dlp"]
        sys.exit("yt-dlp is not installed: pip install yt-dlp (see README.md)")
    p = Path(found)
    if p.suffix.lower() in (".bat", ".cmd") and p.with_suffix("").exists():
        return [sys.executable, str(p.with_suffix(""))]
    return [found]


def cmd_fetch(a):
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    # prefer H.264 + AAC: AV1 sections came out as black frames with some ffmpeg builds
    cmd = ytdlp() + ["-f", "bv*[height<=1080]+ba/b[height<=1080]/b", "-S", "vcodec:h264,acodec:m4a",
                     "--merge-output-format", "mp4",
                     "--no-playlist", "-o", str(out)]
    if a.start is not None and a.end is not None:
        cmd += ["--download-sections", f"*{a.start}-{a.end}", "--force-keyframes-at-cuts"]
    subprocess.run(cmd + [a.url], check=True)
    print(out, f"{secs(out):.2f}s")


def cmd_sheet(a):
    from PIL import Image, ImageDraw
    src = Path(a.video)
    end = a.end if a.end is not None else secs(src)
    times, t = [], a.start
    while t < end and len(times) < 48:
        times.append(round(t, 2))
        t += a.every
    cols, w, h = 4, 360, 232
    sheet = Image.new("RGB", (cols * w, math.ceil(len(times) / cols) * h), (25, 25, 25))
    draw = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", str(src), "-frames:v", "1",
                            "-vf", f"scale={w}:-1", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True)
        if not p.stdout:
            continue
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(Image.open(io.BytesIO(p.stdout)).convert("RGB"), (x, y))
        draw.text((x + 6, y + h - 22), f"{t:.2f}s", fill="white")
    out = Path(a.out) if a.out else src.with_name(src.stem + "-sheet.jpg")
    sheet.save(out, quality=88)
    print(out)


def cmd_still(a):
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    args = ["-ss", a.second, "-i", a.video, "-frames:v", "1", "-q:v", "2"]
    if a.crop:
        args += ["-vf", "crop=" + a.crop]
    ff(*args, out)
    print(out)


def cmd_clip(a):
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not 2 <= a.seconds <= 15:
        sys.exit("reference clips must be 2-15 s (4-6 s is the sweet spot: reference seconds are billed)")
    vf = (f"crop={a.crop}," if a.crop else "") + "scale=768:-2"
    args = ["-ss", a.start, "-i", a.video, "-t", a.seconds, "-vf", vf, "-r", "24",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p"]
    if a.mute:
        args += ["-an"]
    else:
        # lift quiet dialogue so the voice reference peaks near -3 dBFS (level only, no processing)
        p = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(a.start), "-i", str(a.video), "-t", str(a.seconds),
                            "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"max_volume: (-?[0-9.]+) dB", p.stderr)
        gain = max(0.0, min(20.0, -3.0 - float(m.group(1)))) if m else 0.0
        args += ["-af", f"volume={gain:.1f}dB", "-c:a", "aac", "-b:a", "192k"]
    ff(*args, "-movflags", "+faststart", out)
    print(out, f"{secs(out):.2f}s")
    if not a.mute:
        mp3 = out.with_suffix(".mp3")
        ff("-i", out, "-vn", "-c:a", "libmp3lame", "-q:a", "2", mp3)
        print(mp3, f"{secs(mp3):.2f}s")


def cmd_build(a):
    """Fetch only the seconds a recipe lists and cut them into <home>/_library/<library>/<character>/."""
    import urllib.request
    ns = argparse.Namespace
    recipe = json.loads(Path(a.recipe).read_text(encoding="utf-8"))
    lib = HOME / "_library" / recipe["library"]
    sources = HOME / "_library" / "_sources"
    made, failed = 0, []
    for character, items in recipe["characters"].items():
        if a.only and character not in a.only:
            continue
        folder = lib / character
        folder.mkdir(parents=True, exist_ok=True)
        notes = {}
        for it in items:
            out = folder / it["out"]
            notes[it["out"]] = {k: v for k, v in it.items() if k not in ("out", "kind")}
            if out.exists() and not a.force:
                print("have", out)
                continue
            try:
                if it["kind"] == "image":
                    req = urllib.request.Request(it["url"], headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=60) as r:
                        out.write_bytes(r.read())
                    print(out)
                else:
                    start = float(it["at"] if it["kind"] == "still" else it["start"])
                    length = 0.0 if it["kind"] == "still" else float(it["seconds"])
                    s0, s1 = max(0.0, start - 1.5), start + length + 1.5
                    vid = re.sub(r"[^A-Za-z0-9_-]", "", it["url"].split("v=")[-1])[:24] or "source"
                    section = sources / f"{vid}-{s0:.1f}-{s1:.1f}.mp4"
                    if not section.exists():
                        cmd_fetch(ns(url=it["url"], start=s0, end=s1, out=str(section)))
                    offset = start - s0
                    if it["kind"] == "still":
                        cmd_still(ns(video=str(section), second=f"{offset:.3f}", out=str(out), crop=it.get("crop")))
                    else:
                        cmd_clip(ns(video=str(section), start=f"{offset:.3f}", seconds=length, out=str(out),
                                    mute=bool(it.get("mute")), crop=it.get("crop")))
                made += 1
            except (subprocess.CalledProcessError, OSError, ValueError) as e:
                failed.append(f"{character}/{it['out']}: {e}")
                print("FAILED", character, it["out"], e)
        (folder / "source.json").write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nlibrary: {lib}\n{made} file(s) made, {len(failed)} failed")
    if failed:
        print("A failed item usually means the source video moved or was taken down: find another clip of the same\n"
              "kind (one person on screen, already talking) and change its url and times in the recipe.")
        sys.exit(1)
    print("Look at each look.jpg and play each voice clip before the first prompt: one person, the right person.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("build"); s.add_argument("recipe"); s.add_argument("--only", nargs="*")
    s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_build)
    s = sub.add_parser("fetch"); s.add_argument("url"); s.add_argument("--start", type=float); s.add_argument("--end", type=float)
    s.add_argument("-o", "--out", required=True); s.set_defaults(fn=cmd_fetch)
    s = sub.add_parser("sheet"); s.add_argument("video"); s.add_argument("--every", type=float, default=1.0)
    s.add_argument("--start", type=float, default=0.0); s.add_argument("--end", type=float); s.add_argument("-o", "--out")
    s.set_defaults(fn=cmd_sheet)
    s = sub.add_parser("still"); s.add_argument("video"); s.add_argument("second"); s.add_argument("out"); s.add_argument("--crop")
    s.set_defaults(fn=cmd_still)
    s = sub.add_parser("clip"); s.add_argument("video"); s.add_argument("start"); s.add_argument("seconds", type=float)
    s.add_argument("out"); s.add_argument("--mute", action="store_true"); s.add_argument("--crop")
    s.set_defaults(fn=cmd_clip)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
