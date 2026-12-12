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

# ROADMAP 2.429: an arc's tip that runs along a staff line still reaches its note (STAGED GATHER, built OFF)

Lane `lane-2.429`, read on main a30bb2de6 (2.423 landed). Flag `OMR_ARC_TIP_ALONG_LINE` (default OFF), `page_arcs.follow_tip` / `_tip_along_line`.

## Cause and process lesson
STAGED GATHER `page_arcs` reads arcs on the staff-ERASED canvas. Where a slur's thin tail crosses or lies in a staff line at a shallow angle, the
eraser takes 0.5-1 sp of it with the line. The tracker's straight bridge and the link fit do not follow the tail's curl into the stem, so the run stops
at the line, 1-3 sp short of its note, and the binder refuses that end (`end_far_beyond_head`). Litolff pattern: stem-side slurs and ties of the lower
voice of two parts on one staff, and chords above the staff with stems down. Lesson: 2.424 counted "29 ends 1-3 sp short where the tip runs along a line".
On the crops (43 refused ends at 1-3 sp, 2.424's binder capture of p4/10/11/16), the true count is much smaller:
A, 17, the tip runs into or through a line toward its note (5 unwitnessed, 12 witnessed); B, 14, a barline stands between the tip and the
candidate note (out by the rule); C, 9, the arc stops short over blank paper; D, 3, unclear. Many A tips then lie IN the line for about 1 sp before the stem. There
they cannot be told from the line (excess ink 0-1 px), so the rule ("never a staff line alone") refuses them. A count from a distance rule is not
a count of a mechanism: the crop look took the lane's ceiling from 29 to about 5.

## Build (OFF)
From a run end that sits on a staff line, follow the tip column by column on the UNERASED page. The tip counts as seen only where its ink is
off the line, or kept by the eraser beside the line, or thicker than the line in two columns running. One-column excess is the line's own ragged edge:
on bare Litolff lines 0.3% of columns, and 1581 of 1630 such stretches are one column long. The tip's ink must also join its own last ink, column to column.
At most 1 sp of bare line (OURS) is crossed, and only where the tip's ink comes out again beyond it. The tip is filed up to its last seen column when it
meets a mark (tall ink the eraser kept: a stem or a head), enters a mark that claims before an arc, or comes out of the line and stops short over paper.
It is NOT filed over paper, past a barline (tall ink the barline carve took), on a line alone, or from an end already inside a mark. Only `points`
and `ends` move; `core_ends` stay, so the binder's choice of note stands and only its ink reach sees the tip. An earlier prototype that skipped the
join test jumped to a staccato dot and to the next line (p10 826,2123 and 552,2108). Both are now refused, and the dot is a control.
Controls (`test_arc_tip_along_line_2_429.py`) use real Litolff pixels and the binder's real inputs. Three refused ends (2 witnessed, 1 unwitnessed) fail OFF
(reach > 1 sp) and pass ON. A bare line, a barline, open paper, an end inside a head and the staccato dot are unchanged.

## Page read (Litolff p4 p10 p11 p16, context p1, `--from gather --tag 20261210-night --cell-map master`)
- Exported file: NOTHING CHANGED. Red bars 60 -> 60; notes not written 1080 -> 1080. Judged (245 tiles): right->wrong 0, unwritten->wrong 0.
- GATHER: 31 run ends were carried on (p4 12, p10 14, p11 3, p16 2), 0.06-2.54 sp. All 483 runs are kept, and no run's binding changed except one.
- Binder: 1 end changed. p10 run 6 (unwitnessed, `1780,2123` -> `1753,2109`) now binds `glyph/10/1/0/8/7`. Its other end is still
  `end_far_beyond_head`, so the run stays abstained.
- 2.424's rule (`OMR_ARC_END_TOUCHES_ITS_NOTE`, OFF, not changed here) would see three witnessed ends now within 1 sp of their candidate's ink
  (prototype reach): p4 run 22 (1101,2198: 2.35 -> 0.19), p10 run 122 (2110,2800: 1.43 -> 0.16), and p10 run 44 (2102,2123: 2.37 -> 0.53; its other end
  is still far). NOT run with that flag.

## Not verified
Brahms (2.424 counted 6 on p19; not read). The whole movement. 2.424's flag together with this one. The binder's 1.0-sp ink-reach cut: tails that
vanish into a line about 1 sp before the stem sit right at it, and that cut is a measurement, not a convention (not this lane's to move).
# ROADMAP 2.424: a tie or slur ends on the note its ink touches, even past the middle of the head (STAGED ADJUDICATE, build 2 of 2.421)

Branch `lane-2.424`, read on main a70db3fa4 (2.422 landed). Flag `OMR_ARC_END_TOUCHES_ITS_NOTE`, default OFF. Scratch probes (not committed): each page of
the 20261210-night record re-adjudicated alone with `page_arc_bind.closest_binder` wrapped, the binder's own inputs kept at every `end_far_beyond_head` end.

## Cause and process lesson
- **Most of the bucket is not lost from the file.** Of the 2.421 sample's runs refused `end_far_beyond_head` (Litolff 89, Brahms 41, by the record's
  own verdicts), a detector box witnesses the run and the OLD box path already writes that arc in 40 / 24, and 35 / 22 of them on the SAME two notes
  the run would bind (a slur bound at both ends, a tie paired by the page binding). The ranking counts the page run as "read and not written" while
  its arc is in the file. Unwitnessed: 19 / 12. Witnessed and written by nothing: 30 / 5.
- **The real refusals are mostly GATHER's.** On Litolff p4/p10/p11/p16 + Brahms p19 (the probe), of the ends refused and written by nothing, the
  traced ink stops 1-3 sp short of any note's ink in 29 (Litolff) / 6 (Brahms), >3 sp in 5 / 1; on the print (crops, p4, p10, p16) the arc's tip
  runs ALONG a staff line into the stem, and the page reader (`page_arcs`, which reads on the staff-erased canvas) loses it with the line. From
  the end the tracker filed, the ink touches no note: by the rule "touches none", nothing to bind at ADJUDICATE.
- **2.338's two unexplained losses, explained** (Brahms p4 staff 1/3 bar 1; its run 30, run 22 on 20261210-night): ONE traced run carries a slur
  into note `4/1/3/1/1` and the tie out of it to `4/1/3/1/3`; its four boxes are written by the old path as that slur and that tie. Bound by ink as
  one arc it became one slur `0/26 -> 1/3` and replaced both ("one mark, one arc"). The same mechanism as 2.369 r2's p5 run 58 / p9 run 8.
- Lesson: before a lane on "read and not written", ask whether the file already holds the arc by another path -- count by what the file says, not
  by the reader's own refusal. And a binder can only measure from where GATHER left the ink.

## Build (OFF)
`page_arc_bind.touches_one_note` / `closest_binder(old_arc_written=)`, `ownership._old_box_arc_written`: an end refused `end_far_beyond_head`
on a run a box witnesses and whose boxes the old path writes NOTHING for binds the note whose head or stem ink it touches (`INK_REACH_SPACES`,
2.338's cut), a READ note, no other note within the cut and the binder's 0.5 sp margin, and no unread head-shaped ink on the arc's own side of
the chord (Litolff p10: a cup at the stem ends of dyads whose lower heads were not read bound the TOP heads -- caught on the crops, guarded).
Never: an end already bound, a box the old path writes, an end 2.422 makes the system edge. Unwitnessed runs stay 2.369 r2 (b)'s.
Controls `tools/omr/tests/test_arc_end_touches_its_note_2_424.py` (real binder inputs, `data/arc_end_touches_2_424.json.gz`): 4 gains fail OFF /
pass ON (Litolff p11 x3, p16); unchanged: unread chord member on the arc's side (p10), unread member reached (p11), ink 2.4 sp short (p10), two
notes touched (Brahms p19), old path writes the same tie (p10), Brahms p4 run 22 (the 2.338 loss: fails without the guard, kept with it),
2.369 r2's p5 run 58 / p9 run 8 (unchanged even with the guard off).

## Page read (Litolff p4 p10 p11 p16, `--from adjudicate --tag 20261210-night`, context p1)
- File: NOTHING CHANGED (musicxml byte-identical OFF/ON); red bars 59 -> 59; notes not written 1082 -> 1082; control: both arms reproduce the record
  (0 of 4683).
- Judged: 245 tiles, right->wrong 0, unwritten->wrong 0. No judged mark touched.
- Why nothing: the rule binds 5 ends on these pages (p11 x3, p16, p4 left), but every such run still abstains on its OTHER end (`continues_in_another_curve`,
  `two_columns_at_end`, the guard) or on its kind (p16 run 50 `step_conflict`).
- NOT VERIFIED: Brahms beyond p19 (probe: 0 gains) and p4; the whole movement.


# 2.424 + 2.429 joint read (both flags ON vs both OFF; STAGED GATHER `page_arcs` + ADJUDICATE `page_arc_bind`)

Tree: `lane-2.429` = lane-2.429 + lane-2.424 + main 238dcd6ee (2.423 and 2.428 landed ON). Both lanes' own tests pass on it (18). One page read:
Litolff p4 p10 (context p1), Brahms p19 (context p0), `--from gather --cell-map master --tag 20261210-night --workers 2`, flags `OMR_ARC_END_TOUCHES_ITS_NOTE` and
`OMR_ARC_TIP_ALONG_LINE` together; work dir `out/lane-report/joint/A/` (not committed). Not the frozen sample; a development control.

## Result
- Exported file, the lane_report's own count (notes and rests): NOTHING CHANGED on Litolff p4 p10 and Brahms p19. Red bars 44 -> 44 (Litolff), 12 -> 12 (Brahms); notes not written 671 -> 671, 509 -> 509.
- MusicXML, whole file: Litolff identical, byte for byte (222 tied, 88 slur both arms). Brahms +1 slur (start and stop, `glyph/0/0/11/2/4` -> `glyph/0/0/11/3/6`) and it is on the CONTEXT page p0, not p19.
- Judged (Sean's answers on these pages): the score table is identical OFF and ON on both plates; right->wrong 0, unwritten->wrong 0, wrong->right 0.
- Binder, per run (page_arc_binding detail): GATHER moved 26 ends on Litolff (p4 11, p10 14 with one end each; 2.429's carried tips, 0.1-2.6 sp) and 7 on Brahms p19 (the other end; carried 0.3-3 sp, mostly rightward). Written-run counts: Litolff p4 68 -> 69, p10 unchanged; Brahms p19 unchanged, p0 76 -> 77.
- NOT caused by the arc flags and left unexplained: Brahms p0 (context) shows 104 `fill_part_key` blue key-signature guesses OFF against 11 ON in the MusicXML; INFER `fill_part_key` reads neither flag. Not chased (not this lane's code); the manager should know it is there.

## The 3 predicted ends
- p4 run 22 (1101,2198 -> 1061,2181): left end now bound by 2.424 (`by_ink`, touches the stem of `glyph/4/1/0/4/8`, reach 0.19 sp, was `end_far_beyond_head`), run abstained -> written, tie `glyph/4/1/0/4/8` -> `glyph/4/1/0/5/9`. The file does not change because the same tie is already paired OFF by the old per-glyph path (`tie_pair` decided `paired`, witness `glyph/4/1/0/4/11`): the binder's new write DUPLICATES a tie the file already has. (2.424's own note: "the old path already writes the arc in 40/24".)
- p10 run 44 (2102,2123 -> 2073,2110): left end now bound (touches, reach 0.53 sp); the other end is still `end_far_beyond_head` (margin -2.207, no reach), run stays abstained. No file change, as the 2.429 FINDINGS said.
- p10 run 122 (2110,2800 -> 2090,2809): the tip was carried (2.429 works) but the left end is still `end_far_beyond_head` (margin -3.188, no reach recorded) in both arms; 2.424's rule (`touches_one_note`) returned nothing for it, so the run stays abstained. The prototype's "0.16 sp" did not reproduce in the binder. Cause not found (read-only lane; the rule needs one read note's head or stem and no other, or an old-path write blocks it).
- Also bound on one end, still abstained for the other: p4 run 35 (left reach 0.856), p10 run 6 (left reach 0.503; right 1.78 sp, still far).
- Brahms p0 run 38 (right end `glyph/0/0/11/3/6`, chord outer member): abstained -> written, the +1 slur; a context page nobody has read or judged.

## Reading
Together the two flags add one real arc to a file in this sample (Brahms p0 context, unjudged) and no arc on the three read plates: the 2.429 tips let 2.424 bind one end of 6 runs, and only run 22 completes, as a duplicate. The "arcs not written" loss (about 360) is not reached by these two.

## Not verified
Whether the Brahms p0 slur is on the print; the Brahms key-fill OFF/ON difference; why run 122 still refuses; the whole movement; the 3 other pages p11 p16 (2.429's page set).
