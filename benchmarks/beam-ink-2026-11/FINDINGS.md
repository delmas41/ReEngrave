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
