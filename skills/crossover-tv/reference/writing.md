# The writers' room: zones, hooks, scripts

The script is the episode. The best-received episodes all had one thing in common: a premise the audience already
half-believes, played completely straight by characters who stay exactly themselves. Nothing is generated before
the director approves the pitch and then the script.

## 1. The pairing: guest x show x zone

Every episode is three choices. Pitch them together.

- **Guest:** a real person or a famous character with a public persona the audience knows in one sentence.
- **Show:** the world they walk into (any show; see `show-adaptation.md`).
- **Zone:** where the joke comes from. Cast a wide net across zones; the best pitches usually cross two.

| Zone | The guest's ... becomes a mundane problem | Example that ran |
|---|---|---|
| **Meme / internet lore** | a running joke about them online | A composer who "appears in everyone's year-end music recap" is interrogated for it |
| **Platform moment** | a feature or season everyone is posting about right now | The recap app's new "audio twin" feature becomes an office regular's personal outrage |
| **Signature role** | their most famous film or TV character | A CID officer runs a stolen-yogurt case with his catchphrase procedure |
| **Myth and epic** | a legend's defining trait | A ten-headed king is "finally someone who can multitask" |
| **Public persona** | how they are known off screen | A celebrity famous for paid photo appearances is booked for one photo |
| **Catchphrase and canon** | the show's own catchphrases, family, running gags | A star becomes the host's secret half-brother; the catchphrase is split between them |
| **Language and mishearing** | a bilingual pun the show's cast cannot hear | "How 'bout you?" heard as "boat" |
| **Sport and craft** | the mechanics of what they do | A cricket captain runs a team meeting like a death over |
| **Routine and body** | their famous habits | An action star blends a protein shake through a briefing |
| **Trend tie-in** | this week's news, season, release | Ride it only when the joke works without it |

Pitch rules:

- **Two or three options per joke** and per cold close. The director has turned down whole drafts as "weak
  script. Not fun"; more options, not more polish.
- **Run the critic** (section 6) on every candidate before it reaches the director. Never pad a list with weak ones.
- **Research a trend before using it.** For a platform moment, find what the feature actually is this year and
  build on the real thing.
- **Use the exact public name** of the thing ("Spotify Wrapped", not just "Wrapped").

## 2. The hook frame

The first frame decides whether anyone watches. Rules from finished episodes:

- **Frame 1 shows the guest and the host together,** in the show's most recognisable room, already mid-scene. "The
  opening needs Holt and Pradyuman in the same frame." An episode was rebuilt to open on a wide with all three
  leads visible.
- **Open on someone already speaking,** never on a walk-in or a door. Walk-ins were trimmed off in every edit.
- **The first line states the premise** in the show character's voice, within about 5 s: "Every December, you
  appear in literally everyone's Spotify Wrapped. Explain!"
- **The guest's first answer is the first laugh,** calm and short: "I didn't appear. I was always there."
- **Hook staging:** the host's most characteristic pose (the interrogator leaning on his fists, the boss beaming
  behind the guest) and the guest's most recognisable look. Faces big enough to read on a phone.
- **A cold open may flip the order:** the funniest image first, then "fifteen minutes earlier".

## 3. The beat engine

Most episodes are 35-60 s, 8-14 clips. The shape that keeps working:

1. **Hook (0-6 s):** premise line in the show's world, guest's deadpan answer.
2. **Escalation (6-20 s):** the show character presses with "evidence" in character (printouts slammed on the
   table, a procedure, a roll call). The guest answers once more, calmer than before. A crash zoom to a reacting
   regular, one line.
3. **Cutaway (talking head or another regular, 6-10 s):** a second angle on the premise, ideally a fresh real-world
   detail, given to a regular whose character makes it funnier (the prim one outraged, the boss starstruck).
4. **Turn (10-15 s):** the premise widens: a second guest appears, or the stakes flip.
5. **Cold close (5-8 s):** a silent beat or a one-line threat that sets up the next episode ("You're next." to the
   second guest), ending on a reaction with a crash zoom.

Each regular gets one line or one reaction that is purely them. One reaction line per regular, in character, beats
three lines from the lead.

## 4. Writing the joke

What the director approved and rejected, across episodes. Treat as taste until told otherwise:

- **Works:** the guest's lore becomes a mundane office or precinct problem and everyone plays it straight. The show
  character stays fully in character (the boss wants rid of HR, the zealot investigates, the sergeant guards his
  yogurt). The guest speaks like themselves in a relaxed interview, never in their film voice.
- **Works:** a regular's canon relationship or catchphrase as the button ("Okay! She's my girlfriend.").
- **Works:** a silent ending: a look to camera, a photo slid across a desk, a freeze mid-sip, a stare. A silent hold
  was judged funnier than a button line.
- **Rejected:** on-the-nose power lines, wordy puns, the guest acting like a villain instead of a newcomer, product
  praise (a product is used in character and nobody praises it), business before a line ("i dont want the drinking
  intercut. Directly ..."), a regular physically handling the guest ("take his hands off him").
- **Original dialogue only.** No recycled lines from the show or from the reference clips.
- **Lock the director's own lines verbatim** when they give them.

Delivery notes that go into every script:

- Sitcom delivery is **fast and understated.** No widened eyes, raised brows or dramatic beats. A finish time for
  every line.
- **Write the intention,** not only the words ("anticipative, like he wants someone to complete it for him").
- **Spelling steers the read.** A hyphen or an ellipsis becomes a pause ("suit-up" paused three times; write
  "suitup"). Write a short line as one breath.
- **Stretched or partial words:** write the whole word and cut on the syllable.
- **Captions sell a mishearing:** spell the caption the way the joke needs it.

## 5. Speech budget and clip shapes

About **2 words per second** of the window a character gets, plus a 0.7 s hold after the line. A 15 s clip
carries 22-28 spoken words in total. Over budget and the model drops or slurs the last line.

- **One speaker per clip when the voice matters.** Two speakers in one clip swapped voices.
- **About 5-8 s per clip,** one line each; a talking head gets its own clip.
- **Two speakers plus one silent reactor is the ceiling** per clip on reference models.
- **Merging is allowed** when it is one beat: a line, an in-camera crash zoom, the reply.
- Generate a little longer than the slot with a settled hold at the end, so the edit has room.

Clip shapes that work:

| Shape | Speakers | Notes |
|---|---|---|
| Wide hook | 1 + silent leads | All leads in frame, one premise line |
| Single with line | 1 | The workhorse; plate-matched |
| Line + crash zoom + reply | 2 | One beat merged; the zoom is a timed beat |
| Talking head | 1 | Own spot per person, eyes just beside the lens, no table |
| Silent reaction / freeze | 0 | Start-frame model, cheap, often the button |
| Wide physical payoff | 0-1 | High five, clink; side characters doing something small |

## 6. The critic pass

Before pitching, score every candidate 1-10 on four axes, honestly, as an outside reader would:

| Axis | Question |
|---|---|
| **Logic** | Does the premise make sense in one sentence, and does the show character have a real reason to act? |
| **Humour** | Is there a real laugh, not just a reference? Is the guest's line funnier than the setup? |
| **Shareability** | Would someone send it to a friend who knows the guest? Is frame 1 readable on a phone? |
| **Context** | Does it fit both the guest's actual persona and the show's actual characters? |

Keep a candidate only if every score is at least 7 and the average at least 7.5. Show the scores in one line
beside each pitch. If nothing passes, say so and pitch again; never pad.

## 7. Scripts that worked

Shapes from finished episodes (full lessons in `lessons-log.md`):

- **Composer x The Office (Spotify Wrapped interrogation).** Dwight grills Pritam in the conference room for
  being in everyone's Wrapped; "Well, I do rap sometimes" into a crash zoom on Michael's "Can I get the link?";
  Angela's audio-twin talking head ("I have nothing in common with that child of satan"); Michael's "Pritam is the
  lightning, Arijit is the thunder"; Arijit at reception; Dwight's talking head on Arijit's "retirement"; cold
  close "You're next." with an in-camera crash zoom. Meme + platform moment, second guest as the cold close.
- **CID officer x Brooklyn 99 (stolen yogurt).** Holt introduces him; "Someone in this room is hiding something";
  he reads the missing spoon; "Terry, break the door"; Jake inside with the yogurt: "Okay. This looks bad." Signature
  procedure applied to a petty crime; he speaks only Hindi and nobody reacts to the language.
- **Comedy trio x Brooklyn 99 (interrogation).** One blames the other, the other denies, Jake asks the third "How
  'bout you?", he hears "boat". Crash zoom on Jake, silent hold. Part two repeats the device ("binder" heard as
  "bandar") and ends on a regular's canon relationship.
- **Action star x Brooklyn 99 (the briefing).** He blends a protein shake through Terry's briefing; one in-character
  reaction per regular; button: Terry and the guest clink shakes.
- **Star x HIMYM (the second brother).** Barney introduces his secret half-brother ("Mom travelled. A lot."); the
  guest's recent spy role becomes "It's classified"; the catchphrase is split between them; high-five wide.
- **Celebrity x HIMYM (the booking).** Barney books a celebrity famous for paid photo appearances; mostly silent
  physical payoff; 26 words in total.
- **Myth king x The Office (the new hire).** "Ten heads. Finally, someone who can multitask." The kidnapping lore
  becomes "I'm trying to move on". Ends on Michael sliding HR's headshot across the desk.
