---
name: crossover-tv
description: 'Crossover-TV: live-action AI "guest walks into a show" videos for any guest and any show (a celebrity joins a workplace mockumentary, a film hero gets interrogated in a cop sitcom, a star crashes a multi-cam bar booth). Real faces, mannerisms and voices come from references; the prompt only directs. A formula-driven writers'' room (guest dossier, show engine, 14 collision formulas, structures, hook frame, critic) writes original scripts; then scene maps, eyeline gating, plates, per-clip prompts for start-frame and reference-to-video models, take review, assembly and the 9:16 cover. Use when the user invokes /crossover-tv or /crossover, asks to put someone into a TV show, for a sitcom or mockumentary crossover, a parody scene with real show characters, a cold open or cold close, or a crossover cover.'
user-invocable: true
---

# Crossover-TV

**The law: references carry identity, the prompt carries direction.** Never describe a face or a voice into
existence. Hand the model real pictures of the person, a few seconds of them talking and the sound of that same
clip, then spend the prompt on who is who, what is new, where everyone looks, and when each thing happens.

**The second law: decide everything that can be decided for free before anything is paid for.** Script, scene
map, eyelines, plates and prompts are cheap. A video take is not.

**The third law: scripts come from formulas, never from precedent.** Every premise is built fresh from this
guest's researched persona and this show's comic engines. Examples in this skill show structure only.

## Files

| File | Read it when |
|---|---|
| `reference/writing.md` | every script: brief, guest dossier, show engine, collisions, premise tests, beats, hook frame, line passes, critic, pitch format |
| `reference/formulas.md` | the formula library: 14 collision formulas, 9 structures, buttons, role casting |
| `reference/show-adaptation.md` | a show without a pack: format, camera grammar, rooms and floor plan, cast jobs, era, risks |
| `reference/shows/*.md` | show packs (The Office, Brooklyn 99, HIMYM) and the template for new ones |
| `reference/references.md` | collecting faces, looks and voices; real-face sheets; the cast library |
| `reference/continuity.md` | any scene made of more than one clip: scene map, eyelines, plates, floor plans, staging |
| `reference/models.md` | choosing the video and image model by capability; tested models' prices, limits and quirks |
| `reference/prompts.md` | writing a clip prompt: anatomy, house rules, crash zoom, model notes |
| `reference/review.md` | after every take: the review routine and the break-and-fix table |
| `reference/assembly.md` | when the user asks for the cut: edit rules, sound, captions, grade |
| `reference/covers.md` | the 9:16 cover |
| `reference/examples/prompt-examples.md` | real prompts, for prompt structure only; never for premises or lines |
| `reference/machgen-api.md` | MiniMax H3 through the Machgen API, if the user uses it |
| `templates/` | brief-to-script template, scene map, eyelines.json, clip prompts, scene.json, lines.txt |

Scripts (free, local; Python 3.10+, ffmpeg and `requirements.txt`). Every script prints its usage with `-h`.

| Script | Does |
|---|---|
| `scripts/refs.py` | fetch a few seconds of a source, timestamp sheet, stills, clips with their audio, build a cast from a recipe |
| `scripts/facesheet.py` | real-face sheet: large crops of one person's face from real footage |
| `scripts/eyeline.py` | plan every eyeline from a seating map; gate plates before paying and takes after |
| `scripts/continuity.py` | side-by-side sheet of a scene's clips |
| `scripts/review.py` | contact sheet, cut count and transcript against the approved lines |
| `scripts/assemble.py` | trim, join, caption, level, room tone, video look |
| `scripts/match_grade.py` | per-clip colour match |
| `scripts/screen_replace.py` | real footage onto a screen in a take by planar tracking |
| `scripts/cover.py` | vertical canvas from a 16:9 frame, then paste the real pixels back after a fill |
| `scripts/crashzoom.py` | post zoom, only if the user asks for one |
| `scripts/machgen.py` | MiniMax H3 on the Machgen API: price, submit, wait, download |

Work lives in `$CROSSOVER_HOME/<episode-slug>/` (default `~/Videos/crossover`); reusable references in
`$CROSSOVER_HOME/_library/<show-or-guests>/<character>/`, each keeper with a `source.json` (URL, seconds, use).

## The pipeline

**Hard gate** = wait for the user's words. **Spend gate** = name the model, the length and the price, wait for a yes.

0. **Brief.** Ask only what is missing (`writing.md` Step 0). A quick single gag can skip to a one-clip script.
1. **Show pack.** Use the pack, or build one with `show-adaptation.md`.
2. **Pitch** (hard gate). Dossier, engines, collisions, tests, critic; three pitches from three different formulas
   (`writing.md`).
3. **Script** (hard gate). Full lines, inside the speech budget, frame 1 showing the guest and the host together.
4. **References** (free; ask before downloading from a new source). Real-face sheet, look, a 4-6 s speaking clip
   and its audio for every speaking character, regulars included (`references.md`).
5. **Scene map and eyelines** (free). Floor plan, setups on one side of the line, the listener of every line,
   `eyeline.py plan` (`continuity.md`).
6. **Plates** (cheap; show each to the user). One per camera setup, fresh from real references, gated with
   `eyeline.py gate` and eye crops. A wrong plate is regenerated, never "fixed" in the video prompt.
7. **Model per clip.** By what the clip needs: the real voice, the exact plate, or the performance (`models.md`).
   Agree the resolution before the first take; a resolution request means generating at it.
8. **Prompt** (free), one clip, one prompt (`prompts.md`).
9. **Generate** (spend gate). Ask once how the user wants to approve: clip by clip (safest), or a scene at a time.
   Never submit all the clips of a scene before its anchor clip is approved.
10. **Review** every take before showing it (`review.md`). Report what held and what broke.
11. **Hand over** the separate clips. Assemble (`assembly.md`) and make the cover (`covers.md`) when asked.

## Production defaults

Each exists because the alternative wasted takes or read badly. Follow them unless the user asks otherwise, and
say what the trade-off is when they do.

- **No laughter, audience or music generated into a clip.** It cannot be removed cleanly; laughs and music go in
  the edit when asked.
- **Faces only from real images.** A face rebuilt from a generated image drifts younger, thinner and smoother each
  generation. Plates and covers take faces from real-face sheets, never from a previous plate, take or cover.
- **Fresh plates, no patching.** Repeated edit passes smear texture; regenerate the plate whole.
- **Eyelines planned, not guessed:** name the listener, compute the direction, gate the plate before paying.
- **One setup per person per scene,** one room per scene, opposite eyelines across a cut.
- **Crash zooms generated in camera** as a timed beat; post zooms look pasted on.
- **No speed-ups and no jump cuts inside a take;** cut between shots and trim heads and tails.
- **Sitcom delivery is fast and understated;** never prompt widened eyes, raised brows or a dramatic beat.
- **Covers: 9:16, no text, a candid mid-action moment,** faces in the centre band; each cover sent as its own file.

## Ground rules

- Obvious fiction only: an impossible premise, original dialogue, nothing that could pass as a real statement,
  endorsement or news clip from the real person. Nothing sexual or defamatory, nothing that mocks a real person's
  body, faith, family or private life. Posts carry an AI parody label.
- No recycled lines from the show or from reference clips.
- If a model refuses a reference or flags a take, never disguise the reference or reword to get past the filter.
  Tell the user and offer another model or another staging.
- Keys live in environment variables. Never write one into a file, a prompt or a chat.
