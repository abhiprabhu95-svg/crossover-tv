# Assembly: only when the director asks

Default delivery is the separate approved clips. When the director asks for the cut, write an edit list and build
it. Hand it over in an editable timeline if one is available (the director trims most episodes by hand; their
later export becomes the master). Before touching a cut the director has edited, read their changes and keep them.

```
python scripts/assemble.py edit.json
```

The `edit.json` format is documented at the top of `assemble.py`: clips with in and out points, gain per clip,
captions timed against each clip's own source, ambience, spot sounds, video look.

## Picture

- **Continuous takes, trimmed heads and tails only.** No speed-ups, no jump cuts inside a take ("i hate the speed
  ups. i prefer cuts instead", then "the cuts in the same scenes are causing the scenes to jump. avoid those").
  Cuts go between different shots: start the next shot on its first word.
- A long pause inside a take is covered by a cutaway to another shot, or retaken. An invisible repair of a short
  pause (2-3 optical-flow frames on a locked-off shot) was accepted once; ask before using it.
- Cut hard on tails: one edit lost 3 s, almost all from heads and tails.
- Keep the deadpan holds: a silent look or freeze is often the button. "Lot of scenes do not have that deadpan
  hold, they get cut too fast."
- One timeline rate. MAGI-2 gives 1080p25, H3 1440p24: pick the majority and conform the rest.
- **2K means native 2K takes,** assembled at 2560x1440. Never upscale unless asked.

## Sound

- **Dialogue leads.** Level each clip's speech to the others first (measure the spoken part, raw takes run about
  -12 to -25 LUFS), then master to about **-16 LUFS integrated, -1.5 dBTP**.
- **Mouthed lines that came out audible** are cut out as a separate muted clip.
- **Room tone** under the whole film, from a real recording (office AC, interrogation-room hum, bar murmur with no
  laughter), steady across its length, about 25-30 dB under the dialogue: it hides the tone change between
  generated clips and fills muted gaps. Put it on a visible sound lane so it can be trimmed and faded.
- **Spot sounds** when asked (a distant phone, a printer under a pause): real recordings, faint, never over the last
  silent look. Check each is actually audible at that level.
- **No music bed** unless the director asks.
- **Laughs only when asked, after the picture is locked:** a real studio-audience library, sizes matched to each
  joke, ducked about 8 dB under speech, sparing (the director removed half of them). Keep the laugh-free master too.

## Captions

- Burned in, small white sans (Inter SemiBold or Helvetica) on a black box, lower centre, one phrase of two to six
  words at a time, numbers as digits.
- Generate them from the audio, then fix names and verbatim lines by hand. A line the director wrote is captioned
  exactly as written.
- Captions follow the clip through trims (store them against the clip's source time).
- Non-English lines get the caption language the director asks for (Hinglish for Hindi lines on one show, not
  English).

## Grade and video look

Ask per episode. The default is natural, matched to the real show's colour: lifted soft blacks, a touch less
saturation, no added contrast. `match_grade.py` measures each clip and writes a per-clip filter toward the clips'
median when clips disagree. Scanlines and noise (`video_look` in `edit.json`) only when the director asks for that
look.

## Before handing over

- Listen to the whole master: line timing, laughter or music that slipped in, levels between clips.
- Frame sheet of the master: first, middle, last, and every cut point.
- Transcript of the master against the script.
- One high-quality master. No phone copies unless asked.
