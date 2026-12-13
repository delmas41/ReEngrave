# 2.468 — what Sean's bar truth says the file gets wrong, by kind; and why a note is blue (STAGED, read-only)

Manager-written from the lane report of 2026-12-13 (the hook refuses a lane's own FINDINGS write). Branch `lane-2.468` bad83e2db.
Reads: STAGED ADJUDICATE..EXPORT re-run on the 20261213-night records on main b103295d6, no flags, no gather. Every table is in `out/`.
The blue-by-label census is 2.426's (`origin/lane-2.426`, `benchmarks/blue-census-2026-12/`), re-run here (`census426/`) on the night's
exported MusicXML; this lane adds the right/wrong split against Sean's answered bars. The manager spot-checked `out/board-litolff-p2.txt`
and `out/labels-litolff.txt` against the report: they agree.

## Cause and lesson
- The night ranking counts only what is MISSING. On Sean's bars the largest pile is pitch WRONG and written PLAIN (Litolff about 30 a page).
  A few upstream misses drag a run of pitches: a missed rest or sign shifts the rest of the bar.
- The blue check load is mostly a policy label, not a doubt: `accidental_family` is blue because `READ_MARGIN` is None, and it splits by
  whether the strokes agree with the detector. **Lesson:** a label's own filed margin is the axis a bar can be set on; the XML already
  carries it (`margin` in the guess JSON), so no new reader is needed to measure one.

## 1. Truth board (WRONG, of which plain / blue; unread; right)
Control: the lane's per-event matching reproduces `score.py`'s totals exactly on p2.

| page | pitch | value | rest | extra notes | tie | slur | dynamic |
|---|---|---|---|---|---|---|---|
| Litolff p2 (352 bars) | 37 (27/10) u33 r461 | 2 (2/0) u33 r494 | 3 (3/0) u5 r231 | 9 (8/1) | 5 u17 r49 | 0 u1 r14 | 11 u9 r74 |
| Litolff p3 (320 bars, context 2) | 41 (34/7) u14 r335 | 2 (2/0) u14 r369 | run artifact | 10 (8/2) | 7 (6/1) u20 r44 | 16 u32 r66 | 3 u0 r23 |
| Brahms p1 (105 of 202 bars answered) | 24 (15/9) u28 r501 | 8 (8/0) u28 r508 | 6 (5/1) u17 r114 | 38 (29/9) | 17 (14/3) u17 r89 | 17 u34 r115 | 11 u5 r36 |

Other marks: Litolff p2 staccato 5 wrong / 0 unread / 10 right, word 0/9/7, fermata 1/6/15, slash-tremolo 14 unread; p3 staccato 2/0/0,
slash 18 unread. Brahms p1 word 3/21/19, hairpin 0 wrong / 33 unread / 46 right.
The p3 rest line (122 wrong) is a run artifact, not a product count: page 3 read alone has no meter, so whole-bar rests come out as four
quarters. With context 1,2, and on the night's whole-movement file, bar numbers do not line up with `key.json`: use context 2 only.

Brahms p0 (Sean's fully judged cells, `benchmarks/note-loss-funnel-2026-11/judge.py`; wrong / right / unread): note 2/376/6, value 2/374/6,
rest 1/15/1, accidental 4/31/2, dot 0/116/3, stem 5/360/15, flag 2/50/0, tie 1/37/7, slur 3/33/6, beam 0/165/0, clef / key / meter 0 wrong.
The judge does not split plain from blue.

**No scorer covers:** pitch on Brahms p0 (his boxes carry no pitch); accidental as its own kind on Litolff and Brahms p1 (scored inside
pitch); stems / beams / flags / dots anywhere but p0; clef / key / meter on p2 and p1; tremolo (counted unread); Litolff beyond p2 / p3;
Brahms p1's other 97 bars.

## 2. Blue by label (whole-movement night file)
- Litolff 1476 blue notes: `accidental_family` 310, `stem_end_ink_only` 285, `fill_part_key` 206, `onset_from_partial_bar` 187,
  `far_head_ledger_unread` 157, `voice_guessed` 56, `bar_sum_wrong_after_claimed_gap` 46.
- Brahms 1113: `accidental_family` 463, `onset_from_partial_bar` 198, `bar_sum_wrong` 97, `fill_part_key` 71, `stem_end` 47,
  `length_black_head_no_stem` 47.
- Since 2.426 (12-10 night): `fill_part_key` 308 -> 206 Litolff, 238 -> 71 Brahms (2.428). `stem_end` rose 150 -> 285 on Litolff.

Right / wrong on Sean's bars (right = pitch and value right), Litolff p2+p3 | Brahms p1:

| label | Litolff | Brahms p1 |
|---|---|---|
| accidental_family | 17 R / 6 W | 17 R / 2 W |
| fill_part_key | 26 R / 6 W (3 of the 6 are Cello & Bass bar 18, one upstream miss) | 25 R / 0 W |
| stem_end_ink_only | 17 R / 2 W | 2 R / 1 W |
| far_head_ledger_unread | 9 R / 1 W | none |
| bar_sum_wrong_after_claimed_gap | 5 R / 0 W | 5 R / 3 W |
| onset_from_partial_bar prefix / suffix | 4 R / 0 W ; 2 R / 1 W | 10 R / 2 W ; 10 R / 10 W (the 10 W are Bassoon bar 12) |

Small: `length_read_without_a_stem` 3 R / 0 W, `head_ink_hollow_over_black` 2 R / 1 W, `hollow_head_never_a_quarter` 1 R / 1 W,
`folded_head_pitch_disagrees` 0 R / 1 W. Brahms p0 blue heads (16): `accidental_family` 9 R / 3 W, `length_black_head_no_stem` 4 R / 0 W,
`stem_end` 1 R / 0 W, `far_head` 1 R / 0 W.
Second reason: with `OMR_EVERY_GUESS_SHOWN` ON (default) a note's other labels ride in `guess["also"]`; none of the 100+ judged blue notes
carried one, so a hidden second reason is not seen on this truth.
**Control (it failed first):** each label's split was computed two ways (A truth-driven by part + measure; B written-note-driven by the
note's glyph cell). They agree on every label but `folded_head_pitch_disagrees` (1 note). The first B run disagreed on 8 labels: the lane's
own bug (cell keys without the page number mixed the context page's bars in), fixed.

### `accidental_family` (blue by policy)
- By printed type. Litolff: flat 3 R / 2 W, natural 11 R / 2 W, sharp 3 R / 2 W. Brahms p1: flat 8 R / 2 W, natural 7 R / 0 W, sharp 2 R / 0 W.
  Brahms p0 (his labels): flat 1 R / 2 W (one unread), natural 2 R / 1 W, sharp 4 R / 0 W.
- By the reader's own margin, Litolff p2+p3. Margin filed (strokes and detector disagree, several candidates): 5 notes, 1 R / 4 W (wrong at
  -0.30, -0.18, 0.08, 0.20; right at 0.25-0.5). Margin not filed (lone detector class, no stroke evidence): 18 notes, 16 R / 2 W.
  Brahms p1: filed 2 R / 0 W (0.25-0.5); not filed 15 R / 2 W (both W are Cello bar 9, one natural carried).
- Reading (ours): a margin bar near 0.25 separates the cases on this truth, but the filed-margin sample is 7 notes. The two plain-detector
  wrongs on Litolff (Clarinets 21: C#4 written C4; Bassoons 48) are not separable by margin.
- The lane's report cites an earlier tile result of Sean's (21 of 24 Litolff, 22 of 24 Brahms) with a date that cannot be right; NOT
  VERIFIED by the manager.

### Three groups
- (a) Right on every checked case with >= 30 checked: **none.** Nearest: `fill_part_key` (Brahms 25 of 25, Litolff 26 of 32) and
  `accidental_family` with no margin filed (31 R / 4 W).
- (b) Often wrong, honest guesses: `onset_from_partial_bar` suffix on Brahms (10 / 10), `accidental_family` with a margin filed (1 R / 4 W),
  `bar_sum_wrong_after_claimed_gap` on Brahms (5 R / 3 W), `hollow_head_never_a_quarter` (1 / 1).
- (c) Too little truth: `far_head_ledger_unread` (10 checked), `stem_end` (22), `length_read_without_a_stem` (3),
  `length_of_a_black_head_with_no_stem` (Brahms 47 notes, 0 on bars, 4 on p0), the rest labels. Pages that would settle them: another
  Litolff page of dense beamed strings (`stem_end` 285 blue), and Brahms p4 / p5 / p8, where `onset_from_partial_bar` and `bar_sum` are densest.

### Where the top three labels are decided (from code and the checked cases; the 10-case record walks were NOT done)
- `accidental_family`: ADJUDICATE; `export.one_ink_guess_of` -> `accidental_family.guess_of` / `reads()`. Blue unless the margin clears
  `READ_MARGIN` (None), except a natural at or above `NATURAL_READ_MARGIN` 0.25. Missing: a bar Sean sets.
- `onset_from_partial_bar` prefix / suffix: EXPORT `_mark_kept_onsets` blues every kept note of a bar holding a refused or narrowed head.
  Missing: the dropped note's value (2.426 cause b).
- `stem_end_ink_only`: ADJUDICATE `notehead_precision` narrows a head found only in page ink at a stem end; `export.claim_guess_of` writes
  it blue. Missing: a second witness for the head.

## Not done
Per-label 10-case record walks; a frozen-sample census with rg stamps (the whole-movement night file carries none); Brahms p0 plain / blue
per kind; p3 rests re-scored with a meter; any fix proposal. The Brahms p1 "extra" notes (38, 29 plain) are counted, not explained.
