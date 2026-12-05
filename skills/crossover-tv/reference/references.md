# References: faces, looks and voices

References carry identity. A face, an outfit or a voice described in words comes back as a lookalike. Everything
in this file is free except the time it takes, and it is where likeness is won or lost.

## What each speaking character needs

| Reference | Job | How to pick it |
|---|---|---|
| **Real-face sheet** | Facial identity. Goes into every plate, every clip and every cover. | 3-6 large crops of the real person's face from real footage, one person, different angles, built with `facesheet.py`. |
| **Look image** | Costume, hair, the character as seen in this world. | One clean frame, face visible, other people cropped out. For a guest: the exact outfit the director picked (one era, one look). |
| **Speaking clip, 4-6 s** | Mannerisms, expression range, delivery. | One person on screen, already talking at frame 1, in the mood of the scene, no cutaways. |
| **Audio of that same clip** | Voice. | Demuxed from the clip above (`refs.py clip` writes both). Never a different recording. |

A character with no line in a clip is written SILENT in capitals, gets a muted video reference at most, and no
audio reference.

## Real-face sheets

The single biggest likeness fix in every episode.

```
python scripts/facesheet.py candidates sources/guest-interview.mp4 faces/guest --times 9 12 31 42 54 --x 0.1 0.8
python scripts/facesheet.py sheet faces/guest/real-face-sheet.jpg faces/guest/c09.jpg faces/guest/c12.jpg ...
```

- Large crops (a face fills most of each panel), from real footage or real photos. Never from a generated image.
- Every recurring cast member gets one: a show regular referenced only through a generated plate drifted
  ("Jim likeness is lost in the last beat. completely gone").
- Clean source. A webcam or interview frame with tinted glasses is still better than a generated face; say in the
  prompt which glasses, hair and outfit to take from the look image instead.
- Match the era. A show regular's face sheet comes from the seasons the director picked (Jake clean-shaven needs
  a clean-shaven sheet; Michael seasons 3-4 has fuller hair than season 1).
- Describe what the model keeps getting wrong, in plain physical words, next to the sheet: "a very broad, round,
  heavy face, full cheeks, voluminous hair past the ears; not slimmed, not younger".
- A guest's look from glamour photos (club flash, retouched skin) pastes in like a bad photoshop. Build a
  neutral-light 3-panel character sheet from the real photos first, then generate the plate fresh in one pass,
  "lit only by this room, same softness and grain on both faces".
- A real photo of the guest standing beside a taller person fixes the height ratio.

## Voices

- **From a natural sit-down interview** in the scene's language. A keynote gives a stage voice, a film gives a
  performance voice, a handheld-mic interview puts the mic in the shot. A no-mic sit-down conversation wins.
- **Original audio track.** Some video sites serve an auto-dubbed track by default. List the formats, take the
  original language track, and check it by transcript.
- **Emotion-matched clips.** For a delivery the description cannot get (excited, let down, angry), find a real
  clip of the same character in that emotion, cut to frames where only they are on screen (compilations hide
  cutaways mid-line), and give it as the video and audio reference.
- **Signature words.** For a stretched or signature delivery, find the performer actually saying it (search long
  videos with a word-level transcript, then check the picture) and attach that 2-3 s clip with the job "copy how
  he says this one word". Describing a delivery in words was not accepted.
- **Video plus audio, not audio alone,** for a guest whose manner matters: audio-only did not carry a drawl.
- **Never ask a referenced voice to whisper.** It loses the timbre. "Quiet, in his own low voice, not a whisper."
- **Deep or unusual voices:** if the character's voice is not the actor's interview voice (a masked villain),
  use a reference of the voice the director wants and measure the pitch of the take against it.
- **Voice-change tools garble shouted or non-English lines.** Prefer real angry clips as references and keep the
  generated voice.
- Some models do not take a voice reference at all (see `models.md`): describe the voice in plain words and say
  so when showing the take.

## Library

```
$CROSSOVER_HOME/_library/<show>/<character>/   look.jpg, real-face-sheet.jpg, voice.mp4, voice.mp3, source.json
$CROSSOVER_HOME/_library/guests/<guest>/        same, plus the director's own photos when they supply them
```

Every keeper gets a `source.json`: URL, seconds, what it is used for, the words spoken in the reference (so the
prompt can forbid repeating them). The next episode starts from the library.

```
python scripts/refs.py fetch <url> --start 71 --end 82 -o sources/guest-interview.mp4
python scripts/refs.py sheet sources/guest-interview.mp4 --every 1        # look before choosing timestamps
python scripts/refs.py still sources/guest-interview.mp4 6.5 refs/guest-face.jpg
python scripts/refs.py clip  sources/guest-interview.mp4 4.15 4 refs/guest-voice.mp4   # also writes the .mp3
python scripts/refs.py clip  sources/jim.mp4 0.1 2.1 refs/jim-reaction.mp4 --mute
python scripts/refs.py build reference/shows/the-office.recipe.json       # whole Office cast from public sources
```

## Rival backgrounds

Any image or video reference with its own background can win the room. In a plate-matched clip the plate is the
only picture of a room. Drop the talking-head look image; prefer an audio-only voice for a regular whose clip was
shot elsewhere, or tell the prompt to take only the face or the delivery from that reference and ignore its
setting, clothes and lighting.

## Props with a real face

A photograph, poster or screen showing a real person needs that person's own image reference, with the job "for
the photograph prop only". Screens that must show real footage are never generated: `screen_replace.py`.
