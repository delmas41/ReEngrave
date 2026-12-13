# 2.449 — string chord reprint (STAGED EXPORT, flag `OMR_STRING_CHORD_REPRINT`, OFF)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.449` 86830887f: contains lane-2.447 and main 427a079cc
(Sean's 12-12 ruling: page-facts stem / string-staff entry). Scratch (machine-local): `/private/tmp/claude-501/s/885800263654/scratchpad/2449/`
(`c_*.json` census, `sheet_0..3.png` crops, `read_r1/report.txt`, `p0.*.judge.txt`).

## Cause
EXPORT `_decide_two_stems_bars` times each bar before 2.89's `_settle_by_stem` marks a string stop; until then the chord is grouped lowest
note first and `_event_units` times it by its first head, so a triple stop whose undotted bottom note comes first is timed a quarter, not a
dotted quarter. Brahms 5/1/10/6: two-voice bar short, declined, old split wrote both eighth rests in both voices. Brahms 3/0/10/4: the short
timing let a wrong stems-apart split add up; at write time the bottom note's blue dot guess made the chord's end "not read", the 16th E-flat
fell alone into voice 1 and lost its beam. Ablation on real rows: early timing fixes both; the guess exemption is also needed for 5/1/10/6.
**Lesson:** a rule that decides how long an event lasts runs before the first step that times the bar, never inside a later refusal step.

## Built (OFF)
`_settle_string_stems_first` (string staves, before any bar is timed); `_event_duration_certain` (a dot-less note's guess no longer makes
the chord's end unread when every candidate ends no later than the chord); `_string_chord_reprint` in `_measure_events_xml` (shorter notes
take the chord's `<type>`/`<duration>`, keep their own dots, `<notehead filled="yes">`). Never on wind/brass/unknown staves, unknown stem,
or differing beams; writes no second voice and no rest. Own flag: changes 6 notes on Brahms p0/3/5 even with 2.447 OFF. 16 real-row controls
(`test_string_chord_reprint_2_449.py`) fail OFF / pass ON; 313 touched-module tests pass.

## Census (2.447 ON, both whole movements, re-adjudicated on 65cc33e9a; print look ours)
Written as string stops L 2, B 26; held L 1 string + 1 unknown + 1 woodwind, B 3 string + 2 woodwind. ~18 real mixed stops (L 2/0/7/4 =
Sean's 11-21 tile, 13/0/7/11; B 0/0/13/1, 13 triple/quadruple stops p3-5, 11/0/10/1, 19/1/8/7). 8 are tremolo slashes boxed as heads (wrong
both arms, upstream): 11/0/9/8, 11/0/10/9, 11/1/10/4, 11/1/10/5, 12/0/9/5, 12/0/10/0, 15/1/10/6, 16/0/11/9. Can't tell: 14/0/10/0, 18/0/10/6.

## Page read (`--from adjudicate`, main 427a079cc, 2.447 ON, 2.449 OFF vs ON; L p2,13; B p0,3,5,11)
Red L 36->36, B 39->39; unread and notes unchanged; blue B -2; judged right->wrong 0 both. Checked right (ours): 3/0/10/4 beam back, one
voice, slur pair; 5/1/10/6 rests written once; reprints match the ruling at L 2/0/7/4, 13/0/7/11, B 0/0/13/1. Checked wrong: 11/1/10/4,
11/1/10/5 slash heads now on the chord's value (wrong before too). Not checked: duration-only changes on other reprinted notes. Brahms p0
truth score identical OFF/ON. Undotted bottom notes of Brahms triple stops: quarter, black head, chord's duration, still blue (2.375 dot guess).

## Misleading counter (not fixed; harness lane's)
`lane_report` and `extract.py` read a value from `<type>`, so a reprinted short note shows "value changed half (was quarter)". Judged
scoring reads verdicts and is unaffected.

## Not built
"Other staves become voices" (EVALUATE `share_stem_value` still gives wind/brass one stem value; EXPORT holds the rest); slash heads.
Lane: 2.447 + 2.449 ready to land together as far as 2.449 goes; 2.447's own costs remain (B 16/0/10/5/1, 18/0/10/6/2 dots our reader misses;
2 clef-ink heads at 3/0/12/9). Merge main f26589d4d first.
