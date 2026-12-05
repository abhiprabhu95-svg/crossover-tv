# Lessons log

What each episode taught, oldest first. Append new episodes at the bottom (see "Keeping it current" in
`SKILL.md`). Each lesson: the rule, then what happened. When a later lesson replaces an earlier one, edit the
earlier line to say so.

## 2026-11 · Myth king x The Office (the first episode)

- References carry identity, the prompt carries direction: a look image, a 4-6 s speaking clip and that clip's
  audio per character, tagged `@image1` / `@video1` / `@audio1`. Three 15 s generations, stitched by hand.
- Two speakers plus one silent reactor is the ceiling per clip: two speakers and a reactor across four shots broke
  the late line and the reaction.
- A prop showing a real face needs that face as its own reference ("for the photograph prop only").
- The director rejected three cold-close scripts before the fourth: pitch options, gate the script.

## 2026-11 · Comedian x The Office

- One speaker per clip when the voice matters: in a two-head clip the guest came out with Michael's voice.
- Continuity: two clips of Michael written with the same set sentence came back in two different rooms. Scene map,
  anchor clip first, plates from it (`continuity.md`).
- 2K means native 2K. Upscaling approved 768p takes was rejected outright ("i never wanted to generate and upscale in
  2k"); every clip was regenerated natively with its approved take as a performance reference.
- A signature delivery ("crazyyy") needs the performer's real clip of it, not a description.
- Shot and reverse shot: both square to camera, eyes just beside the lens; a guest turned to the side read wrong.

## 2026-11 · Family Man officer x The Office

- Build the guest's face in every plate from a sheet of six large real crops, never from an earlier generated plate:
  "doesnt quite look like manoj".
- Keep the guest seated, medium or closer: a wide walking shot lost the likeness.
- Clips of about 5 s with one line each: a take with 2.7 s of dead air had to be redone.
- An empty chair in the plate's foreground becomes a person unless the prompt says it stays empty.
- Hindi lines work written in Devanagari.
- Finish: natural Office colour of seasons 3-5, mild grain, no scanlines ("color grade has gone too over").

## 2026-11 · Cricket captain x The Office

- Every recurring cast member needs a real-face sheet: "jim likeness is lost in the last beat. completely gone".
- A guest small in a wide or in profile drifts from frame one: restage as singles.
- Real screen content is tracked in, never generated: "use motion tracking to add that. not generative".
- Some video sites serve an auto-dubbed track: take the original audio track for voice references.
- Prefer a no-mic sit-down interview: a handheld mic got copied into the shot.

## 2026-11 · Masked villain x The Office (brand collaboration)

- Talking heads never have a table in front of the person.
- People seen through blinds must be small and far: "the scale is wrong".
- One sits, one stands: shoot singles from each other's eye height.
- For an emotion the prompt cannot get, give a real clip of the character in that emotion.
- For a deadpan hold, generate a silent clip from the take's last frame.
- A character's voice is not always the actor's interview voice: "i need the deep doom voice".
- No logo on the cover, even on a brand collaboration.

## 2026-11 · CID officer x Brooklyn 99

- Eyelines into the void: "a huge problem of eyelines looking into the void instead of jake ... fix it here
  onwards". Stage the pair close with nothing between them, crop the eyes, lock the gaze in the prompt.
- Era-correct faces: Jake clean-shaven needs a clean-shaven face sheet.
- No speed-ups and no jump cuts inside a take ("i hate the speed ups"; then "the cuts in the same scenes are causing
  the scenes to jump").
- "Regen the whole scene": one continuous take beat cutting between a two-speaker take and a single.
- A physical hit needs power in the take, plus a real impact sound and a short shake in the edit.
- Open with guest and host in the same frame.

## 2026-11 · Comedy trio x Brooklyn 99

- Fresh plates, never patched: plates edited two or three times went plasticky ("Always generate fresh plates do
  not patch work existing").
- Hindi captions in Hinglish, not English, on this show.
- Level quiet lines per line, not per clip.
- Interrogation-room ambience, never the office bed.
- Voice-change tools garbled shouted Hindi: use real angry clips as references.
- A mishearing pun needs the caption spelled to sell it.

## 2026-11 · Celebrity x HIMYM

- Strictly no laugh track in any generated clip; the director adds laughs in post.
- Kling 4 gave livelier acting than H3 on one comparison; it invents voices and adds faint music.
- A guest's look from glamour photos pasted in "like a bad photoshop": make a neutral-light character sheet first,
  then generate the plate fresh.

## 2026-11 · Star x HIMYM (the second brother)

- The eyeline gate became mandatory after two takes of one line missed: "cant waste credits for this silly
  mistake". Plan with `eyeline.py`, gate the plate, then the take.
- One plate per setup per direction of look.
- On start-image models the plate's gaze is the clip's gaze; prompting a turn overshoots.
- Sitcom delivery is fast and understated: "eyes are too exaggerated and i want no gap after oooh".
- A grin breaks the guest's likeness: closed-lip smirk.
- A wink in words became a blink; a still of the wink as a must-pass image fixed it.
- Must-pass pose plates carried a body-language beat with the gaze held.
- The voice clip sets the delivery's pace: a dry interview gave dry reads; a lively talk-show clip fixed it.
- Side characters in a wide do something small (a sip, a silent laugh), never frozen.
- Laughs added in post when asked: a real audience library, ducked under speech, sparing.

## 2026-12 · Composer x The Office (Spotify Wrapped)

- Received as one of the best scripts: a real meme as the premise, the zealot treating it as a crime, a platform
  feature of the season as a regular's cutaway, the superfan, and a cold close that sets up the next guest.
- Frame 1 shows all the leads; the boss stands behind the guest, hands clasped, never touching him.
- MAGI-2 reference mode (plate as @image1 plus face sheet, voice clip and audio) carried the real voices of five
  characters; start-frame mode suits regulars with described voices.
- A police uniform with a holster was flagged twice: "No gun no police no problem". Plain clothes by default.
- Crash zooms are generated in camera as a timed beat, never in post ("bake it into the rules").
- A visitor placed "just left of the camera" produced a phantom foreground shoulder twice; "behind the camera,
  completely out of the shot" fixed it.
- A seated person talking to a standing one looks UP: "make sure her gaze is slightly looking up".
- When a scene's geography is wrong, restage it: the reception three-shot was replaced by a single of the accuser
  outside the conference room with the blinds shut.
- Covers: real-face sheets only; a generated image in the references re-copied drifted faces ("likeness is a huge
  issue"). Send each 9:16 cover as its own file.
- A mouthed line came out audible: mute it in the edit.
