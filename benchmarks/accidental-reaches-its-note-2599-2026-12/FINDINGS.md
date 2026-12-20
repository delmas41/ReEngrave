# 2.599 -- a printed natural, sharp or flat reaches its note

STAGED. GATHER `page_accidental_ink.py` (the sign read from its own ink); ADJUDICATE `adjudicate_accidental_owner`
for the signs read and not given to their note (round 2). Written by the manager from the lane's reports (a hook
refuses lane writes of this file); numbers are the lane's unless marked. Branch `origin/lane-2.599`.
Sean, 2026-12-17, by voice: *"Send Elaine out for accidentals"* (ours: send a lane out).

## Round 1 (2026-12-17, Opus; count 2f57fbfbc, build a29f35ec2; nothing landed, switch OFF)

### Cause and process lesson
About a quarter of the losses (33 of 123) are a natural the Litolff plate filled in solid: the little window between
its two uprights is black. The stroke map cuts it into a short top stub, a solid body and a bottom stub. The
sharp-stack finder looks only for sharps and is too short for a natural; and the solid body is held as a HEAD's ink
by the solid-blob rule, which looks at area and fill and never at shape.
LESSON: a GATHER refusal that looks only at size and fill takes a sign's ink for a head. "A notehead is an oval
lying on its side" belongs in the rule, as the musician would say it.
(Manager's: the three earlier traces, 2.495 / 2.559 / 2.577, could not see this on 12 signs; 123 with the kept side
beside them could. A count that stops at "not one fault" on a dozen cases is re-run when the truth grows.)

### The count, both sides (the 12-16 night record and the page raster; no gathers)
The 123 Litolff first losses the bar-truth scorer labels "accidental only" (pp 2, 4, 6, 8, 9, 10), each through the
stages; the same measures on the 185 notes Sean scores right that carry a sign we read.

| first stage where it went wrong | lost (of 123) |
|---|---|
| A. no sign stands before this note (no sign-high ink left of the head; ties and carried signs) | 20 |
| B. a natural filled in to one block, read by no finder | 33 |
| C. other ink no finder reads (12 refused at the seed stroke, 5 silent in the stack finder, 10 held by an earlier claim, 4 no seed) | 31 |
| D. read as a sign, and it does not reach the note (17 bound to another note, 17 owner abstained, 4 bound here and still lost, 1 refused) | 39 |

A filled-in block of any kind: 48 of the lost, 11 of the kept. A filled-in natural: 43 lost, 11 kept -- and the 11
kept are all ones a reader already finds (10 detector-boxed, 1 by its own ink). No sign-high ink: 21 lost, 0 kept.
Set aside: the 20 of group A (Clarinet p4 bar 92 shows no sign and no tie the lane can see: possibly his truth).

### Built, OFF: `OMR_ACCIDENTAL_FILLED_NATURAL` (all in `page_accidental_ink.py`)
THE RULE: a natural is two uprights, the left standing higher and the right hanging lower. Where the print has filled
the window between them it is one narrow black block about a natural tall, its left upright sticking up out of the
top and its right hanging out of the bottom. It stands just left of a notehead, at that head's own line or space, in
the same bar, on the same staff, and is given to that note, written GUESSED (blue).
NEVER from ink an earlier claim holds (barline, word, arc, dynamic, header), a real head's ink or another sign;
never left of the clef; never to a note across a barline or on another staff; never a block with no note at its
height. A page with fewer than 3 naturals already read gives no size to compare against: it abstains, counted.
Sizes come from the page's own naturals (their ink, measured inside the detector's natural boxes).
INK OR BOX: kind ink; size ink; the sign's height and claim ink; which note ink (the head's ink edge and centre) --
BUT TWO BOX STEPS REMAIN: candidate heads are first filtered by their box centre, and the head's staff comes from
its box's cell key. Not finished by CLAUDE.md §4. The cut-offs (height 0.85-1.2 of the page's naturals, 0.35 of a
space off the head's height) are fitted on Litolff: they only narrow. Narrowing a shape that fits two kinds: not built.
New functions: `filled_naturals`, `head_shaped`, `head_at_its_height`, `page_natural_ink`, `natural_size_of_page`,
`block_ends`, `natural_ends_why`, `ink_extent_sp`, `_union_ink`, `_detector_naturals`; wired into `read_page` and
`gather_page_accidental_ink`; claim tag `fused: filled_natural`. Outside the file: two rows in `docs/flags-2026-09.md`.

### Reader-level result (six Litolff pages, OFF against ON on the same inputs; NOT the exported file)
- 36 new naturals: 33 on a note where Sean has a natural; 2 the right sign on a head we place a step off (Cello p8
  bar 238, Clarinet p8 bar 227); 1 where his bar has none -- Viola p6 bar 152, his `Ab3/8*3 G3/8` (answered in a
  batch, "41-80 all correct"). The manager looked at the print: a narrow black block with a stub up at its left and a
  tail down at its right stands before the first note; the next bar has F sharp. ASKED OF SEAN
  (`out/print/2599-r1/viola_p6_bar152.png`).
- Lost signs now read: group B 28 of 33, and 3 of group D. Groups A and C: 0.
- Group B still unread, 5: Oboes p2 bar 21 and Oboe p8 bar 229 (a piece held by the BARLINE claim, whose rectangle
  is wider than the barline's ink -- the holder's fault, reported, not taken); Viola p4 bar 84 (inside the word
  rectangle of *cresc.*); Clarinet p4 bar 102 (1.26 of the page's natural height); Clarinet p8 bar 225 (head 0.39 of
  a space off).
- Signs already read that changed: 0 on six pages. Brahms truth pp 1 and 4: 0 new, 0 changed (its naturals are
  open: nothing filled-in passes).
- Controls from real pixels (`test_accidental_filled_natural_2_599.py`, 12 pass; the manager ran them): three lost
  naturals fail OFF and pass ON; two kept naturals unchanged; never-controls -- a quarter rest, a stem with a flag, a
  stem between heads, fused signs with no note at their height, the natural held by the barline. Each never was
  removed in turn and its control failed. Related accidental tests 316 pass; `staged.check` 246 to 246.
- NOT MEASURED: the exported file (whether ADJUDICATE gives each new sign to the same note); a third publisher
  (Mozart 40 has no cell map); the 33 "right" crops were checked against his truth, not looked at.
MANAGER'S CHECKS: branch and both commits exist; only `page_accidental_ink.py`, its test and data, the flags page
and the benchmark changed; the predicate is OFF unless set; 12 tests pass in the lane's tree.

### Next (round 2, sent)
Group D, the 39 signs read and not given to their note; the two box steps; the groups split by sign kind (32 of the
123 are sharps: is a filled-in sharp or flat the same fault?); one page read OFF and ON for the exported file.
Barline and word claims wider than their ink go to 2.570's list.

### Sean's answer on Viola p6 bar 152 (2026-12-17)
*"a Nat"* -- the boxed mark is a natural; the bar is A natural three times, then G. So 34 of the 36 new naturals
stand where the print has one (the other 2 are the right sign on a head we place a step off), and his bar truth has
a slip at that bar, to be rebuilt by the 2.448 session (`answers.json`, DECISIONS 2026-12-17).

## Round 2 (2026-12-17, Opus; `origin/lane-2.599` fc7e4197b, merged with main at c89ba7feb; switch still OFF; the lane's numbers)

### Cause and process lesson
The sharps and flats that do not reach their note are NOT one fault, and the filled-in sign is a natural-only fault
(33 naturals, 0 sharps or flats). Round 1's group D ("read, and not given to its note") was not mainly an ownership
fault: in 20 of its 39 the sign we read stands at ANOTHER note's height, so this note's own sign was never read; only
4 are a real ownership fault.
LESSON: "the nearest sign we read" is not "this note's sign". A trace matches the sign's own height and kind to the
note before it blames the stage that binds sign to note. Round 1's group D was built from nearness alone and was 80%
something else.

### The 123 by group and sign kind
| group | natural | sharp | flat |
|---|---|---|---|
| A. no sign printed before this note | 14 | 6 | 0 |
| B. a natural filled in solid | 33 | 0 | 0 |
| C. other ink no reader reads | 12 | 15 | 4 |
| D. a sign is read nearby, and none reaches the note | 24 | 11 | 4 |
Filled-in sharps and flats, both sides: lost sharps 4 of 32 against kept 2 of 53; lost flats 1 of 8 against kept 1 of
52. The lost sharps are mostly open, ordinary signs: 6 refused at the seed stroke ("flat too small", "one stem, no
bowl"), 6 not printed, 5 bound to another note, 3 held by a box or an arc, 3 skipped by the sharp-stack finder, 2 no
seed. Largest sharp group 6: nothing built for sharps or flats.

### Group D through the sign-to-note step, both sides (39 lost / 290 kept read signs)
| what the sign beside the note is | lost | kept |
|---|---|---|
| a sign at another note's height (this note's own sign unread) | 20 | 9 |
| right height, kind read wrong, bound here | 8 | 9 |
| a sign with no sign-to-note result (no position filed) | 7 | 5 |
| right height and kind, not bound (2 ambiguous height, 1 bound to a neighbour, 1 merged into another sign's box) | 4 | 20 |
| bound here and right | 0 | 247 |
No group of 12 with a clean kept side: nothing built; nothing in 2.593's functions touched.
INK OR BOX in `adjudicate_accidental_owner` today: the sign's kind and filed height come from ink; the key-signature
marker, which staff owns the sign, the sign-on-a-rest test, the candidate notes, their reach and distance, the note's
height (box centre; 2.593's `_local_position` / `_head_step` change it under its switch) and the ambiguity and column
tests all go by BOXES. The lane's fix, not built: candidates and reach from the head's ink edge.

### Sean's rule for the natural, built under the same switch
*"some sort of rectangular box with an ink on the left side above and the right side below is a natural sign. It is
not rounded like a notehead and may or may not have the hollow window"* -- the sentence is the docstring, the reason
words and the control names. "Filled" is no longer a condition.
- Open-window naturals no reader has today: 0 more read. They are not one piece of ink (a lone upright, a too-narrow
  seed, a piece held by an arc); reading them means joining separate strokes. Signs already read changed: 0. The
  six-page result is the same 36 signs as round 1.
- The head side: a shape test on ONE blob alone would have freed 68 blobs a written note stands on (half-heads cut at
  the stem, heads with a ledger line fused on) -- dropped. Head-rule ink is freed only as part of a WHOLE piece that
  passes the natural test, never under a confident head box: 35 blobs freed, 0 under a written note.
- The two box steps of round 1 are gone: candidate notes by their ink centre; a note's staff is the staff its own ink
  stands on (`head_ink_staff`). Control: give the head the wrong staff and the lost-natural tests fail.
- Written GUESSED (blue), window open or filled: the size and stagger cut-offs are fitted on Litolff alone.

### The exported file, Litolff p6, rule OFF against ON (one page per arm, made the same way)
First losses 165 to 156. Accidental-only 40 to 31 by the truth file, 40 to 30 by Sean (Viola bar 152, *"a Nat"*).
Pitch wrong to right 16, all HIDDEN before. Right to wrong: 3 by the file, all Viola bar 152 (the natural and its
carry), 0 by Sean. Unwritten to wrong 0. 11 new naturals, each given by ADJUDICATE to the note the reader named,
written blue, a plain flat before. Six pages: 34 of 36 new signs stand where the print has one; the other 2 are the
right sign on a head we place a step off.
13 controls from real pixels; related tests 422 pass; `staged.check` 246. MANAGER'S CHECKS: branch and commits exist;
only `page_accidental_ink.py`, its test and data and the flags page changed; default OFF; the 13 tests pass.
NOT CHECKED: page 6 was not re-gathered after the last rewording (the replay gives the same claims); judged
right->wrong on Sean's older answers; the full page sample; a third publisher.

### For the next round: claims wider than their mark's ink
Every BARLINE claim is a fixed column (`gather.BARLINE_AREA_HALF_SP` 0.45 of a space each side, about 14 px on
Litolff) against 4-7 px of barline ink. With the word rectangles it holds a piece of the sign's ink on 26 lost notes
(23 by a barline: p2 Oboes 21; p4 Clarinet 90, Violin 92; p6 Bassoon 149, Clarinet 168, 169; p8 Clarinet 211, 213,
Bassoon 221, 223, 227, 231, Oboe 229; p9 Cello 258; p10 Clarinet 275, 276, 283, 302, Bassoon 282, 285, Oboe 299,
300, Viola 298; 3 by a word: Clarinets p2 18, Viola p4 84 *cresc.*, Bassoon p8 221) -- and on 40 kept ones, so held
ink alone does not lose a sign. (Manager's: 2.565 asked a different question -- signs TOUCHING the barline's ink, 2
of 17 -- and found setting the barline aside harms the detector; this is the claim's width, not the ink.)
LANDING: held until the full page sample can be read with the rule on (after 2.593 lands and the shared baseline is
re-saved); then ON in one landing.

## Round 3 (2026-12-17; Opus; `origin/lane-2.599` 09e1658ad -- scripts and data only, nothing in `tools/`; reader-level replays on the six pages, no gathers; the lane's numbers, filed by the manager)
**Cause and lesson.** Round 2's "the barline claim holds the sign ink of 26 lost notes" counted sign pieces
OVERLAPPING the claim rectangle; the sign reader holds a stroke only where its CENTRE stands inside
(`page_accidental_ink.held_strokes`). By the reader's own rule the barline claim holds sign ink before 10 lost notes
and the word claim before 2. Lesson: count a blocker with the consumer's own rule; an overlap count is a different
measurement, and it opened this round's main item on a number 2.5 times too high.

**Claims narrowed to their own ink** (barline: its measured line, `barline_ink.page_pieces`; word: the strokes
wholly inside it; the natural rule on in every arm). Barline arm: 5 lost signs read, all the right kind, all blue
(Oboes 21 B natural, Oboe 229 B natural, Clarinet 211 D flat, 213 E flat, 275 C sharp); 0 wrong; 0 counted kept
signs changed (one misbound natural claim on p2 Violin I 21 drops; the written file after the drop not measured); 0
new false signs. It frees 57 strokes, 8 of them stem-length uprights (a cost for the stem reader, not run); 67
barline claims found no measured line and kept their rectangle (34 on p6). Word arm: 0 read, 0 new, 0 changed.
Below the bar of 12: NOT BUILT. The claim is filed in `gather.gather_barline_claim`.

**The unread signs as one population** (group C's 31 + group D's 21 whose own sign is unread). By what the ink shows,
both sides against the 185 kept signs: a sign printed TOUCHING its own note, so the scan makes sign and head one
black shape and the head's box holds it -- 12 lost with no detector box at the sign's height, against 4 kept (crops
p6 Clarinet 155, Bassoon 155, p10 Violin 279; the lane's reading, not checked with Sean); held by the barline claim
7 lost / 2 kept; too small against the page's signs 4 / 0; held by an arc 3 / 3; uprights never joined 12 lost / 123
kept -- ordinary, not a cause; other 15. NOT BUILT: releasing the head hold alone reads none (round 2); separating
the sign needs the notehead's own ink outline, which lives in `head_place_ink.py` (lane 2.593's file).

**Group A, the 20 with no sign printed before the note.** 18 are tied in from the bar before, where the sign is
printed. 17 of those fail because the earlier note is wrong or missing (its own sign lost in groups B, C or D, or the
note never written), so they belong to the earlier note. One (p8 Violin 232) has the earlier note right and NO TIE
READ across the barline; the carry acts only on a written tie (`export.py`, `OMR_TIE_CARRIES_ACCIDENTAL`) -- lane
2.595's ground. p6 Violin 157: the sharp itself was read as an F5 notehead. p6 Clarinet 153: the natural is fused
into the chord's head.

**Manager (OURS).** Nothing buildable this round, by the lane's own bar. The largest remaining likeness -- a sign
touching its note -- waits for the notehead's ink outline, so the lane's next round follows 2.593's landing. The
barline narrowing (5 for 57 freed strokes) is not worth its risk alone.

## Round 4 (2026-12-17 night; Opus; `origin/lane-2.599` 6303fca8c, which now also holds `origin/lane-2.593` 9c90204f9; reader level on Litolff pp 2, 4, 6, 8, 9, 10 and Brahms p4; natural rule ON and 2.593's `OMR_HEAD_PLACE_FROM_INK` ON in both arms; the lane's numbers, filed by the manager)
**Cause.** Round 3's "a sign printed touching its own note" was named from 3x crops, and the manager sent a round to
build on it without a count. In the page's own ink no unread sign touches its note: 46 of the 52 unread signs (C's 31
plus D's 21 own-unread) have no head ink past where the oval ends on the left; no blocked piece touches its own
note's head (lost 0, kept 1). What holds them is a SOLID sign taken as a head's ink -- by the solid-blob rule (7 lost
/ 0 kept) or by a detector notehead box drawn on the sign (4 lost / 11 kept, the kept still read through their sign
box).

**Process lesson.** A crop shows a black mass, not which pieces are separate. A likeness read off a picture is
counted on the ink (two minutes) before a lane, or a manager, builds on it.

**Measured.** The touching-sign reader (the sign is the ink left of where the notehead's oval ends; the oval's width
from the page's own heads; the kind from the left-over ink's own shape; sized against the page's signs; every value
from ink) read 0 of 52, changed 0 of 185 kept signs, added 0 signs where Sean prints none and cut no head (545 heads
looked at) on the six pages; Brahms p4: 20 heads looked at, nothing changed. NOT BUILT: taken back out of `tools/`,
kept as `data/touching_reader_r4.patch` with `scripts/replay_touch.py`; counts in `data/blocked_why_r4.json`,
`data/touching_replay_r4.json`.

**What remains among the unread signs is small and mixed:** Clarinet p6 157 B4 misses the natural rule's height test
by 0.06 of a space (the centre of a hollow head's ink); three are held by a detector sign box whose owner went
elsewhere (Clarinet 168, 170, Bassoon 111); filled sharps and flats have no reader and round 2 showed they are no
commoner among lost than kept; four are the sign boxed as a notehead (Violin 157: the sharp became an F5). No group
reaches 8. Not checked: Clarinet p8 221 (which note the natural rule gives that natural to). Related tests 137
passed; `staged.check` 246. No page gather ran.

**Manager (OURS).** Four rounds: one rule built (the filled natural, Sean's wording; 36 signs, 34 right by his
answers), two rounds with nothing. The lane stops taking rounds here; what it owes is its LANDING -- the natural rule
read with the rule on over the full page sample, after 2.593 lands and the shared baseline is re-saved. The lane's
branch now carries 2.593's branch, so it lands after 2.593 or is re-cut without it.

## The full page-sample read and landing (2026-12-18; filed by the manager; the lane's files, the manager's tally and scores)
- READ: `lane_report --from gather`, flag off against on, BOTH halves on the lane's tree (the shared reading 6937ae882 was refused by
  the proof step's own bug, ROADMAP 2.328 round 2, so the tool read its own OFF half: 5 h 50 instead of about 2 h 40).
- WHAT MOVED, tallied from `unjudged.txt` by page and kind. Brahms: nothing but one word's spelling (`Cresc.` / `cresc.`, p4) --
  the rule reads nothing on Breitkopf. Litolff, every page but p2: ONLY `accidental gained natural` (p4 6, p6 11, p8 8, p9 3, p10 5,
  p11 4, p16 2 = 39), the pitches they correct, and blue gained -- no note, rest, tie, beam, dot or dynamic moved.
- LITOLFF p2 IN THE ON HALF WAS A SPOILED READ, NOT THE RULE: three staves of system 1 lost 36 notes, 35 rests, 11 dynamics, 6 ties.
  The ON gather log has `surya: session job failed (worker silent for 20.0s) ... crop abandoned` on page 2; the OFF half does not,
  and the OFF file scores identical to the shared reading on p2. p2 re-read alone ([1, 2], rule ON, no stall): against the shared
  reading's file his bars show pitch wrong->right 4, everything else 0; against the baseline's own alone flag-off read of p2
  (775 marks each): 2 naturals gained, 4 pitches changed, 1 blue gained, 0 words, NO accidental lost (the "1 sharp lost" was the stall).
- AGAINST SEAN: judged right->wrong 0, unwritten->wrong 0; `BAR TRUTH CHECK: right->wrong 0, unwritten->wrong 0 (scored: litolff
  p2,4,6,8,9,10; brahms p4; NOT SEEN: litolff p3; brahms p1)`; pitch wrong->right on his pages p2 4, p4 7, p6 19, p8 7, p9 3, p10 8 =
  48, right->wrong 0 on every page; p10 also 3 ties unwritten->right. His 12 judged naturals: Litolff unchanged, Brahms still 5 at
  another pitch (wrong->wrong: the rule does not reach them). Naturals on p11 and p16 (6) are on no truth page: not checked.
- INK OR BOX (the lane's statement): the sign being a natural, its note and its place are read from ink; the reference natural size
  is measured on ink but chosen by box; the "free of other marks" refusal is by box.
- LANDED default ON, main 4a8383f03. At the landing nine rest-reader tests failed because their fake strokes carried no `joined_to`
  (the natural reader reads it; real strokes always carry it): the test helper was fixed, the four affected files re-run (28 pass).
- PROCESS LESSON: a word-reader stall in ONE half of a two-gather compare removes whole staves and reads as a regression; a compare
  of two gathers is only as good as both logs -- grep each gather log for `session job failed` / `crop abandoned` before reading a
  loss, and re-read that page alone. (The tool should say so itself: to the ledger of tool faults, ROADMAP 2.328.)
