# Assembly: only when the user asks

Default delivery is the separate approved clips. When the user asks for the cut, write an edit list and build
it. Hand it over in an editable timeline if one is available (users often trim by hand; their later export
becomes the master). Before touching a cut the user has edited, read their changes and keep them.

```
python scripts/assemble.py edit.json
```

The `edit.json` format is documented at the top of `assemble.py`: clips with in and out points, gain per clip,
captions timed against each clip's own source, ambience, spot sounds, video look.

## Picture

- **Continuous takes, trimmed heads and tails only.** No speed-ups and no jump cuts inside a take: sped-up stretches
  read as fake and jump cuts inside one shot make the scene jump.
  Cuts go between different shots: start the next shot on its first word.
- A long pause inside a take is covered by a cutaway to another shot, or retaken. An invisible repair of a short
  pause (2-3 optical-flow frames on a locked-off shot) was accepted once; ask before using it.
- Cut hard on heads and tails: generated takes carry dead air at both ends.
- Keep the deadpan holds: a silent look or freeze is often the button. Cutting too fast kills it.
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
- **No music bed** unless the user asks.
- **Laughs only when asked, after the picture is locked:** a real studio-audience library, sizes matched to each
  joke, ducked about 8 dB under speech, sparing (fewer than you think). Keep the laugh-free master too.

## Captions

- Burned in, small white sans (Inter SemiBold or Helvetica) on a black box, lower centre, one phrase of two to six
  words at a time, numbers as digits.
- Generate them from the audio, then fix names and verbatim lines by hand. A line the user wrote is captioned
  exactly as written.
- Captions follow the clip through trims (store them against the clip's source time).
- Non-English lines get the caption language the user asks for (for example Hinglish for Hindi lines rather than an
  English translation).

## Grade and video look

Ask per episode. The default is natural, matched to the real show's colour: lifted soft blacks, a touch less
saturation, no added contrast. `match_grade.py` measures each clip and writes a per-clip filter toward the clips'
median when clips disagree. Scanlines and noise (`video_look` in `edit.json`) only when the user asks for that
look.

## Before handing over

- Listen to the whole master: line timing, laughter or music that slipped in, levels between clips.
- Frame sheet of the master: first, middle, last, and every cut point.
- Transcript of the master against the script.
- One high-quality master. No phone copies unless asked.
