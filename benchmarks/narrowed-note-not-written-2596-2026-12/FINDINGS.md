# 2.596 -- the narrowed note that is not written: A STUDY, no build

Written here by the manager from the lane's returned report (a hook refuses the lane's own write of this file);
the numbers and the print look are the lane's, not Sean's. Scripts and data: `origin/lane-2.596` 5a823bef9,
`benchmarks/narrowed-note-not-written-2596-2026-12/{measure,data}/`; sheet `out/print/2596-r1/`.

## Round 1 (2026-12-17, Opus): THE STOP RULE FIRED -- 10 notes on his three pages; the "largest red-bar reason" is a counter's word, not a population
STAGED, ADJUDICATE..EXPORT on the saved page records of Litolff p2, p3 and Brahms p1 (2.594's), no gather.
Control: red bars 17 / 9 and blue 182 / 114 reproduce the 2.594 landing.
CAUSE: `value_narrowed` is mostly NOT a note left open. `red_bar_reasons.first_loss` calls `_narrowed` over EVERY
box in the bar (line 153) -- boxes refused as heads and boxes another staff owns included, and those always
have an open length. On his pages 4 of the 10 bars so labelled hold a real held-back note; on the frozen sample
Litolff 17 of 60, Brahms 13 of 47. Today's readers (2.568 and others) have already shrunk the real population:
three of 2.563's notes are now right.
PROCESS LESSON: we size a ruling by a counter's reason word and never check the word against the bar. And a
ruling is a DECISIONS line with no built / landed state and no trigger when its blocker clears: 2.279 stayed
held after claim wiring landed, and 2.459, 2.560 and 2.568 chased "why narrowed" under an inflated count. The bar
exception "the longer when it fills" (CLAUDE.md section 4, Sean 2026-10-17) is ruled and not built either:
`collapse_narrowed_by_bar` keeps only the lone-event rule.
THE MANAGER'S OWN (OURS): I told Sean "about 61 Litolff and 48 Brahms red bars" from that word before checking
it -- the fourth count this week quoted off a label. The study cost 13 minutes and stopped itself as briefed.

A. HIS THREE PAGES: 13 heads held back for value; 10 are notes he prints (Litolff 6, Brahms 4); 3 are not lost
   notes (2 Brahms Cello 8 duplicate boxes of notes written right; Flute 12 "A4", no note there).
     his value among the candidates               9 of 9 with candidates
     his value listed first                       7 of 9
     the 11-09 ruling's pick (r3 `pick_by_shape`)  right 6, wrong 3
     with r3's bar veto                            blue right 6 / blue wrong 1 / red at its pitch 2
     (a) one event fills the bar                   1 (Clarinets 53): length right, pitch wrong (G5 for F5)
     (b) others decided, the longer that fills     4 of 4 right; every other note of those bars right by his truth
     (c) either of two that fills (Sean 12-09)     6 of 6 right; every other note right
     the file today                                8 gone in a marked bar, 1 a missing chord member in a marked
                                                   bar, 1 written as a rest; 9 RIGHT PITCHES thrown away
   Against 2.563's ledger: 2.568 fixed three (Horns 48, Viola 38, Brahms Flute 12 E-flat5); five are new here
   (Cello & Bass 19, Violin I 52, Clarinets 53 -- 2.563 had them given to another staff -- Brahms Oboe 9 G5, B4).
   r3's FIVE FAILURE KINDS TODAY: not a note 1 (Brahms Flute 12, a whole-note box on beam ink); missed dot 0 (the
   opposite once: Horns 59 takes a false dot because a tie goes to the longer value -- the lane's look: the period
   of "a 2."); halves read as a quarter 0; an eighth read as a quarter 2 (Violin I 35, Timpani 8, beamed eighths;
   the veto blocks both); hollow head read black 1 (Clarinets 53, also a step off; no candidate, red).
B. THE FROZEN SAMPLE, size only (the reason word counted on 2.593's saved sample files of 12-17):
                                         Litolff 60 bars     Brahms 47 bars
     a note of its own held back         21 notes, 17 bars   16 notes, 13 bars
     only another staff's box            19                  17
     only a box refused as a head        20                  14
     an open-length rest                  1                   1
     none of these                        3                   2
   Litolff candidates {quarter, eighth} 15, all `beams_ambiguous`; Brahms mostly dotted values (`flag_ink_unread`
   8, dot readers 6). ESTIMATE, WEAK (n=9): about 25 notes back in blue, about 4 wrong blue values, about 8 red.
THE LANE'S RECOMMENDATION: too few cases to decide the 11-09 ruling. (1) Fix the counter: a bar is "length left
open" only when a note it OWNS had its length left open. (2) Build the ruled bar exception with its 12-09
widening: where every other note in the bar is read, and this note could be one of two lengths of which exactly
one fills the bar, write that one blue; never where any other note of the bar is unread or guessed; never a
length the note's own marks do not offer; never move a note that is read. (3) Revive "first candidate blue" only
with r3's veto and chord-mate nevers, and never the longer on a tie that comes only from a dot nobody placed.
NOT VERIFIED (the lane's): the veto and exceptions are r3's logic copied in a script, not the built rule; r4's
nevers not simulated; truth matched by pitch and x in the bar; population B cannot see chord-vote losses; the
bar exceptions not run on B; population A's notes taken from boxes, ink looked at only for the 5 sheet tiles.
THE MANAGER'S CHECK: `red_bar_reasons.py` line 153 does call `_narrowed` over every head and rest box of the bar;
the branch is pushed. The numbers were not re-run.
