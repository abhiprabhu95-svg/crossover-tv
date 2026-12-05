# The cover

"Thumbnail" for a crossover means the vertical social cover.

## The rules

- **9:16** (1536x2752 or 1440x2560), generated natively at 2K on an image model (Nano Banana 2.1 by default).
- **No text.** No title, no caption, no logo, not even on a brand collaboration.
- **A candid, mid-action frame grab** from the episode's own joke, as if paused on the show. Each episode a
  different moment and a different composition: repeating the same posed group across episodes was rejected as
  "they look very similar in action".
- **All the characters the director names,** faces large, every face inside the centre 3:4 crop (13-87% of the
  height) so the profile grid never cuts one.
- **Side characters do something ordinary,** not mug at the camera.
- **Send each cover as its own file.** Two covers side by side look square and read as a broken aspect ratio.
- Label variants clearly and confirm which one the director means before copying anything anywhere.

## Likeness is everything

The cover is judged on faces at full size. "Likeness is a huge issue" came from a cover whose references mixed
generated plates with real photos.

- **References: real-face sheets only** (show regulars from the library, guests cut fresh from real footage as
  large crops) plus one real still of the room. The director's own photo of the guest's look for outfit, glasses
  and hair.
- **Never a generated image in the references,** not a plate, not a take frame, not a previous cover. A generated
  cover passed back as a composition reference re-copied its own drifted faces exactly.
- Describe each face's distinctive build in plain physical words beside its sheet ("a very broad, round, heavy
  face, full cheeks; not slimmed, not younger").
- Crop every face at full size and compare against the real sheet before showing anything.
- Image models refuse some real people outright ("copyright"); those are refunded. Use the model that takes the
  person; never disguise the reference.

## Props in the cover

Branded or topical props are drawn from real references of the current design (screenshot the official
announcement page for this year's look). Small print and labels come out garbled or mirrored: check them, and map
the real artwork in locally when it matters.

## From a frame instead

When a locked clip already has the moment, a frame can be extended to 9:16: crop to about 3:2 around the people,
`cover.py pad` onto a tall canvas, fill the bands with an image model ("keep the middle band exactly as it is"),
then `cover.py paste` lays the real pixels back so the faces are never the redrawn ones. Place the frame high;
tall bands of ceiling join badly.
