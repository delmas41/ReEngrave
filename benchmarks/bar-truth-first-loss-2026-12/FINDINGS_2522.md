# 2.522 -- the yardstick counts what is printed (lane-2.522, tooling only; no exported byte)

## Cause and process lesson
THE BRIEF'S FAULTS 1 AND 3 WERE ALREADY FIXED ON MAIN; ONLY THEIR LAST PIECES AND FAULT 2 WERE OPEN. The three faults were taken from the
FINDINGS of 2.512 / 2.518 / 2.486, which read the scorer BEFORE 2.507 round 1 (3b4f64e01: a chord's notes paired by pitch, nearest first, the rest
unwritten) and round 2 (abf43c359: a slur is ONE item, paired by its two ends, counted once where it starts, a wrong end its own `lost`) landed on
main the same day. Each named real bar is already a passing control on main and FAILS on the module before: `controls_2507.py 9a9e2e814` (Litolff Oboes
bar 45 chord, "the missing chord member must be unwritten, not a wrong note: wrong") and `controls_2507_r2.py 3b4f64e01` (Violin I 71-73 three-bar slur
"one right item, not one per bar"; Violin I 38 wrong end "scored right"; Flutes 48-49 chord arc; Violin II 63-64; Brahms Flute 18-21). What was open:
 (1) the slur's last clause -- an end at his bar and beat on a PITCH HE DID NOT PRINT THERE was scored right. Real bar: Litolff Violin I bar 39
     (printed E5, written Eb5; the slur stop sits on the wrong note).
 (2) a whole-bar rest with no glyph is placed only by a guess from its neighbours (`_fill_gaps`); its own stamp `rg="cell/page/system/staff/cell"` was
     never read. Real bar: Litolff Clarinets bar 82 (last cell of p3). Worse than "unread": a padded part's UNSTAMPED rest (the Oboe's) took the place, so
     the file's BLUE guessed whole-bar rest was scored as a PLAIN, read one; in a small file with no neighbours it reads UNREAD.
 (3) nothing left to fix on main; the pairing is by pitch.
Process lesson: a lane brief written from a finding inherits the scorer of the day that finding read. Before a fix is briefed, run the named real bar on
`origin/main` (rule 1, rule 10): two of three faults were found fixed in the first 30 minutes. And a yardstick that reads the wrong measure turns a GUESS
into a READ without anyone seeing it (CLAUDE.md rule 8, applied to the scorer).

## The faults, each on its real bar (tests: tools/omr/tests/test_bar_truth_2_522.py; controls: benchmarks/bar-truth-first-loss-2026-12/controls_2522.py)
- Slur end on another note: Litolff Violin I 39 (cut verbatim from the 12-13 night, `real_cases/litolff_violin_i_39_slur_end_on_another_note.xml`).
  Before: slur right. Now: wrong, `lost=stop`, `on_note`, written "(on another note: stop Eb5)", hangs on the E5 pitch error ("note: accidental only"),
  so the first-loss count does not move. Never: a rest, a beat where his bar has no note, or any pitch of his chord says nothing.
- Cell-stamped whole-bar rest: Litolff Clarinets 82 (`real_cases/litolff_clarinets_82_cell_stamped_whole_rest.xml`: the Oboe, Clarinet, Bassoon bar 82
  verbatim). Before: unread (file without neighbours) / read as the Oboe's plain rest (whole night file). Now: right, blue. A bar with no glyph whose notes
  carry `cell/..` is placed by it and counts as an anchor for `_fill_gaps`; it outranks an unstamped padded measure for the same place.
- Chord member unwritten: Litolff Oboes 44-45 (2.507's control, unchanged).
Brahms Horn 21 and Violin 15 (named in 2.518): found by place on the night file and the fresh read; their rests/notes score as before; not changed by this lane.

## Old scorer against new: every differing score line (c60680049 against this branch, same saved files)
12-13 night export (all of Sean's three pages): Litolff p2+p3 2 item lines differ, Brahms p1 0.
  1. rest Clarinets bar 82 `right/plain` -> `right/blue` (fault 2: the file wrote a guessed rest; the old read the Oboe's padding).
  2. slur Violin I bar 39 `right` -> `wrong (stop on another note)` (fault 1). Printed score lines that moved: Litolff `slur (each)` wrong 10 -> 11 (HIDDEN 8 -> 9),
     right 38 -> 37; "note: accidental only ... N more items hang on these" +1 (the slur hangs on the pitch). First-loss counts: unchanged (205 / 126 hidden).
Fresh reads (below): Litolff 1 item line differs (Clarinets 82 plain -> blue), Brahms 0.
All other item lines (n = 2665 + 1664 night, 2661 + 1664 fresh) identical in verdict, colour, seen, first loss. The printed ranking also gained the
bar / blue / red columns (the brief's hidden / marked / blue split; `marked` is unchanged = bar + blue + red); that changes text, no count.

## The table: one fresh read of Sean's three pages on origin/main c60680049 (after 2.469, 2.507 r3, 2.480 and the three flags), scored with the new scorer
Litolff p2+p3: 187 first losses (105 hidden, 82 marked) of 280 wrong/unwritten items; Brahms p1: 157 (55 hidden, 102 marked) of 267; together 344 (160 hidden, 184 marked).
Right / wrong / unwritten: Litolff pitch 831/58/32, value 883/4/32, rest 389/4/8, tie 88/25/29, slash 18/0/14, slur 38/7/14, dynamic 103/12/5, word 8/0/10, extra 0/10/-;
Brahms pitch 510/17/26, value 510/8/26, rest 114/6/17, tie 87/16/21, slur 47/14/16, hairpin 56/0/23, dynamic 36/11/5, word 19/3/11, extra 0/35/-, grace 0/0/6.
(marked = the bar carries a red mark + the note's own blue; "blue" is the note's own colour)

| rank | first loss (largest first) | total | hidden | marked: bar + blue | Litolff / Brahms | ROADMAP lane that traced it: verdict |
|---|---|---|---|---|---|---|
| 1 | other mark's own (hairpin, grace, trill, rehearsal) | 45 | 29 | 16 + 0 | 15 / 30 | 2.513: six kinds, none reaches ten; 2.483 hairpins landed; false trills (2.507 note) sized, no lane |
| 2 | rest or value | 40 | 5 | 32 + 3 | 14 / 26 | 2.518: onset errors, two voices fused; 2.519 built |
| 3 | slur's own | 37 | 21 | 16 + 0 | 16 / 21 | 2.512: largest cause eight; nothing opened |
| 4 | note one step off | 33 | 15 | 8 + 10 | 33 / 0 | 2.494, 2.502: box short, stacked upper head; 2.516 |
| 5 | dynamic's own | 31 | 21 | 6 + 4 | 17 / 14 | 2.487: four causes; spelling built OFF |
| 6 | tie's own | 26 | 16 | 6 + 4 | 14 / 12 | 2.491: mostly note errors; 2.493 line breaks |
| 7 | word's own | 25 | 19 | 4 + 2 | 10 / 15 | 2.487 (words with dynamics); Brahms `arco`/`espr` one pair |
| 8 | extra note | 22 | 2 | 12 + 8 | 9 / 13 | 2.482: scorer's, not reader's; 2.498/2.499 Brahms |
| 9 | note: accidental only | 21 | 12 | 1 + 8 | 18 / 3 | 2.495: five reasons, not one fault |
| 10 | chord member missing | 21 | 11 | 10 + 0 | 16 / 5 | 2.490: all chord members; 2.469 landed |
| 11 | note missing alone | 20 | 0 | 20 + 0 | 15 / 5 | Brahms: 2.498 shifted time (scorer, fixed 2.507). **Litolff's 15: NO lane has traced them** (2.457 red-bar census only) |
| 12 | note written as a rest | 8 | 1 | 7 + 0 | 2 / 6 | 2.499: earlier reader's check missed |
| 13 | slash's own | 8 | 7 | 1 + 0 | 7 / 1 | 2.501: ten stems, six truly lost |
| 14 | shifted: no early event found | 4 | 0 | 4 + 0 | 0 / 4 | **NO lane** (a scorer category: the shift has no earlier wrong event) |
| 15 | note two or more steps off | 3 | 1 | 1 + 1 | 1 / 2 | **NO lane** (2.454 sized wrong pitches by cause, not this row) |
Reading it: the HIDDEN column is Litolff's and mostly marks and notes: other marks 29, slurs 21, dynamics 21, words 19, ties 16, step-off notes 15 (+12 accidental-only).
Rows with no hidden errors (missing alone, shifted, extra notes in red bars) are Brahms's red-marked bars.
Caveats: the per-row lane verdicts are the ROADMAP rows' own words, not re-checked; Brahms p0 (context page) logged one "worker silent for 20.0s" OCR crop failure;
Brahms p1 scores exactly as the night's except the hairpins (23 unread, was 33: 2.483 landed) so it was not re-run; the detector was served from the shared detector cache
(weights 2cb6eb3e00c2: Litolff 2757 hits / 0 misses, Brahms 1419 / 0); GATHER readers after the detector, ADJUDICATE and EXPORT ran fresh on c60680049.

## A fourth fault of the same family (listed, not built)
- `_written_slurs` pairs a start with a stop by slur NUMBER alone and ignores the voice: two voices both numbered 1 in one bar would collide. 14 Brahms bars hold slur ends
  in two voices; none of them is a bar of Sean's truth, so it moves nothing today.
- 3 Brahms slur ends sit on a beat where his bar prints no note (so they cannot be checked against his notes): scored by beat as before.
- Two parts' measures that fill to one place are chosen by stamped-note count; a tie between two UNSTAMPED measures takes the first part (no case on Sean's pages).
- How often fault 2 fires (cell-stamped bars, no glyph, whole file): night Litolff 151 stamped bars, the old scorer took ANOTHER measure (a padded part's) or none for 6; night Brahms 183, 17; fresh Litolff p1-p3 28, 1; fresh Brahms 1, 1. Only Litolff Clarinets 82 sits on a bar Sean answered and changes a score line (the others are on pages he has not answered).

## A judged control that reads the written file (no build)
`judged score` reads the record's verdicts (`duration`, `rest_is_not_a_rest`, notehead / unboxed-ink / arc kind), never the exported file, so an EXPORT-only lane
(2.519) has no third measure. A control that reads the file needs three things, all already in the tree: a PLACE for each answer (2,381 judged tiles; 945 carry a
glyph or cell subject with page, system, staff, cell and page box), the written note found at that place the way `bar_truth.score_naturals` does it (the traced export's
`rg="glyph/page/system/staff/cell/n"` stamp plus overlap with the tile's box, never the glyph id alone, and the new `cell/..` stamp for a whole-bar rest), and one comparator
per answer kind that reads the XML (a note's `<type>`/dots against Sean's value, a rest against his rest, no pitched `<note>` there against "not a note", `<tied>` or `<slur>`
at that note against his arc kind). It must be able to fail: replay it on a file with N notes planted lost (as `lane_report rescore --drop` does) and on a real case where his
answer is wrong in the file. About a day: four comparators plus the join. How many answers are about something EXPORT can change: by answer kind (ours, not checked tile by tile)
duration 827 + 53 multi, rest 166, arc 78 = 1,124 of 2,381 are about a written value, a rest or a tie/slur kind; on the two plates with a place, 479 (duration 361 + 25 multi, rest 54,
arc 39). None is about pitch, voice or chord grouping, or a mark. The 389 "is / not a note" and 857 "other" answers are about the reader (GATHER / ADJUDICATE). And an
EXPORT change moves a written value only through bar arithmetic or a voice split, so most of the 1,124 would never move: the realistic set is the few dozen in two-voice bars.
Sean's 777 answered BARS (`bar_truth`) are the control that already reads the file and already covers pitch, which no judged tile does.

## Not run
`staged.judged score` (no change to any exported byte; the judged index is not read by this tool); tiles to Sean (none: tooling; the real bars are his own answered bars);
whole-movement scoring beyond the saved night file; Brahms p6-p26 (no truth there).

## Landing test (the brief's)
Three real-bar tests (Violin I 39, Clarinets 82, and 2.507's Oboes 45 / Violin I 71-73 / 38 already on main) pass; `controls_2522.py` shows both new controls FAIL on c60680049 and hold now;
every changed score line explained above; `pytest tools/omr/tests -q -k "bar_truth or lane_report"` 180 passed; fast tier once, end to end, alone on the box
(`-m "not slow" tools/omr/tests -n 2`): 13311 passed, 16 skipped, 6 xfailed, 1232 s. Nothing was pushed to main; branch `origin/lane-2.522`.
