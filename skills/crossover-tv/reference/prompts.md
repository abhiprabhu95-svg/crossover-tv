# Writing a clip prompt

One clip, one prompt. Real prompts, for structure only, are in `examples/prompt-examples.md`; fill-in templates in `templates/`.

## Anatomy (all models)

Five blocks, in this order:

1. **Header.** Length, "live-action fictional AI comedy parody of the US sitcom <show>", the show's era and camera
   look, "One continuous shot, no cuts" (or the exact shot count), and the global don'ts: no captions, no logos, no
   music, no laugh track, no laughter, no audience.
2. **The frame.** Start-frame models: "The video starts exactly on the start frame and keeps its room, people,
   wardrobe, framing and light", plus what must be visible. Reference models: "@image1 is the exact frame this shot
   must match from its first frame", plus a list of what is in it. Then the camera: "locked camera, no zoom, no pan,
   no reframing", or the scripted move.
3. **Who is who** (reference models). One paragraph per character: the tag, its one job, the traits to keep, what
   to ignore in that reference (its room, clothes, lighting), the voice in plain words. Close with: "Use it as voice
   conditioning for the new line and never repeat the reference words."
4. **The timeline.** `0.0-2.6s:` ranges that add up to the clip length. Each has who is on screen, the action, the
   gaze (named listener and screen direction from `eyeline.py`), and `says exactly: "..."` with a start-by and
   finish-by time and the delivery in a few plain words.
5. **Closing priority line.** Who speaks and nobody else; "only a very quiet office room tone"; then what to protect
   first: the exact line, the referenced voice, the gaze, the faces and outfits as in the frame.

## House rules

- Tags are lowercase `@image1`, `@video1`, `@audio1`, numbered from 1 per kind. Every tag in the prompt has a
  reference and every reference has a job.
- **Name people by description, not by actor name,** in image models and in clips where a name could trip a filter
  ("the man in the olive-brown suit and gold wire glasses"). In reference clips, the tag carries the identity.
- **Sitcom delivery:** "matter-of-fact", "flat and factual", "soft and simple, in one calm breath". Never widened
  eyes, raised brows or "a beat".
- **SILENT** in capitals for anyone without a line, and "no voice at all".
- **A mouthed line:** ask for it silent, and still mute it in the edit (mouthed words came out audible).
- **Gaze:** "eyes just left of the lens at someone standing off camera left, never into it." For a seated person
  talking to a standing one: "chin tipped slightly up, eyes clearly UPWARD". For the listener's position: "someone
  behind the camera, completely out of the shot" keeps phantom shoulders out of the frame.
- **Nothing extra in frame:** "Nobody else in the shot." "The left edge shows only <what the plate shows>."
- **Pronunciation:** respell inside the line only if needed, never as a quoted note beside it (a quoted respelling
  got spoken). "<Name> (said NAME-syl-la-bles)" as a parenthesis outside the quotes is safe on MAGI-2.
- **Absurd sensitive words** (kidnapping, weapons) get one plain sentence that it is an absurd fictional
  conversation and nothing is depicted.
- **Keep the don'ts** on reference-video models. These are not positive-only image prompts.

## Crash zoom, in camera

A crash zoom is a timed beat in the timeline, never a post effect:

```
1.2-1.6s: The handheld documentary camera does a sudden, fast crash zoom straight in on his face, a fast snap
with a little wobble as it lands, from this medium shot to a tight close-up of his face filling the frame.
```

Put it first in the closing priority line. Check the landing frame for a cut or a jump frame by frame.

## Pauses and holds

- Models stretch timed pauses. Plan a cutaway rather than a long scripted gap.
- For a deadpan hold after a take, generate a silent 5 s clip with the take's last frame as the start image and trim.
- End every clip on a held pose ("holds that look into the lens to the last frame") so the edit has a clean out.

## Model notes

- **MAGI-2 start frame:** no references; describe the voice. Keep the gaze as the plate has it.
- **MAGI-2 reference mode:** plate first as @image1, then face sheet, then `video_references` and
  `audio_references` (2-30 s each). One speaker, their own references only.
- **MiniMax H3:** at most 3 voiced characters, 15 s per generation; ask for the line early (it starts late).
- **Kling 4:** no voice reference; describe the voice; strip the music bed afterwards.
