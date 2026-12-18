# 2.601 -- the loss ledger as one command (2026-12-18; a tool, nothing in the pipeline changed)

STAGED. `python3 -m tools.omr.staged.loss_ledger` (lane `origin/lane-2.601` ec29bc155, Opus): every item of Sean's bar truth
that a SAVED read does not write right, the first losses each with the stage we first lost it, the reader and its reason word,
from the mini-record + symbols + arc extra only, matched by place; grouped by (kind, stage, reader, reason), both publishers
side by side. Built from 2.592's hand ledger. The lane's run: baseline e05e3d7a6 (Litolff pp 2,4,6,8,9,10; Brahms p4) + the
12-17 main read for Litolff p3 / Brahms p1. Numbers are the lane's unless marked.

MANAGER'S OWN RUN (2026-12-18, from the lane's worktree, the newest baseline only, 5 seconds): totals AGREE with
`bar_truth score` on every kind and page; 891 first losses (hidden 419), 504 more hanging on them, 10,108 right; by stage
ADJUDICATE 384, cannot tell 228, GATHER 124, EXPORT 73, after GATHER 72, EVALUATE 10
(`summary_baseline_e05e3d7a6_managers_run.txt`). The lane's 8 tests pass.

## Cause and process lesson
The saved read every lane already has keeps the glyph boxes and five verdict kinds and nothing else; 342 of 1,093 first
losses (31%) cannot be traced from it -- words, hairpins, signs, tremolos, the arcs of a read with no arc extra. LESSON: a
lane chosen from the ledger is only as good as what the read keeps; the missing fields cost about 2.7 MB a page lean, while
the mini-record spends 20-45 MB a page on `considered` lists.

## What it says (first losses, Breitkopf / Litolff; with Litolff p3 and Brahms p1 added)
1,093 first losses (hidden 492), 597 hanging on them, 12,828 right. Of those it can trace: ADJUDICATE 440, GATHER 133
(never boxed / boxed as another kind / inside another note's box), after GATHER and stage unknown 80, EXPORT 87, EVALUATE 11.
About four in five traceable losses were boxed or read and lost AFTER GATHER (2.592 found 64%). Breitkopf loses MARKS
(words 32 cannot tell, hairpins 23 cannot tell, a dynamic written where none is printed 20 -- 17 from a detector `dynamicF`
box; notes only 55); Litolff loses NOTES (a step off 73 + 22 further, never boxed 47, rests never boxed 42 -- 17 of them the
other player's printed whole rest, crop-checked). Top groups in the summary file.

## Proof
1. Totals equal `bar_truth score` per plate, page and kind (104 keys, 0 differ; 1,690 lost, 12,828 right); a dropped or moved
   row is caught (test).
2. 2.599's 123 lost signs and 2.600's 58 lost rests all matched by place. The ledger names no stage either contradicts. It
   cannot split 2.599's groups A/B/C (the ink reader's signs are not saved: "cannot tell"). DISAGREES on 5 of D's "bound
   elsewhere": its one-step box-centre window takes a stacked neighbour's sign -- 2.599 (the sign's own filed height) is
   right; worded "within a step" now. More exact than the manager's 2.600 pre-check on 11 rests (crops A1, B3, C3).
3. Fast-tier fixture cut from the real read (Litolff p2 Fl/Ob bars 17-22): 8 tests, each control shown to fail.
4. About 7 s, under 1 GB, deterministic over hash seeds.

## What the saved read lacks (rows it would settle; lean cost per page)
accidental 152 (0.20 MB) | pitch 125 (0.34) | mark reading 120 (0.43) | words 100 (0.06) | ink reads 90 (0.58) | arc trace
79 (0.49) | articulation 68 (0.02) | slash 19 (0.17) | clef 11 (0.01) | grace 10 (no field exists).

## Cautions (OURS)
Place by the written notes' own boxes (beat x from the system's column, height from the staff's written notes): a box-centre
measure, never a read of the mark. "Decided, not written" names the bar's red reason, which may be another mark's. Nothing
checked on the print beyond the crops named. The p3/p1 read's commit is not confirmed. No third publisher.

## Manager (OURS)
The ledger is a place to START a probe, not a verdict: its groups are our readers' reason words, and CLAUDE.md section 6
still asks each lane for one ink situation counted both ways and a dry run. Sent back for one finishing round: keep the
lean verdict fields in the saved read so "cannot tell" shrinks before the baseline is next re-saved.

## Round 2 (2026-12-18, Opus; `origin/lane-2.601` 8998d3dd8; the lane's numbers; the manager ran its 15 tests, `staged.check` (TOTAL 246, status ok) and the ledger on the old baseline -- byte-identical to round 1)

### Cause and process lesson
Round 1's "cannot tell" (31% of first losses) was the saved read, not the pipeline: the mini-record kept five verdict
quantities and dropped the reads that name a stage. Keeping them without their evidence lists costs about 10% a page.
LESSON: a saved read keeps what its own reports need to name a stage.

### Built (STAGED tooling only; no reader, flag or written file changed)
`lane_report.lean_reads` -> the mini-record's last key `lean_reads` (LEAN_GROUPS: accidental, pitch, mark reading,
words, ink reads with no box, arc trace, articulation, slash, clef, rest refusal; counted pages; no considered/used/
correlated/basis/excluded lists; detail values over 400 chars dropped and named). `.extra.json` always written.
Old readers read the same arrays (`test_lean_reads_2_601`). The ledger reads them, falling back to "cannot tell" on an
old read. `loss_ledger companion --pages litolff:3,brahms:1` reads the truth pages outside the frozen sample beside a
baseline (two small gathers, saved under `<plate>/companion/`); the ledger takes it by default. `loss_ledger.py`
registered in `reach.py` as a derived check.

### Proof: Litolff p6, one new read scored with and without its lean reads
| | without | with |
|---|---|---|
| first losses | 166 | 166 |
| cannot tell | 53 | 2 |
| boxed, then lost | 14 | 6 |
| rows naming a missing field | 122 | 5 |
Accidentals (41) against 2.599's p6 rows (40 of 40 matched): its group D (read as a sign, 15) -> 12 named sign reads
(bound here, read as b 3 / sign box, height never read 3 / owner left open 3 / ink-read sign left open 2 / bound to
another note 1); groups A+B+C (25) -> no sign read 17 / the sign's place boxed as a head 8. A, B and C are not told
apart (an ink question; the ink reads are not saved). Mini-record +3.0 MB on that page (29.2 -> 32.2 MB).

### Not verified
Brahms; the companion on the shared baseline root; the adjudicate-mode arm writing lean reads; the full-baseline size;
the new word / dynamic / clef rows on the print; 3 group-D signs the ledger calls "no sign read".
