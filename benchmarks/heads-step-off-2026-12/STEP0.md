# 2.532 — heads written a step off: Step 0 trace. Stopped after the table; nothing built.

**Cause.** The "36 heads a step off" from 2.524 is not one fault. On Sean's three pages I found 36 heads written one or two steps from his bar (Litolff 33, Brahms 3). By the record they fall into four groups:
- 15 are 2.516's stacked hollow pairs. This is the largest group, and it is fenced to 2.516.
- 9 are far heads whose ledger reader decided "on the line" against "in the space beyond it" the wrong way.
- 5 are in-staff heads whose box is off their own ink.
- 4 are Oboes heads whose ink is centred on the top line while his bar says a step higher. That is the print against the truth, for the manager.

None was measured right and moved later (cause 1). No clef was wrong (cause 3). Brahms has no step-off head at all: its 3 items are onset shifts that the scorer pairs by nearest pitch.

**Process lesson.** The census bucket was the scorer's word, "note one step off", not a cause. Counting it by place and by the record splits it into four readers, and the biggest of them already has a lane. Before a census row opens a lane, check it against the lanes already working that ground (2.516 owned 15 of these 36) and against the denominator: the ledger reader is right 50 times for each 9 it gets wrong where it disagrees with the box.

## Step 0 table
Setup: the 12-13 night slices for Litolff p1-3 and Brahms p0-1, re-adjudicated on origin/main 5257d39bd. The read was `lane_report --from adjudicate --tag 20261213-night`, with no flag and `LANE_REPORT_SAMPLE` set to these pages. Its control line read: bar truth right->wrong 0, judged right->wrong 0. Scored with `bar_truth score`, items pitch-wrong at 1 or 2 diatonic steps.

H/M = hidden / marked (a marked bar or the head's own blue).

| cause | Litolff p2 | Litolff p3 | Brahms p1 | H/M | heads |
|---|---|---|---|---|---|
| 1 measured right, moved later | 0 | 0 | 0 | - | - |
| 2a in-staff, box off its own ink | 4 | 1 | 0 | 3/2 | Horns 23 D5 (ink sits on the boundary, margin about 0), VlII 19 Eb5 (box high; ink 1.1 → E), VlII 20 F#4 (box merged with the chord head below; ink 7.2), VlI 36 D5 (hollow, box clipped; ink 1.8), Tpts 51 C5 (box reaches above the head; ink 3.05) |
| 2b far head: ledger "on" against "space beyond" wrong | 5 | 4 | 0 | 5/4 | **missed a ledger through the head**: Fl 18 G6, Cl 18 A3, Fl 45 C6, Fl 53 C6, Fl 54 Eb6, Fl 55 C6. **Read a ledger through the head that is at its edge**: VlII 32 B3, Vla 45 Eb3, Fl 51 F6. The box centre agrees with the truth on 6 of the 9 |
| 3 clef in force wrong | 0 | 0 | 0 | - | - |
| 4 2.516's stacked hollow pair (listed only, not built on) | 4 | 11 | 0 | 5/10 | p2: Cl 45 A4, Cl 48 G4, Bsn 48 B2, Vla 48 F3 (Vla 45 is a pair member too, counted under 2b); p3: Ob 49 F5 (written LOW), Ob 53 Gb5, Ob 55 Gb5, Cl 49 E4 + G4 (the pair, both high), Cl 50 G4, Cl 54 F5, Bsn 49 D3, Bsn 50 D3, Bsn 52 A3, Bsn 53 A3 |
| 5 truth or print at fault (ours) | 4 | 0 | 0 | 3/1 | Oboes 18 beat 1, Oboes 32 beats 0.5/1/1.5: the head's ink runs from -1.27 to +1.27 half-steps about the top line, exactly centred on it (F5); his bar says G5 |
| not a step-off head | 0 | 0 | 3 | 0/3 | Brahms Clarinet 10, Bassoon 12 x2: the written bar's onsets are shifted, and the scorer pairs these by nearest pitch |

Notes on the counts:
- Rows add to 36 (Litolff p2 17, p3 16, Brahms 3).
- Right step, wrong accidental (counted only, not this lane): Litolff 20 (p2 7, p3 13), Brahms 4.
- Who checked: the causes come from the record's rows (the far ledger verdict's reason, the position row's detail, the box) plus my ink edges against the local lines (`step0_ink_edges_litolff.txt`) and my look at 5x crops. My look is not Sean's.

**Proxy for the largest buildable group (2b), whole movements.** Far heads whose ledger verdict disagrees with the box position (`agrees_with_geometry:false` in the 12-13 night records): Litolff 891, Brahms 198. This is a proxy. On his pages the ledger is right on 50 of the 59 such heads and wrong on 9. Of the heads where ledger and box agree, 99 are right and 3 wrong.

## Why stopped
Counted as one class, cause 2 holds 14, but it is two mechanisms in two readers:
- 2a, the in-staff box is off the ink (`gather_notehead_positions` / `head_extent`): 5, under 8. Building it alone cannot meet the landing test of 8 of his heads right.
- 2b, the ledger on/edge decision (`annotate/ledger_grid.py`, 2.312's ground): 9, but nothing in the record separates them. The 9 wrong carry the same reason words as the 50 right disagreements (`staff_side_edge`, `ink:rung_at_the_staff_side_edge`, `through_the_middle`). Leaning on the box would break about 50 heads to fix 6, and page-facts forbids it: a far head is placed by its ledgers only.

So no build was honest inside this lane. Per the brief's stop rule, nothing was built.

**What the three largest would need:**
1. **(4) 15:** 2.516 round 4 (built OFF, MEETS ITS TEST) already reaches 7 of Sean's 9 listed stacks. Six more on these pages are off its list: Cl p3 49 pair, Cl 54, Bsn p2 48, Vla p2 48, Ob 49 (written low). Re-score them under its flag before it lands.
2. **(2b) 9:** a ledger reader that reads ON against EDGE from the ledger's own stubs either side of the head where the head's ink is merged. Six of the 9 are Litolff flute chords high above the staff: black heads merged with stems, and hollow thirds stacked on ledgers. First put the 9 to Sean as tiles. Number 5 (Fl 18) looks to me like ink in the space, not on the ledger, so the truth may be wrong there.
3. **(2a) 5:** read the head's step from its own ink where the box runs into a beam, stem or chord neighbour. This is near 2.248's ink extent, which refused these as `too_tall` / not one head. Too small alone; join it with (2b) only if Sean's tiles confirm.

## Built, never, controls, measure
None. No flag, no code under `tools/`, no controls, no OFF/ON measure, no judged score-file, no check run (nothing changed).

## Landing test line by line
- 8 of his wrong heads right: NOT ATTEMPTED (stopped at Step 0).
- right->wrong 0, unwritten->wrong plain 0, judged right->wrong 0: nothing changed.
- Sheet cut: a Step 0 print-only sheet instead of a changed-head sheet, because nothing changed.
- check not above 251: not run.
- Fast tier: not run.

## Sheet (print only, numbered large in the left margin; the staff's opening clef and key on the left; a thin orange box at the head's exact box)
`~/Desktop/ReEngrave-manager-briefs/2026-12-14/2532-sheets/step0_truth_and_ledger_13.png`, key in `step0_key.txt`.
- 1-4: the Oboes heads whose ink sits on the top line (cause 5).
- 5-13: the 9 far heads (2b).
- Row 9 (Viola) shows no clef in the inset: no clef box was found in cell 0.
- My look is labelled mine.

## Branch
`origin/lane-2.532` (sha in the push line below). It holds `benchmarks/heads-step-off-2026-12/`: the scratch probes (trace, crops, measure, edges, far_all, sheet), the page sample, the far-head table and the ink-edge table. Nothing under `tools/`.

## Not run
- No gather.
- No build or flag, so no OFF/ON compare, no `judged score-file`, no whole-movement changed-head count, no `staged.check`, no fast tier. Another lane's pytest was running at start; none was needed here.
- The 2a/2b cases were not put to Sean.
- Brahms whole-movement truth does not exist past p1.
