# 2.450 — one printed head, one note (STAGED ADJUDICATE)

Built OFF behind `OMR_TWIN_FILL_FROM_INK` on `lane-2.450` c2008e7ca. Written by the manager from the lane's report (hook refused the
lane's write). Scratch (machine-local): `/private/tmp/claude-501/s/885800263654/scratchpad/2450/`; p0 records/scores
`agent-aa6dc39e203b864ae/out/p0-2450/`.

## Cause
Each box on one printed head was decided on its own; a box classed hollow is decided a half from its class alone, without asking the
ink. Two boxes on one black head decide a quarter and a half; EVALUATE `share_stem_value` then writes the black head as a half, or the
chord is held (`chord_value_undecided`). **Process lesson:** the one-head identity already existed (2.290, `Q.MARK_GROUP`) but the value
readers read per box -- an identity no decider reads is a "computed and unread" gap.

## Census (from the print, both whole movements; our look unless marked Sean)
- Black + hollow boxes on one head, wrong in the file: 10. Fixed by the rule 8: Litolff 4/0/6/0, 9/0/0/5 (two printed halves held
  unwritten); Brahms 4/0/11/5, 7/1/1/6, 11/0/2/9, 15/0/7/8, 16/1/5/4, 17/1/7/3. Not fixed 2: L 15/0/0/0 (head ink unread), L 9/0/0/2
  (2.148's black read disagrees with the ink; kept). ~300 other mixed-class twin sets (L 264, B 51) already write the right value.
- One box over two printed heads: 4, NOT BUILT, four mechanisms: L 13/1/3/2/6 tall box over two hollow heads a fourth apart (GATHER tall
  split did not fire); Brahms p0 q98 two heads 0.37 sp apart merged into one page head (GATHER `page_heads` OVAL_DY 0.75 sp may fold seconds
  -- worth a lane); q712 second hollow head refused `head_cut_piece`; q831 one box over a fused black blob Sean labelled two heads.
  `split_wide_heads` on Brahms 0-8: 40 tall/wide boxes, mostly correctly refused; the 3 written are not heads (clef, beam piece, flag).
- A dotted note boxed twice: 1 (Brahms 8/0/2/0) -> 2.452.
- Size: ~12 written notes change across both movements (~30k notes).

## Rule (OFF)
Every box on the head takes the class whose fill the head's trimmed ink (`Q.HEAD_INK`) reads. Never: where that ink is unread or its
readings disagree; against a black box's own decisive 2.148 read (2.220 fix B; Brahms 3/0/7/0); where agreeing twins differ in length;
where the hollow twin is a whole box (Litolff 6/1/0/10); by box class or confidence. A black box made hollow only by the trimmed ink is
written blue (as main does); a blue half is never made plain by its twin (Litolff 8/1/3/3). Rounds r1/r2 fixed 37 spurious blue marks, the
whole-box case, a blue half made plain. Tests `test_twin_fill_from_ink_2_450.py` (7, real-cell fixtures): 4 fail OFF/pass ON, 4 never-cases
unchanged; touched modules 440+180+126 pass. Flag rows, data-flow, ROADMAP on the branch.

## Three measures (frozen sample, `--from adjudicate`, 20261210-night, main d443688aa merged; `out/lane-report/2450/`)
- Litolff: notes +1, ties +2, values ~1, blue +2, red 87 -> 86. CHECKED RIGHT (ours): 4/0/6/0/1 half -> quarter; 9/0/0/5 two printed halves
  now written (blue), bar no longer red. NOT CHECKED: new tie 9/0/0/4 -> 9/0/0/5; 6/0/3/12/4 stays half, now blue.
- Brahms: values ~1, dots +2, blue -2, a slur end moved, red 75 -> 74. CHECKED RIGHT (ours): 4/0/11/5 half -> quarter; 5/1/9/7/12 dotted
  quarter (dot printed). NOT CHECKED: 5/1/9/7/7 now dotted through the shared stem, no dot printed beside it.
- Off the sample (same tree), CHECKED RIGHT (ours): Brahms 7/1/1/6/1, 11/0/2/9/3+7, 15/0/7/8/1, 16/1/5/4/2, 17/1/7/3/2+4, half -> (dotted) quarter.
- Judged right->wrong 0, unwritten->wrong 0 (347 + 263). Brahms p0 truth score identical OFF/ON (note 2/376/6, value 2/374/6).
Lane: landable ON. Open box-over-two-heads as its own lane, starting with the page-head merge distance and seconds (q98).
