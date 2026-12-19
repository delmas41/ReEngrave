# 2.602 -- words and dynamics: a better way to identify, label and claim them

Sean 2026-12-19: "Can you send an opus agent out to work on a better way to identify, label and claim words and dynamics? Do we
need a better catalog of potential words and dynamic markings with a better way to categorize when something is close?"

## Round 1: the study (2026-12-19; Opus; `origin/lane-2.602` 6377b0039; nothing in the pipeline changed; the study's numbers, from its scripts on the saved reading of main d1f8983df and its own look at crops; Sean has seen none of it; filed by the manager, shortened -- scripts in this directory on the lane branch)

**Cause.** What may be written is decided by two EXACT catalogs that never consult each other's ink. Words: `direction_lexicon.TERMS`
(about 150 words) plus the Gradus terms library (1,760 terms in five languages, scoped by language) -- a reading one letter off is
refused. Dynamics: the detector's six letter classes (F P M S Z R) spelled into one of 17 dynamics. A word's letters can be spelled
as a dynamic, and a text line can take a dynamic's letter. So his catalog mostly EXISTS; what is missing is a measure of "close" and
a near miss written blue with its candidates.

**Process lesson.** Count the reader's own strings on BOTH plates before calling a confusion one publisher's: `CTESC.` for `cresc.`
comes back nine times on Brahms p1 too, hidden because the system-wide echo already writes those words (Probe W's "Litolff only"
counted losses, not readings).

**The count by what they share (Breitkopf / Litolff).** Words right 37 of 80 / 60 of 95. Not right: truth or scorer spelling 17 / 5
(`a 2`, `più f`, `pesan te`); not a word 14 / 6 (accent, `ten`, trill line); read nearly and refused 1 / 11 (`c7esc.`, `sempre pre`,
`dimtn.`, `CTES&C.`); never shown to the reader 8 / 6 (the player number `1.` x4 has no reader; `a 2` above the system's top staff; a
word crossing a barline; stacked words); read right and filed on another staff 1 / 7 (`Vcl.` / `Basso` / `pesante` between staves);
invented 2 / 6 (`faster` x6 on Litolff p6 bar 168; `A PIZZ.` copies). Dynamics right 87 of 101 / 291 of 343. Not right: letters
miscounted 7 / 25 (the `s` or `z` of `sf` / `fz` not counted 4 / 10; one letter boxed twice 2 / 12; letters merged 1 / 3); another
letter 4 / 4; left open, blue 1 / 7; no box 0 / 8; a text line took the letter 0 / 7; given to another staff 2 / 1. Dynamics of OURS
where he has none 21 / 17: letters of a printed word 5 / 11 (`sempre più`, `pizz.`, `espr.`, `dim.`, `cresc.`); the `f` of `più f`,
which his truth files as one word, 8 / 0; not a letter at all 4 / 2 (a note, a trill, rehearsal `A`, bar number `49`); a real mark his
truth lacks or on the other horn staff 4 / 1; nothing seen 0 / 3.
- One misreading, `faster` (Litolff p6 bar 168), costs 13 rows: admitted by the rule that lets in any word of five letters or more
  from a language OUTSIDE the score's scope, echoed down the system, and it took the real `f` letters with it. On the nine pages
  that rule admitted exactly one word, and it was wrong. The connective `a` lets a note be read as `A` twice, right 0 times.

**Ways forward, each probed outside the pipeline.**
- (a) HIS CATALOG WITH A "CLOSE" BUILT FROM THIS READER'S CONFUSIONS (confusions taken from Litolff p2 only, other pages held out):
  reads 7 of 24 lost Litolff words and 2 more in part, 0 of 12 on Brahms (Brahms's losses are not near misses); changes 0 right;
  reaches 7 of 196 refused readings where he has no word -- 3 real words filed a staff or bar off, 4 inventions (`fine` x2 from the
  tail of `dimin.`, `salt`, `alle a`). With "never four letters or fewer unless another staff read that word at the same place":
  reads 5 (+2 in part), invents 2, both part names whose staff is question 1.
- (b) KIND BY TYPEFACE (stroke thickness): FAILS -- catching 28 of 30 word letters also takes 34% (Litolff) and 42% (Brahms) of
  right dynamic letters.
- (c) TEXT LINES CLAIM THEIR INK FIRST: FAILS -- removes 25 of the 38 dynamics of ours but takes 52 + 24 right dynamics; limited to
  read lines with no dynamic token it still takes 4 + 6 right.
- (d) the page's own exemplars: not probed. (e) a second reading of the same ink: Probe W, worse.
- (f) two specific rules: no word from outside the score's languages (1 wrong, 0 right; worth 13 rows); no lone `a` (2 wrong, 0 right).
- Mozart (third publisher) not run: the small-read lock was held all session.

**First build proposed: (a).** Gate lines: (1) a word read nearly and refused -- Litolff 11 lost / 14 right, Brahms 1 lost / 9 right;
(2) OURS: "the reader saw almost a word the score can print; write it blue with every word it is close to"; never a reach of four
letters or fewer unless another staff read that word at the same place; never a word across a barline; (3) reads 5 (+2 in part),
changes 0 right, invents 2 (placement).

**Two questions for Sean, sheets in `out/print/2602-r1/`:** which staff a part name printed between cello and bass names (his truth
gives `Bassi.` to the cello once from above and once from below); which staff a `pesante` between two staves belongs to (Brahms p4
bar 59 in his truth disagrees with the page fact that expression words keep the upper staff).

**To the ledger:** `1.` has no reader (4); a word crossing a barline (2); `a 2` above the top staff (2); the dynamic letter count
(32 rows -- the largest dynamics group; Probes F2 / F3's blockers stand).
