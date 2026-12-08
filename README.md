# Crossover-TV

A Claude Code skill for live-action AI "guest walks into a show" videos: any celebrity, character or original
guest dropped into any TV show, with real faces, mannerisms and voices carried by references and original
dialogue directed by timed prompts.

Any guest, any show. The skill is a toolkit, not a list of past episodes:

- **A formula-driven writers' room.** It researches the guest, reads the show's comic engines, collides them through
  14 comedy formulas and 9 structures, tests every premise, punches up the lines, and scores each pitch with a
  critic that rejects anything re-skinned from an example. Scripts are original every time.
- **Any show.** A guide for reading any format (mockumentary, single-cam, multi-cam, drama, procedural, reality) and
  mapping its cast to comic jobs. Packs for The Office, Brooklyn 99 and HIMYM are included as worked examples.
- **Likeness and continuity that hold.** Real-face sheets, voice references, scene maps, an eyeline gate that stops
  wasted takes, plate-first continuity.
- **Model-agnostic production.** Prompts and notes for start-frame and reference-to-video models (tested on MAGI-2,
  MiniMax H3, Kling 4, Nano Banana, Seedream), take review, assembly and the 9:16 cover.

This file is for you. `skills/crossover-tv/SKILL.md` is what Claude reads.

## How it works, in one paragraph

**References carry identity, the prompt carries direction.** Every speaking character gets a real-face sheet, a
look image, a 4-6 s clip of them talking and that clip's own audio. Every scene gets a floor plan, named camera
setups and a computed eyeline for every line, gated on a cheap still before any video is paid for. Clips are
generated one at a time, each reviewed for face, gaze, words and stray sound before you see it. Nothing
is generated before the pitch and the script are approved.

## Install

**As a plugin** (recommended, updates with `/plugin`):

```
/plugin marketplace add abhiprabhu95-svg/crossover-tv
/plugin install crossover-tv@crossover-tv
```

**Or as a plain skill:** clone the repo and copy (or link) `skills/crossover-tv/` to `~/.claude/skills/crossover-tv/`.

```bash
git clone https://github.com/abhiprabhu95-svg/crossover-tv.git
cp -r crossover-tv/skills/crossover-tv ~/.claude/skills/
```

Then install the Python packages:

```bash
pip install -r ~/.claude/skills/crossover-tv/requirements.txt
```

## What you need

| Thing | Why |
|---|---|
| Claude Code | runs the skill and its scripts |
| Python 3.10+, ffmpeg and ffprobe on PATH, yt-dlp | reference prep, review, assembly |
| A video generator with reference-to-video | MAGI-2 or MiniMax H3 / Kling via Higgsfield (connector), or MiniMax H3 via the Machgen API (`MACHGEN_API_KEY` env var) |
| An image model for plates and covers | Nano Banana 2.1, Seedream 5.5 or MiniMax H3 Image via Higgsfield |
| Optional | an audio-analysis tool for Claude, demucs, insightface (gaze measurement), a sound library, a timeline editor |

Keys live in environment variables, set in your own terminal. Never paste one into a chat.

Episodes and the reusable cast library live under `CROSSOVER_HOME` (default `~/Videos/crossover`).

## First episode

Type `/crossover-tv` in Claude Code, or ask: "make an Office episode where <guest> joins Dunder Mifflin".

1. Claude asks for the brief, researches the guest, and pitches three premises from three different formulas, each
   with a hook frame, beats, sample lines and critic scores. You approve one, then the full script.
2. It builds references: real-face sheets, looks and voice clips (it asks before downloading a new source).
3. It writes the scene map and eyelines, makes a plate per camera setup, and shows you each plate.
4. One clip at a time: it names the model and the price, generates on your yes, reviews the take and shows it.
5. When you ask, it assembles the cut with captions and room tone, and makes the 9:16 cover.

## Show packs

| Show | Format |
|---|---|
| The Office (US) | mockumentary |
| Brooklyn Nine-Nine | single-cam |
| How I Met Your Mother | multi-cam |

Any other show: `skills/crossover-tv/reference/show-adaptation.md`.

## Using it responsibly

These are parodies of real people and of copyrighted shows. The skill's ground rules: obvious fiction only,
original dialogue, nothing that could pass as a real statement, endorsement or news clip from the real person,
nothing sexual or defamatory, an AI parody label on every post, no disguising references to get past a model's
filters. The repo contains no media, no footage, no photos or voices of anyone, and no keys: recipe files list
public sources and your machine fetches only the seconds it needs. You are responsible for what you publish and
for the rules where you publish it.

## Credit

The reference method was first decoded from Christian Moss's (@MandelDuck) Jensen-at-Dunder-Mifflin clip.
