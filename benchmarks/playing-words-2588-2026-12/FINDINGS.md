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

## Round 3 (2026-12-17/18; `origin/lane-2.588-r3` ed65906a7; new switch `OMR_WORD_INK_ECHO`, default OFF; the lane's numbers, filed by the manager, who ran the lane's 12 tests and checked the `più` case himself)
**Cause.** The reader reads one word per staff and the lexicon refuses a word whose letters came back garbled
(`CTESC.`, `Crese:`, `pruf`), even when the same printed word was read cleanly a few staves away in the same bar;
in about half the lost cases nothing was boxed as a word on that staff at all (a word across a staff line, a word
touching beams or heads).

**Process lessons.** A copy is only as good as its source (the echo spreads a misread as faithfully as a read). A
dry run that matched words on their first three letters passed a case the scorer fails: score a dry run with the
scorer's own match.

**Proof of reach.** (1) One situation, from the record: a word lost on one staff while the same word was READ on
another staff of the system in the same bar (tempo words, part names and readings carrying a dynamic left out).
Brahms p1 + p4: 25 of 52 lost, 24 of 28 right. Litolff pp 2, 4, 6, 8, 9, 10: 24 of 46 lost, 39 of 47 right.
(2) The rule: *a word printed up and down a system at one place is the same word on every staff where its letters
stand at that place; written blue. Never over blank paper or other ink, never a barline, never where two read
words fit, never on a staff that already read a word there.* Sean's 12-16 ruling covers dynamic words; its reach
to `arco`, `espr.` is put to him on one sheet (`out/print/2588-r3/same_word_up_and_down_the_system.png`, 12 tiles,
six lost and six right). (3) Dry run: wrote 21, changed 0 right, invented 0 in empty bars; in the pipeline 19 lost
words right in blue, right->wrong 0, none where his bar has none, 3 unwritten->wrong (Brahms p4 bar 63, `più`).

**The three `più` (the manager's check).** Scoring main's own saved read on that bar, with no echo: Bassoon, both
Violins and Viola already score `word wrong: truth piu-f, got piu` PLUS `dynamic wrong: truth none, got f`; the
Clarinet's `piuf` is wrong on spelling alone. His `piu-f` is one phrase in the truth and a word plus a dynamic in
our file. The echo's three copies write what is printed. Sent to the bar-truth session (the scorer is its tool);
not the echo's fault.

**Built** (STAGED GATHER + ADJUDICATE, OFF): `word_near_miss.ink_echoes` and helpers, `gather._word_ink_echoes`,
`adjudicators/text._ink_echo_words`. Place: the read word's own ink with staff-line rows and barline columns left
out; text: the other staff's reading; staff: its own lines; bar: its own spans. No value from a box. Likeness floor
0.80 (measured on these pages: a cut-off, may only narrow -- written blue). Control: real Litolff p6 pixels (finds
the lost Contrabass word, refuses Trumpet and Timpani, blank paper, a solid block, a barline -- a barline alone
had scored 1.0 on five staves before its guard).

**The two round-2 switches, per page (lost words now right, blue):** refused readings + near-miss sibling 10 right,
1 junk (Litolff p8 Clarinet 218 `sempre a`, copied from a wrong reading); the echo 19 right; both together 22.

**Third publisher** (Dvorak 8, Novello, saved record): 29 of 34 echoes re-find words already read; writes nothing new.

**`faster`, six times at Litolff p6 bar 168** (live on main): an `f` and four beamed notes read as a word by the
line-retry reader, admitted by the lexicon as an English tempo word, then copied blue to five staves by the
default-ON unread-word-sibling rule (2.303 part 1).

**Leftovers, to the ledger (2.601):** part names above their own staff (Litolff, about 8); the player number `1`
(Brahms, 4; no reader); `a2` read `a 2` (Brahms p4, about 9 -- a scorer spelling?); `sempre più` near-misses
(Litolff p8, 8); accents in his word list (not this reader's words).

**Sent back (round 3b, to its landing):** the dry run with the scorer's match; the sibling copy behind the echo's
ink test or left OFF; a dry run of that ink test on the 2.303 copy (`faster`); the full page sample once.
**Not checked:** the whole movement; Brahms pages beyond 1 and 4; no page gathered again (echoes recomputed from
the page images and injected).

## Round 3b (2026-12-18; `origin/lane-2.588-r3` 062380600; all switches OFF; the lane's numbers, filed by the manager)
**Cause.** The one check that stops a copied word landing where the print has none is the INK TEST: the word is
accepted only where its own letters are found again on the target staff's ink at that place. Two copy rules lacked
it: the near-miss copy (`OMR_WORD_NEAR_MISS_SIBLING`, OFF) and the unread-word-sibling copy of 2.303
(`OMR_UNREAD_WORD_SIBLING`, default ON) -- which is how `faster` spread to five staves on Litolff p6 bar 168 and
`a pizz` to two on Brahms p1 bar 9.

**Process lesson.** A dry run uses the scorer's own word match (round 3's prefix match counted `piu` right).

- **The near-miss copy behind the ink test** (`word_near_miss.ink_confirms`): refuses Litolff p8 Clarinet 218
  `sempre a`; keeps 7 of its 10 right copies (lost: Litolff p2 bar 18 Trumpets and Cello & Bass, one on p10). The
  echo alone writes those 7, so the sibling switch adds nothing net and STAYS OFF; the echo is the one to land.
- **Dry run with the scorer's spelling** (`bar_truth.canon`): 24 written, 0 right changed, 0 invented. Brahms p1 +
  p4: 3 dynamic words, 5 `arco`, 1 `espr`, plus 3 `più` right only under the lane's own phrase helper (the staves
  hold `più` and an UNNAMED dynamic, not `f`; a strict helper counts 0 of the 3). Litolff six pages: 11 dynamic
  words, 1 `pizz` (3 of the 12 on Cello staves the export holds out entirely).
- **In the pipeline** (re-adjudicated, echoes injected; words only): echo Brahms p1 +8, p4 +1 (+3 `più`), Litolff
  p2 +5, p6 +3, p8 0, p10 0; no word right->wrong in any arm.
- **The ink test on 2.303's copies, a dry run, nothing built:** refuses all 5 `faster` and both `a pizz`; no other
  2.303 copy exists on the 8 truth pages: wrong refused 7, right kept 0, right lost 0.
- `word_near_miss.py` registered in reach; the echo's staff key renamed `staff_on_page` (its old name made two known
  gaps of the wiring check look closed). `staged.check` TOTAL 246, status ok (the lane's line).

**Manager (OURS):** the ink test on the 2.303 copy passes the gate's dry run on both publishers (7 wrong refused, 0
right touched) -- sent back to be built OFF. The full sample: echoes recomputed from the page images and injected
into the 20261213-night slices, `--from adjudicate`, all sixteen pages, PLUS one real two-page gather to show the
injected echoes equal the gathered ones. The reach beyond dynamic words waits on Sean's answer to the sheet.

## Round 3c (2026-12-18; `origin/lane-2.588-r3` 960c22c7f; the lane's numbers; the manager read `data/r3c-read-2026-12-18/{report.txt,unjudged.txt}` and ran `staged.check` on the branch at round 3b: ok)
**Cause and lesson.** A copy rule that trusts a reading or a place alone carries a misread to every staff of the
system (`faster`, `a pizz`). And a refusal rule's KEPT side must come from a real printed case before its cut is
chosen: the one right 2.303 copy on the sample outside the truth pages (Brahms p14 Violin I `dolce sempre`) is lost
by the ink test, and that showed only in a print check of the replay's unjudged changes, not in his judged answers.

- **Built, all OFF:** the echo's reach is one constant, `word_near_miss.ECHO_ALL_PLAYING_WORDS` (False: dynamic words
  only -- cresc., dim., più, sempre, meno, poco and the like, the part his 12-16 ruling covers; True: every playing
  word). `OMR_COPIED_WORD_FOUND_ON_ITS_STAFF`: a 2.303 copy must be found again on the staff's own ink (confirmation
  floor 0.60, set by its one right case, Litolff p7 Flute bar 175 `più`, likeness 0.76). GATHER records echoes for
  every READ word.
- **(a) A real gather against the injection** (Litolff p6, Brahms p4, echo ON, `--workers 1`): the echo rows the
  gather files and the rows the injection computes are identical -- 44 of 44 and 77 of 77 (word, staff, bar, box,
  score).
- **(b) The sixteen sample pages**, echoes injected into the 20261213-night slices, `lane_report --from adjudicate
  --replay-gathered --flag OMR_WORD_INK_ECHO --flag OMR_COPIED_WORD_FOUND_ON_ITS_STAFF`: Litolff `dynamics +1 |
  words +17 -5`, red bars 81 -> 81; Brahms `words +9 -1`, red bars 69 -> 69; notes not written unchanged on both;
  judged right->wrong 0, unwritten->wrong 0. Bar truth, words: Litolff six pages wrong->right 5 (the `faster` copies
  refused), unwritten->right 10, wrong 0; Brahms p4 unwritten->right 1, unwritten->wrong 3 = `più` on Flute, Oboe,
  Contrabass bar 63, printed (`piu-f` in his truth), blue; the tool prints BAR TRUTH CHECK FAILS on those three.
- **By switch.** The echo wrote only dynamic words: Litolff +12 (all cresc., pp 2, 4, 6, 9, 11), Brahms +8 (3 `più`
  p4; Cresc. p4, p5; dim., Cresc., dim. p12). The lane looked at the five gains no truth page covers: printed
  (Brahms p5 `Cresc` starts at the right edge of its bar -- its bar is borderline). The 2.303 ink test: 5 `faster`
  refused (right), 1 `dolce sempre` refused (WRONG: it is printed).

**Manager (OURS):** the echo for dynamic words lands ON once the lane accounts for Litolff's one gained dynamic by
place; the three `più` are right by his own truth and written blue (general criteria: nothing unwritten->wrong
written plain); the scorer's phrase is with the bar-truth session. The 2.303 ink test and the near-miss sibling stay
OFF. To the ledger: `faster` (line-retry reader + lexicon), `dolce sempre` (a witness far from its copy), and the
round-3 leftovers.

### Round 3c, the accounting before the landing (2026-12-18; the lane's, from the replay's two written files)
- Litolff's `dynamics +1` is the ECHO's: `dimin`, blue, p8 system 0 Cello bar index 4 (file bar 109), witness the
  READ `dimin` on staff 5 of that bar, likeness 0.927; printed under the Cello staff (the lane's look). The export
  carries it as `<other-dynamics>`, so the file line counts it as a dynamic.
- The echo's part by place: Litolff 12 `cresc.` (p2 Horns, Violin I, Viola bar 18; p2 Violin II, Cello & Bass bar
  34; p4 Bassoon; p6 Oboe 167; p6 Viola, Contrabass 166; p9 Cello; p11 Violin II, Contrabass) + the `dimin`;
  Brahms 8 (3 `più` p4 bar 63 Flute, Oboe, Contrabass; p4 Contrabass 72 `Cresc.`; p5 Timpani `Cresc`; p12 Flute
  `dim.`, `Cresc.`, Viola `dim.`). The echo only adds. Every other difference is one of the six 2.303 refusals
  (`copy_not_on_this_staffs_ink`: `faster` x5, `dolce sempre` x1), each leaving red unread text at its place.
- Brahms p5 Timpani `Cresc`: written in the same bar as its witness (staff 5, bar index 2). The witness itself may be
  filed a bar early (the word starts 6 px left of the barline) -- the word reader's bar, to the ledger.
- Sent to land: `OMR_WORD_INK_ECHO` ON, dynamic words only (`brief_land_2588_echo.md`).

## Round 4 (2026-12-18; `lane-2.588-r4`; new switch `OMR_WORD_INK_ECHO_ALL_WORDS`, default OFF; the lane's numbers)
**Cause.** A playing word lost on one staff and read on a sibling is lost because the word reader reads one word per staff and the lexicon refuses a garbled or unboxed reading; the closer look (ink echo, GATHER) is what finds it again, and since round 3c it was held to dynamic words only because Sean had not been asked. He was (2026-12-18, "yes any word"). **Lesson:** two page gathers of the same page under machine load are not the same read (Litolff p8 ON gathered with an OCR timeout and differed in pitches, red bars and the instrument names); the switch is ADJUDICATE-only, so both arms are re-adjudicated from ONE gathered record (the re-adjudicated OFF arm equals the gathered OFF file byte for byte on Brahms p1 and Litolff p8).
**Which mechanism wrote the earlier wrong copies:** `faster` x5 and `a pizz` x2 were the 2.303 unread-word-sibling copy (`OMR_UNREAD_WORD_SIBLING`, STAGED ADJUDICATE, default ON), not the echo; the echo skips tempo words and readings with a dynamic. `dolce sempre` was refused by the 2.303 ink test (`OMR_COPIED_WORD_FOUND_ON_ITS_STAFF`, OFF). The new switch touches only `_ink_echo_words`; it cannot write any of them.
**Built.** The echo may write any playing word read on a sibling; for the words the switch adds: never `pizz.`/`arco` unless the target staff is KNOWN to be strings, never a technique word of another family (`_held_back`), never where a detected notehead/flag/rest/accidental covers a quarter of the place. Place, extent and letters are ink (the read word's own bitmap matched at >= 0.80 on both sides); the claimed-glyph test and the family are boxes/verdicts. Weakness named: the ink test is a bitmap likeness, as strong as the word is long.
**Small pages, re-adjudicated from one gather (words only).** Brahms p1: +6 words, all blue, all right by his truth (arco Violin I and II bar 11, Viola, Cello, Violin II bar 15; espr Viola bar 11), right->wrong 0, unwritten->wrong 0. Litolff p8: nothing moved. Litolff p9: nothing moved (bar 254 `Pizz`, 0.849 on the Cello staff, printed in his truth; the page gathered alone names none of its string staves, so the string rule abstains).
**Full-sample replays and landing (2026-12-18; filed by the manager).** Both halves re-adjudicated from the shared reading's gathered
record (6937ae882), switch off against on. FIRST replay (68 min, peak 18.7 GB): words only moved, but the ON file LOST two landed
`cresc.` on Litolff p11 bar 231 (Violin II, Contrabass) -- a cut-short read `Cres` is not "dynamic" by prefix, the switch admitted it, it
echoed onto the place of `cresc.` and "two different words fit" dropped both. Fix: a group of words only the switch adds is never a rival
of a dynamic word (the switch can only add); test from the real p11 rows. The replay also showed a fault in the LANDED echo: with
spellings tied, `max(set(texts), key=texts.count)` picked by hash order (`CRESC.` one process, `Crésc.` the next). Fix: most staves,
then the sibling whose ink matched this staff best, then the staff above; test from the real p6 bar-100 rows under six hash seeds.
SECOND replay (60 min, peak 22.8 GB): words only; Litolff +1 (`Pizz` p9 Cello bar 153, right by his bar truth), Brahms +2 (`pizz.` p25
Violin II bar 137; `cres` p8 Contrabass bar 69 -- neither on a truth page), nothing lost, the p11 pair back; red bars 82->82 and
69->69; judged right->wrong 0; `BAR TRUTH CHECK: right->wrong 0, unwritten->wrong 0 (scored: litolff p2,4,6,8,9,10; brahms p4; NOT SEEN:
litolff p3; brahms p1)` -- the manager's own `bar_truth compare` per truth page agrees (the scorer prints "HIDDEN 1" for the blue `Pizz`:
a scorer label, passed to the truth session). Four blue `cresc.` spellings differ from the shared reading's file because of the
repeatable pick (Litolff Cello bar 18, Horn bar 18, Contrabass bar 100; Brahms Contrabass bar 21). LANDED default ON, main 38716c2a6.
TO THE LEDGER (text reader, not this lane): cut-short readings echoed as read -- `Cres` Litolff p9 system 1 staff 2 bar 5 and p11 system
1 staff 8 bar 11; `cres` Brahms p8 system 1 staves 6 and 7 bar 10. Never completed to `cresc.` (that would supply letters nobody read).
