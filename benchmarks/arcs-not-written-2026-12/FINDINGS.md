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

# ROADMAP 2.422: a printed arc that runs off one system and picks up on the next is one arc (STAGED, build 1 of 2.421)

Branch `lane-2.422`, read on main 3e4ac7e2c (2.407 r6 landed) + the lane. Flag `OMR_ARC_PIECE_AT_SYSTEM_EDGE`, default OFF. Scripts `2422_*.py`
beside this file (scratch paths inside); crops `out/print/2422-arcs/`; page read `out/lane-report/2422/` (not committed: lane_report work dir).

## The open contradiction, settled
Both are true. `OMR_ARC_ACROSS_SYSTEMS` (default OFF) gates only `export._edge_curves`, the OLD detector-box edge curves. The join itself
(`export._across_system_spans`) also runs on the page-arc runs' edges (`_page_arc_plan(...)["edges"]`, appended to `across_edges` whatever that flag
says), and `OMR_PAGE_ARC_WRITE` is ON. So the 20261210-night counters are the page-run join, with the old flag OFF. The old flag needs no change.

## Cause and process lesson
- **25 of the 36 no-pickup pieces are not a reader fault.** Their partner is on a page the frozen sample does not load: Litolff p2 -> p4 (11), p4 -> p6 (2);
  Brahms p0 -> p4 (3), p14 -> p19 (4), p25 last page (5). The page-sample export can never join them. Lesson: a per-page sample counts every arc
  across a page break whose next page is not drawn as "lost"; read a system-break count on consecutive pages (or the whole movement) before opening a lane.
- **The 11 real ones (consecutive systems) all had their pickup piece READ by GATHER** (crops: every one is a real tie or slur on the print). They are lost at
  ADJUDICATE `page_arc_bind.closest_binder`, whose edge test ("no usable note ahead of the end") counts a note up to 1.6 sp INSIDE the end as ahead:
  - a down stem's tip stands at its head's left, about 1.5 sp inside a pickup's left end (Brahms p5 Clarinet, p8 Violin 1, p5 Flute tie above);
  - the top of the treble clef, above the staff where the clef's claimed box stops, is read as note-like ink nobody read (Brahms p5 Flute x3);
  so the left end binds the first note, which the right end also binds (`one_head_both_ends`), or which stands 2 sp below a long slur's start
  (`end_far_beyond_head`): abstained, no `edge`, the join finds nothing.
- Process lesson: the join was built and measured at EXPORT (2.271/2.358) but its input -- which ADJUDICATE ends say `edge` -- was never counted on the
  pickup side. Trace both halves of a two-piece fact to the stage that files each half.

## The 36 no-pickup pieces by reason (20261210-night, the sample export's own counter: Litolff 16, Brahms 20)
| reason | Litolff | Brahms |
|---|--:|--:|
| partner page not in the sample record | 13 | 12 |
| pickup read, both ends bound to the first note (`one_head_both_ends`: own stem tip / clef top) | 0 | 5 (Fl 2, Cl, Hn, Vn1) |
| pickup read, start refused `end_far_beyond_head` (long slur over the first note) | 0 | 1 (Fl) |
| pickup read, its note end refused as unread ink: a natural sign before the first chord (Hn p25) | 0 | 1 |
| pickup read, filed on the neighbouring staff and refused far-side (Ob p5) | 0 | 1 |
| pickup read, note end refused `nearer_note_on_another_staff` (p6 st5->7, p16 Clarinet) | 2 | 0 |
| pickup read and `edge`, refused by EXPORT's 4-sp left-edge window (p16 staff 8, 4.1 sp) | 1 | 0 |

## Build (OFF)
`page_arc_bind.piece_at_system_edge` (rule in its block): an outer end the binder refused (`one_head_both_ends`, `end_far_beyond_head`,
`unread_ink_at_end`) with nothing of its staff beyond it -- no read head's box or stem tip farther out, no unread note-like ink at or beyond it by the
binder's own look-behind, ink inside the system's header (clef/key/meter claimed areas of cell 0, `ownership._header_right`) excepted -- is the
system's edge; the other end keeps its note. Never moves a bound end. Controls (`test_arc_piece_at_system_edge_2_422.py`, real binder inputs of
20261210-night runs): 5 pickups fail OFF / pass ON; the clef-top case fails without the header mark; 3 mid-system refusals and Sean's r7b tile 4 unchanged.

## Page read (Brahms p4 p5 p8 p25, `--from adjudicate --tag 20261210-night`, context p0)
- File: ties +3, slurs +1 (lane_report counts endpoints: ties +6, slurs +2); nothing lost; red bars 55 -> 55; notes not written 1632 -> 1632;
  control OFF/ON reproduce the record 6882/6882.
- The four arcs, each looked at on the print: Fl Ab5 p4 `4/1/0/8/23` -> p5 `5/0/0/0/8` tie (brahms_00); Fag Ab3 `4/1/3/8/7` -> `5/0/3/0/6` tie
  (brahms_on_bassoon_p4_to_p5; it had been held by height against the two caps at p5's start); Cl G5 `5/0/2/7/6` -> A5 `5/1/2/0/2` slur (brahms_04/07);
  Vn1 Bb4 `8/0/6/12/0` -> `8/1/6/0/4` tie (brahms_14). All real.
- Judged: 237 tiles on these pages, right->wrong 0, unwritten->wrong 0; no judged arc is touched.
- Not joined still: Flute's tie and long slur above (p4 -> p5): both pickups are now `edge`, but two caps each side stand within the 2-sp height cut
  (rights -4.12 / -4.90, lefts -4.68 / -5.89 sp) -> ambiguous. "Of stacked arcs the nearer is the tie" would pair them; not built.
- Of the 11 real no-pickups, 3 are now joined (Fl tie below, Cl, Vn1); Fl tie above + long slur are `edge` but ambiguous by height; Hn p25's
  `one_head_both_ends` pickup stays refused (the unread natural sign stands inside its left end's look-behind: "cannot tell", by design); Hn unread
  natural, Ob far-side staff, Litolff's 2 `nearer_note_on_another_staff` and the 4-sp window are other causes, untouched.
- NOT VERIFIED: Litolff (no consecutive real case the rule acts on in the sample; probe of p16 changed nothing); the whole movement; the Clarinet slur's
  START note is the binder's existing binding, checked only by eye on a dense crop.

# ROADMAP 2.425: of two stacked arcs at a system break the nearer is the tie (STAGED EXPORT) -- SIZED, NOT BUILT
Branch `lane-2.425`, read on main a70db3fa4 (2.422 landed ON). Scripts `2425_ambiguous.py` (spies `pair_by_height` under the real export of the
20261210-night record, pages = sample's counted pages) and `2425_crops.py`; crops `out/print/2425-arcs/` (print only, nothing drawn).

## Count (20261210-night records, record read OFF for 2.422 as the night ran it)
- Brahms `arc_across_systems_ambiguous` 5 (reproduced), Litolff 1 group that is NOT a stack (two right pieces, one left: the upper has no pickup).
- The 5 are: p4->p5 staff 3 (one right below, two lefts above: shapes differ, not a stack; 2.422 ON joins the Fagott tie), p4->p5 staff 11 (2+2, all
  above, within 1.5 sp), p19 staff 5 (3 rights, 2 lefts: counts differ below). 2.422 ON adds Flute p4->p5 (2+2 above, the one 2.422 left).
- On the print every one is a real stack (tie nested under or over a slur, crops brahms_p4p5_st0/st11, brahms_p19_st5).
- Buildable by the brief's rule (same count each side, same shape, order clear): Flute p4->p5 and staff 11 p4->p5 = 2 groups, 4 arcs, one plate.
  p19 staff 5 is excluded by the rule itself (below: 2 pieces leave, 1 picks up -- never pair when counts differ).
- Litolff: none. Fewer than ~5 real cases in the sample, so the brief says stop: nothing built, no flag, no page read.

## Cause and lesson
The 2-sp height cut in `pair_by_height` is right for one arc per side but cannot tell a tie from the slur over it when both sit within 2 sp;
nearer-to-the-notes is a page fact (page-facts) that the join never asked. It is a small, real, one-plate gap (4 arcs of 262 not written on Brahms);
the cost-benefit is below the bar Sean set for a lane. Lesson: size a leftover from a landed lane on the landed tree before claiming it.
NOT VERIFIED: ON-tree count of the full sample (the ON mini-record covers p4 p5 p8 p25 only); the whole movement (more such stacks likely on
unsampled pages); p4 staff 11 instrument name.
