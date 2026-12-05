# Reviewing a take

Every take is reviewed before the director sees it. Report per shot what held and what broke, plainly. One retake
changes one thing.

## The routine

```
python scripts/review.py takes/clip-take1.mp4 --expect takes/clip-lines.txt --shots 1
```

Writes a contact sheet, counts the cuts and transcribes the audio against the approved lines (word timings for
the edit). Then:

1. **Picture.** A five-frame sheet across the clip. Faces against the real-face sheet, at full size, not from the
   sheet thumbnail. Wardrobe, props, the room against the plate, the frame edges (stray shoulders, extra heads,
   invented napkins), the last shot is the one asked for, no hidden cut.
2. **Eyes.** `eyeline.py gate --takes` and eye crops every half second. Reject a take whose gaze drifts off the
   listener or lands in the lens when it should not.
3. **Words.** The transcript against the line. Names are often transcribed wrong ("A regent" for "Arijit"):
   re-run with a larger model and a name hint, then let the director judge by ear.
4. **Sound.** Listen to the WHOLE clip, head included: laughter, chuckles, music beds, murmurs, a second voice. A
   chuckle at the head slipped past tail-only checks twice. Strip a music or chatter bed with
   `demucs --two-stems vocals -n htdemucs` and remux the vocals; re-check.
5. **Timing.** Where the line starts and ends, pauses inside it, the hold after it. This is what the edit trims to.

If an audio-analysis tool is available, use it for steps 4 and 5; similarity scores do not identify a speaker, so
voices are judged by ear. Say plainly what could not be checked.

## Break and fix

| Break | Fix |
|---|---|
| Last line clipped or mumbled | Cut words, or give that line its own clip. |
| Extra cut at the end | Shot count in header and closer; "end on X, hold to the last frame". |
| Guest sounds like a film villain or stage voice | A calmer sit-down interview clip; "natural conversational voice". |
| Voice reads slow and dry when asked for "jolly, faster" | The reference sets the pace: a new clip with the energy you want (an uncut, smiling close-up; sped up a little; vocals only). |
| Two characters share a voice | One speaker per clip with only their own references. |
| Reaction too big, eyes too wide | "Tiny single eyebrow lift, closed mouth"; "eyes and brows relaxed as in the start image". |
| Grin breaks the guest's likeness | Closed-lip smirk only; cut before the smile grows. |
| Wink comes out as a blink | A still of the exact wink as an image reference the video must pass through. |
| Reference background leaks in | "Ignore the room, clothes and lighting of @video1"; drop rival room images. |
| Same person, same scene, two rooms | Plate from the anchor clip as the first image, no other room image, locked camera. |
| Camera drifts from the plate | "Locked camera in the position of @image1. No zoom, no pan, no reframing." |
| Guest's face drifts younger, thinner or smoother | The plate came from a generated face: rebuild from a real-face sheet of large real crops. |
| A regular's face drifts | Regulars need real-face sheets too; land on a closer frame. |
| Guest drifts in a wide or profile | Restage as singles or over-the-shoulder with the guest's back to camera. |
| Looking at the wrong person or into space | Eyeline gate; re-plate with the computed direction; stage the pair close with nothing between them. |
| Seated person's gaze level when the other stands | "Chin tipped slightly up, eyes clearly UPWARD"; plate from the sitter's eye height. |
| Head tilted up for no reason | "Head level". |
| A stranger's shoulder or head in the foreground | Put the listener "behind the camera, completely out of the shot"; describe the empty frame edge; say any chair stays empty. |
| Scale wrong through blinds or glass | People behind blinds are small and far. |
| Table in front of a talking head | "No table, no desk, nothing in front of him." |
| A silent character speaks | Mute that part in the edit; next time "SILENT, no voice at all". |
| Line starts late (H3) | Ask for it early; trim the head. |
| 1-2 s pause between two short sentences | Cutaway or retake. Never a speed-up or a jump cut inside the take. |
| Stretched or partial word mispronounced | Have the whole word spoken; cut in on the syllable. |
| A hyphen or ellipsis becomes a pause | Spell it as one word; one breath. |
| Non-English line split into chunks | Expected on H3; plan the cut around it, or try MAGI-2. |
| Proper name slightly off | Judge by ear; respell inside the line on the retake if the director asks. |
| Laughter, music or murmurs in the take | Strip with demucs and re-check; next prompt repeats "no laughter, no music". |
| Mask mouth or rigid prop animates | Expected on H3; cut around it or composite. |
| Screen must show real footage | Never generate it: `screen_replace.py`. |
| Product label or small print garbled | Composite the real artwork locally. |
| Flagged by moderation | Refunded. Change the staging or the wardrobe, never disguise the reference. Tell the director. |
| Unplanned crash zoom | It often helps; report it. Planned zooms go in the timeline. |
