# 2.519 final report (STAGED, EXPORT stage). Branch lane-2.519, sha 9fc25bb03. Flag OMR_WIND_NOTES_TOGETHER_ARE_VOICES, default OFF. NOT READY TO LAND.

## Cause and process lesson
The fused bars come from `_settle_divisi_pairs` clearing stem directions whenever the record's two streams do not carry equal time, then `_group_chords` fusing the heads. The cause is upstream: one note or rest is missing in a recorded stream (a rest the reader never made), so "equal time" fails. Under Sean's ruling (wind/brass cannot play two notes at once) the equal-time test is the wrong gate on known wind/brass staves.
Lesson: a voice rule that makes more bars add up also hides upstream value misreads. Brahms p1 Flute 9 (Ab6 read as an eighth, truth quarter + eighth tied) was red OFF; voices make the sum fit, the red mark disappears and the two wrong items are hidden. Measure "right->wrong" including HIDDEN items, as bar_truth does.

## Step 0
- Reproduced: Brahms 54 wind/brass bars cleared (48 unequal time, 6 undecided direction; 25 had no decided Q.VOICES), Litolff ~10-11 cleared.
- Brahms Bassoon bar 13: `streams_carry_unequal_time`, recorded totals [1800, 2160]: both streams one eighth short.
- Litolff Cello and Bass bar 18: the record gives the staff NO name (family instrument_not_known); `streams_carry_unequal_time`, totals [1440, 1080]. It is untouched by the new rule (unknown instrument; also strings).
- OMR_DECIDED_VOICES_STAND is ON in code but demands equal totals per recorded stream and a decided verdict (26 of 54 Brahms abstained), so it did not hold either bar.
- The 7 "not real" bars: same stem id given up and down (Litolff p9 Trumpet); a pair joining heads from different stems/staff (Litolff p13 Flute); Q.GLYPH_OWNER decided to another staff for some heads (Litolff p5, p9); one stem broken into up/down strokes (Brahms Clarinet p9). Every distinct-stem pair has non-overlapping stem x ranges, so no record fact separated real two-stem columns. Fresh-12 separator score NOT run: the ruling made the separator unnecessary on wind/brass.
- Size (known wind/brass staves, 12-13 night records, bars with 2+ heads at one beat written as one chord today): Brahms 1565 bars (1444 plain, 121 red), 3048 columns, 1468 one-stem / 18 two-stem, 6 differing values, 2 three-head bars, 22 unknown-instrument bars left out, 372 string bars untouched. Litolff 1164 bars (1032 plain, 132 red), 17 three-head-or-more columns (15 bars of 3, 2 of 4), 171 unknown-instrument bars left out, 12 differing values.

## Built (functions touched in tools/omr/staged/export.py)
`_settle_divisi_pairs` (new only_cells parameter, tagging), `_group_chords` (wind branch), `_voice_split` (entry), the writer's two-stems placement condition and the `voice_of` map; new helpers `_wind_columns`, `_tag_wind_voice_cells`, `_wind_voice_bar_tagged`, `_wind_column_streams`, `_decide_wind_voice_bars`, `_untag`, `_slur_voice`; slur voice comparison at 3 sites now via `_slur_voice` (identical when flag off). Rule: upper head v1, lower v2 (OURS); 3+ heads in a column left as today; unknown/string staff, foreign-owner head, bars that do not add up with voices, bars where a tie/slur would join two voices (untagged), bars that would vote a chord of differing values (kept tagged).
OFF check: whole-movement export byte-identical to before on both plates.

## Tests against the landing test
- Brahms p1 gains >= 15: PASS (about 32: pitch 2+4, value 0+4, rest 2+4, extra 9, tie 1+5).
- Right->wrong 0 and unwritten->wrong 0 on all three truth pages: FAIL. Brahms p1: 2 HIDDEN (Flute bar 9 extra Ab6 and value 0.5 vs 1; the upstream misread above). Litolff p3: 5 (Clarinets 52-54: slur extra, tie lost on Ab4, F5 written G5, value 1 for 2, Ab4 -> A4; all in blue/marked bars; bar 53 does not add up). Litolff p2: 2 right->gone in a marked bar. No gains on Litolff p2/p3.
- Judged right->wrong 0: NOT demonstrated. `judged score` reads the record, not the export, so it is flag-blind (Litolff TOTAL 266/25/2/3/39/179, Brahms 196/14/1/0/39/196 with flag on). Not a valid control for an export change.
- Red bars not above OFF: PASS. Litolff 464 -> 455 (red->plain 9, plain->red 0); Brahms 492 -> 481 (red->plain 14, plain->red 3).
- Seeded 12 (seed 2519, changed bars off the truth pages, 6 Brahms + 6 Litolff): by the OFF/ON bar dumps, 11 better by the ruling (bars split into voices, rests carried), 1 neutral (Brahms Bassoon 140, red both, unchanged), 0 worse. Caveat: the sheet crops 5-8 are badly framed, so this is judged from dumps + readable crops, by the ruling not by pitch truth. Sheets: ~/Desktop/ReEngrave-manager-briefs/2026-12-14/2519-sheets/sheet_{1,2,3}.png and key.json.
- Whole-movement slurs after fixes: Litolff 260 -> 272, ties 577 -> 584; Brahms slurs 998 -> 1031, ties 1791 -> 1822; slur ends in two voices Litolff 15 -> 6, Brahms 70 -> 29.
- New test file: 8 passed (Flute 9 chord splits, Bassoon 13 tagged, string and unknown-name Cello and Bass untouched, 3-head left, foreign-owner head refused, single note untouched, off by default).
- Fast tier: NOT run. Another lane's `pytest -m "not slow" ... -n 2` was running; I did not start one beside it.

## Not run / open
Fast tier; a valid judged right->wrong control; fresh-12 separator score. To meet right->wrong 0 on Brahms p1: keep a bar red when OFF is red and the sum fits only with a value that is a known upstream misread (not built); Litolff p3 Clarinets 52-54 need the bar-53 sum failure investigated.

# Round 2 (branch lane-2.519, sha fe9ec5b2d; merged b3b27177e and origin/main first)

## Cause / lesson
Of the nine round-1 losses, seven were the rule's own and are gone; two are an upstream misread that no bar rule can see and stay. The rule's two faults: (1) it wrote a column of two heads whose written values DIFFER as two voices when one head had no stem joined (a stemless head is not known to be a second note; existing 2.375 holds it) or both sat on one stem (one stem has one value); (2) where the bar was red either way it kept the tag even when `_place_voices_in_time` refused, and the writer then wrote the lower voice in sequence from beat 0, two beats early (Litolff p2 Flutes 18). Lesson: "red either way" is not a licence to write; a voice is written only where the page places it.

## The nine losses
1-2. Brahms p1 Flute 9, extra Ab6 at beat 1 and value Ab6 0.5 (Sean 1): UPSTREAM, still there. Record (heads glyph/1/0/0/1/11 and /12): head 12 (left Ab6, print stem up beside the "p") has `head_stem` abstained "no_stem" yet a DECIDED duration 0.5 (reason head_and_marks, beam_levels 1): the flag that hangs on the right Ab6's stem (head 11, stem obs:047803) was bound to the stemless left head, and head 11 got 1.0 with beam_levels 0. Both DECIDED, values swapped. In ON the bar adds up honestly: voice 1 G5 e + Ab e + Ab q + B5 q = 48, voice 2 B4 e + the printed rests = 48; no rest or unison copy is supplied (voice 1 has no rests; voice 2 holds only printed rests). Sum is the same with the values swapped, so the red mark of OFF (chord fused, 88 long) goes. Goes to Sean as is: a flag bound to the wrong head.
3. Litolff p3 Clarinets 53 pitch F5 -> G5 (blue), 4. value 2 -> 1 (blue), 5. its unwritten-now-wrong: head glyph/3/0/2/4/4 is a noteheadBlackInSpace, pitch G5, duration 1.0, `head_stem` abstained no_stem (hollow F5 half whose ink merges with the slur end; lower head 6 on stem obs:083862). OFF held it out (2.375 "a head whose stem is not known is held"), ON wrote it. First cause: the rule bypassed that hold. Fixed (values differ and a head has no stem, or one stem: bar left as today). Bar 53 now identical to OFF.
6. Clarinets 52-54 tie Ab4 lost / 7. Ab4 -> A4 (bar 54, tie accidental carry lost) / 8. extra slur 52-53: consequences of the same bar 53 written as two voices (tie across voices refused, upper F5/G5 pairing turned into a slur). Gone with 3-5.
9. Litolff p2 Flutes 18 D6 (pitch and value, 2 items): placement refused (bar short, 3 columns of a 4-eighth bar), writer sequenced voice 2 from beat 0 so D6 moved two beats early. Fixed: a red-either-way bar is kept only if `_place_voices_in_time` places it (otherwise `bar_untagged_voices_not_placeable_in_time`).
New in round 2, now fixed: two hidden slurs (Litolff p2 Bassoons 48 and p3 Bassoons 49): my round-1 `_slur_voice` read an unmapped end as voice 1, which wrote a slur OFF refuses in a unison pair bar that this rule did not split. Now only an end in a bar THIS rule split (`_slur_in_one_voice`).
Page owner: `Q.GLYPH_OWNER` decided-to-another-staff IS filed at export time and is used (`wind_voices_bar_left_a_head_is_another_staffs`; 0 such bars on the truth pages). Litolff shows almost no gain on its truth pages because they hold few multi-head wind columns that OFF read wrong (p2/p3 bars are mostly right already or red either way); 171 unknown-instrument bars are left out.

## Code
export.py: `_tag_wind_voice_cells` (values-differ-without-two-stems skip), `_decide_wind_voice_bars` (placement required where not already adding up), `_slur_voice` replaced by `_slur_in_one_voice` (3 call sites). Three controls added from real saved bars (Litolff Clarinets 53 shape, one stem two values, two stems two values): 11 tests pass.

## Test line by line
- Brahms p1 at least 15 to right: PASS (wrong->right 12: pitch 2, rest 2, extra 7, tie 1; unwritten->right 12: pitch 2, value 2, rest 4, tie 4; total 24).
- Right->wrong 0 and unwritten->wrong 0 on three truth pages: FAIL by the two Flute 9 items (HIDDEN, upstream above). Litolff p2: 0. Litolff p3: 0. Brahms p1 unwritten->wrong 0.
- Red bars not above OFF: PASS. Litolff 464 -> 462 (red->plain 2, plain->red 0); Brahms 492 -> 484 (red->plain 8, plain->red 0).
- Changed bars: Litolff 896, Brahms 1192 (round 1: 1059/1322 then fewer: these are the bars the placement and value guards give back).
- Slurs/ties: Litolff slurs 260 -> 262, ties 577 -> 581; Brahms slurs 998 -> 1008, ties 1791 -> 1812. Why they rose: heads that were fused into chords are now one head per voice, so fewer arcs are refused as "ends in two voices" (slur 70 -> 53, tie 53 -> 37 on Brahms) and ties/slurs bind to the right note. Six new slurs on the print: ~/Desktop/ReEngrave-manager-briefs/2026-12-14/2519-sheets/slurs6/ (sheet_1.png; each crop is the start bar plus the next cell): seen sheet 1 (Brahms three), arcs sit over the heads of the voice they join; I did not review the Litolff three beyond crop framing.
- Seeded 12 (new seed 2519 on the final build): by OFF/ON bar dumps all 12 are two voices with values and printed rests kept (Horn 28, Bassoon 41, 65, 284, 356, Flute 134; Litolff Bassoon 119, Flute 229, Clarinet 248, 267, Trumpet 456, 498): 12 better by the ruling, 0 worse, judged from the dumps, not pitch truth; crops in seeded12/ show the whole bar but Litolff crops include neighbouring staves (frame is 1.5 x the cell box).
- `judged score` reads the record, not the export: not counted.
- Fast tier: see the line below.

## Not run
Judged right->wrong as an export control; the Litolff three of the six slurs looked at closely.
- Fast tier (once, end to end, -n 2, at fe9ec5b2d): 13269 passed, 3 failed, 16 skipped, 6 xfailed. The 3 failures were the new flag's own bookkeeping (no row in docs/flags-2026-09.md, twice; docs/data-flow.md stale). Fixed in the final commit (rows added, `python3 -m tools.omr.staged.flow_map` rerun); the three files re-run green (26 + 14 tests pass). The full tier was not re-run after that docs-only commit.
- Final branch sha: see `git rev-parse --short origin/lane-2.519` (docs commit on top of fe9ec5b2d).
