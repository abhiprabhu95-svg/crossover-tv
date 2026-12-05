# Adapting Crossover-TV to any show

The method is show-agnostic. What changes per show is the camera grammar, the rooms, and which regular does which
job in the joke. Build a show pack once (`shows/_new-show.md` is the template) and every later episode starts from
it. The Office, Brooklyn 99 and How I Met Your Mother are worked examples.

## 1. Identify the format

The format decides the camera, the sound and whether anyone may look into the lens.

| Format | Examples | Camera | Look to lens | Talking heads | Sound |
|---|---|---|---|---|---|
| **Mockumentary** | The Office, Parks and Rec, Abbott Elementary | handheld, snap zooms, through blinds, pans to reactions | yes, the signature beat | yes, own spot per person | room tone only |
| **Single-cam sitcom** | Brooklyn 99, Community, Scrubs | dollies, coverage, punchy cuts, crash zoom on a reaction | no | no (flashbacks and cutaways instead) | room tone, score stings added in post only if asked |
| **Multi-cam sitcom** | HIMYM, Friends, Big Bang Theory | locked wide master + two-shots and singles from the open side of the set, flat bright light | no | no | laughs are the show's, but never generated: added in post when asked |
| **Prestige drama** | Breaking Bad, Succession, Mirzapur | slow dolly or locked frames, low key light, long holds | no | no | low room tone, silence as a beat |
| **Procedural / news / talk** | CID, a late-night desk, a news studio | studio coverage, two-shots across a desk | to the host camera only | the format's own interview | studio tone |
| **Reality / game show** | Shark Tank, Bigg Boss, KBC | multi-camera, confessionals, reaction cutaways | confessionals only | confessional booth | music-free; stings in post |

Write five bullets of camera grammar for the pack: support, coverage, cut style, sound, light and colour. This is
most of what makes the clip feel like the show.

## 2. Map the rooms

- Two to four sets, each written from real frames, never from memory: walls, windows, doors, furniture, colours,
  light source and colour temperature.
- **Draw a floor plan from above** for the main set: where the door, the windows, the furniture and each seat are.
  Every reverse angle is decided on it (`continuity.md`).
- Note the show's signature framings per set (the end-of-table wide, the mirrored booth two-shots, the talking-head
  chair against blinds).

## 3. Cast the joke jobs

Every show has the same few comic jobs. Map the regulars to them; the guest plays against them.

| Job | What they do in a crossover | The Office | Brooklyn 99 | HIMYM |
|---|---|---|---|---|
| **The authority** | introduces the guest, gives the premise a reason | Michael | Holt, Terry | Barney (as host) |
| **The zealot** | treats the premise as a crime or a mission | Dwight | Jake, Amy | Barney |
| **The superfan** | starstruck, wants the autograph or the link | Michael | Charles | Ted, Marshall |
| **The deadpan reactor** | one look to camera or one flat line | Jim, Pam | Rosa, Holt | Robin, Lily |
| **The prim one** | personal outrage at a detail | Angela | Amy, Holt | Lily |
| **The wildcard** | the out-of-nowhere line | Creed, Kevin | Hitchcock, Scully | Marshall |

Give each regular one beat that is purely them. Keep them in their canon relationships and catchphrases: those
are free laughs the audience already knows.

## 4. Pick the era

Decide which seasons' looks the episode uses and write it per character: hair, wardrobe, facial hair. Real-face
sheets come from those seasons (`references.md`). Mixing eras reads as wrong even when nobody can say why.

## 5. Sources

For each regular: one clean look frame, a 4-6 s clip of them speaking alone on screen in a few moods (neutral,
excited, annoyed), and the audio of each clip. "Best of <character>" compilations are the fastest place to find
single-speaker moments; cut to frames with only that person on screen. Record every source in a recipe file
(`shows/the-office.recipe.json` is the format) so `refs.py build` can rebuild the cast on any machine.

## 6. Know the show's risks

- **Cop and crime shows:** uniforms, holsters, badges and guns trip moderation on some models. Default to plain
  clothes; the premise never needs a weapon.
- **Multi-cam shows:** generated takes leak chuckles and murmurs from the laugh-track era the model learned. Clean
  every take, head included.
- **Shows the model knows less well:** lean harder on references: a second look image per character and a real set
  frame in every plate.
- **Non-English shows:** write lines in their own script (Devanagari worked first time) and check them with a
  transcript in that language.

## 7. Write the pack

Copy `shows/_new-show.md` to `shows/<show>.md` and fill it: world line, format, camera grammar, sets and floor plan,
cast with jobs, era and voice notes, sources, risks. Add the show to the README's list when it has run once.
