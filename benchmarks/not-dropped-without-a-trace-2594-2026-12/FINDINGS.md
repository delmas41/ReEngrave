# 2.594: nothing we had in hand is dropped without a trace (2026-12-16 night)

## Round 1 (`origin/lane-2.594` 9996762a1). STAGED EXPORT. Three rules, each built OFF; no gather.
Sean (2026-10-12): *"I don't want any hidden. I can't fix those."* (2026-12-16): *"we end up reading a lot more and
dropping them later than we first assume."*

CAUSE (the lane's): most of the marks the 2.592 ledger counts as "kept and dropped" were not lost by the step that
last held them. They were lost because two decisions in the record were never joined. A fermata was given to a box
ADJUDICATE had itself decided was a second box of a written head, or a head box on a rest's ink. A fermata in an
empty bar was refused even though ADJUDICATE had decided that bar holds a whole rest. A refused arc binding was
written as nothing, unmarked.

LESSON: of 12 ledger rows checked against the record, 5 held their label (2 of the 5 fermatas had no box to hang
on; the 3 Brahms words were written, on the neighbouring staff; the Violin II bar 26 `p` was given to the Viola;
the Clarinets bar 67 rest is right on today's main). A ledger's labels are checked against the record before
anything is built on them.

TABLE OF DROPPING FUNCTIONS (rows / hidden; what the rows share; verdict):
- `page_arc_bind` binding -> `_place_arcs` 28 / 11: ink traced and witnessed, one end not tied to one note -- MARKED (built)
- detector: one head box over two heads 16 / 8: two heads touching -- a reader's (feeds 2.593)
- `_place_notes` onset 15 / 0 -- already marked
- dynamic letters counted from boxes 11 / 10 -- a reader's
- text reader lexicon 10 / 7 -- 2.588 (built, held)
- `_place_notes` length left open 8 / 0 -- already marked
- `page_arcs`: no run traced 8 / 8 -- a reader's
- hairpin binding 7 / 5 -- 2.589 (built, held)
- `adjudicate_fermata_owner` -> `_place_fermatas` 5 / 5: the owner box is another box of the same mark, or none -- CONNECTED (built)
- staff owner of a mark between two staves 8 / 7 -- needs Sean's convention
- other 7

RULES (`tools/omr/staged/not_dropped.py`; each its own switch, OFF; none holds a number or names a plate):
- `OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK` (a gap, connected): the pause goes on the written box of the same printed
  mark (the record's own mark group, a duplicate box, or the rest joined by its own ink strokes). Never two
  different written marks; never a pause the record did not decide.
- `OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST` (a gap, connected): the pause goes on the whole-bar rest ADJUDICATE
  decided, where that rest is the one thing written in the bar.
- `OMR_NOT_DROPPED_ARC_OPEN_MARKED` (a refusal, marked): the existing red words `arc: tie or slur unread` on the
  note the arc did bind, only where that note's own tie, or its event's slur, does not already stand on that side.
  Never a slur or tie written; never a run no detector box witnesses.

MEASURE (the lane's; saved page records re-adjudicated, OFF and ON on one tree; OFF byte-identical to main):
- Litolff p2: fermatas unwritten -> right 5 (all hidden); ties hidden -> marked 9; other items now marked 3.
- Litolff p3: arcs hidden -> marked 13 (slurs 8, ties 5); other items now marked 5.
- Brahms p1: arcs hidden -> marked 5 (1 slur, 4 ties); other items now marked 2. No fermata on the page.
- right -> wrong 0 and unwritten -> wrong 0 on all three pages; judged right -> wrong 0 on both plates.
- Red bars 17 -> 17 and 9 -> 9; blue 182 -> 182 and 114 -> 114; check 246.
- New marks written: Litolff fermatas 39 -> 45, arc words 10 -> 40; Brahms arc words 4 -> 22.
- Of 33 newly marked bars, 7 hold no lost arc of their own: 6 are the far end of a lost arc starting in the bar
  before; 1 (Brahms Timpani bar 9) is UNEXPLAINED.

THE MANAGER'S CHECK (on the branch): the three switches are allow-list OFF; no LEGACY file reads them; the rules'
code holds no number and joins by the record's own rows and ink strokes; 13 new tests pass. NOT re-run by the
manager: the OFF/ON measure (its outputs are not on the branch -- asked for in round 2).

NOT VERIFIED (the lane's): the fermata rules never fire on Brahms (p1 has no fermata); the LilyPond red words were
never rendered; the Brahms Timpani bar 9 mark; the full fast tier.

LEFT FOR A READER OR FOR SEAN: one box over two heads 16; letters counted from boxes 11; no arc run traced 8; text
lexicon 10 and unread-line dynamics 3 (2.588); hairpins 7 (2.589); the staff of a mark between two staves 8
(Sean's convention); a fermata over a note never boxed 2; arcs still hidden 5 (a slur already written on the same
side: Brahms Violin 16, Viola 17; the Flutes bar 50 run filed on the Oboes staff).

## Round 2 (2026-12-17 early; `origin/lane-2.594` fbf2fa7c2): one false alarm fixed; NOTHING NEW BUILT -- what is left needs a fact no reader produced
CAUSE (the lane's): the open arcs, the notes at another beat and the marks between staves each lack a fact no
reader produced: a pickup piece never traced at a system's left edge, stacked words in one gap read as one line, a
head read a step off, an earlier note of the voice missing or too long. Where the record does hold a fact (stem
ink at a far arc end), the existing switch `OMR_ARC_END_BY_INK` (OFF) is not clean on these pages: Brahms +2 slurs
right; Litolff p3 -1 right slur, p2 one tie marked -> hidden.
LESSON: an open end's "candidate" is only the staff's closest note, never evidence; and a ledger label gets a look
at the print before it opens a group (4 of the 8 between-staves rows were mislabelled).
- A1: the measure is on the branch: `zsh benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/run.sh OUTDIR`.
- A2: Brahms p1 Timpani bar 9 was a false alarm -- marked for a piece at the system's right edge in bar 12 whose
  left end continues in another curve; its only candidate was a note three bars away. Rule now: such an end marks
  its closest note only in, or beside, the bar of the arc's own box. Only that mark changed; hidden -> marked is the
  same on all three pages; right -> wrong 0, unwritten -> wrong 0. 15 tests.
- A3: in the LilyPond print the red words sit above the staff over the note they name; they stack in busy bars
  (one per voice), and one above a lower staff sits in the gap and can read as the upper staff's.
- B, THE ARCS: 134 bindings are open on the three pages. Unbound ends by reason: the end far beyond its note 41 (in
  32 the note is the only candidate and the end sits above or below it on the stem side -- the missing fact is
  "does the arc's ink reach this note's stem"); two notes equally near 18; continues in another curve 15; unread
  ink at the end 13 (6 beside a refused head box); one head at both ends 6; the nearer note on another staff 3.
  `step_conflict` 5: 4 sit on a head read a step off (Violin II 32, Bassoons 49, Flutes 54 twice); only Bassoons 49
  is on 2.593's list, so 1 ARC WOULD BIND if 2.593's heads were right; Flutes 74 has both heads right and the
  conflict comes from box heights. System edges: Litolff 22 open edge runs -- 6 have one piece across (the join
  writes those), 4 two, 6 none (the p2 -> p3 ties at bars 48/49: the detector boxed the Clarinets' pickup piece
  before the first note and no run was traced there); Brahms 20 -- 9 one piece across, 2 with the partner system on
  a page not in the record.
- C: all 15 notes and rests written at another beat follow an earlier loss in their own voice (a missing head:
  Flutes 18, Violin I 35, Bassoon 12; a value too long: Oboes 21, Oboe 9, Horn 8; voices merged: Clarinet 10). No
  export placement gap. The 8 lengths left open are ADJUDICATE narrowings (flags disagree 3, beams ambiguous 2, dot
  role 1, owner 1, one now right).
- D: detector arc boxes with no traced run and not refused: Litolff 36 (at least 14 over nothing), Brahms 63 (at
  least 36). Too many fakes to mark a bar for; left.
- E, BETWEEN TWO STAVES: Brahms bar 11 (3 rows): `espr.` and `arco` stand stacked in one gap and are read as ONE
  text line; split, the existing page fact decides them (expression words keep the staff above, technique words
  belong to the staff below) -- a reading job (2.588 group 3). Brahms 15: Violin II's `arco` is printed on its top
  staff line and never boxed. Litolff p2 Violin II 26 `p` is owned right and written blue `dyn.` (f/p); the
  bar-truth scorer counts a blue `dyn.` as hidden -- a scorer blind spot. Brahms Bassoon 13, Horn 22: the two-voice
  gap boundary (2.590). ONE QUESTION FOR SEAN (not decided): Litolff p2 bar 18 -- Sean's bar truth gives the
  Bassoons a `p`; the print has `p cresc. f` under the Clarinets and only `cresc. f` under the Bassoons
  (`out/print/2594-r2/litolff-p2-bar18-whose-p.png`, the red box is ours). Page facts say a dynamic is under its
  staff (Sean 2026-12-15), which makes that `p` the Clarinets'.
- F: 2.587 closed because a second look at the dynamic's own box failed its control (4 right ones read
  differently). The record holds each dynamic's own strokes at ADJUDICATE but they cannot count letters: a printed
  `sf` is as wide as an `f` (the `s` sits inside the `f`'s hook); an interlocked `ff` is one ink component where a
  right `ff` is two; staff lines split letters. Not built.
READERS' LIST (GATHER, not this lane): trace arc pickups between the header and the first note; split stacked
words in a gap by the blank ink row between them; box words that touch a staff line; read letter shapes for `sf`
and interlocked `ff`; read the far-beyond arc ends by stem ink without the losses above.
NOT VERIFIED (the lane's): no full re-adjudication after the A2 fix (export-only rule, measured export-only against
fresh OFF records); the fake-box rate is a lower bound; `judged` not re-run after A2.

THE MANAGER'S RE-RUN (2026-12-17, `measure/run.sh` on fbf2fa7c2, the three switches OFF and ON, saved records re-adjudicated): Litolff p2 fermata unwritten -> right 5 (hidden 5); every other kind 0 moved on Litolff p2, p3 and Brahms p1; right -> wrong 0, unwritten -> wrong 0, right -> gone 0 on all three; judged right -> wrong 0 on both plates. The lane's table holds.

## Round 3 (2026-12-17 early; `origin/lane-2.594` e1966040c): where an arc's ink ends -- ON THE STEM SIDE AN ARC ENDS AT ITS NOTE'S STEM, AND THE BINDER MEASURED FROM THE HEAD'S BOX
Sean: *"I want as many of those notes as we can get and I want rules that help us measure ink and across
publishers well ... Find the fix and generalize it."* STAGED ADJUDICATE (`page_arc_bind`) and EXPORT.
CAUSE (the lane's): on the stem side an arc ends at its note's stem. The binder's "far beyond its note" refusal
measures from the head's BOX (2-5 spaces away) while the arc's ink touches the stem's ink -- the box answering
where the ink should (CLAUDE.md section 4, "Boxes identify; the ink is read"). 2.369 r2 fixed this only for runs no
detector box witnesses; every refused end on these three pages is witnessed.
LESSON: two of our own steps can hide each other's losses -- of `OMR_ARC_END_BY_INK`'s two "faults", one (Litolff
p2 Flutes 46) was a RIGHT binding that moved round 1's single red mark off the still-open end. Check which rule
moved a mark before calling a reading wrong. The other (Litolff p3 Violin II 67) is real: the end touches a
barline, which that measure reads as an unread chord note.
PRIOR WORK: 2.512 traced the slurs' losses (largest: refusals between notes a step apart); 2.536 found every lost
tie refused whole at EXPORT; 2.586/2.591: of 69 lost ties 51 were the note's loss, and a tie cannot be told from a
slur by place (whether a tie may narrow a decided head is still open with Sean); 2.584 closed; 2.343 marks a tie
whose other note is not written; 2.338 (`OMR_ARC_END_BY_INK`, OFF): an end belongs to the note whose head or stem
ink it reaches within 1.0 space -- only 20 of its 46 new bindings reached the file.
MEASURED (reach = the gap from the arc's ink end to the note's ink, in staff spaces of its own staff; a head is
1.56 spaces wide on Litolff, 1.41 on Brahms):
  judged-right ends reaching a stem: Litolff 19, median 0.23; Brahms 57, median 0.16, max 0.87
  judged-right ends reaching a head: Litolff 185, median 0.14; Brahms 194, median 0.35
  "far beyond" ends reaching a stem: Litolff 6 of 10 within 1.0; Brahms 14 of 16 within 1.0 -- all at the right
    note on the lane's look at the crops (not Sean's). Above 1.0 on Brahms: hairpins traced as arcs (3.7-4.0) and
    three right notes at 1.4-1.9; Litolff has right ends at 1.33-1.51 that stay open.
  "two notes equally near": no single note reached; "the last stretch points at its note" picks one in 9 of 18,
    not confirmed on the print.
  pieces that continue one curve: a straight join (a turn of 3-10 degrees) is one arc cut by a stem or barline; a
    sharp turn (22-58 degrees) is two ties meeting at a note. 7 pairs; not built.
BUILT, both OFF:
- `OMR_ARC_END_AT_ITS_STEM`: a far-beyond end binds the note the binder already named where the arc's ink reaches
  that note's own stem; never a head reach, never an unread note, never the two-notes or unread-ink refusals. Its
  one number is 2.338's 1.0 staff space (judged-right ends: max 0.87), measured on two plates: by CLAUDE.md section
  4 it may only narrow until a third publisher confirms it.
- `OMR_NOT_DROPPED_ARC_BOTH_NOTES`: an open run is marked at every note it names. Alone it adds 14 red bars (11
  Litolff, 3 Brahms), 7 of them on the far note of an arc that is truly not written.
MEASURE (the lane's; round-1 switches ON against ON + both new): Litolff p2 right -> wrong 0, unwritten -> wrong 0,
1 tie hidden -> marked; Litolff p3 0, 0, 3 hidden -> marked, slurs in the file unchanged (the 3 runs it binds were
already written by a duplicate run); Brahms p1 0, 0, slur unread -> right 1 (Flute 12), wrong -> right 1 (Violin
18), 4 hidden -> marked, 11 runs written. Judged right -> wrong 0 on both plates. Check 246.
SCORER (tooling, 7ed368df6): a dynamic written blue as `dyn.` with its candidates counts as blue, not hidden; 3
rows change (Litolff p2 Violin II 26, Flutes 40, Viola 39), all hidden -> blue.
THE MANAGER'S CHECK: both switches allow-list OFF; no LEGACY file reads them; 34 tests of the three new test files
pass. The measure is being re-run by the manager (three arms).
OPEN: why 2.338's bindings mostly never reach the file (26 of 46) -- a bound arc that is not written is this
lane's own subject; arcs cut at barlines; joining continued pieces; the two-notes ends; a third publisher.
NOT VERIFIED (the lane's): the extended `run.sh` was not run end to end; right and wrong on the crops is the
lane's look; nothing is truly held out (the rule was chosen after looking at all three pages).

THE MANAGER'S RE-RUN OF ROUND 3 (2026-12-17, the extended `measure/run.sh` on e1966040c, three arms, saved records re-adjudicated): round-1 switches ON against ON + `OMR_ARC_END_AT_ITS_STEM` + `OMR_NOT_DROPPED_ARC_BOTH_NOTES`: Brahms p1 slur wrong -> right 1 and unwritten -> right 1 (both in a marked bar); Litolff p2 and p3 no pitch, value, tie or slur moved; right -> wrong 0, unwritten -> wrong 0, right -> gone 0 on all three pages; judged right -> wrong 0 on both plates. The lane's table holds.

## Round 4 (2026-12-17 early; `origin/lane-2.594` 44ff6cb0f; code identical to e1966040c): NOTHING BOUND IS DROPPED BY EXPORT; the stem rule holds on a third publisher; the join and "points at" are refuted
LESSON (the lane's): a rule's positive case comes from Sean's truth before the rule is built, never from our own
look at a crop -- the join was built on one crop the lane had called "one slur cut by a stem", and his bar truth
says it is two ties.
(1) BOUND AT BOTH ENDS AND NOT IN THE FILE (switches ON): Litolff p2-3 134 bound, 130 in the file; Brahms p1 171
bound, 166 in the file. Every one of the 9 missing lost a NOTE on the way (an unread wide box 2, a chord's value
undecided 3, a duration narrowed 3, a tie ending in two voices 1 -- `OMR_TIE_FOLLOWS_ITS_HEAD`, 2.536, OFF); each is
marked at its written end. There is no EXPORT gap for arcs. One printed arc traced twice over the same ink is
written once (right). Other ink, same notes: Litolff p2, two ties above and below a chord with one head read (the
head's loss); Brahms p1 run 098166, a slur the stem rule binds whose far end was already bound to a tie's note --
merged silently into the tie, file unchanged, cannot be marked because that note already carries an arc.
(2) THE THIRD PUBLISHER (Mozart 40, Baerenreiter, pp 1 and 11, re-adjudicated from the saved record, no gather):
bound ends reaching their note's stem 41, median 0.40 staff spaces, 39 within 1.0; far-beyond ends reaching their
note's stem 44, median 0.36, 40 within 1.0; ALL 40 the rule binds are the right note on the lane's look at the
crops (not Sean's). Beyond 1.0: two right notes at 1.10 and 1.46 (left open), one wrong candidate at 3.01
(refused). THE 1.0 HOLDS ON A THIRD PUBLISHER. Stems are 3.2-3.4 spaces on all three; head width is what varies
(Litolff 1.56, Brahms 1.41, Mozart 1.34-1.41 spaces): one HEAD WIDTH as the reach would also take Litolff's right
ends at 1.33-1.51 -- not confirmed on wrong cases in that band; not built.
(3) THE JOIN ACROSS A STEM OR BARLINE (built, measured, REVERTED): its one join, Brahms p1 runs 101 -> 118, is two
ties meeting at a half note's stem, turning only 9.7 degrees: bar truth right -> wrong 2 (Clarinet bar 9). The
turn does not tell a cut slur from two ties meeting at a stem. Brahms 134 -> 147 is a slur cut at a staff line.
(4) "THE LAST STRETCH POINTS AT ITS NOTE", on the two-notes-equally-near ends against bar truth: 8 right, 5 wrong
(all Brahms right ends, where the truth names the earlier note), 5 unscored. REFUTED.
(5) Round-3 switches ON against ON: right -> wrong 0, unwritten -> wrong 0, judged 0 (also the manager's re-run).
THE MANAGER'S COUNT from his own re-run (written files): red bars 17 / 17 / 17 Litolff and 9 / 9 / 9 Brahms across
OFF / round-1 ON / all five ON; blue 182 and 114 unchanged; red words `arc: tie or slur unread` Litolff 10 -> 40
-> 55, Brahms 4 -> 21 -> 30; fermatas written Litolff 39 -> 45.
WHERE THE LANE STANDS (the manager): at ADJUDICATE and EXPORT there is nothing left to connect -- what remains is
a reader's: two notes equally near (18; no ink reading found -- a question for Sean), arc pickups never traced at
a system's start, one box over two heads (16), stacked words in a gap, a word on a staff line, letter shapes of
`sf` and interlocked `ff`. LANDING: the five switches and the scorer fix meet the general criteria (DECISIONS
2026-12-14) and go to a landing agent.

AFTER ROUND 4 -- THE "TWO NOTES EQUALLY NEAR" ENDS ARE MOSTLY STACKED ARCS, NOT A QUESTION FOR SEAN (2026-12-17):
the lane cut one sheet of the five ends that refuted "points at" plus one agreeing case
(`out/print/2594-r4-slur-ends/sheet1_which_note.png`, key beside it; NOT SENT). THE MANAGER'S LOOK at the print:
tiles 1 and 2 (Brahms p1 Violin 17, Viola 18) are a tie and a slur nested one inside the other, the tie to the
first note after the barline and the slur on to the next note; tiles 3 and 4 (Flute 11, Bassoon 11) are a slur
under a beamed pair with a tie above it; tile 5 (Violin 11) is a trace cut where the slur crosses a staff line, so
the "end" is mid-arc. A musician reads each at a glance, and the page fact already rules the nested pair ("of
stacked arcs the nearer is the tie"). The fault is the reader measuring the wrong arc's end, or a cut trace -- the
arc tracer's (GATHER), on the readers' list -- not a missing convention. No question arises.
