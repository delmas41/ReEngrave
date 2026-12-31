# 2.598 -- a dot belongs to its note: A DESK STUDY, no build

Written here by the manager from the lane's returned report (a hook refuses the lane's own write of this file).
The numbers are the lane's; the judgments named are Sean's. Scripts and data: `origin/lane-2.598` cc1299316,
`benchmarks/dot-belongs-to-its-note-2598-2026-12/{measure,data}/`; sheets `out/print/2598-r1/`.

## Round 1 (2026-12-17, Sonnet): THE DOT READERS NEVER ASK WHETHER THE INK IS ALREADY ANOTHER MARK'S
STAGED, main at its defaults, saved records and page ink only, no gather. Every gap and size below is INK.
Sean's diagnosis after his six dot tiles (DECISIONS 2026-12-17): *"it feels like a dot and arc reader issue. Arc
reader should claim all of that ink and a single dot should not be able to be read that far away from the note
head.... not to mention a clear 8th rest should be read as one..."* -- all three hold.
CAUSE: the dot readers take three kinds of evidence by place or box centre (`_attached_dots`,
`_dots_boxed_as_heads`, `dot_ink_no_box`) and none asks whether the ink already belongs to another mark.
`_dots_boxed_as_heads` never consults `notehead_is_an_eighth_rest` (the manager's check: no mention of a rest or
a claim anywhere in that function). The arc claim (`system_arc`) stops short of a tie's tip cut by a staff line.
Main is safe only by luck: a head step with residual 0.5 makes `mark_head_compatible` answer None, so the
place-only rule stays asleep; 2.593's clean ink place woke it.
PROCESS LESSON: a guard that holds only because a neighbouring reader is unsure is not a guard.

A. THE SIX JUDGED BARS
 1. Litolff p11 Oboe 212 (no dot): CONFIRMED. The speck is 4 x 4 px of ink above a 0.32 sp staff line, in line
    with the tie's body that comes out below the line. Its stroke (1523) is unclaimed and so is the tie's first
    piece (1542): the arc's claim stops about 1.3 sp short of the tip. (`page_arcs` tracer not run.)
 2. Brahms p5 Cello 45 (no dot): CONFIRMED. The "dot" is the knob of the eighth rest, 1.9 head widths away,
    decided `notehead_is_an_eighth_rest` True and written as the rest: one ink read twice. Written dotted PLAIN
    because the value is DECIDED and the bar sum only marks the bar red.
 3. Brahms p8 Clarinet 46 (a dot): lost on main because the dot bound to a refused twin box (`.../2/0/12`);
    `head_oval_from_ink` returns None on a twin, so the test fell back to the head BOX centre, about 17 px above
    the ink.
 4. Brahms p8 Bassoon 51 (a dot): `dot_role` abstains on main (`dot_role_ambiguous`), head step 3.5, residual
    0.5. Not fully traced.
 5. Brahms p8 Violin 58 (a dot, lost with the switch ON): hypothesis only (the ON rows were not saved) -- main
    reads the unboxed blob by `dot_ink_no_box`; ON drops it, probably through the head step. Viola 56 is the same
    path, gained with ON.
B. HOW FAR A REAL DOT STANDS (34 judged: 28 real, 4 not; the rest unplaced)
   real dots:  gap from the head's right ink edge 0.11-0.63 sp = 0.07-0.42 head widths; height -0.70..+0.58 sp
               from the head's centre; 0.40-0.80 sp across. Brahms tops out at 0.55 sp; the one Litolff real dot
               is 0.63 sp.
   not dots:   Oboe 212 speck 0.25 sp (0.14 hw); Litolff bar 50 speck 0.82 sp (0.52 hw; small: 0.25 sp high);
               2.151 tile 11 1.83 sp (1.85 hw); Cello 45 knob 2.73 sp (1.90 hw).
   An empty band 0.63-0.82 sp, but its far side is ONE speck and both plates tuned it. Third publisher (Mozart,
   Baerenreiter, 53 attached dots, NO truth): gap median 0.47 sp, 95th percentile 0.69, max 0.82; of 21 with
   head-ink edges, 4 stand beyond 0.42 hw (max 0.62). So distance alone is not a deciding rule yet.
C. TODAY ON HIS THREE TRUTH PAGES (main)
                    printed  right  false       missed
   Litolff pp2-3       2       1    1 (bar 50)    0
   Brahms p1          24      22    0             1 (Horn 22, the lower dot)
   13 Brahms notes are unread; Clarinet bar 10 counted right (an onset shift in the lane's matching).
D. DOTS ON INK ANOTHER MARK ALSO READS (saved pages; box overlaps only identify): Brahms pp0-1 173 attached, 3
   (2 a rest, 1 a word); Brahms pp5/8 392 attached, 3 (an arc); Litolff p3 1 (an arc); Mozart 218 attached, 2
   (a head).
THE THREE NEVERS, on 4 not-dots and 28 real dots Sean has judged:
   (2) ink read as, or claimed by, another mark is never a dot:  stops 3, costs 0 (not Oboe 212: unclaimed)
   (3) an arc claims its tip through a staff line:               stops 1 (Oboe 212), costs 0
   (1) a dot stands close beside its note, cut at 0.45 hw:       stops 3, costs 0 (0.40 hw would cost 4)
THE LANE'S RECOMMENDATION: (2) first, at ADJUDICATE -- the stroke claims (`claimed_area`) are filed at GATHER
before the dot is read and the eighth-rest verdict at ADJUDICATE; then (3) at GATHER; distance only as a
narrowing until a third publisher is judged. One question for Sean: does a real dot ever stand more than about
half a notehead's width from its note?
NOT VERIFIED (the lane's): `page_arcs` not run; the ON-arm rows of tiles 2 and 5 inferred; the older saved gather
(11-05) stands in for 12-17 on tiles 1-4; Litolff 2.151 tile ids not placed; D is on saved pages, not all sample
pages; Mozart has no judged truth; tile 4's abstain reason; populations are small throughout.

## Round 2 (2026-12-17, Sonnet; `origin/lane-2.598` f08a61812; BUILT, switch OFF; the lane's numbers, the manager's checks marked)

### Cause and process lesson
The dot readers took a dot by its place or its box centre and never asked WHOSE INK it was. Brahms p5 Cello 45's rest
knob is read as a dot only when another reader (2.593's place from ink) wakes the head-place test that today answers
"unsure". LESSON: a guard that holds only because a neighbouring reader is unsure is not a guard.

### Built: `OMR_DOT_NEVER_ANOTHER_MARKS_INK` (STAGED ADJUDICATE; allow-list, default OFF)
THE RULE: ink already read as another mark -- a rest, a tie or slur, a word or letter, a notehead -- is never also a
note's dot. Never refuse a dot because a box lies over it: the ink itself must be the other mark's.
BUILT FOR A REST'S INK AND AN ARC'S INK ONLY. Two other owners were tried and were wrong, so they are left out: a
WORD's claim took a real dot as one of its letters (Brahms p0 `0/0/9/0/12`: the note went out plain and its bar red);
the page HEAD reader reads real dots as heads (Mozart p4 `4/1/3/3/6`). A dot merged into a tie's stroke is "cannot
tell" and is KEPT. A refused dot records `dot_is_another_marks_ink` and the other mark.
Code: `adjudicators/aug_dot_join.py` (the predicate, `reconcile_unjoined_dots`), `adjudicators/rhythm.py`
(`_attached_dots`, `_dots_boxed_as_heads`, the duration call site). The owner facts are filed before `Q.DURATION`.
INK OR BOX: every value from ink (claims by page stroke, stroke extents); a box only says where to look.

### Measured (rule ON against OFF on saved records, re-adjudicated; no gather; NOT the full page sample)
- Litolff p3 Bassoons bar 50: one false dot gone, B2 and D3 wrong to right, red bars 17 to 16. p2 unchanged.
- Brahms p1: dots 161 to 161, red 9 to 9, nothing changed. Brahms pp 0, 5, 8 (20261216-night): 0 lengths changed.
  Mozart pp 4, 8 (a third publisher, no judged truth): 0 changed.
- Judged right to wrong 0 (Litolff 93/5, Brahms p1 76/8, Brahms pp 0/5/8 59/2 the same ON and OFF).
- Controls from real saved cases, each shown failing without the rule: REFUSED Cello 45 (with the head-place test
  patched awake), 2.151 tile 11, Litolff bar 50; KEPT Clarinet bar 10 (a real dot under a tie's box), Mozart p4,
  Brahms p5 staff 13 (under a multi-bar rest's box), Brahms p0 staff 9 (inside a word's rectangle). 17 tests.
- Fast tier on the lane's merged tree 13,799 passed, 0 failed; `staged.check` 246.
MANAGER'S CHECKS: only the two reader files, the test and its data, the flags and data-flow pages and the benchmark
changed; the predicate is OFF unless set; the 17 tests pass; on the print (`out/print/2598-r2/sheet_1.png`) the three
refused marks are two eighth-rest knobs and a tie's tip.
NOT VERIFIED (the lane's): no real dot touching a flag was found (no control); `dot_ink_no_box` unchanged; three
Brahms p5 dots at a tie's start are one blob with the arc and kept, not judged; word, notehead, accidental and clef
owners not built; Cello 45 reproduces only with the head-place test patched awake.
LANDING: switched OFF, under Sean's 12-14 "Land anything that is finished and meets our general criteria". ON waits
for a full page-sample read.

## The rule read ON over the full page sample (2026-12-18; the manager's run; STAGED ADJUDICATE)
`lane_report --flag OMR_DOT_NEVER_ANOTHER_MARKS_INK --from adjudicate --tag 20261213-night --workers 1` on main
(8f18a66b0's tree), both arms re-adjudicated from the 13 December night's gathered record (the default tag's record
no longer exists); 63 minutes. `data/on-read-2026-12-18/{report.txt,unjudged.txt,key.json}`; sheet
`out/print/2598-on-read/sheet.png` (orange box = where to look, nothing of ours read into it).

- **Litolff** (pp 2, 4, 6, 8, 9, 10, 11, 16; 5,902 notes and rests): NOTHING CHANGED in the written file.
- **Brahms** (pp 0, 4, 5, 8, 12, 14, 19, 25; 6,861 notes and rests): 4 dots removed (p14 system 1 staff 0 bar 4, two
  dots on one two-note chord; p19 system 1 staff 2 bar 8; p25 system 1 staff 10 bar 5), 7 blue marks fewer, 3 of our
  own blue words fewer, red bars 72 -> 69 (all three in those bars).
- Sean's judged answers: right->wrong 0, unwritten->wrong 0 on both plates. His bar truth (Litolff pp 2, 4, 6, 8, 9,
  10; Brahms p4): right->wrong 0, unwritten->wrong 0, nothing moved at all.
- **The four dots, on the print (the manager's look at the sheet, tiles 1, 2, 3, 5):** in each place a black note is
  followed by an eighth rest and NO dot is printed beside the head; the dot was the rest's knob. All four removals
  are right by the print. None stands on a truth page or under a judged tile (the report's "NOT JUDGED 11").
- The report's control line says neither arm reproduces the 12-13 record (the tree moved since); both arms were
  made by the same process on the same tree, so OFF against ON is like against like.
- Not seen: Litolff p3 and Brahms p1 (truth pages outside the sample); a fresh gather (the rule is ADJUDICATE only).

**Verdict (OURS):** meets the general criteria (DECISIONS 2026-12-14); sent to a small landing agent to switch ON.

## Lane 2.745 (2026-12-30; STAGED INFER): a bar one dot short takes the dot the other parts print, written blue -- built OFF

**Cause.** The judged note (Brahms p19 Clarinet 352) is a correct reading: the scan has no dot, so ADJUDICATE DECIDES a plain quarter. Nothing is narrowed, so no existing INFER rule may speak, and the harness refuses every change to a DECIDED verdict. **Process lesson.** "A DECIDED note is never moved by the bar" and "write it blue" meet on the one case they were said about; the rule was built with ONE declared, narrow exception (`Rule.dots_a_plain_reading`: a plain `adjudicate_duration` length gains one dot, nothing else). Sean said yes on 2026-12-30: the dot may be given to a note read for certain as plain (rule 4.3 and the page fact now say so). Second lesson: the first replay got 2 of 3 bars wrong; a bar short by the size of one dot is also a bar missing an eighth.

**Switch** `OMR_DOT_ONE_PART_LACKS_AND_OTHERS_PRINT_IS_BLUE` (default OFF). Code `inferences.dot_other_parts_print`, `infer._is_the_plain_reading_dotted`.

**The rule** (ours where marked): a bar wholly read, one voice, no tuplet, printed meter, short by exactly half of one plain note; another staff of the system, its bar wholly read, has the same rests and notes of the same lengths in the same order (OURS: "the same rhythm") but for that note, dotted there by a dot mark of its own. Never: no other part prints it; short by anything else; a guessed length in the bar or on the witness; a note, rest or flag boxed in this bar standing where no read note or rest stands.

**Ink or box (round 1; replaced by round 2 below).** The other part's dot: a detector box judged by `dot_role` (`dots_attached`), not an ink crop. Lengths and rests: ADJUDICATE's duration verdicts (head ink, beam/flag ink, rest class). Same beat: the order and lengths of events, no x alignment. The unexplained-mark refusal: box class and box x only.

**The first replay's two wrong bars** (Brahms p19 Violin, both systems, bar index 5; print quarter, eighth, dotted quarter; the eighth boxed as refused rests or a bare flag): the quarter looked one dot short of parts playing two dotted quarters. Fixed by the unexplained-mark refusal; both are tests, and without the refusal both fire. NOT closed: an eighth the detector drew no box on at all would still pass. An ink check (a stem or flag with no read note) is not built; on the first of these bars the page stem reader filed no stem for the eighth.

**Replay, rule alone, on saved gathers** (re-decided on this branch; not page reads). Fires:
- Brahms p19 Clarinet bar 352, Bb5: dotted quarter. Right (his ruling).
- Brahms p5 Horn bar 91, Bb4: dotted quarter. Right (his recorded bar has 1.5; today we write 1.0; the dot IS printed and unread).
- Brahms p7 system 0 staff 9 first bar (PDF page index 7, not one of his pages): dotted half. The print has the dot (our look).
- Brahms p1, p4, p14, p25 and Litolff full size p1, p2, p3, p5, p7, p8, p9: no firing.
Judged right -> wrong 0; invented 0.

**Gathers used** (newest that decides a meter): Brahms p0/1 and p0/14/19 lane 2.737 (12-30, p19 with and without `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK`); Brahms p4 p5 p8 p25 and Litolff p5 p7 p8 p9 the 12-26 night case-book gathers (older than the GATHER readers landed since); Litolff p1-3 lane 2.726 (12-30). Not checked: most of Brahms p8 (on the 12-26 gather 44 of its cells have no decided meter; only 9 non-empty cells were testable); no page read.

Tests: `tools/omr/tests/test_staged_dot_other_parts_print_2_745.py` (14).

Controls (re-decided Brahms p0/14/19 with `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK=1`). Switch unset: MusicXML and LilyPond byte-identical to origin/main. Switch ON: only the Clarinet bar changes -- the Bb5 is written dotted, blue; the bar adds up, so its red mark, the second voice and the two guessed-onset flags go, and the C#5 eighth returns as a chord with the A5. `staged.check` open=255, unset and ON.

## Lane 2.745 round 2 (2026-12-31): the dot and the unexplained mark read from ink

**Cause.** Round 1 answered from boxes: the other part's dot was a box `dot_role` attached, and "is a mark still unexplained" compared box columns (rule 4.9 not met). **Process lesson.** Two: a box name is not a mark (the one known case needs a "flag8thUp" box passed over that is really the tip of the flag on the stem rising from the staff below); and a test helper that rebuilt the log inside a per-row loop ran for 40 minutes and was never run before the checkpoint.

**The flag box with no ink of its own** (round 1's checkpoint skipped every such box, judged by nobody). Real cases in the bars that reach the check, over the re-decided gathers: ONE, the Clarinet 352 bar's own (Brahms p19, box 1622,1219 to 1647,1247): the box holds only the top tip of the flag of the Bassoon's stem below (crop looked at). Skipping every such box could turn "cannot tell" into an answer (no strokes gathered, or a real flag whose ink runs on into its stem), so it now refuses unless the ink says whose it is: an upright stroke under the box whose ink touches a notehead of another staff (or a read note of this bar), and no unread head of this bar (`inferences._flag_on_another_staffs_stem`, `STEM_TOUCH_PX` = 3, OURS). No strokes, no stem or no head: the bar is not dotted. Tests both ways on the real stem.

**Ink or box, value by value.**
- The witness's dot and where it stands: INK (`dot_ink_beside_its_head`: a separate round piece, sized against the page's dots, right of the head's ink, in its dot space). Which dot is tried: BOX (the one ADJUDICATE's box window attached; an unboxed dot is never seen).
- The head's place (line or space): INK (`NOTEHEAD_STAFF_POSITION`, `HEAD_INK`).
- Unexplained mark: where it stands is INK; which boxes are asked about, and what class they are, BOX.
- Note and rest lengths, the events and their order ("same beat"): VERDICTS from earlier stages (event grouping and the simultaneous-heads refusal use box places). A rest's length is the detector's class -- it needs an ink reader of rest kinds.
- The dot written on the target note: from the bar and the witnesses, not from the target's ink (there is none). Blue.

**Loss ledger (not built).** A HALF note can never be a witness: a hollow head has no `HEAD_INK` row (seen on the round-1 firing at Brahms p7 system 0, the dotted half, which now refuses: "no other part prints the dot" -- its only witness's heads are halves). Rest length from the class. Only box-attached dots are tried. An eighth with no box at all would still pass the unexplained-mark check.

**Replay, rule alone, on saved gathers** (re-decided on this branch; NOT page reads). Scripts: `measure/l2745_run.sh` (census), `l2745_flagskip.py`, `l2745_export.sh`. Fires: Brahms p19 Clarinet 352 (witnesses staves 0, 1, 3, 10, 11); Brahms p5 Horn 91 (witnesses 11, 12). Nowhere else: Brahms p1, p4, p7, p8, p14, p19 other bars, p25; Litolff full size p1, p2, p3, p5, p7, p8, p9. No meter on the p3/p5 Brahms gather, the p3-4 Litolff gather and the p7-9 Litolff gather of 2.722, so those three say nothing (lit1226 covers the Litolff pages with a meter).

**Exported files** (from the saved gathers, `l2745_export.sh`; MusicXML and LilyPond). Switch unset == origin/main byte for byte (Brahms p19 gather and the 12-26 Brahms gather); "0" == unset (p19 gather). Switch ON, one bar per plate page:
- Brahms p19 Clarinet 352: Bb5 quarter -> dotted quarter, blue; the bar adds up, so its red mark and the three guessed-onset blue flags go.
- Brahms p5 Horn 91: Bb4 quarter -> dotted quarter, blue; the red mark goes, and the C4 eighth that stood alone as a second voice is written as a chord note with the C5.
Nothing else in either file moves. `bar_truth compare --plate brahms --page 5` and `--page 19` (traced exports): value wrong->right 1 on each, right->wrong 0, unwritten->wrong 0. Litolff: no file changes (no firing).

**Checks.** `staged.check` open=255 unset and ON. Registry, flag and `test_infer*` tests with the switch ON: 221 passed; the 2.745 tests: 21 passed. `docs/data-flow.md` not regenerated (landing).

## Probe EE (2026-12-30; ROADMAP 2.741; STAGED; read-only, builds nothing): augmentation dots lost or invented, on notes and on rests -- NOT A LANE: the dot is right on about 99 in 100; what is left has no one cause, and an ink finder for the unboxed dot does not pass the dry run

**Cause.** A dot is still found by the detector's BOX, not by the ink at the note's dot place: a real dot the detector did not box is never seen (4 notes), and a boxed one can be handed to another box of the same head (2 notes). Outside that there is no shared cause. **Process lesson.** A "lost dot" count taken from note lengths is half other things (an extra note moving the beat, a head read as hollow, a dot the plate never printed); check each one on the print and the record before calling it a dot fault. And the 12-30 judged case (Brahms p19 Clarinet 352) has NO dot printed on this scan.

**The count** (`zsh probe-EE/run.sh`: every written dotted length against his answered bars; one row per note mark). Saved files of different ages, newest per page: Brahms p1 p14 p19 from 12-30, p4 p5 p25 from 12-29, p8 from the 12-26 night file; Litolff full size p1 p3 p5 p9 12-29/30, p2 p8 12-29, p7 12-26 night. No page was read.

| | right | written, dot missing or length wrong on a dotted note | dot we write that he does not | dotted note not written at all (heads, not dots) |
|---|---|---|---|---|
| Brahms | 1,267 | 11 | 6 rows | 31 |
| Litolff full size | 1 | 0 | 0 (3 on the 12-26 night file, specks, gone under 2.713) | 0 |

**Rests: nothing to count.** His answered bars on both publishers hold NO printed dotted rest (every dotted rest there is an `s/4.` spacer of the two-voice notation), and we write none in those bars. So the 12-29 ruling on dotted rests cannot be measured here.

**The 11 lost rows by first cause** (`probe-EE/trace.py`, `dump.py`; the dot's ink by `claim_readout`'s page canvas, `ink_at_dot.py`). Values are read today from the dot's BOX (`rhythm._attached_dots`, `adjudicate_dot_role`); the head's side is partly ink (`aug_dot_join.head_oval_from_ink`, `Q.DOT_STAFF_POSITION` local ink).

| first cause | notes | stage |
|---|---|---|
| printed dot never boxed; its ink has NO owner | Brahms p1 Horn 22 (lower note), p5 Horn 91 (dot joined to the slur's start), p8 Bassoon 144 two notes | GATHER |
| boxed, but the written head fails the place check and the dot goes to another box of the same note | p19 Viola 359 (dot level with a ledger-line head, read "on a line"; given to the neighbour strip's copy of the head); p8 Clarinet 136 (head's place unreadable; given to a refused cut piece) | ADJUDICATE `dot_role` |
| not a dot fault: an extra note moved the beat | p4 Clarinet 66 (extra G5), p14 Viola 274 (extra G3) | -- |
| not a dot fault: head value wrong | p8 Clarinet 143 (black head read hollow; its dot box abstained `dot_role_ambiguous`); p4 Cello 75 (read a sixteenth; not traced) | ADJUDICATE |
| no dot printed on this scan | p19 Clarinet 352 | print |

**The 6 invented rows.** FOUR are invented dots: p5 Contrabass 86 (a speck, 24 px, that passes the speck rule), p5 Oboe 83 (a piece of a slur boxed as a dot), p8 Oboe 145 (two voices joined on one stem, the upper note's dot shared to the lower), p5 Cello 79 (C3 eighth written dotted with no dot box near; its duration verdict cites the dot of the A3 far to its left -- NOT explained). The other two rows (p19 Violin 356, Viola 367) are a real dotted note written one beat early, not an invented dot. (Viola 63, double-dotted from a speck on the 12-26 night file, is written single-dotted on the 12-29 file.)

**Checked and excluded: 15 string-chord notes written without the dot their chord mates carry.** The count above cannot see them (the scorer reads a chord's length from its first note). Looked at on the print: none has a dot printed beside it. This is Sean's 2026-12-12 string reprint ("no dot where none is printed") working, not a loss.

**The rule tried (ours), and its never.** "A small round solid dot standing just right of a note, level with it or in the space beside it, is that note's dot. Never: a speck; a dot above or below a note (a staccato); ink joined to a slur or a beam; ink another mark owns."

**Dry run** (`probe-EE/dry_run.py`, every written note of all his answered bars, both publishers; adds only). Window from 0.7 space above to 0.45 below the head, dot not over or under another head: finds 2 of the lost (Bassoon 144, Viola 359), INVENTS 1 (Litolff p9 Cello 297, a blob larger than a dot). Horn 22 and Bassoon 144's second dot are free unowned ink by the canvas but outside the script's finder (lower-voice dot below the window; the two notes of the bar share one row). A wider window (-1.0 to +0.7) invents 20, nearly all Litolff staccato dots. The same finder sees no free dot on 210 of 853 dots we already write right, so it can never be used to REMOVE a dot, and it removes none of the 4 invented ones safely.

**Verdict under rule 6.8.** Reads at most 4 notes of about 1,300 dotted ones, invents at least 1 as written: no lane. Leftovers go to the loss ledger (ROADMAP 2.601): the unboxed dot is the detector's box standing in for the ink; the two wrong-box bindings belong with the head-copy and head-place work.

**For the bar-truth session (truth file NOT edited).** Brahms p19 Clarinet 352 records `Bb5/4.`; the print has no dot, and his 2026-12-29 ruling is that recorded bars hold only printed dots (said of staccatos).

**One question for Sean (not sent).** Tile `out/print/probe-EE/tile_brahms_p19_clarinet_352.png`: "There is no dot after the boxed note on our scan, though the bar needs one and the oboes and bassoons have it. Should the reader write the dot in blue because the bar needs it, or leave the bar red?" Today's rule (4.3) says red.

**What was tried before.** 2.127 (a dot seen beside a note must not leave it plain), 2.128 (a dot's staff place), 2.151 (a dot boxed as a head), 2.180 (place over wedge shape), 2.598 (never another mark's ink), 2.663 C (speck), 2.713 (no dot on a note that fills the bar), 2.719 (staccato by ink). 2.721 `rest_dot` ("a rest carries no dot") stopped landing run 20: its two `TestADottedRestIsDotted` tests failed with it on, and it rested on our own convention, which his dotted-rest ruling of the same day contradicts; it is built OFF.

**Not checked.** `loss_ledger` was not run (no mini-records beside these saved files); first causes are traced by hand from the records. p8 is a 12-26 file, so later landings are not in it. The 31 unwritten dotted notes and the 16 extra dotted notes were paired by pitch only (11 are the same note written on another beat), not traced. No case-book run.
