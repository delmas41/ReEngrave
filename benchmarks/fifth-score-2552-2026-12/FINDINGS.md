LANE 2.552 REPORT: a fifth score, a fifth publisher (Mahler Symphony 5, mvt 1, Peters 1904), ten pages through export. A MEASUREMENT, no fix, no flag.

CAUSE AND PROCESS LESSON (first)
1. STAGED, GATHER (page strokes), then ADJUDICATE (part join). On main 1130dea1f the run DIES on the first page: `PageStaff.lines_at` hands back one line for a one-line percussion staff and `stroke_map.map_strokes` indexes `ln[4]` (IndexError, then "generator didn't stop after throw"). Every page of this score prints such staves. Two attempts crashed (11:31, 11:34); I ran the third with a one-line MEASUREMENT GUARD in `page_strokes.PageStaff.lines_at` (pads a 1-line list to 5; diff in `crash-guard-measurement-only.diff`, never committed to tools/). So "main as it stands" is main + that guard, and the rest of this report is from the guarded run. Nothing on ROADMAP carries it.
2. Once it ran, the file holds 2 of 11 systems. STAGED ADJUDICATE `identity` slot rule (reference lineup = widest system by five-line count): p2 and p9 tie at 18 five-line staves, because Mahler splits cellos and basses into two staves ("get.") on those pages while the first page has one staff each; the two tied systems read different names, so the rule abstains `no_reference` for every shorter system: 9 of 11 systems, 144 staves held out ("stranded"), 3,015 noteheads and rests not written, 14 bars per part in the file instead of the ~80 on the ten pages, and nothing marked unread there.
Process lesson: both faults come from an assumption that holds on the four tuned scores and not here: every staff has five lines, and the widest system is the lineup. A staff-count rule needs a score that prints single-line staves and divisi; a fifth publisher found both in one run.

THE CHOICE (one line)
Mahler Symphony 5, 1. Trauermarsch (pdf pages 0-9 of imslp111956, Peters 1904, plate 8951, first edition, Sibley scan, dossier mahler-sym5-mvt1: 416 bars, 38 parts): an Austro-German full-orchestra score of 1904 (20th century, not the four before), printed names in the margin on the first page and abbreviations after, resting staves omitted per system, divisi strings, one-line percussion staves, one to two systems a page.

STEP 0
Run: commit 1130dea1f (+ the guard above), `--pages 0-9 --dpi 600 --weights auto --route-weights --progress`, OMR_SURYA_KEEP_ALIVE=0, one other page gather beside it at start, serial. Finished 12:37 (56 min; 10 of 10 pages read, 0 crashed after the guard; peak 8.5 GB). Record: /Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/mahler5-peters-mvt1-whole-20261215-fifth.record.json, 237 MB (248,673,103 bytes). Exports (musicxml 0.4 MB, ly, pdf 0.6 MB) in the worktree out/2552-run/, 2.1 MB, not kept elsewhere. LilyPond: compiles (exit 0, 5-page PDF, 0 bar-check failures, 5 unterminated ties). Whether the PDF reads right: not looked at.

PER PAGE (print counts are MINE, from the print, five-line / one-line staves; record counts from the record's staff verdicts)
page: print systems; staves printed; staves found; names printed where
p0: 1; 17 + 5 one-line; 17 + 1 one-line (4 lost); names in the margin, long form, full lineup (the only page with all of them).
p1: 1; 13 + 2; 13 + 2; margin, abbreviated ("Fag.", "F-Hörner."), with player numbers.
p2: 1; 18 + 3; 18 + 3; margin.
p3: 1; 17 + 4; 17 + 4; margin.
p4: 2; s0 13 + 2, s1 7; 13 + 1 (1 lost), 7; margin.
p5: 1; 14 + 2; 14 + 2; margin.
p6: 1; 14 + 2; 14 + 1 (1 lost); margin.
p7: 1; 16 + 1; 16 + 1; margin.
p8: 1; 16 + 1; 16 + 1; margin.
p9: 1; 18 + 2; 18 + 1 (1 lost); margin.
All 163 five-line staves are found (matches my count). One-line staves: 24 printed, 17 found (7 lost: p0 4, p4 1, p6 1, p9 1). No name is printed above a staff, between staves of a brace, or on the first page only: every system carries a margin name. Systems found 11 = 11 printed.

NAMES AND PARTS (five-line staves, 163; right/wrong by my look at the print)
Decided 142: right 135, wrong 7; abstained 21 (not_in_lexicon 17 incl. the pale "Fag." and divisi "Vcelle. get."/"Bässe. get.", no_evidence 4). The 7 wrong, decided "label": p3 staves 4, 5, 6 (print: Horn 2, Trumpet 1/2, Trumpet 3/4; record: Trombone, Tuba, Trombone); p5 (print Posaunen read Tuba; print Pauken read "Percussion"); p8 (print Horn 2 read Trumpet; print Trumpet 3/4 read Trombone). The margin text the record holds for p3 staff 4 is "Posaunen. 6", staff 5 "Tuba. 3", staff 6 "Posaunen. 2 Tuba. 4": text from the neighbouring staves' labels and the player numerals, read into the strip of the wrong staff. Printed names read overall: 135 right of 163.
Slot (part) decided: only p2 and p9 (reason: position, widest system, 18 staves); every other system `no_reference`. Part join decided "slot", 20 parts (dossier 38; the print itself has 17 instruments on one staff each at p0). Parts in the file: Oboe, Clarinet, Bassoon, Contrabassoon, Horn, Horn, "Staff p2-s0-6" (a Trumpet), Trumpet, Trombone, Tuba, Timpani, Violin x4 (two are the divisi parts split wrongly: 4 Violin parts where the print has 2), Viola, Contrabass, "Staff p2-s0-18", Contrabass, "Staff p2-s0-20". A divisi cello is written as a part named Contrabass or a nameless part by slot position: not checked staff by staff.
Held out: 144 staves, one reason (`staff_not_identified`, no part named), every staff of 9 systems. Movement cuts: none decided (`no_boundary_detected`), right (one movement).

CLEF / KEY / METER AT EVERY SYSTEM START (11 systems, 163 five-line staves; right/wrong by my look)
Clef: decided on every five-line staff (the 24 one-line staves: abstained, no candidates; right to abstain). Wrong: 0 found. Alto viola right on all 11 systems; treble viola on p9 right; tenor trombone p2 and tenor cello p4 s1 and p5 right; bass horns on p6 right. No 2.539 fault on this score.
Key: decided on 160 of 163 (abstained 3 on brass: `disagrees_with_system/document`, `run_fits_no_slot_table`, `no_evidence`). WRONG decided: 12, all horns, trumpets and timpani that print NO signature (record: 1 sharp, or -1): p3 Timpani; p4 s0 Horn, Horn, Timpani; p6 Horn 2 (-1), Timpani; p7 Trumpet, Timpani; p8 Trumpet; p9 Horn, Horn, Trumpet. The print shows a sharp before the first note on several of those staves (sheet 4): hypothesis, not traced: the reader takes a first-bar accidental for a key mark. System key (voted) 4 sharps right everywhere.
Meter: print 2/2 once (p0, all staves). Read 2/2 voted on p0, carried on 9 systems, ABSTAINED on 1 (p6, `carry_outweighed_by_the_bars`); right 10, wrong 0, abstained 1.
By reader: clef "scored" and key "markers" both decided; meter "voted" then "carried".

RED BARS, UNREAD, NOTES (record and export)
Bars written red 111 (708 heads and rests); bars unread 10 (+5 partial); only on p2 and p9. Notes written: 1,032 events (92 guessed); the record's adjudication reads 4,578 events; not written 3,546 (staff_not_identified 3,015; too_narrow, claimed by barline etc. 531). Blue marks 99 (notes 83, rests 9, dynamics 7). Per page the file holds p2 and p9 only (7 bars each, 14 bars per part). Count taken from the PRINT of what a musician would expect: 10 pages, 11 systems; the file has 2 systems.

STRUCTURE FAULTS, LARGEST FIRST (sheets in /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2552-sheets/ with KEY.txt, print only)
1. PART JOIN LEAVES 9 OF 11 SYSTEMS UNWRITTEN. Sheet 2 (p0 lineup vs p2 divisi). Record: slot_index `no_reference` on every staff of 9 systems; 144 staves, 3,015 notes/rests not written, no mark. First stage that departed: ADJUDICATE `identity` slot rule (widest system = lineup; tied widest systems must agree on names). Why: divisi stave pairs make p2 and p9 wider than the first page's lineup, and they disagree on names. Carried by: 2.527 (one short system must not wreck the join) and 2.551 (a held-out staff is written unread) cover the symptom; NO lane covers the cause (a reference chosen by width where divisi staves widen a later system).
2. THE RUN DIES ON A ONE-LINE STAFF. Sheet 1. First stage: GATHER, `page_strokes.PageStaff.lines_at` (a staff whose detected `line_ys` has one entry) -> `stroke_map.map_strokes`. Costs: every page with a percussion line, here all 10. Carried by: no lane.
3. ONE-LINE STAVES ARE NOT FOUND OR NOT COUNTED. Sheet 1. 7 of 24 printed one-line staves lost (p0 finds one of five); the five-line count leaves them out of the system's staff count (that is why p2 and p9 tie at 18, and p0 counts 17). First stage: GATHER/EVALUATE staff detection and `system_staff_count`. Carried by: no lane (no ROADMAP row names single-line or unpitched staves).
4. WRONG NAMES DECIDED FROM THE NEIGHBOUR'S LABEL: 7 of 142. Sheet 3. Margin strip text "Posaunen. 6" on a Horn 2 staff, `label`. First stage: GATHER margin strip (fenced to 2.542) then ADJUDICATE instrument. Carried by: 2.542 reads names above the staff, 2.547 asks the part for the range/clef; no lane takes a decided name that contradicts the staff's clef (treble named Trombone).
5. KEYS DECIDED ON STAVES THAT PRINT NONE: 12 of 45 horn, trumpet and timpani staves. Sheet 4. First stage: ADJUDICATE key_signature (markers). Carried by: no lane (2.548 is clefs).
6. Divisi staves named wrongly/unnamed (Vc, Cb x2: 6 of 21 abstentions are "Vcelle. get."/"Bässe. get.") and 4 Violin parts in the file: follows from 1 and the lexicon; the `get.` divisi word is not read as part of the name.

THE THREE LARGEST FAULTS NO LANE CARRIES (as a musician would say)
1. "The score has a percussion block on single lines, and the program falls over on the very first page when it meets one."
2. "When the cellos and basses divide into two staves, the program decides the lineup from that page, can't agree, and throws away nine pages' worth of the score without marking it."  (the cause; 2.527/2.551 carry the symptom)
3. "The horns, trumpets and timpani have no key signature, and the program gives them a sharp because the first note has one."
(Close fourth: a Horn 2 staff named Trombone, 7 times.)

QUESTION FOR THE USER (convention not found in page-facts/DECISIONS by me; not searched exhaustively)
When a score splits the cellos (or basses) into two staves for a few bars, are those two staves one part (one Cello part with two voices) or two parts, and does a later page that prints one cello staff play both?

NOT RUN
No tiles, no judged replay, no bar truth (none exists for this plate), no dossier part-by-part check (38 parts), no look at the LilyPond PDF, no note-level check, no trace of why the two tied systems read different names (read from the code and the record), no trace of the key reader (hypothesis only), no re-run without the guard, no check of the four earlier scores for one-line staves, no tests, no `check`. Clefs/keys are checked from a left-edge look at pages 0-9 (mine), not stave by stave on every mid-system change.

BRANCH
lane-2.552, pushed to origin/lane-2.552. Worktree /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a96c9d10cbac0ec62.
