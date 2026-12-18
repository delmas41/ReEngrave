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

## Probe A (2026-12-18; a one-hour probe under the gate, the probe's numbers; scripts and sheets under the manager's scratchpad `probe-A/`): ledger group 1, "no detector box for a sign beside the head"
**Cause and lesson.** The label is wrong for about a third of the rows. "Cannot tell from the saved record" counts
every wrong-pitch note as a first loss, and the ledger cannot see ties, so a note tied in from the bar before is
counted apart from the note it hangs on. Trace the carry chain before a ledger label opens a lane.

| the 102 rows, sorted on his truth | Litolff | Breitkopf |
|---|---|---|
| a sign printed on this head | 64 | 1 |
| tied in from the bar before, nothing printed | 26 | 5 |
| carried inside the bar | 3 | 1 |
| the key's own accidental | 2 | 0 |

Of the 27 Litolff tied-in rows followed back: 9 origins are themselves lost, 9 unread, 2 wrong another way, 7 right
(the sign read, the tie not carried -- 2.595's ground). Groups 13 and 30 are the same fault by sign kind.

- **Line 1, the one situation: a natural printed before a head** (his truth rows where a natural follows a key flat;
  unchecked on the print but for about 32 crops). Litolff 64 lost of 246 (153 right, 18 wrong another way, 11
  unread); Breitkopf 1 lost, 150 right. Sharps (21 / 1) and flats (6 / 3) are smaller. Distance from the barline does
  not separate the lost (about 30% in every band).
- **Line 2, the rule: Sean's already** (2026-12-17, 2.599): *"some sort of rectangular box with an ink on the left
  side above and the right side below is a natural sign. It is not rounded like a notehead and may or may not have the
  hollow window."*
- **Line 3, a fresh dry run on the ink FAILS on Litolff:** the probe's own finder reads 1 of 64 lost and 5 of 150
  right and fires on 22 of about 2,640 empty places (the 1-bit scan fuses the sign with barline and staff lines);
  on Breitkopf it reads the 1 lost and 119 of 150 right, 0 of about 660 empty places.
- **Verdict: no new lane.** The situation is 2.599's natural rule (`OMR_ACCIDENTAL_FILLED_NATURAL`, built, OFF; the
  lane's 34 right of 36 new on six Litolff pages), which should cover about 28 to 34 of the 64. Manager (OURS): 2.599
  no longer waits for 2.593; its rounds 1-3 (`f190f2457`, one file, free of lane-2.593) get their full page-sample
  read on their own.
- **Back to the ledger:** about 30 naturals unread by the same fault after 2.599; 7 Litolff ties not carried across
  the bar (2.595); sharps and flats before the head 31 rows (2.599 round 2 found no kept-side contrast to build on);
  carried inside the bar 4, key-only 2 (unchecked). **For the ledger tool:** follow a tie back so a tied-in note hangs
  on its origin and is not a first loss.

## Probe B (2026-12-18; the probe's numbers, from his truth text and its own 600-dpi rasters; `probe-B/` in the manager's scratchpad): ledger group 3, Litolff notes "never boxed"
**Cause and lesson.** 45 rows, Litolff only: 32 a hollow head sharing a stem with a chord mate, 5 a lone half note, 8
black heads. The detector draws no head box and no later reader files a note without one. This is the fourth time
the same likeness has been met (2.571, 2.573, 2.574, this probe); the gate stopped a fourth lane on it.
- Line 1: hollow head on a shared stem -- Litolff 576 in his truth, 382 right, 32 lost here (162 wrong or lost at
  other stages); Breitkopf 18, 17 right, 0 lost here (the situation occurs there and is read).
- Line 2: Sean's already (2026-12-16, page-facts): worn heads whose ink stops short of the stem are still hollow
  heads -- "There's really nothing else they could be"; never a filled head, a flag, a slash across a stem, blank
  paper. Litolff only; not confirmed on another publisher.
- Line 3 FAILS: 2.574's slit rule on the ink reads 10 of the 45 (16 of 32 without the stem restriction) and invents
  61 on a stem that already carries a read head (163 in all on six pages; 11 of a random 12 are slur wedges, letters
  of ff / cresc., beam wedges). Knock-out floor: re-finds 284 of 631 read-right hollow heads.
- Verdict: NO LANE. Ink alone cannot tell this head from the other white slits on the page. Back to the ledger: the
  32 + 5 + 8 with their places; 10 of them lie under another mark's large box (dynamic 5, slur 2, tie 2, other).
- For the ledger tool: the baseline's mini-record carries no ink reads (`lean` False), so "never boxed" could not be
  told from "read from ink, lost later"; the re-saved baseline carries them.

## Probe C (2026-12-18; the probe's numbers, by its own look at crops -- not checked by Sean; `probe-C/`): marks "kept where nothing is printed"
**Cause and lesson.** The label is wrong for most of the group: "kept where nothing is printed" only means "extra
against his truth"; none was blank paper. Of 41 note and rest rows, about 30 are a clean printed head or rest, 8 are
stem, flag, beam or slash ink or the hook of an f, 3 unclear. 15 of the 41 have a twin: the same pitch lost
elsewhere in the same bar (written at another beat) -- a timing fault, not an invented mark. 8 more are a head box
lying also in the neighbouring staff's cell.
- Largest ink situation: the letter of a printed word boxed as a dynamic -- Litolff p8 "sempre più" 9 rows, Horn 274
  p before "cresc." 1, Breitkopf Contrabass "cresc." 1 (Breitkopf "più f" 9 more rows are the scorer's phrase, set
  aside). NO WORD CLAIM EXISTS over those letters: the text reader never boxed the word, so there was nothing to
  consult. A neighbouring-ink rule reads 10 of 10 but would hit 105 of 1073 real dynamic boxes (ff, sf, mf): no rule.
- Fermata: 4 of 6 invented fermata boxes sit on a black head (fill 0.80-0.87; 88 real ones reach at most 0.59). X = 4.
- Verdict: NO LANE. Back to the ledger: about 30 real heads and rests whose bar's time slid (with groups 8, 11, 19:
  one question -- what makes a bar slide); a word the text reader never reads lets its letters become dynamics (the
  words question, with 2.588's leftovers); staccato 15 rows (which box is extra unknown; a speck-size rule untried);
  4 fermatas on a head; 3 clef rows.

## The ledger on the fresh shared reading (2026-12-18; baseline 6937ae882, the manager's run; `summary_baseline_6937ae882_managers_run.txt`)

The first run with all nine of his truth pages: the sixteen-page shared reading saved on main 6937ae882 (Litolff 2850 s,
Brahms 6617 s, serial) for Litolff pp 2,4,6,8,9,10 and Brahms p4, plus the two companion pages (Litolff p3, Brahms p1) read
the same way by `loss_ledger companion`. Totals AGREE with `bar_truth score` on every kind and page.

- First losses 1058 (hidden 462); 597 more items hang on them; right 12862.
- By stage: ADJUDICATE 568, GATHER 290, EXPORT 122, after GATHER 41, cannot tell 27, EVALUATE 10.
- Largest groups, by the record's own words (a label, not yet a likeness -- probes A-C found a third or more of each probed
  group mislabelled): no sign read before the note (Breitkopf 10 / Litolff 91); no box at a note's place (0 / 47); a head box
  kept where nothing is printed (6 / 31); words the text reader read nothing for (18 / 12 and 4 / 11); a pitch written at
  another beat (6 / 23); a step off with the box at our height (0 / 29).
- Not comparable row for row with the run on e05e3d7a6: that run had no companion pages for this commit and three lanes
  (2.598 dots, 2.600 whole rests, 2.588 echo) have landed ON since.
