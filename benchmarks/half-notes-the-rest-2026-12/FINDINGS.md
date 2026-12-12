# 2.444 — a chord's other half notes, read from their ink (STAGED GATHER)

Built OFF behind `OMR_CHORD_HEAD_RINGS` on `lane-2.444` 69155b578 (based on main c57f15857; main not merged). Written by the manager from
the lane's report (hook refused the lane's write). Outputs: `out/lane-report/2444/read2` (Litolff), `read/brahms` in the lane worktree.

## Cause
Most real Litolff half notes still missing are a chord's second, third or octave head the detector never boxed, standing on the stem of a
head it did box (mostly two wind players on one staff). No GATHER reader looked there: the stem-end reader (2.179/2.438) looks only at
stems with no head; the dyad rescue (2.268) needs a detector sub-cut candidate, which most of these have none of.
**Process lesson:** 2.441's split was counted from the record's boxes; a mark the detector never drew files no row. Count losses from the
PRINT (every hollow ring against the written file), never only from the record.

## Split (main c57f15857, Litolff p8/12/13 + context p1; each loss crop-checked at its first place of loss)
| first loss | real halves | stage |
|---|---|---|
| never boxed: a chord's other hollow head on a boxed head's stem | 32 (lower bound; +12 the census missed and the read wrote) | GATHER |
| value from the black box class, or a ledger line through the ring | ~6 | ADJUDICATE |
| refused as claimed by a page claim, dynamic or word | ~4 | ADJUDICATE |
| refused `belongs_to_a_nearer_staff` | 2 (+2 unclear) | ADJUDICATE |
| stem-end or tremolo refusal | 2 (+2 unclear) | ADJUDICATE |
| decided half not written | 1 (p12 1169,816) | EXPORT (2.443) |

## Built (OFF)
Reader `stem_end_heads.chord_rings_beside_head`, wiring `gather.gather_chord_head_rings` after the dyad rescue. Rule: beside a boxed head,
a further ring on the same stem is a head when its white inside leans as a half note's does, it sits a step or more along the stem, and no
box already holds it. Files `source chord_head_ring`, ink-only (any claim on its ink refuses it); written blue. Never: a natural's or
sharp's upright white, a letter, a clef's inside, or the gap a head leaves against a staff line (`closed_by_a_line_alone`, added after
read 1 wrote one wrong pitch: E-flat over a correct D, p12 1271,868). Real-pixel controls (`fixtures/chord_head_rings_2444.npz`): 4 chord
halves fail OFF / pass ON, 7 never-cases unchanged, each guard shown able to fail. Guards measured on the print with the guard removed:
lean stops 16 squares in stem/line grids; ring stops 5 triangles between beam, stem and line; line gap stops 3 fakes, the one wrong pitch,
and 1 real head found through its gap (p13 2181,738). 87 tests pass. Flag row + `docs/data-flow.md` on the branch.

## Page read (`--from gather`, OCR failures 0), Litolff p8/12/13
- +29 half notes written, all blue; every one crop-checked a real chord head (lane's look); 4 pitches checked on pixels, the rest by the box
  on its ring only.
- 1 invented eighth rest removed; 1 chord's upper head quarter -> half (right, white inside, p13 2399,1574).
- 1 correct D5 plain -> blue (p13 2522,730: a duplicate ring from the gap under it joined its chord; the ring itself not written).
- Red bars 55 -> 54. Notes not written 1066 -> 1071 (5 filed rings refused or not written).
- Judged right->wrong 0. One abstained->wrong: Sean's tie 2.166 #18 (p13 bars 104-105) now a slur -- right end correctly on the new ring;
  left end a box holding two hollow heads written as one quarter C (`glyph/13/1/3/2/6`, upstream).
- Brahms p4 unchanged (judged 41/3/0 both arms); context p0 filed one real dotted half under two ledger lines (not counted).

## Left
15 census items unread (whites the lean refuses, chords with no stem by ink at 2.5 sp, lone heads with no boxed anchor: p8 711,2110; p12
400,3417; p12 736,2968; p12 2228,1382); p13 2181,738 unread again; the two-heads-as-one-quarter box p13 `13/1/3/2/6` (2.252 tall split did
not fire); rings filed under an already-boxed head turn their chord blue (p13 2522,730; p8 `8/0/2/15/13`) -- the edge rule that would
refuse them also refuses real heads whose thin rim touches a line (rim + line <= 0.4 sp). ADJUDICATE and EXPORT rows above.
Not verified: not merged with main 068b2b5e1 (2.442 ON); no frozen-sample run.
