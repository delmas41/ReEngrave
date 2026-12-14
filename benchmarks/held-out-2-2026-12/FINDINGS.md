# 2.471 — held-out check 2: what holds and what breaks on a third publisher (read-only; STAGED, no flag set)

Manager-written from the lane report of 2026-12-13 (the lane's hand-back tool failed; the report came as plain text). Branch `lane-2.471`
d7eb8014e; scripts beside this file; records in `library/_shared-records/held-out-2471/`. Scans: Dvorak 9 (Simrock) p4-10, Tchaikovsky 4
p2-5, Dvorak 8 (Novello) p4-7. NOT run: Schumann 2 (Peters) -- out of time.

## Cause and lesson
- Off our two plates, what breaks is the readers that need a PAGE-WIDE fact: the system meter, and the clef -> key chain behind it. Heads,
  rests, accidentals and slurs read well.
- Meter digits go unread at system starts and nothing downstream recovers. On Simrock `adjudicate_movement_start` cut "movement 2"
  mid-Allegro at p7/0; the meter carry never crosses that boundary, so all 1159 bars after it have no meter.
- **Lesson:** we measured readers on marks and never asked whether the page-wide header survives a new engraver. A header reader is
  tested on a third publisher's system starts before its next landing.
- Sean's Simrock labelled cells are detector TRAINING data: recall there says nothing. The one unseen Simrock page, p4, has no labels.

## Reach (the exporter's coverage report; NOT checked against the print; the reference encoding not used)
| | bars red / partial / total | notes written | parts named | blue notes |
|---|---|---|---|---|
| Simrock | 103 / 114 / 1607 (375 no meter) | 2639 of 3924 (67%) | 15 / 15 | 786 (567 `fill_clef_gap`) |
| Tchaikovsky | 60 / 101 / 399 (128 no meter) | 305 of 697 (44%) | 15 of 62 staves | 140 |
| Dvorak 8 | 0 / 0 / 561 (none assessable) | 486 of 702 (69%) | 17 / 17 | 93 |

Header reads at system starts:
| | clef | key | meter |
|---|---|---|---|
| Simrock (12 systems, 180 staves) | read 102, guessed 74, narrowed 4 | read 76, guessed 98, abstained 6 | read 1, abstained 11 |
| Tchaikovsky (4 systems, 62 staves) | read 50, narrowed 7, guessed 1, abstained 4 | read 45, guessed 11, abstained 6 | read 3, abstained 1 |
| Dvorak 8 (4 systems, 68 staves) | read 20, guessed 40, narrowed 7, abstained 1 | read 7, guessed 57, abstained 4 | read 0, abstained 4 |

## What broke, by reader (looks are the lane's unless marked)
1. **Meter digits and the system meter** (GATHER header). Simrock p4 reads `timeSig4` over `timeSig8` on 14-18 staves; the template scores
   4/4 at 0.496, just under the 0.5 floor, and 4/8 IS NOT A CANDIDATE. The print shows 4/8 (manager looked: `p4_s0.0_header.png`, a treble
   clef, one sharp, 4 over 8). Dvorak 8 p4: the glyph reader fired on 5 of 17 staves, the system abstained; p5-7 abstain too.
2. **Clef at the line's start** (GATHER header, C-clef locator among them). Simrock: 78 of 180 staves got no clef read (57 no candidates,
   21 below the margin floor) though the clef is printed on every staff (manager looked at `clef_p8_s0.4.png`: a plain treble clef). INFER
   filled them and matched the print in the 6 crops the lane viewed. The key reader then abstains `needs_clef` -- about 78% of the blue
   notes. Dvorak 8 read only 20 of 68 clefs.
3. **Notehead `too_narrow` refusals** (a cut-off tuned on two plates). Tchaikovsky refused 132 heads 0.5-1.0 staff space wide against a
   1.1 median for kept heads; Simrock 70. The first crop is plainly a full head.
4. **`is_a_dot` refusals.** Tchaikovsky 53; 2 of the 3 viewed are full heads.
5. Staff extent starting right of the real staff (Simrock p7 s0 st3: x=607 against about 270). Hypothesis only; not checked.
6. `owned_by_another_staff`: 543 drops on Simrock. Not checked.

## What held
Head, rest, accidental, slur and dynamic reading on the Simrock labelled cells (training cells: notehead 70/70, rest 19/20, accidental
15/15, key accidental 8/9, clef 8/8, dynamics 15/15, slur 14/14, tie 1/2, hairpin 0/1; class agreement 1.0 on matched boxes); the 2.98 /
2.99 rest rules on Dvorak 8 and Tchaikovsky. The same scorer passes on Brahms p0 (owner 376/376, position 374/375).

## 17-tile replay (Sean's October answers, by place, a new script; verdicts OURS)
13 of 17 replayed. Dvorak 8 tiles 1, 3, 4, 6, 9, 15 right (1 and 6 were wrong in October; 6's tuplet marking not checked). Tchaikovsky
2, 12, 14, 16 right; tile 8 gone (nothing read there). Right->wrong 0 on the tiles judged. The meter, flat and tremolo tiles (Dvorak 11,
13; Tchaikovsky 5) count as NOT CHECKED. Schumann tiles not replayed.

## Readers that need a third publisher's pages before their next landing
1. The system meter reader, the carry across movement starts, `adjudicate_movement_start`. 2. The clef reader and the key reader that
waits on it. 3. The `too_narrow` and dot refusal gates.

Crops in the lane worktree `agent-aaf5e2c993887a1f1/out/print/2471-simrock/`, `2471-tchaikovsky/`, `2471-dvorak8/`. Not done: the Schumann
scan and tiles; key-reader crops; any check of the reach counts against the print.
