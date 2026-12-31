# 2.754 progress (checkpoint 2026-12-31, before a restart)

Branch `lane-2.754-half-note-own-ink`. Switch `OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE`, OFF. STAGED GATHER only.

## Done
- Code: `far_head_reader.FarHeadPage._half_note_by_white_inside`; row detail `ink_fell_back_to_box` / `half_note_by_white_inside` in `gather._file_far_head_reading` (the detail is filed with the switch unset too; exported file untouched by it, read in code).
- Flag row in `docs/flags-2026-09.md`.
- `tools/omr/tests/test_white_inside_half_2754.py` + real-pixel fixtures: 7 passed (measured). The black control is Flute bar 245; the control can fail.
- Flag, far-head, page-size, ledger-side tests with the switch ON: 184 passed (measured).
- `staged.check` unset and ON: identical, open=255 (same total as the 12-30 read); it exits 1 both ways (not compared against a clean main run).

## Measured: replay of the far-head reader alone, off vs on, on the 12-30 record extracts (not an export)
- Litolff p5: 2 boxes change: Horn 169 (11 -> 10, his 10); one box already ruled not-a-note.
- Litolff p7: 3 change: Violin II 224 (11 -> 12, his 12); two boxes already ruled not-a-note.
- Litolff p1, 2, 3, 8, 9 and Brahms p1, 4, 5, 8, 14, 19, 25: 0 change. No answered head moved from right to wrong.
- The rule also fires and changes nothing on many heads (white inside, same count).

## Not done
- The real read (GATHER..EXPORT), off vs on, Litolff pages 4-5 and 6-7, and the judged compare. So there is NO exported-file change list, NO judged right->wrong count from bar_truth, and unset byte-identity is NOT proven.
- ROADMAP 2.754 row and version_memory.md not updated.
- Data-flow pages not regenerated (landing's job).

## Next step
The scripts are in `scripts/` (paths point at the session scratchpad, which a restart may clear: edit `D=` in read.sh to a durable directory and copy full_on.py there). read.sh waits for the heavy-job lock, then reads all four arms:

    zsh benchmarks/head-white-inside-2754-2026-12/scripts/read.sh

A stale lock after the restart: check the pid in `.../heavy-job.lock.d/who` before removing it. Then, per page (5 from lit45, 7 from lit69):

    python3 -m tools.omr.staged.bar_truth compare --plate litolff-fullsize --page N --no-record D/lit45.off.musicxml D/lit45.on.musicxml

For byte identity, compare `*.off.musicxml` with the same read from origin/main.
`scripts/dry.py` / `dry2.py` (the replay) need the probe EK scratch extracts and will not run without them.
