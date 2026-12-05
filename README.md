# Crossover-TV

A Claude Code skill for live-action AI "guest walks into a sitcom" episodes: a mythic king joins The Office, a CID
officer solves Terry's stolen yogurt in Brooklyn 99, a Bollywood star turns out to be Barney's secret brother in
How I Met Your Mother. Real faces, mannerisms and voices come from references; the prompt only directs.

It is the whole method behind a run of crossover reels, written down: the writers' room, the hook frame, the
reference rules that hold likeness, the eyeline gate that stops wasted takes, plate-first continuity, prompts for
MAGI-2, MiniMax H3 and Kling, take review, assembly and the cover. It ships with show packs for The Office,
Brooklyn 99 and HIMYM, and a guide for taking it to any other show.

This file is for you. `skills/crossover-tv/SKILL.md` is what Claude reads.

## How it works, in one paragraph

**References carry identity, the prompt carries direction.** Every speaking character gets a real-face sheet, a
look image, a 4-6 s clip of them talking and that clip's own audio. Every scene gets a floor plan, named camera
setups and a computed eyeline for every line, gated on a cheap still before any video is paid for. Clips are
generated one at a time, each reviewed for face, gaze, words and stray sound before the director sees it. Nothing
is generated before the pitch and the script are approved.

## Install

**As a plugin** (recommended, updates with `/plugin`):

```
/plugin marketplace add <your-github-user>/crossover-tv
/plugin install crossover-tv@crossover-tv
```

**Or as a plain skill:** clone the repo and copy (or link) `skills/crossover-tv/` to `~/.claude/skills/crossover-tv/`.

```bash
git clone https://github.com/<your-github-user>/crossover-tv.git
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

1. Claude pitches guest x show x zone, the hook frame and the beats, with options per joke, each scored by a critic
   pass. You approve, then approve the script.
2. It builds references: real-face sheets, looks and voice clips (it asks before downloading a new source).
3. It writes the scene map and eyelines, makes a plate per camera setup, and shows you each plate.
4. One clip at a time: it names the model and the price, generates on your yes, reviews the take and shows it.
5. When you ask, it assembles the cut with captions and room tone, and makes the 9:16 cover.

## Show packs

| Show | Format | Runs |
|---|---|---|
| The Office (US) | mockumentary | 7 |
| Brooklyn Nine-Nine | single-cam | 3 |
| How I Met Your Mother | multi-cam | 2 |

Any other show: `skills/crossover-tv/reference/show-adaptation.md`.

## Keeping it updated

The skill is meant to learn. After an episode, Claude adds what it learned to `reference/lessons-log.md` and to
the doc where the rule belongs, and notes it in `CHANGELOG.md`. Then:

```bash
git add -A
git commit -m "Lessons from <episode>"
git push
```

See `UPDATING.md` for the conventions.

## Using it responsibly

These are parodies of real people and of copyrighted shows. The skill's ground rules: obvious fiction only,
original dialogue, nothing that could pass as a real statement, endorsement or news clip from the real person,
nothing sexual or defamatory, an AI parody label on every post, no disguising references to get past a model's
filters. The repo contains no media, no footage, no photos or voices of anyone, and no keys: recipe files list
public sources and your machine fetches only the seconds it needs. You are responsible for what you publish and
for the rules where you publish it.

## Credit

The reference method was first decoded from Christian Moss's (@MandelDuck) Jensen-at-Dunder-Mifflin clip.
