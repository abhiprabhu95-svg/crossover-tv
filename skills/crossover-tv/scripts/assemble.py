#!/usr/bin/env python
"""Join approved takes into one master. Run only when the director asks for an assembled cut.

  assemble.py edit.json

edit.json:
{
  "out": "final/episode.mp4", "size": [1920, 1080], "fps": 24,
  "target_lufs": -16,            dialogue loudness of the finished mix (optional)
  "true_peak_db": -1.5,          limiter ceiling (optional)
  "black_tail": 0.7,             seconds of black and silence after the last clip (optional)
  "caption_size": 0.042,         caption text height as a fraction of frame height (optional)
  "caption_font": "C:/.../Font.ttf",   optional; default is Inter SemiBold, then Helvetica
  "ambience": {"file": "audio/office.wav", "start": 12, "level_lufs": -40},     (optional bed under everything)
  "spots": [{"file": "audio/phone.wav", "in": 1.3, "dur": 2.8, "at": 9.3, "level_lufs": -41, "distant": true}],
                                 (optional single background sounds placed on the finished timeline)
  "video_look": {"scanlines": {"period_1080": 7.62, "amplitude": 3}, "noise": {"luma": 5, "chroma": 3}},
                                 (optional: the static line pattern and mild video noise measured on the director's Raavan cut)
  "clips": [
    {"file": "locked/01-intro.mp4", "in": 0, "out": 13.9, "gain_db": 0, "vf": "<per-clip colour filter from match_grade.py>",
     "speed": 1.1,               (optional: play this clip faster or slower; the voice keeps its pitch)
     "captions": [{"at": [1.25, 2.3], "text": "this is Samay"}]}
  ],
  "captions": [{"start": 0.3, "end": 1.1, "text": "..."}]      (optional, on the finished timeline)
}

A clip's own captions are timed against its source file and follow the clip wherever it sits in the cut;
they are trimmed to the part of the clip that is used. Caption style follows the director's Raavan cut: small
white sans on a black box, lower centre. The ambience bed stops with the picture at the cut to black.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# the director's caption font: Inter (or Helvetica). First one found is used unless edit.json names "caption_font".
FONTS = [Path("C:/Windows/Fonts/Inter-SemiBold.ttf"),
         Path.home() / "AppData/Local/Microsoft/Windows/Fonts/Inter-SemiBold.ttf",
         Path("/Library/Fonts/Inter-SemiBold.ttf"), Path.home() / "Library/Fonts/Inter-SemiBold.ttf",
         Path("/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf"), Path.home() / ".local/share/fonts/Inter-SemiBold.ttf",
         Path("/System/Library/Fonts/HelveticaNeue.ttc"), Path("/System/Library/Fonts/Helvetica.ttc"),
         Path.home() / "AppData/Local/Microsoft/Windows/Fonts/HelveticaNeueMedium.otf",
         Path("C:/Windows/Fonts/segoeuib.ttf"), Path("C:/Windows/Fonts/arialbd.ttf"),
         Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
AFMT = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"


def secs(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def loudness(args):
    """Integrated loudness (LUFS) of whatever the ffmpeg args produce on their last audio output."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-f", "null", "-"], capture_output=True, text=True)
    summary = p.stderr[p.stderr.rfind("Summary:"):] if "Summary:" in p.stderr else ""
    found = re.findall(r"I:\s+(-?[0-9.]+) LUFS", summary)
    if not found:
        sys.exit("could not measure loudness:\n" + p.stderr[-800:])
    return float(found[-1])


def main():
    edit_path = Path(sys.argv[1]).resolve()
    edit = json.loads(edit_path.read_text(encoding="utf-8"))
    base = edit_path.parent
    w, h = edit.get("size", [1920, 1080])
    fps = edit.get("fps", 24)
    tail = float(edit.get("black_tail", 0))
    out = (base / edit.get("out", "assembled.mp4")).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    inputs, vparts, aparts, caps = [], [], [], list(edit.get("captions", []))
    t = 0.0
    for i, c in enumerate(edit["clips"]):
        src = (base / c["file"]).resolve()
        start = float(c.get("in", 0))
        end = min(float(c.get("out", 1e9)), secs(src))
        speed = float(c.get("speed", 1.0))        # 1.1 = 10% faster; the voice keeps its pitch (atempo)
        if not 0.5 <= speed <= 2.0:
            sys.exit(f"speed {speed} on {src.name}: use a value between 0.5 and 2.0")
        dur = (end - start) / speed
        inputs += ["-i", str(src)]
        cvf = (c["vf"].strip(",") + ",") if c.get("vf") else ""
        vparts.append(f"[{i}:v]trim={start}:{end},setpts=(PTS-STARTPTS)/{speed},scale={w}:{h}:force_original_aspect_ratio=increase:"
                      f"flags=lanczos,crop={w}:{h},{cvf}fps={fps},setsar=1,format=yuv420p[v{i}]")
        aparts.append(f"[{i}:a]atrim={start}:{end},asetpts=PTS-STARTPTS,{'atempo=%.4f,' % speed if speed != 1 else ''}{AFMT},volume={float(c.get('gain_db', 0)):.2f}dB,"
                      f"afade=t=in:d=0.012,afade=t=out:st={max(0, dur - 0.012):.3f}:d=0.012[a{i}]")
        for cap in c.get("captions", []):
            s, e = cap["at"]
            if e <= start or s >= end:
                continue
            caps.append({"start": round(t + (max(s, start) - start) / speed, 3),
                         "end": round(t + (min(e, end) - start) / speed, 3),
                         "text": cap["text"]})
        t += dur
    n, total = len(edit["clips"]), t
    join = "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vj][dj]"
    core = ";".join(vparts + aparts) + ";" + join

    # dialogue level: measure the joined dialogue, then one static gain to the target
    master = 0.0
    if "target_lufs" in edit:
        measured = loudness([*inputs, "-filter_complex", core + ";[vj]nullsink;[dj]ebur128[m]", "-map", "[m]"])
        if measured < -45:
            sys.exit(f"dialogue measured {measured} LUFS, which is not believable; not applying a gain")
        master = float(edit["target_lufs"]) - measured
        print(f"dialogue measured {measured:.1f} LUFS, master gain {master:+.1f} dB")

    graph = core + f";[dj]volume={master:.2f}dB[dg]"
    layers = ["[dg]"]
    k = n                                   # next ffmpeg input index
    amb = edit.get("ambience")
    if amb:
        amb_file = (base / amb["file"]).resolve()
        amb_start = float(amb.get("start", 0))
        amb_level = loudness(["-ss", str(amb_start), "-t", str(total), "-i", str(amb_file), "-af", "ebur128"])
        amb_gain = float(amb.get("level_lufs", -40)) - amb_level
        print(f"ambience measured {amb_level:.1f} LUFS, gain {amb_gain:+.1f} dB")
        inputs += ["-stream_loop", "-1", "-ss", str(amb_start), "-i", str(amb_file)]
        graph += (f";[{k}:a]{AFMT},atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={amb_gain:.2f}dB,"
                  f"afade=t=in:d={float(amb.get('fade_in', 0.3))},afade=t=out:st={max(0, total - 0.04):.3f}:d=0.04[amb]")
        layers.append("[amb]")
        k += 1
    # spot sounds: single background events (a phone in another room, a printer) placed on the timeline
    for j, sp in enumerate(edit.get("spots", [])):
        f = (base / sp["file"]).resolve()
        s_in, dur, at = float(sp.get("in", 0)), float(sp["dur"]), float(sp["at"])
        dur = min(dur, max(0.1, total - at))                 # never run past the cut to black
        level = loudness(["-ss", str(s_in), "-t", str(dur), "-i", str(f), "-af", "ebur128"])
        gain = float(sp.get("level_lufs", -42)) - level
        fi, fo = float(sp.get("fade_in", 0.15)), float(sp.get("fade_out", 0.5))
        far = "highpass=f=220,lowpass=f=3200," if sp.get("distant") else ""
        print(f"spot {f.name} at {at:.1f}s: measured {level:.1f} LUFS, gain {gain:+.1f} dB")
        inputs += ["-ss", str(s_in), "-t", str(dur), "-i", str(f)]
        graph += (f";[{k}:a]{AFMT},{far}volume={gain:.2f}dB,afade=t=in:d={fi},"
                  f"afade=t=out:st={max(0, dur - fo):.3f}:d={fo},adelay={int(at * 1000)}:all=1[sp{j}]")
        layers.append(f"[sp{j}]")
        k += 1
    if len(layers) > 1:
        graph += ";" + "".join(layers) + f"amix=inputs={len(layers)}:duration=first:normalize=0[mx]"
    else:
        graph += ";[dg]anull[mx]"
    ceiling = 10 ** (float(edit.get("true_peak_db", -1.5)) / 20)
    graph += f";[mx]apad=pad_dur={tail},alimiter=limit={ceiling:.4f}:level=false:attack=3:release=60[ao]"

    work = Path(tempfile.mkdtemp(prefix="crossover-"))
    vchain = [f"tpad=stop_mode=add:stop_duration={tail}:color=black"] if tail else []
    if caps:
        font = Path(edit["caption_font"]) if edit.get("caption_font") else next(f for f in FONTS if f.exists())
        print("caption font:", font.name)
        shutil.copy(font, work / "font.ttf")
        size = round(h * float(edit.get("caption_size", 0.042)))
        for ci, cap in enumerate(caps):          # not k: k is the running ffmpeg input index
            (work / f"cap{ci:03d}.txt").write_text(cap["text"], encoding="utf-8")
            vchain.append(
                f"drawtext=fontfile=font.ttf:textfile=cap{ci:03d}.txt:fontsize={size}:fontcolor=white:"
                f"box=1:boxcolor=black@1:boxborderw={round(size * 0.32)}:x=(w-text_w)/2:y=h*0.868-text_h/2:"
                f"enable='between(t,{cap['start']},{cap['end']})'")
    vsrc = "[vj]"
    look = edit.get("video_look") or {}
    if look.get("scanlines"):
        from PIL import Image
        import numpy as np
        sl = look["scanlines"]
        period = float(sl.get("period_1080", 7.62)) * h / 1080.0
        amp = float(sl.get("amplitude", 3.0))
        rows = 128 + amp * np.sin(2 * np.pi * np.arange(h) / period)
        img = np.repeat(np.clip(np.round(rows), 0, 255).astype(np.uint8)[:, None], w, axis=1)
        Image.fromarray(img, "L").convert("RGB").save(work / "lines.png")
        inputs += ["-loop", "1", "-framerate", str(fps), "-i", str(work / "lines.png")]
        graph += f";[vj]format=gbrp[vg];[{k}:v]format=gbrp[ln];[vg][ln]blend=all_mode=overlay:shortest=1,format=yuv420p[vsl]"
        vsrc = "[vsl]"
        k += 1
    pre = []
    if look.get("noise"):
        nz = look["noise"]
        l, c = int(nz.get("luma", 5)), int(nz.get("chroma", 3))
        pre.append(f"noise=c0s={l}:c0f=t+u:c1s={c}:c1f=t+u:c2s={c}:c2f=t+u")
    chain = pre + vchain
    graph += ";" + vsrc + (",".join(chain) if chain else "null") + "[vo]"
    (work / "graph.txt").write_text(graph, encoding="utf-8")

    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                    "-filter_complex_script", "graph.txt", "-map", "[vo]", "-map", "[ao]",
                    "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", str(out)], check=True, cwd=work)
    shutil.rmtree(work, ignore_errors=True)
    (out.with_suffix(".captions.json")).write_text(json.dumps(caps, indent=2, ensure_ascii=False), encoding="utf-8")
    print(out, f"{secs(out):.2f}s")


if __name__ == "__main__":
    main()
