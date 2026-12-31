# Probe EL (ROADMAP 2.755): finished 2026-12-31

The result is in `FINDINGS.md`. It replaces the 09:50 checkpoint kept here before (in git, f8eaeabbe), which had two things wrong:
the false "1."s left on Brahms p0 stand on a time signature's 9, not on a double barline; and the p of `p espr.` is lost in the bar's dynamic rule, not in the letter copier.

To repeat the last replay, from the worktree with `PYTHONPATH=$PWD`, in `scripts/`: `python3 combined.py NAME control` and `python3 combined.py NAME rules`
(bra01 bra35 bra78 bra1314 bra1819 bra2425 lit03 lit45 lit69), then `cmp.sh NAME PAGE` and `tally.py` in the kept folder `library/_manager-reads-1231/probeEL/`.
