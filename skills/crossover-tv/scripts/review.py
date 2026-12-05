#!/usr/bin/env python
"""Review a generated take: probe, contact sheet, cut count, transcript against the approved lines.

  review.py takes/take-01.mp4 [--expect lines.txt] [--shots 3]

lines.txt holds one approved line per row, optionally "Name: line". Output goes to review/ beside the take:
<take>-sheet.jpg and <take>-report.json (with word timings for cutting and captions).
"""
import argparse
import io
import json
import re
import subprocess
import sys
from pathlib import Path


def norm(text):
    """Words of a line, lower-cased, punctuation stripped. Works for any script, not only Latin."""
    import unicodedata
    text = text.lower().replace("’", "'")
    nums = {"10": "ten", "1": "one", "2": "two", "3": "three", "5": "five"}
    words = []
    for raw in text.split():
        w = "".join(ch for ch in raw if ch == "'" or not unicodedata.category(ch).startswith(("P", "S")))
        if w:
            words.append(nums.get(w, w))
    return words


def same(a, b):
    """Exact for Latin words; close enough for other scripts, where Whisper spells the same word several ways."""
    if a == b:
        return True
    if a.isascii() and b.isascii():
        return False
    from difflib import SequenceMatcher
    return SequenceMatcher(None, a, b).ratio() >= 0.6


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True)
    info = json.loads(out.stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    return {"duration": float(info["format"]["duration"]), "width": v["width"], "height": v["height"],
            "fps": v["r_frame_rate"], "has_audio": any(s["codec_type"] == "audio" for s in info["streams"])}


def cuts(video):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "select='gt(scene,0.30)',showinfo",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [round(float(t), 2) for t in re.findall(r"pts_time:([0-9.]+)", p.stderr)]


def sheet(video, duration, out):
    from PIL import Image, ImageDraw
    n = 12 if duration <= 16 else 16
    times = [round(duration * (i + 0.5) / n, 2) for i in range(n)]
    w, h = 480, 298
    img = Image.new("RGB", (4 * w, (n // 4) * h), (25, 25, 25))
    draw = ImageDraw.Draw(img)
    for i, t in enumerate(times):
        p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                            "-vf", f"scale={w}:-1", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True)
        if not p.stdout:
            continue
        x, y = (i % 4) * w, (i // 4) * h
        img.paste(Image.open(io.BytesIO(p.stdout)).convert("RGB"), (x, y))
        draw.text((x + 6, y + h - 22), f"{t:.1f}s", fill="white")
    img.save(out, quality=88)


def transcribe(video, lang="en"):
    from faster_whisper import WhisperModel
    model = WhisperModel("small.en" if lang == "en" else "small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(video), language=lang, beam_size=5, word_timestamps=True, vad_filter=True)
    words = []
    for s in segments:
        for w in s.words or []:
            words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    return words


def match(line, words):
    """Find the approved line in the transcript; return coverage and its start and end times."""
    target = norm(line)
    heard = [(norm(w["w"]) or [""])[0] for w in words]
    best = (0, None, None)
    for i in range(len(heard)):
        j, hit, first, last = i, 0, None, None
        for t in target:
            for k in range(j, min(j + 3, len(heard))):
                if same(heard[k], t):
                    hit += 1
                    first = k if first is None else first
                    last, j = k, k + 1
                    break
        if hit > best[0]:
            best = (hit, first, last)
    hit, first, last = best
    cover = hit / max(1, len(target))
    return {"line": line, "coverage": round(cover, 2),
            "start": words[first]["start"] if first is not None else None,
            "end": words[last]["end"] if last is not None else None,
            "verdict": "ok" if cover >= 0.9 else "partial" if cover >= 0.5 else "missing"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video")
    p.add_argument("--expect")
    p.add_argument("--shots", type=int)
    p.add_argument("--no-transcript", action="store_true")
    p.add_argument("--lang", default="en", help="spoken language of the take (Whisper code: en, hi, es ...)")
    a = p.parse_args()

    video = Path(a.video).resolve()
    out_dir = video.parent / "review"
    out_dir.mkdir(exist_ok=True)
    report = {"file": str(video), **probe(video)}
    report["cuts_at"] = cuts(video)
    report["shots_found"] = len(report["cuts_at"]) + 1
    if a.shots:
        report["shots_expected"] = a.shots
        report["shots_verdict"] = "ok" if report["shots_found"] == a.shots else "check the sheet"
    sheet_path = out_dir / f"{video.stem}-sheet.jpg"
    sheet(video, report["duration"], sheet_path)
    report["contact_sheet"] = str(sheet_path)

    if report["has_audio"] and not a.no_transcript:
        words = transcribe(video, a.lang)
        report["heard"] = " ".join(w["w"] for w in words)
        report["words"] = words
        if a.expect:
            lines = [re.sub(r"^[A-Za-z .']{1,24}:\s*", "", l.strip()).strip('"“”')
                     for l in Path(a.expect).read_text(encoding="utf-8").splitlines() if l.strip()]
            report["lines"] = [match(l, words) for l in lines]

    (out_dir / f"{video.stem}-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    brief = {k: v for k, v in report.items() if k != "words"}
    print(json.dumps(brief, indent=2))
    sys.stdout.flush()


if __name__ == "__main__":
    main()
