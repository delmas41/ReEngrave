# 2.512 — the slurs' own losses on Sean's bars, traced case by case. STOPPED AFTER THE TRACE. Nothing built, no flag.

Manager-written from the lane report of 2026-12-14 (Opus). Branch `lane-2.512` ed8c78a43: `cases.py`, `trace.py`, `wslur.py`,
`bcrop.py`, `sheet.py`, `cases-*.txt`, `trace-*.txt`, `real-*.json`. Nothing under `tools/`. Sheets (lane's own crops, not
blind tiles; not committed): lane worktree `out/print/2512-slurs/` (`lit_sheetA-C.png`, `bra_sheetA-C.png`, `b_*.png`).
Replays only, no gather: Litolff = 2.484's replay of the 12-13 night slice (scores exactly like the night file); Brahms = a
replay of the night slice on current main (control 1731 of 1731; slurs score exactly like the night).

## Cause, and the lesson
THE 48 (LITOLFF p2 + p3) AND 46 (BRAHMS p1) COUNT SLUR ENDS, NOT SLURS. The scorer (2.507) matches slur marks within a bar by
name only (start, stop, through), with no beat and no voice: a slur over three bars is counted three times, and a slur written
with a wrong end inside its bar is scored right. In slurs: Litolff 24 cases, Brahms about 26.
- Litolff: all 8 "slur written where none is printed" are CHORD TIES -- a two-note chord printed with one tie above and one
  below, the second arc written as a slur. 7 of the 8 sit on a chord member that is unwritten or a step off (Flutes 48, 54;
  Oboes 49; Clarinets 50, 54; Horns 49, 50): the note's loss, not the slur's (the scorer never lets an EXTRA mark hang on a
  note).
- Brahms: 7 of the 46 items are slips in the TRUTH, not in our file: Viola bar 8 prints two long slurs (truth has one);
  Violin I bar 8's trill slur has no stop in the truth; Flute and Bassoon print one slur from bar 18 beat 2.5 to bar 21
  beat 0, written right by us, where the truth has a stray stop at bar 20 beat 2.5 and no start at bar 18.
- Scorer's and truth's share: 14 of 48 on Litolff (29%), 7 of 46 on Brahms (15%), 22% together -- under the brief's one-third
  stop line, so the trace went on.
- "Hidden" is stamped per END: six Litolff slurs are marked red at their start bar and counted hidden at their stop bar.
**Lesson: count a slur as ONE thing whose two ends are matched by beat and voice, and let an extra mark hang on the note it
was bound to. Until then the slur row both overstates (ends, chord ties) and understates (wrong ends inside a bar).**

## Step-0 table (real cases, one line per slur)
| first loss (stage) | Litolff p2+p3 | Brahms p1 | hidden / marked | against 2.470 / 2.484 |
|---|---|---|---|---|
| binder: both ends bound to two notes a step apart, kind refused (`step_between` / `step_conflict`) | 6 (VnII 63-64, Va 63-64, Bsn 67-68 upper, VnII 73-74, VnII 77-78, Fl 74) | 2 (VnI 18, Va 16; both over a tie) | Litolff 5 marked 1 hidden; Brahms 2 marked | 2.470's group of 9, now traced: every one a real printed slur, pitches right |
| binder: end refused `two_columns_at_end` (margins -0.06 to -0.48 sp) | 3 (VnI 63-65, 75-76, 81-82) | about 4 clean, plus 3 that also have an `end_far_beyond_head` end | Litolff hidden; Brahms mostly marked | 2.484's "between two notes about equally near"; mixed |
| binder: end refused `end_far_beyond_head` | 1 (Fl 71-73, starts at the stem) | about 3 (Flute 11-12, two players) | Litolff hidden; Brahms marked | 2.484 |
| binder: end refused `unread_ink_at_end` | 2 (Bsn 67-68 lower, Va 77-78) | 0-1 | 1 hidden 1 marked | 2.484 |
| binder: `continues_in_another_curve`, right end taken for the system edge | 0 | 1 (VnI 12) | hidden | new |
| slur ends at a grace note (no grace reader) | 0 | 2 (VnII 8, Cello 8 trill slurs) | marked | new, note-side |
| never traced as a run (GATHER `page_arcs`) | 1 (VnI 66) | 1 (VnI 22) | hidden | |
| run filed on the staff above, then refused (`nearer_note_on_another_staff`) | 1 (Cl 67-69, filed on Flutes) | 0 | hidden | new |
| piece across a page break, join not made | 1 (VnII 17) | 0 | hidden | 2.484 / 2.493 |
| old box path writes a slur where none is printed (tie box bound across heads, a long slur in pieces, a tie's arc written again as a slur) | 1 (Hn 62-64) | 2 (Oboe 8, Clarinet 10-11) | hidden | new: the box path, not the binder |
| slur read from ink that is not an arc (a hairpin arm) | 0 | 1 (Flute 18) | hidden | new |
| inner arc of a stacked pair written as a second slur | 0 | 1 (VnII 18, not settled against the truth) | hidden | |
Largest row: `step_between`, 8 real slurs across both plates (6 on Litolff), 7 of the 8 already marked red -- under both bars
the brief set (10 across, or 8 on one plate). `two_columns_at_end` nears 10 only by counting Brahms two-player bars that also
have another refusal and unwritten notes; 2.484 showed that bucket is not one rule.

## Can an unwritten slur be marked? (counted, not built)
Marking every binder `end_unbound` refusal and every unjoined edge piece would make about 7 of the 9 hidden unwritten Litolff
slurs visible, at about 115 marks on the three pages (Litolff 39 + 22, Brahms 36 + 18); at least 29 of those are certainly
false (bars with no tie or slur error at all: Litolff 12 + 3, Brahms 8 + 6). Not worth it as it stands.

## Not run
Gathers, page reads, tiles to Sean, the fast tier. On Brahms every case was traced by bar instead of a seeded 20; the
two-player Flute / Bassoon bars 11-12 are counted approximately; Violin II bar 18 is not settled against the truth.
-> The scorer's slur row is repaired on lane-2.507 before that tool lands (ROADMAP 2.507). The three Brahms truth slips go to
Sean in one line (they belong to the 2.448 bar-truth session).
