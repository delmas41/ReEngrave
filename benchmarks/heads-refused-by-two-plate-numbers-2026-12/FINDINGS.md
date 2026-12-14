# 2.508 — heads refused as too narrow or as a dot on Tchaikovsky 4. STOPPED AT THE TRACE (nothing built).

Manager-written from the lane report of 2026-12-14 (Opus). Branch `lane-2.508` 255088d88: `probe/` scripts and
`seeded30.key.json` here; sheets in the lane's `out/print/2508-tchaikovsky/` (`seeded30.png`, zoom sheets; red = the refused box,
green = a kept head box, blue = a box refused for another reason). No gather: the 2.471 Tchaikovsky record replayed (0 OCR
timeout lines). The head / dot / neither calls are the lane's look at the print, not Sean's.

## Cause, and the lesson
THE DETECTOR'S BOX, NOT THE NUMBER. On Tchaikovsky 4 (Jurgenson) the detector boxes only part of a full printed head, often
shifted off it, and gives filled black heads the half-note class; both refusals then measure that box. The heads are not
narrow: head ink 1.16 staff spaces wide (median of 478; Litolff 1.46, Brahms 1.40), the ink under the refused boxes 1.14, the
refused boxes 0.68. A floor scaled to this plate's own heads (0.81 sp) would still refuse 87 of the 132. Every sampled
`is_a_dot` box (7 of 7) is a half-note-class box on a black head: letting them through writes half notes on black heads. Many
heads on these pages have no box at all.
**Lesson: a refusal count from the record says where a head stopped, not why. 2.471's "a cut-off tuned on two plates" was a
guess about the number; the refused box beside the head's own ink on the print answered it in minutes.** Both refusals, and
`head_ink` (its windows are placed by the box), measure the box, not the mark (CLAUDE section 4).

## Where each refusal is decided (STAGED ADJUDICATE, `notehead_precision.py`)
| refusal | rule | set by |
|---|---|---|
| `too_narrow` | a `noteheadBlack*` box under `TOO_NARROW_MIN_SPACES` = 1.0 of the cell's own staff space | `benchmarks/omr-notehead-width-2026-09` (Litolff + Breitkopf; crops read by a model, not Sean; it warns width varies by era of plate) |
| `is_a_dot` (`OMR_DOT_FOLLOWS_NOTE`, ON) | any notehead box at most 0.75 sp on both sides | ROADMAP 2.59, stated before any count |

## Step 0 (a seeded 30 of the 185, `random.seed(2508)`)
| refusal | fires, Tchaikovsky p2-5 | sample: real head lost / read elsewhere / dot / neither | real heads lost, scaled | on our plates |
|---|---|---|---|---|
| `too_narrow` | 132 | 15 / 2 / 1 / 5 of 23 | about 86 | Litolff p1-4: 0 real of 10 fires; Brahms p0-2: about 5 of 20, all small notes (grace and after-grace notes, four in Sean's p1 bar truth, bar 8); his judged tiles: 1 real head refused (Litolff `glyph/14/0/9/2/3`), 2 rightly kept out |
| `is_a_dot` | 53 | 6 / 1 / 0 / 0 of 7 | about 45 | 0 fires on Litolff p1-4 and Brahms p0-2 |
Refusal rate: Tchaikovsky 185 of 697 boxes (27%); Litolff 10 of 2392; Brahms 20 of 2268.

## Verdict
Both numbers pass the count bar, but no rule a musician would say gets the heads back: the plate-scaled floor leaves 87 of 132
refused, and admitting them by ink width writes box-centre pitches, half notes on black heads and a beam-stem join as a head.
The first loss on this plate is the detector (weights route by input domain; this publisher is outside what production saw).
Smaller, separate: on Brahms the 1.0-space floor refuses printed grace and small notes (about two thirds size by convention),
about 5 on p0-2 -- under the build bar. Not run: any gather, any tiles, whether a refused head is revived later.
