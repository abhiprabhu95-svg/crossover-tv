#!/usr/bin/env python
"""Machgen client for the crossover skill: MiniMax H3 reference-to-video.

  machgen.py balance
  machgen.py models
  machgen.py check   scene.json            validate tags, limits and lengths; price it. Spends nothing.
  machgen.py submit  scene.json --go       upload local references, submit, write receipt.json
  machgen.py wait    receipt.json -o take.mp4
  machgen.py upscale receipt.json --go     approved 768p take to 2K (1440p)

The key is read from the MACHGEN_API_KEY environment variable and never written anywhere.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

API = "https://api.machgen.ai/api/v0"
MODEL = "MiniMax-H3"
RATE = {480: 0.05, 768: 0.06, 1440: 0.12}   # $/s for R2V; reference-video seconds are billed too
UPSCALE_RATE = 0.05                          # $/s on input + output seconds
MAX_REFS = {"image": 9, "video": 3, "audio": 3}
TAG = re.compile(r'(?<!")@(image|video|audio)(\d+)\b')
HOME = Path(os.environ.get("CROSSOVER_HOME", Path.home() / "Videos" / "crossover"))
UPLOAD_CACHE = HOME / "_library" / ".machgen-uploads.json"


def die(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def api_key():
    key = os.environ.get("MACHGEN_API_KEY")
    if not key and os.name == "nt":
        # a key saved with `setx` is not visible to processes that were already running
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                key = winreg.QueryValueEx(k, "MACHGEN_API_KEY")[0]
        except OSError:
            key = None
    if not key:
        die("MACHGEN_API_KEY is not set. Create a key at machgen.ai > Profile > API Keys, then run\n"
            '       setx MACHGEN_API_KEY "MGA_...:..."   in your own terminal.')
    return key.strip()


def auth_for(url):
    """The key goes to Machgen over https and nowhere else: finished videos can sit on another company's server."""
    u = urlsplit(url)
    host = (u.hostname or "").lower()
    ours = u.scheme == "https" and (host == "machgen.ai" or host.endswith(".machgen.ai"))
    return {"Authorization": "Bearer " + api_key()} if ours else {}


def call(method, path, **kw):
    import requests
    headers = kw.pop("headers", {})
    url = path if path.startswith("http") else API + path
    headers.update(auth_for(url))
    r = requests.request(method, url, headers=headers, timeout=kw.pop("timeout", 120), **kw)
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        die(f"{method} {path} -> HTTP {r.status_code}: {detail}")
    return r


def media_secs(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        die(f"cannot read the length of {path}")


def load_scene(scene_path):
    scene_path = Path(scene_path).resolve()
    scene = json.loads(scene_path.read_text(encoding="utf-8"))
    base = scene_path.parent
    prompt = scene.get("prompt") or (base / scene["prompt_file"]).read_text(encoding="utf-8").strip()
    refs = {}
    for tag, value in scene.get("refs", {}).items():
        m = re.fullmatch(r"(image|video|audio)(\d+)", tag)
        if not m:
            die(f'bad reference name "{tag}": use image1, video1, audio1 ...')
        is_url = value.startswith(("http://", "https://", "@input/"))
        refs[tag] = {"kind": m.group(1), "n": int(m.group(2)), "value": value,
                     "path": None if is_url else (base / value).resolve()}
    return scene_path, scene, prompt, refs


def check(scene_path, quiet=False):
    scene_path, scene, prompt, refs = load_scene(scene_path)
    problems, notes = [], []
    dur = int(scene.get("duration_secs", 15))
    height = int(scene.get("height", 768))

    used = {f"{k}{n}" for k, n in TAG.findall(prompt)}
    for t in sorted(used - set(refs)):
        problems.append(f"@{t} is in the prompt but has no reference")
    for t in sorted(set(refs) - used):
        problems.append(f"{t} is attached but the prompt never gives it a job")
    stray = set(re.findall(r'(?<!")@([A-Za-z_]\w*)', prompt)) - used
    if stray:
        problems.append("unknown @handles in the prompt (quote them or remove them): " + ", ".join(sorted(stray)))

    ordered = {}
    for kind in ("image", "video", "audio"):
        items = sorted((r for r in refs.values() if r["kind"] == kind), key=lambda r: r["n"])
        ordered[kind] = items
        if [r["n"] for r in items] != list(range(1, len(items) + 1)):
            problems.append(f"{kind} references must be numbered 1..{len(items)} with no gaps")
        if len(items) > MAX_REFS[kind]:
            problems.append(f"{len(items)} {kind} references; the limit is {MAX_REFS[kind]}")
        for r in items:
            if r["path"] is not None and not r["path"].exists():
                problems.append(f"{kind}{r['n']}: file not found: {r['path']}")
    if not ordered["image"] and not ordered["video"]:
        problems.append("at least one image or video reference is required")

    ref_secs = {"video": 0.0, "audio": 0.0}
    unknown_lengths = False
    for kind in ("video", "audio"):
        for r in ordered[kind]:
            if r["path"] is None:
                unknown_lengths = True
                continue
            if not r["path"].exists():
                continue
            s = media_secs(r["path"])
            ref_secs[kind] += s
            if kind == "video" and not 2 <= s <= 15:
                problems.append(f"video{r['n']} is {s:.1f}s; reference videos must be 2-15s")
    if ref_secs["video"] > 15.05:
        problems.append(f"reference videos total {ref_secs['video']:.1f}s; the limit is 15s combined")
    if ref_secs["audio"] > 15.05:
        problems.append(f"reference audio totals {ref_secs['audio']:.1f}s; the limit is 15s combined")
    if dur > 15 and (ordered["video"] or ordered["audio"]):
        problems.append("clips over 15s accept image references only; make 15s parts to keep voices")
    if height not in RATE:
        problems.append(f"height {height} is not offered; use 480, 768 or 1440")
    if len(prompt) > 60000:
        problems.append(f"prompt is {len(prompt)} characters")

    said = re.findall(r'says? exactly:?\s*\n?\s*"([^"]+)"', prompt, flags=re.I) or \
        re.findall(r'(?:speaks|replies|asks)[^".]{0,60}exactly:?\s*\n?\s*"([^"]+)"', prompt, flags=re.I)
    quoted = re.findall(r'exactly:?\s*\n?\s*"([^"]+)"', prompt, flags=re.I)
    words = sum(len(q.split()) for q in (quoted or said))
    if words:
        notes.append(f"{words} spoken words in {dur}s ({words / dur:.1f}/s over the whole clip; keep the total near 22-28 for 15s)")
        if words > dur * 2:
            if scene.get("allow_dense_speech"):
                notes.append(f"{words} spoken words in {dur}s is over the 2 words/s guide; allowed by allow_dense_speech")
            else:
                problems.append(f"{words} spoken words is too many for {dur}s "
                                '(set "allow_dense_speech": true in the scene file for a fast, clipped delivery)')

    billed = dur + ref_secs["video"]
    cost = billed * RATE.get(height, 0)
    if unknown_lengths:
        notes.append("some references are URLs, so their seconds are not in the estimate")
    summary = {
        "scene": str(scene_path), "duration_secs": dur, "height": height,
        "aspect_ratio": scene.get("aspect_ratio", "16:9"),
        "refs": {k: len(v) for k, v in ordered.items()},
        "reference_video_secs": round(ref_secs["video"], 2),
        "reference_audio_secs": round(ref_secs["audio"], 2),
        "prompt_chars": len(prompt), "billed_secs": round(billed, 1),
        "estimated_cost_usd": round(cost, 2), "notes": notes, "problems": problems,
    }
    if not quiet:
        print(json.dumps(summary, indent=2))
        print("\nOK to submit." if not problems else f"\n{len(problems)} problem(s). Fix before submitting.")
    return scene_path, scene, prompt, ordered, summary


def upload(path, force=False):
    cache = json.loads(UPLOAD_CACHE.read_text(encoding="utf-8")) if UPLOAD_CACHE.exists() else {}
    digest = hashlib.sha1(path.read_bytes()).hexdigest()
    if digest in cache and not force:
        return cache[digest]
    with path.open("rb") as fh:
        r = call("POST", "/upload", files={"file": (path.name, fh)}, timeout=600)
    body = r.json()
    artifact = body.get("artifact_path") or body.get("path")
    if not artifact:
        die(f"upload of {path.name} returned no artifact_path: {body}")
    cache[digest] = "@input/" + artifact
    UPLOAD_CACHE.parent.mkdir(parents=True, exist_ok=True)
    UPLOAD_CACHE.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    print(f"uploaded {path.name}")
    return cache[digest]


def cmd_submit(a):
    scene_path, scene, prompt, ordered, summary = check(a.scene, quiet=True)
    print(json.dumps(summary, indent=2))
    if summary["problems"]:
        die("fix the problems above first")
    if not a.go:
        print("\nDry run. Nothing uploaded or submitted. Add --go after the director approves the cost.")
        return
    payload = {
        "model": MODEL, "task_type": "R2V", "prompt": prompt,
        "video_config": {"duration_secs": summary["duration_secs"], "height": summary["height"],
                         "aspect_ratio": summary["aspect_ratio"], "fps": 24, "audio": True},
        "reference_video_operation": "reference",
    }
    if "seed" in scene:
        payload["seed"] = scene["seed"]
    for kind in ("image", "video", "audio"):
        if not ordered[kind]:
            continue
        payload[f"src_{kind}_urls"] = [r["value"] if r["path"] is None else upload(r["path"], a.reupload)
                                       for r in ordered[kind]]
        payload[f"subject_to_{kind}_ids"] = {f"{kind}{r['n']}": [i] for i, r in enumerate(ordered[kind])}
    if not ordered["video"]:
        payload.pop("reference_video_operation")
    r = call("POST", "/generate", json=payload)
    task_id = r.json()["task_id"]
    out = scene_path.parent / (a.receipt or "receipt.json")
    n = 1
    while out.exists():
        n += 1
        out = scene_path.parent / f"receipt-{n:02d}.json"
    out.write_text(json.dumps({"task_id": task_id, "submitted": time.strftime("%Y-%m-%d %H:%M:%S"),
                               "scene": scene_path.name, "estimated_cost_usd": summary["estimated_cost_usd"],
                               "request": payload}, indent=2), encoding="utf-8")
    print(f"\nsubmitted {task_id}\nreceipt: {out}")


def task_id_of(arg):
    p = Path(arg)
    return json.loads(p.read_text(encoding="utf-8"))["task_id"] if p.exists() else arg


def cmd_wait(a):
    import requests
    task_id = task_id_of(a.task)
    deadline = time.time() + a.timeout * 60
    last = None
    while True:
        st = call("GET", f"/tasks/{task_id}").json()
        if st["status"] != last:
            last = st["status"]
            print(time.strftime("%H:%M:%S"), last, flush=True)
        if last in ("COMPLETED", "FAILED"):
            break
        if time.time() > deadline:
            die(f"still {last} after {a.timeout} min; run wait again later")
        time.sleep(15)
    if last == "FAILED":
        die("task failed: " + str(st.get("error_msg")))
    url = (st.get("task_output") or {}).get("video")
    out = Path(a.out or f"{task_id}.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers=auth_for(url), stream=True, timeout=600) as r:
        r.raise_for_status()
        with out.open("wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)
    bill = call("GET", f"/tasks/{task_id}/billing").json()
    meta = st.get("metadata") or {}
    print(json.dumps({"file": str(out), "width": meta.get("width"), "height": meta.get("height"),
                      "duration_secs": meta.get("duration_secs"),
                      "cost_usd": bill.get("net_cost_micros", 0) / 1e6}, indent=2))


def cmd_upscale(a):
    task_id = task_id_of(a.task)
    st = call("GET", f"/tasks/{task_id}").json()
    meta = st.get("metadata") or {}
    secs = float(meta.get("duration_secs") or 15)
    print(f"upscale {task_id} ({secs:.1f}s) to 1440p, about ${secs * 2 * UPSCALE_RATE:.2f}")
    if not a.go:
        print("Dry run. Add --go after the director approves the cost.")
        return
    r = call("POST", "/generate", json={"model": MODEL, "task_type": "UPSCALE", "prompt": meta.get("prompt", ""),
                                        "src_task_ids": [task_id],
                                        "video_config": {"height": 1440, "duration_secs": 1}})
    print("submitted", r.json()["task_id"], "- now run: machgen.py wait <that id> -o <file>")


def cmd_balance(a):
    b = call("GET", "/billing/account").json()
    print(json.dumps({"balance_usd": b["balance_micros"] / 1e6, "pending_tasks": b.get("pending_tasks"),
                      "running_tasks": b.get("running_tasks")}, indent=2))


def cmd_models(a):
    for m in call("GET", "/models?kind=video").json().get("models", []):
        if m["model"].startswith("MiniMax-H3"):
            for s in m.get("surfaces", []):
                print(m["model"], s.get("task_type"), "heights", s.get("heights"),
                      "durations", (s.get("durations") or [None])[-1], "max")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("balance").set_defaults(fn=cmd_balance)
    sub.add_parser("models").set_defaults(fn=cmd_models)
    s = sub.add_parser("check"); s.add_argument("scene"); s.set_defaults(fn=lambda a: check(a.scene))
    s = sub.add_parser("submit"); s.add_argument("scene"); s.add_argument("--go", action="store_true")
    s.add_argument("--reupload", action="store_true"); s.add_argument("--receipt"); s.set_defaults(fn=cmd_submit)
    s = sub.add_parser("wait"); s.add_argument("task"); s.add_argument("-o", "--out")
    s.add_argument("--timeout", type=int, default=45); s.set_defaults(fn=cmd_wait)
    s = sub.add_parser("upscale"); s.add_argument("task"); s.add_argument("--go", action="store_true")
    s.set_defaults(fn=cmd_upscale)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
