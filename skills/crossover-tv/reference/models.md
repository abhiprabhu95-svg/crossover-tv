# Models: which one for which clip

Pick by **capability**, then by the tested notes below. Any provider works if it offers the capability; the
names here are the ones this method was proven on. Prices and limits were read in late 2026 and change: check the
provider before quoting, and always quote before spending.

## Capabilities the method needs

| Capability | What it gives | Used for |
|---|---|---|
| **Start-frame image-to-video** | the plate is frame 1; room, framing and gaze hold exactly | regulars with described voices, silent reactions, freezes, in-camera crash zooms |
| **Reference-to-video with audio references** | face, manner and the real voice from short clips | the guest's lines; any character whose real voice matters |
| **Image generation with multiple references** | plates and covers from real-face sheets and a room still | every plate and every cover |
| **Image edit ("keep this, change one thing")** | wardrobe, blinds, a pose, a gaze, without redrawing the rest | plate variants (from real references, never chained) |
| **Optional:** vocal separation, speech-to-text, face analysis | cleaning takes, checking words, measuring gaze | review |

If a provider lacks voice references, describe the voice in plain words, say so when showing the take, and offer a
voice-change pass from the real clip at assembly.

## Tested models: picking per clip

| The clip needs | Use | Why |
|---|---|---|
| The guest's real voice, one speaker | **MAGI-2 reference mode** or **MiniMax H3** | Both take voice references. MAGI-2 also held plates and delivered lines on time. |
| A show regular on a locked plate, voice described | **MAGI-2 start frame** | The plate IS the first frame: room, framing and gaze hold exactly. |
| A silent reaction, a freeze, a hold, an in-camera crash zoom | **MAGI-2 start frame** | Cheap, exact plate, the zoom lands cleanly. |
| A guest's signature delivery the others cannot carry | **MiniMax H3** with a real clip of that delivery | H3 copied a talk-show voice that MAGI-2 and an older interview clip did not. |
| Liveliest acting and sharpest picture, voice invented | **Kling 4.0** (start frame) | Lively performance; lip sync can be loose and it adds faint music. |

A default that has worked: **MAGI-2 for everything, MiniMax H3 only where a voice will not land.** Decide per
project with the user and write the decision in the scene map. Credits below are Higgsfield credits; dollars
are Machgen.

### MAGI-2 (Higgsfield `magi_2`)

- 1080p, about 2.5 credits a second, audio generated in the clip.
- **Start-frame mode** (`start_image` = the plate): cannot take any other reference. Voice comes from the prompt
  only, so write it as a plain description ("nasal, clipped, deadly serious American delivery").
- **Reference mode** (no start image): `image_references` with the plate FIRST as @image1 ("the exact frame this
  shot must match from its first frame"), then the face sheet; `video_references` (2-30 s) and `audio_references`
  (2-30 s) carry the real voice and manner. Renders take longer (about 10-15 minutes against 5).
- Does an in-camera crash zoom cleanly when it is a timed beat.
- Frames a little wider than the plate sometimes; holds the room and wardrobe.
- Invents things at the frame edge: a dark foreground shoulder appeared twice when the prompt said the listener
  "stands at the counter just left of the camera". Fix: "someone behind the camera, completely out of the shot"
  plus "the left edge shows only <what the plate shows> down to the counter".
- Inserts small pauses no prompt removes; plan the cut around them.
- A past generation's job id works directly as an image reference: no re-upload.

### MiniMax H3 (Machgen API, or Higgsfield `minimax_h3`)

- Reference-to-video: up to 9 images, 3 videos (2-15 s each, 15 s combined), 3 audio (15 s combined). So at most
  three voiced characters per clip, and never more than 15 s per generation.
- Machgen bills output seconds plus reference-video seconds (about $0.06/s at 768p, $0.12/s at 1440p).
  `scripts/machgen.py check` prices it before anything is spent. On Higgsfield only 2K is offered, about
  2 credits a second.
- Higgsfield H3 jobs under 5 s fail; generate 5 s and trim.
- On Higgsfield `start_image` cannot be mixed with reference media: a voiced clip uses the plate as an image
  reference plus the audio reference.
- Starts lines late (ask for the line early, expect to trim the head); stretches timed pauses (a planned 1.8 s gap
  came out 5 s); splits Hindi lines into chunks with 0.8-1.3 s gaps whatever the prompt says.
- Two speakers in one clip can swap voices: one speaker per clip when the voice matters.
- Native 2K multi-person takes tripped the output filter where 768p passed.
- Keeps animating a rigid mask's mouth slot even when told it is rigid.

### Kling 4.0

- Image-to-video from the plate as start frame. No voice reference: voices are invented.
- 4K is about 9 credits a second, 1080p about 3.75 (1080p is usually enough).
- Adds a faint music bed even when told not to: strip it (`demucs --two-stems vocals`) and re-check.

## Plate and cover models (images)

| Model | Use | Notes |
|---|---|---|
| **Nano Banana 2.1** | Default for plates, edits and covers, 2K, about 2 credits | Best at "keep this exact shot, change one thing". Draws small print and cans badly: real artwork can be mapped in locally afterwards. Blocked official trailer frames of a franchise villain. |
| **Seedream 5.5** | Plates that must look natural | Natural-looking plates. Refuses some real people outright as "copyright" (refunded). |
| **MiniMax H3 Image** | When the others block a character's official look | Passed where Nano Banana blocked; its first pass thinned a face, fixed by a second pass with the real-face sheet. |

## Moderation and refusals

- Uniforms with weapons, holsters and badges were flagged as NSFW on MAGI-2 twice (refunded). A word like
  "kidnapping" or "weapons" in an absurd script gets one plain sentence saying it is an absurd fictional
  conversation and nothing is depicted.
- A cross necklace in a plate prompt made an image fail with a generic error; dropping it fixed it.
- A refused or flagged job is refunded. Never disguise a reference or reword to slip past a filter: tell the
  user and offer another model or another staging.

## Sound that models add

Every take is checked for laughter, chuckles, music and extra voices before the user hears it (see
`review.md`). Kling adds music beds; any model may add a chuckle at the head of a clip.
