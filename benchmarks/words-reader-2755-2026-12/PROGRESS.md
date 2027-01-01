# 2.756 round 2, progress

- 2026-12-31 14:00: the five rules built behind five switches, all OFF; tests `tools/omr/tests/test_words_rules_2756.py` (15, real pixels and rows).
- Running: `scripts/replay2756.py NAME RULES [book]` on the probe's saved records, outputs in `library/_manager-reads-1231/l2756/` (runner `run.sh` there).
- 2026-12-31 16:40: queue cut by the manager; combined against none and the unset proof done; results in FINDINGS.md. Lane finished. Scores: scratch only, re-run with `bar_truth compare` on `library/_manager-reads-1231/l2756/*.book.musicxml`.
# Probe EL (ROADMAP 2.755): finished 2026-12-31

The result is in `FINDINGS.md`. It replaces the 09:50 checkpoint kept here before (in git, f8eaeabbe), which had two things wrong:
the false "1."s left on Brahms p0 stand on a time signature's 9, not on a double barline; and the p of `p espr.` is lost in the bar's dynamic rule, not in the letter copier.

To repeat the last replay, from the worktree with `PYTHONPATH=$PWD`, in `scripts/`: `python3 combined.py NAME control` and `python3 combined.py NAME rules`
(bra01 bra35 bra78 bra1314 bra1819 bra2425 lit03 lit45 lit69), then `cmp.sh NAME PAGE` and `tally.py` in the kept folder `library/_manager-reads-1231/probeEL/`.

# ROADMAP 2.757 (letters by ink), progress

- 2026-12-31: built behind `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK` (OFF); replays and scores done; results in FINDINGS.md. Work files in `library/_manager-reads-1231/l2757/`; crops in `out/print/letters-1231/`.

Done (2027-01-01): word store built and wired (switch OFF), both stores built, replays and scoring finished, FINDINGS written ("2.756 round 2").
Left: one right-to-wrong (Litolff p1 Clarinets 18, accidental reader); rebuild the stores after merging main (page_words.py changed); a real page read.

## ROADMAP 2.767 (broken sharp never a flat), 2027-01-01

- Branch `lane-2.767-broken-sharp-is-never-a-flat`. Built and pushed: switch `OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT`, OFF. Tests from real pixels pass (5).
- Reading sweep over 2856 saved accidental rows (9 record slices): 1 reading changes, Litolff p1 Clarinets 18.
- DONE: Litolff p0-3 replayed words-family on/off the switch; Clarinets 18 Cb4 -> C#4 (blue), one note in the file; tests, check 255; FINDINGS written.
