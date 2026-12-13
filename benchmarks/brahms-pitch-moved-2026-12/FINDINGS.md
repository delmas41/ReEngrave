# 2.467 — the Brahms pitches that moved between the last two nights, and whether a printed natural is written a flat (STAGED, read-only)

Manager-written from the lane report of 2026-12-13 (the hook refuses a lane's own FINDINGS write). Branch `lane-2.467` 42b77f21c; main
b103295d6 (nothing under `tools/omr` changed since the night tree adb758760, so the night's saved re-exports are current main). Scripts
here: `moved.py`, `slice.py`, `naturals.py`, `crops.py`. Print checks are the lane's (OURS) unless marked Sean. The manager looked at the
first tile sheet: in tiles 1, 2, 6-9 a natural printed in a column beside a sharp before a chord is plainly on the print.

## Cause and lesson
- The 136 moved pitches have two causes. 111 come from the clef readers in the GATHER page-wide pass (`clef_pagewide.py`): 87 are mid-line
  clef changes now read from their ink (2.453) and are right; **24 come from ONE bass clef at a system start now read as a treble clef, and
  are wrong, all written plain.** The rest: 19 part key (2.432), 6 tie reads.
- **Printed naturals are NOT mostly read as flats.** On Brahms p4 the file writes 148 of 150 printed naturals as naturals (the bar-truth
  session's own p4 draft also has 148 of 150). The claim most likely came from how its sheets were drawn before 46c425fab (ours, not proven).
- **Lessons:** a claim from a tile-drawing session is a lead to check against the file; here it was false. And sorting a move by "which
  landing" hides the cases where the same reader went wrong (2.453: 87 right, 24 wrong).

## Part A: the 136 moved pitches (place-matched by `diff_arms` on the night's own symbol files)
| mechanism | notes | moved right | moved wrong | still wrong | plain / blue |
|---|---|---|---|---|---|
| mid-line clef change read from its ink (2.453) | 87 | 87 | 0 | 0 | 78 / 9 |
| p22 Vc system-start bass clef read as treble | 24 | 0 | 24 | 0 | 24 / 0 |
| part key (2.432), p11 Cl | 19 | 8 | 0 | 3 | 17 / 2 |
| arc now read as a tie, carries the natural | 3 | 3 | 0 | 0 | 3 / 0 |
| p26 Fl tie lost + twin head | 3 | 0 | 3 | 0 | 2 / 1 |

- Clef changes: the printed clef was seen on all 9 staves; 12 notes checked one by one, 75 only through their staff's clef.
- p22 Vc: verdict `staff/22/1/9` went bass (7.0) -> treble (4.5), witnesses `clef_column` + `g_curl`, function `read_g`. The print shows a
  bass clef and no other clef in the line. Likely source 2.453's "small G by own ink" branch (ours, from the code, NO REPLAY). The only
  clef verdict that changed on the 15 pages sliced.
- Part key: 12 sampled; 1 undecided (a tie), 7 not checked. The 3 still wrong each have a printed flat never boxed, or boxed as an arpeggiato.
- Tie carry: 1 of 3 checked by Sean (Brahms p1 Fag bar 11).

## Part B: printed naturals (Brahms leads from the bar-truth FILLED pages = that session's reading, not Sean's; Litolff and Brahms p1 = Sean)
| page set | right | wrong | unmatched |
|---|---|---|---|
| 8 Brahms filled pages, printed naturals | 587 | 24 | 5 |
| same pages, naturals in force | 104 | 7 | - |
| Brahms p1, Sean's truth | 70 | 4 | - |
| Litolff p2, Sean's truth | naturals 29, sharps 4 | naturals 7, sharps 3 | 3 |
| Litolff p3, Sean's truth | naturals 29, flats 19 | naturals 10, flats 7 | 6 |

First stage that goes wrong, Brahms (22 signs behind the 24 wrong rows): detector never boxed the sign 6; boxed but read as another sign 4
(one is p1 Vc bar 9: the natural boxed as an arpeggiato, then `cv_page_accidental_ink`'s family reader called it a flat -- literally "a
natural read as a flat", once); the sign's ink grew into the sharp beside it, so its height was measured 1.5-2.5 steps off and the owner found
no note 3; owner refused although the sign was read right 3 (out of reach in a second column; ambiguous height; no owner verdict); owner
bound to an unwritten twin box 1; a word ("ff") claimed the sign's ink 1; not settled (no sign visible beside the note) 4.
Litolff, same families: never boxed 6, read as another sign 3, owner refused 2, accidental not carried over a tie into the next bar ~2
runs, a head one step off 1 (Vl II 20). In 2-3 cases Sean ruled a natural from the harmony where no sign is printed (Ob / Vl II 21): the
program was not wrong there. **One set of causes on both plates -- not one cause, not two.**

## Ranked causes (signs on the print)
1. **A natural standing next to another sign before a chord or a second is lost** (not boxed, read as a flat, its ink grown into the
   neighbour, or beyond the owner's 1.75-space reach). GATHER detector + `accidental_staff_position`; ADJUDICATE
   `adjudicate_accidental_owner`. 11 Brahms + 1 Litolff = 12 on 10 pages; 9 plain, 3 blue.
2. **A single sign printed before a note is never boxed** (detector). Brahms 2 naturals + 3 flats (the p11 Cl cases), Litolff 6 = 11; 10 plain.
3. **A system-start clef read as treble** (`clef_pagewide.read_g`): 1 clef, 24 notes, all plain.
4. Under ~10 each, named only: a single sign boxed but read as another 5; owner refused or bound to the wrong box 3; word claim 1; tie
   not carried ~5 notes.

Tile sheets (box on the note; nothing of ours drawn), in the lane's worktree `agent-a301da52cc5ceaacd/out/print/`:
`2467-natural-beside-a-sign/sheet.png` (12), `2467-sign-never-boxed/sheet.png` (11; 3 dropped where no sign is visible), keys `2467-keys/`.

## Not done
75 clef-change notes and 7 part-key notes not checked one by one. The Brahms leads (filled pages other than p1) are not Sean's truth. The
p22 clef cause has no replay. Whole-movement counts of causes 1 and 2 (the figures are from 10 pages).
