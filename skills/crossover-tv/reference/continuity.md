# Continuity: one room, mapped before any prompt

A scene generated as several clips only cuts together if every clip was told the same room, the same camera
setups and the same state. Words alone do not hold it. Two clips of the same person written with the same set
sentence came back in two different rooms, because one took its background from a talking-head look image. Do
this for every scene with more than one clip, before writing a prompt.

## 1. Floor plan

Every show pack carries a floor plan of its main sets (see `shows/*.md`), seen from above. Place each person on
it and decide what is behind each camera **before** any plate.

- Opposite (reverse) angles must show different walls. Two setups in one room never share the same door, window
  or framed print behind them.
- Check where things are: the TV, the door, the counter, who sits where. "Make sure spatial awareness is
  maintained in terms of where the tv is" was a correction, after a reverse put the room on the wrong side.
- When a scene's geography is wrong, change the staging, not the plate. A reception three-shot put the receptionist
  outside her own counter; the fix was a single of the accuser outside the conference room, blinds shut, and the
  accused's existing reaction shot.

## 2. Scene map

Write `scene-map.md` in the episode folder (template in `templates/scene-map.md`):

- **Geography sentence.** Where everyone is relative to each other and to the room.
- **Camera setups.** Name each (A, B, W, TH-M ...). All setups stay on one side of the line between the two people
  who talk (the 180-degree rule), so screen directions never flip.
- **Eyelines.** For every line: who it is said TO. Computed, not guessed (section 3).
- **Behind each setup.** What is in frame behind each person. This is what the model invents otherwise.
- **State ledger.** Per clip, the state at its first and last frame: wardrobe, props and where they are, posture,
  hands (on the table, clasped, never touching someone). The last frame of one clip is the first frame of the
  next clip in that setup.
- **Locked plates and locked takes tables,** filled in as the episode goes.

## 3. Eyelines: the gate before any paid video

A speaker playing his line out into empty space, or at the wrong person, wastes a take. The director's words:
"cant waste credits for this silly mistake". Mandatory before ANY paid video:

1. `eyelines.json` beside the scene map: every seat, every camera position, every line's listener
   (format in `templates/eyelines.json`).
2. `python scripts/eyeline.py plan eyelines.json` prints, per clip, the listener's direction in degrees off the
   lens and in words. Use its answer in the plate and the prompt; never write "frame-left" from memory.
3. `python scripts/eyeline.py gate eyelines.json` on the plates. A failing plate is regenerated (a plate costs a
   fraction of a clip). Then crop both eyes at full size on the plate and look.
4. On start-image models (MAGI-2, Kling) the plate's gaze IS the clip's gaze. Asking for a turn in the prompt
   overshoots (asked to come +19 to centre, it landed at -37). Prompt "keeps looking exactly where the start image
   looks", and still name the listener.
5. After the take: `eyeline.py gate --takes` plus eye crops every half second, before the director sees it.
   Tinted glasses, profiles and wide shots fool the measurement: judge those by eye and say so.

Staging that holds an eyeline:

- **Two people talking in one frame:** about an arm's length apart, nothing between them, faces three-quarter to
  each other, chest-up two-shot. Lock it in the prompt: "his head, eyes and pupils stay aimed at <name>'s eyes
  every second, never at the camera, never into space."
- **Shot and reverse shot:** each person square to their camera, eyes just beside the lens on the side of the other
  person. A guest turned 30-40 degrees to the side read as "looking towards the side".
- **One sits, one stands:** shoot singles from each other's eye height (low on the stander, high on the sitter);
  the sitter's gaze is visibly UP. No over-the-shoulder with heads at equal height.
- **A single looking both ways** across a scene needs a left plate AND a right plate.
- **Talking heads:** eyes just beside the lens at the interviewer, never into it, never at a table: no table, no
  desk, nothing in front of the person; a plain chair, hands on the thighs.

## 4. Anchor first, then plates

Never submit all the clips of a scene at once.

1. **Plate per setup,** generated fresh from the real-face sheets, the look images and a real frame of the set,
   approved by the director before any video.
2. **Anchor clip first:** the hardest clip in each setup (the prop action, the costume change). Review it.
3. **Plate the rest from it:** pull a neutral frame with `refs.py still` into `plates/`, and give it to every other
   clip in that setup as the first image, "the exact frame this shot must match: reproduce this camera position,
   lens, framing, set and lighting", followed by a list of what is visible. Add "locked camera, no zoom, no pan"
   unless a move is scripted.
4. **Hook-ups:** for a clip that continues an action, use the last frame of the previous clip as the plate and end
   the new clip on the pose the next one starts with.

Plate rules:

- **Fresh plates, never patched.** A plate with drifted likeness is regenerated whole from real references, two or
  three variants to pick from. Chained face edits smear texture and add artifacts.
- **A locked plate may serve as the layout reference** for a new angle or a wardrobe change; that is a fresh
  generation, not a patch.
- **Change one thing per plate edit** ("change only what he wears", "close the blinds"), and name everything that
  must stay.
- **Clean frame:** "no logos, watermarks or text". Things the model loves to add uninvited: a person in an empty
  foreground chair, a dark shoulder at the frame edge, people behind blinds at the wrong scale (people seen through
  blinds must be small and far), extra heads, a table in front of a talking head.
- **Wardrobe follows the script, then the moderation.** A uniform with a gun holster was flagged twice on one
  model; the director switched the character to his normal suit, and every plate with the uniform was redone
  before its clip.
- **Must-pass pose plates** for a big gesture (fist pump, raised palm): one plate per pose, gated for eyeline and
  likeness, passed as "the video must pass through @image2 first and then @image3", with times. End the last pose on
  the first pose of the next shot so the cut joins on the action.

## 5. Check before sending

`python scripts/continuity.py takes/a.mp4@0:3.6 takes/b.mp4@0:1.6 takes/c.mp4` puts the clips side by side in
story order (first, middle and last frame of the part used). Read across each row and down each cut point: same
room for the same setup, opposite eyelines across the cut, props and wardrobe matching, light from the same side.
A mismatch is reported as a break and fixed before the director sees it.

Talking heads are exempt from matching each other (each person has their own interview spot) but match themselves
across scenes: reuse that person's talking-head plate.
