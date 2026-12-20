# 2.463 — an eighth at the end of a bar keeps the flag printed on its stem (STAGED) — census, stop rule, nothing built

Manager-written from the lane report (the lane pushed nothing). Read: 20261210-night replay with 2.457's census.py on main 90b31638a; crops and
cells were in the lane's worktree (`out/print/2463/`, `out/census2463/`, uncommitted). Print checks are OURS.

## Cause and lesson
2.457's "~20 Brahms red LONG, nothing refused" is not one mechanism: 1 six-beat whole rest; 8 flagged eighths at a bar's end written as a
quarter or longer (5/1/10/0, 5/0/11/3, 5/0/12/0, 5/0/13/0, 5/0/13/7, 25/0/11/3, 25/0/12/9, 25/1/10/9 -- five are one doubled p5 passage);
~11 others (first-note flags, rests, two-voice bars). In 7 of the 8 the detector boxed the flag and `flag_is_not_a_flag` decided "flag": boxed,
accepted, never joined. In 6 of those the cell also holds a head refused `not_a_notehead:claimed_by:barline` (or `claimed_by:page_claim`) --
likely the flag's own head, so the loss is upstream in barline claiming (2.446 / 2.462), not confirmed head by head. Litolff: none (2.457's
"~5" are lone flagged eighths opening a beamed figure, halves, wholes, rests). **Lesson:** a census bucket named by its symptom ("red long,
nothing refused") mixes causes; split by the first loss before opening a lane (cf. 2.457's own proposal).
## Stop: 8 real (< ~10), concentrated. Folded into 2.462 (heads against the barline). Fix site if ever built: `adjudicators/rhythm.py`
`_flags_on_ink_stem` / `flag_ink_meets_stem`, after the barline claim; never-cases: a quarter beside a barline, a barline stub, a neighbour's flag.

**Correction (2.462, 2026-12-12):** the barline link above is FALSE. In all 8 bars the refused boxes are slivers on the barline; the flag's own
head stands ~1 sp clear and is read and accepted. In 2 (5/1/10/0, 5/0/13/0) no box was drawn on the flag. The loss is the flag join (6) or
detection (2), not the barline claim. 8 real stays under the stop rule.
