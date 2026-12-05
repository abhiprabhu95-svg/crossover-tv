# Show pack: The Office (US)

## World line

`live-action fictional AI comedy parody of the US sitcom The Office, 2006 single-camera mockumentary look` at
Dunder Mifflin, Scranton. Seasons 2-4 by default (Michael with the fuller seasons 3-4 hair and navy suit); decide per episode.

Run seven times. Format: mockumentary. Looks into the lens and talking heads are part of the grammar.

## Camera grammar

- Handheld documentary crew: slight drift, small reframes, an occasional short push-in on a reaction.
- Talking heads: one person, seated in a plain chair, straight-on, chest-up, eyes just beside the lens at the
  interviewer, own spot per person (Michael: green wall and blinds; Dwight and Angela: beige wall, blinds at frame
  right). No table in front of them, ever.
- Signature moves: a look to the lens after a line; a handheld crash zoom onto a reaction (generated in camera);
  watching someone through the conference room blinds.
- Hard cuts only. No transitions, no score, no laugh track. Quiet room tone, footsteps, paper, phones.
- Flat fluorescent light, muted colours, modest contrast. Beige carpet, grey-green walls, wood trim.
- Reactions are small: a look to the camera, one eyebrow, a closed mouth.

## Sets

| Set | Words that worked |
|---|---|
| Bullpen entrance | "ordinary office glass entrance, venetian blinds, beige carpet, filing cabinets and cluttered desks" |
| Conference room talking head | "seated for a documentary interview in the office conference room, venetian blinds, wood trim, muted office background" |
| Jim's desk | "seated at his desk", monitor, desk phone, paper trays behind |
| Michael's office | "wooden office desk, computer, desk phone, scattered paperwork, window blinds and framed office certificates", glass wall to the bullpen |
| Conference room | pale wood oval table, beige walls, a TV cart and a purple framed print on the end wall, a glass wall with white blinds and a wood door onto the bullpen (the "Drug Testing" interrogation set) |
| Reception | curved counter with a pale green top and wood front, the receptionist seated behind it with a monitor, binders and grey filing cabinets behind her, a plant; the visitor stands on the lobby side, lobby wall with posters, coat stand, armchair and lamp table behind him |

**Floor plan (from above, street windows along the top):** Michael's office top-left of centre, desk facing the
bullpen, glass wall and door onto it. Conference room top centre, right of Michael's office: long oval table,
exterior windows on the top wall, door at its bottom-left corner onto the bullpen. Reception: the curved desk at
the left of the bullpen near the front door. Stairs and elevator lobby top centre-right; kitchen and break room
below them; annex on the far right; bathrooms bottom centre; the open bullpen in the middle. Reverse angles in one
room must show different walls.

## Cast

Descriptions are the ones used in the proven prompts. Voice words describe delivery; the voice itself comes
from the audio reference.

| Character | Look to preserve | Voice and manner | Library folder |
|---|---|---|---|
| Michael Scott (Steve Carell) | early-series slicked hair, white or light-pink business shirt, patterned tie | distinctive American voice; bright, self-satisfied, eager; comic pauses; hesitant and earnest when scheming | `the-office/michael` |
| Dwight Schrute (Rainn Wilson) | center-parted brown hair, metal-rim glasses, pale gray-blue shirt, patterned tie, stiff upright posture | dry, slightly nasal, clipped, self-important; suspicious and territorial while trying to sound procedural | `the-office/dwight` |
| Jim Halpert (John Krasinski) | youthful face, tousled brown hair, white shirt, loosely knotted dark tie | usually SILENT: looks from the event to the camera, tiny eyebrow lift, flat closed-mouth deadpan | `the-office/jim` |
| Toby Flenderson (Paul Lieberstein) | balding, short light reddish hair, pale skin, mild tired expression, business shirt | used so far only as a printed photo prop | `the-office/toby` |

| Pam Beesly (Jenna Fischer) | long wavy auburn hair, cream cardigan over a lilac striped shirt | soft, dry, friendly; matter-of-fact | `the-office/pam` |
| Angela Martin (Angela Kinsey) | blonde hair pulled back, lilac cardigan, round white collar | tight, prim, slightly high; personal outrage | `the-office/angela` |
| Creed Bratton | grey swept hair, odd layers | mumbled non sequiturs | `the-office/creed` |
| Kelly, Darryl | per episode | per episode | `the-office/<name>` |

Joke jobs: Michael = authority and superfan; Dwight = zealot, interrogator, self-appointed sheriff; Jim and Pam =
deadpan reactors (one look to the lens); Angela = prim one; Creed and Kevin = wildcards. Dwight's default wardrobe
is his normal suit (olive-brown suit, sage shirt, grey striped tie, wire glasses), not the deputy uniform: a
holster was flagged by moderation.

Add others (Stanley, Oscar, Andy, Ryan) on first use, each with a real-face sheet from the chosen seasons.

## Reference sources used on the first run

Each library folder holds `look.jpg`, and for speakers `voice.mp4` plus `voice.mp3`, with a `source.json`.

| Character | Source | Seconds | Use |
|---|---|---|---|
| Michael | youtube.com/watch?v=nxD1LAOabAw (Office talking heads) | still 4.0; clip 0.05-6.05 | look, voice, pleased delivery |
| Dwight | same video (he starts at 20.02) | still 20.4; clip 20.1-26.1 | look, voice, defensive delivery |
| Jim | youtube.com/watch?v=cmJudQW0GwM (reaction compilation) | still 4.8; clip 0.1-2.2, muted | look and silent reaction |
| Toby | static.tvmaze.com/uploads/images/original_untouched/4/11329.jpg | image | photo prop |

All of these are in the library as of 2026-11-15, with the words each voice clip contains in its `source.json`.
Voice clips are level-lifted to a -3 dBFS peak by `refs.py clip` (the raw clips sat near -30 LUFS).

A different mood needs a different clip of the same character: Michael announcing something to the room,
Dwight shouting, Jim actually speaking. Add them beside the first as `voice-<mood>.mp4`.

## Guests

| Guest | Look | Face | Voice | Library folder |
|---|---|---|---|---|
| Raavan (Yash) | approved office frame from the director's cut (`office-look.jpg`); original was the official trailer youtube.com/watch?v=74nF-FWAS6M at 152 s, right 52% of frame | THR India interview youtube.com/watch?v=hhqTOktrsAc, frame near 77.5 s, logo cropped out | same interview, 74.9-79.1 s: natural Indian English, calm, deep, matter-of-fact | `guests/raavan-yash` |

Raavan lines that keep him right: "thick black beard, long dark hair, forehead markings, tall ornate gold
crown, intricate gold armor, one visible head", "natural conversational voice, not a theatrical growl",
"lowering his crown to clear the doorframe", "armor looks physically present in mundane office light".
