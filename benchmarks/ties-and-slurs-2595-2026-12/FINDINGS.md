# Ties and slurs: what it takes to make them land (ROADMAP 2.595)

Opened 2026-12-17 on Sean's words (DECISIONS 2026-12-17, "TIES AND SLURS GET AN OPUS LANE"). STAGED path. Scripts,
tables and diagnostic crops are on `origin/lane-2.595` under this directory (`measure/README.txt` first).

## Round 1 (2026-12-17, `origin/lane-2.595` 494e2dcca): a study, nothing built; saved page records re-adjudicated on main, no gather
CAUSE (the lane's): ties and slurs fail where TWO ARCS SHARE ONE PLACE and the reading is built for one arc per
place -- the tracer follows one curve per place, the binder binds one end per note, EXPORT writes one arc per
note. Three page cases break that: (1) a tied two-note wind chord, each note with its own tie, the lower tie lying
inside the staff across the staff lines (cut there or never traced); (2) a tie nested inside a slur from the same
note (Brahms): only one survives; (3) a long slur cut into pieces, which the old box path writes as separate
slurs, unmarked. Under that, a third of the losses are the NOTE's own (a head a step off or not written).
LESSON: sorting by the binder's refusal words never formed groups; tagging each loss by what his truth prints at
that note (a chord? a tie and a slur together?) formed them at once.
A. THE COUNT (who says it's right: Sean's bar truth; `measure/count.py` on `bar_truth score`; the red bars 17 / 9
   and blue 182 / 114 of the 2.594 landing reproduce; the manager read the three `data/count_*` tables):
                              Litolff p2   Litolff p3   Brahms p1
     ties right (plain+blue)    48 of 71     47 of 71    101 of 120
       the tie's own note lost     10           13           11
       tie missing on a right note 12            9            6
       tie written as a slur        1            2            2
     slurs right                 5 of 7      33 of 47     50 of 71
       slur not written             0           13           14 (11 with his tie nested under it)
       slur with a wrong note       2            1            7
       slur where he has none       1            5            6
     HIDDEN (nothing marks it)      8           12           10
B. THE GROUPS (`data/class_*.txt`; crops `data/L1_chords.png`, `B1_stacked.png` looked at by the lane AND by the
   manager -- both likenesses are plain on the page):
   G1 tied two-note wind chords (Litolff p2 bars 44-48, p3 bars 49-54): 46 items -- 19 are the note itself; about
      21 the lower tie (end left open 8, off the system's edge 4, bound to the other chord note 4, kind refused 5);
      about 10 hidden. Flutes 46, Oboes 44, Clarinets 49.
   G2 a tie nested inside a slur from one note (Brahms): 15, mostly marked. Flute 11, Bassoon 11, Viola 16.
   G3 the note is lost before the arc: Litolff 23 (19 inside G1), Brahms 11 -- the head readers' work.
   G4 a slur between notes a step apart whose kind is refused: 10, all marked (Litolff p3 Violin II 63/73/77).
   G5 an arc off a system's edge, not joined: 8 (Horns 64; Brahms Flute 14, Clarinet 14, Horn 22).
   G6 written wrong and hidden: about 10 (Litolff Violin I 38, 42: each slur stops one note late; Brahms Oboe 8:
      one slur written as two by the old box path).
C. SEAN'S TWO IDEAS, MEASURED.
   IDEA 2, anchor at the stem (`measure/stems.py`; reach 1.0 staff space; measured to the stem's BOX as a stand-in
   for its ink -- to redo on ink before building): of 20 open ends the stem names the right bar and beat at 7
   (Litolff 5, Brahms 2). Over all ends, 8 Brahms ends have the stem WRONG where the head was right: the stem may
   fill an unbound end, never replace a bound head. A stem shared by a chord names the beat, not the pitch; the
   arc's side picks the right chord note 169 to 10 (Litolff), 51 to 7 (Brahms). Stems with no head boxed that an
   arc ends at: 1 Litolff end (Bassoons 67), 4 Brahms ends. "Right" here is bar and beat, not pitch.
   IDEA 1, show the arc and decide the kind later (`measure/idea1.py`): 26 Litolff and 8 Brahms unwritten arcs
   have BOTH ends on written notes (the stem would add 9 and 6). Deciding later by the two written pitches on
   those 26: 12 right, 14 wrong -- with plain pitches 10 right / 4 wrong, with a BLUE head's pitch 2 right / 10
   wrong (main's blue heads, not 2.593's). "Same line or space" from the heads' own ink, with no pitch: ties sit
   0.26-0.36 space apart, slurs 0.22-0.42 -- overlapping; it cannot decide (confirms 2.586/2.591).
   Encoding proposed: a red dashed slur plus the existing red words `arc: tie or slur unread`
   (`<slur line-type="dashed" color="#D00000">`; LilyPond `\slurDashed` in red).
E. WAYS FORWARD, the lane's order:
   1. Trace an arc THROUGH staff lines, stems and barlines (GATHER `page_arcs`; a crossing belongs to both marks):
      about 21 G1 items and pieces of G6. Before: 2.586 and 2.484 found the cause; 2.594's join was reverted. The
      falsifying probe -- how many open ends stop within 0.3 space of a staff line with ink going on past it --
      was NOT run.
   2. Read and write the nested pair: two curves from one note, the nearer the tie (existing page fact); EXPORT
      allows a tie and a slur on one note. 15 G2 items.
   3. Idea 1 as the red dashed arc, never deciding the kind from a blue head: shows about 34 arcs that are red
      words today.
   4. Idea 2 for UNBOUND ends only (about 7), the chord note chosen by the arc's side.
   5. Retire the old box path for arcs (EXPORT is fed twice); 2.305 r3 lost 11 right Brahms arcs doing it --
      measure first.
   6. The join across a system's edge (G5, 8 items; 2.422 and 2.493 stopped on it).
   NOT: the kind by place, by levelness or from a blue head; joining pieces by their turn; "the end points at its
   note" -- each already refuted.
NOT VERIFIED: Mozart (no third-publisher look); G3 on crops; the double-path figures are box counts; idea 1 was
measured on main's blue heads -- 2.593's own read of its switch (`OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`, round 7: 11
right, 4 wrong on ITS guessed heads) is a different population and stands on its own read.

## Round 2 (2026-12-17, `origin/lane-2.595` 745743195): WAY 1 IS REFUTED BY ITS OWN PROBE; way 2 built OFF and moves one arc; the subject is the BINDER at a note
CAUSE (the lane's): two arcs on one note are lost UPSTREAM of EXPORT. The binder ties the farther arc's end to the
tie's own note; then `export._arc_reading`, keyed by the note pair, merges the two written runs into one tie with
no mark. Sean's "two arcs cannot share a space" is real, but in the code it is a silent MERGE, not a refusal.
LESSON (the lane's): a dict keyed by notes hides binder errors -- the note pair a run is bound to is a claim to
check against the run's ink, not an identity. LESSON (the manager's): round 1's leading cause ("the lower tie is
cut at the staff lines") was a reading of crops, told to Sean as the biggest group's answer before its probe ran;
the probe should have been run in round 1 and the cause held back until it had.
WAY 1 PROBE (`measure/r2_cross_probe.py` on the pipeline's own binary; crops `data/r2_cross_*.png` and
`r2_untraced_lower_ties.png` looked at by the manager): of 21 G1 open ends and 4 G6 ends, ZERO continue past a
staff line, stem or barline. 8 run into a head or other wide mark, 4 into a mark with nothing after, 6 stop on
blank paper, 3 have curve ink going on with no crossing (the tracker stopped). Most ends ARE at their note: the
curve arrives and the binder leaves it open. `OMR_ARC_TRACE_THROUGH_CROSSINGS` was not built. (A few lower chord
ties inside the staff are never traced at all -- 2 items -- a separate, small tracer matter.)
THE MAP OF "ONE ARC WHERE THE PAGE MAY PRINT TWO" (STAGED): `export._arc_reading` (`ties["pairs"]` keyed by start
and stop: two runs on one pair become one tie, silently -- G2 Bassoon 11, part of G1); `ownership.
_chord_note_own_ties` (re-asks only refused ends and slurs: a written tie on its twin's notes is never re-asked);
`page_arc_bind.plan_of` (a box with any settled run is "replaced", so an abstained run on the same box gets
neither path: Viola 16); `arc_claim` end binding (`continues_in_another_curve` refuses an end another curve
starts near: G1 chord ties); `export._page_bound_slur_spans` (one slur per note pair); `export.
_drop_unison_same_pitch_slurs`; `_join_one_pair` (`taken`) and the 2.343 marker (one join or mark per note and
side). Also a loss, not a one-arc rule: Flute 11's tie refused at EXPORT as `tie_ends_in_two_voices`.
WAY 2 (`OMR_ARC_TWO_AT_ONE_NOTE`, ADJUDICATE, built OFF): (a) a cap and a cup on one note pair are re-asked with
their chord twin (2.474's rule); the Litolff Clarinets bar 46 case has ONE head read at each end -- a unison of
two voices, a tie each -- so the rule rightly stays silent; a tie per voice at EXPORT is open. (b) two ties
stacked on one pair with their ink apart all along: the nearer stays the tie; the farther is a slur only where
both its ends lie within 1.0 staff space of the tie's ends (OURS, from one case, NOT CONFIRMED), else it is marked
`arc: tie or slur unread`. Brahms Bassoon 11: his slur runs one note past the tie, the ink ends 2.2 spaces past:
marked. NEVER control: Brahms p0, one printed curve traced twice, stays one arc. EXPORT already writes `<tied>`
and `<slur>` on one note.
MEASURE (saved records re-adjudicated, OFF against ON): Litolff pp 2-3 files byte-identical; Brahms p1 one arc
that was merged silently is now marked (Bassoon 11); bar truth and the count table unchanged; judged right ->
wrong 0, wrong -> right 1. Check 246; 9 new tests and 1204 arc/tie/slur tests pass (the lane's run).
NOT ANSWERED: why 2.338 (`OMR_ARC_END_BY_INK`, an arc belongs to the note its ink reaches) is OFF and what it
does to these open ends -- asked in the brief, owed in round 3.

## Round 3 (2026-12-17, `origin/lane-2.595` 86e98a3a2): the open ends sorted by what the INK shows; three switches built OFF; small gains; the dashed unread arc engraved for Sean
CAUSE (the lane's): at 24 open ends (Litolff 15, Brahms 9) the binder measures from the run's CORE end while the
traced ink runs on another 0.5 to 2.9 staff spaces into the head; 12 of the 24 are refused only because another
curve or unread ink is nearer than that trimmed point.
LESSON: a reader that trims its own evidence before passing it on hides the fact the next reader needs.
2.338 (`OMR_ARC_END_BY_INK`): it did not land because it bound 46 runs of which only 20 reached the file, with two
unexplained losses and a tie turned slur; its stem half is ON since 2.594. Measured ON here (alone and with way
2): nothing gained, Litolff p3 loses one right slur (marked). It stays OFF and the work does not start from it.
THE OPEN ENDS BY INK (`measure/r3_ends.py`: each end grown into the ink it touches; 112 today, Litolff 59 /
Brahms 53):
     blank paper            24 / 15   (of which the arc runs off the system's edge: 12 / 5)
     head ink               12 /  8   (his truth: right 9, note not in the file 3 / right 1, wrong 3, not in file 4)
     head-like blob, no box  9 / 10
     stem                    4 /  7
     barline                 1 /  7
     another curve           7 /  6
     curve ink goes on       2 /  0
   chains (another run's end within one space): 5 / 7. Of nine Litolff "blank" ends on a crop sheet (the lane's
   look): 3 trimmed ends, 3 truly on blank paper, 3 slur ends floating above their notes.
   NOT DONE: the ledger-line chord count; the stem-ink measure against his truth.
`OMR_ARC_END_WHERE_ITS_INK_ENDS` (OFF, `page_arc_bind.closest_binder`): an end refused for another curve, unread
ink, two columns or far-beyond-head binds to the note its own extended ink ends inside, where that is exactly one
usable head; never on blank paper, another curve, two heads, the system's edge, or both ends on one head. Bound 6:
Horns 44 tie right; Brahms Clarinet 10 tie written (an extra slur gone); Oboes 46 tie written (not checked against
truth); Oboes 49 a slur where he has a tie (chord member, marked bar); VIOLA 77 A SLUR WITH A WRONG START, HIDDEN.
Per page: Litolff p2 ties +1 right; p3 slurs +1 extra (marked) and +1 wrong notes (HIDDEN); Brahms -1 extra slur;
judged right -> wrong 0. NOT READY (the hidden Viola slur).
`OMR_ARC_UNREAD_KIND_DRAWN` (OFF; Sean's idea 1): a kind-unread arc bound at both ends is written dashed in the
unread red (`UNREAD_BAR_MARK_COLOR`) in MusicXML and LilyPond, with the red words kept. Drawn: Litolff 10 of 14,
Brahms 4 of 4; of the 10 in judged bars his truth has 7 slurs and 3 ties. `bar_truth` scores them as marked (its
own commit 86e98a3a2; base files re-score byte-identical). Pictures `out/print/2595-r3/` (the engraved bars 44-50
woodwinds beside the print; looked at by the manager: the dashed arc is plain to see in the Clarinets; the red
words stack three deep in these bars).
`OMR_ARC_TWO_RUNS_ONE_PAIR_MARKED` (OFF): two tie runs merged on one note pair get the red words: 4 / 2 marked.
`OMR_ARC_TWO_AT_ONE_NOTE` (round 2): Brahms judged wrong -> right 1.
THE MAP'S FIRE COUNTS (Litolff / Brahms): merged tie pairs 3 / 2; a box replaced beside an unwritten run 4 / 5;
`continues_in_another_curve` 7 / 8; slur "same two notes as another reading" 6 / 2 and two-voice slur ends 1 / 4
(these two over every page of the saved record).
Check 246; 1391 arc/tie/slur/lilypond/bar_truth tests pass, 1 fails that also fails on main
(`test_staged_cli_pdf`, underfull bar); 16 new tests; all switches OFF = byte-identical files.
THE MANAGER'S READING (OURS): three rounds have moved about three arcs. The sizes say where the arcs are: 17 ends
run off the system's edge, 30 end at a note the detector never boxed (blob 19, stem 11), and a share of the blank
ones are slurs ending ABOVE their note. Round 4 takes those by size.

## Round 4 (2026-12-17, `origin/lane-2.595` f8d84b37f): each group measured against his truth BEFORE building; the edge was where the arcs were -- ties right 196 -> 202
CAUSE (the lane's): the binder rounds each moved about three arcs because most open ends are not binder faults.
At the edge, the piece the next system picks up is printed but NOT TRACED, so the existing join finds no partner
and writes nothing. At the other ends the ink is another curve or a stem of a note already in the file, not an
unread note. Wherever the two pitches across a break disagree, his truth has a TIE and one of the notes is misread.
LESSON: count each group against his truth before building -- two of four were refuted in minutes.
1. THE EDGE -- built, `OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE` (OFF). Why the old lanes stopped: 2.422 found 25 of 36
   missing pickups on pages not loaded; 2.493 found half the lost ties were a note missing or mispitched. The
   saved Litolff record holds pp 1-3, so the page turn 2 -> 3 is inside it. His judged crossing arcs: Litolff 13
   (11 ties at bar 48 -> 49, a tie and a slur at p3's system break); Brahms 9 (3 more run onto a page not in the
   record). Same pitch at the same staff place: 9 leaving pieces, ALL his ties (3 already written, 5 new and
   right, 1 left to the old join). Different pitch: 4 notes, every one his tie with a note misread -- 0 of 4
   right as slurs, so the rule never writes a plain slur. Second witness: none of the 5 new ties has a TRACED
   pickup; the lane's detector finds pickup ink at 3, its look at all 5.
   RULE: an arc that leaves its system's last note ends at the first note of the same voice and part on the next
   system (the chord member by height); same place and pitch = a tie (a flat or sharp printed again at the new
   system counts as the same pitch: OURS, one case); different pitches = drawn dashed as unread with the words.
   NEVER: a leaving note that is not its system's last; another instrument; no note in the next system's first
   bar or a rest before it; a chord member the heights do not name.
   GAINS: Litolff Horns 48 D5 and E5 across the page turn, Horns 64; Brahms Flute 14, Clarinet 14 -- ties right
   +5. COST: Litolff Horns 62 -> 64, an extra slur that was ALREADY wrong, loses its incidental red mark (the mark
   belonged to the tie now written) and is HIDDEN -- to fix before any landing.
2. THE NOTE NEVER BOXED -- REFUTED, no code. 11 of the 30 are edge ends; at the other 19 the end touches
   curve-shaped ink (0.6-0.9 space tall, 2.5-5 wide) -- another arc or its own continuation -- or a stem of a note
   already in the file. No head-shaped ink without a box stands at any of them. (Sean's stems idea: there is no
   population of stems-without-heads at arc ends on these three pages.)
3. THE SLUR ENDING ABOVE ITS NOTE -- measured, not built. The refusal is the 2.0-space reach cut-off, MEASURED
   FROM THE BOX CENTRE (a box answering). Inside it, bound ends: Litolff 299 right / 7 wrong, Brahms 312 / 19.
   Beyond it, refused: Litolff 12 right / 0 wrong, Brahms 5 / 2. A column rule (the end within 0.7 space across
   of the note, 2 to 5 spaces away) would bind 8 right / 0 wrong -- two numbers fitted to two plates, Mozart not
   checked: it may narrow, not decide.
4. Viola 77 is not the binder's: the arc is on his two notes; the start note is written E-flat (blue) where he
   has E natural. Oboes 49: the round-3 rule now never binds where the other end is unsure; the extra slur is gone.
NOTES THE ARCS SHOW MISSING OR MISREAD (for the head readers): Litolff p2 Oboes 48 F5 boxed but not written;
Clarinets 48 G4 read A4 (both systems), E4 read F4; Bassoons 48 B2+D3 read as one C3; Flutes 48 D6 read C6; Brahms
p1 Horn 8 C5 and C4 eighths missing (the tied pair an eighth late); Violin 9 B natural read B-flat; Bassoon 12
rhythm shifted.
ALL SWITCHES ON against all OFF (saved records re-adjudicated; the manager read the three `count_*.all4` tables):
ties right Litolff p2 48 -> 51, p3 47 -> 48, Brahms p1 101 -> 103 (196 -> 202); slurs right 5 / 33 / 50
unchanged; Brahms one extra slur gone; judged right -> wrong 0, wrong -> right 1. Newly drawn dashed: Litolff 11,
Brahms 6 (all were already marked by 2.594's words). Check 246; 1406 arc tests pass (the lane's run).
THE MANAGER'S CHECK: 22 lane tests pass; `test_flag_docs_match_predicates.py` FAILS on the branch -- the new
switches have no rows in `docs/flags-2026-09.md` (the round-1 brief forbade `docs/` edits; owed in round 5).
WHERE THE SLURS ARE (OURS): slurs right did not move in four rounds (88 of 125). By the round-1 count, 27 are not
written -- 11 of them Brahms slurs with his tie nested under them, 13 on Litolff p3 mostly "kind refused" between
notes a step apart -- and the refusal there (2.460) was set when a step-apart pair was a misread tie 7 times in
13: a head problem that 2.593 changes. Round 5 takes the nested slurs; the step-apart refusal is re-measured once
2.593's heads are on main.

## Round 5 (2026-12-17, `origin/lane-2.595` 382f286cf): the slurs -- a slur printed over a tie ends under the next chord's stem; slurs right 88 -> 96
CAUSE (the lane's): Brahms's slurs over a tie were not lost at the tie. The slur's end runs on PAST the tie and
stops under the stem end of the next beamed chord; the binder saw two columns of notes about equally near that
point and refused (`two_columns_at_end`). Behind that fault stood two more: the box-centre reach check
(`END_BEYOND_HEAD_SPACES`) refused the end just bound, and at Viola 17 the written slur claimed the tie's own
detector box and the tie was dropped.
LESSON: a slur and a tie printed together share ink; every step that says "this box is mine" has to ask whether
the box belongs to the other curve.
THE 11 BRAHMS p1 SLURS OVER A TIE, by the first step that loses them: two columns at the end, the ink ending
under the chord's stem 4 (Flute 11 x2, Bassoon 11 beat 0.5, Viola 17) -- BUILT; the far end's note not in the
file 3 (Flute 11 beat 2.5, Bassoon 11 beat 2.5 x2); refused because the two heads are not shown a step apart 2
(Violin 18, Viola 16 -- both bound to the right notes); the ends in two voices 1 (Flute 12); no slur traced at
all, only the tie 1 (Violin 12, HIDDEN). "The far end bound to the tie's note although its ink runs on": 0.
LITOLFF p3, 13 SLURS NOT WRITTEN: the step-apart refusal 7 (6 pairs: Bassoons 67, Violin II 73, Violin II 77,
Viola 63, Flutes 74 with both heads read plain; Violin II 63 with a blue head -- EVERY ONE a slur in his truth);
two columns at the end 2 (Violin I 75, 81 -- now right); the system's edge 1 (Violin I 63 -- now right); far
beyond its head 1 (Flutes 71); unread ink at the end 1 (Viola 77); no run traced 1 (Violin I 66, HIDDEN).
BUILT (all OFF; no new switch):
  `OMR_ARC_END_WHERE_ITS_INK_ENDS` + `ink_ends_in_one_column`: where the end's ink stands in exactly one note's
     column, on the notes' side, within a stem's length of that note, the slur ends there. The end point: INK; the
     column: the head's ink centre where the head reader found one, else the BOX centre (say so). NEVER into two
     columns (a chord with a second at the end: Brahms Bassoon 11 beat 2.5, refused), never a head on the arc's
     far side, never beyond a stem's length. "A stem's length" is the shared 4.5-space constant, NOT this page's
     own stems (these beamed chords have no stem box): a number with one side measured -- owed.
     `_slur_over_this_tie_only`: such a slur starting at the tie's first note keeps the record's tie under it.
  `OMR_ARC_UNREAD_KIND_DRAWN` + `_mark_slur_over_its_own_tie` (the Horns 62 fix): a slur over one held pitch that
     ends where a later tie ends (one traced curve over his ties 62~63~64) is drawn dashed, unread, with its words.
THE REACH BY INK (the end to the nearest pixel of the head's ink, staff spaces; judged ends, three pages):
     bound right    n=611  median 0.26  90% 1.12  max 12.7
     bound wrong    n=26   median 0.15  90% 0.74  max 2.83
     refused right  n=17   median 1.88  90% 3.74  max 5.94
     refused wrong  n=2    1.55 and 6.67
   NO EMPTY BAND (the refused-wrong 1.55 sits among refused-right 1.49, 1.53, 1.54). No rule built; the cut-off
   stays and still reads a box centre. Distance alone does not separate them on any measure tried.
ALL SWITCHES ON against all OFF (saved records re-adjudicated; the manager read the six count tables and the
judged totals): ties right 48 / 47 / 101 -> 51 / 48 / 103 (196 -> 202); slurs right 5 / 33 / 50 -> 5 / 36 / 55
(88 -> 96); no tie goes wrong; judged Litolff 93 right / 5 wrong unchanged, Brahms 76 / 8 -> 77 / 7. Hidden
first losses 120 -> 118; two NEW hidden, neither a wrong arc of this lane: Litolff p3 Viola 77, the slur now
written on his two notes scores "wrong notes" because its start note is read E-flat (blue) for his E natural; and
an extra staccato in Violin I 75, wrong before, lost the red mark it was borrowing from the unread slur beside it.
Check 246.
THE MANAGER'S CHECK: switches OFF at their five predicates; 75 tests pass on the branch (the four 2.595 files and
the three bookkeeping files: flags page, data-flow, ink-rules).
WHAT IS LEFT OF THE SLURS (OURS): 9 wait on the heads -- the step-apart refusal (2.305 r2: two heads a step
apart by number whose LOCAL positions are less than 0.435 space apart are "not shown to be two") was built on box
and extent positions; 2.593 reads the place from the head's ink, so it is re-measured on those places after 2.593
lands, never loosened before. 3 have a note not in the file; 2 are never traced (GATHER); 1 two voices.
NOT CHECKED FOR ANY SWITCH: a third publisher; a gather; the engraved PDF.

## Round 6 (2026-12-17, `origin/lane-2.595` 6a038c412): the third publisher, the one number, the engraved bars -- no rule changed
CAUSE (the lane's): the third publisher showed two things two plates hid. (1) NONE of the binder rules fired on
Mozart 40 (Baerenreiter) pp 0-1: the case they were built for -- a slur ending under the stem end of the next
beamed chord -- does not occur in 15 slur ends looked at; that is Breitkopf's way of slurring over a tie, and
Baerenreiter's slurs end beside their heads. The rules are shown to STAY QUIET there, not shown to generalize.
(2) Baerenreiter prints editorial slurs DASHED: a dashed arc is a real printed sign, so "dashed" alone cannot mean
"unread" -- only the red and the words carry that.
LESSON: measure on a publisher whose conventions differ before calling a rule general.
1. MOZART pp 0-1 (cut from the whole-movement record with lane_report's own slicing, 523 MB -> 21 MB; 30 s an
   arm): all OFF against all ON, ONE arc changes -- `OMR_ARC_UNREAD_KIND_DRAWN`, G5 -> F5 on p1 staff 5, written
   nothing before, now a red dashed arc with its words (refused as a step apart; the lane's look: a short printed
   slur over a beamed pair, the mark is right). The other switches change nothing; the binder asked for help at
   six ends and the where-ink rule bound none.
2. THE NUMBER ("within a stem's length" = 4.5 spaces): the gap along the stem from the slur end's ink to the
   head's ink, the end in that head's ink column, on his slurs (Litolff p3, Brahms p1):
        his note                       n=307  median 0.43  90% 1.98  max 5.94  (2 beyond 4.5)
        nearest other note, same column n=115  median 0.39  90% 2.56  max 4.66  (1 beyond 4.5)
   NO EMPTY BAND: distance along the stem does not tell his note from another; the one-column test and the
   nearest-member choice do that work. The page's own measures (the staff's median stem + 0.5; the staff height)
   do no better. 4.5 is kept as a bound that only refuses the far tail, with both sides written into its docstring
   and flags row. The Litolff p2 measure came back empty (not explained). THE COLUMN: the head's position was its
   INK centre in all 11 bindings; the column's WIDTH is still the box's -- the record keeps a head's ink centre and
   pixel count, not its ink edges (needs a gather; on the gather list).
3. ENGRAVED (real LilyPond path, all ON; `out/print/2595-r6/`; looked at by the manager): Brahms p1 bars 10-13 --
   Flute 11 and Bassoon 11, the slur sits over the tie as in the print, nothing doubled; the Bassoon tie 11 -> 12
   is drawn red and dashed. Litolff Horns 46-51 -- both ties of the D5/E5 chord cross the page turn 48 -> 49.
4. THE THREE LEFT: Brahms Violin 12 WAS traced (run 098181; the round-5 search missed it) and is refused -- its
   left end read as part of another curve (it meets the tie) and its right end at the system's edge. Litolff p3
   Violin I 66: the tracer never starts (a short slur inside the staff, its ink merged with the top line and the
   first head). Brahms Flute 12: traced and bound (A-flat5 -> C5), refused at EXPORT because the bar's voice split
   put its two notes in two voices.
6. "SLUR WRONG NOTES" with all ON, 10: 2 on his events with only a pitch misread (Litolff p3 Bassoons 77, Viola
   77); 8 truly on other notes (Litolff p2 Violin I 38, 42; Brahms Oboe 8, Bassoon 12 x2, Bassoon 18, Horn 8,
   Violin 8) -- bar and beat checked, not voice.
The all-ON re-run reproduces round 5 exactly (8 slurs, 6 ties, judged unchanged). Check 246; 32 tests pass (the
lane's). 2.593 had not landed, so the step-apart re-measure was not done.
THE MANAGER'S READING (OURS): gains on two plates, quiet on a third; nothing here is a general rule yet. What
main writes WRONG AND PLAIN today is the bigger matter: on his three pages about 19 arcs (slur on other notes 6
hidden, extra slur 8 hidden, a tie written as a slur 3 hidden, and the two pitch-only). Round 7 takes those.

## Round 7 (2026-12-17, `origin/lane-2.595` 236da8c2f): the arcs written wrong with no mark, each group against his truth -- 17 -> 15; most start upstream
CAUSE (the lane's): few of the hidden wrong arcs come from the arc rules. A wrong arc written plain is usually a
downstream copy of something already wrong upstream -- a missed head, a missed natural, a beam or a hairpin leg,
a curve boxed three times.
LESSON: a sign read from the file cannot catch these; they are fixed where they start, or not at all.
THE 17 (all 2.595 switches ON; the same with all OFF but for Viola 77, new ON, and Horns 62, OFF only). Crop
sheets per group in `out/print/2595-r7/` (sheets c and e looked at by the manager):
 (a) THE NOTES ARE WRONG AND THE ARC FOLLOWED THEM, 5: Litolff p3 Horns 49-50-51 (3: the tie written as a slur
     and two extra slurs) -- his truth is D5+E5 tied through; in bar 50 the D5 head standing beside the E5 was
     NEVER READ AND THE BAR CARRIES NO MARK, so both curves bind the one E5. Bassoons 77 and Viola 77: the arc is
     on the printed notes, the natural was missed (E-flat for E natural; the Viola note blue, the Bassoons plain).
 (b) AN END BOUND TO ANOTHER NOTE, 3: Litolff p2 Violin I 38 and 42 -- the ink ends at the second head's right
     edge; the third note's stem-tip BOX is also given to the second note, the rule "a head and its own stem tip
     are one note" then cancels the two-notes-equally-near refusal and the binder takes the third note. Brahms
     Violin 16 tie -- its traced end runs about 1.2 spaces past its C4 into the slur beside it; refused with all
     OFF, with all ON the column rule binds it to the slur's E-flat4 and it merges into his slur (written right);
     his tie is lost either way with no mark (why the OFF arm's refusal carries no mark: not explained -- owed).
 (c) ANOTHER MARK, OR ONE CURVE READ THREE TIMES, 5: Brahms Flute 18 is a beam; Viola 8 is the crescendo
     hairpin's leg; Oboe 8 is one printed slur beat 0 -> 4 boxed three times by the detector, each box bound on
     its own, while the tracer's two runs over it were left open and so replaced no box.
 (d) ONE TIE ACROSS THE PAGE BREAK WRITTEN AS A SLUR, 2: Litolff p2 Flutes 48 -- both notes F6 in the file, the
     place reader puts them a step apart (-9 and -8); 2.593's area, left alone.
 (e) THE PRINT AND HIS ANSWER DIFFER, 2: Brahms Bassoon 18 -> 21 (the long curve runs over the barlines to bar
     21's first note -- plain on the crop; his bar-20 answer stops it at beat 2.5, his bar-21 answer has a slur
     coming in); Brahms Violin 18 (a small printed curve between two neighbouring notes, boxed as a tie; his bar
     has no arc). For his bar-truth session, not scored against us meanwhile.
THE TESTS, wrong against right: a blue end / a bar that does not add up / an unread mark in the bar -- 3 of 16
wrong carry one, and 74 of 299 RIGHT: no. The stem-tip exemption where the bound head is not the shared note --
2 wrong, 4 right: no. A run no detector box witnesses whose ends both reach only a stem after standing far
beyond the note -- 2 wrong, 0 right: BUILT, `OMR_ARC_STEM_TO_STEM_MARKED` (OFF), drawn dashed unread with the
words; never a run a box witnesses, never one with an end at its head (curvature tried: does not separate).
Box-path slurs whose ink only open runs traced -- about 5 wrong, 8 right: no.
Brahms Violin 12 (run 098181): inside neither rule -- the arc's BOX is owned by staff 8 ("no better staff"), its
ink is a curve over staff 9's notes; staff 8's bar is empty, so the right end is "edge" and the left finds
another curve nearer. The cause is the box-based staff owner. No fix.
THE MEASURE (all OFF / all ON / ON + the new switch; the manager read the three final count tables): hidden
wrong arcs Litolff p2 4 / 4 / 4, p3 5 / 5 / 5, Brahms p1 8 / 8 / 6 (17 / 17 / 15); ties right 196 / 202 / 202;
slurs right 88 / 96 / 96; judged right -> wrong 0; check 246; 61 tests pass (the lane's). Not run on Mozart.
THE MANAGER'S READING (OURS), and where the lane stands: seven rounds. BUILT OFF AND MEASURED: +6 ties, +8 slurs,
2 hidden wrong arcs marked, 17 unread arcs drawn dashed, on his three pages; quiet on a third publisher. WAITING
ON 2.593's ink places: the 9 step-apart slurs, Flutes 48. FOR THE HEAD READERS (hidden, upstream): Litolff p3
Horns 50 D5 beside E5 never read with NO mark; missed naturals at Bassoons / Viola 77; round 4's seven notes.
FOR A GATHER LANE: the arc's staff owner by ink (Violin 12); a stem tip joined by ink, not given to two notes
(Violin I 38 / 42); one curve boxed three times beside open traced runs (the old box path still writing beside
the page-traced runs -- flow_map's open gap); a slur inside the staff never traced (Violin I 66); head ink
edges in the record. The lane HOLDS here until 2.593 lands; then one round: merge, the three pages gathered once,
the step-apart re-measure, its landing test.

## Round 8 (2026-12-19, Opus, `origin/lane-2.595-r8` 05a51e997 = lane-2.595 236da8c2f merged onto lane-2.593 6c45f4d95): on note place's files, five switches write nothing wrong; "the slur ends where its ink ends" does, and is left out
- CAUSE (the lane's): of the six switches only `OMR_ARC_END_WHERE_ITS_INK_ENDS` writes wrong arcs. In Litolff's paired sixteenths the
  traced curve stops BETWEEN two notes (p4 Cello 88) or runs on onto a staccato dot and the next head (p4 Violin 104); there the old
  "two notes at the end" refusal was right -- it left the arc unread and marked -- and the rule overrides it onto the wrong note.
- PROCESS LESSON: before a rule overrides a refusal, count the cases where that refusal was protecting a right answer, and count
  them off the pages the rule was built on (three pages could not show this).
- MERGE: one conflict, `lilypond._lily_event_marked`, both sides kept (2.593's blue tweak, words and clef; 2.595's dashed red arc).
  Tests 235 pass; `staged.check` TOTAL 246, every line ok. The control replay reproduces note place's files but for `cresc.` spellings.
- THE NINE STEP-APART SLURS (round 7's largest group) with note place's ink places: 5 now bind right, 0 wrong (Litolff p3 Violin II
  73 and 77, Viola 63; Brahms p1 Violin 18, Viola 16); 4 stay unread and marked (Bassoons 67: its two ink places are 0.27 space
  apart, under the 0.435 cut-off).
- ALL SIX ON, newly wrong (lane's scorer): p4 Cello 88, Violin 104 (plain), Violin 101 twice (marked bar), Violin 90 (plain -- but
  the PRINT shows one slur from bar 90 to bar 93 as ON writes it, manager's look at the crop too; his truth ends it at 91: for the
  truth session); p9 Bassoon 251 extra slur (plain); p3 Viola 77 (plain; its start note is read E-flat for his E natural); Brahms
  p1 Viola 18 extra slur (plain). Against 4 right.
- THE LANDING SET, FIVE SWITCHES (edge to the next system's first note; two arcs at one note; the unread arc drawn, "Curve and
  words"; two runs on one pair marked; stem to stem marked) -- MANAGER'S OWN SCORE of the lane's files against the control arm:
  on the frozen sample replay Litolff pp 2, 4, 6, 8, 10 nothing right -> wrong and nothing unwritten -> wrong, p9 one slur written
  -> unread in a marked bar (Oboe 262); on the three-page read (Litolff 1-3, Brahms 0-1, gathered fresh) Litolff p2 ties wrong ->
  right 3, p3 tie 1 and slur 1, Brahms p1 ties 2 and slurs 2, nothing newly wrong. Judged right -> wrong 0 (lane's). Red bars
  82 -> 82, 69 -> 69. Drawn unread arcs (dashed red): 18 on the Litolff sample, 8 and 6 on the three pages.
- TWO THINGS THE LANDING MUST CARRY: (1) main's scorer does not know the dashed unread arc and counts it as an "extra slur in a
  marked bar" (8 on the Litolff sample); the lane's `bar_truth.py` change does -- that file is the truth session's. (2) Brahms's
  sample was replayed with six switches, not with exactly these five (p4: nothing moved with six).
- NOT EXPLAINED: Litolff p2 gains 3 ties in the three-page read and none in the sample replay -- two different gathers of that page.
- INK OR BOX: where an arc's end is -- ink. WHICH NOTE that end takes -- a 2.0 / 4.0 / 4.5-space reach from a BOX centre, the
  column width the box's: not finished by Sean's 12-16 rule. Tie or slur and the step-apart check -- the ink place where 2.593 read
  one, else the box.
- ROUND 9 (open): which note an arc's end takes, from the heads' own ink -- as a dry run on every arc the ink-end rule moved, both
  ways, before anything is built. The five switches wait for note place's landing.

## Round 9 (2026-12-19, Opus, `origin/lane-2.595-r9` = 05a51e997, nothing built): which note an arc's end takes, read from the ink -- no rule passes; four of the five wrong ends are the TRACED END itself
- CAUSE (the lane's): the ink-end rule's wrong ends are wrong before any note is chosen. The tracer carries the curve on along a
  staff line onto a staccato dot (p4 Violin 106) or the next head (Violin 104); a cup's end takes a note four spaces away in the
  other voice (p9 Bassoon 251); in two the curve really stops in the gap between two notes (Cello 88, Violin II 101).
- PROCESS LESSON: look at where a curve's ink really stops before deciding which note it takes.
- POPULATION on his truth pages: 35 ends where the ink-end rule and today's box reach differ or one refuses; his answer reaches 21:
  16 right, 5 wrong. Corrections to round 8: Brahms p1 Viola 18 is NOT this rule's error (its slur is right; the other was written
  wrong before and now counts as an extra); Violin 101's moved end is right, its start is what is wrong. Control: 917 ends of arcs
  he says right.
- WHAT THE EYE USED (the lane's look): the curve comes down onto a head and stops over or under it; on the stem side it stops at the
  beam's end over the second stem; it stops between two heads still falling toward the second; it stops at a head's shoulder with a
  dot or the next note beyond; it stops over the natural printed before its note (Violin 90).
- DRY RUN, raster only (head ink by `head_place_ink.column_profile` / `set_aside`): "over or under a head's ink" 13 right, 3 wrong
  + 1 invented, and refuses 222 control ends (a tie's ends stand BESIDE its heads) -- fails. Nearest head ink, a quarter space clear:
  10 right, 2 wrong -- fails. Half a space clear: 5 right, 0 wrong, but it would also bind 12 ends he has not answered and its
  margin is tuned on these cases -- does not pass the gate. NOT BUILT.
- ADJUDICATE cannot read the page raster (`head_place` runs only at GATHER): a head's ink edges would have to be filed at GATHER.
- The Brahms sample with exactly the five switches: p4 unchanged, nothing right -> wrong (closes round 8's open point). Litolff p2's
  three bar-48 ties join to page 3's first notes, which only the three-page read holds (`partner_page_not_in_record` in the sample).
- CLOSED HERE (manager, by the 12-17 gate): `OMR_ARC_END_WHERE_ITS_INK_ENDS` stays OFF and out of the landing set; no further round
  on it. TO THE LEDGER (2.601): the arc tracer runs on along a staff line past the curve's end (GATHER); a head's ink edges are not
  filed. ONE QUESTION FOR SEAN: when a slur stops between two notes, or just past one, which note does it end on and what tells him.
  The five switches still wait for note place's landing.

## Sean's answer on the Cello 88-89 slur end (2026-12-19; `answers/answers-2595-r9-cello-88-slur-end.json`; DECISIONS, page-facts)
- The slur reaches the SECOND quarter of bar 89, and he gave the way to see it: *"create an imaginary extension of the slur,
  continuing the angle that it's at, and it will run into the correct note."* OURS: a witness from the slur's own ink -- the
  direction its curve ends in -- for the 5 wrong of round 9's 21 answered ends and the ends left unbound; "one way to help", so a
  probe counts it both ways on both publishers before anything is built.

## Round 10: merged onto the landed tree, two faults fixed, the landing read (2026-12-19/20; Opus; `origin/lane-2.595-r10` 71d8ec434 on main 7983839f4; the lane's numbers except where MANAGER; the read in scratchpad `r2595r10`)
- CAUSE of the round's two fixes, both a switch-ON path turning a reading into another answer: (1) the edge rule tied a leaving
  piece to a note where the join had already refused two pickups at that note as ambiguous -- found only by the fast tier run WITH
  the switches on; the refusal now stands. (2) a dashed unread arc (`OMR_ARC_UNREAD_KIND_DRAWN`) fed `_decide_wind_voice_bars`
  and folded two voices into one chord at Litolff p11 Oboe 220, p9 Bassoon 150, p10 Horn 194 (pitches the same, voices not) --
  found by the landing read; an arc drawn only because its kind is unread now changes no note. LESSON: a new mark is checked
  against every reader that CONSUMES that kind of mark, not only its writer; and "notes identical" compares voice and chord
  grouping too -- the scorer sees neither.
- MERGE: one conflict (the generated data-flow page). No lane function reads a head's place directly; the edge rule takes places
  from main's `across_positions`. Fast tier 14,118 passed with the five switches ON and with nothing set; `staged.check` 246, ok.
  Old saved slices read byte-identical ON and OFF, but they hold no page-arc facts, so that check cannot fail here (said plainly).
- THE LANDING READ: five switches ON, the frozen sample from GATHER, against the shared reading of main 7983839f4 (3 h; accepted;
  both check pages IDENTICAL; no stalls). Judged right -> wrong 0; red bars 82 -> 82, 69 -> 69. It predates fix (2); the same ON
  gather re-read on the final tree moves no note.
- MANAGER'S OWN CHECKS: every note of the final Litolff file and of the Brahms ON file equals the saved reading of main in pitch,
  value, voice, chord, dots, accidental and colour (7,057 and 7,583 notes); the replay's OFF arm equals the baseline too. Arcs,
  final tree: Litolff tie ends 700 -> 706, solid slur ends 202 -> 196, dashed (unread, drawn) 0 -> 30; Brahms ties 1,070 -> 1,074,
  slurs 628 -> 638 with 10 dashed. Blue unchanged (1,200; 571); red words +46 and +30 (the dashed arcs' labels).
  AGAINST HIS TRUTH (the lane's scorer, traced files): on the six Litolff sample truth pages and Brahms p4 NOTHING of his moves
  except one slur right -> unread on p9 (Oboe 262: `OMR_ARC_STEM_TO_STEM_MARKED` draws it dashed because its ends touch only
  stems); on the two companion pages, read beside their neighbours: Litolff p3 tie 1 and slur 1 wrong -> right, Brahms p1 ties 2
  and slurs 2 wrong -> right. Nothing right -> wrong, nothing unwritten -> wrong anywhere.
- WHAT THIS LANDING IS, said plainly (OURS): on single pages it marks -- the arcs we cannot tell are DRAWN, dashed red, where they
  were only a word -- and its gains come where a page is read with its neighbour (the edge rule). The sample's pages are not
  neighbours, so the sample shows the marking and not the gain. MEETS THE GENERAL CRITERIA; to land, five switches ON.
- OWED, to the ledger: a control for fix (2) from the real p11 Oboe 220 rows (its proof today is a replay, not a test); Oboe 262.

## LANDED 2026-12-20 (main 57432a5ac; five switches ON by default, `OMR_ARC_END_WHERE_ITS_INK_ENDS` stays OFF)
Landing agent (Sonnet): merge without conflict; the five `*_enabled()` in `page_arc_bind.py` read unset as ON; four of the lane's
tests re-pinned (ON when unset, OFF at `0`); fast tier 14,116 passed, 1 failed (the flags page's wording of the new rows; fixed,
100 flag/doc/flow tests re-run); `staged.check` 246, ok. MANAGER on the landed tree: each of the five reads ON with nothing set,
the ink-end switch OFF; `71d8ec434` is an ancestor of main. What moved, per plate: `~/Desktop/ReEngrave-manager-briefs/landing_tally.md`.
The full re-gather 20261220-night (Sean: *"After this landing run a regather while the hollow note head lane builds and works."*)
is pinned to this commit -- the first whole-movement reading with the edge rule, note place and the words rules ON together.
