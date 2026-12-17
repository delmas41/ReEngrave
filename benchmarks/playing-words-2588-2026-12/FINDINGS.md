# 2.588 -- playing words printed and never written: round 1, trace, count, one fix built OFF (2026-12-16)

Lane `origin/lane-2.588` fed0633a5 (Sonnet, 18 minutes). The lane's numbers; filed by the manager. The manager
looked at the Brahms bar 11 crops only.

## Cause
The lost words were mostly SEEN AND THEN DISCARDED. On Litolff p2 the text reader read the lost `cresc.` as
`CTESC.` (three readings each), `Cresce.`, `crest'`; the Cello's "Basso p cresc." as "Bassop cresc."; the Trumpets'
"p cresc." as "Pp crese,". The lexicon refused each string, `read_directions` keeps refused strings only as a
page-level count, and the bar gets no mark. The Litolff typeface's old-style `r` makes the misreadings; the lexicon
is not the weak point.

## Process lesson
The reader's own string is the evidence we threw away. Record each candidate's reading beside its refusal, then
judge the refusal against it.

## The 24 lost items, by what they share
1. BOXED, READ GARBLED, REFUSED BY THE LEXICON, 10: Litolff `cresc.` on Trumpets, Violin I, Viola, Cello & Bass at
   bar 18 and Violin I, Violin II, Cello & Bass at bar 34, plus `basso`. Clean print, each under its own staff.
2. NEVER BOXED, THE WORD'S INK TOUCHES OTHER INK, 7: Litolff Horns 18 ("p cresc. f" against the beam), Brahms Viola
   11 `espr.` (under slurs and a hairpin), Viola 15 `arco`, Viola 16 `cresc.` (boxed, unreadable), and the player
   numbers (also group 4).
3. STACKED WORDS MERGED OR FILED ON THE WRONG STAFF, 3: Brahms bar 11 `espr.` over `arco` boxed as one candidate and
   read `espr.` only; Violin I's `arco` above the staff boxed, unread; Violin 15 `arco` filed on the upper staff.
4. NO READER, 5: the player number `1.` (4; the lexicon's `_prepare` refuses any digit) and Litolff p3 Horns `a2`.
5. WRONG TEXT WRITTEN, 3: Brahms Violin 9 `pizz` written "A PIZZ." (the flag of the note before read as "A");
   Flute 9 and Oboe 9 get a blue "A PIZZ." because one printed `p` is boxed three times and 2.303 part 1 counts
   three letters of an unread line -- against the page fact "pizz. and arco name only a STRING staff".

## Sean's closer look (DECISIONS 2026-12-16), counted
A read of the same word on another staff of the same system in the same bar exists for 15 of the 24 (the 8 Litolff
`cresc.`, Brahms `arco` 4, `espr` 2, Viola 16 `cresc.`). The refused strings are within one letter of the sibling's
word for 8 of 10 boxed ones; junk windows (`wee`, `Tt`, `ff`) are at least two letters away. 2.303 part 1 did not
catch them because it starts from two or more detector dynamic-letter boxes inside a refused line, and a plain word
carries none. Places the look would be sent where nothing is printed: about 5 on Litolff bar 34 (Brahms not counted).

## Built OFF
`OMR_UNREAD_LINE_PRINTED_LETTERS` (`adjudicators/text.py`): an unread text line counts printed letters, not
detector boxes. On the real Brahms rows OFF writes "A PIZZ." (blue) on Flute 9 and Oboe 9, ON writes none; the
violins' read word stays; the printed `p` on those wind staves is released for the dynamics reader. 17 + 5 tests
pass. Not measured by the shared commands in round 1.

## Open, to Sean
Brahms p1 bar 11: `espr.` is printed three times (under 1.Viol., 2.Viol., Br.), `arco` four times; his bars have
`espr.` on the Cello too. Tile `out/print/questions-1216/brahms_p1_bar11_espr_arco.png`.

## Round 2 (2026-12-16; the lane's numbers; `origin/lane-2.588`; flags all default OFF)
BUILT: `OMR_KEEP_REFUSED_WORD_READINGS` (records what a refused word candidate was read as; changes nothing
written) and `OMR_WORD_NEAR_MISS_SIBLING` (a refused reading one letter off a word READ on another staff of the
same system is written GUESSED, blue, with its candidates; never from neighbour ink alone, never when two siblings
fit, five letters or more, never over a note's flag or head, arco / pizz. only on a string staff);
`OMR_UNREAD_LINE_PRINTED_LETTERS` kept as a third arm.
BOTH SIDES ON THE REAL ROWS (Litolff p2, 26 refused candidates with readings): 5 become `cresc.`, all 5 lost truth
words (Trumpets 18, Violin I 18, Cello & Bass 18, Violin II 34, Cello & Bass 34); 0 junk becomes a word. 38 tests
pass (2.303's unedited); `staged.check` 246.
SMALL GATHER (Litolff pp 2-3, Brahms p1), `bar_truth compare` OFF against the sibling rule + keep-readings:
Litolff p2 `mark:word unwritten->right 5 (HIDDEN 5)`, right->wrong 0, unwritten->wrong 0; p3 no change; words
written 66 -> 71, red 108 unchanged, blue 186 -> 191; judged totals identical. Brahms p1: right->wrong 1 (Flute 9
`f` -> `fp`) and a blue "A PIZZ." lost -- BUT the same two changes appear when the ON gathered record is
re-adjudicated with ALL flags off, and do not appear when the OFF gathered record is re-adjudicated with
printed-letters ON. So they are a difference BETWEEN TWO GATHERS OF THE SAME PAGE, not any flag's doing; which
gathered row differs was not traced. (2.590's "printed-letters turns Flute 9 `f` into `fp`" is the same compare
line and is not reproduced as that flag's effect here.)
LESSON (the lane): two gathers of one page differ on their own; tell arms apart by re-adjudicating ONE saved
record, never by comparing two gathers.
STILL MISSING: Litolff Viola 18 (read "Ts"), Violin I 34 (not caught, reason not found), Horns 18 (never boxed);
no real Brahms `cresc.` string tested; the player number, `a2`, never-boxed words, the stacked `espr.` / `arco`.
MANAGER (OURS): the sibling rule is clean where it acts (5 hidden words right, nothing wrong) and is a landing
candidate; not landed -- held behind the fault found in the 2.568 + 2.581 landing the same evening.
