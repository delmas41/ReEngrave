# 2.745 round 2 checkpoint (2026-12-31, stopped for a restart)

**Done (in this commit; switch still OFF).**
- The witness's dot is now read from ink (`inferences.dot_ink_beside_its_head`): separate piece, round, sized against the page's own dots, right of the head's ink, in the head's dot space. The box only finds it.
- The unexplained-mark refusal now compares ink columns, not box columns; a flag box with no ink of its own is skipped (OUR choice, unjudged).
- Fixture extended with ink rows; new `staccato_dots_2_745_brahms_p1.json.gz` (real staccato dots of p1); new tests.
- Flags doc updated.

**Measured.** By a direct script on the fixtures: Oboe and Bassoon p19 dots pass; all 15 p1 staccato dots are refused. Re-decided Brahms p14/p19 gather: fires only on Clarinet 352 (both p19 Violin bars refuse); witnesses staves 0,1,3,10,11 (12 dropped: no head ink read). Brahms p0/p1 and p3/p5 gathers: no firing (p3/p5 gather has no meter, so says nothing).

**Half-done / NOT run.**
- The test file has NOT been run since the new ink tests were added (14 old tests passed before them; the run with the new ones was killed for the restart).
- Replay of lit03 (was running), lit45, lit789, bra1226 (holds p5 Horn 91 and the p7 firing), lit1226.
- ON / unset / origin-main exported files; bar_truth compare; `staged.check` unset and ON; registry/flag tests ON.
- FINDINGS round-2 section; `data-flow.md` not regenerated.

**Still a box (say in the report).** Which events/beats: ADJUDICATE's duration and event verdicts (event grouping and the simultaneous-heads refusal use box places). Rest length: the detector's rest class -- needs an ink reader of rest kinds. Which dot is tried: the one ADJUDICATE's box window attached (boxes identify); an unboxed dot is never seen.

**Next step.** In the lane worktree:
1. `python3 -m pytest -q tools/omr/tests/test_staged_dot_other_parts_print_2_745.py tools/omr/tests/test_infer*.py`
2. Scratch `/private/tmp/claude-501/s/856574397030/scratchpad/l2745r2/` (may be gone after restart): `zsh run.sh` (drop finished specs; it appends to run.summary), then `zsh run2.sh` (maintree = `git archive origin/main tools data`). Gathers: `../l2737/rec`, `../l2726/reads/saved`, `../l2722/rec`, `/private/tmp/claude-501/s/939606582134/scratchpad/casebook-v2`.
3. `python3 -m tools.omr.staged.bar_truth compare --plate brahms --page 19 --no-record x.unset.musicxml x.on.musicxml` (and page 5 if it still fires).
