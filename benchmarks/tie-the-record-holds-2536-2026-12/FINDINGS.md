# 2.536 -- a tie the record holds is written: one EXPORT reader of "tie or slur, and between which heads"

STAGED, EXPORT only. Lane agent (Opus), 2026-12-15. Branch `lane-2.536` (from origin/main e7e066d15). Re-exports of the three saved
whole-movement records only (`library/_shared-records/`: `beethoven5-litolff-mvt1-whole-20261213-night`, `brahms1-breitkopf-mvt1-whole-20261213-night`,
`mozart40-barenreiter-mvt1-whole-20261214-third`); no gather, no page read.

## Cause, and the process lesson

CAUSE. Every tie the record decides between two heads that the file does not write at both heads is lost at EXPORT by a refusal that
writes nothing and marks nothing -- never by a tie written at one end. Across the three movements 2461 of the record's ties are written at
both heads, 0 at one end only, 1 as a slur; the rest are refused whole. The two largest refusals: (A) 104 old-path pairs (`Q.TIE_PAIR`
made from a box and the heads beside it) that the export retires by Sean's 2.305 r9 ruling (no old reader beside the new one) -- the two paths
disagree and the new one wins by having bound nothing; (C) 51 ties whose two heads `voice_of` puts in two voices (a held note tied into a bar
the staff divides into two voices), refused `tie_ends_in_two_voices` with no mark. The orphan tie ends the file does hold (46) are not lost
ties: they are ties written at both heads whose voice stream breaks between them (a rest between, 13 starts; the writer put the stop in
another voice, 5; another note between, 5).

THE NAMED CASE (Litolff p3 Horns bar 68, 2.529 round 2's control). The page pass never bound this tie in either arm (its run `abstained`,
left end `end_far_beyond_head`, margin -0.19 sp); the tie lived only as the old pair `3/1/3/3/1 -> 3/1/3/4/x` (reasons `paired` and
`paired_by_page_binding`). The arriving half of the tie is one detector box at the left edge of cell 4 (`[980,2879,1027,2915]` in ON,
`[979,...]` in OFF), and it runs past the head into the start of the NEXT tie (`4/3 -> 5/3`). In ON (cell edge 979 -> 980) that box is
counted a witness of the next tie's WRITTEN run; in OFF of this tie's abstained run. `_pair_arcs` (now `_arc_reading`) drops every old pair
any of whose boxes a written run replaced (`page_arc_tie_pairs_replaced`; `page_arc_bind.plan_of`'s `replaced` = a box any of whose runs is
written) without asking whether that run joins the same two heads -- so in ON the Horns tie is deleted by another tie. Across the three
movements this rule drops 11 pairs that carry `paired_by_page_binding` (Brahms 10, Litolff 1) and 23 old pairings that retirement would drop anyway.

PROCESS LESSON. The brief expected the symptom "one end alone" (orphans) and a cause in the five double-fed consumers. The count shows the
record's ties reach the file whole or not at all, and the consumers combined the two paths identically in four of five places -- the
fifth (`_decide_wind_voice_bars`) disagreed, silently, and only changing it showed where. Count the loss against what the record holds,
tie by tie, before naming its symptom; and an "inline combine" is found by making it one function and seeing whether the output moves.

## Step 0: the count (no code; main e7e066d15, the three records re-exported)

"Decided" = a standing decided `Q.TIE_PAIR` pair (old path) or a WRITTEN `Q.PAGE_ARC_BINDING` tie run (new path), keyed by its two heads.
What the file writes at those two heads, first cause by the code:

| first cause (where) | Mozart | Litolff | Brahms | total | already held by |
|---|---|---|---|---|---|
| written as a tie at both heads | 128 | 575 | 1758 | 2461 | |
| written at ONE end only | 0 | 0 | 0 | 0 | |
| written as a slur | 0 | 1 (two pitches) | 0 | 1 | 2.512 (a chord's second tie as a slur) |
| A old box pairing retired, no page binding (`_retire_old_tie_pairs`, 2.305 r9) | 5 | 49 | 50 | 104 | ruling, not a fault |
| B its box witnesses a written run on OTHER heads (`page_arc_tie_pairs_replaced`) -- pair carries `paired_by_page_binding` | 0 | 1 | 10 | 11 | new (Horns 68 is this) |
| B' same, old pairing only (retirement would drop it anyway) | 1 | 10 | 12 | 23 | |
| C ends in two voices (`_record_tie_spans`, `tie_ends_in_two_voices`; no mark) | 11 | 3 | 37 | 51 | new |
| D two pitches at the ends (`tie_pitch_contradiction` / `tie_spelling_differs`; never written as a tie) | 1 | 21 | 9 | 31 | 2.474 / 2.512 (a pitch upstream) |
| E end moved to its mark's written box (2.290 r4), then refused (two voices or two pitches) | 0 | 5 | 0 | 5 | |
| F an end head not in the file (placement fate): duration narrowed | 0 | 4 | 18 | 22 | 2.484 / 2.493 (the note's loss) |
| F chord value undecided / mark-group duplicate / unread / no pitch / duration abstained | 2 | 6 | 2 | 10 | 2.474 / 2.493 |
| raw `Q.TIE_PAIR` pairs / written page-run ties / export's tie set | 145 / 126 / 142 | 576 / 572 / 615 | 1742 / 1757 / 1824 | | |

The wind and brass voices rule (2.519, ON since 12-14) is not a first cause of its own: 3 of the 51 C pairs (Brahms) have an end in a bar
that rule wrote as two voices; the other 48 are voices from the general voice split. The unison copy and a dropped chord member show up
only inside F and E. All 51 C pairs lie within one system (49 across one barline, 2 inside one bar); crossing a system or page was not
counted separately for the other causes.

Orphans IN THE FILE (main), by the brief's definition (a tie stop with no tie start on its pitch in the previous note of its voice, and the
reverse): tie ends Mozart 10, Litolff 4, Brahms 32 = 46; what stands after each orphan start: a rest in the voice 13, the stop written in
another voice 5, another pitch 5. Slurs: orphan starts / stops Mozart 0/0, Litolff 0/0, Brahms 2/2.

Sean's three pages (bar truth, main): Litolff p2+p3 tie items right 83 / wrong 27 / unread 32; of the 59 not right: no tie in the record there
27, the record's ties there all written (the loss is a note's) 19, A retired 6, D two pitches 3, F 3, B 1. Brahms p1: right 93 / wrong 14 /
unread 17; of 31: notes' loss 22, C two voices 3 (Flute 11, Bassoon 12 x2, by cell), F 3, A 1, B[pb] 1 (Violin 16), no tie in the record 1.

## Step 1: the refactor -- IDENTICAL on all three records

`export._arc_reading(rec)` is the one place the old path (`Q.TIE_PAIR`, `Q.ARC_KIND`'s page binding) and the new one
(`Q.PAGE_ARC_BINDING`) meet; it makes its record reads in its own body and returns `plan`, `record_ties` (the record's pairs), `ties` (the
pairs the file is to write), `pa_ties`, `slurs`, `counts`. `_place_arcs`, `_page_bound_slurs` (now given the plan), `_pair_arcs`,
`_decide_wind_voice_bars` and `_page_arc_plan` (kept as a view, tests call it) read through it. No flag.
- MusicXML, LilyPond and coverage JSON byte-identical to main on Mozart, Litolff and Brahms (`cmp`; also both arms of the two 2.529c Litolff p3 records).
- `python3 -m tools.omr.staged.check`: 251 -> 247; `flow_map` double_fed 5 -> 1 (the one listed is `_arc_reading` itself, by design:
  the meeting point); every other line unchanged.
- ONE DISAGREEMENT KEPT, NOT HIDDEN: `_decide_wind_voice_bars` (2.519) asks "would a tie or slur join two voices" of the RECORD's raw pairs,
  including the old pairings the file never writes (A, B'); `_pair_arcs` writes only `ties`. Reading `ties` in the wind rule too changes
  the file: Mozart 0 bars, Litolff 9 (Flute 49 and 298, Clarinet 141, Bassoon 344-345, Horn 101-102, 401, 464 -- Flute 49 is on Sean's p2),
  Brahms 7 (Oboe 456, 505; Bassoon 53, 314-315; Horn 183, 184): in those bars a retired old pairing gave a wind bar back to one voice.
  Step 1 keeps the wind rule on `record_ties` (byte-identical), so the one function serves both views; which view the wind rule should
  read is a decision, not made here (not measured on his pages).

## Step 2: `OMR_TIE_FOLLOWS_ITS_HEAD` (default OFF) -- built for cause C (51 >= 20)

THE RULE: a tie the record decides between two notes of one pitch is written on both notes, whichever voice each note is written in.
NEVERS: never between two pitches (refused before, unchanged); never with a bar between the two notes (page-facts: a tie joins two
ADJACENT notes; added after the first ON read wrote Mozart p13 bars 177 -> 179 across a whole bar); never a tie the record does not hold;
never one end alone (both heads are in the part, or nothing is written and 2.343's mark stands). Counted `tie_written_across_two_voices`.
`_record_tie_spans` only; docs/flags rows; tests `tools/omr/tests/test_tie_follows_its_head_2_536.py` from real rows (Brahms p1 Flute 11
written; Litolff p3 Oboes 66 two pitches stays unwritten; Mozart p13 177 -> 179 stays unwritten; Horns 68's replacement pinned on the reader).

## The measure (re-export OFF = main, ON = flag on; the same stages, the same records)

| | Mozart | Litolff | Brahms |
|---|---|---|---|
| ties written | 128 -> 138 | 581 -> 585 | 1812 -> 1848 (starts 1817 -> 1857) |
| bars changed | 14 | 6 | 53 |
| orphan tie ends, the brief's per-voice definition | 10 -> 22 | 4 -> 8 | 32 -> 91 |
| orphan tie ends, by pitch in any voice (same or next bar) | 0 -> 0 | 6 -> 6 | 2 -> 2 |
| orphan slur ends | 0 -> 0 | 0 -> 0 | 4 -> 4 |
| red bars / blue marks | 0 / 322 same | 203 / 1670 same | 260 / 1515 same |

- `bar_truth compare` Litolff p2 + p3: every kind 0 moved; right->wrong 0, unwritten->wrong 0.
- `bar_truth compare` Brahms p1: tie wrong->right 1 (Flute 11 beat 0.5 Ab5, in a marked bar; it now carries no mark), nothing else; right->wrong 0,
  unwritten->wrong 0; ties he says are NOT tied and we write: 4 -> 4 (the same four, Bassoon 11 x2, 13, Horn 8 -- not this rule's).
- `judged score-file --doc litolff`: RIGHT -> WRONG 0, other changes 0. `--doc brahms`: RIGHT -> WRONG 0, other changes 0.
- check 247 with the flag in the tree (unchanged from step 1).

## The landing test, line by line

1. Step 1 byte-identical on three records -- PASS (MusicXML, LilyPond, coverage; Mozart, Litolff, Brahms).
2. Step 1 check total lower -- PASS (251 -> 247; double_fed 5 -> 1; nothing rose).
3. Step 2 orphan tie ends fall by at least 20 -- FAIL. By the brief's per-voice definition they RISE 46 -> 121: a tie written across two
   voices is an orphan by that definition by construction. By pitch in any voice they hold 8 -> 8. The cause the line expected (one end
   alone) holds 0 ties on the three movements.
4. Nothing right -> wrong on his pages -- PASS (bar truth 0 on Litolff p2, p3 and Brahms p1).
5. judged right -> wrong 0 -- PASS (litolff 0, brahms 0).
6. At least four ties his bar truth holds that the file lost and now writes -- FAIL: 1 (Brahms p1 Flute 11). Cause C has 2-3 rows on his
   three pages (Brahms p1 only); the Brahms p1 Bassoon 12 F3 pair is written now (start voice 2, stop voice 1) but bar truth still scores that tie unread (`note missing alone`: the note's loss comes first).
7. Two he says are not tied stay untied -- PASS in the sense the tool can show: no new tie on any of his bars (his four "not tied" items are
   unchanged and not this rule's).
8. Fast tier -- PASS after regenerating docs/data-flow.md: one run on the step-2 tree, 13386 passed, 1 failed: `test_flow_map_2_331::test_the_committed_page_is_a_fresh_build`, a stale generated page because the refactor changed the gaps from 31 to 27. Regenerated (`python3 -m tools.omr.staged.flow_map`) and committed; `test_flow_map_2_331.py` re-run alone.

## Branch, files

- Branch `origin/lane-2.536`: step 1 6fc57686b; step 2 cd8e3f713 (flag, nevers, tests, flags doc); then docs/data-flow.md regenerated and this file, in the commit that adds it.
- Scripts and outputs (not committed): `/private/tmp/claude-501/s/939606582134/scratchpad/2536/` -- `s0.py` (the count: an instrumented
  re-export), `arm.py` (a traced arm + orphan count), `orph2.py`, `orphcls.py`, `truthmap.py`, `mdiff.py`, `horn68.py`, `h68b.py`; `base/`
  (main's three exports), `ref1*/` (step 1), `ref2*/` (the wind-rule variant), `arms/` (traced OFF / ON).

## Not run / not done

- No print look at any written cross-voice tie (the 50 new ties outside his pages are unchecked on the print); no tiles to Sean.
- LilyPond under ON not checked: a tie whose stop is in another voice is most likely dropped by LilyPond (a tie joins notes of one voice there).
- Which notation programs import a MusicXML tie between two voices was not tested.
- The wind-rule variant (`ties` instead of `record_ties`) was not scored on his pages.
- Cause B (11 pairs with a page binding dropped by another tie's run) not built: under 20.
- Cause A (104) is Sean's 2.305 r9 ruling; 6 of his Litolff p2/p3 tied bars and 1 of Brahms p1 sit in it (record pair, retired).
