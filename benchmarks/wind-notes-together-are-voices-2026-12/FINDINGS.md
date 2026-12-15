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
