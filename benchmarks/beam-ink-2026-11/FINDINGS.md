# beam-ink-2026-11 -- ROADMAP 2.365: a beam's ink is not held by another mark's claim

STAGED ADJUDICATE (`stroke_owner.own_strokes`, `page_ledger.pool`). Flag `OMR_BEAM_INK_NOT_HELD`, landed default ON 2026-11-28 (Sean "yes land").

## Cause and process lesson
A beam is one thick straight stroke joining stems at the ends away from their heads. A word, accidental, arc or hairpin-trace claim held its ink (by box or area), so the beam count saw "claimed ink at the tip" and every note on the beam stayed unwritten. A mark claims only its own ink (Sean 2026-11-18). The lesson: a ledger of read-but-unwritten notes by cause (`claimed_ink_at_tip`, 40 notes on 14 strokes) found it; the record's stroke thickness sums a column's ink, so a hairpin's two thin arms read as one thick stroke -- a GATHER fact, not built.

## Rule (musician's words)
A beam is one thick stroke joining two or more stems at their far ends, from one side. Never: a staff line, a letter of a word, a dynamic letter, a hairpin trace, a stroke a head claims, a corner a single stem ends on.
Sean 2026-11-27 (tile 15): "Beams are thicker and are a single stroke ... A hair pin is a specific. Symbol with thinner ink that forms a v shape on its side." Our reading: one thick stroke vs thinner ink in two arms meeting at a point.
Ink on the 600 dpi page: beams 0.61-0.69 staff spaces thick, hairpin arms 0.18-0.33.

## Measure 1: what changed in the exported file
Re-adjudication of the saved 20261127-night slices, flag OFF vs ON on one tree. Pages Litolff 2, 5, 6, 8, 12, 13, 14; Brahms 1, 6, 13, 25.
- Litolff: notes +11 -1, flags +9, beams +3; notes not written 2234 -> 2224; red bars 156 -> 154.
- Brahms: notes +4, slurs +4, accidentals +2, wedge +1; notes not written 2086 -> 2082; red bars 72 -> 73.
- Of the 40 notes with cause `claimed_ink_at_tip`, 16 are now written, all eighths.

## Measure 2: Sean's tiles (`out/print/tip-ink/answers_24.json`)
His beams under tiles 3-8, 11, 14, 17, 20-22 released. Staff line, d of dim., f of sf, hairpins and beam corners unchanged. Tiles 19 and 24 (beam held by a hairpin trace) and the two beam pieces under false head boxes (Litolff p2 13/1, Brahms p25 0/9/0) still held: they need other stages.

## Measure 3: judged right->wrong
0 on both plates; unwritten->wrong 0; `judged_claims` replay 0 new contradictions.

## Known, not fixed
- Litolff p6 bar 91: one head with no stem found was written as a quarter, now unwritten.
- Brahms P1 bar 12: a two-voice bar now reads over-full.
- Two notes on freed beams have a decided value and are still not written (not traced).
- Controls: `tools/omr/tests/test_beam_ink_not_held_2_365.py`, from the real GATHER rows of the 14 strokes' cells.

## 2.366: the two leftovers (landed ON 2026-11-29)
Flags `OMR_HAIRPIN_TWO_ARMS` (GATHER: a hairpin has two arms with paper between them at its open end; else refused `one_stroke_not_two_arms`) and `OMR_BEAM_INK_FALSE_HEAD` (ADJUDICATE: a head box with no head-tall ink under it does not hold a beam piece). Both default ON; 0/false/no/off disables.
- Hairpins: Sean's 29 judged hairpin crops score 0.87-1.00 on the two-arm test, his beams 0.00-0.19, cut 0.5; no Litolff hairpin judged. Litolff p13 re-gathered: notes +3 (his tile 19/24 eighths), false hairpin 1 -> 0. Brahms p25: nothing changed, 20 hairpins written in both arms. 11 of 564 hairpins filed on 20261127-night fall below the cut; the lane's look: none a hairpin.
- Beams: Litolff p2 re-adjudicated: notes +4 (the bar-13 eighths he judged), beams +2, flags +2. Brahms p25 0/9/0 stays held: head size cannot separate that false box from nine real half notes.
- Judged right->wrong 0 and unwritten->wrong 0 on both; `judged_claims` 0 new.
- Open, not fixed: the hairpin search band is measured from the whole staff, not locally (CLAUDE s5); this is the upstream cause of the p13 beam sitting in the band.
- Landing note: `ledger_grid._page_binary` cached the page's Otsu cut by `id(array)`; a new array of the same shape at a freed address read a stale cut, so `test_far_head_note_first_2026_10_05::test_deep_stacks_count_to_the_note[ledgers1-204]` failed only when the lane's tests ran first (12 instead of 13). Fixed: the cache entry holds the array and checks identity.
- Controls: `tools/omr/tests/test_beam_held_2_366.py` (real pixels of his judged marks).

## 2.367: ink at a stem tip that belongs to another mark is not a beam (landed ON 2026-11-29)

- Cause: the beam count refused "no beam" over any claimed ink at a stem tip, and the claim it read was only a family name, so it could not tell a mark the page-wide pass read (a hairpin's arms, a word's letter) from a box that merely covers a beam piece. Lesson: read how a claim was made, not only who holds it.
- Re-gathered Brahms pp 5/7/13/21 + Litolff p14: 12 of 16 dotted quarters with claimed tip ink now written (7 judged by Sean). 4 stay narrowed on purpose: hairpin arm passing as a beam x2, dynamic held only by a detector box x2.
- Judged right->wrong 0; red bars unchanged.
- NOT checked by Sean: 4 newly written hairpins, Brahms p7 bar 31 re-voiced, p21 bar 75 pitch Bb3->B3 via a tie. Not measured on a whole movement.
- Controls: `tools/omr/tests/test_tip_ink_is_its_mark_2_367.py` (real pixels of his judged marks). Lane report `out/lane-report/2.367`.
