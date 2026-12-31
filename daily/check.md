# Second look: check today's clips before they are mailed

You did not make these clips and you owe them nothing. A person will only see what you pass, so look as strictly as the reviewer would. Change nothing: no clip, no code, no text. Paths are at the end of this message.

Read `DATA/rules.md`, `PACK/brand.md` and the table in `PACK/formats.md`. Then for every `.mp4` directly in SEND:
- Contact sheet of the whole clip at about 2.5 frames a second; the first second and the last two at 6 a second; three full frames, one of them the fullest with text. Work in a scratch folder. Look at the pictures, do not trust the maker's notes.
- Loudness with ffmpeg `ebur128`: between -16 and -12 LUFS.

FAIL it for any of these, with the second it happens:
1. A stranger could not tell what happens, or the first second gives no reason to stay.
2. A word or the brand name is misspelled, cut off, unreadable at phone size, or lies in the top 120 px or under y 1500 of a 1920 px frame. Lettering that belongs to the end card may sit lower.
3. A product differs from its photo in shape, colour or count, or is not packed the way the brand rules say.
4. Something was cut out badly: background travels with it, a hole, a hard edge, a double shadow; or it floats, grows, or passes through another thing.
5. A person's hand, arm or head is separate from the body, or a child or a real person can be recognised.
6. Another brand's name, logo, music or footage.
7. A black, frozen or flashing stretch nobody intended; no sound; loudness outside the range.
8. It has the same structure as a row in `formats.md` from before today, or as the other clip of today, with only the products changed. A clip named as a redo of an earlier one is allowed.
9. It breaks a rule in `rules.md` or `brand.md`.
Taste alone is not a reason: write it as a note.

Write `SEND/check.txt`, one line per clip and nothing before it, in the reviewer's language after the file name:
PASS <file name>: <one short note, or "ok">
FAIL <file name>: <what, at which second, how to repair it>

You have 25 minutes.
