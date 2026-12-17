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
