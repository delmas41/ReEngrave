# 2.455 — on a staff that is not strings, different lengths printed together are separate voices (STAGED EXPORT; stopped at census)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.455` fb2b27235. Census scratch (machine-local):
`/private/tmp/claude-501/s/885800263654/scratchpad/2455/` (`c_lit.json`, `c_bra/brb/brc.json`, census.py, crop.py, crop sheets).

## Causes and lesson
- Misleading counter (EXPORT side): 2.449's `_string_chord_reprint` writes a shorter chord note on the chord's `<type>` with
  `<notehead filled="yes">`; `lane_report.parse_symbols` (and `note-loss-funnel-2026-11/extract.py`, which calls it) read the value from
  `<type>` alone, so a reprinted note showed "value changed half (was quarter)".
- Small census: the "held mixed-length groups on non-string staves" are mostly not real -- degraded one-stem chords, a rest or a letter boxed
  as a head, or one-stem disagreements. **Lesson:** a count of groups the exporter held overstates places a ruling applies; crop each group
  before sizing a lane.

## Census (lane-2.449 tree 89f3e8e15 with 2.447 + 2.449 ON by env, re-adjudicated 20261210-night; both movements; print look ours)
- (a) Already written right as voices: ~106 groups (Brahms p0-8 34, p9-17 10, p18-26 38; Litolff 15 + 14 listed as held).
- Held groups on non-string staves: Litolff 14, Brahms 7 (21).
- (b) Real two-stem different-length pairs held or half-written: Brahms 3/0/1/3, 7/1/3/5; Litolff 6/1/1/10, 8/1/1/15, maybe 15/0/0/9 -- ~5,
  under the ~10 stop rule: NOT BUILT. 7/1/3/5: each head has its own stem id but `group_chords_in_measure` (2.314) did not part them -- start
  there, not in EXPORT, if it is ever built.
- (c) One stem, heads disagree (misread per page-facts 2026-11-21; left held): Brahms 8/0/1/3, 8/0/1/5, 8/0/2/4 (dot binding -> 2.456),
  24/1/0/8; Litolff 6/0/8/0, 9/0/0/2, 9/0/0/5, 11/1/3/8, 12/0/2/5, 14/0/4/4, 14/0/4/8, 16/0/0/2.
- Not notes boxed as heads (upstream, 2.450 / 2.427): Litolff 3/0/2/4, 6/1/0/9, 8/0/2/5; Brahms 21/0/4/3 (the 's' of "espr.").
- Not counted: rests written in two voices at one onset on non-string staves (Litolff 22, Brahms p0-8 7) -- invented or printed twice is a
  later look.

## Built (no flag; changes no exported byte)
`lane_report.printed_type(el)`: a `<notehead filled="yes">` on a whole/half `<type>` reads as a quarter head; else `<type>`; beams/flags
unchanged. Limits: a reprinted note shorter than a quarter reads as a quarter; a hollow head shorter than its chord (half under a whole) has
no mark and reads as the chord's type. Test `test_printed_value_of_a_reprinted_note_2_455.py` + fixture `reprinted_string_chord_2_455.json`
(Brahms 0/0/13/1, the exporter's own XML), with a control that fails on the old reading; 4 pass after merging main (wider 264 before).
No page read (no exported change); judged right->wrong 0 by construction.
