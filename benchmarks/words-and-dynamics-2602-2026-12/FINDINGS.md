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

## Round 2 (2026-12-19; Opus; `origin/lane-2.602` 565506e21; four switches built OFF; the lane's numbers except where MANAGER; scripts in this directory on the lane branch)

**Cause.** Two of our words were wrong because the lexicon let in a word a Beethoven or Brahms score never prints (`faster`), or kept
an `a` that was really a notehead or the foot of an `f`. One `Basso` went to the staff above because it was placed by where it is
printed, not by what it names. Most lost `cresc.` were read nearly right and thrown away.
**Process lesson.** Read a whole page set against the SAME page set: a slur crossing a page turn and ties into the next page moved
only because the proof read held different pages from the baseline; alone against alone they did not move.

**Built, all OFF, STAGED.**
- `OMR_WORD_NEAR_MISS_CATALOG` (ADJUDICATE, `text._catalog_near_miss_words`; needs 2.588's `OMR_KEEP_REFUSED_WORD_READINGS`): the
  reader saw almost a word the score can print -- it is written blue carrying every word it is close to. Never four letters or fewer
  unless another staff READ that word at that place; never across a barline; never twice over one place. "Close" is this reader's
  own letter confusions, measured on the nine sample pages that are NOT his truth pages: r/t on both publishers (Brahms 11,
  Litolff 2); d/a, o/a, c/e on Brahms only (2 each). Held out on his nine truth pages, words of five letters or more: 29 right, 1
  "invented" (`Biss.` -> `Bassi`, right under his 12-19 fact). Under five letters 4 right, 4 invented -- hence the sibling rule.
- `OMR_NO_WORD_OUTSIDE_SCORE_LANGUAGES` (GATHER, `word_admission.apply`): on the whole sixteen-page sample that admission let in
  ONE word, `faster` (Litolff p6 bar 168), not printed.
- `OMR_NO_LONE_A`: 2 on the sample (`sempre A`, `più a`) and `A PIZZ.` on Brahms p1, none a printed `a`; kept untouched 15 `a 2`,
  9 `poco a poco`, `a r c o`.
- `OMR_BASSO_ON_THE_LOWEST_STAFF` (Sean 12-19): 5 read on the sample -- 3 move onto the staff he gives, 1 was there, 1 has no
  truth, 0 right -> wrong.

**Proof (his truth pages read once with the switches ON), MANAGER'S OWN SCORE of the lane's file against the shared reading of
main d1f8983df:** Litolff p6 -- words wrong -> right 6 (`faster`), unwritten -> right 2, dynamics unwritten -> right 5 (the `f`
letters `faster` had taken; the Oboe `f` stays unread, the Viola stays `ff`); p4 words wrong -> right 1, unwritten -> right 2; p9
word unwritten -> right 1 (Viola 254 `pizz`); pp 2, 8, 10 no word or dynamic moves; nothing right -> wrong in words or dynamics on
Litolff. Brahms p1 (lane's): Violin bar 9 `a pizz` -> `pizz` wrong -> right; Flute and Oboe bar 9 `a pizz` -> `pizz` score as 2
right -> wrong (blue) -- the same two old inventions renamed: the system-wide copy writes `pizz` onto wind staves. The arc moves the
score shows (Litolff p2 Flutes 48 slur, Brahms p4 bar 78 three ties) are the page-set difference (0 alone against alone, lane's).
Fast tier 13,942 passed after 13 registration chores fixed; `staged.check` 246, all ok.

**Mozart (third publisher):** 11 refused readings, 1 within reach (`legro` -> `legato` / `legno`, the tail of `Allegro`; our READ word
stands there, so the rule leaves it).

**Probes D, nothing built, each back to the ledger (2.601):** (i) letter width cannot tell one `f` boxed twice from two (a single
right `f` runs 0.6 to 2.8 page-`f` widths); (ii) ink beside an `f` cannot find the `s` or `z` (55 of 184 sides of a plain `f` have
ink there); (iii) letter gaps cannot tell a word's letter from a dynamic (right dynamic letters are tight too); (iv) the closest
staff for a word between two staves is not clean -- 3 wrong of 10 clear cases, and it fights confirmed facts in 6 of 26 -- so
Sean's hedged 12-19 "closest staff? Maybe?" stays a leaning and is NOT built.

**To the ledger:** the system-wide copy writes `pizz` onto wind staves (page fact 2026-12-12: pizz. / arco are a string staff's
only); the Oboe `f` at Litolff p6 bar 168; one `f` boxed twice needs a per-letter stroke reader; word letters read as dynamics need
line-of-type grouping.

**ROUND 3 (open):** connect the 12-12 fact to the copy (never `pizz` / `arco` on a staff that is not a string staff), then the
landing read on the full page sample.

## Round 3, part 1 (2026-12-19; Sonnet; `origin/lane-2.602-r3` 012a0dd8f; the lane's numbers): pizz. and arco are never copied onto a staff that is not strings; the landing read was refused by the tool
- CAUSE: the 2.303 part-1 copy (`OMR_UNREAD_WORD_SIBLING`, ON since 2026-11-12; STAGED ADJUDICATE `text._unread_line_extras`)
  writes a sibling staff's read word onto a staff's unread text line and never asked whether that staff is a string staff. The
  ink echo (2.588 round 4) already asks. PROCESS LESSON: when a page fact is connected, check EVERY path that can write that mark.
- COUNT on the saved baseline files (not all sixteen gathered records): `pizz` / `arco` read on a staff's own ink -- all on string
  staves, 0 elsewhere; copied -- 8 on string staves (blue), 2 on non-string staves (Brahms p1 bar 9 Flute and Oboe). No unnamed staff.
- BUILT `OMR_COPY_PIZZ_ARCO_ONLY_TO_STRING_STAVES`, OFF (`text._string_word_copied_off_the_strings`): the copy is refused where
  the staff's family is known and is not strings; that line stays UNREAD and marked; never dropped from a string staff, never
  applied to a staff with no name, never another word. The staff's family comes from its name (INK OR BOX: neither -- a name).
- PROOF: Brahms pp 0, 1, 4 all switches ON against an OFF read of the same pages -- p1 and p4 right -> wrong 0, unwritten -> wrong
  0; p1 three words wrong -> right (1 plain, 2 blue). Companion pages against the shared reading's: Brahms p1 right -> wrong 0
  (was 2), Litolff p3 no moves. Fast tier 13,971 passed (one stale generated page regenerated); `staged.check` 246, all ok.
- LANDING READ NOT RUN: `lane_report --baseline shared` refuses a switch that already exists on the baseline's tree unless the
  baseline was made naming it (`OMR_KEEP_REFUSED_WORD_READINGS`, 2.588's recording switch, default OFF). MANAGER: the near miss
  cannot work without the kept readings, so the near-miss switch itself keeps them -- one switch to land, and the lane read no
  longer names the old one. Part 2: that change, then the landing read.

## Round 3, part 2: the landing read (2026-12-19; Sonnet; `origin/lane-2.602-r3` 36a618db2; the read in scratchpad `r2602read`; the lane's numbers except where MANAGER)
- CAUSE of part 1's refusal, and the lesson: the shared baseline refuses any switch that exists on its tree and was not named at its
  OFF value. The near miss needs the kept refused readings, so `OMR_WORD_NEAR_MISS_CATALOG` now keeps them itself
  (`word_near_miss.keep_readings_enabled`, the one definition; `OMR_KEEP_REFUSED_WORD_READINGS` alone works as before). A switch
  that depends on a second switch turns that one on itself -- one idea, one flag.
- THE LANDING READ: five switches ON (`OMR_WORD_NEAR_MISS_CATALOG`, `OMR_NO_WORD_OUTSIDE_SCORE_LANGUAGES`, `OMR_NO_LONE_A`,
  `OMR_BASSO_ON_THE_LOWEST_STAFF`, `OMR_COPY_PIZZ_ARCO_ONLY_TO_STRING_STAVES`), the full frozen page sample from GATHER against the
  shared reading of main d1f8983df (11,300 s, 41 GB peak). Both check pages IDENTICAL to the baseline's (Litolff p2 1,017 marks,
  Brahms p0 515); no stalled reads; judged right -> wrong 0, unwritten -> wrong 0; red bars 82 -> 82, 69 -> 69; every note and rest
  paired and unchanged (5,950 and 6,863). Lane tests 53 pass; `staged.check` 246, ok.
- MANAGER'S OWN SCORE per truth page (the same as the lane's): right -> wrong 0 and unwritten -> wrong 0 for every kind on Litolff
  pp 2, 3, 4, 6, 8, 9, 10 and Brahms pp 1, 4. Words wrong -> right: p4 1, p6 6, Brahms p1 3 (the two Flute/Oboe `pizz` copies gone);
  unwritten -> right: p4 2, p6 2, p9 1. Dynamics unwritten -> right 5 on p6 (the `f` each refused `faster` had covered).
  Nothing else moved: no note, rest, tie or slur.
- WHAT THE FILES SAY (manager's diff of every written word): Litolff `faster` 6 -> 0, `sempre A` -> `sempre`, `Crésc`/`Cresc.` ->
  `cresc` (blue), `bassi` +1 and `assai / bassi` +1 (blue, both candidates carried), `pizz` +1 (blue); Brahms `piu a` -> `piu`,
  `cresc` +3, `arco` +1 (blue). Every near-miss word is written BLUE. Blue marks 969 -> 967 and 509 -> 513; red unchanged.
- NOT JUDGED by any answer of his: 32 word moves on Litolff, 10 on Brahms (pages he has not marked), all of the kinds above.
- MEETS THE GENERAL CRITERIA (DECISIONS 12-14): to land, five switches ON; the fast tier on the merged tree is the landing's gate.

## LANDED 2026-12-19 (main 2c7bef7fe; a fresh Sonnet landing agent; the manager checked the tree)
- Five switches ON by default (unset = ON, `0` = OFF). Merge of `lane-2.602-r3` had no conflicts. Fast tier on the merged tree
  13,972 passed, 2 failed (the flags-doc default column; the stale data-flow page) -- fixed, five test files re-run (72 pass), the
  whole tier not run again. `staged.check` 246, ok (247 until three comments still saying OFF were corrected).
- One change beyond the five: `OMR_WORD_INK_ECHO_ALL_WORDS` (already ON) now reads its value the way ON switches do
  (`test_flag_default_direction`); only an empty or mistyped value behaves differently.
- TO THE LEDGER (2.601), not another round: letter width, s/z ink and letter gaps as near-miss witnesses (all failed in round 2);
  the closest-staff prior (3 wrong of 10; Sean's "Maybe?"); short words under five letters; `1.` has no reader; a word crossing a
  barline; `a 2` above the top staff; the Oboe `f` at Litolff p6 bar 168; one `f` boxed twice.
