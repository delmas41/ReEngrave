# 2.485 -- the yardstick says what Sean can see (tooling only; no reader, no flag, no exported byte)

Cause: `bar_truth` called a case `plain` by the NOTE's colour and never read the BAR's red mark; and it skipped `print-object="no"` notes and
`<forward>` without their time, so the rest of a voice slid. Lesson: a count of "plain" is not a count of what Sean cannot find.
Code: `tools/omr/staged/bar_truth.py` (`written_events` times hidden notes and forwards; `red_marks_of`; `seen_of` / `_stamp`; split in `tally`,
`compare_items`, `moves_table`, `verdict_line`, `landing_line`, `bad_rows`, `score`; naturals not_covered rendered as strings).
Controls: `real_cases.py` cuts 12 real bars of the 12-13 night export into `real_cases/`; `controls_2485.py` shows each fails on 2.475's
module and passes here; tests `tools/omr/tests/test_bar_truth_2_485.py`.
The report of the lane (final message) carries the tables and every flipped verdict.
