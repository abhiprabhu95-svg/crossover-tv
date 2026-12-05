# Machgen: MiniMax H3 reference-to-video

Read from machgen.ai/docs on 2026-11-15. `scripts/machgen.py` wraps all of it.

- Base: `https://api.machgen.ai/api/v0`. Auth: `Authorization: Bearer $MACHGEN_API_KEY` (key looks like `MGA_<id>:<secret>`).
- Flow: `POST /generate` returns `task_id` at once; poll `GET /tasks/{id}` until `COMPLETED` or `FAILED`
  (`PENDING`, `RUNNING` before that); download `task_output.video` (`GET /assets/{id}`) with the same header.
- `GET /tasks/{id}/billing` after it finishes: cost in millionths of a dollar. Failed tasks are refunded.
- `POST /tasks/{id}/cancel` only works while `PENDING`.
- `GET /billing/account`: `balance_micros`, pending and running task counts.
- `GET /models?kind=video`: exact heights, ratios and durations the account may use.
- `POST /upload` (multipart `file=`) returns an `artifact_path`; use it as `"@input/<artifact_path>"` in a
  `src_*_urls` list. Public http(s) URLs also work and are checked for reachability at submit.

## R2V request

```json
{
  "model": "MiniMax-H3",
  "task_type": "R2V",
  "prompt": "... @image1 ... @video1 ... @audio1 ...",
  "video_config": {"duration_secs": 15, "height": 768, "aspect_ratio": "16:9", "fps": 24, "audio": true},
  "src_image_urls": ["..."],
  "src_video_urls": ["..."],
  "src_audio_urls": ["..."],
  "subject_to_image_ids": {"image1": [0]},
  "subject_to_video_ids": {"video1": [0]},
  "subject_to_audio_ids": {"audio1": [0]},
  "reference_video_operation": "reference"
}
```

- Once any subject is named, every unquoted `@handle` in the prompt must match one, or HTTP 400.
- Leave `enhance_prompt` at its default; turning it off badly hurts H3.
- `reference_video_start_secs` (one per video) reads a clip from an offset; the rest is what is seen and billed.
- `moderate` defaults to true.

## Limits

| Kind | Max | Per clip |
|---|---|---|
| Images | 9 | JPG, PNG, WebP, 50 MB |
| Videos | 3 | MP4 or MOV, 2-15 s each, 15 s combined, 50 MB |
| Audio | 3 | MP3 or WAV, 15 s combined |

- Heights: 480, 768, 1440. Ratios: 16:9, 9:16, 1:1, 4:3, 3:4, 21:9, or `adaptive` for R2V.
- Durations go to 30 s, but above 15 s the API takes image references only (found on the first run).
  Voice references need clips of 15 s or less.
- `num_frames` instead of `duration_secs` for odd lengths: 17n+5 frames at 24 fps (192 = 8.0 s, 362 = 15.08 s).

## Prices (per second)

| | 480p | 768p | 1440p |
|---|---|---|---|
| R2V, image references only, 1-15 s | $0.05 | $0.06 | $0.12 |
| R2V with reference video: output + reference-video seconds | $0.05 | $0.06 | $0.12 |
| Upscale 768p to 1440p: input + output seconds | | | $0.05 |

Worked example: 15 s clip with 12 s of video references is 27 billed seconds: $1.62 at 768p, $3.24 at 1440p.
Upscaling an approved 15 s take is 30 billed seconds: $1.50.

## Upscale an approved take

```json
{"model": "MiniMax-H3", "task_type": "UPSCALE", "prompt": "<original prompt>",
 "src_task_ids": ["<task_id>"], "video_config": {"height": 1440, "duration_secs": 1}}
```

Same clip back at 2K with its length and sound unchanged.

## Errors

400 bad body or outside the model's grid (the `detail` string says what), 401 bad key, 403 feature not
enabled, 429 slow down. A task that was accepted and then fails shows `FAILED` with `error_msg`.
