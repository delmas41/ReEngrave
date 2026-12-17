# 2.589 -- printed hairpins not written on Sean's Brahms page: traced, grouped, one fix built OFF (2026-12-16)

Lane `origin/lane-2.589` 62ec3878a (Opus, 30 minutes; scripts and the compare on the branch under this directory's
name; sheets `out/print/2589-hairpins/` on the branch, print only). The lane's numbers; filed by the manager. On
main 9c1782f55 Brahms p1 hairpins are 56 right, 23 not written (the shared score after 2.581: 57 / 22).

## Cause
The hairpin reader is not what loses most of them: each is lost because of ANOTHER MARK against it.
1. INK JOINED TO ANOTHER MARK, NEVER READ WHOLE, 10 (+ Litolff Horns 62): 5 touch a slur, 3 a letter (Flute 18 and
   Violin I 18 the `f`, Viola 11 runs into "espr."), 1 a beam (Flute 8), 1 a stem (Violin I 12), 1 has arms that do
   not meet (Viola 8). The reader accepts only a hairpin that is a piece of ink on its own.
2. READ AND BOUND, LOST WITH THE NOTE AT ITS END, 8: 4 end on notes whose value is undecided (Flute 12 three times,
   Violin II 12), 1 on a grace note (Cello 8), 1 blocked by real heads another page claim took (Bassoon 12), 2
   blocked by sliver "head" boxes on the barline, rightly refused as barline ink (Bassoon 11, 17).
3. UNDER AN UNREAD WORD'S BOX (`inside_a_word`), 2: Violin I 15 (arco), Violin II 16 (cresc.) -- 2.588's words.
4. THE TRUTH COUNTS ONE BARLINE-CROSSING HAIRPIN IN BOTH BARS, 3: Flute 18, 19, Bassoon 18 (the question owed to
   Sean since DECISIONS 12-14).
The 57 right ones are each their own piece of ink with a written note at both ends. Of 6 `tip_unbound`, none has a
rest or blank paper at the open end.

## Process lesson
Count what was read before calling something unread: 11 of the 23 were read at GATHER and dropped afterwards
(Sean's 12-16 point). 2.513's "never boxed 12" was counted by bars; hairpin by hairpin it is 9.

## Reader micro tests, real ink of Brahms p0 / 1 / 5 / 8 / 19 / 25 and Litolff p2 / 3 (nothing built at GATHER)
- R: the reach pass judges isolation with the detector's point marks set aside: +4 hairpins, all real by the lane's
  look (Flute 18 dim, Litolff Horns 62, two on p5 / p19), 0 lost, 0 false. The same on the first pass makes 2 false
  ("res" of cresc.; an accent plus a slur): stays off that pass.
- S: the arc reader's traced slurs set aside first: reads Flute 8 and Viola 15 plus 4 real elsewhere, but loses 2
  real hairpins and reads a slur piece and 6 short wedges (2.2 spaces; not looked at): NOT clean.

## Built OFF at ADJUDICATE
`OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK` (`hairpin_bind.py`, `adjudicate_wedge_anchor`): a box refused as
barline ink no longer blocks a hairpin's tip. Re-adjudicated saved records, OFF then ON: Brahms p1 hairpin
unwritten->right 2 (Bassoon 11, 17; both were hidden), every other kind 0, right->wrong 0, unwritten->wrong 0;
Litolff pp 2-3 byte-identical; judged right->wrong 0; red and blue unchanged; `staged.check` 246; 43 tests pass.
Not run: the full tier, the frozen sample. No LEGACY file names the flag (checked on the branch by the manager).

## Manager's reading (OURS)
The built piece is clean and SMALL (2); it lands with R, not alone. Group 1 is the day's likeness again -- a mark
whose ink touches another mark is never read (rests against a `p`, the `s` in the hook of an `f`, the arc through
the staff lines, the second hollow head): see the cross-lane note in ROADMAP "2.586-2.590, what they share".

## Round 2 (2026-12-16, `origin/lane-2.589` a8091e740; flag `OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS`, built OFF)
CAUSE: a hairpin printed against a letter or a head is refused as "not isolated" -- the isolation test counts every
mark touching the hairpin, the detector's already-boxed letters and heads included. PROCESS LESSON: a rule right on
one pass is wrong on another (the same change read the "res" of cresc., Brahms p5, and an accent glued to a slur,
Brahms p19, on the plain pass and nothing false on the reach passes); the control is the rule moved onto the wrong
pass, built from those real pixels. And gathered is not written: Litolff Horns 62 is now gathered and abstains
`inside_a_word` at binding (between sf and p) -- an ADJUDICATE question.
THE RULE: a hairpin stands alone; a letter or head printed against its arm does not make it part of that mark --
never a piece of a word, never an accent, never a slur piece. STAGED GATHER only (`gather_wedge_boxes` passes the
keyword; LEGACY's call cannot reach it). 9 real-pixel tests; 166 pass across the hairpin files.
MEASURE (one small gather, OFF and ON on one tree; ON = this flag + `OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK`):
Brahms p1 hairpin unwritten->right 3 (HIDDEN 3: Flute 18 dim; Bassoon 11 and 17 cresc), right->wrong 0,
unwritten->wrong 0; Litolff p2 and p3 no change, 0 / 0; judged right->wrong 0 on both plates; red and blue
unchanged (Brahms 9 red bars, 113 blue; Litolff 17, 186); check 246.
SLUR SUBGROUP: the hairpin reader already runs before the page arcs; 7 of 3,138 traced arcs on 8 pages are two
straight lines meeting at a point and none is a hairpin; the 5 slur-joined hairpins on Brahms p1 are refused at
isolation -- the next step would be isolation judged with the arc's ink set aside, not a change of order.
STATE: a landing candidate, held (27 commits behind main; not merged again after the gather).
