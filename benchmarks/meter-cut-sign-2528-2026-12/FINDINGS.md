# 2.528 -- a cut-time sign printed once on every staff (Mozart 40 / Baerenreiter): STAGED GATHER `gather_meter` + ADJUDICATE `adjudicate_meter`

Flag `OMR_METER_CUT_SIGN`, default OFF, built, not landed. Scripts here: `probe.py` (trace, per staff), `patch_cut_sign.py` (the real reader's rows into a record copy), `replay.py`, `compare_arms.py`, `verdicts_equal.py`; real rows used by the tests: `real_rows_*.json`.

## Cause and process lesson
CAUSE (STAGED GATHER, the template reader): the sign IS read on all nine staves of Mozart p0 system 0 -- the best `C` match sits at one place (page x 729.8-734.1, 0.2 staff spaces apart) with the full stroke through it (fill 1.00 on all nine) -- but the plate's thin small sign matches the Bravura `C` at only 0.447-0.512, and the per-staff floor (0.50) cuts through the middle of that cluster: 2 staves clear it (read `C|`), 7 miss it by 0.006-0.053. The majority rule (coverage 2/9 < 0.5) is then right to refuse; the loss is the per-staff floor applied to a system fact. It is NOT the detector (it drew the sign on 3 of 9, an unrelated count) and NOT the carry (carry works the moment one system reads: 3 of 3 later systems carried on the 4-system run, 43 of 43 on the whole movement).
PROCESS LESSON: a floor tuned on two plates sits at 0.50 where the third plate's genuine sign scores 0.45-0.51; a per-staff number guarding a system-wide fact needs the system's other staves as its second witness. And `_looks_cut` (the stroke) was never reached on the seven staves because the floor returns before it. A control built from a real plain-C page caught a bug of mine (the first version let ONE stroke-bearing staff turn a plain-C system into an abstention).

## The nine staves of the first system, by first loss (record `mozart40-...-20261214-third`, page 0 system 0)
- clear the floor and the stroke test, read `C|` (2/2): staves 6 (0.509) and 7 (0.512) -- lost only at the system coverage rule (2 of 9 < 0.5);
- lost at the template floor, best match `C` at 0.447 / 0.478 / 0.480 / 0.488 / 0.492 / 0.494 / 0.494 (staves 5, 0, 3, 2, 8, 1, 4), runner-up digit meter 0.28-0.35; stroke fill 1.00 on every one (never measured: the floor returns first).
- Detector boxes at the sign: `timeSigCutCommon` on staves 6, 7, 8 only (staff 8's template read missed by 0.008); staves 0-2 hold a `timeSig4` in bar 1 and staff 5 two `timeSig1` in bar 3 (notes, not signs); nothing at the sign on 3, 4. No box was needed: the template and the stroke read it from ink.

## The two plates (strict reader, the 12-13 night records, first systems)
Litolff p1 system 0: 12 of 12 staves read 2/4, lowest staff 0.501 (0.001 over the per-staff floor), coverage 1.00 against a 0.5 floor. Brahms p0 system 0: 14 of 14 6/8, lowest 0.690; Brahms p1 system 0: 13 of 14 9/8, lowest 0.504. So the plates pass the system rule with all margin (a half-system to spare) while three staves sit within 0.004 of the per-staff floor: the per-staff floor is narrow on both plates too, and Mozart is where it falls on the wrong side. Later systems on the plates read 1-3 stray plain `C`s (0.50-0.61) and 1-5 more at 0.40-0.50; fill 0.0-0.7 except three stroke-bearing strays on Litolff (0.409/0.426/0.447, fill 0.90-0.92, one staff each).

## The bars (Mozart, 43 abstained systems)
279 assessable bars on those systems: 281 bar-length votes of 4.0 quarters, one of 1.0 and one of 3.75. The bars confirm FOUR QUARTERS and cannot tell 2/2 from 4/4 (every abstention lists candidates 2/2, 4/4). Form from the bars: never; here the bars may only refuse the sign (`bars_outweigh_the_cut_sign`); on system 0 they agree (+5.0).

## What was built, and its never
GATHER (flag ON): `Q.METER_CUT_SIGN` per staff -- the plain-`C` match's score, page x and the share of its height inked down its centre, read or not (`time_signature_locator.measure_cut_sign`, `_stroke_fill` shared with `_looks_cut`; refuses under 0.40, a number from one plate: it only narrows where a stroke is looked for). ADJUDICATE `rhythm._cut_sign_at_one_place`: *a cut-time sign is a C with a stroke through it; if more than half the staves of the movement's first system show the stroke at one place (within one staff space), at least one of them cleared the template floor itself, none shows a plain C or another meter there and the bars do not argue, the movement is in cut time -- 2/2, from the sign.* Reason `voted` (so every consumer, and the carry, treat it as read); written plain.
NEVER: a meter from one staff or a minority; from near-misses alone (an anchor that cleared the floor is required); where the page disagrees with itself (abstains `staves_disagree_about_the_stroke`, naming the staves; also `cut_sign_without_an_anchor`, `bars_outweigh_the_cut_sign`); past the movement's opening (later systems carry; a later system's stray C is not read); the form from bar sums. Page-fact used: a meter is printed at a movement's start (Sean, 2026-09-28, page-facts §2). Not done: a guessed (blue) meter -- nothing here guesses; a sign read with no anchor abstains (ours, not built).
CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: the movement's first system of the RUN is its opening (a partial run starting mid-movement would apply the rule to a system that prints no sign; it then needs a majority of stroke-bearing C staves at one place, which no plate page produced: Litolff p2-3 and Brahms p1 unchanged); falsified by a movement whose opening prints cut time on fewer than half its staves.

## Controls (real pixels)
Mozart p0 system 0: nine signs all fill 1.00 (`test_the_nine_signs_all_show_the_stroke`); the same nine crops with the stroke band painted to paper measure plain/none (`test_the_control_fails_with_the_stroke_erased`, seen failing when the band is not erased). Plain C from another score: Brahms p45 system 0 (15 of 16 staves read a plain C, fill 0.13-0.42; one stray stroke): measures plain on a majority and the rule leaves it `voted C` (the control that exposed my first bug); a real cut C: Brahms p79 system 0 (16 of 16, fill 1.00). The two plates' own first-page meters: strict path unchanged (rows 12/12, 14/14, 13/14 untouched).

## Measure
Mozart pages 0-1, real GATHER with the flag ON (one record), both arms re-adjudicated from it (same stages): OFF 4 systems abstained "meter?" (4 words); ON system 0 `voted C|` (9 staves cut, 2 cleared the floor, bars +5.0), 3 carried `C|`, "meter?" 0, 11 `<time symbol="cut">`. Whole Mozart record (22 pages, 44 systems; the real reader's rows patched into a copy, its 16 template rows replayed identical to the record's): OFF 43 + 1 abstained, 44 "meter?"; ON 1 `voted` + 43 `carried`, all `C|`, "meter?" 0, 395 `<time symbol="cut">`. KNOCK-ON of knowing the meter, as with 2.477 (bars are checked for the first time): red-colour words 278 -> 888, "does not add up" 0 -> 178, blue 322 -> 609, 946 voice verdicts change. Pages 0-1 by the lane report's diff: p0 notes +3, flags +3, 54 whole rests written as the bar's rest, blue +5; p1 notes +1, rests -12 (10 of them not in a red bar), blue +34. TRACED ONE of the 10: Mozart p1 P6 bar 16 -- OFF wrote a wrong first-voice rest then eighths (2 of 4 beats), ON writes half, quarter rest, eighths in both voices and the duplicate rest invisible (`print-object="no"`): a repair, not a loss. The other nine were not traced; nothing here says the 178 new "does not add up" bars are real misreads rather than the voice splitting -- no truth exists for this plate.
Plates (small real gathers with the flag ON, both arms re-adjudicated): Litolff p2+p3 (1,319 hosts), Brahms p1 (846): `NOTHING CHANGED in the exported file`, 0 of 23,449 and 0 of 18,585 verdicts differ, `bar_truth compare` BAR TRUTH CHECK right->wrong 0, unwritten->wrong 0 (Litolff p2,3 and Brahms p1). `judged score` was run on the two ON records only (one record each, not an arm pair); with every verdict identical OFF and ON it cannot move: right->wrong 0 by construction, not measured by an arm pair.
Fast tier (`pytest -m "not slow" tools/omr/tests -q -n 2`, once): 13,328 passed, 9 failed -- all nine were this lane's own generated pages and tables (flag table row, flow_map MARKS entry + docs/data-flow.md, ink-rules page reasons); fixed, and those nine files re-run green (flag docs 5, flow map + ink rules + staged check 38 passed). The whole tier was NOT re-run after the fixes (26 minutes).

## Not run
Blind tiles (no question arose: the convention is page-facts; no truth for the 178 new bars); lane_report on the frozen sample (a plate change cannot arise: verdicts identical); a gather of Mozart pages 2-21 (the whole movement is the patched replay of the real reader's rows, not a re-gather); a second publisher's cut-time system through the whole rule (Brahms p79 only by rows).

## Checks before landing (manager's two checks, 2026-12-15; my look is labelled mine)

Merged origin/main first (conflicts only in the generated ink-rules page and ROADMAP rows: regenerated / resolved). Branch tip is in the final line below.

### Check 1 -- the nine "lost" rests on Mozart p1 (page 1, flag ON vs OFF, same record, bars cut from the print: `/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2528-sheets/ten_rests_bars.png`, rows 1-10, key beside it)
No rest is dropped. What the lane report counts as "lost" is the second voice's copy of a shared rest, written `print-object="no"`.

| bar (p/s/staff/cell, part, measure) | OFF wrote | ON writes | the print | word |
|---|---|---|---|---|
| 1/0/2/5 bassoon m17 | rest in both voices, both printed | v1 rest printed, v2 copy not printed | one rest | REPAIR |
| 1/0/2/6 bassoon m18 | same | same | one rest | REPAIR |
| 1/0/5/5 violin m17 | two identical voices, rest printed twice | one printed, copy not printed | one rest | REPAIR |
| 1/0/5/6 violin m18 | same | same | one rest | REPAIR |
| 1/1/5/1 violin m20 | v1 short (12 of 16: its eighth pair missing), v2 full | both voices 16 of 16, copies not printed | half, quarter rest, eighth pair, one voice | REPAIR |
| 1/0/6/4 violin II m16 | v2 short (8 of 16) | both voices 16 of 16 | half, quarter rest, 2 eighths | REPAIR |
| 1/0/6/5 violin II m17 | rest printed twice | once | one rest | REPAIR |
| 1/0/6/6 violin II m18 | rest printed twice | once | one rest | REPAIR |
| 1/1/6/1 violin II m20 | v2 short (12 of 16) | 16 of 16 | half, quarter rest, eighth pair | REPAIR |
(the tenth, P6 m16 = 1/0/5/4, was the earlier traced one: REPAIR.) The other two "lost" rests, 1/0/0/6 and 1/0/1/5, sit in bars that are marked red.
VERDICT: all nine are REPAIRS; there is no LOSS and no hidden loss. The function is EXPORT `export.py:_place_items_in_time` (`_place_columns(keep_unison=True)`, the copy written by `_unison_copy_event` / `_unison_copy_lines`, ROADMAP 2.323, Sean 2026-11-19: print one, keep track of both): with no meter `_bar_quarters(judged)` is None and it refuses, so OFF wrote the voices unplaced; with a meter it places them in the bar and writes the shared rest once. The `voices` verdicts of these bars are identical OFF and ON (the voices rule did not change them). Caveat: the copies are hidden `print-object="no"` notes (Sean's 2.323 convention), and the lane report counts them as "lost".

### Check 2 -- the 178 "does not add up" bars (whole-record replay, flag ON, the pre-2.527 record; the replay IS trustworthy past page 1: same stages as the 0-1 arm; but the bars' meaning is my look)
By staff kind (by staff ordinal: 0-2 Fl/Ob/Fg wind, 3-4 horns brass, 5-8 strings; the 9 bars of page 5 system 1, the one 8-staff system, are separate because the ordinals shift there):

| kind | bars |
|---|---|
| wind | 97 (oboe alone 55) |
| brass | 10 |
| strings | 62 |
| short system 5/1 | 9 |

By page: 0:4, 1:13, 2:7, 3:9, 4:12, 5:14, 6:9, 7:9, 8:7, 9:6, 10:14, 11:7, 12:4, 13:5, 14:2, 15:2, 16:10, 17:4, 18:4, 19:13, 20:8, 21:15.
The 395-part fragmenting does not matter for this count (bars are keyed by page/system/staff/cell): 9 of the 178 sit in the short system.
The voices rule: replayed the whole record with `OMR_WIND_NOTES_TOGETHER_ARE_VOICES=0`: the same 178 bars with the same words, so the wind voices rule is not the cause of any of the 178 being marked.
Of the 178, 151 are one-voice bars and 27 two-voice bars. The commonest words: "counted 2" and "counted 6" of 4.

The twelve (seed 2528; sheet `.../2528-sheets/twelve_do_not_add_up.png`, key `twelve_do_not_add_up.key.txt`; causes are MY LOOK):
- a half rest read as 4.0 (a restWhole box in the bar, the half rest outvoted): 3 (nos. 5, 6, 11, on oboe and bassoon)
- a half rest with no box at all, missed: 2 (nos. 4, 9)
- a value read wrong: 3 (no. 2 whole-note chord read as two halves; no. 8 quarter read as half; no. 12 a dotted-eighth rest read as an eighth rest)
- two voices fused on a STRING staff (viola; the voices rule is wind/brass only, so it cannot act): 2 (nos. 1, 10)
- missed note heads: 1 (no. 3, viola)
- a tuplet-valued reading with no marking seen: 1 (no. 7, not settled by my look)
- genuinely not 4 quarters (pickup, ending): 0; sitting in the short system: 0.
So 10 of the 12 are bars whose read is wrong or missing (rests above all), marked now that the meter says what a bar holds; none is the meter's doing. No wrong right-way bar was made wrong by the rule; the bars name existing misreads that a known meter lets the file count.

### score-file
`judged score-file OFF ON --doc litolff --record lit23_on.record.json` (and brahms): OFF -> ON by answer: RIGHT -> WRONG 0 | right -> marked 0 | right -> not written 0 | wrong -> right 0 | other changes 0 (both plates; "marked: blue, would be right" 7 and 5 are the same in both arms).

### Does anything change my view of the rule?
No. The rule decides one thing (2/2 on the opening); what it exposes is existing misreads (half rests above all, a rest-value reader that gives 4.0 for a half rest). One possible lane from this, not mine: a half rest read as a whole rest (nos. 5, 6, 11) and a half rest with no box (nos. 4, 9) are 5 of 12.
