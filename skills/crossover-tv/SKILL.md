---
name: crossover-tv
description: 'Crossover-TV: live-action AI "guest walks into a sitcom" episodes (a mythic king joins The Office, a CID officer joins Brooklyn 99, a Bollywood star becomes Barney''s secret brother in HIMYM). Real faces, mannerisms and voices come from references (real-face sheets, a short speaking clip and its own audio); the prompt only assigns jobs and directs new dialogue on a timed shot list. Covers the comedy pitch and script gates, reference hunting, scene maps, eyeline gating, plates, per-clip prompts for MiniMax H3 / MAGI-2 / Kling, take review, assembly with captions and room tone, and the 9:16 cover. The Office, Brooklyn 99 and How I Met Your Mother ship as show packs; any show can be added. Use when the user invokes /crossover-tv or /crossover, asks for an "office episode", "X joins the office", "put X in show Y", a sitcom or mockumentary crossover, a cold open or cold close with real show characters, or a crossover cover.'
user-invocable: true
---

# Crossover-TV

**The law: references carry identity, the prompt carries direction.** Never describe a face or a voice into
existence. Hand the model real pictures of the person, a few seconds of them talking and the sound of that same
clip, then spend the prompt on who is who, what is new, where everyone looks, and when each thing happens.

**The second law: decide everything that can be decided for free before anything is paid for.** Script, scene
map, eyelines, plates and prompts are cheap. A video take is not. Every gate below exists because skipping it
once wasted a take.

## Files

| File | Read it when |
|---|---|
| `reference/writing.md` | the writers' room: idea zones, the hook frame, the beat engine, taste, speech budget, the critic pass, scripts that worked |
| `reference/show-adaptation.md` | taking the method to a new show: format, camera grammar, rooms and floor plan, cast jobs, era, risks |
| `reference/references.md` | collecting faces, looks and voices; real-face sheets; the cast library |
| `reference/continuity.md` | any scene made of more than one clip: scene map, eyelines, plates, floor plans, staging |
| `reference/models.md` | choosing the video and image model; prices, limits and quirks of each |
| `reference/prompts.md` | writing a clip prompt: the anatomy, house rules, MAGI-2 and H3 templates |
| `reference/prompts-proven.md` | full prompts from finished episodes, verbatim |
| `reference/review.md` | after every take: the review routine and the break-and-fix table |
| `reference/assembly.md` | only when the director asks for the cut: edit rules, sound, captions, grade, 2K |
| `reference/covers.md` | the 9:16 cover |
| `reference/lessons-log.md` | what each episode taught, dated. Append to it (see "Keeping it current") |
| `reference/shows/*.md` | one pack per show: world line, camera grammar, sets, floor plan, cast and sources |
| `reference/machgen-api.md` | the Machgen API for MiniMax H3 |
| `templates/` | scene map, eyelines.json, script, clip prompts, scene.json, lines.txt |

Scripts (all free, local, need Python 3.10+, ffmpeg and the packages in `requirements.txt`):

| Script | Does |
|---|---|
| `scripts/refs.py` | fetch a few seconds of a source, timestamp sheet, stills, clips with their mp3, build a show cast from a recipe |
| `scripts/facesheet.py` | real-face sheet: large crops of one person's face from source footage |
| `scripts/eyeline.py` | plan every eyeline from the seating map; gate plates before paying and takes after |
| `scripts/continuity.py` | side-by-side sheet of a scene's clips: room, angle, eyelines, props, wardrobe |
| `scripts/machgen.py` | MiniMax H3 on Machgen: check and price, submit, wait, download |
| `scripts/review.py` | contact sheet, cut count and transcript against the approved lines |
| `scripts/assemble.py` | trim, join, caption, level, room tone, video look (headless) |
| `scripts/match_grade.py` | per-clip colour match toward the clips' own median |
| `scripts/screen_replace.py` | real footage onto a screen in a take by planar tracking (never generate screen content) |
| `scripts/cover.py` | vertical canvas from a 16:9 frame, then paste the real pixels back after a fill |
| `scripts/crashzoom.py` | post zoom. Last resort only: crash zooms are generated in camera |

Episodes live in `$CROSSOVER_HOME/<episode-slug>/` (default `~/Videos/crossover`). Reusable references live in
`$CROSSOVER_HOME/_library/<show-or-guests>/<character>/`, each keeper with a `source.json` (URL, seconds, use).

## The pipeline

Each numbered step ends at a gate. A **hard gate** waits for the director's words. A **spend gate** names the
model, the length and the price and waits for a yes.

0. **Show pack.** A show without a pack in `reference/shows/` gets one first (`show-adaptation.md`): format,
   camera grammar, rooms and floor plan, cast mapped to joke jobs, era, risks.
1. **Pitch** (hard gate). Guest x show x zone, premise in one line, the hook frame, the beat list, and two or
   three options for each joke and for the cold close, each scored by the critic pass. See `writing.md`. The
   director has turned down whole drafts as "not fun": pitch more, not fewer, and never pad.
2. **Script** (hard gate). Exact lines per clip with stage directions, inside the speech budget, frame 1 showing
   the guest and the host together. Nothing is generated before this is approved. Lock the director's own lines
   verbatim.
3. **References** (free; downloads need the director's OK the first time per source). Library first. For every
   speaking character: real-face sheet, look image, a 4-6 s clip of them speaking alone, its own audio. Every
   recurring cast member needs a real-face sheet too, not only the guest. See `references.md`.
4. **Scene map and eyelines** (free). Geography sentence, floor plan, camera setups on one side of the line,
   who each line is said TO, what is behind each setup, state ledger. Run `eyeline.py plan`. See `continuity.md`.
5. **Plates** (cheap; the director approves each plate before any video). One plate per camera setup, generated
   fresh from real references. Gate every plate with `eyeline.py gate` and by cropping the eyes at full size.
   A plate with the wrong eyeline is regenerated, never "fixed" in the video prompt.
6. **Model choice.** Per clip: the real voice matters, or the plate matters, or the performance matters. See
   `models.md`. Decide the resolution with the director before the first take: 2K means native 2K.
7. **Prompt** (free). One clip, one prompt, built on the anatomy in `prompts.md`. One speaker per clip when the
   voice matters. Crash zooms written into the shot timeline.
8. **Price and go** (spend gate, every time). Then generate ONE clip. On episodes the director approves clip by
   clip: show each take and wait for "approve, next clip" before the next one.
9. **Review** (free). `review.py`, a frame sheet, eye crops, a listen for laughter, music and wrong voices. Report
   per shot what held and what broke before the director sees it. See `review.md`.
10. **Hand over** the separate clips. Assemble only when asked (`assembly.md`), then the cover (`covers.md`).

Never submit all the clips of a scene at once. Generate the anchor clip, review it, then plate the rest from it.

## Rules that are never re-learned

- **No laugh track, ever, in a generated clip.** No audience, no laughter, no crowd reaction, no music. Laughs
  are added in the edit, only when the director asks.
- **Real faces only feed faces.** A face rebuilt from an earlier generated image drifts younger, thinner and
  smoother every generation. Plates and covers take their faces from real-face sheets, never from a previous
  plate, take or cover.
- **Fresh plates, no patching.** A wrong plate is regenerated whole. Repeated edit passes smear texture.
- **Eyelines are planned, not guessed.** Name the listener of every line, compute the screen direction, gate the
  plate before paying for video.
- **One setup per person per scene,** one room per scene, opposite eyelines across a cut.
- **Crash zooms are generated in camera,** as a timed beat in the prompt. Never added in post unless asked.
- **No speed-ups and no jump cuts inside a take.** Trim heads and tails; cut between different shots.
- **2K means generated at 2K,** never generated low and upscaled, unless the director asks for an upscale.
- **Sitcom delivery is fast and understated.** Never prompt widened eyes, raised brows or a dramatic beat.
- **Covers are 9:16, no text, a candid mid-action moment,** each episode a different moment. Send each cover as its
  own file.

## Ground rules

- Obvious fiction only: an impossible premise, original dialogue, nothing that could pass as a real statement,
  endorsement or news clip from the real person. Nothing sexual, nothing defamatory, nothing that mocks a real
  person's body, faith or private life. Posts carry an AI parody label.
- No recycled lines from the show or from the reference clips.
- If a model refuses a reference or flags a take, do not disguise the reference or reword to get past the filter.
  Tell the director and let them choose another model or another approach.
- Never paste an API key into a file, a prompt or a chat. Keys live in environment variables.
- Ask before downloading from a new source: name the URL and the seconds.

## Keeping it current

This skill is meant to grow. When an episode teaches something (a correction from the director, a model quirk, a
fix that worked), before the session ends:

1. Add a dated line to `reference/lessons-log.md` under the episode: the rule, then what happened, in one or two
   sentences. Quote the director's words when they gave the rule.
2. Put the rule where it will be read at the right moment: the break-and-fix table in `review.md`, a staging rule
   in `continuity.md`, a model quirk in `models.md`, a taste note in `writing.md`, a show detail in its pack.
3. If it replaces an older rule, change the old text instead of adding a contradiction, and say so in the log.
4. Add a line to `CHANGELOG.md` at the repository root and tell the director the skill was updated, so they can
   commit and push it.

Keep it portable: no machine paths, account names, handles, keys or media in this folder.
