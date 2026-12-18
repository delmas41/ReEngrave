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

## Probe G (2026-12-18; the probe's numbers, sorted from `ledger.csv` and his truth text; only Brahms p1 and Litolff p6/p9 rows were opened on the print -- the rest unchecked; `probe-G/` in the manager's scratchpad): words lost, ledger groups 4 and 16 and every other `word` row (85 first losses: Breitkopf 46, Litolff 39)

Cause: the word group is a bag, not one situation, and the saved reading holds no text-reader output at all (the mini-record has
detector boxes only), so the labels "no_ink" / "no_reading" cannot be checked from it. Process lesson: a word probe needs the
text reader's candidate strings saved with the record -- 2.588's "keep refused readings" (built, OFF).

- Not playing words, 16 rows: Brahms `accent` 10 (p4 Cello 59-62, Violin/Viola 66-68, Horn 74), Litolff `ten` 2, trill-line
  start/stop 2, `fermata2` 1, `free-time` 1 -- marks the scorer files under "word"; a kind question, not a reader's.
- Right ink read, spelled differently from his truth, about 20 rows: `a 2` against `a2` (6), `piu`/`piuf` against his one phrase
  `piu-f` (8), `'cresc.'`, `pesan te`, `pesanté`, `cres`, `sempre a`, `Bassi.` -- scorer / truth spelling, the truth session's.
- Words we wrote where his truth has none, 12 rows: Litolff `faster` 6, Brahms `a pizz` 2, part names (`vcl`, `basso`,
  `pesante`) 4 -- 2.588's ink test and 2.303.
- Unread words, about 25 rows: the same word printed down a system and lost on EVERY staff, 15 (Brahms `arco` / `espr` p1 bars
  11 and 15: 7; Litolff `sempre più` p8 bar 217: 4; `cresc.` p2 bar 18: 2; `pizz` p9 bar 254: 2 -- stacked words touching slurs,
  hairpins and beams); the player number `1.`, 4 (no reader); singles 15.
- Gate: line 1 cannot be counted both ways (no text-reader output saved to say where the same stacked word is read right);
  line 3 cannot be dry-run without the text reader. NO LANE. One cheap experiment that would settle the largest part: run the
  text reader on the staves of those 15 unread-everywhere rows, saving every candidate string and its crop.

## Probe D (2026-12-18; the probe's numbers, from his truth and our written file; 8 lost bar-start rests opened on the print, the rest unchecked; `probe-D/`): marks "written at another beat", ledger groups 3, 5, 12, 13 (97 rows)

Cause: the label is a symptom, not a cause. The 97 rows sit in 61 staff-bars; in 17 the written onsets and voice lengths equal
his (the time did NOT slide -- the label is the ledger's matching). In the 44 that slid the first wrong thing in the bar is:
an extra head 12 (a tremolo-slash bar 3, a grace kept as a note 2, extra chord members / duplicates), a bar-start rest never
read 9, a wrong value 6 (3 long, 3 short), a note lost 5, a note read as a rest 4, a sharp taken for a short rest 3, other 5.
Process lesson: group 5 must never be sized as its own lane; a slid bar is counted under the first mark that was lost in it.

- The largest one situation, a bar that opens with a rest and then notes: Litolff pp 2,3,4,6,8,9,10 -- 123 such bars, 111 with
  the rest written, 12 lost (10 slid); Breitkopf pp 1,4 -- 14 right, 0 lost. On the print (8 looked at): no box on the rest
  (it touches a stem, a `p`, another mark), one with a head box on it (Viola 154), one boxed and not written (Trumpet 250).
- The rule is his already: *"a clear 8th rest should be read as one"* (2026-12-17) and *"Every measure should have notes or
  rests."* (2026-10-01); never ink a head, stem, flag, accidental, clef, word or dynamic holds, never supplied by the bar's sum.
- Owner: 2.585 (built OFF, held; reaches 1 of about 22 -- 7 of its 10 unread bar-start rests touch another mark and are read
  as one piece). Line 3 was not run: a dry run needs the touching ink separated first, which nobody has built. NO LANE; at most
  10 bars on Litolff, 0 on Breitkopf.
- Group 3 (37 rows): 20 have a note of the same letter and octave lost elsewhere in the same bar (15 the exact pitch); the
  earlier probe's "about 30 of 41" is not reproduced.

OURS (the manager's), a likeness across probes B, D and G, not yet counted: three different marks are lost for the same
upstream reason on Litolff -- the mark's ink TOUCHES another mark and is read as one piece (the chord's other hollow head, B;
the bar-start eighth rest, D and 2.585; a word stacked down a system touching slurs and beams, G). page-facts already says
"Litolff MERGES and Breitkopf SHATTERS: an ink component is not a mark". Whether one reader that separates touching ink by
stroke would serve all three is a probe of its own.

## Probe F (2026-12-18; the probe's numbers, its own look at crops of all 104 dynamic loss rows' cells; Breitkopf's inside-word cases unchecked on the print; `probe-F/`): dynamics lost or written wrong, ledger groups 9, 14, 22, 38 and every other `dynamic` row

Cause: STAGED `adjudicate_dynamic` spells or keeps the detector's LETTER BOXES and never looks at the ink the letters sit in.
"Kept where nothing is printed" pools two faults: a letter box inside a printed word, and a letter box over something that is
not a letter (a sharp, a natural, a notehead, blank paper). Process lesson: the box is answering where the ink should.

- By what is printed: letters of ONE mark merged or miscounted (`sf` read `f`, `ff` read `fff`, `pp`, `fp`) Litolff about 37,
  Breitkopf about 8 -- the largest; a box over a non-letter, Breitkopf about 12 (most Brahms p4 bar 63, `più f pesante`),
  Litolff about 3; a letter inside a printed word, Litolff 10 (p8 bars 217-219 "sempre più p": 9; "pizz.": 1), Breitkopf 4;
  an unread single `p`/`f` about 19; gap dynamics given to the neighbouring staff 5; unspellable 7.
- By his truth text, right / lost: `sf` Litolff 82 / 16, Breitkopf 1 / 3; `ff` 65 / 11, 9 / 2; `pp` 16 / 5, 7 / 2; a single
  `p` or `f` 128 / 20, 57 / 6.
- The probe's dry run was on the letter-inside-a-word situation only (ink components of the raster, 1,274 dynamic boxes):
  Litolff flags the 21 boxes inside "sempre più p" / "pizz." and 11 boxes in cells we read right (the two letters of `pp` count
  as neighbours); on Breitkopf it cannot run (318 of 326 boxes hold no letter-sized ink component: the ink fuses with staff
  lines and neighbours). NO LANE on that situation (Litolff 10 at most, a never still missing).
- The merged multi-letter mark is 2.587's cause (a), CLOSED 2026-12-16 with nothing built in three rounds -- but what was
  tested there was a second LOOK by the detector, never a rule on the mark's own ink. Probe F2 asks that.
- One probable slip in his truth: Litolff p10 Horn 274, a printed `p cresc.` where the truth has none (for the truth session).

## Probe H (2026-12-18; the probe's numbers, traced through the saved XML by note id; Litolff p4 and p10 crops viewed, Breitkopf unchecked on the print; `probe-H/`): staccato dots, ledger groups 10, 26, 32, 34 and every other `staccato` row

Cause: group 10 ("dot_role decided, not written", 20 rows) is a MISLABEL BY THE LEDGER, not a loss at EXPORT. `loss_ledger.py`
takes the nearest dot box in the column with a decided `dot_role` verdict and never checks that verdict's own owner note: all 20
owner notes already carry their staccato in the file. What is missing in each is a second or neighbouring dot that was never
boxed, was abstained on, or went to another head. There is no wiring gap in EXPORT (2.234 said the same). Process lesson: the
ledger gives a stage by nearness, not by the verdict's owner -- a ledger fix (the owner check), filed against 2.601.

- Counted both ways by the probe (a note at his staccato's beat written with a staccato): Litolff 62 right / 24 lost, Breitkopf
  162 / 43 (the scorer says right 67 and 192; not reconciled). Lost by cause: never boxed at that head 11 / 11; no note written
  at that beat 8 / 2; decided but on another head 3 / 28 (Breitkopf unchecked on the print, likely slid bars or chords); boxed
  and abstained 2 / 2.
- "Never boxed" is not one situation: Litolff p4 bars 97-107, pairs of staccato eighths, the dot fused into the staff line above
  the head (4 of 5 pair bars viewed); Litolff p10 bars 284 and 287, a clean lone dot over the last eighth never boxed.
- Dry run (a free compact blob above or below the head): reads 2 of 11 lost on Litolff and 5 of 11 on Breitkopf, changes 0
  right, but finds a free dot at 21 of 1,986 written heads in bars where his truth has no staccato (unchecked -- some will be
  augmentation dots). NO LANE.
- Decided staccato verdicts whose owner note is not in the file (`staccato_owning_notehead_not_written`): Litolff 15 of 138,
  Breitkopf 56 of 1064 -- they hang on notes not written; connecting them would be guessing (rule 6).
- Extras (28 rows: 15 on kept articStaccato boxes, 13 written from no box) were not opened on the print.
