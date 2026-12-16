# 2.578: is a chord's second head thrown out as a copy? (count + trace, STAGED ADJUDICATE / EXPORT; no build)
`origin/lane-2.578` 14a2bce91: scripts in this directory on the branch; sheet + KEY.txt `out/print/2578-chord-second-head/`
(saved, not sent). Filed by the manager from the lane's text (Sonnet, 2026-12-17). The lane's numbers; its matching
(a box within one step of a truth note) is its own and differs from the manager's quick count.

## Cause and process lesson
THE SUSPICION IS MOSTLY FALSE. Of the 15 lost hollow notes on Litolff pp 2-3, 2 (perhaps 3) are a real second head
thrown out as a copy. The manager's quick count put three different things under "chord second head". Lesson: do not
group lost notes by the stage that dropped them; group them by what the ink shows -- one head boxed twice, one box over
two heads, or two heads merged by a test that goes by boxes.

## Per reason, his pages (Litolff pp 2-3 night record; Brahms p1 `read3/on`)
- `notehead_is_a_duplicate_box`: Litolff 17 = 13 true copies, 2 copies of a written head, 1 box over both heads of
  Bassoons 48 (B2+D3), 1 whose kept box is itself not written. Brahms 3.
- `stacked_head_duplicate`: Litolff 28 = 22 true copies, 2 cover a note written from another box, 2 whose kept box is
  not written, 2 tall boxes over a lost note (most tall ones are a head plus its stem).
- `mark_group_duplicate`: Litolff 24 = 18 true copies, 1 copy covering a note written elsewhere, 2 twins beside a lost
  neighbour, 3 REAL NOTES THROWN OUT: Viola 49 F3, Oboes 48 F5 (doubtful: two boxes 0.8 step apart), Violin II 20 C5
  (a quarter).
- Real hollow notes thrown out as copies: Bassoons 67 G3 (stacked; the refused box sits between the two heads and is
  the only one reaching the lower head), Viola 49 F3 (the upper head of a third; two touching heads in print), Oboes
  48 F5 doubtful.
- Bassoons 48 D3 is NOT a copy loss: both boxes cover both heads and the kept box writes C3 twice (2.576 group C).
- The other lost hollow notes: Viola 48 D3, Flutes 44 C6 unladdered; Horns 48 D5 value narrowed; Clarinets 53 F5 given
  to another staff; 9 never boxed or with no box within a step.
- KEPT AND NOT WRITTEN, NO REASON FILED: 14 boxes (Litolff 6, Brahms 8); 7 sit over a lost note (Viola 18 D4, Viola 38
  B3, Horns 59 G5, four on Brahms). -> 2.580.

## The copy tests (main ffd284906)
- `notehead_is_a_duplicate_box`: `notehead_precision.py` ~2840 `_notehead_duplicate_box_refusal`; box overlap >= 0.02
  and box centres within 0.25 sp vertically and half a head across (`_same_mark_centres`, 2519). BY BOXES, not ink.
- `stacked_head_duplicate`: `notehead_precision.py` 2277; the 2.441 exception (`_two_heads_a_step_apart`, 2239) needs
  the box centres 0.75 sp apart; a box drawn between two heads has its centre about 0.35 sp from the upper one.
- `mark_group_duplicate`: `export.py` 2658/2682; groups from `gather.py` 3163 and `page_heads.py` (`same_head` 192,
  trim split 363, `TRIM_CENTRES_APART_SP=0.8`); tall members are never split by ink.
- Both sides of the boundary on his marks, the reader's own line/space difference in steps: 54 true copies 0 to 2.5
  (median 0.5; 12 at 1.2 or more, tall head-plus-stem boxes); 3 real notes 0.82, 1.7, 3.44. THE MEASURE OVERLAPS.

## The label (Litolff pp 2-3; 289 hollow notes: 249 right, 25 written wrong, 15 lost)
Half label 252 (227 right, 20 wrong, 5 lost); BLACK label 27 (21 right, 3 wrong, 3 lost); whole 1; no box within a
step 9. Black-labelled and written right: 21 of 27, put right by the ADJUDICATE duration reader (`head_and_marks`) when
its ink reading says hollow. Lost BECAUSE of the black label: 1 (Horns 48 D5). Wrong length because of the label: 0.

## Reach
"Never a copy at another step on the same stem": puts back 1 (Viola 49 F3), perhaps 2; wrongly keeps about 12 true
copies as extra notes; does not reach Bassoons 67. Not a rule. What fits: judge copies by ink, not by box height.

## Movement sizes (night export logs; no right/wrong)
Litolff 222 + 170 + 352 refusals (9,561 notes written); Brahms 89 + 32 + 108.

## Not looked at
Brahms beyond 3 + 8 boxes; whether Oboes 48 F5 is one head or two; items with no box.

## CORRECTION 2026-12-17 (2.580)
"Kept and not written, no reason filed: 14 boxes" is WRONG: all 14 are refused at EXPORT under a named reason
(`duration_narrowed` 11, `chord_value_undecided` 2, `unread:wide_box_unread` 1) and their bars are marked. This lane
did not read EXPORT's refusal record. See `benchmarks/head-kept-not-written-2580-2026-12/FINDINGS.md`.
