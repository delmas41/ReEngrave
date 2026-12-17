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
