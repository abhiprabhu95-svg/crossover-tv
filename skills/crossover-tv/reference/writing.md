# The writers' room

Scripts come from a method, not from memory. The room researches the guest, reads the show's comic engines, runs
them through the formula library (`formulas.md`), tests every premise, and only then writes lines. Nothing is
generated before the user approves the pitch and then the script.

## Anti-anchoring rules (read first)

- **Never pitch from precedent.** Do not reuse or lightly re-skin a premise, joke, line, guest pairing or button
  from the examples folder, the show packs, or earlier in the session. Examples exist to show prompt structure only.
- **Breadth before depth.** Generate wide (at least 12 raw premises across at least 5 formulas and 3 dossier
  buckets) before narrowing. Never pitch three variations of one idea.
- **The guest's real persona is the raw material,** researched fresh each time, not recalled from a list.
- **Formulas are machines, not answers.** If a premise could be pasted onto a different guest unchanged, it is
  too generic: rewrite it around something only this guest has.
- **Vary across a series.** If the user has made other episodes, ask what they were (or read their notes if they
  point you to them) and avoid the same formula, structure and button back to back.

## Step 0 · The brief

Ask only what is missing, in one message:

| Field | Default if not given |
|---|---|
| Guest(s) | suggest 5 whose public persona collides well with the show's engines (Step 2), across different fields |
| Show(s) | suggest 3 whose comic engines fit the guest |
| Length | 30-45 s |
| Aspect | 16:9 episode (9:16 reel if asked) |
| Language | English; guest lines in their own language if that is the joke |
| Tone | understated, deadpan, played straight |
| Limits | brand rules, people or topics to avoid |

## Step 1 · The guest dossier

Research the guest now (web search when available). List twelve known-fors across these buckets, each with a
one-line fact:

| Bucket | Look for |
|---|---|
| Identity | what they do; how the public describes them in one phrase |
| Signature | catchphrase, famous role, look, prop, pose |
| Behaviour | habits, rituals, quirks, how they talk and move |
| Lore | defining stories, legends, records, origin |
| Internet | memes, nicknames, running jokes about them; check they are current |
| Now | this month's release, news, season, platform moment |
| Voice | accent, pace, energy in a relaxed interview |

Score each known-for on **universality** (how many viewers get it in one second, 1-5) and **comic charge** (how
much it can be pushed, 1-5). Drop anything touching tragedy, health, family, religion, politics, legal trouble or
the body. Keep the top six.

Write the **audience belief:** the one sentence everyone "knows" about the guest. The best premises take this
sentence literally.

## Step 2 · The show engine

From the show pack (or build one with `show-adaptation.md`), list:

- **Comic engines:** how this show makes jokes (talking-head contradiction, look to camera, the meeting, HR, the
  interrogation room, the booth banter, the cold open, the catchphrase, the rule of three).
- **Rituals:** recurring situations a guest can disrupt (the briefing, the conference room, the bar booth, the
  morning meeting).
- **Cast jobs:** who is the authority, zealot, superfan, deadpan reactor, prim one, wildcard.
- **Canon hooks:** catchphrases, relationships, running gags casual viewers know.

## Step 3 · Collide

For each of the top six known-fors, run at least two formulas from `formulas.md` against the show's engines and
rituals. Write each result as a one-sentence premise:

> **When <guest + known-for> meets <show ritual>, <show character> treats it as <frame>.**

Aim for 12-20 raw premises. Tag each with its formula, bucket and structure.

## Step 4 · Test the premises

A premise survives only if it passes all six:

1. **One-second read:** a casual viewer gets the reference instantly.
2. **In-character motive:** the show character has a real, in-character reason to act.
3. **Guest stays themself:** calm, dignified, never a villain; the comedy comes from the collision, not from
   mocking them.
4. **Picture:** there is a hook frame you can describe in one shot (Step 6).
5. **Room to escalate:** at least three steps that get bigger.
6. **Only-this-guest:** swap in another celebrity and it stops working.

## Step 5 · Beat sheet

Pick a structure from `formulas.md` for the length, then write beats, each one line, each owned by one character:

1. **Hook** (0-6 s): the premise line in the show character's voice, with the guest in frame.
2. **Deflation:** the guest's calm answer, the first laugh. It is funnier than the setup.
3. **Escalation x3:** pattern, confirmation, break. Each beat bigger; each regular gets one beat that is purely them.
4. **Turn:** the premise widens or flips (a second guest, a reversal, the cover-up exposed).
5. **Button:** from the buttons list. Prefer a silent beat or one flat line.

## Step 6 · The hook frame

The first frame decides whether anyone watches.

- **The guest and the host together in frame 1,** in the show's most recognisable room, already mid-scene. No
  walk-ins, no establishing shots.
- **Open on someone already speaking;** the premise is stated within about 5 s.
- **The host's most characteristic pose** and the guest's most recognisable look; faces big enough to read on a
  phone.
- **A cold open may flip it:** the funniest image first, then "earlier".
- For 9:16: the same, stacked vertically, faces in the centre band.

## Step 7 · Lines

Write the dialogue, then run these passes:

1. **Specificity:** replace every generic noun with the most specific true one.
2. **Voice test:** cover the names. Can you tell who says each line? If not, rewrite it in their voice.
3. **Reversal:** the guest's line should flip the expectation set by the line before.
4. **Compression:** cut every word that does not change the meaning. Short lines land; long lines get slurred.
5. **Callback:** can the button echo the hook in a new context?
6. **Delivery notes:** fast and understated. Write the intention ("anticipating", "offended by one detail"), never
   "widened eyes" or "a beat".
7. **Spelling for the model:** hyphens and ellipses become pauses; write short lines as one breath; spell
   catchphrases the way they should sound; spell a misheard word in the caption so the joke reads.

Original dialogue only. Never lines from the show or from the reference clips. If the user gives lines, lock them
verbatim.

## Step 8 · The critic

Score every candidate 1-10, as an outside reader:

| Axis | Question |
|---|---|
| Logic | Does it make sense in one sentence, with an in-character motive? |
| Humour | Is there a real laugh, and is the guest's line the funniest? |
| Shareability | Would someone send it to a friend who knows the guest? Is frame 1 readable on a phone? |
| Fit | Does it fit both the guest's actual persona and the show's actual characters? |
| Originality | Is it built from this guest's dossier, not re-skinned from an example or an earlier pitch? |

Keep a candidate only if every score is at least 7 and the average is at least 7.5. If fewer than three pass, go
back to Step 3. Never pad.

## Step 9 · The pitch

Show three pitches, each from a different formula. For each:

```
<Title> · <formula> + <structure> · <length>
Premise: <one sentence>
Hook frame: <who, where, pose, first line>
Beats: 1. ... 2. ... 3. ... 4. ... 5. ...
Two sample lines: <host line> / <guest line>
Button: <type and the moment>
Cast: <guest> + <regulars with jobs> · about <N> clips
Scores: logic 8 · humour 8 · share 9 · fit 8 · original 8
Risks: <moderation, likeness, language, anything>
```

Offer two or three options for the cold close of the chosen pitch. Then write the full script
(`templates/script.md`) and wait for approval.

## Speech budget and clip shapes

About **2 words per second** of a character's window, plus a 0.7 s hold after the line. Over budget and the model
drops or slurs the last words.

- **One speaker per clip when the voice matters.** Two voiced speakers in one clip can swap voices.
- **About 5-8 s per clip,** one line each; a talking head gets its own clip.
- **Merging is fine when it is one beat:** a line, an in-camera crash zoom, the reply.
- **Generate a little longer than the slot,** with a settled hold at the end, so the edit has room.

| Clip shape | Speakers | Use |
|---|---|---|
| Hook wide | 1 + silent leads | everyone in frame, the premise line |
| Single with line | 1 | the workhorse; plate-matched |
| Line + crash zoom + reply | 2 | one beat merged |
| Talking head | 1 | own spot per person (mockumentary only) |
| Silent reaction or freeze | 0 | the button, cheap |
| Wide physical payoff | 0-1 | a high five, a clink; side characters doing something small |
