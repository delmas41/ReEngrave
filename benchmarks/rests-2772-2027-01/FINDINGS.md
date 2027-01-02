# PROBE EO (ROADMAP 2.772): the rests scored wrong -- 296 Brahms, 446 Litolff (2027-01-01)

Read-only, STAGED, nothing built. Input: the ON arm of the 01-01 landing read (`library/_manager-reads-0101/landing/`). Every one of the 742 wrong
rests was placed, no sample. Scratch scripts: `library/_manager-reads-0101/probeEO/`. Crops: `out/print/rests-0101/`. Crop looks are OURS, not Sean's.

**CAUSE: 720 of the 742 are one thing. Ten of the fourteen pages were read without the page that prints the meter. With no meter in force, every
whole-bar rest is written as a plain whole rest of 4 quarter-beats instead of "rest for the bar"; his bar holds 3 (Brahms) or 2 (Litolff).**
**PROCESS LESSON: it was already known. The 12-29 recount set the same rows apart as "M1, 744 rows" (branch `recount-2026-12-29`), Probe EA
(2.729, branch `probe-EA`) wrote that a page read without its meter must not be counted for rests, and the re-read opened for it (2.731) was stopped
on 12-29. Neither text is on main and the landing score carries no such line, so the rows came back as a finding. The landing score should say per page whether a meter was in force.**

## What the scorer does (`bar_truth.py`, read not inferred)

- `_items_of`: a rest is (beat, length), pooled over the bar's voices; two players' identical rests count once. Height on the staff and voice are not compared.
- A whole-bar rest has the length `bar` in his text (`R`) and in our file only where it says `<rest measure="yes"/>`. Anything else is its `<type>` in quarters.
- `score_bar`: his rest takes the FIRST of our rests at the same beat; right if the lengths agree, else wrong; a note at that beat = wrong; nothing = unread.
- The same silence divided differently is not recognised as equal. No row in the 742 is that case.
- `hidden` = written plain in a bar with no red mark. It says nothing about the rest itself.
- The cmp `rows` list omits unchanged right/unread items; the full item list was rebuilt with `score_file` on the ON files. It reproduces 1591/296/25 and 786/446/54.

## The 742 by first cause

| cause | Brahms | Litolff | the music in our file |
|---|---|---|---|
| A. whole-bar rest, no meter in force | 281 | 439 | right sign, right place, wrong length |
| B. a printed eighth rest not written (or written as a note) | 4 | 5 | wrong |
| C. two players on one staff written as one line | 4 | 0 | wrong |
| D. a note before it has a wrong length, is false or is unread, so the rest's beat slides | 4 | 0 | wrong |
| E. the scorer pairs his rest with the other player's rest at that beat | 1 | 1 | the row is the scorer's |
| F. one rest boxed in two halves, written twice | 1 | 0 | wrong |
| G. the next staff's notes written in a resting bar | 1 | 0 | wrong |
| H. an eighth rest given a dot by a speck | 0 | 1 | wrong |
| total | 296 | 446 | |

Not placed: 0.

- **A** (by page): Brahms p4 72, p5 40, p14 58, p19 41, p25 70; Litolff p5 67, p7 193, p8 107, p9 72. Examples: Brahms p4 Horn 67 beat 0, p14 Trumpet 272, p25 Trumpet 475;
  Litolff p5 Flute 161 (second player), p7 Viola 209, p9 Timpani 277: his `R`, ours `<type>whole</type>`, 4 quarters, no `measure="yes"`.
- **B**: Brahms p5 Contrabass 89 beat 1, p14 Viola 273 beat 1, p25 Contrabass 475 beat 2, p5 Horn 84 beat 1 (the rest's knob kept as a blue C5);
  Litolff p1 Flutes 18, p1 Violin I 25, p3 Horn 111, p5 Clarinet 163 (all beat 0), p5 Oboe 159 beat 0.5.
- **C**: Brahms p4 Horn 68 beat 1, p8 Clarinet 145 beat 1.5, p8 Bassoon 139 beat 1, p25 Bassoon 477 beat 2.
- **D**: Brahms p14 Bassoon 277 (a sharp read as two heads), p19 Violin 352 (high note unread), p19 Violin 359 (quarter written an eighth), p25 Cello 485 (eighth written a quarter).
- **E**: Brahms p8 Clarinet 142 (our quarter rest is right; the real loss is the upper player's whole rest, unread); Litolff p5 Clarinet 163, second row (the whole rest is there).
- **F** Brahms p4 Horn 75. **G** Brahms p19 Timpani 351. **H** Litolff p8 Trumpet 250 (2.721 `rest_dot`, built OFF).

## Where A is born

- ADJUDICATE `adjudicate_meter` abstains on all 34 systems of the meterless slices: `bars_name_a_length_without_a_form`. EVALUATE `size_measure_rest` returns
  nothing without a meter, so EXPORT writes the 4.0 default with `measure="yes"` withheld.
- The four pages read from the page that prints the meter: 401 of 401 of his whole-bar rests right. The ten others: 0 right of the 722 where we wrote a rest at that beat.
- **The bars had already named the bar's length on every one of the 34 systems**, and every length is the true one (Brahms 3, Litolff 2; 1 dissenting bar in all, Litolff p6).
  Only the form (3/4, 6/8 or 12/16) is unknown. `size_measure_rest` does not read that length.

## Proof, with controls that can fail

1. **Same pages, meter loaded (Brahms).** The 12-26 movement gather exported 12-31 (`l2745/x.bra1226.on.traced.musicxml`): of the 113 `4.0` rows on p4 and p5, 112 are right there.
   The one that stays is Horn 75 (cause F). Its p8, p14, p19, p25 could not be used: most of his bars there score as unread in that file; why was not traced.
2. **Same pages, meter loaded (Litolff).** The recount of 12-29 read p1, p2, p3 with no meter: M1 = 120 + 121 + 42 = 283 rests wrong. Today's read holds page 0: none wrong for this cause. (Its figures, not re-run.)
3. **Scratch re-score** (`rescore.py`: a whole rest alone in its voice, in a file with no `<time>`, counts as his `R`; the scorer itself untouched).
   One page each: Brahms p14 58 flip to right, Litolff p9 72. All pages: 281 and 439. None of the other 22 flips; Horn 75 stays wrong (two rests in one line);
   notes, values and extras unchanged.
4. **Truth shifted one bar**: rests wrong or unread rise to 936 and 594, so the bars are lined up. No system or staff is off by a bar.

## The rests figure

- As scored: Brahms 1591/1912 = 83.2%, Litolff 786/1286 = 61.1%.
- Scorer-only rows (E) corrected: +1 each. That is all the scorer owes.
- A also set right: Brahms 1873/1912 = **98.0%**, Litolff 1226/1286 = **95.3%**. This is a projection, not a read.
- 42 of Litolff's 54 unread rests are p8's five string staves (Violin I to Bass, first system): `instrument` abstained `no_evidence`. The recount tied this (M2) to the page with the names not being loaded.
  Without those 42: 1226/1244 = 98.6%.

## Are the right ones right by accident?

- For cause A, no: all 401 right whole-bar rests are "rest for the bar" in the file, and none came from the 4-beat default.
- The scorer cannot see a right rest given to the wrong player. 66 right rests stand in a bar with some other error (56 / 10); not checked one by one. 33 right rests are blue guesses (15 / 18).

## The extras (54 and 44)

Mostly notes: 74 of 98. Rests are 17 (Brahms) and 7 (Litolff). Cause A by itself makes no extra. Nineteen of the 24 extra rests are two players written in one line or beats sliding in such a bar
(Brahms p8 alone 7); the no-meter link for those is Probe EA's (82 of its 105). Read with the meter, 12 of the 19 extras on Brahms p4 and p5 go, among them both at Horn 68;
that older file has 11 others of its own, so the totals (19, 18) are not comparable.

## Theories tested and dropped

- Litolff's quarter rest read as an eighth: no. 369 quarter rests right; no quarter rest was written as an eighth in any wrong row.
- Dotted rests spelled two ways: no row. Whole and half rests confused: no row. Repeat or multi-bar signs: no row. Padding rests in unread bars: no wrong row (they are written invisible).

## What is left to fix

1. **Cause A. First the test, not the reader**: read each answered page with its movement's first page (2.731's design), and print "no meter in force" beside any page that lacks it.
   A possible small connection (ours, not put to Sean): *"A whole rest alone in its line is the whole bar, and the bar is as long as the other bars on that system say.
   Never where the bars disagree, never beside notes of the same player, and never write a time signature from it."*
   Dry run: 720 rows, all to the true length, 0 right rests changed. **In a real run from page one its reach is close to nothing**: the one movement file checked has 790 whole-bar rests and 6 plain whole rests. Not a lane on this evidence.
2. **Cause B, 9 wrong rests, several reasons.** Only one repeats: *two eighth rests side by side, and a box drawn over both makes us drop one of them.*
   Five bars, all Brahms (Contrabass 89 wrong; Cello 90, Contrabass 90, Timpani 79, Violin 474 unread); Litolff 0. Rule in `family_precision` (`rest_is_a_duplicate_box`, box overlap):
   *"Two rests standing apart are two rests; a box that reaches over both is neither of them. Never write two where the ink is one."* One publisher, 5 bars: under the size of a lane.
   The others: no rest box (Brahms Viola 273, Contrabass 475; Litolff Violin I 25, Horn 111); its knob boxed as a head and refused as too narrow (Flutes 18); never boxed and the shape search could not tell (Clarinet 163);
   refused as touching a note (Oboe 159, `rest_stroke_into_a_head`); boxed as a head (Horn 84).
3. **Cause C, 4.** Horn 68 is right when the meter is loaded. The other three were not testable. Re-count after a read with the meter.
4. D, F, G, H: 7 rows, single cases, each owned by a note, duplicate-box, owner or dot lane.

Without a meter the "does not add up" check is silent too: the same lost eighth rest is marked red on Litolff p1 Violin I 25 and unmarked on p5 Clarinet 163. So "hidden" is inflated on these ten pages.

## Earlier work

The 09-08 fix ("a whole rest means the bar", `size_measure_rest`) works wherever a meter is in force; A is exactly its no-meter branch. 2.721 (whole rest in its own voice) and 2.730 (a wedge is never a rest)
do not touch A. H is 2.721's `rest_dot`. 2.600 / 2.627 (the other player's whole rest) are in force and read those rests here.

## Not checked

Litolff p5, p7, p8, p9 and Brahms p8, p14, p19, p25 read WITH a meter by today's code (no read exists); the file opened in Sibelius; why two read rests are not in the file at Brahms p4 Timpani 77 and why
p25 Bassoon 485's last rest is missing (unread, outside the 742); the 66 right rests in bars with another error; the 74 extra notes one by one.

## 2.773 -- the bar's rest written with no meter (built OFF, 2027-01-01)

**Cause.** A lone whole rest is sized to its bar only where a `<time>` is in force (`export._lone_whole_rest_is_the_bar` returns None without one;
EVALUATE `size_measure_rest` returns nothing without a decided `Q.METER`), so EXPORT wrote the rest glyph's 4.0 quarters as an ordinary whole rest.
**Process lesson.** It was known on 12-29 and came back as a finding because the score did not say, per page, whether a meter was in force.

**Rule (ours).** A whole rest standing alone in its player's line for the bar is the bar's rest, and is written as the bar's rest, whether or not the
time signature is known. The length is the one the system's other bars name (`Q.METER` verdict detail `length`, reason
`bars_name_a_length_without_a_form`, no dissenting bar). Where a bar dissents, the majority length is written blue with the candidates; where no
length is named, 4 quarters blue (no such case in the saved reads). NEVER where a `<time>` is in force, never beside another event of the same line,
never dotted, never a `<time>` written.

**Switch** `OMR_BAR_REST_WRITTEN_WITH_NO_METER` (OFF). `export._bar_rest_without_a_meter`, called by `_part_xml` and `lilypond._collect_bars`.

**Measured** (saved 01-01 reads, re-decided, 14 answered pages, `bar_truth compare`, switch ON against unset; no gather, no page read):

- Rests right: Litolff 786/1286 = 61.1% -> 1225/1286 = 95.3%; Brahms 1591/1912 = 83.2% -> 1872/1912 = 97.9%.
- Wrong -> right: Litolff 439 (p5 67, p7 193, p8 107, p9 72), Brahms 281 (p4 72, p5 40, p14 58, p19 41, p25 70): exactly cause A. Broken: 0.
- Red: Brahms 548 -> 548, Litolff 1395 -> 1395. Blue: Brahms 1046 -> 1046, Litolff 1080 -> 1126: 46 rests on Litolff p6 system 0 (not a scored
  page), where one bar of 15 reads 1 quarter.
- Non-rest differences in the nine exported files: only the `<offset>` of red words standing in a re-sized bar.
- Metered pages (Brahms p1, Litolff p1-p3): files identical in both arms.

**Reach in a real run from page one is close to nothing** (a movement read holds the meter). What this fixes is a slice or page read without it.

**LilyPond.** The rest prints as `r2.`, the same as with a known meter (not a centred `R`). A file with no meter has no `\time`, so LilyPond ran
4/4 barlines; on Brahms p25's slice that is 339 failed bar checks OFF and 408 with the rest fix alone (barlines drawn in the wrong places). With the
switch on the writer now also sets the bar's timing (`\set Timing.measureLength`, nothing printed, no signature written): 25 failed checks
(hand-edited file; one page looked at). The common-time `C` LilyPond draws at the start of such a file is its own default, ON or OFF, not changed.

**Part 2.** `bar_truth score` / `compare`, `lane_report`'s bar-truth block and `does_it_work` print first, per scored page, `meter: known from page N
(x/y)` or `NO METER -- bar rests and bar sums are not judged fairly on this page`; his bar rests written as a plain whole rest on such a bar are
counted apart from `rest wrong` in `score`. The rule for reading an answered page is in `docs/measuring.md`.

**Checks (2027-01-01).** `does_it_work --pages litolff:5,brahms:25`: unset, both exported files byte for byte main's; with the switch on, 67 and 70
bar rests came right, 0 broke, red and blue unchanged (kept read is older than today's GATHER readers, so its last line says STALE READ). Rest,
meter, export, flag, registry and bar-truth tests: unset pass (one flags-table wording failure found and fixed); ON, one test fails by design
(`test_staged_whole_rest_bar_2_98::test_no_meter_in_force_stays_as_it_was` pins the old output and must change when the switch is turned on).
`staged.check`: 254 open on main, branch unset and branch ON alike. Not checked: a fresh page read, the fast tier, Litolff p1-p4 / Brahms p1-p8
through `does_it_work`.
