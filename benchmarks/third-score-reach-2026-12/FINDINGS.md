LANE 2.525 REPORT: a third score (Mozart 40 mvt 1, Baerenreiter NMA 1957) through the whole pipeline. Reach only, no code change, nothing pushed.

CAUSE AND PROCESS LESSON
- What a third publisher broke: the PART JOIN, not the reading. Every staff row of the movement became its own part: 395 parts in the MusicXML (9 expected), 384 of 395 staves unnamed. Cause (LEGACY not involved; STAGED export part join, coverage.part_join): the print names its staves only on page 0, so the join can only count staves ("ordinal"), and that needs the same number of staves in every system. One system on pdf page 5 (p5 sys1, 0-based) has 8 staves found against 9 printed: the lowest staff (cello/bass, y about 4750 px) is on the print and was not detected. The join then fell to "fragments" for the whole movement (join_reason deduced_anchor; staves_per_system [8, 9]). The 2-page smoke run joined correctly (9 parts, join "ordinal"). On Litolff and Brahms the join is "slot" (names repeated every system), so one lost staff never mattered there.
- Consequences measured: LilyPond "compiled" (exit 0) but the PDF is 2 A4 pages with 395 staves, and poppler cannot open page 1 ("page annotations too big"); only PyMuPDF opens it. 197 bar-check failures from lilypond. Not an engraving anyone could use.
- Process lesson: two plates that name staves on every system never showed that the whole part structure rests on ONE equal-count assumption. A single staff-detection miss costs the whole movement's structure; the three-measure plan never saw it because both tuned plates repeat names. Also: the same p5 sys1 holds 13 of the 32 red bars (9 of them box_refused:no_pitch), so one system explains 40% of the red.

THE CHOICE
Candidates (all scanned engraved prints, none Litolff/Breitkopf; each has a dossier):
1. Brahms 4, Simrock 1886 (imslp23141; 115 pp; dossier brahms-sym4-mvt1, 441 bars). Same plate style as the Breitkopf Brahms; least new.
2. Beethoven 6, Eulenburg 1938 (imslp516705; 152 pp; dossier beethoven-sym6-mvt1). Miniature score reprint; a very long movement.
3. Mozart 40, Baerenreiter NMA 1957 (imslp273434; 62 pp; mvt 1 = pdf pages 1-22 = indexes 0-21; dossier mozart-sym40-mvt1, 299 bars). PICKED: modern engraving, names only on page 0, small orchestra, 22 pages.
Dvorak 9 Simrock was rejected (training labels and Simrock p4/p6 lanes). Run before on Mozart 40: the September whole-work run and engraving-convention notes used a Mozart 40 fixture/truth (docs/engraving-conventions.md, chronicle-2026-09); 2.503 cut 36 labelling cells from Mozart 40 pages (none a measured page, not trained). No benchmark directory named after it. Not a measured acceptance plate.
Weights routed: "scanned input -> default (scan-tuned) weights" (page classifier says raster 100%).

THE SMOKE RUN (pdf pages 0-1, to export)
Worked first time: 453 s (about 200 s a page under load from another lane's 2-page gather), 6.8 GB peak. Record, MusicXML (valid, 9 parts, 225 measures), .ly, and a 4-page PDF all written. 9 parts, join ordinal, 0 red, 15 blue, 0 OCR timeouts. First finding already there: meter abstained on all 4 systems (red "meter?" words).

THE WHOLE RUN (pages 0-21, GATHER through EXPORT, main 517962e08 defaults, nohup, OMR_SURYA_KEEP_ALIVE=0, 95 GB free at start)
Exit 0, 89 minutes, peak 11.3 GB. 22 of 22 pages read, 0 crashed. 4 OCR guard events in the log (2 "worker silent", 2 "crop wall-time guard"; machine was shared with another lane): test-artifact class, named not chased; page 0 lost one staff name in the whole run (8 of 9) that the 1-page and 2-page runs read (9 of 9).
Record: library/_shared-records/mozart40-barenreiter-mvt1-whole-20261214-third.record.json (0.52 GB). Outputs in out/2525-run/ of the worktree.

REACH TABLE (system = 2 per page, 9 staves printed per system; name/clef/key/meter columns are decided/narrowed/abstained verdicts; blue includes other guessed marks)
| page | staves found | name d/n/a | clef d/n/a | key d/n/a | meter d/n/a | bars | red | notes plain | blue |
| 0 | 18 | 8/0/10 | 18/0/0 | 18/0/1 | 0/0/2 | 99 | 0 | 274 | 2 |
| 1 | 18 | 0/0/18 | 18/0/0 | 18/0/2 | 0/0/2 | 126 | 0 | 364 | 13 |
| 2 | 18 | 0/0/18 | 18/0/0 | 18/0/0 | 0/0/2 | 108 | 4 | 368 | 9 |
| 3 | 18 | 0/0/18 | 18/0/0 | 18/0/0 | 0/0/2 | 144 | 0 | 228 | 7 |
| 4 | 18 | 0/0/18 | 18/0/1 | 18/0/1 | 0/0/2 | 126 | 3 | 268 | 31 |
| 5 | 17 | 3/0/14 | 14/0/4 | 13/0/5 | 0/0/2 | 110 | 13 | 179 | 44 |
| 6 | 18 | 0/0/18 | 18/0/1 | 18/0/3 | 0/0/2 | 117 | 0 | 385 | 36 |
| 7 | 18 | 0/0/18 | 18/0/0 | 18/0/3 | 0/0/2 | 126 | 0 | 412 | 18 |
| 8 | 18 | 0/0/18 | 18/0/0 | 18/0/1 | 0/0/2 | 108 | 0 | 353 | 44 |
| 9 | 18 | 0/0/18 | 18/0/0 | 18/0/0 | 0/0/2 | 108 | 0 | 462 | 13 |
| 10 | 18 | 0/0/18 | 18/0/0 | 18/0/2 | 0/0/2 | 126 | 1 | 275 | 14 |
| 11 | 18 | 0/0/18 | 18/0/0 | 18/0/0 | 0/0/2 | 126 | 2 | 318 | 15 |
| 12 | 18 | 0/0/18 | 18/0/0 | 18/0/2 | 0/0/2 | 117 | 0 | 268 | 1 |
| 13 | 18 | 0/0/18 | 18/0/0 | 18/0/2 | 0/0/2 | 126 | 1 | 358 | 4 |
| 14 | 18 | 0/0/18 | 18/0/0 | 18/0/0 | 0/0/2 | 108 | 2 | 393 | 4 |
| 15 | 18 | 0/0/18 | 18/0/0 | 18/0/1 | 0/0/2 | 108 | 0 | 404 | 5 |
| 16 | 18 | 0/0/18 | 18/0/0 | 18/0/1 | 0/0/2 | 108 | 3 | 375 | 3 |
| 17 | 18 | 0/0/18 | 18/0/0 | 18/0/2 | 0/0/2 | 162 | 0 | 267 | 6 |
| 18 | 18 | 0/0/18 | 18/0/0 | 18/0/4 | 0/0/2 | 135 | 0 | 359 | 22 |
| 19 | 18 | 0/0/18 | 18/0/0 | 18/0/1 | 0/0/2 | 126 | 0 | 301 | 9 |
| 20 | 18 | 0/0/18 | 18/0/0 | 18/0/0 | 0/0/2 | 126 | 2 | 469 | 8 |
| 21 | 18 | 0/0/18 | 18/0/0 | 18/0/1 | 0/0/2 | 144 | 1 | 398 | 10 |
(Per page bars are parts x measures of the fragmented file, so they are 395-part bars, not 9-part bars; the key column counts a few extra verdicts.)
Whole movement:
- Systems 44 (dossier: 299 bars; the file's 395 "parts" hold 2,684 part-bars). Staves found 395 of 396 printed (one missed, p5 sys1). Staves NAMED 11 (first system); 384 unnamed (370 no_evidence, 14 not_in_lexicon); narrowed 0. The roster says Clarinet; the print has no clarinet staff and none was invented.
- Clef: 385 read, 3 guessed, 3 abstained (all p5 sys1). Key: 362 read, 28 guessed, 4 abstained (needs_clef 3, p5 sys1). Meter: 0 read of 44 systems, all 44 abstained and marked "meter?" red (see below).
- Bars: 2,684 = plain 2,477 + with guesses 175 + unread red 32. Red by first loss: no_box_drawn 18, box_refused:no_pitch 9, value_narrowed 2, box_refused:on_a_rest 1, on_a_read_meter 1, boxes_written_bar_not_placed 1. 13 of 32 are p5 sys1.
- Notes: 7,786 written, 299 blue (plain 7,487); unread notes: 32 red bars; 1,556 notes/rests not written (owned_by_another_staff 526, claimed_by:barline 302, clipped_fragment 203, tremolo_slash_crosses_stem 69, duration_narrowed 66). Blue by rule: accidental_family 166, fill_clef_gap 101 (pitches read through an inferred clef; p5 sys1), fill_part_key 17.
- MusicXML: well-formed XML, 395 parts, 2,684 bars (smoke: valid, 9 parts). Valid as a file; wrong as a score (395 parts). I ran no schema validator.
- LilyPond PDF: compiled, exit 0, 2 pages, 395 staves squeezed, page 1 unreadable by poppler. NOT engraved in any usable sense. Single-page exports (below) engrave properly.

THE REASONS COMPARISON (12-13 night records, Litolff 16 pp and Brahms 27 pp; rate per box of its kind)
Top by count here: ties refused ink_is_a_staff_line 1,554 (77% of tie boxes; Litolff 34%, Brahms 65%; not new, commoner than Litolff x2.3); noteheads claimed_by:barline 302 (3.3%; Litolff 0.8%, Brahms 10.1%); clipped_fragment 203 (2.3%, same as both); duration abstained owned_by_another_staff 713 (6.5%; both 10.9%); accidentals one_ink_absorbed 261; dots dot_role_ambiguous 161; tremolo_slash_crosses_stem 69 (0.8%, x2.7 of both; just short of 3x).
NEW (zero on both other plates) or 3x commoner:
- meter abstained "bars_name_a_length_without_a_form": 43 of 44 systems (Litolff 0, Brahms 0). Candidates are 2/2 and 4/4. The print gives the cut-time sign once (system 0), the detector found it on 3 of 9 staves (timeSigCutCommon 3 boxes), the meter rule needs a majority ("too_few_staves_read_it"), so nothing is read and nothing can be carried onto the 43 later systems that print no meter. The abstention itself is right (never guess); the loss is upstream of it.
- system_key abstained no_staff_read_a_key 42 of 44 (0 on both), group_symbol abstained no_identity 42 of 44 (0 on both).
- instrument abstained: 384 of 395 (97%) vs Litolff 39% and Brahms 1%: the 2.5x-90x class, caused by names printed once.
Not new but large here: stem_value abstained lone_head 77% (Litolff, Brahms 34%) - x2.3, not 3x.

SEEDED 12 RED BARS (seed 2525, from the exporter's 32; MY LOOK ON THE PRINT, labelled mine, sizes nothing)
1 p5 s1 staff7 bar 78 (no_pitch): two half notes with stems and tremolo slashes: real notes, red is right in effect, pitch refused.
2 p16 s0 staff1 bar 211 (on_a_read_meter): a whole-note chord at the bar start right after clef and key: a real chord refused as sitting on a read meter.
3 p4 s0 staff8 bar 60 (no_box_drawn): a whole note on the page, no box drawn.
4 p13 s0 staff5 bar 178 (no_box_drawn): a sharp and a whole note at the bar start beside the barline, no box drawn.
5 p5 s1 staff4 bar 74 (no_box_drawn): the cell is a narrow stub; the bar's content lies left of it; I could not see a note in it.
6 p20 s0 staff4 bar 270 (no_box_drawn): empty-looking bar after the clef; I see nothing to read.
7 p5 s1 staff7 bar 77 (no_pitch): two half notes with tremolo slashes and a forte: real.
8 p2 s1 staff1 bar 32 (no_box_drawn): two whole notes side by side after clef and key: real (a pair), no box drawn.
9 p5 s1 staff0 bar 74 (no_box_drawn): stub cell, empty to my eye.
10 p11 s1 staff4 bar 153 (no_box_drawn): the staff is empty; a whole note below sits on another staff's ledger: nothing in this bar.
11 p14 s1 staff7 bar 198 (boxes_written_bar_not_placed): a whole note above the staff: real, boxes existed but no event placed.
12 p14 s0 staff1 bar 191 (value_narrowed): two whole notes: real, value left narrowed.
Count by my look: 8 of 12 hold real notes the page shows (1,2,3,4,7,8,11,12); 4 look empty or stubs (5,6,9,10, two of them the p5 s1 stub cells). Whole notes / whole-note pairs at a bar start are the commonest missed mark (3,4,8,12, 11).

WHAT I WOULD TRACE FIRST
1. The one lost staff on p5 sys1 and what it cost: 1 of 396 staves, 13 of 32 red bars, all 3 clef abstentions, 4 key abstentions, 101 blue clef-gap guesses, and the whole-movement part join (395 parts instead of 9). Trace: why staff detection returned 8 staves for a system where the cello staff is clean ink; then whether the part join may repair a single short system (it has the page-0 names and 9-staff majority) rather than fragment all 44. Count: 1 system, 1 staff, 395 parts.
2. The cut-time sign: 3 of 9 staves detected on system 0 and 43 systems of unread meter, so every part carries "meter?" and LilyPond writes a default 4/4. Count: 44 systems.
3. After those, whole notes at a bar start (no_box_drawn, 14 of the other 19 red bars).
Do not build on a guess; both 1 and 2 are single-site, small-count causes, so by the size rule item 1 is worth a lane only for the join policy (every score with names on page 0 only is exposed to it), not for the staff.

PATHS
Worktree: /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a4accce779efcc0fc (branch lane-2.525, no commits, nothing pushed). Run: out/2525-run/{run.sh,run.log,pages.txt,summary.txt,*.musicxml,*.ly,*.pdf,*.coverage.json}; smoke out/2525-smoke/; single pages out/2525-p0/, out/2525-p11/.
Record: /Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/mozart40-barenreiter-mvt1-whole-20261214-third.record.json
Facts and reports (scratch): /private/tmp/claude-501/s/939606582134/scratchpad/{moz,lit,bra}.facts.json, moz-report/report.report.md, per_page.py
Pictures: /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2525-sheets/ : mozart40_p01_scan_as_printed.png, mozart40_p01_ours_engraved.png, mozart40_p12_scan_as_printed.png, mozart40_p12_ours_engraved.png, mozart40_12_red_bars_seed2525_sheet1_bars1-6.png, ..._sheet2_bars7-12.png. NOTE: the engraved pages come from one-page re-gathers of page 0 and page 11 (the whole-movement engraving is unusable); same code and weights. Page 12 (index 11) is the middle page; page 1 (index 0). Engraved page 1 (index 0) names all 9 staves and shows "meter?" in red.

NOT RUN
No blind tiles, no judged-claims replay, no bar-truth (no hand truth exists for this plate), no dossier-based wrong/right check of clef/key/meter (the dossier is per part and the file has 395 parts, so no comparison was possible; the key of Bb... clef and key were read plausibly on the print only by eye), no schema validator for the MusicXML, no second run to see whether the 4 OCR guard events change the reading, no run of any other candidate, no push, no landing, no contact.
