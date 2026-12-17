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
