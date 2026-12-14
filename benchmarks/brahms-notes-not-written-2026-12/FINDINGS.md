# 2.498 — the notes not written on Sean's Brahms page. STOPPED AFTER THE TRACE (24 minutes; nothing built).

Manager-written from the lane report of 2026-12-14. Branch `lane-2.498` cc64c265a (trace scripts, `voice_split_why.json`,
`unplaced_blockers.json`; no code under `tools/`). Replay of the 12-13 night slice (pages 0-1; 1731 of 1731 stored duration and
rest verdicts identical) reproduces the night's scores: 26 pitches unread, 20 wrong, 35 extra. Every bar looked at on the print by
the lane only -- not by Sean.

## Cause, and the lesson
The 26 are mostly NOT missing notes. The scorer counts "unread" by time slot: one extra or missing event early in a bar makes
every later note in it read as unread. In 18 of the 26 the head was read, decided and written at the right pitch and value, at a
shifted time; only 8 heads are really absent. They stand in 11 bars with 11 first causes.
**Lesson: count causes per BAR, not notes per kind.**

## Step 0: one row per bar
| bar | notes | first loss | really absent |
|---|---|---|---|
| Bsn 11 | 5 | a quarter-REST box over the flag and stem of the Ab2 head: the first event of the bar, it pushes all 10 real notes (written right) one beat late | 0 |
| Bsn 13 | 2 | the same kind of rest box over a flag, margin -0.05 | 0 |
| Horn 8 | 3 | the "9" of the 9/8 METER boxed as a half-note head and written D5; no meter claim at that x | 0 |
| Bsn 12 | 4 | the TREMOLO reader takes the two touching heads of a second as one slash (31.6 px thick; the page's real slashes about 17 px); both heads refused as claimed | 2 |
| Flute 12 | 4 | beam count only possible (`claimed_ink_at_tip`): value narrowed to quarter or eighth, not written | 4 |
| Horn2 8 | 2 | a real C4 head with a down stem and flag boxed as a DYNAMIC `f`; the head refused | 1 |
| Oboe 9 | 1 | doubled flag boxes give 2 flag levels: eighth or sixteenth undecided | 2 |
| Violin 12 | 1 | five stacked boxes on one flag, same | 1 |
| Timpani 8 | 1 | the stem about 1 px off its head: quarter or eighth | 1 |
| Clar 13 | 2 | all 4 glyphs in the bar's unplaced list belong to the NEIGHBOURING staves; they stop voice placing, so the shared eighth rest is written once and voice 2 is short | 0 |
| Clar 10 | 1 | the voice reader abstains: a half note with an eighth rest at one onset plus down-stem notes written as one stream | 0 |

## What turned the bars red
The report's first-loss word (`rest_clipped_by_crop`, `too_narrow`) names the first refused glyph in the bar's unplaced list. In 5
of the 9 bars whose voice placing was blocked, that list holds ONLY fragments of the neighbouring staves clipped by the cell crop.

## Where it goes (two families, neither built)
1. ONE INK READ BY THE WRONG READER: rest on a flag 7, slash on two heads 4, `f` on a head 2, a meter digit as a head 3 = 16 of
   the 26, across four readers -> 2.499 (one ink, one mark).
2. A NEIGHBOUR STAFF'S CLIPPED FRAGMENT BLOCKS THIS BAR'S VOICES: 5 of 9 blocked bars -> 2.500.
Crops: `out/print/2498-brahms-notes-not-written/` in the lane's worktree (bsn11, bsn12, bsn13, cl10, cl13, fl12, hn8a, hn8b, ob9,
timp8, vn12).
