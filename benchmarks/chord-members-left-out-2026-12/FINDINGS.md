# 2.523: chord members still left out after 2.469. STOPPED AFTER THE TRACE (nothing built). STAGED GATHER / ADJUDICATE / EXPORT

## Cause and process lesson
**Cause.** Today's main already writes most of 2.490's 24 notes. Of the 24: 10 are now right, 3 are now written wrong, and 11 are still out. The chord members still out on Litolff p2 + p3 are 16 in all (the 11 plus 5 not on 2.490's list). They do not share one cause. By first loss:
- 7 lost as a twin, through four different rules.
- 4 where 2.469's rescue refuses a sub-cut candidate.
- 3 read right and then dropped on value.
- 1 boxed as a rest.
- 1 under tremolo slashes.

The twin cause also falls apart when you look closer. Only ONE of the seven twins is two real heads a step apart that got merged (Viola p3 49). The rest are one box drawn over two heads, or two boxes on the same head while the real other head has no box of its own.

**No cause reaches 8 of the notes still out, so I stopped after the trace, as the brief says.**

**Process lesson.** 2.490's "6 twins refused though a step or more apart" was a count of refusal labels, not a measure of where the boxes stand. Measured by box centres on the record, five of those refusals sit 0.17-0.5 sp apart: one head boxed twice. A first-loss label that names a rule has to be checked against the distance and margin the rule actually tests before it sizes a lane.

A second point: 2.469's `dyad_step:*` refusals record no signed margin (no `own_step` distance, no width), so "how close did it come" cannot be read from the record. Rule §4 ("a refusal says how close it came") is not met there.

## The reads (today's main 07a529ade)
- Small page gathers in the lane worktree: Litolff p2, p3 (`off23`) and Brahms p1 (`boff1`), `--dpi 600 --weights auto --route-weights --cell-map`, `OMR_SURYA_KEEP_ALIVE=0`. Both reads logged 0 "worker silent for" lines.
- Scored with `bar_truth.score_file` (the fixed scorer).
- Files are in `/private/tmp/claude-501/s/939606582134/scratchpad/q523/`: `off23.*`, `boff1.*`, trace scripts `trace.py`, `fates.py` (export fates), `cands.py` (detector cache raw candidates, 2.267's `cachelook`) and `n24.py`.

## Which of 2.490's 24 today's main writes
- **Right (10):** Cl 19 A4 (blue), Hn 32 E5 at beats 1 and 1.5 (blue), Ob 45 Eb5 (blue), Bsn 40 C3 (blue), Tpt 52 C5 (blue), Vn I 20 C5 (blue), Cl 47 A4 (blue), Va 46 (both members right), Va 47 (both right).
- **Written but wrong (3):**
  - Fl 48 D6, written C6 (blue, one step off).
  - Va 52 Gb3, written G3 (flat not carried).
  - Va 55 Gb3, written G3 (blue, flat not carried).
- **Still out (11):** Hn 32 E5 at beat 0.5, Ob 41 G5, Cl 55 Ab4, Hn 50 D5, Vn II 20 C5, Bsn 48 D3, Ob 49 G5, Bsn 82 Ab3, Va 48 D3, Va 49 F3, Cl 18 C#4.

**Other chord members out on these pages today (partner written):**
- Vc 19 C4, marked
- Ob 48 F5, hidden
- Hn 48 D5, marked
- Va 45 Eb3, hidden
- Cl 53 F5, marked
- Bsn 67 G3, marked

Bsn 82 (Ab3 and C4) has both members out, so the scorer counts it as "note missing alone".

**Brahms p1:** 9 chord members out with a partner written: Flute 12 x4, Oboe 9, Clarinet 13 x2, Bassoon 11, Horn 8. All 9 are in red-marked bars, and their first losses are bar-level (rest/value, shifted, written as a rest, two steps off). I did not trace them; none is hidden.

## The chain, one table of first causes (Litolff p2 + p3, the 16 with a partner written)
Sheet indices are in brackets. Distances are box centre to box centre, in staff spaces (sp about 16 px).

| first cause | n | notes (chain) |
|---|---|---|
| **Twin / one-identity drop** (a box exists at the place, export drops it as a duplicate of its partner) | 7 | Va 49 F3 [14]: 2.469 head (score 0.187, read F3) merged with its partner by the page-head partition (`page_heads.same_head`), dropped `mark_group_duplicate`. The two boxes are **0.84 sp apart**, against the rule's 0.9 (**margin -0.06 sp**), and the partner box is 1.61 sp tall, against the 1.6 cap (**+0.01**). The one real step-apart twin. |
| | | Ob 49 G5 [10]: two low-confidence boxes (0.121 / 0.113) 0.28 sp apart = one head boxed twice. The G5 head above has no box. |
| | | Cl 18 C#4 [0]: two boxes 0.5 sp apart, one dropped `mark_group_duplicate`; a third box (0.317) refused `on_a_dynamic_letter`. |
| | | Ob 48 F5 [5]: a second; a chord-ring rescue box (score 0.05) is 0.4 sp from the G5 box, merged as one head. |
| | | Vn II 20 C5 [2]: one detector box 7 sp tall over head and stem (0.288), dropped as a duplicate of the head box. |
| | | Bsn 48 D3 [6]: one low-confidence box 3 sp tall over both heads (0.164), `notehead_is_a_duplicate_box`. |
| | | Bsn 67 G3 [15]: box 2.04 sp tall (0.403), `stacked_head_duplicate`, keeper lead margin -0.042. |
| **Sub-cut candidate, 2.469's rescue refuses it** | 4 | Ob 41 G5 [4]: candidate 0.190; `dyad_ink:stem_not_at_the_ink_edge`, then `dyad_step:a_read_head` (G5 touches Bb5 above). |
| | | Cl 55 Ab4 [12]: candidate 0.227; `ink_centred_on_another_step` (steps 4 and 6), `not_a_head_wide` (step 5). No margin recorded. |
| | | Hn 50 D5 [13]: candidates 0.16 / 0.05; a second: `across_the_stem` (by design: 2.469 reads same-side heads only), `no_stem_through_a_boxed_head`. |
| | | Va 45 Eb3: candidate 0.125; `another_mark` / `no_stem_joins_it` / `a_read_head`. No partner note was matched at its onset. |
| **Read right, dropped on value** | 3 | Vc 19 C4 [3] (box 0.836, pitch C4, `duration_narrowed`); Hn 48 D5 [7] (box 0.472, D5, `duration_narrowed`); Cl 53 F5 [11] (box 0.521, `chord_value_undecided`, also read G5). All three are in marked bars. |
| **Boxed as a rest** | 1 | Hn 32 E5 at beat 0.5 [1]: the square-cut black head is boxed `restWhole` 0.36 / 0.35, refused `rest_has_a_stem`. The best head candidate there is 0.167, 1.5 sp off. |
| **Under a tremolo slash** | 1 | Va 48 D3 [9]: detector box 0.553 refused `tremolo_slash_crosses_stem`; chord-ring box refused `stem_end_ink_unladdered`. |

- Every one of the 15 places I looked at in the detector cache HAS a head-class candidate (raw, before NMS): scores 0.11-0.84. No case is "no candidate at all".
- Head ink claimed by something else: Cl 18 (a dynamic "p"), Va 48 (tremolo slashes), Hn 32 (a rest box).

## The false side
Only the twin rule had a loosening worth measuring. I counted every pair of head boxes in one page-head group whose centres stand 0.7 sp or more apart, each box no taller than 2.2 sp, over p2 + p3. **5 pairs:**
- 1 real other head: Va 49, the case above.
- 2 cross-staff copies of the Cl 18 heads (both owned by another staff).
- Flutes 44 (both boxes already refused by the stem-end rules; not a twin loss).
- p3 glyph/3/1/5/5/1 with /5/4, 0.74 sp apart: not looked at on the print.

So a loosened twin rule reaches at most 1-2 of the notes still out. The 2.469 loosenings reach at most 4, and Hn 50 needs the across-the-stem case that 2.469 rules out on purpose: that is where an accidental's upright stands (Brahms p6/p11). I did not measure the false side of the 2.469 loosenings further, since no cause can reach 8.

## The rule and its never
None built.

## The landing test, line by line
Not run: nothing was built, so there is no OFF/ON. Every line stays unmeasured: 8 chord members unwritten->right, right->wrong 0, no new extra note, judged right->wrong 0, red bars, the seeded 12, and the fast tier.

## Sheets
`/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2523-sheets/sheet1_litolff_p2p3_chord_members_left_out.png`: print only, 15 crops. Each is numbered at its top left with the index used in the table above, the bar and the missing pitch, with its partner pitch in brackets. This is my look, not tiles for Sean.

## Branch
`lane-2.523`, pushed to `origin/lane-2.523`; it equals `origin/main` 07a529ade (no commit: no code, and the hook refuses FINDINGS under benchmarks/).

## Not run
- Any build or OFF/ON read; the fast tier.
- Whole-movement replay.
- The Brahms p1 chains (all marked, bar-level losses).
- The print look at p3 glyph/3/1/5/5.
- Signed margins for the `dyad_step` refusals (the record does not hold them).

## Where it could go (manager's call)
The 16 are spread over five owners. The largest piece that one function holds is 2.469's sub-cut rescue (4). Next is the value drop of a read, right-pitched chord member in a marked bar (3; `duration_narrowed` / `chord_value_undecided`, the 2.89 "one stem, one value" path).
