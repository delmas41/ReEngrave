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
