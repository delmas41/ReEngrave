# ROADMAP 2.421: ties and slurs read on the page and never written, and where each is lost (STAGED, read-only)

The manager committed this file from the lane agent's report of 2026-12-11. The lane's own write was refused by the
subagent hook: "Subagents should return findings as text, not write report files." The numbers are the lane's own.
- Branch: `lane-2.421`, e3af19035. Scripts are beside this file.
- Records: 20261210-night (main 7a8d54845). Intermediates are regenerated with `run_extract.sh` in about 80 s.
- Contact sheets: `out/print/2421-arcs/`.

## Cause and process lesson
- **The lost arcs are real.** 90 of 96 sampled lost runs are real ties or slurs on the print. The other 6 are a beam, a
  hairpin and a clef.
- **Why the row stays large:** it is about 10 buckets of 10-106 real arcs each. Earlier lanes (2.305, 2.338, 2.358, 2.369)
  each cut one reason by a few runs.
- **The biggest bucket** is arcs across a system break. Its EXPORT join is built and running but joins only about a fifth
  of its pieces.
- **Lesson:** count the whole row by bucket before choosing which reason to work on.
- **The Litolff rise is not an arc change.** A +7 on a ranking row came from one note lost to another lane, and the ranking
  does not say which note.

## Totals (they match the 20261210-night README)
- **Litolff 318** = 306 abstained + 8 slurs + 9 ties written in the plan but not in the file − 5 second halves. The 50
  old-box refusals come on top, 368 in all.
- **Brahms 262** = 243 + 28 + 8 − 17. The 28 old-box refusals come on top, 290 in all.

## Buckets
Unless noted, the function is ADJUDICATE `adjudicate_page_arc_binding`, through `arc_claim._bind_end_by_rule` and
`page_arc_bind.closest_binder`. "Real" is the lane's look at 8 unjudged runs per bucket on contact sheets of the print, plus
Sean's judged arcs joined by place.

| plate | reason | runs | real |
|---|---|--:|---|
| Litolff | end_far_beyond_head | 75 | 6/8; Sean judged 28, 27 real |
| Litolff | system_edge (EXPORT `_across_system_spans`) | 43 | 8/8 |
| Brahms | system_edge (EXPORT `_across_system_spans`) | 106 | 8/8 |
| Litolff | two_columns_at_end | 38 | 8/8 |
| Litolff | continues_in_another_curve | 26 (+9) | 8/8 |
| Brahms | continues_in_another_curve | 17 | 8/8 |
| Litolff | step_conflict | 24 | 8/8 |
| Litolff | unread_ink_at_end | 23 | 7/8 |
| Brahms | unread_ink_at_end | 10 | 8/8 |
| Litolff | kind unread (step_between) | 17 | 8/8 |
| Brahms | kind unread (step_between) | 12 | 8/8 |
| Litolff | one_head_both_ends | 12 | 8/8 arc ink; 2 sit by a fermata and are doubtful |
| Brahms | one_head_both_ends | 11 | 8/8 arc ink; about 6 are pieces of one shattered arc |
| Brahms | end_far_beyond_head | 39 | 6/8 |

Runs with no detector box: Litolff 80 of 301, Brahms 36 of 226.

## System break (`OMR_ARC_ACROSS_SYSTEMS`, running; its counters are non-zero)

| | Litolff | Brahms |
|---|--:|--:|
| edge pieces | 37 | 80 |
| written | 3 (2 ties, 1 slur) | 13 |
| joined by height | 1 | 7 |
| no pickup piece | 16 | 20 |
| end inside its own run | 6 | — |
| ambiguous | — | 5 |

About 25 of the 149 bucket runs are joined. NOT traced: why there is no pickup. Is the next system's left-edge piece read
at all?

## Lost because an end note is not written
- Litolff: 41 of 301, of which 28 have unread ink at the end.
- Brahms: 20 of 226, of which 11 have unread ink at the end.

These wait on the note reader, not the arc reader.

## The Litolff rise, 361 -> 368
- The abstained runs are identical: 306, at the same places, for the same reasons.
- The +7 is in EXPORT, and its cause is one note: Litolff p4, the F5 half note at (1067, 2847), `glyph/4/1/5/4/3`.
  - It was written on 12-08 and is absent on 12-10.
  - Its duration went decided -> narrowed, and unison_voices went decided -> abstained, because the 12-10 record reads a
    beam on its down stem (`beams [0,1]`).
  - The print shows a half note and no beam. This is one look at one dense crop:
    `out/print/2421-arcs/lit_p4_F5_half_note_two_ties_lost_in_2407.png`.
  - 12-10 carries the landing of 2.407/2.419 (`OMR_BEAMS_READ_ON_THE_PAGE`).
  - Three tie pieces end on that note.
- The old-box slur pieces going 26 -> 32 is partly a counting fault: they are counted per piece, not per arc.

## Builds proposed (biggest real loss first; Sean picks)
1. **A printed arc that runs off one system and picks up on the next is one arc.**
   - Never join arcs that merely end near the same edge, and never tie two pitches.
   - Functions: EXPORT `export._across_system_spans` / `_edge_curves` / `page_arc_bind.pair_by_height`.
   - The rule: page-facts (Sean 2026-11-05, "arc separated by systems").
   - First find out why 36 pieces have no pickup. 2.271 built the join; no later lane traced the no-pickup pieces.
2. **A slur or tie ends on the note its ink touches, even beyond the middle of the head** (Litolff 75 + 9, Brahms 39 + 2).
   - Never move an end that is already bound, bind when the ink touches two notes, or bind an end that touches none.
   - Functions: `page_arc_bind.closest_binder` / `arc_claim.bind_end`, on refused ends only.
   - Stem-side ends are already ON (`OMR_ARC_END_AT_STEM_INK`).
   - 2.338 (`OMR_ARC_END_BY_INK`) stayed OFF because it re-bound every end, and 2.358 lost or moved 9 arcs ("only 20 of 46
     newly bound reach the file, two losses unexplained"). This build is narrower and reads those two losses first.
3. **The note a tie waits on** (Litolff 41, Brahms 20).
   - A tie is written only once its end note is read, so this belongs to the note reader / 2.407, not to an arc lane.
   - It covers 2.369 r3's "unread-ink reader" (not built) and the F5 beam above.

## Not verified
- Real or not is the lane's look at 8 runs per bucket, except where Sean's judged arcs are named.
- The small buckets were not looked at.
- The F5 beam rests on one crop.
- The lane's first Litolff sheets used the wrong page index; it caught and fixed this (ink along the traced points is 99%
  at page index = record page).
