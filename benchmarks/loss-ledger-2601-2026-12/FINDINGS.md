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
(Counted the same day by Probe T, below: mostly false -- touching is as common among the marks we read right.)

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

## Probe F2 (2026-12-18; the probe's numbers, its own script on the 600-dpi raster and its own look at crops; `probe-F2/`): can the letters of a dynamic be counted from the mark's own ink?

Cause: STAGED `adjudicate_dynamic` counts detector letter boxes; the ink holds the answer -- after undoing the italic slant each
`f` or `p` is one long stem, and an `s` or `m` is x-height ink left of the first stem. CORRECTION to Probe F: Breitkopf is not
unreadable -- Probe F cropped the PDF's embedded image (5272 px wide) while the pipeline renders at 600 dpi (5935 px), so every
Breitkopf box sat off its letters. Process lesson: check which raster a crop came from (boxes on a clef and a notehead) before
concluding a plate cannot be read.

- Counted both ways (right / lost): `sf` Litolff 82 / 16, Breitkopf 1 / 3; `ff` 65 / 11, 9 / 2; `pp` 16 / 5, 7 / 2; single `p`
  65 / 12, 19 / 4; single `f` 63 / 8, 38 / 2; `mf` Breitkopf 10 / 0; `fz` Breitkopf 3 / 1. No `fp` or `sfz` on these pages.
- The rule, OURS (nothing of Sean's): a dynamic is one run of bold italic letters; each `f` or `p` has one long stem; an `s` or
  `m` is x-height ink left of the first stem; never a note's stem or a barline that only touches the run; never a letter with
  word letters on both sides; where the ink is fused or unclear, abstain. Its cut-offs (in staff spaces) may only narrow.
- Dry run (stem count + left letter; `f` against `p` naming not scored): Litolff lost evaluated 34 -- reads 13 (`sf` 8, `ff` 3,
  `f` 1, `p` 1), abstains 21, wrong 0; right evaluated 251 -- CHANGES 10 (a note's stem ending on the letter, or a barline
  pressed against it, not removed), abstains 49. Breitkopf lost evaluated 2 -- reads 0, wrong 1; right 63 -- changes 0, abstains
  9. On 162 detector dynamic places with no truth: reads 83 (2 of them a `p` inside "espr.", by the probe's look), abstains 79.
  52 Litolff and 5 Breitkopf lost dynamics have no box in the staff band and were not evaluated.
- GATE: line 3 fails (10 right changed, must be 0). NOT YET A LANE. The failure is again ink that TOUCHES (a stem or barline on
  the letter). A further probe would cut touching stems and barlines by ink and re-run this exact dry run; it waits on Probe T.

## Probe T (2026-12-18; the probe's numbers, its own script on the pipeline's 600-dpi deskewed render, alignment checked on 150 head boxes per page; about 85 lost and 30 right crops looked at; `probe-T/`): is "its ink touches another mark" what the lost marks share?

The manager's reading after probes B, D, G, H and F2 was: one likeness, touching ink. COUNTED, IT IS MOSTLY FALSE. Touching is the
normal state of ink on Litolff: among marks we read RIGHT the script already finds a touch on 51% of black heads, 53% of hollow
heads, 68-88% of accidentals, 73% of eighth rests, 60% of dynamics. A count of "touches" cannot set the lost apart from the right.
Process lesson: a likeness named by the manager from four reports is a hypothesis; count it on the right ones before it steers a
lane. A rule has to name WHICH touch (head with its chord mate, sign with head) and be measured against the right ones.

- Litolff, touches among lost against right (marks the script could decide): hollow head 67 of 86 (78%) / 431 of 808 (53%);
  black head 23 of 32 (72%) / 1253 of 2436 (51%); natural 55 of 58 / 154 of 175; sharp 13 of 18 / 38 of 52; flat 8 of 9 /
  40 of 59; whole-bar rest 6 of 7 / 267 of 766; quarter rest 9 of 12 / 78 of 373; eighth rest 9 of 11 / 74 of 101; dynamic 5 of 8
  / 171 of 291. A real gap only for hollow heads (+25 points), flats (+21) and rests on very small counts.
- Breitkopf: about 20 lost marks in the counted stages -- too few to say anything.
- The probe's look disagreed with its script on 17 of 70 lost crops (11 where the script said free and the look saw a touch:
  chord heads on one stem, a sign beside a head), so the lost rates are lower bounds; right-mark agreement is thin (30 crops).
- Largest pairs on Litolff, lost against right: a head with its chord mate, a neighbouring head or a stem 90 / 1684; a sign
  with a head or barline 76 / 232; a rest with a stem or neighbour 24 / 419.
- A ledger fault found on the way: about 21 dynamic and 18 staccato "kept where nothing is printed" first-loss rows are marks WE
  wrote that his truth lacks (extras), not marks of his we lost. The ledger's round 3 splits the two.
- Earlier work on separating touching ink, none of it by stroke: 2.573 / 2.578 (a chord's second ring), 2.574 (the slit rule),
  2.585 (rests under a wrong box), 2.194 / 2.186 (the shared ink map), 2.587 cause (a). NO LANE.

## Probe I (2026-12-18; the probe's numbers, wedge reads placed against his bar boxes and checked on crops, render alignment checked; `probe-I/`): hairpins and tremolo slashes "read, then lost", ledger groups 8, 24, 40

Cause: the saved (lean) read keeps neither `wedge_anchor` nor `tremolo_binding` (`lane_report.LEAN_GROUPS` omits both; the page
tremolo claims are not kept either), so where a wedge or a slash stopped cannot be read from the saved files -- and the ledger
fills the gap by nearness: "a wedge read on its staff" if ANY `wedge_box` read is on that staff anywhere on the page, "slash
strokes read" if any `stem_slash` row is in the bar. Process lesson: a group the saved read cannot settle is not a group to
choose from; add those verdicts to the lean read before the next shared reading is saved.

- Hairpins, Brahms p1 (21 "boxed, then lost" rows): 11 have a same-kind wedge read in their own bar; 10 have none (a long thin
  crescendo glued under a beam: 3; a tail crossing the barline: 5; a clean middle wedge never boxed: 2). Brahms p4: 2 read in
  bar (one written wrongly), 1 never read. Litolff: 1 read and not written, 1 never read. Largest condition -- read in its own
  bar and not written: 14 Breitkopf, 1 Litolff, against 67 Breitkopf hairpins read and written right; where they stop is not
  in the saved read. Owner: 2.589 (built OFF, held; its measured gain is 3). The barline-crossing rows wait on a question owed
  to Sean (a hairpin counted in both bars).
- Slashes: the ledger's `cv_stem_slash` is not the reader the binder uses (7 Litolff slashes are written right with it at 0).
  The probe's own crude ink test reads a slash on 15 of 19 lost cases and 35 of 45 right ones -- and on 56 of 391 sampled notes
  with none in his truth (slurs, beams and ledger lines cross the window): the ink test does not separate them and invents.
  26 Litolff slash rows hang on a missing note (note losses).
- Gate: line 1 fails for both (the hairpin rows are at least five inks; the slash rows cannot be counted by a stage never
  saved). NO LANE. What would settle both: `tremolo_binding` and `wedge_anchor` detail kept in the lean read.

## Round 4 (2026-12-18; `lane-2.601-r4` 966d6aa18; the agent's numbers, from a one-page proof of Brahms p1 with the new verdicts kept): the saved read keeps `wedge_anchor` and `tremolo_binding`; the ledger names a hairpin's stage from them

- Added to the lean read: `wedge_anchor` (under `mark_reading`), `tremolo_binding` (under `slash`, its per-stem list kept whole);
  cost about 1.4% of a lean read. `direction_word` was ALREADY kept with its strings and its `no_ink` / `no_reading`
  abstentions -- Probe G's "the saved reading holds no text-reader output" was wrong; what is not kept is the string a REFUSED
  reading spelled (the ledger now says `missing: refused_reading` on those 15 rows).
- Brahms p1's 21 lost hairpins with the verdicts present: 10 never read in his bar (6 of them have a wedge of the OTHER kind in
  the bar, 3 none, 1 a candidate refused below threshold); 4 read and the anchoring abstained (`tip_unbound` -- two candidate
  note columns at the tip; `inside_a_word` -- wholly inside an unread word candidate's box; not looked at on the print);
  3 anchored and not written; the rest hang on note losses. Of the 3: two have an END NOTE that is not written
  (`wedge_anchor_note_not_written`, `export._place_wedges`) -- writing them would need a note we never read, a guess; one
  (Flute 18) starts on bar 17's last note, so it is written one bar early -- the tail-crossing-the-barline question owed to Sean.
  Counted both ways on p1: 62 decided anchors, 59 with both ends written (the scorer's 59 right), 3 with an end unwritten.
  NO WIRING GAP IN EXPORT for hairpins. (A first count of "six anchored, not written" was the ledger picking the first same-kind
  wedge of a bar holding several; fixed in the same round, by count and rank.)
- On the shared baseline 6937ae882 (which lacks the new verdicts) the hairpin and slash rows now say `cannot tell ... missing:
  wedge_anchor` / `missing: tremolo_binding` instead of a stage guessed by nearness; the next saved reading will carry them.

## Probe F3 (2026-12-18; Sonnet, read-only, outside the pipeline; the probe's numbers, cut-offs chosen after seeing the failures on these same pages, so optimistic; Sean has seen none of it): dynamics read from their letters' ink with other marks' ink set aside -- NOT YET

- Continues F2 (reads 13 of 34 lost, changes 10 of 251 right). With long vertical strokes that run on past the letter box (stems,
  barlines) and staff lines set aside before the letter strokes are counted: Litolff reads 16 of 34 lost (14 right, 2 wrong),
  changes 1 of 251 right by count (3 by letter name); Breitkopf reads 1 of 2 (wrong), changes 0 of 63 by count (2 by name).
- THE BLOCKER, one ink situation: a note stem that ends ON a letter runs in line with the letter's own long stroke; ink alone
  cannot say where the stem stops and the letter starts. It needs the stem's end from its notehead -- and the lean saved reading
  holds no stem ink (45 stem rows in all), so the dry run could not use it. Remaining wrong reads: an `sf` and an `ff` with ink
  under their letters, a Breitkopf `ff` with a hairpin through it; naming slips `ff`->`pf`, `p`->`f`, `pp`->`sp`.
- INVENTS, not settled: on detector dynamic boxes in bars where his truth has no dynamic it read 40 of 99 (Litolff) and 31 of 76
  (Breitkopf); by the probe's look many are printed dynamics his truth lacks or a bar misalignment of the probe's, about 10 are
  letters of words (`più`, `pesante`, `sempre`) or figures (`a 2`, `1.`). The "never a letter inside a word" guard missed the `p`
  of `sempre`; the dynamic-or-word verdict owns that and was not used.
- The rule as drafted (OURS, not Sean's): a dynamic is a run of bold italic letters, each `f` or `p` one long stroke, an `s` or
  `m` the x-height ink left of the first stroke; barlines, note stems and staff lines are not letters; never a letter with word
  letters on both sides; where ink is fused, abstain.
- VERDICT: no lane. To the ledger as two tool gaps before this can be probed again: (a) the saved reading keeps each stem's ink
  run with its head, so a later reader can set a stem aside up to its end; (b) the 71 "invented" reads sorted into printed-and-
  missing-from-truth / word letters / misaligned, which is a truth question for the bar-truth session as much as ours. Files:
  `/private/tmp/claude-501/s/939606582134/scratchpad/probe-F3/` (`still_bad_F3.png`, `ctlA_brahms_0.png`, `ink3.py`, `letters3.py`).

## The ledger on the shared reading of main d1f8983df (2026-12-18 night; a runner's serial run, Litolff 3604 s, Brahms 7396 s, companion pages 1641 s; no word-reader stall in any gather log; `summary_baseline_d1f8983df.txt`)

The first reading with 2.588 r4 (every word echoed), 2.599 (the filled natural) and 2.589 (hairpins) ON, with the alone-page
checks saved by `make_baseline` itself and round 4's lean reads (`wedge_anchor`, `tremolo_binding`) kept. Totals AGREE with
`bar_truth score` on every kind and page. Note place (2.593) and ties and slurs (2.595) are NOT in it.

- First losses 945 (hidden 413), 649 more hanging, right 12923 -- from 1058 (462), 597, 12862 on 6937ae882. His marks lost or
  wrong 794 (hidden 343); our extra marks 151 (hidden 70).
- By stage: ADJUDICATE 585, GATHER 247, EXPORT 52, cannot tell 45, EVALUATE 10, after GATHER 6 (EXPORT was 122 and "after
  GATHER" 41: round 3 and 4's relabelling of slid bars and hairpins, not gains).
- By kind, right of his marks (Breitkopf / Litolff): notes 2643 of 2728 / 6993 of 7651; ties 155 of 188 / 295 of 488 (Litolff:
  40 first losses, 153 hanging on a lost or wrong note); slurs 75 of 110 / 61 of 115; words 37 of 80 / 60 of 95; dynamics 87 of
  101 / 291 of 343 (and 21 / 17 of ours where he has none); staccato 192 of 205 / 67 of 86; rests 545 of 562 / 1243 of 1285;
  slashes 5 of 6 / 40 of 84; hairpins 70 of 92 / 0 of 2; graces 0 of 6 / 0 of 4 (no reader).
- Largest groups by the record's own words (labels, not likenesses): no box at a note's place 2 / 52; no sign read before the
  note 4 / 35 (was 10 / 91 before the natural rule); a head box kept where nothing is printed, ours 6 / 31; a step off with the
  box at our height 0 / 29 (note place's ground); words the text reader read nothing for 16 / 11 and 3 / 11; no rest box 1 / 24;
  `dynamicF` boxed where he has none, ours 17 / 4; no dot box at a head 8 / 12; arcs left open or bound otherwise, all reasons
  together about 95 first losses on both publishers (ties and slurs' ground).
- MANAGER (OURS): the two largest pools with a built lane are note place (about 30 of some 80 step-off notes) and the arcs
  (2.595, stacked on note place tonight as round 8). Probed tonight under the gate: W, the words lost on every staff of a system,
  given to the text reader three ways; E, the 52 EXPORT rows (decided and not written).

## Probe E (2026-12-18 night; Sonnet, read-only; the probe's numbers, from an EXPORT-only replay of both saved gathered records of d1f8983df with each head box's fate captured -- control: 7061 and 7600 notes, files identical to the saved ones; `probe-E/` in the manager's scratchpad): the 41 rows "EXPORT: decided, not written"

Cause: the ledger's `head_fate` names EXPORT for ANY unwritten head box near his note, whatever that box's own pitch or verdict,
and tags a differently-read dynamic or word the same way. Process lesson: a stage label is checked against the box's own verdict
and value before it opens anything -- again.

- NONE of the 41 is a silent EXPORT drop of a decided, rightly valued mark. Mislabels: dynamics 6 of 7 (the bar read `f`, his is
  `p` or `sf`), words 4 of 4 (another word read), rests 7 of 7 (`not_a_rest:*` or a duplicate box), notes 7 of 15 (decided to
  another pitch). Hairpins 5 and fermatas 3 unchecked.
- The 8 notes truly held back, by EXPORT's own reason: `chord_value_undecided` 6 (the 2.89 hold: counted, the bar marked; Litolff
  holds 11 heads, 6 his and 5 phantom -- the fault is upstream, phantom heads and unknown stems; Brahms p4 none);
  `mark_group_duplicate` 5 rows (hidden); relocation 3; untraced 1.
- `mark_group_duplicate`, both ways (Litolff truth pages): 126 groups; of the members dropped, 99 are twins of the written head
  (87 of those written heads right) and 31 stand a DIFFERENT step -- 14 of them his lost note, 17 not his. Brahms p4: 5 groups,
  4 twins, 1 extra. Dry run "write the 31": 14 right, 17 invented -- FAILS. The step apart does not separate them (28 of 31 are
  one step: 14 and 14). The group is made by BOX overlap; whether two ovals stand there is never asked of the ink.
- Counted or silent: every hold is counted by reason and system (`notes_not_written`), none per box; the 2.89 hold marks its
  bar, `mark_group_duplicate` does not -- 14 of his notes go missing with no mark.
- Gate: line 1 written for both branches; line 2 not yet (OURS, to be put to the ink: two heads are a second only where the ink
  shows two ovals a step apart on opposite sides of the stem); line 3 fails. VERDICT: NO LANE at EXPORT; NOT YET for the
  duplicate group -- Probe S (the ink of the 31 against the 99) is the next step.
- Ledger faults filed against 2.601: `head_fate` ignores the box's own pitch and the `not_a_rest` verdict; a different dynamic
  or word is tagged "decided, not written".

## Probe S (2026-12-19 00:30; Sonnet, read-only; the probe's numbers, a script on the pipeline's own raster plus its own look at all 14 + 18 places; Sean has seen none of it; `probe-S/` in the manager's scratchpad): is a dropped "duplicate" at another step a second note?

Cause: NO -- by look, the 31 dropped members of `mark_group_duplicate` that stand a different step from the written head are
mostly ONE printed head that the detector boxed twice, the two boxes read a step apart (line against space); the group, made
by box overlap, keeps one reading and drops the other without a mark. "A different step means a second note" was our label
(Probe E's too), never put to the ink. Process lesson: the same as E -- a label is checked on the pixels before it is a
situation.

- Population (script): Litolff pp 2,4,6,8,9,10 -- 126 groups, 99 twins, 14 HIS, 17 NOT HIS; Brahms p4 -- 5 groups, 4 twins, 1
  not his, 0 his. (Litolff p3 and Brahms p1 have only a lean record: no groups to count.)
- Ink ovals counted in the union of the boxes do not separate them: one oval for 9 of 14 HIS, 6 of 17 NOT HIS, 83 of 99 twins
  (the measure over-counts where a slur or a neighbour's ink falls inside; by look about 2 of the 14 and 3 of the 17 show two
  printed heads). On pairs we already write as two right notes it says two for 11 of 14 Litolff seconds, 80 of 90 thirds, 27
  of 27 Brahms thirds; on single heads it says one for 309 of 320 and 234 of 237.
- Dry run ("two ovals a step apart are two notes; one oval is one note at its own step"): reads at most 2 of the 14. FAILS.
- Against note place's file (2.593 round 14, `litolff-ink2`): his note is written right at 5 of the 14 (all blue); 10 of the
  31 places change; ONE goes right -> wrong -- p4 Horn bar 94, one of note place's three one-step-off notes. So Horn 94 is a
  head boxed twice whose two readings stand a step apart. 9 of the 14 stay wrong or unread.
- Gate: line 1 fails (Breitkopf has no lost case); line 3 fails. NO LANE.
- LEFTOVER (OURS, the manager's, not built, not counted both ways): two boxes on one head are two readings of the SAME ink;
  where they disagree by a step nothing has been read twice, and the note is uncertain by our own evidence -- it should be
  written blue carrying both steps (CLAUDE.md §4: nothing uncertain is written unmarked), never plain at the step of whichever
  box the group happened to keep. Belongs to note place (2.593), as the place where the two candidate steps are already carried.
- For Sean, when a batch next goes to him (three places where a second head does look printed and his truth has none):
  `probe-S/crops/NOT_HIS_litolff_0.png` tile 1 (p2, system 0, staff 8, bar 3); `NOT_HIS_litolff_1.png` tiles 4 and 7 (p10,
  system 1, staff 0).

## Probe W (2026-12-19 00:50; Sonnet, read-only; the probe's numbers by script, 12 crops looked at; the pipeline's own text reader run on the saved page cells and boxes of d1f8983df -- GATHER reader only, no echo, so a partial reproduction: 74 of the 97 right words come back right, the other 23 are the echo's; `probe-W/` in the manager's scratchpad): the words still lost

Cause: Probe G's picture is out of date -- since 2.588's ink echo landed the stacked `cresc.` / `arco` / `espr` rows are mostly
written right; what remains is a small pile of unrelated words. Process lesson: a word probe runs the echo too, or it undercounts
today's right set; and nearly half the "lost words" are not the reader's at all.

- The 78 first-loss rows sorted (Breitkopf / Litolff): not a playing word 10 / 6; a spelling difference against his truth
  17 / 1; lost on every staff of its system 5 / 11 (Breitkopf: four `1.` player numbers and one `più f`; Litolff: `sempre più`
  on four staves and seven single words -- `basso`, `bassi`, `pizz`, `a2`); lost on some staves 5 / 8; ours where he has none
  3 / 8; read as another word 0 / 4.
- Why, for the 33 truly lost (10 / 23): never shown to the reader 7 / 8; shown and nothing returned 0; a string the lexicon
  refused 1 / 9; read as another accepted word 2 / 4; the right string, not written as his 0 / 2.
- Largest ink situation: the letters read to a near-miss of the word (`CTESC.`, `c7esc.`, `sempre pre`) -- LITOLFF ONLY, 7 of
  23 against 0 of 10; by look the Litolff `r` and `m` are broken or odd-shaped: a typeface fact, not touching ink. Dry run of a
  near-miss rule: reads 7 of 23, changes 0 right, invents on 4 of 185 Litolff crops (printed `cresc.` / `Bassi.` his truth does
  not list -- unchecked), 0 of 47 Breitkopf.
- Cutting to the word's own ink, or painting out staff lines, barlines and stems first, HURTS: at most 1 lost word gained for 9
  to 13 right ones lost on Litolff. (Arcs and hairpins could not be painted out: the saved reading keeps no ink claims.)
- Gate: line 1 cannot be written on both publishers; line 3 invents. NO LANE. Leftovers: the reader's refused strings kept with
  the saved reading (2.588 has the code, OFF); 27 rows that are the scorer's or the truth's (kinds filed under "word", `a 2`
  against `a2`, `piu f`) -- with the truth session; whether `1.` and `a2` stand in his truth at every bar is his to say.

## Probe X (2026-12-19 midday; Sonnet, read-only, about ten minutes of machine; the probe's numbers by its own script, one crop sheet looked at; ties and slurs mixed; `probe-X/` in the manager's scratchpad): does a slur's end, continued at the angle it ends in, run into its note? (Sean 12-19, page-facts)
- NOT A LANE YET. As the probe could build it -- the arc's ink traced column by column inside its detector boxes, a STRAIGHT line
  fitted to the last two spaces, run on four spaces to the first head ink -- it reads 32 of 141 lost ends on Litolff and 5 of 31
  on Breitkopf, would CHANGE 147 of 761 and 95 of 315 ends we bind right today, and lands on a note for 18 of 44 traced arcs his
  truth does not have. It did not reproduce his own case: the Cello 88-89 slur is drawn as two detector boxes, the trace stopped
  at the join and the rule gave no answer.
- WHAT THAT SAYS (OURS): the dry run failed on what it was given, not on his sentence. Three things stood between the rule and a
  fair count: (1) an arc's ink from end to end is not one mark anywhere we keep it -- the saved record holds boxes and verdicts,
  no ink end and no direction, and a long slur is several boxes; (2) "the angle that it's at" on a curve is a curve carried on,
  and a straight ray off a levelled-off end passes over the head to the next note; (3) the trace is sometimes another stacked
  arc's. The failures share: flat final angle, a clef or stem in the way, slurs over chords, long slurs split across boxes.
- TO THE LEDGER: "an arc's own ink, end to end, kept as one stroke with the direction it ends in" (GATHER) -- the same gap as
  2.595 round 9's "the tracer runs past the curve's end". Until that exists his extension rule cannot be counted fairly, and no
  round is spent on it. Ends on his pages today (the probe's): Litolff 866 right / 83 wrong / 111 unbound, Breitkopf 484 / 23 / 15;
  his arcs with no ink of ours matched: 216 and 176 ends.

## The ledger on the shared reading of main 7983839f4 (2026-12-19 evening; a runner's serial run after 2.602 and 2.593 landed: Litolff 3,839 s / 20 GB, Breitkopf 7,673 s / 26 GB; no word-reader stall in any log; `summary_baseline_7983839f4.txt`)
- FIRST LOSSES 945 -> 885 (hidden 413 -> 373), hanging 649 -> 620, right 12,923 -> 12,995, against d1f8983df the night before. His truth
  still carries three slips he has corrected (Litolff p4 Bassoon 89, Violin 106, Horn 94), so three "wrong" pitches here are right.
- "Decided to another value" fell most (Litolff 191 -> 152, Breitkopf 54 -> 48): the heads a step off. GATHER "never boxed" is now
  the largest stage (Breitkopf 52, Litolff 164, 197 hanging), and its largest groups are unchanged: a note the detector never boxes
  (2 / 52, 119 hanging -- Probe B: ink alone cannot tell it; the detector question is Sean's), a sign never read before its note
  (4 / 38), a rest never boxed (1 / 24, 45 hanging -- what 2.600's landed shape left), a word the text reader read nothing at
  (19 / 18), a staccato dot never boxed (8 / 13).
- Arcs, before 2.595's five switches: binding left open 16 / 56, never boxed 1 / 10, bound otherwise 3 / 8, slur bound as a tie 6 / 2.

## Probe Y (2026-12-19 evening; Sonnet, read-only, minutes not an hour; the probe's numbers by script and its own look at 24 of 25 places; `probe-Y/` in the manager's scratchpad): rests "never boxed" (group 4 on 7983839f4: Breitkopf 1 / Litolff 24, 45 hanging)
- NOT A LANE. The group is not one ink situation; it is what 2.600 left, sorted by what the ink shows: 10 an EIGHTH REST AT THE
  BAR'S START, a small mark just right of the barline, left of or touching the first stem or beam (Litolff p2 Flute 18, Oboe 18,
  22; p4 Viola 92, Horn 111; p6 Viola 154, Violin 164; p8 Flute 241, Oboe 241; Breitkopf p1 Clarinet 10); 8 a QUARTER REST AFTER A
  NOTE, beside or touching a head, a sign or a marking; 5 the whole-rest block hanging from a lower line that 2.600's landed rule
  still misses (p6 Oboe 155, Clarinet 165; p8 Flute 211, Clarinet 211; p2 Trumpets 46 found by the search and not written); 2 not seen.
- The largest counted both ways (the probe's script; Breitkopf's side unreliable, page numbering unconfirmed): of 112 Litolff bars
  whose truth starts with an eighth rest, 93 carry a rest in the saved reading, 12 are lost. No reader's rule separates lost from
  right; "small and joined to a stem" is the probe's impression, not measured. A first dry run (staff lines and long stems
  removed, a rest-sized blob in the bar's left half) read 0 of the 12.
- No words of Sean's for a rest touching its neighbour's ink; 2.585 tried that family and is held OFF. BACK TO THE LEDGER as one
  family, "a small rest touching its neighbour's ink" (18), with the 5 whole-rest leftovers apart. LESSON (the probe's): the ledger
  groups by reader and reason; a group that looks like a lane can be several small ink situations -- look at the crops first.

## Study Z (2026-12-19 night; Opus, read-only, about half an hour; Sean: *"Put an opus agent on exploring ways to read the slight curve of the broken hollow noteheads."*; the study's numbers by its own scripts, its own look at all 52 lost places, 15 read-right, every new claim and miss; `study-curve/` in the manager's scratchpad): the noteheads the detector never boxes (group 1 on 7983839f4: Breitkopf 2 / Litolff 52 = 40 hollow, 12 black)
- CAUSE, and it overturns the label: THE LOST HOLLOW HEADS ARE MOSTLY NOT BROKEN. Measured at the head's own centre the outline is open
  on 4 of 27 found lost heads against 71 of 860 read-right ones (8%). What the lost share is A CHORD MATE ON THE SAME STEM: a lone
  half note is lost 1.4% of the time, one with a mate a third or an octave away about 6%, a mate a second away 17%. By the study's
  look the 40 are about 22 clean closed heads (often stacked a third apart), 6 open or thin, 8 buried in other ink (ledger
  clusters, sharps, `ff`, beams), 4 fine on the print with the ledger's height for them off by half a space or more.
  LESSON: a group's label ("broken") is measured on lost and right side by side before anything is built against it -- Probe B's
  sort and the manager's question to Sean both carried the label unmeasured.
- THE CURVE, as built, does worse than a plainer reader. Two facing arcs: finds 27 of 40, re-finds 682 of 860, INVENTS 235
  (tightened 9 / 289 / 24). An oval outline with gaps allowed at the thin ends: 25 / 665 / 142 (tightened 7 / 255 / 4). Strokes
  alone: 28 / 722 / 426. Short outline pieces voting for a centre: 0 of 33 on three pages -- half the read heads give no facing
  pair at 16 px a space while letters, slur ends and beam corners give thousands. The stem as anchor cuts the arcs' inventions
  388 -> 235 and finds nothing new.
- THE BEST READER: each place is matched against a picture of THIS PAGE'S OWN already-read half-note heads, and only a mark on a
  line or in a space is taken. Litolff, seven truth pages: finds 28 of 40, re-finds 616 of 860, invents 0, and once calls a
  filled head (in a blob, p4) hollow. Learned from other pages: 26 / 602 / 0 + 1. Breitkopf pp 1, 4: nothing lost there, re-finds
  17 of 28, invents 0. Mozart 40 Baerenreiter pp 0, 6, 7 (no truth): re-finds 70 of 85 hollow boxes, adds nothing; at a lower
  cut-off (0.60 for 0.65) three tremolo slashes. The clef's lower loop fooled it three times until the clef and key claimed
  their ink first. It still misses heads in ledger clusters, beside sharps and under slurs.
- THE GATE: (1) a hollow head with no head box: 40 lost / 860 right; (2) the rule is OURS so far -- "a half-note head is a mark on a
  line or in a space that looks like this plate's other half-note heads; never inside the clef or key, never on a filled head,
  never a tremolo slash across a stem" -- put to Sean on the study's sheet (`out/print/questions-1219/hollow_heads_never_boxed.png`);
  (3) dry run: reads 28, changes 0 right (it adds only where no head box stands), invents 0 + 1. A LANE OF ABOUT 28 (and what hangs
  on them) ONCE HE HAS ANSWERED. Owed in the lane: the cut-off is a number (0.65) chosen on these pages -- a found head is written
  GUESSED (blue) until another publisher confirms it; each found head's pitch step against his truth; whole notes (none here);
  the re-find floor of 72%.

## Probe AB (2026-12-20 night; Sonnet, read-only, eight minutes; the probe's numbers by its own script on the 600-dpi raster and the saved mini-record of 7983839f4; it looked at all 29 refused crops, not the 100-odd other stem-end boxes; `probe-AB/` in the manager's scratchpad): heads found at a stem's end and then refused, groups 23 and 29 (`stem_end_ink_unladdered` 9, `stem_end_ink_disagrees` 7; 35 hanging)
- CAUSE: the stem-end reader (GATHER, `stem_end_heads.py`, 2.438) finds hollow heads the detector did not box; ADJUDICATE
  (`adjudicate_notehead_is_not_a_notehead`) then refuses them by asking BOXES about ink: `_unladdered` counts only the detector's
  `ledgerLine` boxes, and where a rung runs through a hollow head the detector boxes none -- so a head beyond the staff reads as
  having no ledger lines (2.575's "mechanism B" again); "disagrees" is the per-box head-ink reader saying "not one head" on the
  same fused ink. All 16 lost rows are plain hollow heads on the print: every one of those refusals was wrong.
  LESSON: a refusal that asks a box detector about ink that fusion hides from boxes is a box answer; boxes identify, the ink is read.
- LINE 1, one ink situation: A HOLLOW HEAD BEYOND THE STAFF, FOUND AT A STEM'S END, WITH ITS LEDGER LINES PRINTED. Litolff:
  12 lost (9 unladdered + 3 disagrees), 18 written right, 3 written with a wrong pitch or sign. Breitkopf: 0 and 0 (its five far
  stem-end boxes are beam pieces, rightly refused) -- a Litolff situation; the gate's "both publishers" is met only as 0 / 0.
- LINE 2, his words exist: page-facts 2026-09-29 (a head outside the staff touches the outer line, touches a ledger line or has
  one through it) and DECISIONS 2026-11-17 (count the printed lines outward until you reach the head). The never (OURS): a stem
  end with no head (a beam piece, a flag or beam end); another note's ledger line; a rung is short, never a long stroke.
- LINE 3, dry run on the ink at each box's place: reads 11 of the 12 (misses Bassoon 296, the head on its own rung with the slit
  hiding it); changes 0 of the 18 right (it only adds -- it under-counts rungs on 4 of them, so it may never REPLACE the gate or
  refuse a head); invents 0: 15 non-head far boxes read "not laddered", 136 places beside real far heads read nothing.
- SIZE: 11 or 12 notes and part of the 35 hanging rows. NOT this situation, back to the ledger: five real hollow heads INSIDE
  the staff refused (Oboe 111, Cello 210, Oboe 272, Clarinet 289, Clarinet 83); p2 Viola 48 refused twice; ten refused rows
  that are right refusals or duplicates of a head already written.
- MANAGER (OURS): not opened as its own lane yet -- 2.603's found heads take this same path and meet this same refusal, and
  Probe AA (notes a step off) may name the same cause (ledger lines never read from the ink at the head's own x); decide when AA is in.

## Probe AA (2026-12-20 night; Sonnet, read-only, ten minutes; the probe's numbers from the ledger's evidence fields and its own ink staff-line finder -- it did not trace the mini-record, and its right counts take the step from each staff's most common clef offset, unchecked on the print; `probe-AA/` in the manager's scratchpad): notes written a step off, the `restate_pitch` groups (14, 17, 38, 39, 40 and the smaller ones; 89 Litolff rows, 5 Breitkopf)
- CAUSE: 54 of the 89 Litolff rows are HEADS BEYOND THE STAFF, and 51 of those are exactly one step off; in 33 of the 51 the box
  already stood at his height and a later reader moved it. Two ways: where the ledger count ABSTAINED (23 rows, blue) the head
  is written at the rounded grid place, and Litolff's ledger lines sit 0.03 to 0.1 space further out per line than the staff's
  spacing continued, so the grid drifts a step; where the count was DECIDED (28 rows, mostly plain and so hidden) the reader
  writes the step of the line count and never asks whether the head sits ON the outermost printed line or IN THE SPACE BEYOND
  it -- the question 2.575 left open. LESSON: 2.593 reads a head's place from its ink only inside the staff; a head placed by
  the ledger count or by the box-centre fallback was not reached -- "a fix that still answers from a box's centre is not finished".
- LINE 1: a far head that sits on a printed ledger line or in the space beyond the outermost one: 43 lost on Litolff (27 in a
  space, 16 on a line; 8 more are heads in the first space, which has no ledger line) against about 409 right (241 + 168; 41
  more written wrong by the same count). Breitkopf: none of its 5 rows is this situation; right heads there not recounted.
- LINE 2: his words exist -- page-facts 2026-09-29: a head outside the staff touches the outer line, touches a ledger line, or
  has one through it. The never (OURS): never from the box centre, never from the staff's spacing continued, never from a line
  that is not printed. (The probe's sheet has four tiles whose box spans neighbouring heads -- not fit to send, and not needed.)
- LINE 3 FAILS as the probe could build it: its crude ink rule reads his step on 7 of the 54, ours on 3, a third step on 16,
  abstains on 28; not run on the right heads. NOT A LANE YET. (2.575's probe: an ink count where the reader already reads broke
  7 right ones and fixed 2 of 8.)
- NOT this situation: 35 in-staff rows (12 `near_steps`, 6 `second_look`, about 11 with no ledger read, clef and two-voice cases);
  three of them are his slips where we are right (Horn 94, Violin 106 twice; Viola 106 looks like another, unchecked); far rows
  that are clef or octave moves (Bassoon 110, Violin 109, Cello 296, Bassoon 102); the 5 Breitkopf rows (clef or octave).
- MANAGER (OURS): Probes AA and AB name ONE cause from two sides -- a head beyond the staff is placed, and kept or refused, by
  boxes and a grid, never by its own ledger lines' ink at its own x. Together about 55 notes on Litolff and their hanging rows:
  the largest note group left. Line 3 is owed by a proper study (Opus, outside the pipeline, both publishers and a third).

## Study AC (2026-12-20 night; Opus, read-only, nine minutes; the study's numbers by its own scripts outside the pipeline, no change settled note by note on the print; `study-AC/` in the manager's scratchpad): can a head beyond the staff be placed from its own ledger lines' ink? (line 3 for Probes AA and AB)
- CAUSE, and it closes the question for now: ON THE LITOLFF RASTER A LEDGER LINE THROUGH A FILLED HEAD CANNOT BE SEEN AT THE
  HEAD. A space is about 17 px and a head about 1.3 spaces tall; the rung through it shows as a nub of 1 to 3 px on each side or
  not at all. "On the line or in the space beyond" can only be read from the clear rungs between the staff and the head plus the
  head's distance from the last printed one. LESSON: before a page rule is built, measure how big the mark is on that plate's
  raster -- Probe AA's own crops could have shown this in ten minutes.
- EARLIER WORK: 2.575 limited the printed count to abstentions (an ink count where the reader already reads broke 7 right, fixed
  2); 2.255 (`OMR_LEDGER_READ`, OFF) dropped the white-gap, stubs-on-both-sides and one-sided-jut rules for moving right heads;
  2.480's guess was abstain-and-mark; the September studies measured Litolff's ledger spacing drifting outward.
- THREE WAYS (far heads written right today: Litolff 1,031, Breitkopf 419 by the study's count -- not Probe AA's 409):
  strips just outside both sides of the head: his step 266 / changes 11 right / abstains 769 (Litolff);
  a nub on both sides of the head's row profile: 250 / 40 / 766;
  BEST -- the head from its middle columns, the clear rungs counted, a head a full space past the last printed rung is on a rung
  hidden in its ink: Litolff 407 / CHANGES 37 RIGHT / 587; Breitkopf 301 / changes 2 / 116.
- ON THE LOST: of 46 Litolff heads a step off it reads his step on 6, ours on 4, abstains on 36; the other 21 wrong far heads:
  ours 8, abstains 13. The 12 refused stem-end heads (Probe AB) were not run. Inventions: 0 rungs at 1,424 + 1,731 blank places
  (a control that cannot fail); the beam-piece boxes and Mozart not run.
- LINE 3 FAILS: reads 6 of 46, changes 37 right on Litolff. NO LANE. The 37 are mostly hollow heads with a rung through or
  against them (the hole breaks the measure of the head's top and bottom), hollow chords on one stem, perhaps clef bookkeeping.
- BACK TO THE LEDGER as: "a far head on Litolff: on the last line or in the space beyond -- not readable at the head on this
  raster" (about 46 + 21). What could reopen it: a measure of a hollow head's extent that a rung does not break. NOT a finer render
  (MANAGER, checked: the Litolff scan itself is 2,897 x 3,813 px for the whole page -- a miniature score -- so 17 px a space is
  all the ink there is; Breitkopf's scan is 5,272 px wide, which is why the same reader changes only 2 there). Probe AB's own situation (12 stem-end
  hollow heads refused for want of a boxed rung; its dry run reads 11, changes 0, invents 0) STANDS on its own three lines.

## Probe AE (2026-12-20 morning; Sonnet, read-only, four minutes; the probe's numbers from `ledger.csv` of 7983839f4 and its own look at crops of all 49 rows with the detector's boxes drawn -- no rule-checked sort, nothing seen by Sean; `probe-AE/` in the manager's scratchpad): a note whose head we have and whose LENGTH is written wrong or left open (groups 12, 13, 35 and the other value rows)
- Cause, as far as a look goes: the reason words group these rows by which READER refused, not by what is printed. Process lesson:
  a lane is cut by the printed mark; a group of reader reasons is opened on the crops before it is counted as one thing.
- Rows: 49 first losses (Litolff 40, Breitkopf 9), 72 hanging. By the probe's look: an eighth written as a quarter, its flag or
  beam ink missed -- Litolff 8, Breitkopf 2 (against his eighths read right 1,797 of 1,873 and 866 of 885); dots -- Litolff 7 (4
  read where he has none, 3 left open beside a plain note), Breitkopf 2, with only ONE dotted note in his Litolff truth on these
  pages, so a dot rule cannot be counted both ways there; left open with the stem or beam not read -- Litolff 20 (12
  `beams_ambiguous`, 5 flag ink unread or disagreeing, 2 head fill, 1 whole-class head on a stem), Breitkopf 3; 5 others.
- LINE 1 FAILS (no one printed situation with its lost and right cases on both publishers); lines 2 and 3 not written. NOT A LANE.
- MANAGER'S CHECK (the tree): the probe read the six Litolff `bar_disagrees_with_decided` rows as the bar rule MOVING a decided
  eighth to a quarter. It does not: `consequences.py` files that reason as an EXPORT marking only -- the reader itself decided
  quarter and the bar, disagreeing, turned it blue (all six are blue in the file). So those six are the same loss as the other
  two: a flag or beam not read at ADJUDICATE. THE LEDGER'S LABEL IS WRONG for them ("EVALUATE: changed by a rule"): owed to the
  ledger tool, with the stage put back to the reader that decided the value.
- BACK TO THE LEDGER (not "many small causes" -- uncounted): the 12 Litolff `beams_ambiguous` and the 8 + 2 eighths written as
  quarters both turn on which stem a beam's ink meets; a count of that one question on the ink (the beam meets this stem: read
  right / not read / read on the neighbour), both publishers, is the probe that would say whether they are one thing.

## Probe AD (2026-12-20 morning; Sonnet, read-only, nine minutes; the probe's numbers by its own scripts on the saved read of 7983839f4 and the 600-dpi rasters -- "printed" is ITS rule (his pitch differs from the sign in force by our own key read, and is not tied in), crops looked at only at 3x, nothing seen by Sean; `probe-AD/` in the manager's scratchpad): a printed sharp, flat or natural that never reaches its note (groups 2, 26, 37 -- what 2.599 left)
- Cause: the lost signs are not one situation, and their ink measures the same as the ink of the signs we read right (unboxed
  Litolff signs: lost, median ink area 1.04 and reach 3.29 spaces left of the head; right, 1.10 and 3.35; "squeezed against the
  barline" 30% of lost against 28% of all). Process lesson: a group named "never boxed" is one reader's silence, not an ink
  likeness -- look for the contrast in the ink first; here it is not there.
- LINE 1, both ways, per publisher: Litolff 439 printed signs, 334 right, 105 lost (naturals 221 / 60, sharps 53 / 33 -- the
  worst, 38% lost -- flats 60 / 12); Breitkopf 385, 369 right, 16 lost (naturals 206 / 8, sharps 62 / 4, flats 101 / 4). Split by
  whether a detector accidental box stands left of the head (a box split, the probe's): Litolff unboxed 50 lost / 129 right,
  boxed 36 lost / 204 right; Breitkopf unboxed 4 / 42. No sub-group of one mark counted both ways is separated by its ink.
- LINE 2: his words exist only for the natural (2026-12-17); nothing for a sharp or a flat. No sheet justified.
- LINE 3 FAILS: "sign-sized ink left of the head" reads 70 of 86 lost on Litolff and fires on 1,161 of 2,746 places where he
  prints nothing (Breitkopf 295 of 861); a kind test for a natural boxed as a flat (two tall uprights) reads 5 of 7 and turns 2
  of 53 right flats into naturals. NOT A LANE.
- The five blue wrong-sign notes of 2.603 / 2.604 are four different things: Clarinet 88 a filled natural fused with staff lines
  (2.599's mark); Clarinet 296 and 299 a sharp fused with `ff` ink and one pressed on the barline; Violin 94 no sign printed --
  the flat is in the key and we wrote a natural we invented or carried; Flute 232 a natural tied in from 231 with the tie unread.
- BACK TO THE LEDGER: 36 lost signs that HAVE a detector box (naturals 23 -- 14 of them boxed as flats -- sharps 11, flats 2);
  6 Litolff owner-left-open rows (box reach, not ink); 42 tied-in rows + 5 tie-not-carried; 13 rows where the probe finds no
  printed sign (possible truth slips, unchecked).
- MANAGER (OURS, not put to Sean yet): AA, AC, AD and AE end at the same wall from four sides -- on the Litolff scan (about 17
  pixels to a staff space) a sign, a rung or a flag fused with its neighbours measures like one that is not; Breitkopf at twice
  the size loses 16 signs of 385 where Litolff loses 105 of 439. The Litolff losses left are less a missing rule than this
  scan's size; what the detector could learn there is a training question, and training is Sean's to open.

## The ledger on the shared reading of main e56c4c8ce (2026-12-20 midday; a runner's serial run after 2.595 landed: Litolff 3,553 s, Breitkopf 7,158 s, companion pages and ledger after; no word-reader stall in any log; `summary_baseline_e56c4c8ce.txt`)
- FIRST LOSSES 880 (hidden 364), 620 hanging, right 12,997 -- against 885 (373) / 12,995 on 7983839f4. By stage the table is
  the 7983 one within a row or two (arc binding left open Breitkopf 16 -> 14, Litolff 56 -> 55): 2.595 marked what it could not
  bind and bound a few; it did not move the note rows. The manager's check of the clean read: `bar_truth compare` 7983 -> e56c on
  Brahms p1 (companion) ties 2 and slurs 2 wrong -> right, nothing else; Brahms p4 nothing moved.
- This is the baseline for the landing reads of 2.603 and 2.604 (both queued on it) and for the next probes.

## The full re-gather 20261220-night against 20261216-night (2026-12-20; Sean: *"After this landing run a regather while the hollow note head lane builds and works."*; pinned to main 57432a5ac; a Sonnet runner's report, files under `~/Desktop/ReEngrave-measure-raw-1220/report/`; a comparison of what CHANGED, judged only where his bars cover it)
- CONTROL: 12-16 both logs clean; 12-20 Litolff clean; 12-20 BRAHMS HAS TWO WORD-CROP STALLS (`session job failed`, `crop
  abandoned`), by the log's order inside the gathers of pages 1 and 4 -- both truth pages.
- WHAT THE STALL COST (the manager's check): on Brahms p1 the night's file has 8 Violin bars (15-22, 46 notes) and some Horn
  bars empty and red where 12-16 had them -- 132 items right -> gone; Brahms staves not named 7 -> 26, held out 0 -> 3, and the
  red-marks equation no longer balances (121 against 89). The SAME code read cleanly (the e56c companion p1, no stall) loses
  none of them. So this is the stalled crop, not a landed lane -- and the second time in two days (2.603 round 2's Brahms p1
  lost its Horn label the same way). LESSON, to the ledger as its own row: an abandoned word crop is "cannot tell", and today
  it becomes "no name", which holds a staff's bars out. A crop that timed out is read again before the page is closed, and a
  page whose label crop never answered says so in the report. Not built; the cost is one page's worth of right notes a night.
- HIS BARS, 12-16 -> 12-20 (traced files; Litolff pp 2, 3, 4, 6, 8, 9, 10; Brahms pp 1, 4): Litolff wrong -> right 154,
  unwritten -> right 139, right -> wrong 12 (three of them the truth slips he has since corrected by word: Bassoon 89, Horn
  94, Violin 106), unwritten -> wrong 16, right -> gone 17. Brahms wrong -> right 62, unwritten -> right 70, right -> wrong 10,
  unwritten -> wrong 10, right -> gone 134 (132 of them the stall above). Named right -> wrong: Litolff extra notes in bars
  marked as not adding up (p10 Timpani 295, p4 Horn 111 two, p4 Violin 99, p9 Trumpet 250, p6 Oboe 168 blue), extra slurs p4
  Bassoon 102-103 and p6 Oboe 168-169; Brahms plain p4 Bassoon 67 B written B flat and Bassoon 71 a tie lost, the rest inside
  red bars (p1 Flute 9; p4 Horn 68, Contrabass 78, Clarinet 73). Unwritten -> wrong written PLAIN: Litolff p4 Clarinet 102 B
  written B flat, p6 Violin 169 A written F with the wrong length. Judged tiles: right -> wrong 0 on both; one tile each
  moved toward right.
- THE WHOLE MOVEMENT (change, not verdict): Litolff bars red 140 -> 134, notes plain 8,062 -> 7,735, blue 1,582 -> 1,932, not
  written 4,145 -> 4,123, ties 606 -> 654, slurs 246 -> 243 solid + 31 dashed-unread, pitches changed 211, words +524 / -88,
  key signatures read 267 -> 299. Brahms bars red 102 -> 121 (the stall), notes plain 15,225 -> 15,082, blue 1,142 -> 1,278,
  ties 1,825 -> 1,844, slurs 1,006 -> 1,028 + 20 dashed, words +593 / -124, wedges +23 / -4.

## Probe AG (2026-12-20 afternoon; Sonnet, read-only, five minutes; the probe's numbers from `ledger.csv` of e56c4c8ce and its own look at 9 of 17 contact sheets of the 129 Breitkopf staff-bars with a first loss, the detector's boxes drawn -- the rest sorted by script from the ledger's labels, unchecked on the print; `probe-AG/` in the manager's scratchpad): the BREITKOPF side of the ledger only, sorted by what is printed, across kinds (opened after Sean moved the Beethoven plate off the pocket scan: Brahms is full size, so a loss there is not the scan's size)
- No one fault crosses kinds. The 215 Breitkopf first-loss rows (his lost marks and our extras), by what is printed: arcs (tie or
  slur kind, binding, system edge) 33; words (`accent`, `a2`, `1.`, spelling, rehearsal) 28; dynamics outside bar 63, 26 (12 our
  extras); a note box and a rest box confused where both are printed, and rests, 25 with 34 hanging; note pitch, value or head
  missing 21 with 55 hanging; hairpins 21; staccato 20; the "più f" stack of p4 bar 63 (a word and a dynamic on one phrase, counted
  once per kind) 18; printed signs 10; grace, trill, slash, rehearsal 13.
- By place: system first bars on p1 and last bars on p4 are heavy, in mixed kinds -- a place, not a cause. A bar with more marks
  loses more often (50-65% against 38% for note-only bars): more chances, not a likeness.
- Largest situation no earlier probe settled: a note or rest box confused with its neighbour in a bar holding both (p1 Oboe 9,
  Clarinet 10, Horn 8; p4 Horn 68) -- counted only at bar level (6 of 156 such Breitkopf bars); line 2 has only *"a clear 8th
  rest should be read as one"* (2026-12-17); line 3 not run. NOT A LANE as written.
- COUNTED IN PASSING, AND THE BEST LEAD: a tie and a slur starting on the same note -- Breitkopf 69 places, 48 right, 21 not
  (Litolff 2, both lost). His words exist (page-facts: of stacked arcs the nearer is the tie). 2.595 landed on this ground and
  these 21 are what it left: a probe of its own (AH) writes the three lines for it.
- TO SEAN, one at a time, later: is "più f" one marking or a word and a dynamic (18 rows turn on it)? Are accent marks words (10)?
- Leftovers: p4 bar 78 (ten cells of mixed kinds at a system's edge); unread `1.` player numbers.

## Probe AH (2026-12-20 afternoon; Opus, read-only; the probe's numbers from its own script on his truth against the e56c4c8ce files, its look at all 27 lost crops and 8 of 24 right ones, and a dry run on the page raster; `probe-AH/` in the manager's scratchpad): a tie and a slur on the same note -- NOT A LANE
- CAUSE: the shared note is not where they are lost. Since 2.595 two arcs at one note are allowed; each of the nine Breitkopf
  places where both arcs were read loses an arc at its OTHER end, and in six of the nine the slur's far end stops over or under a
  beamed two-voice chord (Flute 11, Bassoon 11, Viola 17): the binder (STAGED `page_arc_bind`) finds two columns about equally
  near and refuses. That is the far-end binding 2.595 closed in round 9.
- PROCESS LESSON: a group named by where two marks MEET hid that the loss is where one of them ENDS; trace each lost arc to the
  end that was refused before a probe opens. (The manager opened this probe on Probe AG's by-script count.)
- Recount (one event where one of his ties and one of his slurs start or stop): Breitkopf 76 places, 54 right, 22 lost; Litolff
  6, 1 right, 5 lost. Lost by where: second arc never read 0; both read, one not bound 9 + 1; kinds swapped 0 + 2 (Litolff Horn
  94-95, a slur between different heads read as a tie); two bound slurs written as one 1 (Flute 12); THE NOTE lost or misread
  first 10 + 1 (Contrabass 59-62 F-flat read as F four times, Bassoon 12 twice, Horn 8, Violin 12, Viola 63, Flute 11); other 2
  (Bassoon 18: print and his truth differ; Clarinet 72: both arcs bound right, scored unread, unexplained).
- His words: "of stacked arcs the nearer is the tie" and 2026-12-17 "ties and slurs together" are built and cover nothing lost
  today; his 2026-12-19 "imaginary extension of the slur" is the only sentence aimed at the far end and its never is not his yet
  (the open Cello 88 question of 2.595 round 9).
- Dry run ("the far end takes the note whose column its ink end stands in"): reads 4 of the 9; changes 13 slur ends and 34 tie
  ends we bind today out of 1,121; would bind 186 run ends we leave open, unchecked. Fails as rounds 8-9 did.
- Leftovers: far end between two chord columns (Breitkopf 6); note upstream (10 + 1); Flute 12's two slurs written as one at
  EXPORT; Clarinet 72; Bassoon 18 for the truth session. COUNTED ON THE SIDE, NOT EXAMINED: the second tie of a tied chord --
  Breitkopf 19 right, 7 lost; Litolff 62 right, 110 lost (the pocket plate: recount on the full-size plate before it steers
  anything).

## MANAGER'S CORRECTION (2026-12-20 evening): two different slur-end rules were being spoken of as one
- Sean, told that Probe AH's dry run of "the slur's end takes the note it stands over" failed: *"that seems different than what I
  last suggested to you, which was that a continuation of the curve of the slur would run into the note that it belongs to. Are
  you confusing the two? Is this just a language issue?"* -- It is not language; they are two rules, and the manager's message ran
  them together. OURS ("the end takes the note whose column its ink end stands in", `OMR_ARC_END_WHERE_ITS_INK_ENDS`) is what
  2.595 rounds 8-9 and Probe AH dry-ran and what failed. HIS (the curve continued runs into its note, 2026-12-19) was tried once,
  by Probe X, with a straight line off a trace that stopped at the detector's box joins -- it could not reproduce his own Cello
  88-89 case. His rule has had no fair test. Probe AI gives it one: the slur's ink followed end to end as one stroke, its CURVE
  continued to the first head ink, counted both ways on both publishers, his case first on both printings.
- LESSON: a rule is named by whose it is and what it measures every time it is reported; "the same result as rounds 8-9" was true
  of our rule and said nothing about his.

## Probe AI (2026-12-20 evening; Opus, read-only, twelve minutes; the probe's numbers by its own tracer and script on the page rasters, its own look at 30 traced arcs and 48 crops; `probe-AI/` in the manager's scratchpad): Sean's rule -- the slur's curve continued runs into its note -- given a fairer test. NOT A LANE YET; the rule is not what fails
- HIS CASE PASSES ON BOTH PRINTINGS: Litolff p4 Cello 88-89 traced tip to tip on the pocket scan and on the full-size scan
  (imslp575951 page 3); the continued curve meets bar 89's second quarter about 1.1 staff spaces past the tip. Today our binder
  leaves that end unbound (two columns).
- CAUSE of the failures elsewhere (the probe's, by its look): our tools, in three kinds -- the probe's tracer stops short, covers
  part of the stroke or runs on into a stem or accidental (traced whole: 19 of 30 arcs; Breitkopf 12 of 15, pocket Litolff 7 of
  15, mostly arcs lying along staff lines); the "note" the curve meets is a STEM or BEAM where the slur ends on the stem side
  (about 6); one arc matched to a stacked tie's ink. Trace whole, curve fitted well and still another note than his truth: NONE
  among the crops opened.
- PROCESS LESSON: a rule read from a stroke's tip cannot be counted until the stroke is kept end to end. The pipeline's own arc
  reader (STAGED GATHER `cv_page_arcs`) already follows each arc across box joins -- and the saved read DROPS its points
  (`_dropped: ["points"]`), so every probe rebuilds a tracer and measures the tracer.
- Slur ends, both ways, the curve alone (lost today: rule right / wrong / silent; right today: kept / changed / silent / no
  trace): Breitkopf 19: 6 / 5 / 8 and 179: 37 / 47 / 85 / 10; Litolff 35: 9 / 11 / 15 and 152: 59 / 15 / 72 / 6. Ends that
  really stop short of any head: Breitkopf 4 lost -> 3 right, 9 of 44 right changed; Litolff 7 -> 2, 6 of 53.
- THE TWO RULES TOGETHER (ours, not his): a tip standing over ONE head takes it, otherwise the curve is carried on -- Breitkopf
  19 lost -> 16 right, 14 of 169 right changed; Litolff 35 -> 22, 12 of 146. Ties apart: Breitkopf 6 -> 2 (13 of 254 changed),
  Litolff 35 -> 18 (4 of 535). Would newly bind 17 + 50 ends on runs his truth has no arc for, unchecked.
- The curve against a straight tangent: the curve changes fewer right ends (47 against 56; 15 against 23) and reads as many.
- NEXT (Probe AJ): the same count with the PIPELINE'S OWN stroke (the arc reader run on the raster, its points kept), a stem or
  beam of a note counted as that note, and every "changed" right end opened -- so the count measures his rule and not a tracer.

## Probe AJ (2026-12-20 evening; Opus, read-only, twenty minutes; the probe's numbers on the PIPELINE'S OWN stroke -- `page_arcs.read_runs` and `seed_read` run on the nine truth pages, 957 of 968 saved arc rows reproduced exactly, the other 11 beside page claims the saved read does not keep and left out; its own look at 30 arcs and 48 opened ends; `probe-AJ/` in the manager's scratchpad): his continued-curve rule on our own stroke. NOT A LANE YET -- and still no case against his rule
- WHERE AN END REALLY STOPS SHORT HIS RULE NEVER POINTED AT A WRONG NOTE. Of 48 opened ends (32 right ends changed, 16 lost ends
  read wrong) the fault is: the STROKE runs on past the arc's own end -- along the head's rim, into a stem or accidental, into the
  next tie -- 21 (almost all the tie failures); OUR "tip over a head" test looked only for heads, so the curve was carried on past
  a note the slur had already reached at its stem top or beam, the head's edge, or two touching heads a second apart, 19; a stem
  tied to the wrong head 1; matching of our arc to his or a slip in his truth, not settled, 7; the curve fit 0; right by
  coincidence 0; NONE OF THOSE 0.
- PROCESS LESSON: a rule for ends that stop short needs first a test of what counts as REACHING the note -- head, stem or beam --
  and a reader's end is checked where it meets other ink: 29 of 30 arcs looked whole, the trouble is within a space or two of the
  tip.
- Slur ends, both rules together (a tip over one head takes it, else the curve is carried on): Breitkopf 21 lost -> 12 right, 4
  wrong, 3 silent, 11 right ends changed; Litolff 41 -> 32 / 5 / 4, 5 changed. Ties: Breitkopf 6 -> 2 (8 of 254 changed), Litolff
  35 -> 27 (8 of 535). Where the tip stands over no single head (his situation): Breitkopf 7 -> 1 right, 3 wrong, 11 of 35
  changed; Litolff 10 -> 6, 0 wrong, 2 of 49. A variant tuned after seeing the crops (stem and beam count as the note): slurs 12 of
  21 and 33 of 41, still 4 + 4 right ends changed.
- 125 ends would be newly bound on runs his truth has no arc for (98 + 27): many are the second tie of a tied chord, which the
  probe's truth list keeps once per chord; of 20 opened 19 are real arcs, 1 a hairpin leg; the note each binds to unchecked.
- WHAT A LANE WOULD BUILD: (1) GATHER `page_arcs.read_runs` ends the stroke where the arc's own ink stops (2.595 round 9's "runs
  past the curve's end"); (2) the rule scoped to ends that stop short, a note's stem and beam counted as the note; the witness
  read from `core_ends` in `page_arc_bind.settle_by_ink`. The stroke's points are ALREADY filed at GATHER (`Q.PAGE_ARC` detail
  `points`); only the lean saved record drops them (`lane_report.LEAN_DETAIL_CHARS`).
- NEXT (Probe AK, the last before a lane or a close): those two faults mended in the dry run, tuned on half the pages and counted
  on the other half, every remaining changed end opened; the 7 unsettled matching-or-truth cases settled.

## Probe AK (2026-12-20 evening; Opus, read-only, twenty minutes; rules fixed on four TUNE pages -- Breitkopf p1, Litolff p3, p4, p6 -- and run ONCE on five HELD-OUT pages -- Breitkopf p4, Litolff p2, p8, p9, p10; the probe's numbers by its own scripts and matching, its own look at the crops; `probe-AK/` in the manager's scratchpad, the frozen rule in `ak_frozen.py`): THE GATE'S THREE LINES ARE WRITTEN -- a lane (ROADMAP 2.608), on one condition
- CAUSE: most of the "lost" arc ends never stopped short of their note -- the tip already touched it or stood straight over or
  under it. Two faults of ours made them look lost: the stroke ran on past the arc's real end, and the test for "this end has
  reached its note" looked only for heads. With both mended, Sean's carried curve is needed for 13 tune-page and 18 held-out
  ends; the rest are read by the tip itself. PROCESS LESSON: ask "has this end reached a note?" of the ink before asking where
  the end points.
- LINE 1, one situation counted both ways on both publishers: a slur or tie end today's binder leaves UNBOUND.
- LINE 2, the rule (the tip and reaching sentences are OURS; the carried curve is his, 2026-12-19 and "No, trust it" 12-20):
  "The slur ends where its own line ends. If it touches or stands over one note, that note is the end; only otherwise does its
  curve, carried on, run into its note. Never where two notes are within reach, never over another stroke's ink, never to bind an
  end that is already bound." The tip, from the arc's own stroke: blank paper along it, ink more than twice the slur's own middle
  thickness, or a line that turns sharply away and keeps turning, is not the slur. A note's ink is its head, its stem or its beam.
- LINE 3, the dry run on the held-out pages, the rule filling only unbound ends: READS 53 (Breitkopf 6, Litolff 47; tune pages
  69), CHANGES 0 right ends, writes 0 lost ends wrong. THE CONDITION, NOT MET: on arcs his truth has no arc for it would newly
  bind 44 held-out ends; of 30 opened all are real arcs, 18 look bound to the right note, 9 doubtful (mostly arcs under a staff
  carried to notes above), 3 look wrong. Unrestricted (also overriding today's bindings) it changes 3 of 566 right held-out ends
  and reads 7 lost ones wrong -- so it never overrides.
- Controls for the tip: 9 of 10 of Probe AJ's tune-page run-on ends now end at the true tip; 643 of 722 right tips move a quarter
  space or less; of 8 opened among the 79 that moved more, 5 were run-ons rightly cut, 3 cut early but still bound right.
- Probe AJ's 7 unsettled ends: our arc matched to the wrong one of his 3, ours 3, and ONE FOR THE TRUTH SESSION -- Brahms p1
  Violin I bar 8: his slur starts at beat 0.25, the print looks like the first sixteenth (nothing edited).
- Not verified: every "right" is by the probe's own matching of our arcs to his; the inventions judged by eye; a third publisher.

## Probe AF (2026-12-20, 15:00-18:10 with a pause; Opus, read-only; one gather of the FULL-SIZE Litolff `imslp575951` pdf pages 0-3 through INFER, no stalls; scored by its own scorer by staff name and bar number -- a control: on the pocket file it equals `bar_truth score` on every kind it scores, pp 2-4; `probe-AF/` in the manager's scratchpad, `bothways.txt`, `full.musicxml`, `full.record.json`): the same engraving read from the larger scan. THE SCAN'S SIZE IS NOT THE WALL
- Same plates (staff space 15.9 px pocket, 30.6 px full size; full-size pdf pages 1, 2, 3 = his pages 2, 3, 4, bars 17-112). His
  4,374 items on those pages: pocket 3,953 right, full size 4,030 right (+2%). THE MOVES GO BOTH WAYS: 254 pocket-lost are right
  on the full-size read, and 177 pocket-right are LOST on it.
- By kind (his / pocket right / full right / lost->right / right->lost): plain heads 1,129 / 1,036 / 1,053 / 58 / 41; printed
  signs 142 / 118 / 127 / 18 / 9; heads on ledger lines 362 / 322 / 321 / 29 / 30; note values 1,633 / 1,548 / 1,583 / 73 / 38;
  rests 551 / 536 / 541 / 11 / 6; ties 231 / 152 / 142 / 29 / 39; slashes 32 / 18 / 29 / 12 / 1; other marks 294 / 223 / 234 /
  24 / 13. Fewer blue guesses on the full-size read (plain heads right-and-blue 97 against 167), but MORE wrong notes written
  unmarked (plain heads 17 against 15, signs 7 against 11, ledger heads 12 against 5) and more notes where he has none (32
  against 22).
- On the crops (the probe's look, 14 cases): on the larger scan stacked ledger lines and flats stand apart where the pocket scan
  fills them into one blob; naturals that touch their head touch on both; and several marks clean on both are read right on one
  scan and wrong on the other.
- WHAT IT SAYS (OURS): Probes AA, AD and AE ended "the pocket scan cannot show it", and the manager told Sean the pocket size was
  the wall. It is not: with twice the pixels the same reader gains a net 77 of 4,374. A mark read right at one size and wrong at
  the other, from the same engraving, is a READER that depends on scale or on chance -- 431 such marks on three pages, each with
  its twin, is the cleanest set of cases we have had (Probe AL sorts them by the stage and fact where the two reads part).
- Not verified: the pocket read used the master cell map, the full-size read cut its own cells (some of the difference may be
  the cells); p4's "Bassi" staff filed under Contrabass on the full-size read; no tiles to Sean. The plate still moves (his
  decision; fewer guesses, ink that separates), but nothing is promised from the move itself.

## Probe AL (2026-12-20 evening; Opus, read-only, fourteen minutes; the probe's labels by script over Probe AF's 431 twins, places carried with `plate_map`; the pocket record is the lean one, so value and tie stages are coarse; `probe-AL/` in the manager's scratchpad, `labels_g.json`, four sheets): where the two reads of the same engraving part
- CAUSE: THE SCAN'S SIZE NEVER REACHES THE DETECTOR. Every cell is resized so the detector sees about 16 px to a staff space
  (`yolo_detector.imgsz_for_cell`, `TARGET_STAFF_SPACE_PX = 16`): measured 16.0 px on the moved cells of BOTH scans, from page
  staff spaces of 15.8 and 30.8 px. What differs is the detail the picture carried into that resize, and the readers that work
  on the page's own pixels afterwards. PROCESS LESSON: when the same ink is read two ways, look at the boundaries the readers
  decide on, not at the scale.
- The bar cuts are not it: 31 of the 431 twins sit in a bar cut differently on the two reads (6% of all paired items do).
- Groups by the first stage where the twins part (lost on pocket -> right on full size / right on pocket -> lost on full size):
  a hollow head with no detector box or a weak one, then refused or guessed at the stem-end check 25 / 7 (hollow heads are 23%
  of his heads and 46% of the twins; pocket detector confidence on them median 0.38 against 0.48); a head on ledger lines, the
  ledger reader one step out or abstaining on one scan only 15 / 17; a filled head's value, a beam or dot counted on one scan
  only 17 / 15; dynamics, words, staccatos 20 / 13; ties 15 / 12; A HOLLOW HEAD MOVED A STEP ON THE FULL-SIZE SCAN ONLY 0 / 16
  with 10 knock-ons; a printed sign lost on the pocket scan only 11 / 0; a filled head or rest with no box 9 / 2; every reading
  agrees and the file differs (not traced past ADJUDICATE) 21 / 16.
- THE LEAD (not yet a lane): on the full-size scan 94% of hollow-head hole readings land 0.3-0.5 of a step BETWEEN two staff
  steps, against 57% on the pocket scan -- a place measure that does not follow the scan's size. The probe lists a dozen cut-offs
  stated in PIXELS (`head_place_ink.CLAIM_WALL_PX`, `page_owner.NOT_LEDGER_ROW_SLACK_PX`, `page_ledger.RULE_TOUCH_PX`,
  `page_arcs.LEDGER_THIN_PX`, `ownership.TIE_FLANK_MIN_DY_PX = 30`, `accidental_shape.MIN_SIDE_PX`,
  `ink_owner.STEM_ON_HEAD_SLACK_PX`, `gather.SHAPE_MIN_INK_PX`, `claim_order.SPLIT_PIECE_MIN_PX`, `ink_attachment.LINE_FLANK_PX`,
  `measure_extractor.BARLINE_MIN_DISTANCE_PX`, `SPAN_TOUCH_TOLERANCE_PX`), the frame each is measured in unchecked. A cut-off in
  page pixels is a rule sized for one scan (CLAUDE.md section 4; Sean 2026-12-16: rules sized from the page's own ink). Probe AM
  checks each one's frame and dry-runs the hole reading on the full-size ink.
- LOST ON BOTH SCANS, the same first fact on both (true reader gaps, 90 of 120): a tie left unpaired 38 (8 at a system's edge),
  a pitch decided wrong for the same reason 20, no box on either 13, a clef change never read 6, a value 6, other 7.

## Probe AM (2026-12-20 evening; Opus with a helper, read-only, thirteen minutes; the reader's own `head_place` run on the page ink of all three plates; the frames of the pixel cut-offs traced by the helper and not re-checked; `probe-AM/` in the manager's scratchpad): the pixel cut-offs and the hollow head's place on the full-size ink. NOT A LANE
- CAUSE of the hollow heads a step off on the full-size scan: not a pixel cut-off. A hollow head ON A LINE shows its hole as two
  white parts, above and below the line; `head_place_ink.HOLE_ACROSS_LINE_MAX = 1.0` staff spaces joins them only when the joined
  height is at most one space -- a number sized on the pocket scan's ink. Joined height on single line-heads: pocket median 0.88
  (3 of 88 over), FULL SIZE 1.00 (34 of 65 over), Brahms 0.76 (2 of 14). The larger scan draws a thinner ring and a taller hole;
  the hole splits into two half-holes half a step either side. Heads in a space read alike on all three plates (no offset).
- PROCESS LESSON: stating a cut-off in staff spaces does not make it hold on another scan if it was sized on one scan's ink;
  both sides of it are measured on each plate (CLAUDE.md section 4: "a number that refuses is a decision too").
- Dry run of the one mend tried (join up to 1.3 spaces), plain right / blue right / off / not read: pocket 271 / 16 / 9 / 0 ->
  269 / 17 / 10 / 0; full size 233 / 49 / 29 / 2 -> 243 / 42 / 26 / 2; Brahms unchanged. It turns 2 right heads wrong on each
  Litolff scan (two hollow heads a third apart touching at a line: the hole joins the neighbour's white). The rule it points to
  (ours): the two white parts are one hole when the SAME RING walls them on both sides; never a height. Not built, not asked.
- THE LEDGER FLIPS (Probe AL's 15 / 17): on the full-size read 5 of the 7 lost there read "in the space beyond ledger N" because
  a rung stands within 0.20 space of the detector BOX's staff-side edge (`annotate/ledger_grid.find_note_line`,
  `TOUCH_TOL_SPACES`); the winning twin reads "through the middle". A box edge deciding a pitch -- against "boxes identify; the
  ink is read". To the ledger as its own row.
- CUT-OFFS IN PAGE PIXELS, live (value in staff spaces on the 16 / 25 / 31 px plates): `measure_extractor.BARLINE_MIN_DISTANCE_PX`
  60 (3.75 / 2.4 / 1.94); the binarize window 25 (1.56 / 1.0 / 0.81); `SPAN_TOUCH_TOLERANCE_PX` 6; `ink_attachment.LINE_FLANK_PX`
  5; the meter line slacks; `beam_ink.LINE_SIDE_MIN_PX` 3; several 2-px slacks; `page_owner.NOT_LEDGER_ROW_SLACK_PX` 1.5. None
  measured against truth: each was sized on the pocket and Brahms plates, which disagree about which value is "right". Restating
  them is a bug-fix item for the new plate (2.606), each checked on Brahms and the full-size pages before it changes.

## Probe AN (2026-12-21 00:30; Opus, read-only, ten minutes; the probe's numbers, scored with `bar_truth.score_file` on the e56c4c8ce files and walked through the binder's runs in `.extra.json`; one Flute case looked at in the rendered ink by the probe, not by Sean; export's refusal per note inferred, no counter is saved; scripts `batch-1220/probe-AN/` in the manager's scratchpad): a tie that runs off the end of a line -- NOT A LANE, and most of it is a gap in how we measure
- CAUSE: 11 of the ledger's 14 `tie | arc binding left open | system_edge` rows are ties INTO A PAGE THE SAMPLE'S READ NEVER LOADED (Litolff p2->p3, p4->p5; Breitkopf p1->p2). The joiner (`export._edge_to_next_first_note`) refuses them as `partner_page_not_in_record`; the ledger files that as a reader's loss. 2.595 round 4, on a record holding pp 1-3, did join the turn 2->3.
- PROCESS LESSON: before a mark at a page's end is called lost, the next page must be in the same read; otherwise it is "cannot tell". OURS, for ROADMAP 2.606: the frozen sample on the new plate is chosen in NEIGHBOURING pages so that page-turn ties and slurs can be scored; the ledger's label for these rows is a tool fix.
- WHAT CAN BE SCORED: 18 ties across a line break with both halves in one read -- 9 right, 9 lost (Litolff 1 / 3; Breitkopf 8 / 6). Two of the lost hang on a wrong start pitch. The seven of the tie's own have FIVE different first losses: no leaving run at the note (2), the run homed on the staff above (1), the note's end refused as on the arc's far side by 0.02 of a space (1), two pieces leave one note -- a tie and a slur above it -- and the pairing cannot choose (2), paired then refused because the voices differ across the break (1). No rule reaches more than two.
- THE RULE IS ALREADY HIS (page-facts 2026-11-13, one arc in two pieces matched by instrument, same pitch a tie: *"Correct"*; 2026-12-17 the nearer of two stacked arcs is the tie); no sheet needed. A dry run of "the nearer piece with the nearer" reads 2 at most.
- THE OTHER UNPAIRED TIES: `end_unbound` 7 -- his note's end is bound every time, the OTHER end refused (far beyond its head 3, runs on into another curve 2, other 2); `page arc read at this note, not bound` 10 -- none has a page run, only a detector box, three of them on another staff. THE 131 LITOLFF TIES THAT HANG ALL HANG ON THEIR OWN START NOTE (85 unread, 46 written wrong; 41 never boxed): the note is what to fix, not the tie.
- MANAGER (ours): ties are not a track of their own this week. They follow the notes (131 of 175 Litolff tie losses) and a contiguous sample (11 more). The tie track of the week's plan is folded into the notes track.

## Probe AP (2026-12-21 00:40; Opus, read-only, ten minutes; the probe's counts from the pipeline's saved verdicts on e56c4c8ce against his truth, black heads only; heads matched by box value to the nine single-page gathers of tree a17f497ed, full-size twins by nearest box; two Breitkopf crops looked at by the probe; no dry run of a mend, no sheet; files `batch-1220/probe-AP/` in the manager's scratchpad): note lengths written wrong or left open -- NOT A LANE; the likeness is a stem joined by BOX in one reader and by INK in another
- WHAT WAS PULLED: every `adjudicate_duration` and `reconcile_duration` first loss on the nine pages, 42 rows (and 3 given to another staff). The six `bar_disagrees_with_decided` rows are `head_and_marks` quarters written where he has eighths, in blue; the bar changed nothing (the ledger label is wrong, as already noted).
- NO ONE INK SITUATION HOLDS A THIRD. The two largest, both ways (lost Breitkopf / Litolff; right Breitkopf / Litolff): (a) the stem the flag-and-tip reader joined by box and the stem the beam count joined by ink DISAGREE: 3 / 13 lost, 27 / 72 right -- 16 of 53 lost black-head lengths, ten times as common among the lost as among the right; and it flips with the scan: of 6 pocket losses on pp 2-4, 5 are right on the full-size scan. (b) an eighth with no beam on its stem and no detector flag box: 5 / 9 lost, 4 / 27 right; its losses split four ways at the tip reader (no stem joined by box 4; tip window "occupied" or "head at this end" 4; tip ink on both sides of the stem or running on 3; hook seen but not counted, or counted two 3). The rest: dots 5, two voices on one stem with different counts 4 (left open, honestly), hollow or whole-class heads 4, flag box against tip count 2.
- THE LIKENESS, AND IT IS A BREACH OF HIS RULE: the flag-and-tip path joins a stem to its head by BOX overlap (`rhythm._stems_on`, `geometry.stem_touches_head`; the tip window is placed on the stem's box, `gather._observe_stem_tip_ink`), while the beam count joins by INK (`beam_strokes.stems_by_ink`). Sean 2026-11-18: *"when joining things or separating things, we use the ink to distinguish or connect, not the boxes."* Where each value is read today: head place box; stem join for flag and tip box; tip window placed by box, ink read inside; beam count ink; flag level a detector box or hooks counted in ink.
- WHAT A MEND WOULD REACH IS NOT SHOWN: no dry run of "the tip reader takes the ink-joined stem"; in the two lost cases with no box-joined stem the ink join's own tip read found nothing either.
- PROCESS LESSON (the probe's): name the reader behind a reason word before a group is treated as one cause -- `beams_ambiguous` and `head_and_marks` each hold four unrelated ink situations.
- MANAGER (ours): not a track. One candidate goes to the ledger -- "the flag-and-tip reader joins its stem by ink, as the beam count does" -- owed under his 12-16 rule whatever its size, and to be dry-run on the full-size plate, where most of (a) already reads right.

## Probe AQ (2026-12-21; Sonnet; builds nothing; the probe's numbers by its scripts in the scratchpad `probe-AQ/`, not re-run by the manager; full-size Litolff pp 1, 2, 3, 5, 7, 8, 9 against his CARRIED pages -- provisional -- and Brahms pp 1, 4): the stem-to-head join by box, on the plates we now measure on -- NOT A LANE
- WHAT WAS ASKED: Probe AP found the flag-and-tip reader joins a stem to its head by BOX (`rhythm._stems_on`) while the beam count joins by INK (`beam_strokes.stems_by_ink`), with 13 Litolff and 3 Breitkopf lengths lost where they disagree on the pocket scan. Sean's rule (2026-11-18) makes the box join a breach whatever its size; the question was its reach at full size.
- COUNTED BOTH WAYS (black heads matched to his note lengths; 553 Litolff and 62 Brahms notes not matched, 216 of the Litolff ones never written): joins AGREE, Litolff 23 lost / 2,259 right, Breitkopf 4 / 1,140; joins DISAGREE, Litolff 5 lost / 140 right (the box takes a neighbour's stem as well 3 / 88; the box finds no stem where the ink does 1 / 44; the box finds one where the ink does not 1 / 3), Breitkopf 1 / 122.
- DRY RUN (the tree's own `rebuild_gather` and `run_stages`, unedited; one wrapper outside the repo gives the tip reader only the ink-joined stem at the 136 Litolff and 92 Brahms heads where the box took an extra stem; untouched heads drifted 0 times): reads 0 of the 3 lost, changes 0 of 225 right, invents 0. NOT RUN: the two "one join finds no stem" cases (2 lost) -- no tip row exists for a stem the box finder never boxed.
- CAUSE AND LESSON (the probe's): the pocket scan's 13 were the scan, not the join. A likeness found on the pocket scan is re-counted on the full-size plate before it opens anything.
- STILL TRUE: the box join breaks his ink rule. It stays on the ledger as a rule to put right when that reader is next opened, with no reach claimed.
- A SECOND SITUATION, COUNTS ONLY: an eighth standing alone (black head, no flag box, no beam), his length an eighth: Litolff 17 lost / 9 right, Breitkopf 3 / 4 -- 20 of the 26 lost black eighths on both plates (of 2,455 right). 14 of the Litolff 17 sit where the joins agree: the loss is at the flag never boxed, not at the join. A candidate ink situation for the ledger (a flag's own ink at a stem's tip), not sized as a lane.

## Full-size Litolff ledger, with the meter (2026-12-21 midday; the manager's run: `loss_ledger --baseline none` on a file exported, with no re-adjudication, from the whole-movement record `beethoven5-litolff-fullsize-mvt1-whole-20261220` -- pages 0-15 read together on 789e8d0fd, so the time signature is known -- cut to his seven CARRIED pages, full-size pdf pp 1, 2, 3, 5, 7, 8, 9; the truth is carried from his pocket answers and he has not looked the carry over: PROVISIONAL; files in the manager's scratchpad `ledger-fs2/out/`)

- CAUSE AND PROCESS LESSON FIRST: the first full-size ledger (a lane agent, the same morning, on the manager's single-page reads) said 80.8% right. Those reads did not hold page 0, so they carried NO time signature: 666 bar rests on silent staves were written four beats and none scored right. A page read alone on a plate with no master cell map has no meter. Ours: every page sample of the new plate holds the page where the time signature is printed, or is exported from a whole-movement record. That first ledger, Probe AQ's Litolff counts and the scan comparison in the 2.608 FINDINGS all used the meter-less files.
- THE COUNT: his marks right 9,169 of 10,197 (89.9%); 619 first losses (306 hidden) with 409 hanging on them; 178 extra marks of ours (67 hidden) with 57 hanging. Totals agree with `bar_truth score` on every kind and page. By kind, right of his: notes 7,078 of 7,621; rests 1,185 of 1,286; ties 318 of 492 (43 first, 131 hanging); slurs 66 of 114 (41 first, 7 hanging) + 36 extra; dynamics 277 of 343 + 39 extra; words 62 of 95; slashes 53 of 84; staccato 79 of 86 + 19 extra; fermatas 40 of 56 + 13 extra.
- BY STAGE (first losses, his + ours): ADJUDICATE decided to another value 218 + 1 (189 hanging); ADJUDICATE kept where nothing is printed 3 + 163; GATHER never boxed 141 (85 hanging); arc binding left open 52; GATHER boxed as another kind 44; left open 33; cannot tell 24 + 14; EXPORT decided, not written 22; refused 18 (43 hanging). ADJUDICATE 504, GATHER 186, EXPORT 43.
- NOT ALIKE WITH THE POCKET LEDGER, so no scan-against-scan percentage is given: the pocket ledger above is main e56c4c8ce (before hollow heads, 2.603, went ON); this record is 789e8d0fd (after it, before 2.604); the truth here is carried.
- TIES AND SLURS (the manager's scripts on the ledger rows): 131 of 174 lost ties hang on a note fault -- one step off 79, accidental only 21, a chord's note missing 13, two or more steps off 7, time slid 6, written as a rest 3, missing alone 2. (Pocket, e56c: chord's note missing 51, missing alone 26, one step off 23, accidental only 23.) The other 43: read and not bound 22 (page arc read at this note 8, line end 6, step conflict 5, end unbound 3), bound or decided as a slur 11, same-pitch neighbour 5, never boxed 2. Slurs: 41 first losses -- end unbound 14, read at this note and not bound 10, bound at a different pitch 4, step conflict 3, decided tie 3.
- WHAT THE FILE HOLDS AT THE 107 TIES WHOSE NOTE IS WRITTEN AT A WRONG PITCH (by script on the written file, the bar looked at, not the note): a tie already written in the bar 45; a slur written instead 28; the arc read, marked unread and not drawn 23; nothing 11. The scorer hangs a tie on the note at HIS pitch, so it cannot credit an arc on a mis-pitched note (Sean's idea, DECISIONS 2026-12-21; Probe AR).
- NOT VERIFIED: nothing here is checked on the print; the carried truth; whether a tie "written in the bar" is on the note in question.

## Probe AR (2026-12-21 afternoon; Opus, nine minutes, no pipeline change; Sean: "Start the probe."; the binder's saved runs on the full-size whole-movement record and on Brahms pp 1, 4, matched to his notes by ORDER in the bar; Litolff truth carried and provisional; the line-1 figures and the dry run RE-COUNTED BY THE MANAGER from the probe's saved rows `probe-AR/rows.{fs,brahms}.json` in the scratchpad -- they agree, dry run within two; nothing checked on the print): an arc drawn whatever its notes' pitch -- NOT A LANE AS WRITTEN; the cause is a notehead placed a step off, and the count hides 44 ties we already write

- CAUSE AND PROCESS LESSON: the arcs lost "to a wrong note" split in two. Most are already in the file on the mis-pitched note and only the scorer loses them (it hangs a tie on the note at HIS pitch). The rest are held back by the binder because the two heads read at different heights -- one head placed a step off by its own ink -- so a rule that tells tie from slur by where the heads sit inherits the same mistake. The fix for those is in the head-place reader, not the arc rule. Lesson (the probe's): before a probe measures a mark's ink, check the saved record holds it -- main's full-size record saves no arc tips; only lane 2.608's tree does.
- LINE 1, the situation both ways (an arc the binder connected at both ends, a note at an end written at a pitch that differs from his). Full-size Litolff ties: 72; 44 RIGHT BY PLACE today, 28 not (nothing drawn 13, a slur 8, an unread mark 7; the binder's reason: the heads conflict 10, a head between 6, a height unread 6, bound as different pitch 4, a chord's twin unread 2). Control, both pitches his: 205 of 210 right. Slurs: 2, both right; control 63 of 68. Brahms: 6 ties and 3 slurs, all right, all off by an accidental only; control 119 of 120 and 72 of 73. Not matched to two notes of ours: 36 of his arcs on Litolff, 41 on Brahms (into the next system or an unanswered bar; our bar has another number of note columns).
- LINE 2: his words in DECISIONS 2026-12-21; the never is ours (never an arc with an end we could not connect; never a tie between heads at different heights).
- LINE 3, dry run of (a) every connected arc drawn + (b) kind from where the two heads sit, applied to EVERY arc: Litolff reads 9, turns 11 right ones wrong (right ties called slurs), may draw up to 34 where he has none, about 160 blue; Brahms reads 2, changes 0, up to 2. With the ink-measured head places instead of whole steps: 3 of the 28 come right and 21 right ties lose their kind.
- TIE LEVEL, SLUR LEANING: not measurable on main's record (no tips); on the arc run's two ends it does not separate (270 of 282 Litolff ties inside the step slurs' range; n=32 step slurs). Brahms, real tips: ties median 0.12 of a space, max 0.73; one step slur only.
- THE CARRIED ACCIDENTAL (Sean, DECISIONS 2026-12-21), among ties bound at both ends: tied-to note wrong only by the accidental with the tied-from note right -- Litolff 3 (2 come right), Brahms 1 (comes right); tied-from note itself wrong -- Litolff 7 (1 comes right), Brahms 5 (0); right notes changed 0, accidentals invented 0. Most of the ledger's carry losses sit in bars where our file has no tie, so they follow the ties. Today the kind waits for the sounding pitch (`ownership._page_binding` accidental branch, `consequences.settle_page_arc_by_sounding`) and the carry is in `export._record_tie_spans`, only through a tie already written.
- WHERE THE ARC IS HELD BACK TODAY: `adjudicators/ownership.py::_page_binding` (conflict / between / unread, `_relation_over_guesses`, `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`), `head_hole_position.one_end_contested`, `stem_end_ledger_ink.arc_relation_at_kept_head`, `arc_claim.kind_from_ends`.
- THE MANAGER'S READING OF THE PROBE'S ROWS (OURS; not a dry run): of his arcs the binder bound at both ends and then held back for a height reason, 36 are ties and 7 slurs; drawing ONLY those held-back arcs in blue as ties would reach 26 of the 28, write 3 of his slurs as ties, and draw up to 30 blue ties where he has none (an upper bound: his 36 unmatched arcs are among them).
- BACK TO THE LEDGER: the head read a step off (Sheet A of `out/print/questions-1221/`: half notes in held, tied wind chords) -- ROADMAP 2.610's situation; the scorer crediting an arc by the two notes it joins, apart from pitch (the truth session's tool).

## The step-off notes on the full-size plate, by how the height was decided (2026-12-21 afternoon; the manager's script on the ledger's 105 first-loss rows `note one step off` and the readers' saved verdicts for each row's box, cut from the whole-movement record by Probe AR (`probe-AR/cut/fs.json`); STAGED; his pages carried, provisional; no dry run; three cases looked at in close-up, DECISIONS 2026-12-21 "SHEET A")

- 34 -- a head ON the staff whose ink reading was refused ("no reading of this head's ink fits"; the hole off the grid or disagreeing): written at the BOX's step with the two neighbouring steps as candidates (`restate_pitch / position_and_clef_head_place_near_steps`). 33 hollow; his pitch is among our candidates in 33; 33 ties hang on them. ROADMAP 2.610's situation.
- 42 -- a head OFF the staff: the ledger lines read and a step wrong 27 (found at the box's staff-side edge 17, through the middle 8; 19 hollow; 20 ties hang), or not read and the head placed by the box centre 15 (the count does not fit the gaps 6, no line at the box 3, no rungs 3, the line not beyond the staff edge 3; 10 ties hang). ROADMAP 2.609's situation.
- 16 -- on the staff, ink and box agree and both are a step off (11 hollow; 5 ties hang).
- 5 -- on the staff, ink and box disagree and the ink was taken; the box had his pitch in all 5 (7 ties hang).
- 8 -- other (placed plain with no ink reading named 6; a clef change 1; the stacked upper head 1).
- NOT COUNTED: the right side (how many right heads each reader's rule holds) -- that is the probe's line 1 for 2.609 and 2.610 before either opens.


## Probe AS (2026-12-21 afternoon; Opus, fifteen minutes, read-only; Sean: "Start both"; the tree's own `_head_places_from_ink` run today on the page ink WITHOUT the arcs' claimed ink, which the saved cut does not hold; the probe's numbers, line 1 RE-COUNTED BY THE MANAGER from its saved rows `probe-AS/heads_{full,brahms}.json` in the scratchpad -- on-line refused hollow heads 123 right / 26 a step off by the manager's staff bounds against the probe's 126 / 33; full-size truth carried, provisional; pocket control not run; nothing checked on the print): a hollow head on the staff read by its own ring (ROADMAP 2.610) -- NOT A LANE AS WORDED

- CAUSE: the 33 hollow heads of the 34 are ONE situation -- his note is ON A LINE and we wrote it in the space beside it. The ink reader refused, and the place fell back to the centre of the detector's box, which sits on the space side. On this scan the hole is OPEN on one side of its line in 21 of the 32 on a staff line (the ring is broken, the white runs out); both halves are closed in 11 (Probe AM's height case, at most).
- PROCESS LESSON (the probe's): count how many heads show a closed ring on the scan as read -- a five-minute script -- before wording a rule about a ring. Sean had already ruled (page-facts 2026-12-16, worn plates) that a hollow head's ink may not close on the side away from the stem and is still a hollow head; the ring rule's premise went against it.
- LINE 1, both ways (the reader refuses a hollow head matched to his note): full size, on a line 126 right / 33 lost, in a space 13 / 0; Breitkopf pp 1, 4: none (its 54 refused hollow boxes are not written notes of his). Black heads under the same refusal: 24 right / 3 off on the full size, 7 / 0 on Breitkopf. The refusals are several checks ("nothing on one side of the line" 74 right / 14 lost; "no hole at that step" 30 / 7; "edge line beyond" 7 / 4), the same mix among right and lost. The right ones are carried onto their line by two later readers ("head cut" 58, "head hole" 12) or by a better-centred box. Saved answers reproduce 3,178 of 3,224 (full size) and 1,371 of 1,374 (Breitkopf); 27 of the 34 refuse in the replay and 3 read right without the arcs' claims, so a tie's end over the head is part of the cause in at least 3.
- LINE 2: none of his recorded words give the ring rule and its never; his 2026-12-16 words cut against it. No sheet made.
- LINE 3, the gate FAILS: the ring owned by ink (join by the line's own thickness) reads 4 of 33 and writes 3 of them wrong; 64 refused right heads newly read right, 0 right changed. Adding "a half hole touching a line names that line": reads 10-13, writes 4 wrong. Every wrong one is in a column of three heads and takes the neighbouring head's white.
- WHERE THE VALUES ARE READ TODAY: the written step of a refused head -- BOX (centre row, `gather._place_as_today` via `_ink_place_as_today`); which white piece is the head's -- BOX (`head_place_ink.own_holes`, a share of the piece inside the box); the join across a line -- ink, with a height cap; the own-hole decision runs only when the reader already has candidates (`head_place_ink.head_place`).
- THE MANAGER'S MEASURE ON THE PROBE'S ROWS AND PROBE AM'S (OURS; his note's place against the middle of the detector's box, heads on the staff matched to his notes): Sean on Sheet A, DECISIONS 2026-12-21: "The boxes are all off." A hollow head whose note is ON A LINE: the box sits half a step or more away in 155 of 342 on the full-size pages (45%), 32 of 117 on the pocket scan (27%), 5 of 15 on Breitkopf by one script and 1 of 14 by the other; the detector calls it an "in space" head 259 of 342 times at full size, 59 of 117 on the pocket scan, 0 of 15 on Breitkopf; its box there is the shortest of any head (1.12 of a space against 1.32). A hollow head in a space: 14% / 2% / 1 of 8. A black head on a line at full size: 15%. So the detector's box on a Litolff half note on a line is a box of PART of the head, and every reader that looks only inside the box (the ink place, the hole's owner) reads a part too. Not a dry run; the cause of the short box (the plate's own half-note shape, or the scan's size) is not known.
- BACK TO THE LEDGER: a hollow head on a line whose box holds only part of it; hole ownership by box (`own_holes`) as a box answer.

## Probe AT (2026-12-21 afternoon; Opus, twenty minutes of an hour, read-only; Sean: "Start both"; the probe's script on the saved verdicts -- reader code byte-identical 789e8d0fd..HEAD in `annotate/` and `adjudicators/position.py` -- and `far_head_reader.FarHeadPage.read` called today on page ink without the accidental, text and page-owner inputs: reproduces Breitkopf 295 of 302, full-size p1 101 of 105; full-size pp 2-9 NOT rerun; line 1 RE-RUN BY THE MANAGER from the probe's rows `probe-AT/far.{fs,brahms}.json` -- it agrees; hollow / black told by OUR written note length; full-size truth carried, provisional; no crop looked at; pocket control not run): a head beyond the staff placed by its own ledger lines (ROADMAP 2.609) -- NOT A LANE AS WRITTEN

- CAUSE: the losses are HOLLOW heads. Far heads matched to his notes, full size: hollow 212 right / 35 a step off, black 661 / 15; Breitkopf 293 / 1 with only 6 hollow far heads on pp 1, 4 (the second publisher cannot test it). 27 of the 35 hollow ones are written one step AWAY from the staff; in 22 his note is ON a ledger line and we wrote the space beyond it (the manager's count on the rows: his note on a line in 28 of the 35). It is 2.592's situation -- a hollow head on a line is cut in two by its line -- outside the staff: on full-size p1 the pipeline's own head-ink finder (`ledger_grid.head_ink_box` -> `head_extent.ink_extent`) either cut every lost head's ink at its own line, so the line stands at the ink's edge, or said `too_tall` and the box answered. "A box edge decides" is not the likeness for most of the 42; a neighbour's line reaching in (Sheet A tile 3) is one case.
- PROCESS LESSON (the probe's): the rule it was handed would replace a decision that already reads the ink; the fault is one step earlier, in finding the head's own ink. Check the ink a rule stands on, on the plate that fails, before checking the rule.
- LINE 1, by the reader's route (right / a step off; full size, then Breitkopf): ink, ON the line 422 / 4, 145 / 0; ink, the space beyond 245 / 12, 99 / 0; box, ON the line 133 / 6, 37 / 1; box, the space beyond 57 / 11 -- hollow 10 / 10 -- , 21 / 0; not read and placed by the box's middle 16 / 17 -- hollow 7 / 11 -- , 2 / 0. Totals 873 / 50 (the 50 hold rows that hang on other losses; the ledger's first losses are 42). Neither side of the 0.20 touch nor of the gap fit was measured.
- LINE 2: his words exist (page-facts: "the line must touch the head's ink -- on either side is enough"; "a ledger THROUGH a head (stubs on both sides) means the head is ON it"; "a visible ledger at the head's staff-side edge beats a rung hidden inside the head"; DECISIONS 11-26: "the ledger lines are all connected to the ink of the note that they are a part of"). None covers a hollow head cut in two by its line. No sheet.
- LINE 3, nothing reached: ON-or-beyond decided by `head_ink_box` with the reader's own line and count kept: Breitkopf reads 0, changes 0, invents 0; full-size p1 reads 0 of 6, changes 0. With no box fallback it leaves 26 of 93 right heads unplaced on p1 and 59 of 287 on Breitkopf. A ladder of the probe's own finding broke 6 to 31 right heads on Breitkopf and was dropped.
- 2.604 moves no head's step (its own docstring): 0 of these.
- WHERE THE VALUES ARE READ TODAY: which line is the head's -- ink (`measure_ledger_rungs`, `_jut_from_head_ink`); ON or beyond -- the ink extent where it is one head, otherwise the BOX (`find_note_line`, `TOUCH_TOL_SPACES`, `through_the_box_middle`); an unread head -- the BOX's middle (`restate_pitch`, `position_and_clef_ledger_unread`).
- THE TWO PROBES TOGETHER (the manager, OURS): one situation, not two. A HOLLOW head whose note is ON A LINE -- a staff line (33, Probe AS) or a ledger line (22 to 28, here) -- is written in the space beside it: 55 to 61 of the 105 step-off notes on the full-size pages, with about 50 of the 79 ties that hang on a step-off note. In both the head's own ink is found in part (the detector's box holds part of the head; the ink finder stops at the line), and every later reader reads the part. First seen 2026-12-16 on the pocket scan (2.592 round 3); 2.593 and 2.603 were sized there.
- BACK TO THE LEDGER: a hollow head on a line, found whole; the box-middle answer for an unread far head and the box route for ON-or-beyond stay box answers until then.

## Probe AU (2026-12-21 afternoon; Opus, eight minutes, read-only; Sean: "Run it"; `page_own_hollow_heads` run today on page ink with only "a head box stands there" lifted, the clef / key / meter / tremolo boxes NOT passed in; "today" is Probe AS's and AT's rows, not a re-run; half notes told by the detector's class; full-size truth carried, provisional; pocket pp 2, 4 only; totals RE-COUNTED BY THE MANAGER from `probe-AU/rows_full.json` in the scratchpad -- they agree; the three right -> wrong LOOKED AT by the manager in close-ups of the page ink, a look, not the print): a half note that HAS a box, placed by its likeness to this page's own half notes (ROADMAP 2.610 / 2.609) -- CLOSE ON THE STAFF, NOT A LANE BEYOND IT

- CAUSE (the probe's): the pictures are sound. `learn_page` sorts a learning head as line or space by where its RE-CENTRED INK sits, not by the detector's class (46 of 773 matched learning heads sorted wrong; the detector's "in space" class on 296 heads that sit on a line never reaches the pictures). His step passes the likeness cut at 56 of the 75 lost boxed half notes (38 alone, 18 with another step) and at 771 of the 892 right ones. What fails is WHICH HEAD A FIND BELONGS TO -- a value read from boxes (the probe's widened box, the detector's box, mates within 1.6 spaces).
- PROCESS LESSON (the probe's, ours): settle which head a find belongs to, by ink, before what it reads; every wrong answer in Probes AS, AT and AU took a neighbouring head's ink.
- LINE 1, boxed half notes with his place (right / lost; his step passes at): full size, on a staff line 300 / 42 (38 of the 42); on a ledger line 117 / 18 (14); in a space beyond the staff 151 / 14 (4); in a space on the staff 324 / 1. Breitkopf pp 1, 4: 27 / 0.
- LINE 2: none of his recorded words give this rule and its never; the ground is his 2026-12-19 words on the hollow-head reader. A sheet was made (`probe-AU/sheet/`) and NOT sent: the manager's close-ups settle its question.
- LINE 3, full size (lost fixed of 75 / right turned wrong / invented): (a) the picture decides every boxed half note 37 / 32 / 0 -- 23 of the 32 are spaces beyond the staff moved onto the next ledger line; (b) only where today's answer came from the box 21 / 3 / 0; (c) only to choose among our own candidates 16 / 3 / 0, all 16 on a staff line. Breitkopf: 0 of 27 changed, all three ways. Pocket pp 2, 4: (a) 5 of 6 fixed, 10 of 120 broken; (c) 2 / 0. Beyond the staff: (b) reads 5 of 32, (c) 0. Anything written would be blue (`ACCEPT` is a measurement).
- THE MANAGER'S CUT, heads ON the staff only, where the pictures give ONE step (OURS, from the rows): lost 26 come right and 7 stay wrong; right 572 unchanged and 7 turned wrong; the pictures give several steps at 14 lost / 93 right and none at 2 / 27 -- those stay as today.
- THE THREE RIGHT -> WRONG OF (b) AND (c), THE MANAGER'S LOOK (close-ups `probe-AU/close3.png`; the saved boxes): two are NOT right notes turned wrong. p2 Horn `glyph/2/0/4/0/6` and p9 Oboe `glyph/9/1/1/4/6` are the LOWER note of a second whose head sits on a line and is boxed TWICE, as an upper half and a lower half, each "in space"; the other note of the second, across the stem, has its own box (the probe's "no box of its own" does not hold in the record). The upper half-box was matched to his upper note and counted right; the lower half-box is written a step low; the pictures put BOTH half-boxes on the line the ink shows. The third, p5 bass staff `glyph/5/1/11/11/3`, is a real miss: the head is where he has it (step 5), a black head of the other voice sits on top of it, and the picture answers two steps low.
- ONE HEAD BOXED AS TWO STACKED HALVES (the manager's script on the saved boxes: two hollow-head boxes in one bar, one above the other, each under a space tall): 80 pairs on the seven full-size pages (pp 2, 7, 8, 9 hold 62). Today one box of the pair is usually right and the other dropped (56); about 10 pairs carry a lost note. 2.592 round 3 saw this on the pocket scan (2026-12-16).
- NOT VERIFIED: the print; the pocket control for (b); the clef / key / meter refusals; how the seven on-staff right -> wrong split beyond the three looked at.
- BACK TO THE LEDGER: a half note beyond the staff (the pictures reach 5 of 32 and move 23 right ones); a half note with another voice's head on top of it.

## Probe AV (2026-12-21 evening; Opus, four minutes, no pipeline change; Sean: "Start both"; the full-size ledger's 34 rows `note written as a rest` / `boxed as restWhole` and every restWhole box on the truth pages, his bar found BY PLACE -- the box's centre inside his bar box; rulings are the saved ones of 789e8d0fd; six close-ups and two wide crops looked at, a look and not a count; Litolff truth carried and provisional; the flagged-bar count RE-COUNTED BY THE MANAGER from the truth files and the ledger): "a note boxed as a whole rest" -- NOT A LANE; the situation does not exist; a quarter of the full-size ledger sits in bars scored against the wrong bar
- CAUSE: none of the 34 is a note. Every box stands on a printed whole rest. 32 rows come from the SCORER: `bar_truth.score_file` pairs his bar with ours by cell number (`w.bars.get((page, system, staff, cell))`), and our read cuts full-size p7 system 0 into 21 bars where the print has 22 (his bars 218 and 219 merged: one barline missed) and p8 system 1 into 13 where the print has 12 (one barline invented). From that bar on each of our bars is scored against his neighbour; where winds and strings answer each other bar by bar that sets our whole rests against his notes. 2 rows (p5 Flute 167, Clarinet 163) are the box on the other player's whole rest (his `|| R`, the 12-18 Oboe 167 answer); the lost eighths beside them are another reader's.
- PROCESS LESSON: the carried truth files ALREADY record this (`read_disagrees.items` in pages 7 and 8: 134 instrument-bars, "the full-size read numbers this bar cell 13, the print's order is 14") and neither the scorer nor the ledger reads it. A "first loss" was believed without checking that his bar and ours are the same piece of the page (CLAUDE.md section 6: match by place). The manager ranked the next lanes from these rows and brought Sean the 34 as a group: a count taken from the ledger without a look at one crop.
- SIZE (manager, by instrument name and bar number, so the two violin staves fall together; the probe's count by cell is 312 of 1,263 rows): 359 of the 1,263 ledger rows and 259 of the 797 first losses lie in the 134 flagged bars -- rest or value 71, note written as a rest 37, extra note 36 (of 87), note missing alone 36, dynamics 34, chord member missing 11. Pages 7 and 8 carry 354 of the 797 first losses. Not every such row is false; none can be trusted until bars are matched by place. The step-off notes are almost untouched (8 of 117), so the ground of 2.610 stands.
- LINE 1, by place: full size 690 restWhole boxes -- 685 in a bar where he has a whole rest (674 decided, 11 abstained, 10 of those the other player's rest), 4 in a bar of other rests, 1 on a black eighth head (Viola 104, abstained, not written). Notes written as rests: 0. Brahms pp 1, 4 (tree before 2.603): 98 boxes, 92 in a whole-rest bar, 2 among other rests, 4 on an accidental's or a head's ink and decided as rests (Oboe 64 on a natural's foot; Violin 67 three boxes): a different, small situation, back to the ledger.
- LINES 2, 3: no rule, no dry run -- a rule would read 0 of 34.
- BACK TO THE LEDGER (ours): (1) TWO BARLINE FAULTS on full size -- one missed (p7 system 0, between his 218 and 219), one invented (p8 system 1) -- are the real first losses behind most of these rows; (2) the ledger and the scorer must pair bars by place where the truth holds a place map, a change in the truth session's tool and Sean's to allow there; (3) every ranking taken from pp 7 and 8 rows before this is withdrawn (the manager's 12-21 afternoon list: notes boxed as rests 34, part of the extra notes, rests never boxed, missing notes). Not verified: the tree's rest reader on today's ink; the pocket control; p1 Oboes 33.

## Probe AW (2026-12-21 evening; Opus, six minutes, no pipeline change; Sean: "Start both"; the full-size ledger's 73 first-loss rows `extra note` that are notes; the print looked at only on pp 7 and 8; pairs counted by the probe's script with `head_extent.ink_extent` called today on the page ink; "right" there means written and not in the ledger; Brahms from the e56c read, before 2.603; Litolff truth carried and provisional; NOT re-counted by the manager beyond the flagged-bar figure): notes we write where he has none -- NOT A LANE YET; a third are the mis-cut bars, the largest real group is a hollow head boxed twice, and nothing we have can say which ink is one head
- CAUSE: 28 of the 73 are printed notes standing in the bars Probe AV found scored against their neighbour (13 on p7 system 0, 15 on p8 system 1): the ledger's stage "ADJUDICATE: kept where nothing is printed" is false for them. Of the other 45, 26 share one likeness: a hollow-head box that overlaps another written hollow head in the same column about one step off -- 11 where the partner is itself a step off (ONE head boxed as two halves, Probe AU's case, larger than its 6), 15 where the partner is right (a box on part of a written head, or between the two heads of a third). Brahms pp 1, 4: 0 of 5 extras are such a pair.
- PROCESS LESSON: an extra note's stage is only true once the box's place has been checked against his bar box.
- LINE 1 (pairs of written head boxes in one column whose ink overlaps by more than half a head): full size 26 extras against 72 pairs where both heads are his and right; Brahms 0 against 48.
- LINE 2: his words cover it (page-facts 2026-10-26, the 2.204 tiles: "a second puts heads on BOTH sides of it", "the HIGHER note of a second always on the RIGHT") -- two heads a step apart never stand stacked on one side of the stem. No sheet made.
- LINE 3 FAILS: `head_extent.ink_extent` grows through touching chord heads ("too_tall" / "not_one_head" on 23 of the 45) and cannot say that two boxes are one oval; "the two ink centres coincide" removes 17 extras and 8 of his notes.
- WHERE READ: which ink is one head comes from the BOX today (class; pitch from the box centre); the second box is kept by `adjudicate_notehead_is_not_a_notehead`, and the head's ink claim (`page_heads.file_one_claims`, GATHER) did not refuse it. The missing piece is the same as Probes AS / AT / AU: a reader of a hollow head's own ink.
- BACK TO THE LEDGER: 8 black heads with no neighbour (p3 bars 102, 109; p5 167; p9 284, 290; p1 Horns 18); 11 one-offs a space or more from his head. None of the 73 is hidden: 45 plain, 28 blue. Lane 2.610 round 1 (running) already carries "two stacked half-boxes over one head are ONE head": the 11 are its to count; the 15 are not.

## Probe AX (2026-12-21 evening; Opus, six minutes, no pipeline change; Sean: "Start it"; the tree's own page-wide pass re-run on each truth page -- `render_page` -> `detect_staves` -> `measure_extractor.extract_measures(staged_page_wide=True)`, no detector, `_system_barline_columns` and `_gap_has_rule` wrapped only to record what they decide; both saved bar counts reproduce (p7 21/19, p8 15/13); 32 systems: full size pp 1, 2, 3, 5, 7, 8, 9, Brahms pp 1, 4, pocket pp 2, 3, 4, 6, 8, 9, 10; a system that agrees with his bar count is TAKEN as right -- the probe's assumption; the two faults' column records read by the manager in `probe-AX/clusters.json`, the other counts not re-counted; the two crops a look, not the print checked by Sean): a barline missed, a barline invented -- two faults in 32 systems, each with its own cause in the shared measure reader; NOT A LANE BY SIZE, a mend of two branches
- MISSED, full-size p7 system 0, x=3155 (his 218|219), every staff: the printer STOPS the barline between the staves where "sempre piu p" is printed across it. Eight of nine staves see the line; between the staves it is inked on 75-88% of the rows in six gaps (0.86, 0.75, 0.88, 0.76, 0.76, 0.87; the two gaps between instrument groups are open, as at every barline), and the gap test asks 90%, so no gap counts as crossed and `_system_barline_columns` refuses it as "a majority show a rule and no gap holds it: a stem alignment". The pocket scan reads the same barline only because one gap scores exactly 0.90.
- INVENTED, full-size p8 system 1, x=2854 (near his 268|269): the stems of a tutti downbeat chord, 3.5 spaces right of the real barline at x=2746 (votes 8 of 10; one gap at exactly 0.90). The older vote rule's `_drop_close_outliers` dropped the LEFT of the close pair -- the real barline; the system-column pass put 2746 back from its through-ink and abstained on 2854 ("the old decision stands"), so both stood.
- PROCESS LESSON: a gap test written for a clean drawn line meets the printer's habit of stopping a barline for a word; and an abstain that keeps "the old decision" inherits whatever the old rule's blind tie-break did. Both faults stand on a number at its exact edge (0.90) that was never measured on both sides.
- LINE 1: barlines broken in some gap and still read 23 (full size 9, pocket 9, Brahms 5) against 1 missed; look-alikes rightly refused 19. Columns kept on the old rule's word 11: 10 right, 1 invented. On every page all staves of a system get the same number of cells, so "the staves disagree on their bar count" would catch neither fault.
- LINE 2: no recorded ruling of Sean's on a barline broken by a word; the nearest is page-facts "a long stem through stacked heads is a chord stem, never a barline" (2.204c). Sheet B cut for him (`out/print/questions-1221/Sheet-B-barlines.png`; B the missed barline, E the invented one, C the real barline beside it, A, D, F right ones).
- LINE 3 (dry run outside the pipeline): "a majority of staves see the line and it runs through most of the system's usual gaps, broken or not" finds the 1 missed, changes 0 right, invents 0 (the fault fills all its usual gaps; the nearest look-alike a quarter). The stem column: "kept only on the old rule's word and standing nearer a through-running barline than the narrowest bar" separates 3.51 spaces from 5.33 and more -- one case, a number not measured on a second.
- IF MENDED: shared `tools/omr/measure_extractor.py` -- `_system_barline_columns` (the "no gap holds it" and the abstain branches) and `_drop_close_outliers` no longer deciding where system columns are read; the page-wide pass at GATHER; every value from ink (per-staff rule, gap fill). WHY IT MATTERS BEYOND TWO MARKS: these two cuts stand in front of about a third of the full-size ledger's first losses (Probe AV).

## Probe AY (2026-12-21 night; Opus, eight minutes, read-only, nothing built; Sean, asked whether to try the main path on his already-judged pairs: "Try it"; pocket Litolff pp 2-3 scored on his steps from lane 2.584's set, full-size Litolff and Brahms on head COUNTS only because their expected steps came from box centres; the probe's numbers, not re-counted by the manager; the manager looked at 24 of the 47 changed pocket thirds and 16 Brahms cases on contact sheets): one head or several, read place by place along the stem -- a YES can be trusted, a NO cannot; NOT A LANE
- ASKED: never cut touching ink; at every line and space along one stem's stretch ask "does a head like this page's own heads sit here?" (2.603's pictures, learned for black heads too); two neighbouring yeses on one side of the stem are one head.
- CAUSE: the place-by-place likeness almost never says yes at a wrong place -- 1 of 225 places one step off a pocket third, 0 of 206 off a lone head, 1 false yes in 510 random places -- but it says NO at real places when a second head touches the one asked (19 of 150 in-staff third places) or the head stands on ledger lines (55 of 84): the picture's surround is learned from lone heads in the staff, so a touching mate or missing staff lines lower the fit. The fault is lost heads, not invented ones.
- PROCESS LESSON: expected steps taken from box centres are off by a step on touching heads (full size, Brahms); a probe of an ink reader must be scored against his truth steps, never box-made ones.
- RULE (OURS, not confirmed): a notehead is a mark on a line or in a space that looks like this page's own heads of its kind; a stem carries as many notes as its places holding such a mark. Never two heads a step apart on one side of the stem (the better fit; too close: cannot tell); never where the picture fits no better than the next place; never over blank paper. The number beside it: the cut sits halfway between the page's plain lone heads (10th percentile likeness) and the same picture one place off them (95th): 0.61-0.70 on pocket, full size and Brahms (pocket p2 hollow on a line: 0.851 / 0.499 -> 0.675). Both sides on his pocket cases in the staff: his places in thirds clear it 131 of 150, places one off his 1 of 225; lone heads 96 of 103 against 0 of 206.
- DRY RUN, pocket pp 2-3: thirds -- reads 11 of 28 wrong ones at both his steps (hollow 9/17, black 2/11); changes 30 of 89 right ones (13 lose a head, 10 lose both, 7 a step off); 13 heads a step off in all; cannot tell 0. Fourths and fifths: 8 of 11 right kept, 4 of 5 wrong read. Lone heads 107 of 120 stay one at his step. Beyond the staff: thirds 7 of 27 right kept (inside the staff 52 of 62), lone heads 11 of 17 (inside 96 of 103).
- DRY RUN, full size (truth carried, counts only): both-his groups 126 of 156 keep two, 30 drop to one; copies 16 of 17 come to his count, 1 reads more; lone heads 264 of 280 agree with the box step; random places 0 false yes in 210; lost groups unscored.
- DRY RUN, Brahms pp 1, 4 (counts only): both-his pairs 45 of 62 keep two, 17 drop to one; lone heads 69 of 80, one invented; random places 1 false yes in 200.
- Neighbouring yeses: none on pocket or Brahms, 10 pairs on full size; the same-side referee decided 2 right and 2 wrong -- untested. Black-head pictures are learned on every page from plainly placed lone heads (Brahms p1 has too few hollow heads in a space to learn that picture).
- THE MANAGER'S LOOK (contact sheets `probe-AY/sheet_pocket_thirds.png`, `sheet_brahms.png`): both false yeses are RESTS -- the Brahms "invented head" sits on an eighth rest under a dotted half note, the random yes on a rest block on a staff line; ink the rest readers already claim. The Brahms misses seen (14) are all the lower head of a black third fused with its mate on ledger lines below the staff. The pocket misses seen are thirds with a slur through them, beamed black thirds on ledger lines, and at least 3 of 24 where the probe asked BESIDE the head (the box drawn on blank paper right or left of it: the x came from a box) -- so the miss count is overstated by an unknown amount.
- WHERE READ: count, step, hollow or black from the ink; which stem and stretch from the box; the cut from the page's own plain heads (themselves picked by detector box).
- NOT RUN: his 12-17 sheets (their trace is gone; same population as 2.584's set), 2.582's 53 copies and 5 real notes (no coordinates), 2.610's halves / part-boxes / unisons, the 11-30 tall-box sheet; pocket p3 read with p2's pictures; full-size and Brahms steps.
- VERDICT: not a lane -- it changes right ones (30 of 89 pocket thirds, 30 of 156 full-size groups, 17 of 62 Brahms pairs). Missing: a likeness that holds when a mate touches (judge the head's own oval, or ask with the mate's place filled in); a picture for heads on ledger lines; the x of each place from the stem's ink; truth steps for full size and Brahms. What stands today: a YES as a one-sided witness (two boxes on one yes are one head: 16 of 17 full-size copies).
- Scratch: `probe-AY/` (ay.py, run.py, score.py, count.py, dist.py, crops/, crops_*.txt, rows_*.json, model_*.json).

## Probe AY round 2 (2026-12-21 night; the same Opus agent, twelve minutes, read-only; Sean: "Keep exploring this ... keep going back to the lane until you see the progress we're looking for"; the larger Litolff printing imslp575951 -- truth CARRIED from his pocket answers, PROVISIONAL -- and Breitkopf Brahms 1 pp 1, 4, scored on his steps: his pitch at the cell and beat under the written staff's own clef, never a box centre; each change measured alone; the probe's numbers, not re-counted; the manager looked at the full-size contact sheet and at eight named crops): aim from the stem, judge the oval -- Brahms is near the gate, the Litolff chords on ledger lines are not
- CAUSE: what still fails is one ink situation -- a Litolff chord on ledger lines above the staff, a ledger line through its heads: 122 of 334 such both-his pairs fail (54 lose a head, 57 put one a step off); Brahms's ledger chords read 153 of 154, the full-size staff interior 119 of 131.
- PROCESS LESSON: two of the probe's own errors surfaced only against his truth -- clefs read per part and not per staff, and the head placed a half-width outside its stem (the stem's ink overlaps the head's edge). A reader probe is scored on his steps before any of its misses is believed.
- EACH STEP ALONE (pairs kept / lone kept / invented; full size of 712 / 301, Brahms of 324 / 150): round 1's box aim -- full 552 / 280 / 3, Brahms 295 / 146 / 8. (1) Aim from the stem's own ink (stem found on 1118 of 1174 groups and 479 of 482; the rest from the ink's centre): full 512 / 264 / 3, Brahms 295 / 143 / 6 -- worse alone on the full size. (2) The likeness judged only inside the head's own oval: full 554 / 266 / 6, Brahms 316 / 143 / 5. Side rule (stem up: heads at its left; stem down: at its right; the far side only as the other note of a second -- page-facts 2026-10-26): full 554 / 267 / 5, Brahms 321 / 143 / 0 -- kept. (3) Separate pictures for heads beyond the staff: worse on both (full 494, Brahms 320) -- dropped; 4 to 21 plain far heads a page, no off-place side to size the cut. (4) No place inside another mark's BOX (a box-made stand-in for claimed ink): worse on both (full 552, Brahms 312) -- dropped. The mate-filled picture and "take one head away": not run.
- FINAL (stem + oval + side rule): Brahms black pairs 311 of 312, hollow 10 of 12, lone 142 of 148 and 1 of 2, invented 0, wrong groups read 1 of 8. Full size (provisional): hollow pairs 178 of 226 (18 lose a head, 30 a step off), black 376 of 486 (65 lose a head, 44 a step off, 1 invents), lone 42 of 45 and 225 of 256 (4 invent), copies 6 of 10 to his count, wrong groups read at his steps 89 of 151 (round 1's aim 83).
- THE REFEREE on real neighbouring pairs: full size decided right 45, kept the wrong one 27, cannot tell 17; Brahms one pair, right. Wrong a third of the time on the full size.
- MISSES LEFT, BY WHAT THE INK SHARES (full size): chords on ledger lines above the staff with a ledger line through the heads 122 of 334; a head on or just past the staff's edge 23 of 247; both heads lost inside the staff 12 of 131 (not looked at by the probe); lone heads beyond the staff 12 of 61.
- THE MANAGER'S LOOK (`probe-AY/r2/look8.png`): `full_E_0007` -- a black third above the staff printed as ONE fused blob two heads tall, ledger stubs out both sides; the upper head read a step high: the places beyond the staff were counted from the staff's spacing carried outward, not from the printed ledger lines (page-facts: a far head is placed by its ledger lines only). `full_E_0052` -- two clear hollow heads a third apart inside the staff, slurs through, a barline close at the left: both lost, cause not known (the barline taken for the stem?). `full_E_0038` -- the box "where he has a note" sits on beam ink: the expected place is wrong there, not the reader. INVENTED: three are real false yeses on other marks' ink -- a flag's tail (`0373`), the start of an arc (`0842`), part of an accidental (`1170`); `0013` is a neighbouring head given to another stem by the truth mapping. So judging only the oval buys the touching heads and costs some of round 1's "a yes can be trusted" (full size invented 3 -> 6 before the side rule).
- WHERE READ: stem place and direction, head place, size, oval, count, step, hollow or black, staff lines -- ink; which stem, the stretch, the heads the pictures are learned from -- box; expected steps -- the written file and his truth.
- NOT VERIFIED: two voices at one beat on one staff (his notes given to the nearest column); 2.610's halves, part-boxes and unisons not mapped by id; the tall-box sheet, the pocket control and a third publisher not run; full-size truth provisional.
- VERDICT: Brahms near the gate; the full size not a lane (158 of 712 right pairs changed). Round 3: beyond the staff the places are the printed ledger lines' own ink; a fused pair read by taking one head away or by the pair's own picture; other marks' ink from the record's claims, not boxes.
- Scratch: `probe-AY/r2/` (ay2.py, run2.py, truth.py, score2.py, rows_*.json, crops/, crops_*_E_stem_oval_side.txt, sheet_*.png).

## Probe AY round 3 (2026-12-21 night; the same Opus agent, twenty-four minutes, read-only; start = round 2's reader (stem aim + oval + side rule); Brahms pp 1, 4 the control -- a step that leaves it worse is dropped; full-size Litolff truth CARRIED, PROVISIONAL; scored by the staff's beat as a whole; the probe's numbers, not re-counted; the manager looked at the invented sheet and the first sheet of misses inside the staff): ledger lines, fused pairs -- the idea holds; what fails now is the probe's own stand-ins for readers the pipeline already has
- CAUSE (the probe's): most of what still fails on the larger printing sits beyond the staff, where the places were carried from the staff's spacing instead of read off the printed ledger lines. Reading the rungs from the ink repairs 41 of the referee's 55 wrong decisions, 14 of 30 hollow pairs a step off and 3 of 10 copies -- but the probe's own stub-based rung finder misses the short ledger lines of Breitkopf (3 right cases lost), so it fails the control.
- PROCESS LESSON (the probe's): the reader inherits helpers unchecked. `page_own_hollow_heads.local_lines` (LANDED with 2.603) re-measured at a stem slips by its full reach (11 px, about 0.4 space) where a dynamic or slur lies under the staff, and a whole staff is then read up to two steps off (15+ Brahms lone heads); the probe's stem finder took a barline for a stem; its first scoring called the other voice's head invented.
- PROCESS LESSON (the manager's, from the sheets): the misses left are more and more the probe's homemade substitutes -- a stem finder, a rung finder, box-made claims, a staff-line re-measure -- for things GATHER already reads. On the first sheet of 24 misses inside the staff the place asked stands on blank paper beside the head or against a barline in about half the tiles. Round 4 feeds the same reader from a saved gathered record.
- EACH STEP ALONE (pairs / lone / invented; full size of 712 / 1965, Brahms of 324 / 660): (A) places beyond the staff from the printed ledger lines (stub runs at the head's column; past the last rung's space: cannot tell, 3,611 places; ink and spacing disagree on 704 rungs, the ink decides): full 554 -> 591 / 1723 -> 1747 / 7, Brahms 321 -> 319 / 622 -> 621 / 2 -- DROPPED on the control (the pipeline's own `ledger_grid.find_note_line` was not reused). (B i) take one head away: full pairs +12 black; Brahms 321 -> 315 with 6 invented -- DROPPED; with A it reaches 601 pairs on the full size. (B ii) the pair's own picture: not run. (C) other marks' claimed ink: untestable from the saved mini-records (glyph boxes only; `claimed_area` rows are areas or arc stroke ordinals) -- inside the pipeline the claims exist as pixels. (D) a stem leaves its heads on ONE side (a run past them both ways is a barline): full 554 -> 564 / 1723 -> 1755, Brahms unchanged -- KEPT; of the 17 pairs lost inside the staff 10 had a barline taken for the stem, the rule mends 3. (F) scoring by the beat: about 4 of round 2's failures were the scoring's.
- THE REFEREE: full size 66 right, 55 kept the wrong one -- all 55 his note in a SPACE beyond the staff with the ledger-line place beside it preferred; rung places (A) mend 41.
- FINAL (round 2's reader + the one-side stem rule): Brahms black chords 312 of 313, one note 613 of 650, hollow 10 of 12 and 7 of 8, invented 2 (not checked). Full size (provisional): hollow chords 182 of 226, one note 301 of 331; black chords 382 of 488, one note 1454 of 1630; copies 6 of 10; invented 6.
- THE MANAGER'S LOOK at the invented (`r3/sheet_full_final_invented_1.png`): 20-23 and 987 are real printed heads (another column or voice: scoring); three are real false yeses on other marks' ink -- a flag (826), the start of an arc (2059), a natural sign (2812). Three in about 2,700 groups, the same three kinds as round 2.
- MISSES LEFT, BY WHAT THE INK SHARES: places beyond the staff carried from spacing (220 full-size groups, 3 Brahms); black heads in a beamed run inside the staff (14 of 24 sampled; by the manager's look mostly the wrong stem or a barline taken, so the place asked is off the head); lone heads under the bottom line after the `local_lines` slip (Brahms, 15+); fused black pairs on one stem (take-away reaches 12 and invents 6 on Brahms).
- WHERE READ: stem, place, size, oval, count, step, fill, rungs -- ink (the probe's own finders); which stem, the stretch, the learning heads -- box; expected steps -- the written file (clef per staff) and his truth.
- NOT RUN / NOT VERIFIED: the pair's own picture; the pocket control and a third publisher; the full-size failures of step A not looked at; the beamed-run group not traced by the probe; two Brahms inventions unchecked.
- VERDICT: Brahms at the control; the full size not a lane yet (150 of 714 chords change, provisional). ROUND 4: the same reader fed by the pipeline's own stems, ledger-line reader, claims and staff frame from saved gathered records (`probe-AY/records/`).
- A FACT ABOUT LANDED CODE, to the ledger: `page_own_hollow_heads.local_lines` can slip a whole staff by about 0.4 space where ink lies under the staff. Not mended here; no size on the written file yet.
- Scratch: `probe-AY/r3/` (ay3.py, run3.py, score3.py, sheet3.py, rows_*_final.json, rows_*_4cfg.json, groups*.txt, sheets of at most 24 crops).

## Probe AY round 4 (2026-12-21 night; the same Opus agent, twenty-one minutes, read-only; the same reader fed from saved GATHERED records -- Brahms pp 0, 1, 4 and full-size Litolff pp 0-3 gathered tonight on `lane-2.608-r5` 1a9789611, copies in `probe-AY/records/`; Brahms pp 1, 4 the control; the full size here is pp 1-3 ONLY, truth carried and PROVISIONAL; scored by the staff's beat; the probe's numbers, not re-counted; the manager looked at the two right -> wrong sheets): inside the staff the pipeline's own staff frame and claimed ink mend the probe's stand-ins; the ONE situation left is a head on or hanging from a ledger line beyond the staff, where the pipeline's own ledger readers fail the same control
- CAUSE (the probe's): round 3's failures were its stand-ins. With the pipeline's staff frame and claimed ink the reader holds inside the staff. Beyond the staff no pipeline helper gives the places: the far-head ledger walk (`ledger_grid.measure_ledger_rungs`) takes a mate head's ink for the first rung or drops a short Breitkopf ledger line, and the gathered record files rungs (`far_head_owner_ledger`) only for heads the far-head reader read -- heads one or two lines out keep only a per-step true/false (`ledger_rung_ink`).
- PROCESS LESSON: a gathered record keeps a claim as page-stroke numbers, not pixels; `page_strokes.map_page` on the page gives the pixels back exactly (0 mismatches against the record's strokes on 6 pages). Any later probe can read claimed ink that way.
- WHAT A GATHERED RECORD HOLDS (Brahms pp 0, 1, 4: 89 quantities): stems -- `page_stroke` rows of kind `vertical` with their own ink extent and `touches` (which strokes their ink meets), `glyph_strokes` the strokes under each head box, so "which heads a stem touches" is ink contact; ledger lines -- partly, as above; claimed ink -- head, rest, accidental, clef, key, meter, tremolo, bracket as strokes, arcs and hairpins as traces (a trace marks ink and never takes it), barlines and words as areas only; staff frame -- five ys a staff plus a wander, the lines at each x from `PageStaff.lines_at`; barlines -- carved `page_stroke` rows of kind `barline`, never a vertical stroke, so a barline cannot be taken for a stem.
- EACH STEP ALONE (the base reproduces round 3's final on Brahms exactly: black chords 312 of 313, one note 613 of 650, 2 invented; full-size base pp 1-3: black chords 167 of 224, black one note 639 of 728, hollow chords 80 of 89, hollow one note 115 of 123): (S1) stems from the record -- full size chords 181, one note 671; Brahms chords 311 and 5 invented: FAILS the control on two pairs (the probe's own one-side rule calls a record stem a barline where its stroke runs past a pair at the first ledger line; of two verticals touching a head the longer was taken) -- dropped as built. (S2) places beyond the staff from the pipeline's ledger walk -- full size chords 184; Brahms 307 / 308 / 311 three ways: FAILS, dropped. (S3) the pipeline's staff frame -- Brahms one note 613 -> 629, wrong step 33 -> 16: it mends all 17 lone heads the old local re-measure (`local_lines`) had slipped 20-30 px on (round 3 said 11 px) and breaks 1; on the full size it breaks 16 heads, all beyond the staff, where its spacing is carried outward. (S4) claimed ink -- the flag false yes (826) refused, 0 right lost once an arc's trace is not counted as owning ink; kept. Fused pairs: not run.
- FINAL FEED (frame + claims): Brahms one note 630 of 650, black chords 312 of 313, hollow 10 of 12 and 7 of 8, 2 invented -- passes the control. Full size pp 1-3: black one note 650 of 728, hollow one note 117 of 123, black chords 158 of 224, hollow chords 79 of 89. Every step together reaches black chords 197 of 224 and one note 696 of 728 on the full size, with Brahms down to 307.
- MISSES LEFT under the final feed: full size -- pairs beyond the staff 57, lone notes inside the staff 51, lone beyond 37, pairs inside 15; Brahms -- 19 lone inside the staff, 5 others. The inside-the-staff ones are not yet grouped.
- THE MANAGER'S LOOK (`r4/sheet_full_S34_rightwrong_1.png`, `sheet_brahms_S2w_rightwrong_1.png`): the 16 full-size right -> wrong are all clean BLACK heads above the staff with a ledger line through the middle and one or two more below, the stubs plain on both sides -- a head a person reads by counting the ledger lines. A black head is all ink inside its oval, so the oval cannot say "on a line" or "in a space": beyond the staff only the ledger lines can. The Brahms losses under the ledger walk are black heads at the first ledger line whose line is barely wider than the head, a mate, beam or stem touching it.
- WHERE READ: stem x, thickness, direction and which heads it touches -- the record's strokes (ink); lines at x -- the pipeline's frame; rungs -- the pipeline's walk or the record; claims -- the record's strokes as pixels; head x -- from the stem's ink; a written head matched to a record head -- box centres within half a space; the pictures and cuts -- learned from box-centred heads.
- NOT VERIFIED: the referee recount; the pocket control; how many failures are the scoring's; false yeses 2059 and 2812 (their pages had not arrived); a new invented case (1054); pp 5, 7, 8, 9.
- VERDICT: not a lane yet as one reader. Round 5: record stems with their two faults mended; the places beyond the staff by TWO witnesses (the printed ledger stubs, and the staff's own spacing carried outward) instead of either alone; and the gate's three lines counted separately INSIDE the staff, where it may already be a lane.
- Scratch: `probe-AY/r4/` (pm.py, recfacts.py, ay4.py, run4.py, score4.py, sheet4.py, rows_*, changes.json, crops/).

## Probe AY round 5 (2026-12-21 night; the same Opus agent, nineteen minutes, read-only; fed from the gathered records; Brahms pp 1, 4 the control; the full size now pp 1, 2, 3, 5, 7, truth carried and PROVISIONAL; the probe's numbers, not re-counted; the manager looked at both "inside the staff, changed or invented" sheets): record stems mended, places beyond the staff by two witnesses, the gate counted inside / at the edge / beyond -- HOLLOW heads inside the staff are close to the gate; beyond the staff the larger printing is not
- CAUSE (the probe's): Breitkopf draws its ledger lines on the staff's own spacing (stubs found against the carried grid: median 0.045 space off); the full-size Litolff does not (median 0.15-0.19, 69-99 stubs more than a third of a space off). So on the larger printing the staff's spacing carried outward may only narrow, never decide: heads beyond the staff placed by spacing alone are right 27 of 27 on Brahms and 63-73% (black) on the full size; with a stub found, 99-100% on Brahms and 74-92% on the full size.
- PROCESS LESSONS (the probe's): a ledger stub is the record's own short `horizontal` page stroke (at most 3 spaces, never another mark's) -- "a level run of ink beside a head" took slurs, words, dynamics, beams and other staves' lines (252 overrules on Brahms before, 3-5 after). A record stem is chosen by the stem-side convention (stem up: right of the head; down: left), never "the nearer of two" (5 Brahms lone notes lost otherwise).
- EACH STEP (base = round 4's final feed, reproduced exactly on Brahms: one note 630 of 650, black chords 312 of 313, 2 invented; full-size base: black one note 1038 of 1182, black chords 258 of 351, hollow one note 238 of 257, hollow chords 125 of 157): (1) record stems mended -- Brahms one note 643, chords 312, invented 5; full size black one note 1099, chords 275. (2) two witnesses beyond the staff -- Brahms one note 630, black chords 311; full size black one note 1069, chords 287, hollow chords 143. FINAL (stems + two witnesses + frame + claims): Brahms one note 643 of 650, black chords 312 of 313, invented 5 (fails the control on invented); full size black one note 1133 of 1182, hollow one note 244 of 257, black chords 302 of 351, hollow chords 138 of 157, invented 1.
- THE GATE BY PLACE, full size (wrong = today's file wrong or missing a note of his): INSIDE the staff -- hollow lone reads 8 of 9 wrong, changes 0 of 193 right; hollow chords reads 20 of 24 wrong, changes 1 of 73 right; copies (two boxes on one head) 7 of 7 to his count; black lone reads 1 of 2, changes 9 of 826, 2 invented; black chords reads 3 of 3, changes 2 of 129. AT THE EDGE (the space just past the top or bottom line) -- changes 15 of 194 right, reads 3 of 5. BEYOND -- reads 23 of 53 wrong, changes 106 of 533 right.
- THE GATE BY PLACE, Brahms: inside -- black lone changes 6 of 491 right and invents 4, reads 0 of 3 wrong; black chords 0 of 101 changed; hollow chords 1 of 7 changed; hollow lone 0 of 7 changed, 0 of 1 read. Edge -- 2 of 107 changed. Beyond -- 2 of 268 changed, 1 of 1 read, 1 invented.
- THE MANAGER'S LOOK (`r5/sheet_full_inside_changed_invented_1.png`, `sheet_brahms_inside_changed_invented_1.png`): of the full-size "right changed inside the staff", SEVEN (870-876, one bass-clef staff) are not the reader's: the box "where he has a note" stands on blank staff paper two spaces under plainly printed heads and a bass clef is printed just before them -- the expected steps were taken under the earlier clef (a clef change in the staff; four steps is tenor against bass), a scoring fault, not "the frame two spaces off". 21 and 23 are real printed heads. Real ones left: a fused black pair losing its lower head (446, 490) and one hollow third losing its lower head (1324). On Brahms the false heads 216, 279 and 378 all sit on SLUR ink crossing a staff line (an arc's trace marks ink in the record and never takes it, so the claims did not refuse them); 751 looks like the real second head of a second; 464 and 465 are black heads on the top line read a step off; 189 is a hollow pair of two voices.
- OUR READING: black heads inside the staff have almost nothing to gain (5 wrong groups on both publishers) and carry the false heads; HOLLOW heads inside the staff and copies are where the reader earns its place -- the full size reads 35 of 40 wrong groups, changes 1 of 266 right, invents 0; Brahms changes 1 of 14 right, invents 0, has 1 wrong group it does not read. That is lane 2.610's ground (a boxed half note on the staff; one head boxed twice), which is in its round 2.
- WHERE READ: stem x, thickness, direction, which head it touches -- the record's strokes and the stem-side convention; staff lines at x -- the pipeline's frame; ledger stubs -- ink, accepted through the record's stroke kind; stub length -- the page's own ledger ink (`r5/ledsize.json`); a black head on a line or in a space -- its ink's middle against the stub; claims -- the record's strokes; head matched to record head -- box centres.
- NOT VERIFIED: pp 8, 9 (their record had not arrived; false yeses 2059, 2812 untested); the referee recount; fused black pairs; the pocket control; the two sheets of inside misses not opened by the probe; how much of the hollow gain lane 2.610's switch already makes.
- VERDICT: not a lane as one reader of every head. Round 6: hollow heads inside the staff and copies brought to the gate (clef changes in the scoring; 1324 and 189 looked at; a yes refused where the oval's ink is an arc's and nothing head-sized is left; pp 8, 9; what is new beyond lane 2.610's ON file); beyond the staff, what the heads share whose stub was found and that are still placed wrong.
- Scratch: `probe-AY/r5/` (gate5.py, rows_{brahms,full}_fin.json, list_*, ledsize.json, sheets).

## Probe AY rounds 3-5, a correction by the manager (2026-12-21 night): the ledger-line "cause" is NOT a finding -- it is a recorded ruling and a built reader
- Sean, on reading round 5: *"The issue it has with ledger lines. I thought we fixed that a long time ago. We already took into account that the ledger lines are not the same spacing as the staff and since they were often hand drawn in we had to count the ledger lines themselves."* He is right: DECISIONS 2026-10-27 ("Far-head position uses the ledger lines only"; Litolff ledgers sit about 0.27 space further out; a spacing measured off the same raster is not a second witness), DECISIONS 2026-11-02 (*"the ledger lines are hand drawn at varying measurements so if we cant read the ledger lines then the geometry fails"*), page-facts "the ledger lines name the owner"; built as `tools/omr/annotate/far_head_reader.py` (ROADMAP 2.56, 2.216, 2.248, 2.311-2.315), called by the STAGED gather and filed in the record as `far_head_ledger_position` / `far_head_owner_ledger`.
- WHAT WENT WRONG, the manager's: the probe placed heads beyond the staff with places of its own (the staff's spacing carried outward in rounds 1-3, a homemade stub finder in rounds 3 and 5, `ledger_grid.measure_ledger_rungs` called its own way in round 4), and the manager's round-5 brief told it not to use the pipeline's ledger walk. Round 5's "Litolff's ledger lines are not on the staff's spacing" is the 10-27 fact measured again. The probe's losses beyond the staff are the probe's, and nothing in rounds 3-5 shows a fault in the pipeline's far-head reading: Probe AT's count of the pipeline's own far heads this week is black 661 right / 15 a step off on the full size, Breitkopf 293 / 1, hollow 212 / 35.
- PROCESS LESSON: before a probe's "cause" is reported as new, grep page-facts and DECISIONS for it -- the same rule as before a question reaches Sean; and a probe borrows the pipeline's reader as the pipeline calls it, or it measures its own stand-in.
- ROUND 6 CHANGED: beyond the staff the head's place is the far-head reader's, taken from the record; the head reader's question there is only "is a head here, how many, hollow or black". Its Part 2 is now a like-with-like baseline of the pipeline's own far-head reading against his notes, and what the step-off ones share.

## Probe AY round 6 (2026-12-21 night; the same Opus agent, ten minutes, read-only; Brahms pp 1, 4 the control; full size pp 1, 2, 3, 5, 7, truth carried and PROVISIONAL; the probe's numbers, not re-counted; the manager looked at the changed sheets and the far-head sheet): the reader speaks for HOLLOW heads only, takes every place beyond the staff from the pipeline's own far-head reading -- inside the staff it reads 32 of 37 wrong groups on the larger printing, changes 1 of 267 right, invents 0; three right groups changed in all, each a named situation
- CAUSES (the probe's): (1) rounds 3-5 rebuilt a far-head reader the pipeline has (see the correction above). Like with like, the pipeline's filed far-head reading against his notes: full size black 469 right of 487 (11 a step off, 2 further, 5 not read), hollow 136 of 164 (25 a step off, 3 not read); Brahms black 288 of 290, hollow 5 of 5. The written file equals the filed step wherever one is filed. (2) the probe's scoring ignored his clef changes inside a staff: 8 beats on full-size p3, round 5's 870-876; no other case.
- PROCESS LESSON (the probe's): before a probe builds anything that answers a position, grep DECISIONS and `flow_map` for a reader that already files it; read the truth file's marks (clef) before scoring steps.
- THE GATE, hollow heads only (only a hollow yes answers; two voices at a beat scored together): full size INSIDE the staff -- lone reads 8 of 9 wrong, changes 0 of 194 right; chords reads 20 of 24, changes 1 of 73 (1324); copies 4 of 4 units; invented 0. Full size AT THE EDGE -- reads 3 of 5, changes 0 of 40 (round 5's six edge changes were the probe's own places one step out; gone with the pipeline's step). Brahms -- inside lone 0 of 7 changed, 0 of 1 read; chords 2 of 7 changed (95, 189); edge 0 of 2; invented 0.
- HELD OUT BY THE SCOPE: black heads that drew a hollow yes -- Brahms 7, full size 2; inventions if the reader spoke for black heads. Stems carrying both a hollow and a black yes: Brahms 19, full size 5.
- A YES ON AN ARC'S INK: refused where, with the staff line and the arc's traced ink taken out of the oval, less than a quarter of the page's own lone hollow heads' median remainder is left (cuts 139-274 px by page). Refuses Brahms 216 and 378 (0 px left); keeps all 7 heads round 4 had wrongly refused (thinnest 268 px against a cut of 234); CANNOT separate Brahms 279 (229 px against 175). A first cut at the lone heads' 5th percentile refused 5 of the 7 real heads and was dropped.
- AGAINST LANE 2.610's ON FILE (full size pp 2, 5; 24 wrong hollow units inside or at the edge): the reader reads 20; 2.610 already has 8 of those right; 12 are NEW -- a chord's head a step off 8, a chord's missing head 2, a lone head 2. 2.610 reads 1 the reader misses (a second). 2.610's ON file turns none of these right units wrong.
- MISSES AND CHANGED, grouped: seconds whose two heads stand side by side and no stem is found past them (5 misses); a hollow THIRD stacked on one stem, one head kept (1324 changed, 101 missed; the same family as the fused black pairs); two voices each on its own stem, the reader walking one stem (Brahms 189 and 95 changed); a lone head a step off (656, Brahms 91).
- THE MANAGER'S LOOK: 1324 is a plain hollow third on one up-stem, the two heads touching; Brahms 189 is two dotted half notes, one stem up and one down; 95 is an eighth above a half note, two voices -- its "change" is partly the scoring's (a black and a hollow head in one unit). The far-head sheet: 16 a hollow chord above the staff with the lower head ON a ledger line; 840 a hollow head in the space above a ledger; 1720 a hollow pair beside its accidentals; 762 a hollow pair at the first ledger line.
- FOR ROADMAP 2.609 -- the 25 hollow far heads the pipeline has a step off, by what the ink shares: ON a ledger line, filed in the space beyond (the line found at the head's staff-side edge) 11; in a space, filed on a ledger line 6; the far-head reader abstained 5 (`count_does_not_fit` 2, `no_rungs` 2, `no_line_at_the_note_box` 1); never asked, a head on the first ledger line whose box put it in the edge space 3. Black, 11: 4 / 3 / 3 / 1 the same way. Probe AT's situation is the largest group but runs both ways. Beyond the staff the head reader's COUNT adds nothing (reads 4 of 9 wrong counts, changes 9 right).
- ROUND 4's "the pipeline's ledger walk fails the control" is WITHDRAWN: the probe called `measure_ledger_rungs` on the detector box as it stood, excluded only other heads, had no count-fit check and asked once a group; `far_head_reader` refuses non-notes, re-boxes each head to the page's standard box or splits a chord blob, excludes accidentals, words and articulations, and abstains where the count does not fit.
- WHERE READ: place inside the staff -- ink (the oval against the page's own head pictures, at the staff's lines there); place beyond -- the record's `far_head_ledger_position`; stem -- the record's vertical stroke touching the head's strokes; stem side -- the convention; claims -- the record; hollow or black -- ink (which picture wins).
- NOT VERIFIED: pp 8, 9 (record not arrived); the pocket control (no written file with head ids); whether 2.610 had a candidate for the 12 new units; whether the ON file still carries extra heads it scores right; the arc cut on a third publisher.
- VERDICT: close to the gate and not at it: three right groups changed. Round 7 mends the three named situations (two voices on two stems; a stacked hollow third; side-by-side seconds), writes the rule in a musician's words with its never, and sizes it on pp 8, 9.
- Scratch: `probe-AY/r6/` (ay6.py, run6.py, gate6b.py, cmp2610.py, far6.py, far6_cases.json, rows_*.json, sheets, crops/).

## Probe AZ (2026-12-21 night; Opus, fifteen minutes, read-only, no pipeline change; Sean, told that Probe AY had found a staff-line measure that slips, asked *"Is the lane fixing those?"* and of a check: *"Start it"*; every staff-line re-measure replayed at its callers' own x from the saved gathered records -- Brahms pp 1, 4; full-size Litolff pp 1, 2, 3, 5, 7, pp 8, 9 not gathered -- each answer against the ink's own lines (thin line-thick runs 1.5 spaces either side, five lines on one spacing; checked by eye on 20 crops, wrong on 1, a beam along the lines); scored on tonight's `l2608r5` unset files, full-size truth CARRIED and PROVISIONAL; the probe's numbers, not re-counted; the manager looked at the slips sheet): a staff measured one space off -- NOT A LANE; it costs the written notes and clefs nothing, and Probe AY's slip was the probe's own input
- CAUSE (the probe's): each `local_lines` (`head_place_ink`, `page_own_hollow_heads`, `clef_pagewide`) moves the five starting lines together a short way; it slips a whole staff one space only when the starting lines are about 0.75 space off. That happens where a caller starts from the staff's single page-wide heights (`barline_ink.system_pieces`; the clef reader past the header) at the last barline of a system on a bowed staff, or where a staff was found starting late. Probe AY rounds 3-4 fed the hollow-head function an older record's page-wide heights at heads near a staff's right end -- its 17 Brahms heads (6 checked); with the bar's own lines, as the pipeline calls it, the same heads are within 0.09 space of the ink. ROUNDS 3 AND 4's "`local_lines` slip in landed 2.603 code" IS WITHDRAWN as a fault of the head readers.
- PROCESS LESSON: a helper that fails in a probe has failed on the probe's inputs until it is replayed with its caller's own inputs; measure a helper at the calls its callers make.
- THE CALLERS (STAGED, all ON): `head_place_ink.local_lines` (gather's `H`, every notehead's place, 2.593) and `page_own_hollow_heads.local_lines` (never-boxed hollow heads, 2.603) start from the BAR's own lines; `clef_pagewide.local_lines` is called by `barline_ink.system_pieces` at every barline and by the clef readers past the header from the STAFF-WIDE heights; `head_place_second.page_lines_at` is its own finder; the accidental and key readers call none.
- LINE 1, one situation both ways: a re-measure started from the staff's one page-wide height, at a barline where the staff has bent away from it. Barline calls slipped one space: Brahms 2 of 534, full size 8 of 1,783 (p5 staves 15-21 and p3 staff 19; Brahms p1 staves 24 and 26). Head readers 0 of 3,295 columns and 0 of 5,688 head centres more than half a space off; the second look 0 of 396; the clef reader 0 of 269. A sweep every 2 spaces: from page-wide lines Brahms 1 of 4,718 (brace edge), full size 4 of 7,372; from the bar's own lines 0.
- COST: pitch slipped-and-wrong 0 on both publishers (head place, slipped-wrong / slipped-right / not-slipped-wrong / not-slipped-right: Brahms 0 / 0 / 12 / 1,029; full size 0 / 0 / 98 / 1,895); clefs: 1 wrong and 1 unread on the full size, the lines right at both. NOT scored: what a slipped barline does to the written barline, its repeat dots and its claimed ink.
- LINE 2 (OURS, not put to him): the staff's lines at a note are the staff's own five lines there, a fixed space apart; a slur, beam, ledger line or letter against the staff is never one of them; never a line moved alone; never the staff more than about half a space from where the page's staff frame puts it (0.6 space beside it: right answers stand up to 0.56 from the frame, slips 0.67 or more).
- LINE 3 (dry run, outside the pipeline): keep the answer unless it stands more than the bound from the frame, else re-measure from the frame -- mends 10 of 10 calls and 4 of 5 sweep places, changes 0 right, invents 0 (0.5 the same; 0.4 moves 2 right places by more than a pixel, still right). No written note can change.
- THE MANAGER'S LOOK (`probe-AZ/crops/slips_sheet.png`, 15 tiles): each is a barline at the end of a system or beside a header, and the box where the re-measure put the staff stands one space below (or above) the five printed lines. None is a slur, a dynamic or another staff's ink.
- WHERE READ: the answer from ink (a single shift); the starting lines from the bar's own lines (heads) or the staff-wide value (barlines, clefs past the header); the x from a box centre or the barline.
- NOT VERIFIED: full-size pp 8, 9; barlines and barline claims; the never-boxed reader's candidate x's and the clef scan's columns only through the sweep; claimed ink not set aside; no pocket or third-publisher control.
- VERDICT: not a lane by size. On the ledger: `barline_ink` and the clef reader past the header start from the staff-wide heights; starting them from the bar's own lines or the frame is a small change with no measured gain on the written file.
- Scratch: `probe-AZ/` (ref.py, calls.py, link.py, mend.py, out/, crops/control_sheet.png, crops/slips_sheet.png).

## Probe AY round 7 (2026-12-21 night; the same Opus agent, ten minutes, read-only; hollow heads only, inside the staff and at its edge, places beyond the staff from the record; Brahms pp 1, 4 the control; full size pp 1, 2, 3, 5, 7, truth carried and PROVISIONAL; the probe's numbers, not re-counted; the manager looked at the gains sheet and the Brahms sheet): on the pages it was worked out on, the reader is AT the gate -- reads 41 of 42 wrong hollow groups, changes 0 of 312 right, invents 0; NOT yet read on a page it has never seen
- CAUSE (the probe's): the reader measured hollow heads with numbers taken from black heads. A hollow head is about 3 px a side wider (full size half-width 23-24 px against 20-20.5), so the upper head of a stacked hollow third was asked about 9 px from its ink and fell 0.02 under the cut (1324: 0.504 against 0.524; 101: 0.562 against 0.582). A second's stem was in the record all along (1.5 to 3 spaces past the heads); it was refused by a BOX-CENTRE side rule, and its far-side head was asked over the stem instead of beside it. Brahms 189 is not a voices fault: Brahms p1 has 7 lone hollow heads, all on lines, so the page learned no hollow picture for a space and cannot ask that place. Brahms 95 and 91 are the scoring's (his own note values make those heads black).
- PROCESS LESSON (the probe's): read each size from the kind of mark it is asked about; and a test named by its result ("no stem reaches") hid which test failed -- trace one case to the line before naming a cause.
- RULINGS ALREADY ON FILE, quoted by the probe: page-facts, a second puts heads on both sides of the stem, the higher note right of it, stem up or down (Sean 10-26, 11-13); two voices in one column, the upper head takes the up stem (11-14); one head with stems up and down is two voices and one written value (11-29); hollow thirds "I can tell very simply that they're all 2 notes" (12-17). No new convention is used.
- EACH MEND ALONE (scoring mended first: his values hold black heads out): (1) every stem touching the unit's heads -- 35 units walk two stems, 1 more right unit answered, loses 0, kept. (2) hollow heads asked at their own width -- chords read 21 of 24, 1324 right again, changed 0, kept. (3) the second -- a stem on the "wrong" side is allowed where it leaves the heads on one side only, the far-side head is asked beside the stem, two yeses a step apart on opposite sides are two heads -- chords 23 of 24, edge chords 4 of 4, invented 0, kept (a first version let a crossing vertical through 3 right lone heads; the seconds' stems pass the heads the other way by at most 0.95 space, the refused verticals by at least 1.96). (4) a page that has no picture for a place says "cannot tell" for a unit with a written head there -- Brahms 189 and 2 other right units become cannot tell. Dropped: taking the mate's oval out of the mask; the stem's lean.
- YES-PAIRS ONE STEP APART, both ways: on opposite sides of one stem 8 (7 full size, 1 Brahms), all his two notes, all with the higher note right of the stem; on the same side 23, all his one note.
- THE GATE, final: full size inside the staff -- lone 8 of 9 wrong read (656 missed), 0 of 198 right changed; chords 24 of 24, 0 of 73; copies 4 of 4 units; edge 5 of 5 read, 0 of 40 changed; invented 0. Brahms -- 0 wrong groups to read, 0 of 16 right changed, invented 0, cannot tell 3. Held out as black by his values: full size 6, Brahms 4.
- THE 12 UNITS NEW BEYOND LANE 2.610 (pp 2, 5), by what the gathered record holds there: more head boxes than heads -- a head boxed twice as two half-boxes -- 9; one box per head, its centre a step off 1; the right boxes but one head not written later 1; two half-boxes for one head 1. Every one of his heads has a box: the reader would CORRECT heads already filed and never add a candidate -- an ADJUDICATE verdict over a unit's own boxes. NOTE (the manager's): "a head boxed as two halves" is exactly what lane 2.610's round 2 is joining, so the 12 are new against its ROUND-1 file only.
- THE RULE (the probe's wording, ours, not put to Sean): along every stem that touches the note, at each line and space the stem passes, a hollow head is there where the ink at that place, beside the stem, looks like this page's own hollow heads. Two heads a step apart on opposite sides of the stem are a second; a step apart on the same side they are one head seen twice; a head reached from two stems is one head. Beyond the staff this reader says only how many heads; their place is the ledger reader's. NEVER a head on ink that is mostly another mark's; never a head where, with the staff line and a slur's ink taken away, nothing head-sized is left; never a black head from this reader; never an answer for a place the page has no picture to ask -- it says "cannot tell". Numbers beside it: the likeness cut per page (page heads' 10th percentile against the 95th one place off: full size lines 0.78-0.885 against 0.25-0.28, spaces 0.83-0.865 against 0.33-0.36; Brahms p1 lines 0.554 against 0.332 from 7 heads); head half-width by kind; the search around a place 0.15 space across, 0.2 up and down; a stem at most 0.4 space thick reaching 1.5 spaces past the heads; ink more than half another mark's refused; the remainder a quarter of the page's lone hollow median.
- THE MANAGER'S LOOK (`r7/sheet_full_gains_1.png`): five of the eight gains shown are plain hollow SECONDS, the two heads either side of the stem with the higher on the right; one a hollow chord with a second in it; one the hollow third 1324; one a hollow head on its own stem under a black head. Brahms sheet: 189 and 95 as round 6.
- WHERE READ: place inside the staff -- ink; head x -- the record's stem stroke plus the kind's width from the page's picture; which stem -- the record's `touches`, with box centres still used to choose between two stems; place beyond the staff -- the record; hollow or black -- ink; claims -- the record.
- NOT VERIFIED, and the weight of it: seven rounds of mends were made ON these five pages, so "0 of 312 changed" is a fit, not yet a test -- pp 8, 9 (record not arrived) are the pages it has never seen; no pocket control; no third publisher; seconds and thirds measured on the full size only; Brahms p1 cannot ask a hollow head in a space, and whether 2.603's own pictures share that gap is unchecked; full-size truth provisional.
- VERDICT: the three lines can be written for hollow heads on the staff, on these pages. Before it is proposed as a build: the unchanged reader on pp 8, 9; and what is still new once lane 2.610's round 2 is in.
- Scratch: `probe-AY/r7/` (ay7.py, run7.py, gate7.py, pairs7.py, hisq.py, build12.py, rows_*_all2.json, sheets).

## Probe BA (2026-12-21 night; the Probe AY agent, four minutes, read-only; Sean, hearing that round 7 found hollow heads wider than black ones: *"I wondered how global that knowledge was"*, and of our guess that the far-head reader's one head size is why it misplaces hollow far heads: *"Run a quick check on the hollow head size guess"*; full-size Litolff pp 1-9 for the sizes, pp 1, 2, 3, 5, 7 for the far heads, truth carried and PROVISIONAL; Brahms pp 1, 4; the probe's numbers, not re-counted; the manager looked at the sheet of 24 step-offs): the size gap is REAL and the reader does measure hollow heads at the black head's size -- but it is NOT why the 25 go wrong
- STEP 1, sizes from ink (clean lone heads inside the staff, the stem and the line beyond the head taken out; height only on heads sitting on a line): full size, every page -- hollow about 15% taller (45-49 px against 40-42) and about 8% wider (48-52 against 44-47); the hollow median height is above the black 90th percentile on every page. Brahms -- hollow about 6% wider (45-46 against 42-43) and no taller, from 3 to 6 hollow heads a page. Not one ratio across the two publishers. Whole notes too few.
- STEP 2, what the far-head reader uses (the probe's reading of the code and the record): one shape per page, learned from BLACK on-line heads only (`FarHeadPage.__init__` skips a head that is not filled or not on a line), given to hollow heads too (`adopt`; `standard_head_box`: "a hollow head takes the same outer size"); the too-tall bound in `head_extent.ink_extent` is a fixed 1.35 spaces, and on clean heads inside the staff it refuses 21-43% of the full size's hollow heads against 1-12% of black ones (Brahms 0-25% against 10-14%). On far heads the standard box's fit gate passes for 368 of 469 right black heads (78%) and about 20% of hollow ones.
- THE TWO-BY-TWO, hollow far heads right against a step off: standard box used 27 of 133 against 3 of 17; the line read on the box and not the ink 63 of 133 against 10 of 17; too tall (the probe's replay) 64 of 136 against 13 of 25; detector box more than 4 px shorter than the page's hollow ink 107 of 136 against 18 of 25. Wrong and right look the same on every size test: the guess is dead as the cause of the step-offs. Step 3, the dry run, was not run.
- PROCESS LESSON (the probe's): a measure that separates two groups (black from hollow) is not a cause of the errors inside one group until wrong and right inside it are counted apart.
- ALREADY IN PROBE AT: the ink finder cuts or refuses the hollow head and the box answers (13 of the 25 too tall, confirmed). NEW, as groundwork: the measured size gap; the black-only page shape; the fixed too-tall bound lying inside the larger printing's own clean hollow heads; about half of ALL hollow far heads, right or wrong, are answered from the box and not the ink.
- THE MANAGER'S LOOK (`probe-BA/sheet_hollow_far_stepoffs.png`): hollow heads on and beside ledger lines above the staff, many in chords; the detector box often covers only part of the head; one tile (131) is a BLACK head the record classes hollow. Nothing on the sheet sets the 24 apart by size.
- WHERE READ: sizes -- ink; the reader's shape -- code reading, not replayed; box source and reason word -- the record; too tall -- the probe's replay on the saved page, not the pipeline's own grey-scale cut.
- NOT VERIFIED: the reader's per-page shape figures; no far-head record for pp 8, 9; no third publisher; Brahms has 5 hollow far heads.
- VERDICT: no lane from this. For ROADMAP 2.609 the cause of the 25 stays where round 6 left it (the line found at the head's edge, both directions; five abstentions; three never asked). The size facts go to the code read as an instance of "a size fitted on one kind of mark and used for another".
- Scratch: `probe-BA/` (size1.py, size1.json, tall.py, far_all.py, far_all.json, sheet.py, list_hollow_far_stepoffs.txt).

## Probe BA, a correction by the manager (2026-12-21 night): the verdict "the guess is dead" is WITHDRAWN -- the fact is open as a question of use
- Sean, told the result: *"I feel like your assessment of wether the size matters vs right and wrongs answers was too quick and not necesarrily looking for the ways it could impact change. I don't want that to be forgotten. It needs more passes and a deeper look. Not from a simple does the fact change what we get right but how could we use this fact to get more right answers."*
- WHAT PROBE BA DID AND DID NOT SHOW (the manager's): it showed that among hollow far heads the wrong and the right look alike on four size tests. It did NOT show what happens when a hollow head is measured at its own size: step 3, the dry run, was skipped by a stop rule the manager wrote. And its own table holds a lever it did not follow: about half of ALL hollow far heads are answered from the detector box because the ink finder calls them too tall or the black-size box does not fit (standard box fitted: hollow about 20%, black 78%); the fixed too-tall bound refuses 21-43% of the larger printing's clean hollow heads INSIDE the staff. From its own counts, hollow far heads whose line was read on the box are a step off 10 of 73, those read on the ink 7 of 77 -- not re-counted, small, and not a result; it is the question pass 2 asks.
- THE QUESTION NOW (ours): for every reader that measures, fits, refuses or places a head by a size -- what does it do with a hollow head today, how many heads take the fallback because of the black size, and what would it get right if the size came from the page's own heads of that kind (per page, per kind, never one ratio: Brahms hollow heads are wider but no taller). Pass 2 out.
- PROCESS LESSON (the manager's): a fact that separates two kinds of mark gets a dry run of USING it before it is closed; "does it explain today's wrong ones" is one test, not the verdict.

## The code read (2026-12-21 night; a Fable agent with eight Sonnet helpers, read-only, code not pages; Sean: *"Can you have a fable agent just read our current pipeline code and see if it can learn anything specific that could be applied to other areas or more globally to potentially improve our pipeline. Compare to our rules and things we have learned and see if we are missing anything."*): filed in full beside this file
- THE REPORT: `code-read-2026-12-21.md` (five lines on what the code applies unevenly; ten ranked suggestions; rules the code does not follow; what we may be missing; what it did not read). ITS WORKING FILES: `code-read-2026-12-21-notes/` (every switch and its default, the 61 stale comment lines, what STAGED imports from the frozen reader).
- CHECKED BY THE MANAGER: ten path:line claims against main, all held (listed at the top of the report). NOT CHECKED: every count marked [agent]; nothing in it was measured on a page.
- WHAT CAME OF IT SO FAR: Sean corrected his 2026-09-29 sentence on notehead size (DECISIONS 2026-12-21: a mark of one kind has a predictable size; hollow and black heads are not one size) -- the standard head box's "same outer size" premise is ours. Suggestion 1 is lane 2.616 (this page's own sizes as one gathered fact) with Probe BA pass 2 as its dry run; suggestion 5's lone eighth is lane 2.615. Suggestions 2-3 (one line thickness; pixel numbers written at pocket size) are partly inside 2.616's first round (the thickness table); 4, 6, 7 and the tidy-ups 8-10 are NOT started and stay here on the ledger.

## Probe BA pass 2 (2026-12-22 night; the Probe AY agent, Opus, about two and a half hours, read-only, dry runs patched at call time; Sean on pass 1's withdrawn verdict: *"It needs more passes and a deeper look. Not from a simple does the fact change what we get right but how could we use this fact to get more right answers."*; the probe's numbers; the manager looked at its sheet of all nine changed far heads -- each a half note on a ledger line under a box that covers only half the head; scripts and outputs in the manager's scratchpad `probe-BA/p2/`): USING the hollow head's own size -- a small clean gain beyond the staff, none inside it, and three things the dry run found that the first test could not
- CAUSE AND PROCESS LESSON (the probe's): a stop rule must not skip the dry run -- this one found a coupled cap (`head_ink`'s 1.6-space trim height, set in 2026-10 because Litolff hollow heads measure 1.52-1.59 spaces: earlier work on this same fact) that no comparison of groups could show. Raise the 1.35-space too-tall bound alone and the ink finder grows into touching ink and is refused again.
- THE PAGE'S OWN HOLLOW SIZE (each page's lone hollow heads against its own black heads; 4-37 heads a page, no page fell to "cannot size"): full-size Litolff pp 1, 2, 3, 5, 7 width 1.07-1.14, height 1.12-1.17 of the black head; Brahms pp 1, 4 width 1.07-1.10, height 0.97-1.00. Too-tall bound tried = the 95th percentile of the page's hollow heights plus its line thickness: 1.74-1.83 spaces full size, 1.45-1.75 Brahms.
- BEYOND THE STAFF (`far_head_reader` replayed as the gather calls it, from the saved record; the replay's place equals the record's on 148 of 158 hollow and 459 of 478 black full-size heads and on all of Brahms; counted on the 140 reproduced hollow heads): the hollow-size standard box +1; the fit gate with a hollow oval 0 (the failed fits are far off the head, overlap 0.05-0.4 -- a bigger oval does not mend a search that lands off the head); the page's too-tall bound alone +4 step-offs and +3 abstentions right but 1 right head abstains (row 639); the bound WITH the trim cap raised +4 and +3, 0 right changed; ALL TOGETHER 5 step-offs and 3 abstentions right, 0 right changed, 0 invented. Black heads 0 of 459 changed; Brahms 5 of 5 unchanged. Against the written file: 6 of the 25 hollow step-offs come right (rows 420, 742, 885, 1440, 1758, 1882), 2 right notes written blue become read (745, 1927); 12 stay; 2 are replay mismatches; 2 the reader treats as black; 3 were never read.
- INSIDE THE STAFF (601 written full-size hollow heads): 506 are placed by the DETECTOR BOX'S CENTRE (line cut 51, hole 31, stacked pair 13, the 2.248 ink move 0); all 25 on Brahms are box centre. The fixed 1.35-space test refuses 229 (38%). With the page's bound 82-84 of the 107 refused lone heads pass as one head, but their ink centre rounds to the same place as the box: 1 step-off right, 0 changed. Raising the bound lets ink grow into a touching head: 39-42 heads that pass today are refused. "A half note on a line, written in the space beside it" is 37 of the 39 in-staff step-offs; 21 were refused by a height test and placed from a box centre a median 0.66 of a step off his note. A hollow-size oval's centre as the place: +2 and 27 right heads put a step off -- not usable.
- ONE HEAD OR TWO: a hollow head refused as too tall is written twice 39 of 229 times (17%) against 4 of 243 (1.6%) for one that passes -- the size is a witness for "one head boxed twice" (lanes 2.610, 2.614).
- INK AGAINST BOX TODAY (the record's filed far place against his note): hollow, line read on the ink 70 right / 7 a step off, on the box 63 / 10; black 405 / 6 against 55 / 2.
- ONE SIZE FOR EVERY KIND, the probe's list with lines: `far_head_reader.py:139-146, 687, 715-724`; `head_extent.py:28`; `head_ink.py:55-56, 85`; `head_hole_position.py:75` (hollow only, a black-size number); `page_own_hollow_heads.py:42-43, 65-66`; `stem_end_heads.py:43-44, 248-249`; `page_heads.py:29-30, 107-108, 118-119, 138`; `head_place_ink.py:40, 43`; `page_accidental_ink.py:841`; `ink_attachment.py:32`; `page_stems.py:46-57`.
- WHERE READ: sizes from the page's own lone heads' ink; places from the record and the replay; his notes from bar truth against today's written file.
- NOT VERIFIED: the full-size truth is carried and provisional; pp 8, 9 and a third publisher not run; Brahms has 5 hollow far heads and 25 inside the staff; the replay used the staff's own lines, not the bar's grid; line thickness inside the staff taken as 0.13 space; no export was re-run (the written step is assumed to follow the filed place). The probe says it used `pkill -f` once on its own scratch script, against the rule; pids only afterwards.
- THE MANAGER'S READING (ours): the fact is USED three ways, none of them "make the oval bigger" -- (a) beyond the staff, the too-tall bound and the trim cap sized together from the page's hollow heads: 8 of 140, clean -- lane 2.616's first reader; (b) inside the staff the loss is the box-centre place itself, which no size bound reaches -- that is lanes 2.610 and 2.614 (read the head's own ink); (c) the size as a witness for one head or two -- handed to 2.614. Still a question of use, not closed.


## Probe BC (2026-12-22 midday; Opus, sixteen minutes, read-only, nothing built; Sean: *"Start both"*, asked what could start from the code read's list; the probe's numbers by its scripts in the scratchpad `probe-BC/`, NOT re-run by the manager; the manager checked one claim against the tree: a sign's height on the staff is `box top + box height x a fixed fraction per kind`, `gather.py:3344` / `_ANCHOR_FRACTION` -- a box value; full-size truth carried and PROVISIONAL; nothing checked on the print) -- A NOTE WRONG BY ITS ACCIDENTAL: NOT A SIZE MATTER, AND NOT YET A LANE
- CAUSE (the probe's): the signs we still lose are mostly FOUND. The detector boxed 4 of the 7 lost on Brahms and 28 of the 34 lost on the full-size Litolff, at the same box size as signs read right; no lost sign was refused by a size test. They are lost LATER: never given to a note, given to the wrong note of a chord, or a natural read as a flat or sharp. So "read sharps and flats at the page's own size" (code read B.6) does not reach them.
- PROCESS LESSON (the probe's): the idea came from a constant in the code, not from a count -- the sizes of lost against right signs on the saved records would have settled it in ten minutes. Second: at crop-sheet zoom signs looked fused to the barline; measured on the ink they mostly are not.
- COUNT BOTH WAYS (last night's `l2614/out4` files and their records; Probe AD's "printed" rule; lost = right step and octave, wrong alteration): Breitkopf p1 2 lost / 111 printed signs read right, p4 5 / 258; full-size Litolff pp 1, 2, 3, 5, 7, 8, 9: 2, 3, 3, 8, 7, 4, 7 lost / 38, 42, 52, 85, 64, 22, 46 right; pocket p4 (control) 7 / 47. TOTALS: Breitkopf 7 of 376 (2%), full-size Litolff 34 of 383 (9%).
- WHAT HANGS ON THEM (wrong by accidental with nothing printed on the note): Breitkopf 12, full-size 55 -- tied in from a lost note across the barline 5 / 26; carried inside the bar 5 / 13; the key gives his pitch and we wrote a sign that is not printed 2 / 16 (nine of those are one passage, full-size p3 Bassoon 111-112). THE MANAGER'S CORRECTION of what Sean was told this morning: "F-flat written F five times on Brahms p4" is ONE lost flat (Contrabass 59) with four tied-in notes and three later notes of the same bars hanging on it; the Horn's A-flat in 74-75 is the same.
- THE 41 LOST SIGNS BY STAGE (Breitkopf / full-size): boxed and never given to any note 3 / 15 -- seven reasons, none over 4 (two stacked signs in one over-tall box with no binding verdict 1 / 4; either of two heads 0 / 3; no head at the sign's height 1 / 2; ink held by another claim 0 / 3; given to another staff 1 / 1; taken for a key sign 0 / 1; two boxes on one ink 0 / 1). Given and written, wrong kind 1 / 8 (seven of the nine are naturals read as a flat or sharp: the ink kind reader overrode the detector; against 58 detector mistakes the same reader corrects). Never boxed and never read from the ink 2 / 6 (signs hard against their head; p3 Viola 84 shows no sign at all -- a possible truth slip; the ink reader's refusals are not saved in the record). Given to another note of the chord 1 / 3, plus 2 given right and not applied when written.
- WHAT THEY SHARE: (a) CHORDS, on the full-size Litolff only: 25 of 34 lost are one note of a chord against 123 of 349 right (17% lost in chords, 4% on single notes); Breitkopf 2% either way. It does not travel across publishers. (b) THE SIGN'S HEIGHT IS A BOX VALUE: measured against its own head, the box-derived height is off by more than half a step for 14 of 26 lost boxed signs on full size against 47 of 340 right; Brahms 2 of 4 against 19 of 354 (the probe says its pairing of sign to head flatters this).
- PROOF OF REACH, largest group (a sign before one note of a chord): (1) 25 lost / 147 right on full size, 4 / 212 on Breitkopf, counted from his truth and not by the reader's own rule -- FAILS the both-publishers line. (2) The rule as the probe would say it (OURS, not his): "a sharp or natural stands at the height of its two bars, a flat at the height of its bowl, and it belongs to the note at that height; never take its height from the box"; the question for a sheet of six lost and six right: "in these chords, which note does each sign belong to, and what on the page tells you?" -- NOT ASKED, no sheet made. (3) DRY RUN FAILS AS BUILT: a crude ink-height stand-in (space from head-box height, lines removed by run length) gives 2 + 2 lost signs right, 5 the wrong kind, and strips the sign from 62 Breitkopf and 70 full-size notes read right today. It neither proves nor kills the idea.
- DEAD, DO NOT REOPEN: sign SIZE as the cause of the losses (lost and right boxes measure the same; Probe AD found the same on the pocket page); touching the barline (17% of lost against 9% of right); "boxed, never given" as one cause (seven reasons).
- NOT CLOSED (the manager's, after Sean's 12-21 "a fact is not closed by one test"): the sign's height read from its own INK. It is a "boxes identify; the ink is read" fault in the tree whatever it costs, the contrast on full size is real (54% of lost against 14% of right off by half a step), and the only dry run was the probe's stand-in, not the pipeline's own staff frame and ink. One more read-only pass with `head_place_ink`'s frame would settle reach. Put to Sean, not started.
- BACK TO THE LEDGER: two signs in one over-tall box (1 / 4); a natural read as a flat or sharp by the ink kind reader (9); 2.611's ground is larger than its row says (31 tied-in rows hang on lost signs -- they mend with the sign, not with the carry); the accidental ink reader's refusals are not saved in the record (a lean-read gap).
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-BC/` -- `score.py`, `trace.py`, `group.py`, `kinds.py`, `dy.py`, `touch3.py`, `dry.py`, `dryscore.py`; `sheets/lost_0..2.png` (all 41 lost), `sheets/rightchord_0..1.png`.

## 2.617 -- the bar-truth check counts words, accents and staccato as he writes them (2026-12-22; two Sonnet rounds + a round 3 for staccato + a Sonnet landing; scorer only, `tools/omr/staged/bar_truth.py`; Sean: *"Yes fix it"*, *"Land the checker fix when ready"*, *"Getting accents correct is important. Those need to fall in the correct notes"*, *"Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they are or how many heads are on the stem."*; LANDED, main 145bda975; the manager re-scored every Brahms and full-size truth page before and after each round and got the lanes' rows)

**Cause.** The checker had no kind for an accent (his `accent@beat` fell among the words and was always lost), compared `più f` as two unrelated things, and paired staccato dots by COUNT within the bar. Most of the Brahms "word" losses this ledger showed on 12-22 were the checker's own.

**Process lesson.** Nothing checked that every token his truth files use maps to a scored kind: a census of truth tokens against scored kinds would have shown `accent@` on the first day. A mark he writes at a beat is matched at that beat, as slur ends are -- never by count. (And the manager carried `più f` as an open question when he had answered it on 2026-10-08: grep before carrying a question.)

**What the checker does now.** `accent` is its own kind, matched on the note or chord at his beat, a chord counting once; a mark on another note of the right bar is his missing and ours extra. Staccato is matched the same way by the same code. `più` + one dynamic written together in one direction is ONE dynamic (`più f`); `più` alone or beside two dynamics is never joined. His hyphen is a space (`sempre-piu` = `sempre più`); `cre sc` = `cresc.`; case, accents on letters, spaces and a final stop do not make two words differ.

**Before -> after on the same written files (rounds 1-2, then round 3).** Brahms p1: nothing. Brahms p4: words right 9 -> 18 (unread 20 -> 5, wrong 18 -> 5), dynamics right 45 -> 49, accents 5 right / 9 not written; staccato right 179 -> 178 (Horn 68: our dot on another note). Full-size Litolff p5: words right 16 -> 17; p7: words right 7 -> 14; p1: staccato 9 -> 9 (one pair re-matched); p3: staccato right 58 -> 56 (Violin 95: both dots on other notes); pp 2, 8, 9: nothing. Pocket Litolff (the lane's, not re-run by the manager): staccato p4 46 -> 43, p10 10 -> 9. Every other row and every top-level field identical on all pages. COUNTS OF WORDS, DYNAMICS, ACCENTS AND STACCATO ARE NOT COMPARABLE ACROSS main 145bda975.

**Gate.** Fast tier on the merged tree 14,420 passed / 0 failed; check 246; the loss ledger still AGREES on every kind and page; 49 tests in `test_bar_truth_2_617.py`, the guards run against the old scorer and failing there. One guard ("join only a word with no exact twin") has no failing test.

**Real reading faults this uncovered (ledger lines, none built).** Brahms p4 bar 63 `più f`: Flute, Oboe, Contrabass write `più` and an unnamed blue dynamic apart; Clarinet writes `piuf` as one word; Cello a lone `f`. Nine of his 14 accents on Brahms p4 are not written (Violin 68, Cello and Contrabass 59-62). Horn `a 2` mostly unread; Violin 73 `cresc.` unread; Viola 59 `pesante` unread, Timpani 59 an extra `pesante`. Full-size p7 Violin/Viola 218 write a `p` beside `sempre più`. STACCATO, CORRECTED BY THE MANAGER THE SAME DAY: the lane's listing "his beat 1.0, ours 1.5" was read as "our dot sits on the neighbouring note" and told to Sean so -- WRONG. Row by row on pocket p4 (`l2617r3/after/pk.p4.json`): in most of those bars we write ONE of his two dots (the one at beat 1.5) and the other is simply not written -- the same count before and after the fix. A dot on a note he did not mark is three bars on pocket p4 (first Violin staff, bars 98, 105, 106), Horn 68 on Brahms p4 and Violin 95 on full-size p3. The larger loss is dots not written at all (pocket p4: 21 of his 64). Not looked at on the print. Three more staccato rows are lost only because an earlier wrong length slid our bar's time.

## Probe BB (2026-12-22 day; Opus, about two hours, read-only, nothing built; Sean: *"Start both"*, asked what could start from the code read's list -- its items B.2 and B.3, "numbers written in pixels and fitted on the pocket page"; each arm replayed from saved gathered records with the value patched at call time; truth for far notes from Probe BA's list, full-size truth carried and PROVISIONAL; the probe's numbers by its scripts in the manager's scratchpad `probe-BB/`, NOT re-run by the manager; no crop looked at) -- SIZES WRITTEN IN PIXELS: ALMOST NONE OF THEM DECIDES ANYTHING AT FULL SIZE; NOT A LANE

**Cause.** Most readers do not work in the scan's pixels at all: a bar is read in a frame of fixed size, and the page stroke map and the arc reader first reduce the page to 16 pixels a staff space. A pixel number in either frame means the same on every plate. The thickness stand-ins never fire, because every staff files its own line thickness (0 abstentions on the saved records). What is left in page pixels are 1-3 pixel slacks for a scanned edge, and floors that never bind.

**Process lesson.** "Written in pixels" is not "fitted on one page size": the FRAME a number works in decides whether it scales. Check the frame before counting the number. (The code read listed these by reading the code; the frame was not on its list.)

**The plates** (2.616's saved measures): staff space pocket 16 px, full size 30.5-31, Brahms 27.5-32; line thickness 4 / 6-8 / 6-7 px -- 0.20-0.26 of a space on all three.

**The arms, each counted both ways.**
- **The far-head reader's own line thickness against the staff finder's** (it reads 5 for 6 on Brahms p1, 5 for 7 and 6 for 7 on full-size pp 5, 7). Brahms pp 1, 4: 682 far heads read, his far notes 288 right, 7 not; positions changed by taking the finder's thickness: 0. Full-size pp 5, 7: 570 read, 237 right, 25 not; changed: 1, a head with no truth. Pocket p4: 0. Reads 0 of 32 wrong, changes 0 right, invents 0.
- **Four ledger-reader slacks scaled by the page's size** (a ledger line through a head 2 px, a chord's jutting line 3 px, a line wider than its head 2 px, a flat stroke's drift 2 px): 0 positions changed of 1,252 far heads on Brahms pp 1, 4 and full-size pp 5, 7, over more than a thousand calls a plate. Nothing to write a rule about.
- **The barline pass's two page-pixel distances scaled** (the least distance between barlines, the slack for a line spanning the system) on 32 systems of all three plates: wrong -> right 0, invented 0, right -> wrong 1 (full-size p1 system 0 loses a real barline, 17 bars become 16). Scaling only harms. The two barline faults Probe AX found are already gone on today's tree.

**DEAD (on the pages counted).** The four ledger-reader slacks; the far-head reader's own thickness as a cost; the 0.09 / 0.12-space thickness stand-ins (never reached); the dot place's 0.12 space (it is a HALF thickness and matches all three plates -- 2.616's "half the real" compared it with a whole one); the barline distances; the floors and frame-free numbers of the table's groups D and F.

**NOT CLOSED.** Full-size pp 1-3 for the first two arms (the replay had not finished when the probe reported; p2 is where the far-head reader's thickness was 4 against the finder's 6). The window the page is turned to black-and-white with (25 px: 1.56 spaces on the pocket page, 0.8 at full size) -- it touches every pixel and was not replayed. The 5-px flank for block rests (it scales, but toward counting more rows as staff line, not toward losing marks). The 1-3 px contact slacks were classed by reading the code only.

**Not measured.** Full-size pp 8, 9 (no saved record); pocket far heads against truth (only "changes nothing"); whether the far-head reader's 4.0 on full-size p2 is its stand-in or a real reading.

**What it leaves.** No lane. A tidy-up at most: the far-head reader takes the page's filed line thickness (`Q.PAGE_SIZE`) -- one measure instead of two; it buys nothing measurable on the pages counted. The full table (groups A-F, file and line for each number) is `probe-BB/table.md` in the manager's scratchpad.

## Probe BB, the last replay (2026-12-22 afternoon; scored by the manager with the probe's own `far_score.py`): full-size pp 1-3 CLOSED -- nothing reaches there either

Full-size pp 1, 2, 3: 782 far heads read; his far notes 374 (332 right, 17 a step off, 20 abstained, 5 further). Taking the staff finder's line thickness (the far-head reader's own measure reads 4 for 8 on p1, 4 for 6 on p2, 5 for 7 on p3): 0 positions changed. The four scaled ledger slacks: 0 changed. Both together: 0. So on every truth page with a saved record (Brahms pp 1, 4; full-size pp 1, 2, 3, 5, 7) both far-head arms read 0, change 0 right, invent 0 -- DEAD as a cost. A measure wrong by half (4 for 8) that changes no answer is still two measures of one thing: the tidy-up stands, the lane does not. Still not replayed: the black-and-white window; full-size pp 8, 9.

## Probe BD (2026-12-22 afternoon; Opus, twelve minutes, read-only, nothing built; Sean: *"Start those other 3 lanes"*; the code read's item B.7; dry runs on lane-2.614 + main with the head reader ON, from the saved records, `head_extent.ink_extent` called the way GATHER calls it; Brahms pp 1, 4 and full-size Litolff pp 1, 2, 3, 5, 7, 8, 9, truth carried and PROVISIONAL; the probe's numbers by its scripts in the manager's scratchpad `probe-BD/`, NOT re-run by the manager; twelve Brahms crops looked at by the probe, a look and not a count) -- OTHER MARKS' INK TAKEN OUT BEFORE A HEAD IS MEASURED: NOT A LANE

**Cause.** The notes still wrong or extra are mostly not wrong because a reader measured a head together with another mark's ink. Of 75 notes written a step or more off, 28 (all full size) already read as one clean head today and are still wrong. What the record claims for other marks touches almost no measured head (2 of 75 lost, 97 of 4,498 right). Stems, beams, ledger pieces and arcs are inside the measured head nearly everywhere -- on the RIGHT side as much as the lost (full size: 63 of 70 lost, 2,924 of 3,184 right).

**Process lesson.** Ink in the blob is not a situation unless it is rarer among the right heads than the lost ones: count both sides before naming a cause.

**The dry runs** (Brahms 5 lost / 7 extra / 1,314 right; full size 70 lost / 66 extra / 3,184 right):

| taken out as pixels first | Brahms | full-size Litolff |
|---|---|---|
| what the record claims for other marks (arcs, accidentals, key, clef, rests) | reads 0; 21 right answers change | reads 0; 35 right change, 1 moves off his place |
| that, and every line stroke not this head's own | reads 0; 173 right change, 1 loses its head ink | reads 1; 1,004 right change, 36 lose their head ink, 9 move off his place |
| that, and other heads' claimed strokes | 1 reads one head at his place but the ink rule would not write it there; 255 right change | reads 1; 1,135 right change, 10 move off his place |

Proof of reach: line 1 cannot be written (the ink situation is not more common among the lost), line 2 has no rule to ask him, line 3 reads at most 1 and changes up to 1,135 right answers. **DEAD: "strip claimed or line ink, then measure the head" as a lane for lost places or extra notes.**

**NOT CLOSED (a use, not tested).** Taking the line strokes out turns many RIGHT heads that are refused today as too tall into one clean head (Brahms 118 of 268, full size 245 of 619). They are already written right from the box, so no pitch is gained; but a head refused only for its stem or ledger line is a sure single head -- a witness for one-head-or-several (2.610 / 2.614) or for the head's size as a page fact.

**What the losses share instead.** Of 31 too-tall heads lost or extra today, in 18 the measured ink reaches ANOTHER HEAD (Brahms 1, full size 17) -- touching heads of one chord, as the code read's "Kill" line predicted; 8 become one head once line strokes are out. Most step losses are big jumps, not measuring errors: the box sits on a word's letter, a flag or a neighbouring head. Of the 70 full-size step losses 26 were placed by the detector box's centre, 41 by the ink rule, 3 by the head reader. Back to the ledger: separating two touching heads by their ink -- a dry-run splitter counted both ways before any lane (2.614's reader is the nearest tool).

**Ink or box today.** A head's place inside the staff: the box centre, moved to the ink centre only when the ink is one head (`gather.py:2580-2597`); other marks there are held out as detector RECTANGLES (`foreign_by_cell`, `gather.py:2443-2444`). Its size: ink against a fixed bound (`head_extent.py:28, 155`; the page's own bound only beyond the staff). One head or several: ink (`head_ink.trim_head`), but "runs into another head" is a BOX overlap (`head_extent.py:162-169`).

**Not measured.** The unread pitches -- 440 at full size, 12 on Brahms: no written box to measure, and by far the larger number; the 40 + 5 extras the probe could not tie to a written box; the other head readers (far heads, second head, dyad rescue, stem-end ledger, page's-own hollow heads). The loss ledger gave no stage on these files (no stages on Brahms without the record trace, no truth found for full size): the probe matched notes to boxes by its own script.

## 2.618 -- the checker and the ledger find his bar by its place on the page (2026-12-22 afternoon; Opus, one go of three rounds, about half an hour; scorer and ledger only; `origin/lane-2.618` 83e29d2a5; Sean: *"Start those other 3 lanes"*; code read D.5; the lane's numbers; the manager RE-SCORED Brahms pp 1, 4 and full-size pp 1, 2, 3, 5, 7, 8, 9 with the lane's scorer against main's and got its rows; with a landing agent)

**Cause.** The scorer paired his bar with ours by cell number. Where our read missed or invented a barline, every later bar of that system was scored against his neighbouring bar. **Process lesson.** The record already held each written note's place on the page and the scorer never used it; and a count of first losses was trusted without checking that the two bars compared were the same piece of the page.

**Size today: ONE system.** By place, on every truth page of all three plates: Brahms 0, pocket Litolff 0, full-size Litolff one -- p7 system 0, his bars 218 and 219 written as one bar of ours (a barline missed); on the newest tree (2.613's barlines) even that one is gone. The 12-21 reads still hold both old faults (p7 system 0; p8 system 1, his bar 268 written as two) and serve as the control. The 259-of-797 figure of Probe AV was true of the 12-21 read, not of today's.

**The rule as built.** His bar is the bar of ours whose notes stand inside his box on the page (place from the mini-record beside the written file; with none the scorer falls back to bar count and says so in `paired_by`). A merged bar is reported by name and each of his bars is scored against the notes standing in its box; a split bar's two halves are joined in order and reported by name; later bars pair by place. All lost items of a cut bar hang on one first loss per staff, "barline missed" / "barline invented" (ledger stage GATHER). Chosen by dry run of both ways: "each mark at its own place" (12-21 p8: 92 right, 3 right -> not) over "hold the whole bar as cut wrong" (64 right, 39 right -> not -- 36 of them marks written right at their place).

**Before -> after.** Full-size p7 on last night's file: right 1,109 -> 1,231, wrong 148 -> 76, unread 76 -> 28 (pitch right 420 -> 457); first losses 179 -> 69. Every moved row lies in system 0. One row right -> not: Horn 219's whole-bar rest, counted right before only against our bar standing in his 220; in the merged bar we write a typed whole rest ("4.0"). Every other page: every row identical (manager's diff of the full item lists); new result fields `paired_by`, `cuts`, `place_counts`, `our_to_his`. 12-21 p8 (the lane's): right 893 -> 982; three rows right -> not, each right before only against the wrong bar.

**Tests.** 13 in `test_bar_truth_2_618.py` on fixtures cut from the real 12-21 p7 and p8 reads; each mechanism broken in turn and the tests failing there (pairing by cell number: 7 fail). No expectation changed in an existing test. Counts on a mis-cut system are not comparable across the landing.

**Not verified / for the ledger.** Nothing looked at on the print. Hanging every lost item of a cut bar on the barline also hangs the reader's own losses there. A whole-bar rest is written as a typed whole ("4.0") in every Flute bar of p7 system 0, cut or not -- the same thing the meter-less page read showed (a whole rest means the bar whatever the meter): a ledger line. The split bar's second half is timed from where our first half ends; on the free-time bar 268 that is a guess.

## 2.619 -- tidy-ups from the code read, items B.8 and B.9 (2026-12-22 afternoon; Sonnet, twenty-five minutes; `origin/lane-2.619` 6ac2316e2, on main + lane-2.614, LANDS AFTER 2.614; Sean: *"Start those other 3 lanes"*; the lane's numbers; the manager checked two claims: by his own script the code of all 83 touched `.py` files is unchanged apart from `flow_map.py` and its test, and the two new gap-check tests FAIL on the unmended `flow_map.py`)

**Cause.** A switch's default is written once in code and again in many comments, and nothing compares them: each flip leaves stale text. `flow_map` has a stale-text check but it reads only docstrings (1 finding); a script over every comment found about 140. **Process lesson.** A fact restated by hand drifts; either derive it or check it. Widening the check to comments would add about 140 open findings once (not built; rule 9).

**Done.** 142 comment lines corrected in 95 files (117 said OFF where the code is ON; 3 said ON where it is OFF: `OMR_HEAD_INK_EXTENT`, `OMR_SYSTEM_ARCS_ERASE`, `OMR_REFUSED_HEAD_NO_DURATION`); two cells of `docs/flags-2026-09.md`. The gap check now sees a key filed through a named constant: `--gaps` loses exactly the `head_ink_guess` false alarm. `docs/data-flow.md` regenerated (gaps 26 -> 24). Check TOTAL 244 on its tree. Left alone: the head reader's switch (as briefed); `wiring.py:657`, a data string that still says OFF for `OMR_INK_GATE_MORE_DECIDERS`, which is ON -- the manager's to settle at the landing.

**The writer's stand-ins (read-only count).** On the seven saved full records (6,709 bars): `clef or "treble"` reached 0 times, `key or {}` 0, `duration_type or "quarter"` 0 (and unreachable by construction). BUT the control shows the two LilyPond ones can fail: with one flute staff's clef and key made unread in memory, LilyPond wrote `\clef treble` and `\key c \major` PLAIN, where the MusicXML writer writes no clef at all. Not reached on any truth page; on a movement with an abstained clef or key it would be a rule-8 breach. REPORTED, not mended: a whole-movement count settles whether it ever happens.

**Lists kept for Sean (nothing deleted).** Whole modules behind OFF switches: `word_near_miss`, `head_extent`, `page_beams`, `page_arcs`, `page_claim_names`, `second_hollow` (parked at 2.114), `export_unison`, `score_language`, `head_ink` (54 switches OFF by code in all). ON switches with a live older branch (7): `cluster_marks`, `page_marks.link`, `gather_system_arcs`, `gather_arc_claim`, `adjudicate_arc_owner`, `adjudicate_arc_kind`, `adjudicate_tie_pair`. LEGACY constants still deciding inside STAGED: the articulation and ornament reach limits and `_stem_direction` from `transcribe`, five far-head thresholds read by `notehead_precision`, six arc constants from legacy `export` inside `ownership.py`.

## 2.620 (2026-12-22 afternoon; Opus lane, two rounds, 44 minutes; NOTHING BUILT, branch `origin/lane-2.620` a03696c1b holds only its merge base; STAGED, replayed from the saved records with the head reader on, Brahms replay byte-identical to lane-2.614's file; the lane's numbers except where MANAGER; scripts and outputs in the manager's scratchpad `l2620/`): the slurs and ties lost on the Breitkopf pages -- MOSTLY NOT AN ARC FAULT, AND THE ARC'S OWN GROUP DOES NOT PASS ITS DRY RUN

- CAUSE: of 67 lost or extra slurs and ties on Brahms pp 1, 4, 38 sit on a note we wrote wrong or never wrote, 10 run off into a page the read did not load (cannot tell), 3 are scorer or truth questions, and 16 are the arc reader's own. PROCESS LESSON (Sean's, the same afternoon, DECISIONS): count a lost mark by what caused it before a lane opens on its kind. The ledger's root field had filed about 8 note faults as the arc's own (the manager told Sean 31 / 31 + 4 from it); the record and the page correct that.
- BY CAUSE (ties / slurs): note never written, or the bar's time slid 9 / 8; note written as a rest 2 / 1; note's length wrong 2 / 2; note wrong by its accidental, the tie itself in our file 6 / 4; note on the wrong line or space 2 / 2 -- note faults 21 / 17 = 38. Off the page 10 / 0. Scorer or truth 0 / 3 (Bassoon 18 -> 20/21; the extras at Violin and Viola 18; Viola 18 is unsettled in the truth session). The arc's own 3 / 13 = 16. Four note faults looked at on the ink by the lane: Horn bar 8 (the "9" of 9/8 boxed as a D5 note), Contrabass 59-62 (the printed flat before the F missed), Viola 11 (the flag not read), Flute 11 (an eighth where he has a quarter).
- THE OTHER WAY ROUND: turning the tie's carry of a sign off makes 0 notes right and 72 notes or ties wrong on Brahms, 1 right against 39 pitches and 31 ties wrong on Litolff: no note is lost because of the tie carry. Heads held back by the arc binder: not checked.
- THE ARC'S OWN 16 BY WHAT THE INK SHARES: (1) a slur and a tie leave or reach the same note, 10 (Flute 11 -> 12, Flute 12, Bassoon 11, Oboe 8 one slur read as three, Violin 16, Bassoon 71 tie and slur read as one line, Violin 12); both ways on Brahms 58 right slurs and 65 right ties stand in this situation against 8 lost; on full-size Litolff 4 right ties and 0 lost by the arc reader -- Breitkopf only, and the ink 2.595 and 2.608 worked. (2) a slur end standing between two notes, 4 (Violins bar 8, Viola 17, Violin 22); Litolff loses about 11 such, mostly two-note slurs; 2.595 rounds 8-9 closed on this ink. (3) the writer refuses a slur between a bar split into two voices and one that is not, 2. Singles: an arc between two staves given to the Clarinet staff (Bassoon 14), a slur never traced (Oboe 73), a slur joined to a false box. Full-size Litolff's own 98 (automatic, not looked at): about 20 ties refused because the two notes' places disagree, 16 joined and not in the file, 13 at a system's end, 11 two-note slurs, 15 with no line traced.
- DRY RUN (round 2; MANAGER read the compare files `l2620/dry1/cmp.*.txt`, they agree): "an end refused as two notes about equally near takes the one note whose column it stands over" -- Brahms 3 slurs gained, 1 right tie lost (Viola 17, plain); Litolff 13 gained, 2 added where he has none, 3 written to the wrong note (two of them the cases that closed 2.595 r8). It also decides by a box's width. FAILS. Also dropped: "the end chord's stem missing from the binder's view" (62 right ends on Brahms stand at such columns).
- ARCS WE SEE AND DO NOT DRAW (counted for Sean's *"slurs and arcs that we see but can't connect to notes should be blue"*; he: *"Show count first"*). Brahms pp 1, 4: 69 traced lines end up as no arc in the file -- no end joined 12, one end 37, both 20; the file shows red words on a note 41, nothing 15, joined at both ends and refused by the writer 7, an end on a note we never wrote 6. 37 stand at an arc of his we lost; 23 beside an arc we did draw (mostly a second trace of the same arc); 9 others, looked at on the ink: 2 are lettering (the "g" of "Fag.", "cresc."), 7 real arcs. Full-size pp 1, 2, 3, 5, 7, 8, 9: 212 lines -- 141 at a lost arc of his, 34 beside one drawn, 37 other (not looked at). The nearest note by the arc's own ink tip, at each open end of a real arc where his end is known: Brahms the same note as his 11, the neighbouring note 3, further 1; Litolff 39 / 6 / 2. His arcs with both notes right and NO traced line at all (drawing cannot help): Brahms 3 of 25, Litolff 15 of 98.
- LEFT FOR THE LEDGER: the 38 under their note causes; slur and tie read as one line at a shared note (Breitkopf, GATHER tracing -- not the binder); the writer's refusal between a two-voice and a one-voice bar; an arc between staves on the wrong staff; Litolff ties refused because their two notes' places disagree. NOT VERIFIED: Litolff's split and its 37 "other" lines on the ink; the note causes are named by fault, not traced to a stage.

## Probe BE (2026-12-22 afternoon; Opus, read-only, nineteen minutes; Sean: *"lets work on the accidental cause ... How many of these missed accidentals are because they were not read or because our process needs the ties to give them the accidental?"*; STAGED; the probe's numbers from the saved records with the head reader on -- every Brahms note looked at on the page by the probe, NO Litolff case looked at on the print, Litolff truth carried and provisional; MANAGER checked: the code lines named below, and the detector's boxes at the ten Brahms signs, drawn for Sean (`out/print/questions-1222/accidental_boxes_{1..4}.png`); rows and scripts `probe-BE/` in the manager's scratchpad): notes wrong only by their accidental -- TEN OF BREITKOPF'S NINETEEN ARE ONE CAUSE, AND IT IS NOT THE TIE

- CAUSE: a flat printed before a note on ledger lines above its staff is boxed and placed right, then given to the STAFF ABOVE because its box stands nearer to that staff (ADJUDICATE: `owned_by_another_staff`, the staff owner's reason `distance`; `adjudicators/ownership.py:5774`, the distance tier about :914 / :1009), while the head itself is kept by its own staff through its ledger lines. The tie then carries the plain pitch faithfully into the next bar. PROCESS LESSON: counted by the kind of mark missing these were "accidentals"; counted by what first went wrong they are a which-staff decision made by a box's nearness, which page-facts already forbids for heads ("the ledger lines name the owner").
- SEAN'S ANSWER, BRAHMS pp 1, 4 (19 notes): a sign printed at the note and never read 4 (Violin 9 B natural: no box, the "f" under it claimed as a word and the claim covers the natural's ink; Flute 65 E natural: no box, the outer of two signs side by side; Viola 59 G flat: no box, an eighth rest boxed hard beside it; Bassoon 64 the lower of two stacked sharps: boxed 4.35 spaces tall, no line or space ever filed for it). Read, then given to the wrong staff or read as the wrong kind 6 (Contrabass 59, 60, 61, 62 beat 1.5 F flat and Horn 74 A flat: `owned_by_another_staff`; the Horn flat's box centre is 40 px from the staff above and 43 from its own; the page prints the flat on all four Contrabass notes. Cello 9 B natural: boxed `arpeggiato`, half its ink read as a flat). A sign read where none is printed 1 (Bassoon 62: an 11 x 14 px double-sharp box, confidence 0.26). Carried along the bar from a lost sign 1 (Cello 9 beat 2.5). NEEDS A TIE WHOSE FIRST NOTE IS ITSELF WRONG 5 (Contrabass 60, 61, 62, 63 beat 0, Horn 75: the ties are decided and written; they carry the wrong pitch). NEEDS A TIE AND THE FIRST NOTE IS RIGHT -- THE CIRCLE SEAN REMEMBERS -- 1 (Violin 69 beat 1.5). A truth question 1 (Bassoon 12 beat 0.5: the page prints a natural at this note; his truth says B flat).
- FULL-SIZE LITOLFF (83 notes; from our record only): through a tie 27 -- first note wrong and the tie written 11 (Bassoons p2 bars 50-55 carry a natural read as a sharp), first note wrong and no tie written 6, first note right and the arc decided a slur 2, first note right and no arc bound to the two notes 4, a tie into the note in the file and its pitch not carried 2 (NOT EXPLAINED), first note missing 2; the circle 0. A sign at the note 40 -- never read 12, read as the wrong kind 11, a sign boxed nearby at another line or space 9, boxed and the owner abstained 6, refused because another mark claimed its ink 2. Carried along the bar from a lost sign 16.
- THE ORDER IN THE CODE: tie or slur is decided at ADJUDICATE (`arc_claim.kind_from_ends`, `arc_claim.py:383-419`, through `ownership._two_note_reading` :2705 and `_accidental_state` :2657) by the two heads' LINE OR SPACE and whether a PRINTED sign is owned by each head -- never by spelled pitch; where the second note prints a sign the first does not it waits for EVALUATE (`settle_arc_by_sounding`, `consequences.py:3195-3227`). The carry along the bar is EVALUATE (`apply_printed_accidental`, `consequences.py:2307`), from a printed sign only, ordered by the sign's box x. The carry through a tie is last, at EXPORT (`_record_tie_spans`, `export.py:5074`): ONLY when the two notes are in different bars (`sm != tm`, export.py:5144, MANAGER read) and the second prints no sign; it then compares spelled pitches and drops a mismatch as `tie_spelling_differs` (:5175). SO THE CIRCLE EXISTS TODAY, IN EXPORT AND ONLY WITHIN A BAR: Violin 68 -> 69 -- the B natural is read; the tie over the barline is carried, bar 69 beat 0 is right; the tie from beat 0 to beat 1.5 is inside the bar, nothing is carried, B natural against B flat, the tie is dropped and the note written B flat plain. A chain over barlines is carried only because the pairs happen to be processed in time order; nothing enforces it.
- BOTH WAYS, notes right whose pitch differs from the key, by where the sign comes from (right / lost): Brahms a sign at the note 310 / 9, earlier in the bar 76 / 4, a tie over a barline 38 / 5, a tie within the bar 20 / 1. Litolff 296 / 40, 54 / 16, 42 / 27 (of them chains: 11 / 17), 0 / 0.
- PROOF OF REACH, GROUP 1 (a sign before a ledger-line note given to the nearer staff): (1) Brahms 5 lost, 108 signs on such notes reach them; Litolff up to 3 lost (heads below the staff, not checked against truth), 127 reach. (2) The rule: page-facts "the ledger lines name the owner" owns the head and "an accidental belongs to a note of the staff it stands on" (Sean 10-23) the sign; OURS, one level up, to be put to Sean: a sign belongs to the staff of the note it stands before, never to a staff by nearness. (3) The dry run was WORKED BY HAND from the record, not run as code: the five signs stand 0.17-0.37 of a space before their heads on the same line or space; given to their heads they read 5 notes and the 5 written ties carry them on -- 10 of the 19, with the ties, slurs and accents hanging on them; no sign that reaches its note today would change. A lane's first round owes the coded dry run on all 5 + 108 + 127.
- DRY RUN A (a tied note takes its first note's whole pitch, within the bar too, however long the chain; on the record's decided ties): Brahms 1 wrong -> right (Violin 69), Litolff 1, right -> wrong 0 on both. DRY RUN B (an arc over two adjacent notes on the same line or space is a tie): Brahms 149 ties, none called slur; Litolff 13 called slur where his truth has a tie and 2 unread, 0 of his slurs would turn into ties.
- BOXES (Sean: *"i want to know if the boxes are part of the issue"*): of the ten Brahms signs printed at their note, no box 3, boxed as another kind 1, a box of the wrong size 1; five boxed tight and right -- and for those five which STAFF gets the sign is still decided from the box's nearness. INK OR BOX: the sign's line or space is ink where the family reader ran, else the box's anchor; which note = box x and place; which staff = box distance; the carry along the bar = box x.
- IN PASSING: meter digits boxed as noteheads inside a meter claim -- Brahms 47 (p1 39, the "8" on the Violin staff among them), Litolff 7; none reaches the file. The Horn bar 8 "9" that lane 2.620 found written as a note is not among them (outside any meter claim; not traced).
- NOT VERIFIED: any Litolff case on the print; the 2 Litolff ties whose pitch is not carried; why Bassoon 64's sign got no line or space.

## 2.621, round 1 (2026-12-22 late afternoon; Opus lane, sixteen minutes, the dry run only; NOTHING BUILT, branch `lane-2.621` at its base; STAGED, read-only replay of the saved results; the lane's numbers, the simulated totals RE-COUNTED BY THE MANAGER from `l2621/sim_*.json` in the scratchpad -- they agree; 24 crops looked at by the lane, none by Sean): an arc we see is drawn where we cannot join it -- THE GAIN IS A QUARTER OF WHAT THE COUNT PROMISED, AND THREE LINES THAT ARE NOT ARCS CANNOT BE TOLD FROM ARCS BY ANYTHING THE RECORD HOLDS

- CAUSE: an arc line that ends up in no arc of the file is mostly not a lost arc. Of 268 such lines on the nine pages the file already has a curve on the same two notes for 101 (and 8 more are second traces by their own ink); for 61 both ends come out nearest ONE note (the arc's other note was never written, or it runs off the system); 29 have no written note near an end. 67 would be drawn. PROCESS LESSON: count "beside an arc we drew" against the WRITTEN FILE before counting losses. 2.620's count read one of two copies of a staff written twice: 13 Litolff ties it called undrawn are in the file. THE MANAGER told Sean "roughly 40 more real arcs on the two Breitkopf pages and about 140 on the Litolff pages" from 2.620's "stands at an arc of his we lost"; most of those have no second note to be drawn to.
- THE SIMULATED RESULT (Brahms pp 1, 4 / full-size pp 1, 2, 3, 5, 7, 8, 9): curves drawn 17 / 50; both ends on his notes 7 / 34; one note off 4 / 6; beside an arc of his already right in the file 2 / 2; further 1 / 4; where he has none 3 / 4. Notes changed 0 by construction. On the print: the Brahms three "where he has none" are real slurs he has not marked; of Litolff's four, two are real and two are lines along a row of beamed heads (p3); one Brahms line is a hairpin's side.
- NOT AN ARC, BY INK: "half the line's points lie on ink a word or hairpin claims" catches "cresc." (10 of 14 points), misses the "g" of "Fag." (3 of 12) and would refuse a real slur beside an f (p9, 0.54). The line's straightness does not separate a hairpin's side (0.023) from real slurs (0.022). THE RECORD HOLDS NO INK FACT THAT TELLS THE 3 FALSE LINES FROM ARCS.
- NEVER TWICE, BY INK: two traced lines sharing their own points catches only 7 second traces; the arcs the older path draws from the detector's arc box keep no traced line in the record, so "the file already has a curve on these two notes" (a guard by NOTES, not ink) does the work -- and it also holds back real separate arcs where his arc is lost, Brahms 2, Litolff 24 (most a tie under a slur).
- THE TIP: the nearest note by the arc's own tip, to the head's and stem's claimed ink on the line's own staff: his note 39, the neighbour 14, further 0 on the curves that would be drawn (2.620's 50 / 9 / 3 was the binder's first candidate, not the tip). The full-size records were gathered before 2.608 and hold only the tracker's ends.
- TO DO IT BY INK: GATHER would have to file which page strokes each traced arc line lies on, and the older arc path keep its arc's line.
- FOR THE LEDGER: the arc tracer takes a hairpin's side and a line along beamed heads for an arc (GATHER); arc lines refused as `step_unread`, `same_pitch_heads_between`, `staff_ink_vs_owner` get no mark at all in the file; 90 arcs we see have no written second note (a note fault).
- THE MANAGER'S CHECK OF "NO SECOND WRITTEN NOTE" (2026-12-22 evening; Sean: *"can you verify that it has no second note and not that we a re dropping it or that it is at the wrong pitch? is it actually that there is no note there?"*; from the lane's own rows, the saved file's written notes and the detector's head boxes, 23 of the 90 looked at on the print by the manager; `acc1222/ns/` in the scratchpad): HE IS RIGHT -- THE NOTE IS ON THE PAGE; IT IS NOT IN OUR FILE. Of the 90 (61 "both ends at one note" + 29 "no written note near"): the arc's WHOLE STAFF has no note in our file 29 (28 on full-size p5, where every string staff of both systems is unwritten -- Violin, Violin, Viola, Cello, Contrabass, 316 of his notes scored unread and NOT MARKED, in the file made from today's main too; the file's four string parts are named from p2's staves and take nothing from p5; why is NOT TRACED -- the manager's guess: the three pages were read without the title page that names the strings; 1 on Brahms p1); a head is BOXED at the open end and that note is not written 23; at the system's edge 28 (of 7 looked at: 3 are not arcs -- the "g" of "K-Fag.", a rehearsal letter's box, the bracket's curl; 3 are ties over a line or page turn whose other note is on a page this read never loaded; 1 is a slur over four printed notes none of which is written); both ends stand at written heads and the end rule chose one note twice 6; no head box at an end 4. In none of the 23 looked at was a note absent from the print. PROCESS LESSON: "no written note" was reported to Sean as "no second note"; a reason word must say whose fault it is -- "the other note is not in our file".
- AND "THE FILE ALREADY HAS A CURVE ON THESE TWO NOTES" (101) IS LOOSER THAN IT READS: the lane's test (`sim.py` `fileArc`) asks only whether the first note already starts some slur or tie and the second already ends one -- not that one curve joins those two notes.

## Probe BF (2026-12-22 evening; Opus, read-only, about half an hour of work and two replays; STAGED ADJUDICATE; the probe's numbers -- the unset files byte-identical to today's main and the shared compare on Brahms pp 1, 4 RE-RUN BY THE MANAGER, they agree; rule wrapped at call time, nothing under `tools/` changed; files `probe-BF/` in the manager's scratchpad): the accidental rule run in code on every case -- IT READS THE FIVE, CHANGES NOTHING RIGHT, INVENTS NOTHING; LITOLFF DOES NOT MOVE

- CAUSE: a sign before a ledger-line note is boxed and placed right; ADJUDICATE gives it to the staff above because its box is nearer that staff (the glyph owner's `distance`); that staff's bar has no head for it, so it alters nothing; the head is kept by its own staff through its ledger lines and stem (the page owner, `ledger_and_stem`). PROCESS LESSON: the page owner (2.240) settles which staff a HEAD belongs to and never a sign, so for signs the old nearness ladder still decides -- the very thing page-facts forbids. Sean, 2026-12-22: *"accidentals should go with notes not proximity to staff lines"*.
- LINE 1, one situation both ways (every sign refused `owned_by_another_staff` and every sign decided onto a far head): Brahms pp 0, 1, 4 -- lost 5 (Contrabass 59-62, Horn 74; ledger lines above the staff, a head of the sign's own staff directly after), right 108; every other nearness refusal is a padded-crop copy (20) or has no head after it (4) and its twin in the other staff reaches its note; the `page_owner` (19) and `range_veto` (9) refusals are copies too. Full size, seven pages -- lost 0, right 127: Probe BE's "up to 3" (p3 Oboe 92, p7 Oboe 225, p9 Violin 297) are the lower staff's sign and note seen as a sliver at the bottom of the upper staff's crop, refused `clipped_fragment`; the real notes are written right. A sign given by nearness whose note is NOT on ledger lines: 0 on both. One printed sign deciding notes on two staves today: 0.
- LINE 2, the rule: a sign belongs to the note it stands before, and so to that note's staff; never to a staff because its box lies nearer. Where no head stands directly after it, the sign is moved to no staff and today's answer stands. Owners: page-facts §3 (Sean 2026-10-23, sharpened 2026-12-22); "the ledger lines name the owner" for the head's staff; a copy is never a second owner (2.186 / 2.201).
- LINE 3, the coded dry run (`adjudicate_accidental_owner` wrapped: where the sign's own staff lost it on `distance`, the reader's own pairing runs as if uncontested and is kept only if it decides a head of the sign's own staff): fired Brahms 29, full size 30 / 29 / 28; decided Brahms 5, full size 0 (the three full-size files byte-identical between arms). Brahms p1 nothing; Brahms p4 pitch wrong -> right 10 (Contrabass 59-62 beat 1.5 and the tied 60-63 beat 0; Horn 74 and the tied 75), ties unwritten -> right 5, slurs wrong -> right 4; right -> wrong, right -> gone, unwritten -> wrong 0 on every kind; judged tiles unchanged. Eight of the ten plain; Contrabass 61's flat and its tied note in 62 BLUE (the stroke reader could not tell flat from natural, margin -0.344). The other staff's copy of each sign stays `no_candidate`: no printed flat alters two notes.
- THE BOUNDARY (the sign's right edge to the head's left edge, in staff spaces): right signs Brahms median 0.37, tenth to ninetieth 0.24-1.00, widest 1.70; full size median 0.41, 0.23-0.69, widest 0.96; the five 0.16-0.37. A sign between two staves with a head of EACH at its place: none on these pages. Nearest: full-size p5 Oboe bar 168, a flat before the top note of a ledger-line chord boxed only in the Flute staff's crop, its head refused there as a nearer staff's; the rule leaves it abstaining (not checked against truth).
- INK OR BOX: the sign's line or space -- ink where the stroke reader typed it (`gather.py:3298-3313`), else the box; the sign's STAFF -- BOX (its centre's distance to each staff, `gather.py` about 3892-3920, decided `ownership.py:914` / `:1009`, read at `:5766-5776`); which note -- the sign's right edge ink (`ownership.py:5945`), the head's left edge its BOX (`:5977-5995`), the head's place its box centre; the head's staff -- ink (ledger lines and stem).
- FOR THE LEDGER, a separate GATHER cause: ONE BOX OVER TWO STACKED SIGNS. 14 tall boxes kept as accidentals with no line or space filed (Brahms 2, full size 12; about ten are two signs stacked): lost Brahms 1 (Bassoon 64), full size 6 (Clarinet 101, Bassoon 221, Oboe 231, Bassoon 261 twice, Bassoon 263); right where the other sign of the stack had its own box (`accidental_family.py:237-253`, `gather.py:3300-3302`).
- NOT VERIFIED: the wider gaps among Brahms p4's right signs (1.1-1.7 spaces); the stacked-sign count (one contact sheet); full-size truth is carried.

## 2.621, round 2 (2026-12-22 evening; Opus lane, an hour and a half; STAGED EXPORT; branch `lane-2.621` d90007714 on main 0daca7a38, switch `OMR_ARC_SEEN_NOT_JOINED_DRAWN` built OFF; the lane's numbers from replays of the saved records -- MANAGER checked the branch, the switch's default and the two engraved sheets, `out/print/2621-r2/`; NOT LANDED, Sean sees a page first): the blue curve is built -- 57 CURVES ON THE NINE PAGES, NOTES MOVED 0

- CAUSE: the page reader traces arc lines that EXPORT drops without a mark when the binder cannot join an end -- most often because the note at that end is not in our file, or the end rule chose one note twice. PROCESS LESSON: a dry run that asks "does the file already have a curve?" loosely and skips the voice test every slur of the file must pass over-promises (round 1's 67); only the writer's own refusals give the count.
- THE RULE AS BUILT (`tools/omr/staged/arc_seen_not_joined.py`, called from `export._draw_seen_not_joined` inside `_pair_arcs`): an arc line the page reader traced, whose ink is in no arc of our file, is drawn once as a blue curve with its kind left open, from the written note nearest one tip of its own ink to the written note nearest the other, on its own staff only (an end the binder already joined keeps that note). NEVER: a tie; anything about a note, voice, chord, length or accidental; ink a word or hairpin claimed; a second trace; an end where our file has no note of the arc's staff (never another staff, never the bar's last note); both ends at one note of ours (the red words stay); where one curve of the file already joins these two notes (by NOTES, because the second curve is what would collide in the written file); across two parts or two voices (the file's own voice test: nothing is folded into one voice). Every line not drawn is counted by its reason in the export's own count (`arcs_not_written["seen_line_not_drawn:<reason>"]`).
- WRITTEN AS: a MusicXML slur pair, dashed, `#1F6FEB`, blue words "arc: ends not joined" on its first note with both candidates (tie, slur) kept; that curve's own red "arc: tie or slur unread" words removed, only those; LilyPond `\slurDashed` in the guessed colour. It never passes through the code that turns a slur into a tie.
- DRAWN (built / round 1): Brahms pp 1, 4 16 / 17; full size 41 / 50. Against round 1: 11 of its curves refused as two voices; 3 its loose test held are now drawn; 2 held by the stricter guard. WHERE THEY LAND, by the new checker (55 of 57 in his bars): both ends on the notes of his slur 18; on his tie 12; one note off 10; beside an arc of his already given to a plain slur 6; further 2; he has none 7 (not checked on the print). None on full-size p5 or p7.
- NOT DRAWN, by reason (all pages of the four records): one curve already joins the two notes 91 (55 of them our tie -- real slurs over ties among them); both ends at one note of ours 65; no note of ours on the arc's staff at an end 29; two voices 15; second traces 4; claimed by a word 2.
- NOTES MOVED 0: the four files' notes identical once slur elements are stripped; plain slurs, ties and red curves equal in count; red arc words down by exactly the count replaced. Judged tiles 77 right / 9 wrong in both arms. Unset byte-identical to main.
- THE CHECKER (a separate commit, `bar_truth.py`): a dashed blue slur is "seen" -- never right, never an extra; it says both ends his notes / one note off / further / beside his arc / his tie / he has none; a plain slur is paired with his first. All 33,912 items of 13 scorings of main's files are unchanged. WITH IT: right -> wrong 0 and unwritten -> wrong 0 on all nine pages. WITH MAIN'S CHECKER the same files show the blue curves as extras (right -> wrong 18 / 5 on Brahms, 11 / 12 / 21 / 4 / 10 on full size): the two commits land together or not at all.
- INK OR BOX: the line's points and tips, a note's place for the distance (its claimed head strokes and touching stem), a word's claim, the same-ink share -- ink. STILL BOX, in the writer the curve passes through: whether two voices' heads at one place are one note (`export.py:5913`), left/right order (`:5915-5917`), "head x known" (`:5955`).
- GATE: the nine registration test files, the arc, export and bar_truth tests pass after the fix; the WHOLE fast tier was not re-run after it (the landing's gate); check TOTAL 244.
- A RULE BREACH THE LANE REPORTED: it removed `batch-1220/bigload.lock.d` believing it stale; it was Probe BF's, and two big loads ran at once for a while. Nothing lasting.
- FOR THE LEDGER: 15 arcs refused as two voices, 8 of them in ONE voice in the written file and 9 his arcs on both his notes -- the slur pairing's voice map splits notes the file keeps together; 55 lines held because our tie joins the two notes; 15 where the end rule chose one note twice though both ends stand at written heads; 23 at the system's edge on Brahms (ties to a page the read never loaded).

## 2.622, the build (2026-12-22 night; Opus lane, about an hour and three quarters; STAGED ADJUDICATE; branch `lane-2.622` 4779ada32, switch `OMR_SIGN_GOES_WITH_ITS_NOTE` built OFF; the lane's numbers from replays of the saved records -- MANAGER checked: the branch and the switch's default, its ON files byte-identical to Probe BF's rule files and its unset files to main's on all four records, the two fast-tier logs and check): a sign goes with its note -- BUILT, AND IT MOVES EXACTLY WHAT THE DRY RUN SAID

- CAUSE: the page owner (2.240) settles which staff a NOTE belongs to by its ledger lines and stem and was never asked of a SIGN; for signs ADJUDICATE still used the nearness of a box. PROCESS LESSON: when a rule is built for notes ("the ledger lines name the owner"), every mark that hangs on a note is checked against it in the same lane.
- THE RULE AS BUILT (`adjudicators/ownership.py`, inside `adjudicate_accidental_owner` at its 2.186 gate; `_sign_goes_with_its_note`, `_notes_after_the_sign`, `_own_ink_extents`, `_note_place_by_ink`): a sign belongs to the note it stands before, and so to that note's staff. NEVER to a staff because its box lies nearer. It acts only on a sign its own staff lost on nearness alone; every other sign is read as before. No note directly after it at its line or space: today's answer stands. The boundary: where a neighbouring staff's copy of the sign also has a note directly after it, two readings fit -- it abstains as today and the case is counted (none on these pages). Where the ink or the line or space of a note within reach was not read, it abstains as today. Every abstention says why. It was NOT put inside the glyph owner: that verdict is also read for the copy-drop, the stroke owner and the claims.
- WHAT MOVED, unset -> ON: Brahms p1 nothing; Brahms p4 pitch wrong -> right 10 (Contrabass 59-62 beat 1.5 with the tied 60-63 beat 0, Horn 74 with the tied 75; all ten were written PLAIN and wrong before), ties unwritten -> right 5, slurs wrong -> right 4, nothing else; full size pp 1, 2, 3, 5, 7, 8, 9 byte-identical. Blue 222 -> 224: Contrabass 61's flat and its tied note in 62 are written as a guess (flat or natural). Right -> wrong, right -> gone, unwritten -> wrong: none on any kind or page. Judged tiles identical in both arms.
- FIRED: Brahms 29 (decided 5, no note directly after 16, the sign's own ink not claimed in its bar 8 -- all 24 are padded-crop copies); full size 30 / 29 / 28, decided 0.
- INK OR BOX: the sign's staff -- ink (its note's owner: ledger lines and stem); the sign's right edge -- ink (the strokes its bar's stroke owner gave it); the note's edges -- ink (its own strokes); a ledger-line note's line or space -- ink (its ledger lines); which copies to check -- ink (the page mark's shared-ink members). The box only says where to look. STILL BOX, outside the lane's fence: the sign's own line or space (GATHER: its stroke-grown box times a fixed fraction, `gather.py:3303`, `:3312`); a note on or beside the staff by its filed place (not used by any case decided here); every sign the rule does not touch keeps the old box pairing.
- CONTROLS from real rows of the Brahms record (14 tests): Contrabass 59 and Horn 74 lost when off, read when on; Contrabass 61 read and kept a guess with both candidates; a right sign before a ledger-line note unchanged; two padded-crop copies own nothing. With the rule cut 7 fail; with a mutant that ignores the note's staff the three lost signs fail again. NO REAL CASE EXISTS for "a sign with no note after it" or for the two-staves boundary; those have no control that can fail.
- GATE: unset byte-identical to main on all four records; fast tier unset 14,480 passed, ON 14,480 passed; check TOTAL 244. (A first ON run was thrown away: the lane edited `tools/` while it ran, stopped its own run and re-ran both arms.)
- NOT CLOSED: the sign's glyph owner still names the staff above beside an accidental owner naming a note of the lower staff. FOR THE LEDGER: 31 nearness-lost signs on the four records whose bar's stroke owner gave them no ink (Brahms's are all copies; full size's not checked); the sign's own line or space still read off a box at GATHER.

## 2.622, the landing (2026-12-22 night; Sonnet landing agent; MANAGER verified on main 5ac4e4923: the lane 4779ada32 an ancestor, `sign_goes_with_its_note_enabled()` True unset and False for `0`, empty, `false`, `no`, `off`, the ROADMAP row once with LANDED)

- LANDED ON, merge 50c7db4ac: `OMR_SIGN_GOES_WITH_ITS_NOTE` default ON (deny-list). Gate: fast tier on the merged tree 14,480 passed / 0 failed; check TOTAL 244. No test outside the lane's own file changed on the new default.
- WHAT MOVED (the lane's replays, re-checked by the manager): Brahms p4 pitch wrong -> right 10 (all ten were PLAIN and wrong: hidden errors), ties unwritten -> right 5, slurs wrong -> right 4; blue +2 (Contrabass 61's flat and its tied note); Brahms p1 and full size pp 1, 2, 3, 5, 7, 8, 9 nothing; right -> wrong 0.

## Probe BG (2026-12-22 night; Opus, read-only, eleven minutes; Sean: *"trace the strings"*; STAGED, from the saved results and the two whole-movement records, nothing gathered; the probe's numbers, NOT re-run by the manager; files `probe-BG/` in the manager's scratchpad): the missing strings on full-size p5 -- IT IS THE TEST BATCH, NOT THE PRODUCT; AND 374 OF FULL SIZE'S 396 "NOTE MISSING" LOSSES ARE THIS

- CAUSE: the batch pp 2, 5, 9 was read without the title page. Its only lineup is p2's, where cello and bass share one "Bassi" staff: four string staves. p5 prints "Vcl." and "Basso" on two staves: five. ADJUDICATE could not fit five staves into four slots and decided a slot for none (system 0: `family_block_clefs_disagree`, `adjudicators/identity.py:1376` / `:530`; system 1, twelve staves against an eleven-staff lineup: `beyond_the_lineup`, `identity.py:1046` / `:687`); EXPORT holds every staff without a decided slot out (`export.py:1676-1680`) and drops its notes as `staff_not_identified` (`export.py:2760-2763`). PROCESS LESSON: a page batch without the page that names the lineup measures a different product than a whole-movement read; every figure the ledger has taken from these batches carries it.
- THE NOTE ITSELF IS READ: the first head of Violin bar 145 is boxed, B natural 4, a quarter, stem down, its owner not in doubt. It is the STAFF that has no place.
- IT IS COUNTED AND MARKED, BADLY: `notes_not_written.staff_not_identified` 361 boxes; `part_join.held_out_marked` lists the staves; 130 empty red "unread" bars are written (`_held_out_span`, `export.py:8090`) -- but into PARTS, not at the staff: four string parts for five printed staves, named `Staff p2-s0-7..10`; on system 0 the Trumpet and Timpani parts are marked too though they are not printed there; and the lane summary's `red_bars` does not include these 130. THE SCORER calls them "hidden" by chance: it finds a bar by its notes' glyphs (`bar_truth.read_written` :826), an empty unread bar has none, `seen_of` (:1502) answers "hidden" (p5) -- and "marked" on p7 only because its gap-fill happens to place those bars.
- TEST OR PRODUCT: litA (pp 0, 1, 3, with the title page) decides a slot for every string staff on every page, tenor-clef cello included. The two whole-movement records (`beethoven5-litolff-mvt1-whole-20261216-night`, pocket; `beethoven5-litolff-fullsize-mvt1-whole-20261220`, full size): 331 staves each, 0 undecided slots; full-size p5, p7 system 0 and p8 system 1 all decided (the shared Bassi staff takes the cello slot). NOT VERIFIED: no export was run on either whole record (both built at 57432a5ac, 12-20). The run that would settle it, NOT RUN: export only, from the saved full-size whole record on today's main, about 8-10 GB and 10-20 minutes.
- HOW BIG on the nine truth pages (staves with head boxes and no written note): full size p5 316 of his notes, p7 system 0 staves 5-8 44 (`unnamed_in_short_system`; scored "marked"), p8 system 1 staff 9 14 (`family_block_not_forced`) = 374; Brahms 0 (its five such staves are tacet: neighbouring staves' heads cut into the bar, meter digits, key flats; his truth has whole-bar rests there, written right). 374 OF THE 396 "note missing alone" LOSSES ON FULL SIZE (94%) ARE THIS ONE CAUSE.
- HIDDEN AND MISSING ON STAVES THAT ARE WRITTEN: full size 64 (p1 2, p2 5, p3 5, p5 24, p7 2, p8 15, p9 11); Brahms 2.
- WHAT FOLLOWS: (1) the TEST -- gather and score the full-size truth batches with p0 beside them (or take the lineup from the whole-movement record); about 374 notes leave "note missing". (2) THE SCORER -- place an empty unread bar written for a held-out staff by the system it stands for. (3) Not proven needed: a string block wider than a condensed lineup (`_narrow_beyond_the_lineup` / `_place_in_family_block`), reach 0 until a whole-movement export shows a held-out staff. (4) FOR THE LEDGER: held-out red bars written into parts the system does not print; the held-out bars missing from the summary's red count.

## Probe BH (2026-12-22 night; Opus, read-only, eighteen minutes; Sean: *"Can we start the other sugggestions from the fable agent?"* -- the code read's UNCOUNTED DROPS; STAGED, replayed from the four saved results with a counter wrapped round each site at call time, nothing gathered, nothing under `tools/` changed; the probe's numbers, NOT re-run by the manager, who checked only that the pp 7, 8 and pp 2, 5, 9 files carry no `<time>` at all (0 and 0, against 17 in litA and 56 in Brahms) and that the named functions stand where it says; files `probe-BH/` in the manager's scratchpad, the site table `probe-BH/sites.txt`): NO READ NOTEHEAD OR REST LEAVES WITHOUT A REASON; THE LARGE "HIDDEN" SHARE ON FULL SIZE IS MARKS WRITTEN PLAIN IN THE WRONG PLACE, IN TWO TEST BATCHES THAT NEVER GOT THE METER

- CAUSE: EXPORT gives every notehead and rest box a reason and every box it places reaches the file (7,062 on the four records; 0 without a reason; 0 placed and lost). What a musician cannot see is (i) losses counted in the report and not marked in the file, and (ii) marks written plain in the wrong place, which the scorer files "unread, hidden". The largest of (ii) is the test again, the same root as Probe BG: the batches pp 7, 8 and pp 2, 5, 9 have no title page, so NO METER is in force on five of the seven full-size truth pages, and two EXPORT rules go silent -- the check that holds out a bar that does not add up (`_bar_holds_out`, `export.py:10469`, "no meter, no verdict") and the rule that puts the other player's whole rest in its own voice (`_own_voice_from_written_events`, `export.py:10419`). PROCESS LESSON: counted is not marked; and every rule or control that needs the meter, or fixtures, to speak goes quiet and reports clean.
- THE SITES. (a) counted AND marked: EXPORT `_place_notes` head refusals that `_dropped_head_may_be_a_note` accepts get a red "unread note" spot (`_file_dropped_heads`), only where no written box sits on the same ink (`owned_by_another_staff`, `duration_*`, `no_pitch`, `chord_value_undecided`, `unread:*`, `relocation_inside_owner_view`). (b) counted, NOT marked: every `not_a_notehead:*`, `not_a_rest:*`, `rest_*`, `mark_group_duplicate` and EVERY rest refusal (a rest is never spotted; marked only if the bar fails its sum, so never on a page with no meter); direction words whose bar is in no part (`cell_not_in_any_part`: Brahms 13, litA 6, litB 13, litC 14); wedges, articulations, fermatas (8 + 8), ornaments, dot roles not written; `unclaimed_classes` (arpeggiato 114 / 23 / 6 / 28); the GATHER word reader's abstentions (`no_ink`, `no_reading`, `not_in_lexicon`: on the record, three "unread text" marks in a file). (c) NEITHER: `_place_found_whole_rests` (`export.py:2246`) skips a found rest whose bar already has boxes; `_place_other_players_whole_rest` (`:2213`) skips a decided rest with no ink box or where a rest stands; `Q.STEM_SLASH` (GATHER `_observe_stem_slashes`) is read by two refusal rules only -- nothing writes or counts it as a tremolo; and the GATHER dedupes of the code read (`gather.py:1122`, `:1375`, `:1826`, `:16975`, `stem_end_heads.py:203`), copies by their own rule. The rest-class box renamed a black head (`stem_end_heads.py:205-208`) keeps its class on the row as `read_from`: recorded.
- COUNTED BOTH WAYS on the nine pages (the site's rule says what is dropped, his truth whether it was his): the found-rest skip dropped 658 rests, every one a copy of a rest already written; the rename read 2 heads, both his, both right. Class (b) reasons that lost a mark of his with nothing marking it: 31 -- `rest_duration_abstained` 9 (all 11 it dropped were his), `rest_is_a_duplicate_box` 5 of 106, `notehead_is_a_duplicate_box` 4 of 62, `mark_group_duplicate` 3 of 114, `rest_clipped_by_crop` 3 of 77, `stem_end_ink_disagrees` 3 of 4, one each `claimed_by:word`, `rest_stroke_into_a_head`, `rest_is_arc_ink`; about 40 more "maybe his" (17 `owned_by_another_staff`). `owned_by_another_staff` 729 and `claimed_by:barline` 309 are almost all copies or non-marks.
- HIDDEN LOSSES BY CAUSE (355 items, 289 marks, Probe BG's held-out staves left out): A. NO METER -- the resting player's whole rest written into the notes' voice, plain: 76 rests, plus 35 notes at a shifted beat (7 in bars that hold the rest; 28 shifted for causes not traced); the same bars hold 68 extra and 37 wrong-pitch items that ARE written. With the meter known (litA and Brahms) the same situation scores 17 + 8 right, 1 marked, 0 hidden. B. arcs: ties 32, slurs 8 (2.620 / 2.621, not re-traced). C. slashes 22: the stem-slash reader saw one in about 10 of these bars and nothing wrote it, read none in about 8; the dropping site not pinned. D. words 20: 11 the word reader found no ink, 8 read and refused by the lexicon (recorded, not marked), 1 misread. E. staccato 18, accents 9 (2.617). F. rests and notes refused at EXPORT, not marked (the 31 above). G. hairpins 9: 6 on Brahms p1 read and written with the opening REVERSED (a wrong reading, not a drop), 1 unbound, 2 never boxed. H. dynamics 10 (boxes exist, site not traced), fermatas 3, trills 3, rehearsal letters 2.
- CONTROLS THAT CANNOT FAIL: `export_coverage` (`check.py:225-231`) reports a clean 0 with no fixtures on disk; `direction_balance` is an identity (decided minus written) and goes negative where copies outnumber losses (Brahms -14 while 13 decided words reach no part); `_bar_holds_out` checks no bar where no meter is in force; `slash_tremolo_balance` counts only tremolos tied to a detector box and never sees the stem-slash reads; `wedge_balance` on litA has 0 rows; `possibly_unread_mark` 0 bars on all four records (whether it can fire NOT checked).
- RANKED BY CAUSE: (1) NO METER IN FORCE, about 111 hidden items and 105 written-wrong items in the same bars -- *"a whole rest is that player's whole bar; if notes stand in the same bar, the rest is the other player's"*, never summed in a voice with notes, never a rest created where none was read (the musician's sentence is the PROBE'S, not Sean's). First the TEST, not a lane: the batches scored with the meter carried from the title page (the re-read Sean said yes to tonight does this). A lane follows only if a whole-movement export still shows it (EXPORT `_own_voice_from_written_events` needs the meter, a chord in the bar and the other notes filling it; a whole rest sharing a voice with notes is wrong in ANY meter, so the check need not wait for one). (2) arcs refused with no mark, 40: 2.620 / 2.621. (3) words recorded as abstentions and never marked, 20: a lane would write them as red "unread text" and would likely fail "invents 0" (Brahms alone has 103 lexicon refusals, mostly "--" and ">"). Under about five marks on nine pages, not lanes: the rename, rehearsal letters, trills, fermatas, each single EXPORT reason. Next in size and not sized as lanes: the never-marked rest refusals (about 19) and the slashes (22).
- NOT READ / NOT COUNTED: the GATHER dedupe sites act on candidates the record does not keep (one page gather with a counter on each would count them; not gathered); why the 28 other notes shifted; the dynamics; which site drops the seen slashes; ADJUDICATE / EVALUATE / INFER discards; no whole-movement export run. PROOF OF REACH: nothing passes as it stands.

## 2.621, the landing (2026-12-22 night; Sonnet landing agent; MANAGER verified on main 95b5a1cd3: the lane d90007714 an ancestor, `arc_seen_not_joined.enabled()` True unset and False for `0`, empty, `false`, `no`, `off`, the lane's two test files and the flow-map test 39 passed, check TOTAL 244, the ROADMAP row once with LANDED)

- LANDED ON, merge c5d89db84: `OMR_ARC_SEEN_NOT_JOINED_DRAWN` default ON (deny-list), the build and its checker commit together. `export.py` is the only caller and goes through `enabled()`.
- THE GATE, as it ran: fast tier on the merged tree 14,503 passed / 1 FAILED -- `test_flow_map_2_331`, `docs/data-flow.md` gone stale; the landing regenerated it and that test file then passed (16). The whole tier was NOT re-run after the regeneration (a generated doc; no code changed). The ROADMAP row's "0 failed" is the state after that fix.
- WHAT MOVED (the lane's replays, round 2 above): notes 0; 57 blue curves on the nine truth pages (Brahms 16, full size pp 1, 3 24, pp 7, 8 3, pp 2, 5, 9 14); on his slur 18, his tie 12, one note off 10, beside a slur already right 6, further 2, none of his 7; every one blue. Slur and tie counts are not comparable across this commit (the checker scores a blue curve as marked).

## Probe BI (2026-12-22 night; Opus, read-only, 55 minutes, one small gather run twice -- as main stands and with every December switch at 0; Sean: *"Can we start the other sugggestions from the fable agent?"* -- the code read's THIRD PUBLISHER'S PAGE; the third held-out check after 2.101 and 2.471; STAGED, whole pipeline, main 9af676242 (2.622 in, 2.621 not yet); there is NO TRUTH for these pages: who says it is right is the print by the PROBE'S LOOK, not Sean's; the manager looked at the one sheet and checked the question against page-facts; records and scripts `probe-BI/` in the manager's scratchpad; sheet `out/print/probe-BI/novello_p5_print_and_ours.png`): Novello, Dvorak 8, first movement, pdf pp 4, 5, 8 -- THE DECEMBER READERS ARE RIGHT WHERE THEY FIRE AND BARELY FIRE; WHAT BREAKS IS THE STAFF HEADER, AND IT BREAKS PLAIN

- CAUSE: the clef and the key at the start of a line are decided without their ink having been read -- the bassoons' printed tenor clef is decided bass from the instrument's name (`no_clef_mark_read`, `adjudicators/clef.py:198`, `:992`), INFER `fill_clef_gap` then counts that name-only guess as a witness on the next page; three staves that print no key get one (`fitted_no_markers`, `header.py:769-780`). Of 60 bassoon notes on pp 4-5, 21 are written PLAIN at the wrong pitch (the clef itself is blue since 2.481; the notes under it are not: 2.481 counted that and did not build it). PROCESS LESSON: none of December's readers had a case to work on here -- they were built on Breitkopf's shattered and Litolff's merged ink; the failure a third publisher shows is upstream of all of them, so a third publisher's page is the check that says where the next lane is.
- THE PAGES: imslp405841 (Novello, engraved 1892), 600 dpi, staff space 31 px (full size: Litolff full size 30.5, Breitkopf 27.5, Simrock 24, Jurgenson about 34). p4 the movement's first page (names the line-up; 2.471's page), p5 (2.471's), p8 dense tutti. Simrock not used: its pp 5-10 are detector training data. Replay of the record through ADJUDICATE..EXPORT byte-identical to the gather's own file.
- STRUCTURE GENERALIZED (against 2.471 on pp 4-5): 3 systems, 51 staves, 17 parts named, none held out; bars 7 / 8 / 5 right on the print; meter C read on all 3 systems (2.471: 0 of 4); clef read 49, guessed 2 (2.471: read 20 of 68); key read 34, guessed 12, abstained 5 (2.471: read 7, guessed 57); unread bars 17 (39); pitched notes on the same pages 306 (275).
- DECEMBER'S READERS (fired / right on the print by the probe's look / wrong): 2.616 page sizes filed on 3 of 3 pages; 2.614 78 heads decided, 61 abstained, 12 of 12 sampled right; 2.610 82 finds, no pitch changed; 2.615 0 fires (230 checks said no flag; 12 refusals looked at, all right); 2.622 1 decided (the flat on the high Contrabass note, p5 bar 11; binding right), 6 abstained; 2.608 1 (a Bassoon slur's open end); 2.612, 2.613 0 (every bar's place and every claimed area identical between the two gathers). Against all switches off the exported file differs in 2 bars, both blue (Bassoon bar 4 two more notes, Contrabass bar 11 A -> A flat); blue 202 -> 208.
- THE EXPORT'S OWN COUNTS (3 pages): 558 pitched notes, 264 rests; 208 blue (top rules `fill_clef_gap` 48, `bar_sum_wrong_after_claimed_gap` 41, onset from a partial bar 38, `accidental_family` 28); 38 red bars (p8 17: short 17, long 9, mixed 2, a value undecided 4); 17 unread bars; 389 notes not written (too narrow 82, 76 of them p8 -- 16 looked at, almost all the bumps of trill wavy lines, right refusals; owned by another staff 48; a barline's claim 43); 406 arcs not written (214 staff-line ink); 56 far-head pitches blue because their ledger lines were not read (the Trumpet chord bottoms on p8, two ledger lines below the staff, among them); LilyPond 0 bar-check failures, 2 unterminated ties.
- A NEW WRONG RULE: 6 whole notes refused `on_a_read_meter` (`notehead_precision.py:1253-1312`, its stacked-column / stacked-pair test) -- all six real hollow heads standing after a flat or sharp; two unread bars hang on one.
- SIZES (spaces): Novello black head 1.21-1.27 wide x 1.29-1.33 tall (the narrowest of the three; Litolff full size 1.37-1.41 x 1.30-1.37; Breitkopf 1.34-1.47 x 1.18-1.22), half head 1.43-1.45 x 1.34-1.40, whole note 1.94 x 1.43, staff line 0.26-0.29 (the thickest; Breitkopf 0.19-0.26). FIXED NUMBERS OUTSIDE THIS PAGE: whole-note width 1.94 over `head_ink.MAX_WIDTH_SPACES` 1.75 (`head_ink.py:55`) and the stroke map's `HEAD_WIDTH_CAP` 1.75; black-head height's 95th percentile 1.35-1.37 on `head_extent.MAX_INK_HEIGHT_SPACES` 1.35 (`head_extent.py:28`); line-thickness fallbacks 0.09 and 0.12 against a real 0.26-0.29; `TOO_NARROW_MIN_SPACES` 1.0 on the BOX against black ink 1.21-1.27 wide.
- RANKED BY CAUSE: (1) THE CLEF IS NOT READ FROM ITS INK AND IS DECIDED FROM THE INSTRUMENT'S NAME -- every Bassoon note on pp 4-5 (60, 21 plain and wrong), 48 `fill_clef_gap` blue marks; not in the ledger for Litolff or Breitkopf; found on Novello before (2.478 -> 2.479 the cell grid, 2.481 the blue clef). Page-facts already rules it: *"Clef blue from instrument name"* (Sean 2026-12-13), "it stays a guess wherever it is carried" -- the NOTES under it are the part not built. (2) A KEY DECIDED ON A STAFF THAT PRINTS NONE -- Horns in F p4 one flat, Trumpets p4 three flats, Trumpets p8 two sharps written as a PLAIN key change to D major at bar 16; no pitch harmed on these pages only because those staves rest or play G and E; the mechanism 2.556 called M3 (no markers at all), still open. (3) BARS THAT DO NOT ADD UP (38 red, 41 guessed after a claimed gap) -- NOT TRACED; the whole-note refusal above is one cause found; the 56 far heads without read ledger lines are a separate loss of the same order.
- NOT VERIFIED: 2.621 (not on that main); missed fires of 2.622 and 2.608; the cause of most red bars; the Contrabass A flat's pitch; anything by Sean's eye.
- THE PROBE'S QUESTION ("when a part's opening clef can't be read, write its notes unread rather than in the instrument's usual clef?") IS ALREADY ANSWERED for the clef (blue, written, 2026-12-13); what is open is ours: whether the notes under a guessed clef are blue too -- put to Sean tonight.

## Probe BJ (2026-12-22 night; Opus, read-only, twenty minutes; Sean: *"I think we can look at the trem slashes and see try to find out why we are dropping them. That may be small now, but that could be a big thing later on is it that we are reading them but not reprinting them or do we not see them?"*; STAGED, from the saved files and records and a dry run of the finder outside the pipeline, nothing gathered; the probe's numbers, NOT re-run by the manager, who checked the five fixed limits in the code, counted `<tremolo>` in the four saved files (19 / 7 / 0 / 23) and looked at the sheet; files `probe-BJ/` in the manager's scratchpad; sheet `out/print/probe-BJ/sheet.png` with `sheet_key.json`): SLASHES ARE LOST WHERE THE PAGE IS READ, NEVER WHERE THE FILE IS WRITTEN

- CAUSE: every slash the page reader claimed and ADJUDICATE bound to its note reached the file -- 33 of 33, none dropped at EXPORT, none written where his truth has none, none with a wrong count. The losses are inside the GATHER page finder (`page_tremolo.read_page` on `gather.py`'s stem-slash tracker): its fixed shape limits, measured on pocket Litolff and Brahms pp 0-1, turn real full-size slashes away by a hair, and an f, an ff or a detector beam BOX lying on a slash takes it by box overlap. PROCESS LESSON: a second reader that can only refuse is a witness nobody counts (`Q.STEM_SLASH` saw five of the lost slashes and nothing writes what it sees); and a limit sized on one printing sits at the edge of the next printing's marks (CLAUDE.md rule 7).
- SEAN'S ANSWER, printed slashed stems of his truth (a chord on one stem is one): 61. RIGHT 32 (Breitkopf 3 of 4, full size 29 of 57). NEVER SEEN 6 (all full size). SEEN AND THROWN AWAY BEFORE WRITING 8 (Breitkopf 1, at ADJUDICATE; full size 7, all at GATHER). WRITTEN WRONG 0. LOST WITH ITS NOTE 1. THE TEST BATCH 14 (13 on the string staves held out on p5 system 1, where the page reader did claim most; Bassoon 159 written but at a wrong beat for want of a meter). On the 43 full-size slashes the test does not spoil: 13 lost at GATHER, 30%.
- EACH LOST STEM: Breitkopf Timpani 21 -- claimed, then `count_not_told` at ADJUDICATE (`tremolo_note.py:176`): unread ink at the slash's top edge (the probe's look: the dots of the dotted line). Full size, NEVER SEEN: p2 Timpani 52 `not_straight` 0.341 against 0.15 (traced into the ff; `gather.py:7808`); p5 Bassoon 163 and p9 Cello 277 `not_at_an_angle` 11.4 degrees against 12 (`:7806`); p9 Cello 281 `one_sided`, reach 0.261 of a space against 0.35 (`:7804`); p9 Viola 289, 290 `one_sided`, the tracker gives up at the stem (`:7656`). SEEN, NOT WRITTEN: p2 Cello 53 slash shape passed, refused for enclosed paper 0.11 against 0.10 (`page_tremolo.py:331`); p9 Timpani 296 passed, refused because two `dynamicF` boxes cover 0.54 of it (cut 0.5; `page_tremolo.py:322`); p5 Timpani 168 a `dynamicF` box covers 0.83; p5 Bassoon 165 a detector `beam` box covers 0.87; p9 Violin 289, Cello 279 (the stroke map cut the stem to a piece with no crossing on it), Cello 291 (reach 0.294) seen ONLY by `Q.STEM_SLASH`. LOST WITH ITS NOTE: p9 Viola 294, the unclaimed ink is the rim of the chord's unread F3 head.
- THE RIGHT ONES, all 32 traced: angle 15.4-31.8 degrees, reach at least 0.455 of a space, paper at most 0.08, thickness 20-22 px on full size (2.5-3.6 staff lines), 15-17.5 px on Brahms.
- THE LIKENESS (the probe's look; the manager's look at the sheet agrees): the never-seen ones print exactly like the seen ones -- a short thick bar across the stem of a half note, usually at the top staff line. Of the 13 lost at GATHER, 8 fail one ruler test by a hair or a tracking stop (a touch flatter, a touch shorter on one side, a clump where slash meets stem), 4 lose their ink to another mark printed on them (f / ff three times, a beam box once), 1 has its stem cut by the stroke map.
- THE TWO READERS, on the testable truth bars: both saw the slash 26 bars; the page finder only 9 (all real); `Q.STEM_SLASH` only 7 (5 real, all in the list above; 2 not). Recall on his slashes: page finder 35 of 48, per-bar reader 31 of 48. False: the page finder 3 claims, all stopped `no_head_on_its_stem` (`tremolo_note.py:164`), nothing written; the per-bar reader 5 passes (not crop-checked). Two readers by history (2.71 first, 2.276 built on its finder); nothing written depends on the second except two refusal rules; `slash_tremolo_balance` never sees it.
- FIXED NUMBERS BESIDE THE LOST CASES (manager confirmed the constants): `STEM_SLASH_MIN_ANGLE_DEG` 12.0 (lost at 11.4 twice); `STEM_SLASH_MIN_REACH_SPACES` 0.35 (0.261, 0.294); `PAPER_MIN_SP2` 0.10 (0.11); `HELD_SHARE_MIN` 0.5 BY BOX (0.54, 0.83, 0.87); `STEM_SLASH_MAX_RESIDUAL_SPACES` 0.15 (0.341). No rule compares a slash with the page's own slashes; 2.616's page sizes file heads and staff lines, not slashes.
- PROOF OF REACH: NOT MET. (1) counted both ways by the finder's own tests, yes. (2) MISSING: no sentence in a musician's words separates the lost from the seen -- the sheet (six never seen: tiles 1, 3, 5, 7, 9, 11; six seen: 2, 4, 6, 8, 10, 12; print only, a thin box on each slash) is for Sean's "what makes these the same mark?". (3) FAILS as tried: the angle cut at 10 degrees gains 2 and invents 3; reach at 0.25 gains 1, invents 13; paper at 0.15 gains 1, invents 1; reading the ink instead of other marks' boxes (`HELD_SHARE_MIN` off) gains 2, invents 0 on these pages -- but that test was built from Sean's round-3 tiles of a real beam and p's taken as slashes; all four together gain 5 and invent 30 (invented = a finder pass on a truth bar with no slash of his, before ADJUDICATE). Moving a cut is not the rule.
- FOR LATER: on a tremolo-heavy movement the "f or ff printed on the slash" class grows with every timpani and string entry; on Breitkopf the count class grows (2.458: two-slash stems claimed once).
- NOT VERIFIED: the per-bar reader's 5 false reads; why the tracker stops at the stem on Violin / Viola 289-290 (a longer skip does not fix it); the finder was re-run on pages prepared without the master cell map (its counts matched the record).

## 2.611, the build (2026-12-22 night; Sonnet lane, one round, an hour; Sean: *"Yes start"*; STAGED EXPORT; branch `lane-2.611` cfd5b07c6 off main 0e630b85f, switch `OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR` OFF, allow-list; MANAGER checked: the branch and its six files, the switch's default, switch unset byte-identical to the lane's own baseline on all four records, the exact file differences with it ON -- Brahms 7 lines, litA 2, litB 0, litC 1 -- and the compare rows below; files `l2611/` in the manager's scratchpad): a tie carries its accidental inside the bar too, and a chain of ties is carried link by link

- CAUSE: the carry in `_record_tie_spans` ran only across a barline, so a note whose pitch had itself arrived through a tie met a same-bar tie with nothing to carry and the tie was dropped `tie_spelling_differs`; and the pairs were taken in the record's own order, so a chain carried only when that order happened to be time order. PROCESS LESSON: counting "inside a bar" at call time misses the case -- Violin 69 beat 0 becomes the first note of an inside-bar tie only after the barline carry has run in the same call; the dry run had to simulate the chain.
- DRY RUN IN CODE, before any change: pairs that would carry -- Brahms 44, litA 12, litB 11, litC 25; INSIDE ONE BAR 1 (Brahms p4 Violin, his bar 69 beats 0 -> 1.5), full size 0. What full size shows instead is chains over barlines where today's order fails.
- BUILT: `tie_carry_within_bar_enabled()` (`export.py` about :4874; rides `OMR_TIE_CARRIES_ACCIDENTAL`); `sm != tm` -> `(sm != tm or within_bar)`; `_tie_pairs_in_chain_order` runs each pair after the pair that ends at its start (by chain depth, a cycle guard), used only with the switch on. The carried note is written as the cross-barline carry writes it: the first note's pitch, plain; its own reading kept as `pitch_before_tie_carry`; undone where no link is written; a guessed first note carries its guess and stays blue. Counters `tie_carries_the_accidental_within_a_bar`, `tie_carry_within_a_bar_undone_not_written`. Test `test_tie_carry_within_bar_2611.py` (11; the real Violin 68-69 chain cut from the Brahms record; fails with the switch off; a tied-to note printing its own sign untouched, no decided tie untouched, the first note never changed, either order of pairs). INK OR BOX: neither -- the carried pitch is the first note's own, already read; connected, not read again.
- WHAT MOVED (OFF -> ON on the lane's re-export of the saved results): Brahms p4 pitch 1 wrong -> right and tie 1 wrong -> right (both were plain and wrong: hidden); full size p3 pitch 2 wrong -> right (1 plain, 1 blue and staying blue), tie 1 unwritten -> right; p9 pitch 1 wrong -> right (Flute, F sharp 6, was plain and wrong). Brahms p1, full size pp 1, 2, 5, 7, 8: nothing. RIGHT -> WRONG 0 on every page.
- THE ONE ROW THE CHECK FAILS ON, AND THE MANAGER'S RULING (ours): p9 Flute bar 298 beat 0, tie, "unwritten -> wrong, plain". The file's whole difference on pp 2, 5, 9 is ONE line -- an `<alter>1</alter>` added on that note; no tie is written or removed. His truth has a tie STARTING at that note; our file had none before and has none now; with the pitch wrong the checker did not score the tie, with the pitch right it does. The lane wrote nothing wrong: a loss that was already there is now counted. It goes to the ledger (a tie start missing at Flute 298, not traced) and does not hold the landing.
- JUDGED right -> wrong 0 (EXPORT only; both arms hold the same record: Brahms 77 right / 9 wrong both arms). FAST TIER both arms 14,505 passed / 2 failed -- both the lane's own bookkeeping (counters not registered; `docs/data-flow.md` stale), fixed, those files re-run 40 passed, the whole tier NOT re-run (the landing's gate). Check TOTAL 244.
- NOT VERIFIED: the guessed-first-note path on a real inside-bar case; why the tie start at Flute 298 is missing.

## Probe BK (2026-12-22 night; Opus, read-only, fourteen minutes; Sean: *"Yes look at why we lost that clef"*; STAGED GATHER, the clef readers replayed at call time on the page raster, nothing gathered; the probe's numbers, NOT re-run by the manager, who confirmed the fixed limits in the code and looked at the bassoon clef's crop; files `probe-BK/` in the manager's scratchpad; crops `out/print/probe-BK/`): why Novello's printed tenor clef is not read -- THE BOWL TEST DOES NOT MEASURE THE BOWLS; ON A PAGE WITH THICK STAFF LINES IT COUNTS THE STAFF LINES

- CAUSE: the C clef's bowl test (`clef_pagewide.py`, `c_bars`) asks what share of a fixed box 2.2 spaces right of the thick upright is ink, after clearing only 0.08 of a space either side of each staff line (`BOWL_LINE_HALF_SPACES`; 2-3 px). Novello's lines are 7-9 px thick (0.26-0.29 of a space), so a third to over a half of what it counts is leftover staff line; whether a clef reads hangs on a pixel or two of line thickness, not on its bowls. PROCESS LESSON: a cut can pass for the wrong reason -- Novello's five "read" alto clefs passed on staff-line ink, so nothing ever showed the test was blind; a control is run where it fails, here on a publisher whose lines are thick and whose bowls are thin strokes.
- THE CLEF ON THE PRINT (the probe's look; the manager's look at the crop agrees): Novello draws its C clef as a THIN upright, then a THICK one to its right, and two thin hooked bowls springing from the thick one.
- THE LIST, Novello pp 4, 5, 8, every printed C clef at a line's start: p4 Fagotti tenor -- `no_bowls` (fill 0.244 / 0.252 against `C_BOWL_MIN_FILL` 0.3), then `no_clef_shape`; decided bass from the name; notes wrong. p5 Fagotti tenor -- `no_bowls` (0.314 / 0.297); INFER fills bass; wrong. p5 trombone alto -- `no_bowls` (0.295 / 0.278), the detector's `clefCAlto` box refused; INFER fills alto from pp 4 and 8, right by carry. Five altos read from their ink (p5 staff 14 at 0.316 in the record and 0.273 in the replay: on the cut). p8 Fagotti prints a bass clef, read right.
- THE TRACE OF THE BASSOON CLEF: not the cell grid (2.479 holds: the opening rule is claimed as cell 0's barline, the clef starts outside it) and nothing claims its ink first. The thin left upright: `bar_too_thin` (0.286 against `C_BAR_MIN_WIDTH_SPACES` 0.45). The thick right upright, strict path: `no_bowls` (`clef_pagewide.py:1075`). By-ink path (bowl floor 0.2, which the bowls pass): `one_upright_only` (`:1113`) -- the twin upright is looked for only to the RIGHT of the thick one, and Novello prints the thin one on the LEFT. The header fallback (`read_header_ink`, `c_uprights`): asks each column to be ink over 85% of the staff's top-to-bottom height; a tenor clef stands a space higher, so 0.254 against 0.30 on p4 and 0.0 on p5 -- the one test tied to which line the clef stands on. Naming alto or tenor (`name_c_bar`) is right on both bassoons once a clef is accepted.
- BOWL FILL WITH THE PAGE'S OWN LINE ROWS CLEARED: Novello, all eight, read and lost alike, 0.14-0.23 (the reader's own figure: read 0.33-0.43, lost 0.24-0.32); Litolff full size 0.22-0.35; Breitkopf 0.38-0.45. On Novello the difference between read and lost is staff line.
- BOTH WAYS, line-start C clefs by the reader's own verdict: Novello tenor 0 of 2, alto 5 of 6. Breitkopf pp 0, 1, 4: 6 of 6; whole movement (20261220-night) 69 read (52 alto, 17 tenor), one viola (16/1/11) decided treble, NOT checked on the print. Litolff full size, page records 19 read, 1 not (7/0/7, `f_never_on_c_uprights`); whole movement (20261220) 38 read (27 alto, 11 tenor); not read and alto on the print: 4/0/7 and 7/0/7 (filled alto, right by carry) and 15/1/9 (decided bass from the name: WRONG); Litolff's lost altos fail on the uprights test, before the bowls (not traced further).
- THE NAME AS A WITNESS: `W_INSTRUMENT` 1.0 equals `MARGIN_FLOOR` 1.0 (`adjudicators/clef.py:70`, `:85`), so the name alone clears the floor (GUESSED, blue since 2.481). INFER `fill_clef_gap` (`inferences.py:1285`, the vote about `:1158-1192`) tallies every decided clef of the part's other systems and does not set a name-only guess apart from a reading: the p5 bassoon fill rested on p4's name-only guess and p8's real bass clef; right 0 of 1. Name-only rulings / fills: Novello 1 / 2, Breitkopf whole 3 / 0, Litolff full-size whole 8 / 8 (the fills not broken down by what they rest on). Page-facts: "it stays a guess wherever it is carried" -- a guess counted as a witness is that rule broken; for the ledger.
- DRY RUN outside the pipeline (`probe-BK/dry.py`; the 0.3 box-fill floor replaced by: each bowl is the clef's OWN ink, joined to its uprights, reaching right of them, the staff line cut at this page's own line thickness measured at the clef; reach floor 0.5 of a space, every real bowl measuring 1.52-2.2): READS 5 more -- Novello p4 and p5 bassoon tenor, p5 trombone and p5 viola alto, Litolff full size 15/1/9 alto, all right on the print; CHANGES 0 right (one Litolff tenor changes only its witness); INVENTS 0 over 328 line starts (no treble or bass reading changed, nothing non-C became C). LIMITS: the never side is not measured (no non-clef reached the bowl test on these pages); on Breitkopf the reach saturates at the window's edge; 0.5 is a new number; the twin-only-on-the-right test and the tenor's `c_uprights` test have the same cause and were not changed; only `read_header_ink` was replayed, not the gather's own C pass.
- PROOF OF REACH: (1) yes -- a C clef whose bowls are thin strokes, refused by the box fill: Novello 3 lost / 5 right (passing on line ink), Litolff full size 1 lost at the bowl test / 38 right, Breitkopf 0 / 69. (2) MISSING -- the rule in a musician's words is the probe's, not Sean's: put to him tonight. (3) reads 5, changes 0 right, invents 0, with the never side unmeasured. SIZE: about 5 line starts on these records; on Novello pp 4-5 the 60 bassoon notes under them.
- NOT VERIFIED: Brahms 16/1/11 and Litolff 15/0/9 on the print; Mozart and Tchaikovsky on today's tree (their records predate 2.554's landing); anything by Sean's eye.

## 2.611, the landing (2026-12-22 night; Sonnet landing agent; MANAGER verified on main fb3a29356: the lane cfd5b07c6 an ancestor, `tie_carry_within_bar_enabled()` True unset and False for `0`, empty, `false`, `no`, `off`, the lane's test file passing, the ROADMAP row once with LANDED)

- LANDED ON, merge 23e39e424: `OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR` default ON (deny-list; still rides `OMR_TIE_CARRIES_ACCIDENTAL`). Only the lane's own test file changed on the new default.
- THE GATE, as it ran: fast tier on the merged tree 14,514 passed / 1 FAILED -- `test_flow_map_2_331`, the generated `docs/data-flow.md`. THE CAUSE IS THE GENERATOR, NOT THE LANE: the page's `printed_bar_number` lines differ by whether the OCR environment (`.venv-surya`) is reachable from the tree that builds it. The lane built its page in a tree without that link; every normally set-up worktree has it (`docs/running.md` section 1), so the committed page was stale for every later fast tier. The manager rebuilt the page in a set-up tree (three lines back to what main held before) and committed it; `flow_map --check` passes. FOR THE LEDGER (a control that fails by where it is run): the page should not depend on the machine's environment. Check TOTAL 244.
- WHAT MOVED (the lane's replays, re-checked by the manager on the files): Brahms p4 pitch 1 and tie 1 wrong -> right (both were plain and wrong); full size p3 pitch 2 wrong -> right, tie 1 unwritten -> right; p9 pitch 1 wrong -> right; right -> wrong 0. One older loss is now counted: no tie starts at full size p9 Flute 298 (not traced).

## Probe BL (2026-12-22 night; Opus, read-only, 35 minutes; the DRY RUN of Sean's slash rule of tonight -- *"a rectangular shape with some sort of slant on both sides, of the stem ... not connected to any other stems and any other shapes that are rounded or look different than that are not a part of the slash"*; STAGED GATHER, run outside the pipeline on the page rasters; the probe's numbers, NOT re-run by the manager, who looked at the sheet of misses; scripts, results by version `v1/`..`v4/` and crops in `probe-BL/` of the manager's scratchpad): THE SHAPE RULE READS 10 OF THE 14 LOST SLASHES AND DOES NOT PASS THE GATE -- WHAT IS LEFT IS HOW THE STEM IS READ WHERE THE SLASH CROSSES IT

- CAUSE: the remaining losses are not in the tests of a candidate's shape; they are at the STEM. Wherever other ink meets the slash at the stem -- an f's upright, a second slash stacked on the first, a stem the stroke map has cut, a stem whose measured width swells at the crossing -- the stem's width and the rows where the bar meets it are wrong, and no shape test can then see one bar. PROCESS LESSON: reading the stem and reading the slash are one decision; and the rule was revised three times after seeing results, so these numbers are a search, not a clean control (the probe's own words).
- THE RULE AS WRITTEN BEFORE RUNNING: a straight-edged bar across ONE stem with ink on both sides -- (T1) it meets the stem on matching rows on both sides; (T2) both long edges straight and parallel, its thickness kept along its length, slanted and not upright; (T3) each end stops in paper before another stem; (T4) a column where the ink is taller than the bar (a letter, a rim, a dot) is set aside by ink, never by another mark's box, and the bar is followed through it only where its own band stays filled. Never a fixed angle, a fixed reach or another mark's box. CHANGED AFTER RESULTS: "the stem carries on above and below" dropped (Breitkopf prints Timpani 22's slash at the stem's tip); each side needs one stem-width of bar and "thick" is two staff lines; the stem at least 2.5 spaces long and the slash never at the stem's head end; v4 takes the stem width from the page's median stem.
- THE THREE NUMBERS (reads of the 14 lost / changes among the 32 right / invents on stems with no slash of his; the harness reproduces Probe BJ's baseline with today's finder): v1 as written 5 / 14 / 0; v2 11 / 1 / 7 (four eighth or quarter rests whose diagonal stroke passed for a stem, three stems carrying a second); v3, the best, 10 / 1 / 2; v4 11 / 1 / 24. v3's one changed: Brahms Viola 69 (the bar's left tip runs into ink beside another upright). v3's two inventions: full size p8 system 0 staff 1 cell 3, two black heads either side of a stem; Brahms p0 system 0 staff 4 cell 1, which today's finder passes too (2.458 recorded it false). The test-batch 14: v3 reads 11, today's finder 9. Brahms p0 against his 16 boxes: 15, the same 15 as today.
- STACKED SLASHES ARE WORSE: Brahms p11 (no truth) -- today's finder reads 45 stems, v3 34; of the 29 stems where today reads two slashes v3 reads two on 15, one on 7, none on 7. Novello p8 (no truth; the probe's look) -- today claims 4 stems, all real half-note tremolos of two or three stacked slashes; v3 reads 1. Where two slashes meet the stem with no paper between them their joined ink is one tall bar.
- STILL MISSED BY v3, all at the stem: Timpani 52 (the ff's upright runs through the bar beside the stem; the tracker follows the letter); Timpani 168 (v2 followed the bar through the f; v3 loses it because the f's blob at the stem's top reads as a head end); Cello 279 (the stroke map cuts the stem round the slash); Cello 291 (the stem's measured width swells to 16 px at the crossing; v4 reads it).
- WHAT SEAN'S SENTENCE DID SETTLE: following the bar's own band through taller ink read Timpani 296 (through an ff) and Timpani 168 in v2; Bassoon 165 (the detector's beam box) is a plain rectangle once no box is consulted; Brahms Timpani 21 is read at GATHER with the dots set aside as taller columns (its `count_not_told` refusal at ADJUDICATE is a separate rule, not tested).
- GATE: NOT MET (changes 1, invents 2; revised after results; loses stacked slashes). MISSING: the stem's own width and the rows where bars meet it, read from the page so that stacked bars and an f's upright separate AT the stem -- a probe of its own, counted both ways, before any shape rule is judged again. NOT CLOSED (Sean 2026-12-21: a true page fact is not dead on one test): his rule reads ten of fourteen that the fixed cuts refuse.
- IF IT EVER HOLDS, a lane would change: GATHER `page_tremolo.read_page` and `gather.stem_slashes` (the fixed angle, reach and residual cuts -> the rectangle tests), drop `HELD_SHARE_MIN` and the enclosed-paper cut, keep `_slash_runs_into_a_stem`, `head_end_verdict` (for round ink only) and a stem-length floor; first `_stem_core`; `Q.STEM_SLASH` calls the same test or is retired (the two readers disagreed on 16 bars).
- NOT VERIFIED: p11 and Novello by anyone's eye but the probe's; a test of a letter's curved thin-to-thick strokes against the bar's straight edges; whether v3's head-end test refuses real slashes off the truth pages.

## The full-size truth pages re-read with the title page (2026-12-22 night; Sonnet run agent, two page gathers of 73 and 43 minutes, peak 10-11 GB; Sean: *"Yes"* to "re-read the full-size truth pages with the title page beside them, so the strings are in?"; STAGED whole pipeline, main 95b5a1cd3 -- 2.622 and 2.621 in, 2.611 not; MANAGER re-counted the pitch table from the score files, read the part names in the three new files, and traced the six ties below; files `fs-title-1222/` in the manager's scratchpad with a `README.txt`): THE STRINGS ARE IN -- 414 MORE PITCHES RIGHT, AND THE HIDDEN UNREAD FALL FROM 394 TO 18

- WHAT WAS RUN: pp 0, 2, 5, 9 and pp 0, 7, 8 gathered fresh (`f0259.*`, `f078.*`: gathered record, `.result.pkl`, `.musicxml`, `.mini-record.json`, `.symbols.json`, `.report.json`); pp 1, 3 NOT gathered -- re-adjudicated from the 12-21 saved gather (`litA.on.*`), see the last bullet.
- THE LINE-UP: every new file names its parts Flute, Oboe, Clarinet, Bassoon, Horn, Trumpet, Timpani, Violin, Violin, Viola, Cello, Contrabass (the old pp 2, 5, 9 and 7, 8 files had `Staff p..` parts). Staves held out 0 (`held_out_marked` empty); staves with head boxes and no written note: 15 -> 0 (ten on p5, four on p7 system 0, one on p8 system 1).
- PITCHES of his truth, right / wrong / unread (of the unread, hidden), old -> new: p1 502 / 21 / 8 (2) -> 501 / 22 / 8 (2); p2 355 / 25 / 10 (5) -> 366 / 17 / 7 (2); p3 659 / 34 / 19 (5) -> the same; p5 238 / 28 / 342 (340) -> 567 / 27 / 14 (4); p7 415 / 33 / 47 (2) -> 468 / 24 / 3 (0); p8 410 / 14 / 31 (29) -> 429 / 13 / 13 (1); p9 589 / 31 / 20 (11) -> 592 / 28 / 20 (4). ALL SEVEN: right 3,168 -> 3,582 of 3,831; wrong 186 -> 165; unread 477 -> 84; hidden unread 394 -> 18.
- THE METER: the old files had 121 (p2), 44 (p5), 125 (p7), 107 (p8) and 63 (p9) wrong rests, almost all hidden; with the meter from the title page they are right (Probe BH's cause A).
- NEW ROWS ON THE STAVES NOW WRITTEN (two things changed at once on pp 2, 5, 7, 8, 9 -- the line-up and meter, and what landed since 12-21 -- and they are NOT separated; every right -> wrong row of the compare was read by the manager; they are losses on bars that were not written before, for the ledger's next count, not regressions of a landing): p5 strings -- Violin 168 six pitches A / F sharp written A flat / F (blue) and Violin 170 A written A flat PLAIN; extra staccatos Violin 146, 158, Cello 145, Viola 158; an extra p Violin 166; extra slurs Violin 148, 160; an extra note Cello 169; ties Violin 156, 157. p7 strings -- dynamics p written mp or pp (Violin 216, 220, Viola 220), pitches Violin 218 C sharp as C, 206 D flat as D, 224 A as B (plain), Viola 212 G flat as G (blue), extra p's at bar 218. p8 -- Timpani 252 an extra D, Cello 262 the word `bassi`, Flute 250 F as A flat (blue). p9 -- Bassoon 278. p2 -- Bassoons 79 a slur starting on another note (plain), Horns 49 an extra slur, Horns 59 a right note gone unread in a marked bar.
- PP 1 AND 3 ARE NOT YET ON THE NEW TREE, AND THE "SIX TIES RIGHT -> WRONG" THERE ARE THE RUN'S FAULT, NOT A LANDING'S (manager's trace): the run re-adjudicated the 12-21 saved gather with a plain replay; that gather predates 2.614, whose half-note read is a GATHER step, so its rows are absent (the old baseline had them added by 2.614's own replay script). Shown by: the old file re-EXPORTED on today's main (2.621 and 2.622 in) scores identical to the old on pp 1 and 3 -- ties and pitches 0 moved; the six ties (p1 Flutes, Clarinets, Horns bar 23; p3 Clarinet 83, 90, Trumpet 94) and Bassoons 48 move only against the plain re-adjudication. LESSON: a saved gather is a baseline only for trees whose GATHER it ran. FIX STARTED by the manager 21:15: a fresh gather of pp 0, 1, 3 on main 00d070508 (`run013.sh`), then all three batches exported on that one tree (`fs-title-1222/main2/`: 2.611 in) and scored; those are the baselines every later lane replays from.
- THE FRESH PP 0, 1, 3 ARE IN (manager, 22:18; gather 59 minutes, peak 11 GB; main 00d070508, 2.611 in; `fs-title-1222/main2/`: `f013.musicxml`, `f0259.musicxml`, `f078.musicxml`, `score.pN.json`; results `fs-title-1222/f013.on.result.pkl`, `f0259.on.result.pkl`, `f078.on.result.pkl`; gathered `f013.gathered.json`, `f0259.gathered.json`, `f078.gathered.json`): against the old file p1 moves nothing among pitches, values and ties (two slurs unwritten -> right); p3 pitch 5 wrong -> right, tie 1 wrong -> right and 3 unwritten -> right, slurs 1 and 2; right -> wrong 0 on both -- the six ties were the stale replay, as traced. 2.611 on the re-exported pp 2, 5, 7, 8, 9: p9 pitch 1 wrong -> right, nothing else. THE BASELINE, all seven pages on one tree: pitches right 3,589 / wrong 158 / unread 84 of 3,831 (p1 502 / 21 / 8; p2 366 / 17 / 7; p3 664 / 29 / 19; p5 567 / 27 / 14; p7 468 / 24 / 3; p8 429 / 13 / 13; p9 593 / 27 / 20).

## 2.623, round 2 (2026-12-23 00:15; Opus lane agent, dry run only, 28 minutes; Sean 12-22: *"Run a second round on slashes then land if you can"*; STAGED GATHER, outside the pipeline on the new title-page files; the lane's numbers, NOT re-run by the manager, who read the written split and rule, looked at the sheets of leftovers and inventions, and checked the claim order and the earlier rulings; files `l2623/` in the manager's scratchpad: `SPLIT_AND_RULE.txt`, `shape5_round1_frozen.py`, `run5_round1_frozen.py`, `score5.py`, `r14/`, `h1/`, `sheet_leftovers.png`, `sheet_inventions.png`, `sheet_stacked.png`): GATE NOT MET, NOTHING BUILT (branch `lane-2.623` never pushed) -- THE SLASH WAS BEING TOLD APART FROM AN ACCIDENTAL AND FROM A SECOND'S HEADS BY ITS SHAPE ALONE

- CAUSE (the lane's): any shape test loose enough to read Breitkopf's and Novello's short, thin, stacked slashes also passes a flat's bowl, a natural's or sharp's bars and two heads either side of a stem on Litolff; every test tight enough to refuse those cuts through Breitkopf's slashes. Each relative cut added ("two stem widths on each side", "two staff lines thick", "thinner than a space") sat at the edge of the other publisher's slashes. PROCESS LESSON (the lane's): the cause is upstream of the slash's own shape -- which marks are already known when the slash is read.
- THE MANAGER'S PART IN IT, AND THE RULING THAT ALREADY ANSWERS IT: the brief (following Probe BL) told the lane the new reading "replaces the other-marks'-boxes cut" and uses "never another mark's box" -- so the dry run read slashes knowing NO other mark. That misread "boxes identify; the ink is read": a box may say WHICH mark stands there; what it may not do is supply the slash's own values. Sean ruled the order on 2026-10-16 (page-facts section 1, "Reading order"): *"Notehead first, stem second, beam or flag third, chords or notes sharing a stem determined forth, then trem slash or anything else"*, a later step reading the earlier answers; and November's 2.276 round 3 wrote the same lesson (`benchmarks/tremolo-claim-2026-11/FINDINGS.md`): "when a micro test hands a reader the earlier reads, it hands every family the reading order puts first". The lane's question for Sean ("do you see the notehead and any accidental first, and the slash as what is left on the stem?") is therefore ALREADY ANSWERED and is not put to him. In the pipeline today the slash read is handed the detector's notehead boxes only; accidental ink (claim order 17-18) and page heads (21) are read after the slash (16).
- THE RECOUNT on the title-page files (stems with a slash; a chord on one stem once): full size right / lost -- p1 7 / 0, p2 11 / 2, p5 10 / 9, p9 9 / 9, pp 3, 7, 8 none: 37 right, 20 lost; of the 20, 17 at the slash finder; three are read by the finder and lost later (Contrabass 167, Viola 169, Viola 294: not traced). Brahms 3 right; Timpani 21 read by the finder and refused at ADJUDICATE (`count_not_told`).
- THE THREE NUMBERS, rule frozen after one round on the working half (full size pp 1, 2, 3, 5; Brahms p1, p11) and run once on the held-out half (full size pp 7, 8, 9; Brahms p4, p0; Novello p8 -- all pages Probe BL had seen): READS 6 of 9 working, 6 of 8 held out (12 of 17: Cello 53, Contrabass 163, Bassoon 163, 165, Violin 168, 169; Cello 277, 291, Timpani 296, Violin 289, Viola 289, 290). CHANGES 0 working, 1 held out (Brahms Viola 69; none of the 39 full-size slashes right today). INVENTS 5 working, 2 held out: a flat's bowl, a natural's or sharp's bars, key-change accidentals, two heads either side of a stem, a hollow head beside a flat (the manager's look at `sheet_inventions.png` agrees: every one is a mark the reading order puts before the slash). Brahms p0: 15 of his 16, the same 15; one new false pass (system 0 staff 5 cell 4).
- STACKED: on Breitkopf and Novello two stacked slashes DO have paper between them a stem width out (hypothesis b holds on the ink) and are then refused because each piece is short and about two staff lines thick. Brahms p11: of the 45 stems today reads, 18 read differently, 9 read only by the new rule; two of today's (stems 1595, 1671) are a beam, false on the print (the lane's crops). Novello p8: 3 of 4 read differently.
- WHAT IS LEFT, by what the cases share on the ink: LOST -- the bar on one side of the stem is short or swallowed by other ink at the stem: Timpani 52 (the ff merges with the bar), Timpani 168 (the f's upright cuts the stem in the stroke map and counts as a second stem), Cello 168 (one side three columns), Cello 279 (stem cut by the stroke map; rejoining it did not trigger, not found out why), Cello 281 and Brahms Viola 69 (the slash sits off-centre, one side under two stem widths). INVENTED -- an upright with heavy ink on both sides that belongs to another, earlier mark.
- ONE REUSABLE INK FINDING: on the page with staff lines erased the reader cuts a slash's corners wherever it lies on a staff line; that alone refused five real slashes. Reading the printed page with thin level lines set aside, and no edge read on a line's own rows, read them (page-facts 2026-11-10).
- THE HYPOTHESES: (a) stem width read away from the crossing -- right on Litolff, 9.5-11 px against a true 6-7 on Breitkopf's stacked stems; the narrowest steady width fixes that and lets quarter rests in: unsettled. (b) true. (c) partly: the bar followed through a letter read Timpani 296; fails where the letter's upright is itself taken for a stem. (d) not shown.
- NEXT (manager, within Sean's word for this lane and his 12-22 "building lanes ... multiple rounds ... simple testing on the front end"): ROUND 3, dry run, the same frozen shape rule with the earlier marks HANDED IN as his reading order says (key signatures and key changes, words and dynamic letters, accidentals, noteheads: a box or an earlier claim says which mark stands there), the cuts that were standing in for "not an accidental, not a head" relaxed to his own words (a slant on both sides of the stem), judged on pages no slash round has seen.
- NOT VERIFIED: the 9 Brahms p11 stems only the new rule reads, and Novello, by anyone but the lane; full size p5 Cello 169 (right in the file; the harness places today's read in no truth cell).

## 2.623, round 3 (2026-12-23 00:40; Opus, dry run only, 21 minutes; STAGED GATHER, outside the pipeline; the lane's numbers, NOT re-run by the manager, who looked at `l2623/r3/sheet_leftovers.png`; files `l2623/r3/` in the manager's scratchpad: `RULE.txt`, `shape6_frozen.py`, `run6_frozen.py`, `w9/`, `h1/`, `side_hc/`, `side_nolate/`, `side_nomarks/`, `marks/`, `leftovers_key.json`): GATE NOT MET, NOTHING BUILT, THE PROOF PAGES NOT USED -- THE LANE IS CLOSED UNBUILT AND ITS LEFTOVERS GO TO THE LEDGER BY CAUSE

- WHAT HANDING IN THE EARLIER MARKS DID: with nothing handed in the relaxed rule reads 13 of the 17 lost and invents 38; with key signatures and key changes, clef, header column, meter, words and dynamic letters, rests, accidentals (detector boxes) and noteheads (detector head boxes at the stem's head end only) handed in: READS 9 of 17 (working Contrabass 163, Bassoon 165, Violin 168, 169; held out Cello 277, 291, Violin 289, Viola 289, 290), CHANGES 0 (Viola 69 is read), INVENTS 4 on the truth bars (full size p7 stem 1898, p8 767, 1358, 2955) and 6 new false reads on Brahms p0, where it reads 14 of his 16 (today 15). Round 2 for comparison: 12 / 1 / 7, p0 15 and 1 false.
- CAUSE OF WHAT IS LEFT, part one -- THE NOTEHEAD IS NOT KNOWN WHERE THE SLASH IS READ: 9 of the 10 inventions are a HOLLOW head with no detector box at the stem's end (or standing in the middle of the stem) read as one side of a slash, with its dot, a second head or a slur as the other side; on Brahms p0 all six are a dotted hollow head, its rim one side of the stem and its dot the other (the manager's look at tiles 5-10 agrees). The detector's head boxes could be trusted only at the stem's head end, because the detector also boxes real slashes as heads (about half of today's right reads sit under a head box). The page-heads read, filed after the slash, would remove 2 of the 4 full-size inventions and none on p0. The tenth is a fermata's arc at a stem's foot (fermatas were not handed in).
- CAUSE, part two -- AN EARLIER READER HAS TAKEN THE SLASH (by his reading order a later reader never overturns an earlier one, so these belong to the earlier reader): Cello 53 -- the KEY reader filed the slash as a flat in a key run; Bassoon 163 -- a natural's detector box five spaces tall covers the left half of the slash; Timpani 296, 52, 168 -- an f or ff printed on the bar, its box covering one side.
- CAUSE, part three -- THE STEM AT THE CROSSING: Cello 168 (stem not seen), Cello 279 (stem cut by the stroke map), Cello 281 (the slash sits off-centre, about three columns on one side); and one wrong pairing (Brahms p0 box 3, a slash at the stem's tip).
- THE LATE CLAIMS, measured: without the accidental-ink claims (filed 17-18, after the slash at 16) the result is identical -- for accidentals the slash's turn need not move; heads are the open matter.
- A TEST MEASURED AND NOT TRIED AS A RULE: the left and right pieces lie on one line -- on real reads the gap between them is at most 1.06 bar thicknesses; three of the inventions are at 1.5-3.3.
- THE PROOF PAGES (whole-movement pages no slash round has seen) were deliberately NOT run on a rule already failing: they stay unseen.
- MANAGER'S DECISION (ours): three dry-run rounds (Probe BL, rounds 2 and 3: 10 / 1 / 2, 12 / 1 / 7, 9 / 0 / 4 and worse on p0) do not converge, and what is left is not the slash's shape. 2.623 is CLOSED UNBUILT (CLAUDE.md section 6: leftovers go back to the ledger, never to another round). FOR THE LEDGER, by cause: (i) hollow heads -- dotted, or unboxed at the stem's end -- not known when the slash is read (the head reader's ground; ROADMAP 2.614 and the parked one-head-or-several reader); (ii) the key reader taking a slash for a flat (Cello 53); (iii) an accidental's box far taller than its sign (Bassoon 163: the same fault as "a sign's line or space from a box"); (iv) a dynamic letter printed on a slash (three Timpani bars); (v) the stroke map cutting a stem at a crossing (Cello 279, 168). KEPT FOR A LATER SLASH ROUND, once heads are known there: the frozen rule and harness in `l2623/`, the printed-page reading with thin level lines set aside, the pairing of stacked bars a stem width out, the one-line test, and the unseen proof pages.

## 2.624, rounds 1-3 (2026-12-23 00:40; Opus lane agent, 45 minutes; STAGED GATHER page-wide clef reader; the lane's numbers, NOT re-run by the manager, who looked at `l2624/r3_header_changes.png` and checked the branch; files `l2624/` in the manager's scratchpad: `dry3_*.json`, `hdr3_*.json`, `dry3.py`, `hdr3.py`, sheets `r3_header_changes.png`, `litw_line.png`, `brw_line.png`): AT A LINE'S START THE SHAPE RULE READS EVERY LOST C CLEF, CHANGES NONE ON OUR THREE PUBLISHERS AND INVENTS NONE; INSIDE A LINE IT IS WORSE THAN TODAY -- built, then reverted by the lane (`origin/lane-2.624`: the build is commit 9cf713f1a, switch `OMR_C_CLEF_READ_BY_ITS_SHAPE` OFF, +264 lines in `clef_pagewide.py`, a real-pixel fixture and tests; f6809a2db reverts it)

- CAUSE (two things): the bowl test counts staff line as bowl on thick-lined pages, with Novello's thin bar on the LEFT of the thick one (Probe BK); and the full-size Litolff's thick bar measures 0.30-0.36 of a space, under the 0.45 floor (`C_BAR_MIN_WIDTH_SPACES`), its thin twin faint -- that is why 4/0/7, 7/0/7 and 15/1/9 fail before the bowls. PROCESS LESSON (the lane's): a rule for the clef at a line's start should have been fenced to the line's start before the dry run -- the scope was set by which function the code happens to call (`c_bars` serves the header, the clef inside a line, the F-clef veto and the barline reader), not by where the mark is printed.
- THE RULE AS BUILT (the lane's wording, from Sean's): one or two upright strokes, and against them on the right a shape that comes in to a dip at the centre and goes out again above and below; the line the dip sits on names it. Never a staff line counted as shape (cut at the page's own thickness, measured at the clef); never a stroke that runs past the clef's height (a stem, a barline); never a shape on one side only; never a thin stroke standing alone (a stem). Every changed value from ink.
- ROUND 3'S DRY RUN (production `c_bars` and `read_header_ink`, switch unset against on, every staff of Novello, full-size Litolff pp 0-15, Breitkopf pp 0-26, Mozart and Jurgenson). AT LINE STARTS: READS Novello 4 of 4 (p4 staff 4 and p5 staff 4 tenor, p5 staff 8 alto, p5 staff 14 on the cut), Litolff 3 of 3 (4/0/7, 7/0/7, 15/1/9 alto), Jurgenson 139/2/2 alto -- names right by the lane's look (the manager's look at the sheet agrees on the eight); CHANGES 0 on Novello, Breitkopf, Litolff and Mozart; ONE on Jurgenson (137/0/2, an alto named today and unnamed with the rule, where the page-wide staff lines sit 7-9 px off the print: an upstream line-placement fault); INVENTS 0; Breitkopf's bass and treble clefs beside the opening rule and Novello's stay refused. No margin computed for the nearest refused non-clef. INSIDE A LINE: Litolff loses 2 real tenor clefs, unnames 1, invents 3; Breitkopf loses 20 real C clefs read today (mostly `c_shape_one_side_only`: the clef inside a line is printed smaller, and solid) and invents about 10 (a stem beside a dotted head, a natural beside a stem, a barline beside a head).
- ROUNDS: round 1 lost 48 right Breitkopf header reads (solid bowls) and 8 Jurgenson (dashed twin); round 2 invented a C clef on a Breitkopf bass and a treble at the opening rule; every change of rounds 2 and 3 came after the hold-outs were seen (so the line-start result is a search, not a clean control).
- THE CLEF INSIDE A LINE ALREADY HAS ITS OWN RULE (manager; the lane's question for Sean is not put to him): 2.453, landed ON 2026-12-12 on his *"Land clef reader"* -- a clef changed mid-line is read as the whole printed shape fitted with the page's own clefs. So fencing 2.624 to the line's start is the existing division, not a second reader beside the first.
- NEXT (manager): round 4 BUILDS from 9cf713f1a with the shape rule fenced to the line's start (the header read), every other caller of `c_bars` left as today, then the lane's measures on the touched pages.
- NOT VERIFIED: any pipeline measure (nothing gathered, exported or scored); the fast tier beyond the clef subset; Novello against a gathered record. The lane once used `pkill -P` on its own job's parent pid (its own process only; against the brief).

## The full re-gather 20261223-night, the Litolff half, against 20261220 (2026-12-23 morning; Sean: *"Run comparison and give me status on lanes"*; pinned to main 5a6ab8846; the manager's run, files under `~/Desktop/ReEngrave-measure-raw-1223/report/`; a comparison of what CHANGED, judged only where his bars cover it; the Brahms half was still gathering)
- CONTROL: full-size Litolff pp 0-15, exit 0, 370 min, no stalled word crop (`worker silent for` / `session job failed` / `crop
  abandoned`: 0). BOTH records written out by ONE tree (main 29e5ca373: `regather_report extract` + `export`, and the traced
  export `ledger-fs2/export.py` for his pages), no re-adjudication: each night's own verdicts, today's exporter.
- THE NIGHT REPRODUCES THE PAGE READS: on his seven pages (1, 2, 3, 5, 7, 8, 9) the night's file scores pitch right 3,589 /
  wrong 158 / unread 84 -- the same three numbers as the page-read baseline (`fs-title-1222/main2/`).
- HIS BARS, 12-20 -> 12-23 (rows of `truth/cmp.pN.json`, every wrong-way row read by the manager): wrong -> right 132,
  unwritten -> right 61, right -> wrong 13, unwritten -> wrong 8, right -> gone 5. By kind, right 12-20 -> 12-23: pitch 3,524
  -> 3,589 (wrong 215 -> 158, unread 92 -> 84); length 3,698 -> 3,712; rests 1,238 -> 1,252 (wrong 17 -> 6); ties 320 -> 371
  (unread 86 -> 49); slurs 66 -> 73; extra notes 95 -> 67; slashes 53 -> 54; dynamics 296 -> 298 (wrong 46 both; wrong written
  plain in an unmarked bar 34 -> 41); staccato right 77 both, wrong 21 -> 24.
- THE WRONG-WAY ROWS, BY CAUSE: (a) 10 of the 13 right -> wrong and one right -> gone stand at two places where the BARLINES
  changed: 12-20 had missed a barline on p7 (his bars 218 and 219 one bar of ours) and invented one on p8 (his bar 268 two of
  ours); 12-23 has both right, and the marks around them now sit in a different bar: p7 Flute 217 / Violin 218 / Viola 218 an
  extra p, Viola 220 p written mp, Violin 218 an extra D4 and its "sempre piu" gone; p8 bar 268 Trumpet f written p, Flute an
  extra fermata, Oboe two and Violin one extra staccato. NOT traced whether each was wrong before under the other bar's
  number: the old pairing by box could hide them. (b) a tie written as a slur: p2 Horns 49 (extra slur 49 -> 50, written
  plain). (c) 8 unwritten -> wrong are all TIES on notes that were not written on 12-20 and are written now without their tie
  (7 blue or in a marked bar; p2 Flutes 52 plain) -- the note is a gain, its tie is the older loss. (d) p8 Timpani 252 an extra
  D2 plain; p7 Horn 236 an extra E5 blue; notes gone: p1 Oboes 48 G5, p9 Oboe 292-293 G5 (three rows, one voice).
- THE WHOLE MOVEMENT (change, not verdict): bars red 57 -> 51; bars written plain 4,862 -> 4,879, with a guess 1,105 -> 1,094,
  partial 46 -> 44, empty unread 11 -> 7 (of 6,024); notes written 9,818 -> 9,781 (1,509 blue); ties written 697 -> 787,
  slurs 505 -> 440 (slurs abstained 58 -> 16); blue by "its near places carried" 313 -> 84. Parts 12, staves held out 0,
  clefs 315 read + 8 guessed, keys 309 + 21, both nights alike.
- PROCESS LESSON: pairing his bars by place made a fixed barline look like six marks gone wrong; a compare across a changed
  barline is read at the seam before it is counted.

## The slash and the claim order, read in the tree (2026-12-23 morning; the manager, code and crops only, nothing run; Sean: *"For slashes. It sounds like it may need to move on the order in which it reads? Are we claiming ink they way I want it to? A dynamic or word should already be claimed. How is this happening?"*)
- THE TURN (STAGED GATHER, `claim_order.CLAIM_ORDER`): clef, key, key change, word and dynamic (11), rests (14), THE SLASH
  (15), accidental ink (16-17), heads (19-20), page stems (21), page beams (22). His reading order (2026-10-16, page-facts
  section 1) is notehead, stem, beam or flag, chord, THEN the slash. The slash was put before the heads on 2026-11-08/09
  (2.276) because the detector draws a notehead box on a slash and the slash's claim is what refuses that box.
- WHAT IT KNOWS AT ITS TURN: `page_tremolo` asks NO claim row (`asks=()`). It is handed the detector's notehead boxes and
  (`held_boxes`) the detector's dynamic-letter, beam and flag boxes; a candidate with half its box inside one of those boxes
  is given up. It finds its own stem (`_stem_core`). It never sees the heads, stems or beams the page reads from ink, which
  are read after it. BOX OR INK: the give-up test is a box test.
- DYNAMICS: a spelled dynamic has held its letters' INK since 2026-12-10 (2.407, `letter_ink_runs` on the claim row), and
  the slash reader was never connected to it. The crops of Timpani 52 and 296 (`l2623/r3/leftovers/15.png`, `14.png`) show
  the ff's foot touching the slash, so the letter's box covers the slash's left side. NOT TRACED: whether today's reader
  loses Timpani 52, 168, 296 by that test (the dry run did, with boxes handed in).
- NOT AN ORDER MATTER: Cello 53 -- the key reader, which stands earlier, read the slash on a half note's stem as a flat of a
  key change (a key change claims its rectangle); Bassoon 163 -- the natural's five-space box was handed in by the dry run
  only; in the pipeline accidentals claim after the slash.
- OURS, NOT BUILT: read the slash where he put it (after the page's heads, stems and beams), asking the claims' ink and the
  page's read stems instead of detector boxes; the false head box on a slash then has to be refused another way (a head
  stands at a stem's end, a slash across its middle). A dry run first; put to Sean.

## 2.624, round 4 (2026-12-23 08:20; Opus lane agent, about seven hours, most of it page reads; STAGED GATHER page-wide clef reader; the lane's numbers except where marked; branch `origin/lane-2.624-r4` head e54fbb99a; files `l2624/r4/` in the manager's scratchpad: `sheet/changed_clefs_first_bar.png`, `nearest_nonc.png`, `trap/diff.png`, `trap/diff5.png`, `g/` every arm's exports and logs): BUILT OFF, FENCED TO THE LINE'S START; READS SEVEN LOST C CLEFS ON TWO PUBLISHERS, MOVES NOTHING ON HIS BARS -- AND LOSES ONE NOVELLO CLEF THAT READS TODAY, SO IT IS NOT LANDED YET
- CAUSE (the lane's): round 3's dry run handed the shape rule the record's staff lines and raw ink; the real header pass hands it
  the header cell's grid lines, 3-4 px off, and ink with barlines cleared. The rule cuts at a staff line's edge, so a fraction of a
  pixel in the handed-in line decided the read (the Novello p4 bassoon was still lost in the first real gather). Fix, from ink:
  `lines_at_the_clef` reads each line's place and thickness from its own ink at the clef. PROCESS LESSON: a dry run uses the
  pipeline's own inputs (the lane trapped the real gather's calls); a line position used at a line's edge is read at the mark.
- THE FENCE: `c_bars(line_start=...)`, False by default. True only from `read_header_ink` (both calls), the header-window scan in
  `gather.py`, and `read_box`'s C branch for a header box; the scan inside a line, the three F-veto calls and
  `barline_ink._is_c_clef_bar` are as today. Switch `OMR_C_CLEF_READ_BY_ITS_SHAPE`, an allow-list, OFF. Also new: one clef files
  one read (`c_same_clef_as_its_neighbour`).
- DRY RUN, final code against main, every staff of five plates: inside lines 0 differences (103,940 chunks); at line starts with
  the switch off 0 differences (1,606 rows); with it on GAINED Novello 4/0/4 and 5/0/4 tenor, 5/0/8 alto, Litolff 4/0/7, 7/0/7,
  15/1/9 alto, Jurgenson 139/2/2 alto; Breitkopf and Mozart 0 changed; Jurgenson 137/0/2 now unchanged. 505 candidates put to
  the rule, 20 on staves with no C clef, none passed. MARGIN: nearest refused non-clef 0.241 of a space short (a Breitkopf key
  flat); nearest real C clef read only 0.025 above the rise cut (Litolff 5/0/7, 12/1/9) -- little room.
- THE TOUCHED PAGES, switch on, fresh gathers: Novello pp 4, 5 -- 4/0/4 bassoon bass by name -> tenor READ (31 pitches change),
  5/0/4 bass by fill -> tenor READ (33), 5/0/8 alto fill -> READ (11 notes lose blue); notes not written 140 -> 136, blue 141 ->
  130. Litolff pp 4, 7, 15 -- 4/0/7 and 7/0/7 alto fill -> READ (33 notes lose blue), 15/1/9 bass by name -> alto READ (22
  pitches change); red 27 -> 27. The manager's look at `sheet/changed_clefs_first_bar.png` agrees with all seven names (Novello
  has no truth; Litolff p15 is not a truth page).
- NOT RIGHT YET: (i) Novello 5/0/14 viola, alto READ today, is REFUSED with the switch on (`c_shape_one_side_only`): the arm
  junction of the K is taken as a second right upright and the reach measured beyond it; it flips on half a pixel of a found
  line. The clef falls to INFER's fill (alto, right) and 30 notes turn blue. (ii) one new red bar, NOT traced: Novello p4
  bassoon bar 5, "should hold 4, counted 5" (red 21 -> 22).
- HIS BARS AND THE CONTROLS: Brahms pp 0, 1, 4 switch-on export byte-identical to switch-off (the manager's `cmp`); full-size
  Litolff f013 and f0259 byte-identical to the baseline, f078 differing in row numbers only (the manager's compare of pp 1, 2, 3,
  5, 7, 8, 9: every kind 0 moved); judged Brahms right -> wrong 0; fast tier on the lane 14,558 passed, 0 failed; check 244.
- MANAGER'S DECISION (ours): not landed. The lane's own test is "changes none that read right", and one does, on the publisher
  the rule was written for. Round 5 (a fresh agent on the same branch): the lost viola clef fixed from ink, the red bar traced,
  the rise cut's two sides measured; then Novello pp 4, 5 read again and the five-plate dry run; land if clean.
- NOT VERIFIED: any look from Sean; the header `read_box` path in the dry run; Mozart and Jurgenson gathered; that the
  one-clef-one-read control fails without its rule; the 0.35-space line-find width beyond these plates.

## 2.623, round 4 (2026-12-23 08:55; Opus, dry runs only, one hour; STAGED GATHER, outside the pipeline, nothing under `tools/` changed, no gather; the lane's numbers, NOT re-run by the manager, who looked at `l2623/r4/look/t52.png` and `p7inv.png`; files `l2623/r4/` in the manager's scratchpad: `RULE.txt` with its freeze line, `shape7_frozen.py`, `run7_frozen.py`, `w3/`, `h1/`, `noslash.py`, `adj/`, `q1.py`, `q2.py`, `marks/`, `heads/`, `look/`): THE ORDER AND THE INK -- GATE MISSED BY ONE INVENTION; READS 11 OF THE 18 LOST, CHANGES NONE, AND REMOVES FOUR OF TODAY'S FALSE SLASHES
- CAUSE (the lane's): the slash is read before the head CLAIM but after the page head READ. On full-size Litolff pp 1, 2, 5, 9
  the head read had built a head entirely on slash ink at 20 of 39 slash claims (Brahms and Novello 11 of 12). The slash
  survives only because its claim lands first, and that claim is checked by detector boxes: it wins by its turn and its boxes,
  not by its ink; where an earlier reader over-claimed, it is lost. PROCESS LESSON: the order was settled by asking "who claims
  first", never "who has already read this ink".
- WITHOUT A SLASH CLAIM (re-adjudicated, `noslash.py`): Litolff pp 1, 2, 5, 9 lose 54 slashes and gain 6 wrong notes; Brahms p4
  loses 4. On Brahms p1 removing today's FALSE slash at 0/3/4 makes Bassoon bar 12 right again (4 pitches, 2 lengths, 2 ties, 2
  slurs).
- THE ORDER RECOMMENDED (not built): the slash reads AFTER the head claim, accidental ink and beam ink -- his 2026-10-16 order.
  The head reader declines a head when two thirds or more of its own ink lies on a straight slanted bar crossing a stem
  (slashes' false heads hold 0.67-1.00 of their ink on the bar; the one real hollow head beside a bar 0.48; all 33 heads
  declined on 10 pages lie under a slash then read). Functions that would move: the call order in `gather.gather`;
  `page_heads.file_one_claims` (the decline); `page_tremolo.read_page` / `gather_page_tremolo` (drop `held_boxes`,
  `HELD_SHARE_MIN` and the detector head boxes; take the claimed-ink mask and the page's heads); `claim_order.CLAIM_ORDER`
  tremolo (asks, needs, unit ink); `beam_ink` asks tremolo; `stem_slashes`.
- BOX OR INK, EACH EARLIER CLAIM (five working pages): dynamic letters hold ink (`letter_ink_runs`) -- and that ink has
  SWALLOWED the slash at Timpani 52 (its right half; the manager's look at `look/t52.png` agrees), 168 and 296 (both halves):
  the letter reader's over-claim (2.407). Words, rests, heads, arcs, accidental ink, header ink hold ink. RECTANGLE ONLY: a key
  change inside a line (`key_signature/detector_key_run`, 19; it holds Cello 53), `system_key_object` 36, `leading_column` 64,
  `word/direction_word` 22, `bracket` 11. Beams: band rows plus a box. The slash's own claim: filed as ink, settled as a
  rectangle. The give-way `held_boxes`: boxes only.
- ONE SIDE OR BOTH (Sean 12-23), as a test: a slash is one straight bar whose ink carries on unbroken across the stem; never
  paper between the bar and the stem, never a mark on one side only. Measured as the emptiest column between the bar's pieces:
  real slashes at least 0.62 (most 0.78 or more); inventions at most 0.47 (hollow and dotted heads 0.00). Cut 0.5 -- OURS, on
  our pages: it may only narrow. The old "one line" gap did not separate them.
- THE GATE (rule frozen 08:43 before the held-out run; three changes on the working pages after `RULE.txt`, named in its freeze
  line). WORKING full-size pp 1, 2, 3, 5: reads 6 of 10 (p5 Cello 169, Contrabass 163, Bassoon 163, 165, Violin 168, 169),
  changes 0, invents 0; removes today's false reads at Litolff p1 1/7/9 and Brahms p1 0/3/4. HELD OUT pp 7, 8, 9: reads 5 of 8
  (p9 Cello 277, 291, Violin 289, Viola 289, 290), changes 0, INVENTS 1 (p7 1/6/15, a filled head between beamed heads, 0.59,
  just over the cut); removes today's false read at p8 1/6/6. Brahms p0: 15 of his 16 as today, today's false 792 gone, 1317
  still passes off his boxes as today; Brahms p4 2 = 2. Stacked, no truth, unscored: Brahms p11 45 stems, 15 counted
  differently from today, 6 new; Novello p8 4 stems, 2 differently, 1 new.
- LEFT, BY CAUSE: the letter reader's over-claim -- Timpani 52, 168, 296; the key change's rectangle (and its read of a slash
  as a flat) -- Cello 53; the stem cut at the crossing, claimed by nothing -- Cello 168, 281; a head claim lying on the slash --
  Cello 279; inventions -- p7 1/6/15, Brahms p0 1317; bound and written yet scored unread, outside GATHER -- Contrabass 167,
  Viola 169, Viola 294.
- NOT VERIFIED: the stacked counts; the check total; the new-only reads on Brahms p11 (by the lane's look clef dots and dotted
  heads); any whole-movement effect; the 0.5 and two-thirds cuts on a third publisher's judged marks. The held-out pages have
  now been seen once by this rule.
- NEXT (manager): round 5, front end again -- the one invention closed from ink (no cut moved), the letter reader's and the
  key change's claims dry-run as ink of their own marks only, the stem at the crossing and Cello 279, the three "written yet
  scored unread" traced; then the build plan.

## 2.624, round 5 (2026-12-23 09:40; Opus lane agent, eighty minutes; STAGED GATHER page-wide clef reader; the lane's numbers except where marked; branch `origin/lane-2.624-r5` head 72a9d3cb4, merges clean with main; files `l2624/r5/` in the manager's scratchpad: `rise5.png`, `rise5.json`, `bar5_bassoon.png`, `nov5_3.png`, `g/nov.on.*`, `ft.txt`, `check.txt`): THE NOVELLO VIOLA CLEF READS AGAIN, EVERY ROUND-4 GAIN KEPT, NOTHING INVENTED -- CLEAN BY THE LANE'S OWN TEST; TO LAND (Sean 12-23: *"Land the clef lane when it comes back clean"*)
- CAUSE (the lane's): where the Novello K's arms meet beside the thick bar the ink filled just over the share accepted for a thin
  second upright, so the arms were taken for a second upright on the RIGHT of the bar, the reach was measured from beyond it,
  and the clef refused. Taking that false upright away showed a second fault: round 4 had refused the Novello p5 staff 3 TREBLE
  clef only because of the same false upright; without it the treble read as a tenor C clef. PROCESS LESSON: a fix that removes
  a false witness removes every refusal that leaned on it; run the dry run again after the fix, on every plate.
- THE TWO RULES ADDED (both from ink): an upright stands through the clef's middle -- ink right of the bar that leaves the
  middle bare is the shape springing away from its dip, never a second upright (`c_twin_bare_at_middle`; real thin uprights
  leave 0 bare, a dashed Jurgenson one 0.06, the K's arms 0.13-0.36; cut 0.1); and a C clef's uprights stand the staff's height
  -- a stroke running a space past the staff is never a C clef's upright (`C_SHAPE_UPRIGHT_MAX_RUN_SPACES` 5.0; every C clef
  read at a line start on five plates runs 4.00-4.44 spaces, the Novello treble's spine 5.61, a Breitkopf stem 5.47).
- THE RED BAR (Novello p4 bassoon bar 5) IS AN OLDER FAULT, NOT THIS LANE'S: the bar holds a half note and a quarter-note
  TRIPLET whose printed "3" is unread, so three quarters count three beats; under the wrong bass clef one of them (C4) carried a
  key guess and `_settle_by_stem` held it back beside a head with no stem joined; with the tenor clef read the note is written
  on its own reading and the bar counts five. The red mark is true. For the ledger: the triplet's "3" unread; `_settle_by_stem`
  treating a key guess as a length guess.
- THE RISE CUT (0.3), both sides: 340 C clefs read at a line start, lowest rise 0.325 (Litolff 5/0/7, 12/1/9), 5th percentile
  0.397; of 30 candidates on staves with no C clef only the Novello treble also passes height and reach (now refused by the
  staff-height rule). The rise test alone separates nothing here; height and reach do the refusing. Left where it is.
- FIVE-PLATE DRY RUN against main and against round 4: inside lines 0 differences; line starts with the switch off 0; with it
  on every round-4 gain kept, Breitkopf, Mozart, Jurgenson and full-size Litolff unchanged, nothing invented; ONE row differs
  from round 4 -- Novello 4/0/14 still alto, read from the thick bar instead of the thin line.
- NOVELLO pp 4, 5 GATHERED, switch on (round 4's off arm reused): 4/0/4 bass -> tenor READ; 5/0/4 bass by fill -> tenor READ;
  5/0/8 alto fill -> READ; 4/0/8, 4/0/14 alto kept; 5/0/14 alto READ again; 5/0/3 treble kept. Red 21 -> 22 (the bar above only);
  notes not written 140 -> 136; blue 141 -> 100.
- TESTS: lane file 53 passed (the 5/0/14 controls fail on round-4 code; the one-clef-one-read and treble controls each fail
  without their rule); fast tier on the lane 14,569 passed, 0 failed (the manager read `ft.txt`); check 244; data-flow current.
- NOT RE-READ WITH ROUND 5'S CODE BY THE LANE: Brahms and full-size Litolff (round 4's reads: his bars unmoved, Brahms
  byte-identical). The manager's confirmation, running at filing: Brahms pp 0, 1, 4 and full-size pp 0, 7, 8 gathered on
  72a9d3cb4 with the switch on, compared with round 4's ON files (`l2624/r5mgr/status.txt`).
- NOT VERIFIED: any look from Sean (the names of the gained clefs are the lane's and the manager's look); the header
  `read_box` path; Mozart and Jurgenson gathered. Older gap, main and lane alike: on Novello the thin upright left of the thick
  bar lies outside the clef's claimed area.

## 2.623, round 5 (2026-12-23 09:45; Opus, dry runs only, fifty minutes; STAGED GATHER, outside the pipeline, nothing under `tools/` changed, no gather; the lane's numbers, NOT re-run by the manager, who looked at the unseen-page sheet `out/print/2623-r5/unseen_differences.png` on `origin/lane-2.623-r5`; files `l2623/r5/` in the manager's scratchpad: `RULE.txt` (frozen 09:37 before any held-out or unseen run), `run8_frozen.py`, `shape8_frozen.py`, `probeA2.py`, `probeBx.py`, `probeC.py`, `vabc/`, `g_h1/`, `g_h2/`, `g_u/`, `pc/`): READS 13 OF THE 20 LOST, CHANGES NONE, INVENTS NONE -- THE DRY-RUN GATE IS MET; A FIVE-STEP BUILD PLAN
- CAUSE (the lane's): every leftover was an earlier reader's claim taken by its box or by the wrong share of ink -- a head read
  but holding no ink of its own; a NARROWED claim treated as if it takes ink; a dynamic's letter mask running past the letter; a
  head end judged from blobs rather than from the claimed heads. PROCESS LESSON: before trusting a claim as taken ink ask its
  standing (only READ claims take ink) and whose shape the ink has; the round-3 and round-4 harness handed in every claim as READ.
- A, THE INVENTION (p7 1/6/15): head 292 was read, but the stroke map fused its ink with a staff line and its neighbours, so
  its claim held no ink and the slash found free ink at the stem's end. Rule: a head that was read holds the ink inside its
  oval (the oval says where to look; the ink is read) and gives way to a slash only when two thirds of that ink lies on the
  bar. Head 292: 0.52 on the bar, kept, invention gone; the fused false heads on his real slashes 0.69-0.91, declined.
- B, THE DYNAMIC'S LETTERS (`word_ink.letter_parts`): a pixel counts as the letter's wherever its row run stays inside the OCR
  box, so a short slash bar inside the box passes as letter. Rule: a dynamic claims its letters' strokes and nothing else; a
  straight slanted bar running on through a note's stem is no letter's stroke; never an f's curve or crossbar. Both ways on 421
  spelled dynamics of 11 pages (137 with a stem through them): 2 masks change, Timpani 168 and 296, the bar's band only (the
  lane's look). Timpani 52 still does not read: the f's foot and the second f touch the bar on both sides.
- C, THE KEY CHANGE (Cello 53): the window is a `detector_key_run` of standing NARROWED, which by the register's own rule may
  narrow a box and never refuse; only the harness let it take ink. With only READ claims taking ink Cello 53 reads and nothing
  else moves. A flat-shape test was tried and NOT used (it fires on 21 of 535 right header key claims). For the ledger, claims
  that still hold only a rectangle and the slash candidates each covers: clef READ 253 (10), leading column 235 (4), key object
  READ 179 (1), key run READ 178 (1), direction word 122 (0), meter 30 (2).
- D, THE STEM AT THE CROSSING, NOT CLOSED: Cello 168, 281 -- the bar's piece on one side is about a third of a space, shorter
  than the gap the reader leaves beside the stem; Cello 279 -- the stroke map fused the stem's upper part with the slash. Two
  fixes tried and dropped (each read at most one more and changed or invented). The page stem reader is OFF and was not run.
- E, READ BUT NOT WRITTEN (traced, nothing fixed): Contrabass 167, Viola 294 -- ADJUDICATE `tremolo_note` answers
  `count_not_told` because a second stroke of the same stem is unclaimed, so no head is bound; Viola 169 -- the slash is bound to
  a chord's head the export never writes (a notehead loss first); the report's tremolo count still balances there.
- THE GATE, frozen rule, no cut moved. WORKING: gained Cello 53, 169, Contrabass 163, Bassoon 163, 165, Timpani 168, Violin
  168, 169; changed 0; invented 0; today's false reads at p1 1/7/9 and Brahms p1 0/3/4 gone. HELD OUT (seen twice now): gained
  Cello 277, 291, Timpani 296, Violin 289, Viola 289, 290; changed 0; invented 0; today's false p8 1/6/6 gone. Brahms p0: 15 of
  his 16 as today, false 792 gone, 1317 still read (the lane's look: a real slash his boxes leave out -- not checked). Brahms
  p4 the same 2. Novello p8: one stem today reads and the rule does not (1271). UNSEEN full-size pp 4, 6, 10, 11: reads 3 today
  does not (p6 stems 852, 902, 919 -- real slashes by the manager's look at the sheet), drops 1 today reads (p11 3181 -- a fused
  blob, not a slash, by the manager's look). Still lost: Timpani 52, Cello 168, 279, 281, and E's three.
- BUILD PLAN (one switch under 2.623, each step with a real-mark control): (1) `page_heads.file_one_claims` -- a fused head
  claims the ink inside its oval, the two-thirds decline measured on it; (2) `word_ink.letter_parts` -- a straight slanted bar
  through a note's stem is given back; (3) `page_tremolo.read_page` / `gather_page_tremolo` -- only READ claims' ink, drop
  `held_boxes`; (4) `page_tremolo.head_end_verdict` -- the head end is where a claimed head stands; (5) the call order in
  `gather.gather` and `claim_order.CLAIM_ORDER` -- the slash after heads, accidental ink and beams.
- OPEN, for Sean when a sheet goes to him: Novello p8 stem 1271 (sheet tile 5) -- a slash at the foot of a stem, or a filled
  head with a dot? The manager cannot tell from the crop.
- NOT VERIFIED: any whole-movement effect; the check total; Brahms p11; Timpani 52; the tremolo-balance gap in E.

## 2.624, the landing HELD (2026-12-23 10:15; a Sonnet landing agent stopped before the fast tier and pushed nothing; the manager re-ran the clef tests on 72a9d3cb4 with the switch on): NOT CLEAN -- SEVEN EXISTING CLEF TESTS FAIL WITH THE RULE ON, REAL BRAHMS AND MOZART CLEFS AMONG THEM
- WHAT FAILED (`OMR_C_CLEF_READ_BY_ITS_SHAPE=1 pytest -m "not slow" -k clef tools/omr/tests`, lane head 72a9d3cb4: 1,050 passed,
  7 failed): `test_c_clef_bar_in_its_box_2_488::test_the_alto_clef_with_a_faint_thin_bar_reads_alto` (a real Brahms alto,
  through `read_box` in the header window: C family, kind unread, `c_no_bar_and_bowls`);
  `test_c_clef_by_its_ink_2554::test_real_mozart_alto_clefs_with_a_ragged_bar_read_alto_by_the_convention` (real Mozart altos);
  two NEVER tests -- `test_c_clef_by_its_ink_2554::test_never_a_c_clef_from_one_upright` and
  `test_clef_c_pair_2_324_r11::test_never_a_thick_bar_as_thin_as_a_barline`; and three
  `test_clef_c_pair_2_324_r11::test_control_main_before_r11_misreads_it[...]` (Brahms p3, p10 alto, p17 tenor). Not yet sorted
  into a real mark lost, a never broken, or a test of the old mechanism only.
- CAUSE, OURS, THE MANAGER'S FAULT IN PART: both rounds ran the fast tier with the switch UNSET, so no existing clef test ever
  ran against the new rule; the five-plate dry run did not cover the header `read_box` path (named "not verified" in both
  reports and passed over by the manager); and the manager called round 5 clean on the lane's own new tests. PROCESS LESSON
  (to DECISIONS): a lane built OFF runs its symbol's WHOLE existing test set with its switch ON before it is called clean --
  those tests are the judged real cases of earlier lanes.
- STATE: nothing landed; main unchanged; the landing agent's worktree holds an uncommitted default flip (left alone). The
  manager's confirmation read of Brahms pp 0, 1, 4 and full-size pp 0, 7, 8 on 72a9d3cb4 with the switch on is still running.
- NEXT: round 6, a fresh agent on the round-5 branch: sort the seven, fix every real mark lost and every never broken from
  ink, find why the five-plate dry run did not show them, add the `read_box` header path to the dry run; then the whole clef
  test set with the switch on, and only then the landing.

## 2.624, round 6 (2026-12-23 13:50; Opus lane agent, two and a half hours; STAGED GATHER page-wide clef reader; the lane's numbers except where marked; branch `origin/lane-2.624-r6` head f4f576fa6, merges clean with main; files `l2624/r6/` in the manager's scratchpad): THE SEVEN SORTED -- ONE REAL CLEF LOST (FIXED FROM INK), SIX TESTS OF THE OLD MECHANISM; THE WHOLE SUITE PASSES WITH THE RULE ON AND OFF; THE LANDING WAITS ONLY ON PAGE READS OF THE FINAL CODE
- CAUSE (the lane's): round 5 measured the clef on two silent assumptions -- that every stroke stays joined to the uprights once
  the staff lines are cut, and that the dip may be measured over every row, blank paper included. On Simrock's Dvorak 9 p4 staff
  12 (the `alto_refused_st12` fixture; NOT Brahms, as the landing report had it) the upper bowl meets the clef only through the
  top line; with the line cut the bowl fell away and the shape measured too small. On 2.554's drawing of two blocks there is no
  dip at all, and round 5 read the paper between as one. PROCESS LESSON: the five-plate dry run replayed only the header-window
  scan; the detector-box path (`read_box`) carries 179 of the header C clefs on those plates and was never measured; the seven
  old tests were the cheapest real-case check we had and ran only after the lane called itself clean.
- THE SEVEN: (1) 2.488 `alto_refused_st12` -- a real clef lost, now alto on all three paths (reach 0.80 -> 1.68). (2) 2.554's real
  Mozart altos, (4) r11's "never a thick bar as thin as a barline", (5-7) r11's three controls -- tests of the OLD mechanism: each
  is pinned to the shape switch off and gains an assertion that with it ON the same real pixels read the fixture's recorded clef
  (alto; alto; alto, alto, tenor). (3) 2.554's "never a C clef from one upright" -- a never on a DRAWING; Sean's 12-22 words allow
  one upright, and what the drawing lacks is the dip: refused with the switch on by a new never (two blocks with paper at the
  middle). No disagreement between the old never and his words; no question for Sean. The manager read the three test diffs:
  nothing weakened.
- THREE RULES ADDED, all from the clef's own ink: a bowl that meets the clef only through a staff line is the clef's (never
  across paper, never further along the line than its thickness, never a chain of joins; joined gaps 0-3 px, nearest unjoined
  6 px against 5); the dip is measured on the shape's own ink, never on paper between two blocks (rise cut 0.3 unmoved, lowest
  real 0.325, refused by rise alone 0); never join a staff line's own ragged edge (Breitkopf p22 s1 staff 3, found on the rerun).
- LINE STARTS BY PATH, five plates, 1,629 in all: box C or scan+box C 111, scan C 33, header ink 40; the rest G and F boxes.
- DRY RUN, final code, `read_box` now replayed: switch off 0 differences from main on every path; switch on, round 5 -> round 6,
  0 changes on every path; every round-4/5 gain kept; `read_box` off -> on gains 12 (Novello 1, Litolff 4, Brahms 1, Mozart 5,
  Tchaikovsky 1), loses 0.
- TESTS on f4f576fa6: whole clef set 1,066 passed with the switch on (THE MANAGER'S OWN RUN) and unset; fast tier 14,577 passed,
  0 failed, twice -- switch ON and unset (the lane's logs `ft.on.txt`, `ft.unset.txt`, read by the manager); check 244;
  data-flow current. The one test the landing flips: `test_switch_is_an_allow_list`.
- PAGE READS: round-5 code, switch on, the manager's: Brahms pp 0, 1, 4 and full-size pp 0, 7, 8 BYTE-IDENTICAL to round 4's ON
  files (`l2624/r5mgr/status.txt`). Round-6 code: Novello pp 4, 5 ON equals round 5's ON file apart from row numbers (clefs
  changed 0, notes 0, red 22, not written 136, blue 100 -- the manager's diff and the lane's `m6.py`). STILL RUNNING AT FILING:
  Simrock pp 0, 4 off and on (the lane's), Brahms pp 0, 1, 4 and full-size pp 0, 2, 5, 9 on round-6 code (the manager's,
  `l2624/r6mgr/status.txt`).
- NOT VERIFIED: any plate outside the five plus Simrock. Seen and left for the ledger: on full-size Litolff the upright finder
  takes the B's inner balls as a second upright (4/0/7, 14/1/9); it reads right from the wrong ink.

## The ledger recounted BY CAUSE on the 20261223-night read, both publishers (2026-12-23 14:20; Opus, read-only, eight minutes; Sean: *"Let's start a recount of the loss ledger and then bring me the biggest causes"*; main's `loss_ledger` on the night's traced exports -- full-size Litolff pp 1, 2, 3, 5, 7, 8, 9 and Brahms pp 1, 4 -- no record loaded; the sort into causes is the agent's, OURS, nothing checked on the print; the manager read `table.fs_bra.txt` against the report; files `ledger-1223/` in the manager's scratchpad: `run.sh fs|bra`, `cause.py`, `fs/summary.txt`, `bra/summary.txt`, `causes.fs_bra.json`, `table.fs_bra.txt`, `table.old.txt`)
- TOTALS: Litolff 520 first losses + 320 hanging on them, 236 of the 520 written wrong PLAIN (hidden); Brahms 197 + 91, 91 hidden.
  Both agree with the bar-truth scorer on every kind and page.
- THE TABLE (first + hanging, Litolff | Brahms; hidden/blue/marked of the first losses):
  note length 32+63 | 9+24 (0/10/22 | 1/0/8); head placed a step or more off 60+42 | 5+17 (28/24/8 | 1/3/1); head not written,
  its ink taken by another mark 18+37 | 6+28 (9/0/9 | 1/0/5); tie not joined 60 | 12 (7/41/12 | 3/4/5); slur not joined 47 | 25
  (16/25/6 | 8/10/7); head not written, other refusal or never boxed 19+29 | 4+9; extra note 25+16 | 7+6; rest lost or wrong
  23+21 | 9+0 (13 hidden on Litolff); staccato 30 | 21 (23 | 17 hidden); a second's outside head written as the next note
  19+27 | 0 (all in red bars, eight bars); whole-bar rest written at a later beat 6+28 | 1+5; sign never read 18+17 | 4+1 (13 | 3
  hidden); words 23 | 16 (17 | 13 hidden); sign read as another sign 12+17 | 3+1; dynamic written where none is printed 15 | 13
  (13 | 8 hidden); slash 25 | 1 (lane 2.623 open; 21 hidden); accidental not carried through a tie 7+17 | 0; dynamic letters
  miscounted 17 | 5 (15 | 5 hidden); sf with the s not read 18 | 3 (14 | 3 hidden); sign bound to another note or left open
  14+6 | 0; dynamic not read 9 | 11; hairpin 2 | 18; extra rest 6 | 5; trill 5 | 4; accent 0 | 9; fermata 8 | 0; grace 0 | 6;
  clef 2 | 0 (lane 2.624 landing: p3 Bassoon 111, p5 Bassoon 157). Unsorted: none; "other refusal" 23 first losses (3%).
- ROLLED UP BY CAUSE (the agent's grouping): note length 128; head a step off 124 (40 of the 61 Litolff rows have the detector's
  box itself a step off and the pitch taken from the box; 19 are heads past the staff whose ledger lines were misread or not
  read); accidentals 117 in four situations; rests 93; dynamics 91 with nothing hanging and 66 HIDDEN, the most of any cause; ink
  taken by another mark 89 (a dynamic, accidental, word or slash claim refused the head 13 times; the detector boxed the head as
  a rest, accidental, fermata or dynamic 12 times); staccato / accent / grace / trill / fermata 83 with 63 hidden; ties 72;
  slurs 72; seconds 46.
- AGAINST THE 12-21 LEDGER ON THE 12-20 READ (Litolff; not comparable at the p7/p8 seam, 2.618 changed the pairing): head a
  step off 225 -> 102; head not written, other 157 -> 48; rests 124 -> 44; ink taken 109 -> 55; extra notes 91 -> 41; extra
  dynamics 39 -> 15; fermatas 19 -> 8. FLAT: accidentals' first losses 48 -> 51; not carried through a tie 7 -> 7 (2.611 landed
  -- NOT CHECKED why it did not shrink); length 103 -> 95; sf 18 -> 18; seconds 40 -> 46; slurs 46 -> 47. GREW: ties 43 -> 60
  (partly 2.621's blue curves, partly notes now written without their tie); staccato 25 -> 30. Brahms (old count a page read):
  accidentals 34 -> 9, rests 17 -> 10, ties 16 -> 12, slurs 19 -> 25.
- THE MANAGER'S CORRECTIONS TO THE AGENT'S "NEVER TRIED": the second's outside head was tried as 2.573 (12-16, the chord's other
  hollow head; not landed -- its cases died on the ledger ladder, a duplicate, worn rings); the dynamic letters were tried as
  2.107 (10-13: the ink picked the wrong letter on line-broken letters) and 2.602's probes on the letter count (12-19: none
  passed); note length was Probe AP (12-21, closed as not one situation).
- NOT VERIFIED: anything on the print; the reading "black head written as a half"; the seam rows (35 first losses, 16 of them
  dynamics, at p7 bars 216-222 and p8 bar 268); hanging rows sum 320 in the file against the summary's 314; a triplet's "3"
  cannot be counted (the ledger has no row kind for tuplets).

## The full re-gather 20261223-night, the Brahms half, against 20261220 (2026-12-23 14:30; the manager's run, `~/Desktop/ReEngrave-measure-raw-1223/report/run_brahms.sh`, both records extracted and exported by tree 3a381caed, serial, peak 18 GB a step, 25 minutes; outputs `report/brahms/`: `regather-report/report.report.md`, `truth/cmp.p1|p4.*` night against night, `truth/cmp_page.p1|p4.*` a clean page read on main 5a6ab8846 against the night, `new|old/judged.json`)
- THE NIGHT: Brahms pp 0-26 exit 0, 426 min, peak 15.4 GB, stalls 0 (the 12-20 night had two word-crop stalls on pp 1 and 4,
  so night against night OVERSTATES the gains on p1).
- HIS BARS, night against night. p4: pitch wrong -> right 11, ties unwritten -> right 5, slurs wrong -> right 4 (+1 seen ->
  right); right -> wrong 0, unwritten -> wrong 0. p1: unwritten -> right pitch 45, value 44, rests 15, ties 11, slurs 9, dynamics
  3, words 3, hairpins 4 (mostly the stall undone); WRONG WAY 5: Horn bar 22 an extra pp (plain) and a length 3 -> 2 (plain) on a
  note newly written; Horn bar 21 a bar rest written as a rest of four with an extra rest (in a red bar); Viola bar 18 an extra
  slur (marked). Not traced.
- HIS BARS, the clean page read against the night (the like-for-like check that the night reproduces a page read): p1 ties
  wrong -> right 2, p4 ties wrong -> right 3; nothing else moves; right -> wrong 0, unwritten -> wrong 0.
- JUDGED TILES: 197 right, 14 wrong on both nights; no tile moved.
- WHOLE MOVEMENT (change, not verdict): red bars 121 -> 86; bars with nothing read 50 -> 15; staves held out 3 -> 0; bars
  written plain 5,885 -> 5,880 of 7,182, with guesses 1,216, partial 71; clefs 688 read of 691, keys 667 read + 19 guessed, both
  nights; red + blue items 2,077 -> 2,116 (about 78 a page; more is written, so more is blue).

## 2.623, round 6 (2026-12-23 14:15; Opus lane agent, four hours twenty; STAGED GATHER; BUILT OFF behind `OMR_SLASH_READ_IN_ORDER_BY_INK`, an allow-list; branch `origin/lane-2.623-r6` head a98078c5c, merges clean with main; the lane's numbers except where marked; files `l2623/r6/` in the manager's scratchpad: `g/f0259.off|on.*`, `g/cmp.pN.*`, `replay/`, `mgr/cmp.pN.*` the manager's own compares): THE SLASH IN HIS ORDER AND FROM INK IS BUILT -- 17 SLASHES OF HIS GAINED ON THREE PAGES, NOTHING THE WRONG WAY
- CAUSE of what the build found that the dry run had not (the lane's): in his order the beams are read BEFORE the slash, so the
  old "a slash is not a beam" rule (2.407 r6) has no slash claim to set aside; handing the beam reader the head's-turn bars moved
  4 of 1,648 stems' beam readings on p5 (three to "cannot tell"), handing nothing moved one, so the build hands nothing.
  PROCESS LESSON: a dry run that keeps a later reader's saved rows cannot show what moving an earlier reader does to it; the
  replay on the pipeline's own inputs showed it before any gather.
- THE FIVE STEPS, each with a real-mark control that fails without it (`test_slash_in_order_2_623r6.py`, 31 tests, fixture
  `data_slash_in_order_2623r6.npz`; new module `slash_in_order.py`): (1) `page_heads.file_one_claims` -- a head with two thirds or
  more of its own ink on a straight slanted bar crossing a stem is declined; never a rounded head at its stem's end; a fused
  head holds the ink inside its oval (Brahms p0 heads 198/199 declined; full-size p7 head 292, 0.52, stays). (2)
  `word_ink.letter_parts(not_letters=)` -- a dynamic gives back only the band of a bar running on through a stem; never an f's
  curve or crossbar (Timpani 168; six other dynamics unchanged bit for bit). (3) the slash's turn gives way only to the claimed
  ink of earlier READ claims; `held_boxes` and the detector head boxes are not asked (Cello & Bass 53) -- a claim that names
  only a rectangle still counts as the ink inside it, WHICH IS A BOX. (4) `head_end_verdict(heads=)` -- the head end is where
  a claimed head's ink stands (Timpani 168; all 16 of his Brahms p0 boxes read). (5) the order: the slash right after the beam
  ink; `claim_order.check()` clean in both states. The one-side-or-both cut (0.5) is labelled ours, may only narrow. STILL BOX:
  the stem's ends are read from the stroke's box; the slash's own claim is settled as a rectangle.
- CONTROL LINE (the manager's `cmp`): the switch-UNSET export of full-size pp 0, 2, 5, 9 is byte-identical to the baseline
  `fs-title-1222/main2/f0259.musicxml`.
- HIS PAGES, switch off -> on (THE MANAGER'S OWN `score.py compare` on the lane's two files): p2 slash unwritten -> right 1;
  p5 slash unwritten -> right 6, lengths wrong -> right 2 (blue), an extra note gone 1; p9 slash unwritten -> right 10, extra
  notes gone 2; right -> wrong 0, unwritten -> wrong 0, right -> gone 0 on all three. 12 of the 17 slashes had been missing with
  no mark. The lane's counts: red bars 31 -> 29, notes not written 644 -> 647 (three detector head boxes on slashes, none a
  note of his), blue 470 -> 466, tremolos written 33 -> 51.
- TESTS: with the switch on the symbol set had 3 failures, none a real mark lost or a never broken (two tests of the old order,
  pinned to the switch off with a new assertion; one missing reach entry). The fast tier ran on c3306834a: unset 3 failed (the
  stale generated `ink-rules` page), on 5 failed (those 3 and two page-pass order tests); all five fixed in a98078c5c; THE WHOLE
  FAST TIER WAS NOT RE-RUN AFTER THE FIXES. Check 244.
- THE MANAGER'S FLAG: the switch-ON gather of four pages peaked at 17.8 GB against 9.7 GB with it unset (same pages, same
  length of run). Not explained; round 7 finds out before any landing.
- NOT VERIFIED: Brahms, Novello, full-size pp 1, 3, 7, 8 gathered with the switch on; one p5 stem whose beam reading is now
  "cannot tell"; an `OMR_CLAIM_ORDER` file in the old order is refused with the switch on. Left for the ledger: the stem at
  the crossing (Cello 168, 279, 281), Timpani 52, the three slashes read and not written.

## Probe BO (2026-12-23 14:45; Opus, read-only, eight minutes; Sean: "Yes, start the four probes"; STAGED; the cause "dynamics written wrong" of the 12-23 recount; the probe's counts from the boxes of the 12-22 gathered records matched to his truth cells, its dry run outside the pipeline; nothing checked by the manager; files `probe-BO/` in the manager's scratchpad, sheet `out/print/probe-BO/on_the_lines.png` on branch `probe-BO` cf4fc1d53): NOT YET -- THE LARGEST SITUATION IS A DYNAMIC PRINTED ACROSS THE STAFF'S LINES, AND THE DRY RUN FAILS AS 2.107'S DID
- CAUSE (the probe's): the written spelling is the detector's letter boxes read left to right by box centre in
  `adjudicate_dynamic` (twins merged by box overlap); the ink is never asked (it only picks a letter where one ink was boxed as
  two classes, and in 2.107's blue second look). On full-size Litolff the largest single situation is a wind dynamic set INSIDE
  the staff: the lines cut the letters, the detector never boxes the `s` or boxes one `f` or `p` two or three times. PROCESS
  LESSON: 2.107 met exactly this in October and filed it as a reader weakness; it was never counted as a situation and sat
  spread over three ledger causes.
- BOTH WAYS: Litolff on the lines 15 lost (10 of them `sf`), 11 right; Brahms 1 lost, 1 right. All 80 right `sf` printed clear
  of the staff have a detector `s` box. The 8 lost `sf` clear of the lines: 4 have an `s` box that ADJUDICATE drops as a twin of
  the `f` or moves to another staff (a box-overlap rule; Bassoons 39), 4 have none where the `s` touches a barline. Brahms's
  largest dynamics situation is another one (the `piu f` letters, 13 rows).
- WHAT THE SLASH LANE'S FINDING DOES NOT EXPLAIN: `word_ink.letter_parts` is the claim mask, not the spelling; a mask that
  swallows a neighbour's ink is not why `ff` is written `fff`.
- THE RULE (OURS, not his): a dynamic's letters are counted from their own strokes; a staff line passing through a letter is
  not a letter and does not cut one in two; never a stem, barline, flag or neighbouring note counted as a letter. His nearest
  words: 2026-10-13 "sf should be read as a dynamic - it is letters".
- DRY RUN (erase the line rows, restore a column where ink stands just above and below, count pieces; tuned once on these
  pages): Litolff reads 3 of 14 lost, abstains 2, wrong or unchanged 9, CHANGES 3 of 11 right; Brahms reads 0 of 1, changes 1 of
  1. FAILS. Erasing the lines leaves stubs and splits or fuses letters.
- WHAT WOULD HAVE TO EXIST FIRST: a reader that takes the staff lines out of letter ink locally and gives back the strokes that
  cross them (2.402 r5's `staff_line_rows` / `restore_on_lines` may serve), then a stroke reader for letters. CHEAPEST NEXT
  PROBE: the 4 `s` boxes that exist and are dropped as twins of the `f`.
- NOT VERIFIED: the on-the-lines reading of what the lost share (a look at crops); four Flute rows not in the dry run; nothing
  shown to Sean.

## Probe BM (2026-12-23 14:50; Opus, read-only, ten minutes; Sean: "Yes, start the four probes"; STAGED; the cause "a notehead placed a line or space off" of the 12-23 recount; the probe's own matching of written far heads to his notes and its dry run outside the pipeline; nothing checked by the manager; scripts in `probe-BM/` in the manager's scratchpad): NOT YET -- THE LARGEST SITUATION IS A HEAD BEYOND THE STAFF WRITTEN ONE PLACE OFF, AND THE DRY RUN CHANGES MORE RIGHT HEADS THAN IT READS LOST ONES
- CAUSE (the probe's): 43 of the 60 Litolff rows are heads BEYOND the staff one place off (26 hollow, 17 black); Brahms has 1.
  For these the place comes from the ledger count where it decides (`ledger_grid.find_note_line`, whose "on the line or in the
  space beyond" test uses the BOX's edge), else from the box's centre on the staff spacing continued outward
  (`position_and_clef_ledger_unread`). 2.593 reads a head's place from its ink only INSIDE the staff. Of 37 lost far heads
  traced, the box centre already stands at his place in 19 (the ledger count moved it off) and at ours in about 16 (the box is
  off and nothing reads the ink). PROCESS LESSON: this is the FOURTH probe to stop at the same step (AA, AC, AT, BM) -- finding
  the head's own ink and its own ledger lines at the head; no placing rule goes to a dry run again until that finder is shown
  to work on the RIGHT heads first. (The manager proposed this cause without naming AA, AC and AT: a prior-work miss.)
- BOTH WAYS: Litolff 48 one place off, 6 other, 914 right (134 left out of the dry run); Brahms 1, 1 other, about 297 right --
  the second publisher cannot test it. No likeness found that the lost have and the right lack (not hollow against black; not
  "a ledger line missed": 23 of 37 lost, about 406 of 750 right).
- THE RULE IS HIS ALREADY (page-facts 2026-10-27, "ledger lines are the ONLY far-head position witness"; a ledger line through
  a head with stubs on both sides means the head is ON it; a head outside the staff touches the outer line, touches a ledger
  line, or has one through it). Today's reader breaks it where the box edge or box centre answers.
- DRY RUN (lines re-measured at each head, sizes from the page's ink; the band shares chosen by the probe): Litolff reads 9 of
  37 lost at his place, writes 5 at ours, does not read 23, CHANGES 44 right and does not read 416 of about 780; Brahms reads 0
  of 1 and changes 16 of 297. A variant by the head's extent is worse (124 and 34 right changed). FAILS: two heads a third
  apart touching one ledger line from either side read as "on" it; a slur or neighbour touching the head lengthens its ink;
  the stubs beside a head are short on Litolff and are not found (Study AC's finding holds at full size).
- LEFT: 17 Litolff rows -- 9 hollow and 5 black INSIDE the staff, 3 far heads two or more places off.
- NOT VERIFIED: nothing on the print; the probe's right counts carry chord-matching noise (255 "right" heads whose box sits at
  neither place); no sheet, no branch.

## Probe BN (2026-12-23 14:50; Opus, read-only, ten minutes; Sean: "Yes, start the four probes"; STAGED; the cause "a notehead not written because another mark took its ink" of the 12-23 recount; the probe's counts on the 12-22 gathered records against his truth, its dry run `probe-BN/dry.py` outside the pipeline; nothing checked by the manager): LANE, SIZE 8 -- A HOLLOW HEAD TOUCHING AN f OR ff IS GIVEN TO THE DYNAMIC; THE DRY RUN READS 8 OF 8, CHANGES 0 RIGHT, INVENTS 0, WITH FOUR SECOND BOXES TO CHECK IN THE PIPELINE
- CAUSE (the probe's): two box-led rules give the head's ink to the dynamic. ADJUDICATE `on_a_dynamic_letter` looks only at
  heads whose box sits 40% or more inside a detector letter box (some of those boxes are 5.1 to 7.4 spaces tall), then asks
  whether the widest filled spot of ink is 0.9 to 1.1 spaces across -- a cut measured only on BLACK heads (1.13 to 1.27); a
  hollow head's ring measures 0.52 to 0.72 and is read as a letter's stroke. And the dynamic's word claim
  (`word_ink.letter_parts`) keeps every short row of ink inside its box as letter (the slash lane's fault). PROCESS LESSON: a
  cut measured on one kind of mark was applied to every kind; hollow heads were never in the measured population.
- BOTH WAYS (full-size pp 1, 2, 3, 5, 7, 8, 9; Brahms pp 1, 4; every head box on a dynamic's letter box or letter ink): LOST
  Litolff 7, all at the bar's first beat -- Bassoon 94, Violin 94, Viola 94, Cello 168, Clarinet 296, Bassoon 296 (hollow),
  Violin 268 (black); Brahms 1, Clarinet 69 (hollow). RIGHT today in the same situation 5 (4 + 1). Letter pieces rightly
  refused today 12 (6 + 6: a letter's tail or hook boxed as a head, slivers boxed twice).
- THE RULE IS HIS: 2026-12-02 "My gut is that it should go to whichever symbol would be harder to read without the ink. Since
  words are pretty easy to read, I think they should give up the ink?", and "Yes" to ours -- where a dynamic's ink runs into a
  notehead the touching ink is the NOTE's. OURS, the wording for this: a head whose own ink is a filled oval, or for a hollow
  head a ring closed round paper, keeps it and the letter gives it up; never ink with neither (a letter's tail or hook); never a
  box holding 40% or more of the letter's ink (a p's bowl). It only gives ink back; a worn open ring stays as today.
- DRY RUN, ink only: Litolff reads 7 of 7, the 5 right unchanged, the 6 letter pieces still refused (0 invented); Brahms 1 of 1,
  6 letter pieces still refused. AT RISK: four SECOND boxes of the same heads (filed on the neighbouring staff: Bassoon 94,
  Cello 168, Timpani 168, Brahms Clarinet 69) are no longer refused -- whether the same-mark and nearer-staff rules keep them
  unwritten needs a check in the pipeline. Hanging marks that could come right: at most 20 of 37 (Litolff), 1 of 28 (Brahms).
- NOT REACHED: the 12 rows where the detector boxed the head as another kind (the head never has a head box); `ff` written
  `fff` in the same bars (p3 bar 94: three `dynamicF` boxes, two letters and one over both, spelled as three letters --
  `adjudicate_dynamic`, another reader).
- NOT VERIFIED: the four second boxes; the cuts (filled oval 1.1 spaces, hole 0.1 square spaces) are from our own pages and may
  only narrow; the harm population is small (about 17 cases); nothing on the print.

## Probe BP (2026-12-23 14:52; Opus, read-only, ten minutes; Sean: "Yes, start the four probes"; STAGED; the cause "a second's outside head written as the next note" of the 12-23 recount; the probe's trace on the 12-22 page reads and its dry run on the saved ink rows, `probe-BP/dry_rows.json` in the manager's scratchpad; nothing checked by the manager; no raster looked at): LANE -- GATHER ALREADY READS BOTH HEADS OF THE SECOND FROM THE INK; NOTHING DOWNSTREAM USES IT; THE DRY RUN READS 13 OF 14, CHANGES 0 RIGHT, INVENTS 0
- CAUSE (the probe's): the along-the-stem half-note reader (2.610 / 2.614, `half_note_heads_along_stem`) walks one stem and
  finds both heads of a hollow second -- neighbouring places, one on each side, the higher on the right. But
  `adjudicate_half_note_head_place` deliberately abstains `half_note_second_left_as_it_is`, and which heads sound together is
  decided from BOXES alone (`rhythm.adjudicate_event`: box x-centres within 0.6 of a head width plus the 2.300 second join on
  box centres; export's `voicing._second_group`). The left head of a hollow second is usually boxed two or three times (cut by
  its staff line or a tie end) or a place off, so the box test splits the chord and the outside head is written at a later
  beat. PROCESS LESSON: when an ink reader lands, every decision about the same fact has to read it; parking the case at the
  consumer kept the box decision and the loss.
- NOT 2.573: that lane hunted outside heads never boxed; here every outside head is boxed, kept and pitched right, and is lost
  only at the grouping.
- BOTH WAYS: Litolff hollow seconds 14 -- lost at the grouping 9, lost to a refused head 1 (Oboes 48), chord written a pitch off
  2 (Oboes 49, Oboe 294), right 2; Litolff black seconds 10, all grouped right; Brahms 1 hollow second (Horn 69), right. Of
  the 9: 7 have a left head carrying two or three boxes, 1 a single box a place low (Horns 48), 1 above the staff where the ink
  reader is silent by design (Flute 230).
- THE RULE IS HIS: 2026-10-26 "stem shares seconds which put note heads on both sides of the stem"; 2026-11-13 "Yes, always"
  (the higher note on the right; higher on the left is two voices); 2026-12-22 "any 2 notes that are a step away will always be
  on opposite sides of the stem"; on a wind or brass staff written as two voices at that onset (2026-12-14). NEVERS: two heads on
  the same side; higher on the left; heads reached from two different stems; beyond the staff (ledger lines place it); a black
  head (already right by its boxes).
- DRY RUN on the saved ink rows: Litolff fires on 14 units, 13 his seconds, the 14th (Trumpet 102) refused by two nevers; READS
  13 of 14 -- 8 of the 9 grouping losses plus Oboes 48's G5, Oboes 49's F5, Oboe 294's G5; changes 0 right; invents 0 (control:
  422 neighbouring single notes a place apart and about 300 other multi-head units, none pulled into a chord). Brahms fires
  once, on Horn 69, rightly; changes 0, invents 0. Would come right: 17 of the 19 first losses, up to 26 of the 27 hanging, 8
  of the 9 red bars, plus 3 losses counted under other causes.
- WHAT A LANE WOULD CHANGE: a wiring change at ADJUDICATE -- `Q.EVENT` and export's voicing grouping read the ink unit, and the
  abstention in `adjudicate_half_note_head_place` is lifted for one-stem opposite-side seconds. Two rows cross another rule's
  verdict (Oboe 294's G5 taken by the far-head reader; Oboes 48's G5 box refused).
- LEFT: Flute 230. NOT VERIFIED: whether the hanging ties come right and the red clears; Brahms at ADJUDICATE; Litolff only --
  the second publisher has one case.

## Probe BR (2026-12-23 afternoon; Opus, read-only, nine minutes; Sean: "Open the 2 lanes and start the 3 probes"; STAGED; the cause "a tie not joined" of the 12-23 recount; the probe's trace on the saved binder runs and the written file, dry run `probe-BR/dry.py` in the manager's scratchpad; nothing on the print; nothing checked by the manager): NOT YET -- THE CLEAN SITUATION READS 3 WITHOUT INVENTING; THE LARGER ONE, A TIE ON A CHORD OF TWO PLAYERS, STILL HAS NO RULE
- CAUSE (the probe's): most ties lost with both notes right stand on a staff two players share: the tied note is in a two-note
  chord and two ties sit side by side; the binder puts the arc on the chord's OTHER note, or reads the two notes' heights from
  different sources and refuses "same". PROCESS LESSON: the 72 ledger rows are not 72 ties -- 16 are "seen arc" rows counting
  the same tie twice and at least 3 are ties we wrote where he has none; and the ledger spells Eb6 where the file's note list
  spells E-6: normalise before any dry run.
- WHAT NONE OF 2.595 / 2.608 / 2.620 / Probe AN LOOKED AT: the binder's same-height test reads each end's note from a different
  source than the one the file writes the pitch from (five lost ends: "geometry" or the half-note reader at one end, the
  ink-place reader at the other; three: both ends from ledger lines, equal places, box centres over a quarter space apart).
  Each end's note is chosen by BOX distance from the traced end; tie against slur by box centre or extent, not by the written
  place.
- THE CLEAN SITUATION, both ways (an arc joined at both ends, both notes written at one pitch, no written note between, not
  written as a tie): Litolff 12 arcs -- 9 his ties lost (Flutes 44, Horns 53, 54, Horn 101, 103, Viola 251, Bassoon 254, Trumpet
  297, 298), 2 his ties on notes we wrote a semitone off, 1 his slur on a note we guessed wrong; right in the same situation 324
  (Litolff), 147 (Brahms); Brahms lost 0.
- THE RULE IS HIS: 2026-10-09 "two notes of one pitch can only be a tie"; "of stacked arcs the nearer is the tie". OPEN BOUNDARY,
  not asked: may a note whose pitch is our GUESS carry a blue tie?
- DRY RUN: with no guard reads 9 of 9, changes 0 right, INVENTS 1 on each publisher; with both pitches plain and the stacked-arc
  guard reads 3 (Flutes 44, Viola 251, Bassoon 254), invents 0. Only the guarded version passes, at size 3.
- LEFT, the larger part: a tie put on the other note of a chord, about 13 Litolff and 2 Brahms rows, often plain (Flute 94, 251,
  296, Bassoon 251, Flute 244, Horn 102, Horn 89, Timpani 251, Flute 288) -- the question 2.595 round 9 and 2.620 could not
  settle; ties across a line break with two candidates 4 | 2; the other player's head counted as a note between 6; an end left
  open 4. WHAT WOULD HAVE TO EXIST FIRST: which chord note each arc end TOUCHES, read from the arc's own ink tip, and the count
  of right chord ties beside the lost.

## Probe BS (2026-12-23 14:57; Opus, read-only, nineteen minutes; Sean: "Open the 2 lanes and start the 3 probes"; STAGED; the cause "staccato and accents written wrong" of the 12-23 recount; the probe's trace on re-adjudicated 12-22 page records and its dry run from the dot's own ink, `probe-BS/` in the manager's scratchpad; sheet on branch `origin/probe-BS` 82ff172f6, `out/print/probe-BS/`, NOT yet put to Sean; nothing checked by the manager): LANE, SMALL (11) -- A "STACCATO" THAT IS ONE PIECE WITH A LARGER MARK (the knob of an f or sf); THE LARGER GROUP, A REAL DOT BOUND TO THE WRONG NOTE (about 20), NEEDS ITS OWN PROBE
- CAUSE (the probe's): `adjudicate_dot_role` (`rhythm.py`) decides "staccato" from where the BOX sits and nothing else: any
  small-dot box centred over a head and at least 0.75 sp above or below it, with no limit on how far; the note is the head whose
  box centre is nearest; the dot's ink owner is asked only when no head is found, and 2.243 chose never to overturn a decided
  role. So the top knob of an f or sf under the staff becomes a staccato on the note above. `Q.AUG_DOT` pools both dot classes:
  the recount's "13 written with no staccato box" are `augmentationDot` boxes turned into staccatos, written by
  `export._place_dot_role_marks`. PROCESS LESSON: a ledger reason is a claim -- "written from no box of its kind" meant an
  augmentation-dot box, and the Brahms accents' "no detector class" was wrong (`loss_ledger.py` has no family for accents).
- BOTH WAYS (12-22 page records, seam rows set apart): Litolff 28 wrong staccatos -- one piece with a larger mark 10 (8 f/sf
  knobs, 2 pieces of a tie or beam), specks 6, full stops of words 3 ("Vcl.", "cresc."), real dots on the WRONG NOTE 9; right
  105. Brahms 12 wrong -- one piece with a larger mark 1, real dots on the wrong note 11; right 294. Lost, never boxed: Litolff 9,
  Brahms 14 (a GATHER situation of its own).
- THE RULE: a staccato is a small round dot standing on its own, just above or below its note; a dot that is one piece with
  another mark is never a staccato. Sean's nearest ruling, 2026-10-09: "a dot can not fully or mostly overlap a flag but it can
  touch it"; a staccato may touch a staff line (2026-11-26), so staff lines are removed before measuring. Extending the flag
  ruling to letters is OURS and not put back to him; the sheet's question: "Is the mark inside the red box a staccato dot? If
  not, what is it?"
- DRY RUN from the dot's ink (staff lines and stems removed; the head still found by its box): Litolff removes 10 of 28 wrong,
  changes 0 right, invents 0; Brahms removes 1 of 12, changes 1 "right" (p4 4/1/1/4, on the crop also an f knob, right only
  because a chord counts once). TRIED AND DROPPED: a smallest dot size and a distance limit removed 17 on Litolff and changed 19
  right on Brahms, whose dots are smaller -- a cut from one plate that does not travel.
- ACCENTS are read and then dropped, not "never read": Brahms p4 holds 14 of his, the detector boxed 16 `articAccentAbove`; 5
  right; 8 (Cello and Contrabass bars 59-62) abstained at `articulation_owner` with `no_notehead`; 1 (Violin 68) with
  `stem_direction_unread`. One situation for a later probe.
- LEFT: about 20 real dots bound to the wrong note (Litolff 9, Brahms 11) -- the note is chosen by nearest box centre; not
  traced. NOT VERIFIED: bars where we wrote staccatos and his truth has none at all (Litolff 10, Brahms 16) were not judged.

## The blue guesses studied BY CAUSE (2026-12-23 15:10; a Fable agent, read-only, twenty minutes; Sean: "Can you have a fable agent look at our blue guesses and see if it can come up with some causes for why those are just guesses and how we can turn them black. Just propose suggestions."; STAGED; the 20261223-night whole-movement files and his nine truth pages; scripts in the manager's scratchpad `blue-study/` (`rescore.py`, `master.py`, `truthtab.py`, `keywit.py`, `doubling.py`, `column.py`); PROPOSALS ONLY, nothing built, nothing checked by the manager)
- IN ONE LINE (the study's): on his nine pages about nine blue items in ten are right (Litolff 1,131 right | 131 wrong; Brahms
  305 | 23). About a third of blue notes are blue for something UPSTREAM of them (a clef, a key, a sign earlier in the bar, the
  bar's count), not for their own ink; most of the rest were read once from ink and lack a SECOND WITNESS, not ink.
- CAUSES, whole movement, blue notes and rests by first reason (Litolff | Brahms; right | wrong on his pages):
  beat of a note kept in a bar with a red gap or a wrong count, inherited, 130 | 393 (61 | 13; EXPORT `onset_from_partial_bar_*`);
  which sign, on the sign's own note, own, 132 | 424 (67 | 17; `accidental_family`); line or space where two places fit and the
  second look chose, own, 359 | 37 (159 | 21 -- the PLACE right 179 of 180; `head_place_second_look`); notes under a clef filled
  from other systems, inherited, 265 | 0 (39 | 2; INFER `fill_clef_gap`); head at a stem's end by ink only, own, 143 | 74
  (56 | 17); length from shape, own, 72 | 167 (28 | 6); whole rest found in a bar holding other boxes, own, 56 | 157 (34 | 0);
  a guessed sign carried along the bar or over a tie, inherited, 63 | 131 (42 | 11); line or space where no ink reading fits,
  own, 75 | 115 (18 | 12); length or voice settled by the bar, 53 | 84 (20 | 3); notes under a key filled for the part,
  inherited, 58 | 67 (48 | 2; `fill_part_key`); far head with ledger lines unread, own, 82 | 42 (15 | 26); clef carried past an
  unread mark, inherited, 14 | 4 (1 | 13). Besides: blue curves 158 | 161; blue dynamics and words 28 | 113.
- SUGGESTIONS, by reach ("wrong turned black" = his judged blue-and-wrong marks it would have turned black):
  1. UNDER A FILLED CLEF, FLAG THE CLEF, NOT THE NOTES. Reach 214 | 0. His ruling exists and is NOT true in the file today:
     2026-12-22 "Just the clef in blue - I know that will impact everything on that line, but if the other notes are on the right
     spaces or line that I don't wanna lose that information to a Blue reading"; `export.guess_of` still paints every note whose
     pitch rests on an inferred clef (eight Litolff staff-lines, pages 4, 7, 9, 15). Stays blue: notes after an unread clef-like
     mark; any note with its own doubt. Wrong turned black 1 (Viola 212, a flat nobody read -- not the clef). Prior: 2.257,
     2.481.
  2. SHARPS AND NATURALS READ FROM INK ALONE GET A READ BAR. Reach about 30 | 80 signs plus the notes carrying them (a guess).
     Ink-only naturals 14 of 14 right, sharps 11 of 11; flats stay blue (3 of 4). His 2026-11-04 "All 12 are naturals" set the
     stagger bar; the fused-ink reader files it and withholds it as the margin. Needs a third publisher before any flip. Wrong
     turned black 0.
  3. THE SCORE COLUMN CONFIRMS A KEPT NOTE'S BEAT. Reach about 12 | 70 before the gap, 72 | 60 after it (a guess). Dry run: the
     column agrees 53 right, 2 wrong. Wrong turned black 0 before the gap, 2 after it (so notes after a gap stay blue unless the
     gap holds no sign). ASK HIM: "When a kept note lines up with other instruments' notes on the same beat, may it be black?"
  4. ANOTHER INSTRUMENT'S NOTE CONFIRMS LINE OR SPACE. Reach 104 | 10 plus 16 | 17. Where another concert-pitch staff plainly
     plays one of the head's two places at that moment the written place was right 58 of 58; wrong places turned black 0 (seven
     wrong items of other causes sit on those notes). No prior attempt found. ASK HIM: "May another instrument's plain note at
     the same moment confirm a line-or-space?"
  5. UNDER A FILLED KEY, FLAG THE KEY ONCE. Reach 48 | 65. OURS by his clef words. ASK HIM: "Same for a guessed key signature:
     just the key in blue?" Wrong turned black 2, both in one red-marked bar.
  6. A FOUND WHOLE REST IS PLAIN WHEN THE BAR'S OTHER BOXES ARE NOT THIS STAFF'S. Reach about 22 | 65 (a guess). 17 of 18 traced
     held only another staff's heads or refused boxes; all right. His 2026-10-01 "If it finds it then the bar is complete."
     Wrong turned black 0.
  7. A FLAT WHOSE BOWL READS AS A SECOND UPRIGHT. Reach about 15 | 25 (a guess); 14 of 14 right. Wrong turned black 0.
  8. NOTES AFTER A CARRIED CLEF LOSE THE KEY'S FLATS (Bassoon 111-112 written B, E, A natural in three flats): 14 | 4 notes that
     would become RIGHT, not black. Seen in the file only.
- WHAT SHOULD STAY BLUE: far heads with unread ledger lines (15 | 26); heads no ink reading fits, without a second witness;
  stem-end heads; signs where ink and label disagree (above all where the key says natural and we wrote a flat or sharp: 3 | 10);
  stemless black heads (his 2026-12-09); notes after a red gap; curves with an end not joined; dynamics with an unread letter;
  a guessed sign carried along the bar (11 wrong).
- NOT VERIFIED (the study's): Litolff traces used the 12-22 page records matched to the 12-23 file by glyph id; whether the clef
  itself is flagged on all eight filled staff-lines; Brahms beyond pages 1 and 4; the column dry run skipped rests; blue curves,
  dynamics, stem-end heads and near-places heads were counted, not traced.

## Probe BT (2026-12-23 15:15; Opus, read-only, ten minutes; Sean: "go ahead and start the probe on the larger group of real dots on the wrong note"; STAGED; reused Probe BS's saved records; scored by the checker's own rule on the written file, `probe-BT/` in the manager's scratchpad (`dry.py`, `evalmv.py`, `bars.py`); no sheet made, nothing pushed; nothing checked by the manager): NOT A LANE ON ITS OWN (about 4) -- THE "ABOUT 20" WAS A DOUBLE COUNT; FOLD IT INTO PROBE BS'S LANE AS ITS SECOND RULE
- CAUSE (the probe's): `adjudicate_dot_role` tries the heads of the dot's own staff first, picks the nearest box centre and has
  no limit on how far. A dot printed between two staves is boxed in BOTH staves' strips, so the copy in the wrong strip goes to a
  home head 2 to 9 sp away although a head of the other staff stands within 1 sp of it. PROCESS LESSON: Probe BS counted dots in
  the record -- one printed dot boxed in two strips counted twice, and copies landing on notes that carry their own staccato
  counted as errors; a group's size has to come from the CHECKER'S ITEMS on the written file.
- THE CHECKER TODAY (rebuilt from the file's note stamps; matches the score files): Litolff right 77, unwritten 9, extra 24;
  Brahms right 191, unwritten 14, extra 9.
- BOTH WAYS (a real round dot where some head stands nearer its ink, 0.1 to 0.9 sp, than the head it was given, 2 to 9 sp; the
  ranges do not overlap): Litolff 18 of 124 dots -- lost 1 (Oboe 103), 1 not confirmed (Bassoon 233, a dot-sized mark by a pp), 2
  hanging on misread notes (Violin 95), the rest harmless (the far note carries his staccato anyway); Brahms 58 of 311 -- lost 3
  (Cello 71 twice, the viola's staccatos; Trumpet 70, gone to the timpani), 1 hanging on a note (Horn 68), 53 harmless.
- THE RULE IS HIS: a staccato belongs to the note whose head stands nearest it, above or below, on either staff; never to a
  farther head while a nearer one stands in the same column. 2026-10-12 "stacato mark belonging to the staff above"; 2026-10-07
  "9 belongs to viola staff"; 2026-12-22 "attached to a specific note". Dot and head placed from their own ink (5 Brahms heads by
  box where the ink was not found); "same printed head" by box overlap, for identification.
- DRY RUN: Litolff moves 18, extras 24 -> 22, right 77 -> 77, changed 0, INVENTS 2 (the full stops of "cresc." and "Vcl." moved
  onto the staff below: an "is this a dot at all" refusal has to run first); Brahms moves 58, extras 9 -> 5, unwritten 14 -> 13,
  right 191 -> 192, changed 0, invented 0.
- THE BARS WITH OUR STACCATOS WHERE HE HAS NONE (Litolff 21, Brahms 5) are mostly NOT this: Litolff f/sf knobs 8, full stops 3,
  specks 4, pieces of other marks 5. FOUR TRUTH QUESTIONS for Sean, not yet put: the ink shows a dot at a note where his truth
  has none at Brahms Viola 70 beat 2.5, Cello 78, Contrabass 76, Clarinet 78.
- ONE LANE, NOT TWO: in `adjudicate_dot_role`, first "is this a dot at all" (Probe BS's knobs, plus full stops), then "which
  note" by the nearest head's ink across both staves; underneath both, each dot is decided once per STRIP, not once per printed
  dot. Size by the checker: of Litolff's 24 extras, knobs 8 + full stops 3 + this 2; Brahms 4 extras + 1 unwritten.

## Probe BQ (2026-12-23 15:25; Opus, read-only, thirty-nine minutes; Sean: "Open the 2 lanes and start the 3 probes"; STAGED; the causes C08a/C08b of the 12-23 recount; his bar truth against the 12-22 page reads re-adjudicated; dry run by two monkeypatches, `probe-BQ/` in the manager's scratchpad (`dry.py`, `an2.py`, `diff.py`); no sheet, no branch; nothing checked by the manager): LANE, SIZE 14 (Litolff; Brahms 0) -- THE RESTING PLAYER'S WHOLE REST IS ALREADY READ RIGHT FROM ITS INK; TWO WIRING FAULTS THROW THE READING AWAY
- CAUSE (the probe's): on a staff two players share, the resting player's whole rest hangs from a line other than the usual one.
  His line-and-side rule (2.531; 2026-12-15 "If it's below a line, then it's a whole") measures "hangs" on every one. Then:
  (a) ADJUDICATE -- the page-box rest claim (2.269) records its owner as `whole_rest` but sets no `family`; `rhythm._page_ink`
  falls back to the claim's stroke list, the family reads as text like "[2332]", `_rest_by_line_and_side` sees no "rest" in it,
  takes the ink for another mark's and abstains: `rest_stands_where_no_rest_hangs`, 10 of its 11 rows. (b) EXPORT -- a decided
  whole rest among notes gets its own voice only through `_own_voice_from_written_events` (2.257), which needs the notes to fill
  the bar, a chord, and no stem down; Litolff flutes are stemmed down and any other slip in the bar fails it, so the rest stays
  in the notes' line at its BOX's x and holds four beats: "written at a later beat". PROCESS LESSON: two readers named the owner
  differently (`owner` against `family`) and the fallback turned "not filed" into "another mark's"; no control ever had a real
  rest whose own claim was present.
- 2.600 (ON) reads only blocks with no rest box; every one of these has a `restWhole` box, so none went through it. At Flute
  167 its search read the same block a second time and the own-voice rule, seeing two rests, refused both.
- BOTH WAYS, from his truth (every shared-staff bar written `notes || R`): Litolff pp 1,2,3,5,7,8,9 -- 105 bars, right 87, lost
  18 (5 written in the notes' line, 13 never written); Brahms pp 1,4 -- 8 bars, right 8, lost 0 (Horn 8, the one Brahms C08b row,
  is not this: quarter rests in both voices).
- THE RULE IS HIS: a whole rest hanging below a line in a bar where the other player plays is that player's whole bar -- from
  beat 1, in its own voice, sized to the meter. "A whole rest means the BAR whatever the meter"; the 12-15 rectangle ruling;
  2026-12-18 on Oboe 167 "Yes whole rest". NEVER written into the playing player's line; never a rest from ink a head, word or
  dynamic owns; one printed block seen twice is one rest (2026-11-17). No question arose.
- INK OR BOX: whole against half from ink; where the rest stands in time from its BOX (its x among the notes) -- the lane makes
  that the bar, by the rule.
- DRY RUN (the claim's owner taken as its family, for rest owners; the own-voice step without its chord, stem-down and
  fills-the-bar conditions; one rest where the box and 2.600 read the same block): Litolff reads 14 of 18, 14 bars lost -> right,
  no other bar changed, 0 right -> wrong, 0 invented; Brahms 0 bars changed. Hanging (by hand): about 14 of the 28 (Oboe 268's
  13 slid notes back on their beats).
- LEFT, to the ledger: Flute 160 (boxed as a quarter rest); Flute 284 (the ink claimed by a real dynamic); Clarinet 277 (decided,
  not written, not traced); Clarinet 163 (an eighth rest at the bar's start never read -- the first cause there, 12 of the 28
  hanging marks). NOT VERIFIED: the ledger not re-run on the dry-run files; other owners also fall back to the stroke list (not
  measured); Oboe 268's bar holds 9 quarters in 2/4 in his carried truth; no third publisher.

## 2.625, round 1 (2026-12-23 afternoon; Opus lane, 87 minutes; `origin/lane-2.625` 6e9e20a01; switch `OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, an allow-list, OFF; STAGED; the lane's own re-adjudications of the saved page records and its compares in the manager's scratchpad `l2625/g/`; the manager checked only the branch head and the switch's predicate): BUILT, NOT CLEAN YET -- 8 RED BARS CLEAR AND THE TIES COME RIGHT, BUT THREE ROWS ON p9 GO THE WRONG WAY, ONE OF THEM HIDDEN
- CAUSE (the lane's, verified in the code): GATHER already reads both heads of a second along one stem (2.614); THREE later
  steps still went by boxes -- ADJUDICATE refused the pair (`half_note_second_left_as_it_is`); `Q.EVENT` and EXPORT grouped heads
  by box x, so the head on the stem's far side became a later note; and the ARC BINDER counted the second's other head as a "note
  between", turning the tie into a slur (the probe had not seen this third one). PROCESS LESSON: a GATHER read pays only when
  every later stage reads the same unit -- wiring a read through means listing every function that decides "same event".
- BUILT (each with real-row controls from f0259 / f013 that fail with the switch off; 23 tests): (a) ADJUDICATE
  `position.adjudicate_half_note_head_place` no longer refuses a one-stem opposite-side second, each head keeps the place the ink
  walk read; (b) `rhythm._join_ink_seconds`: heads of one ink unit are one event; (c) EXPORT: one chord, and on a wind staff the
  lower voice from the stem walk, never the box y; (d) `ownership._page_binding`: the second's other head is never a "note
  between" for a tie on its partner. Predicate, from ink: exactly two heads one place apart, opposite sides, the higher on the
  right, neither contested, both inside the staff, exactly one stem walk reaching both. Trumpet 102 stays refused.
- SWITCH UNSET: the three Litolff exports byte-identical to the baseline; Brahms equal but for run serial numbers. Switch ON:
  f078 and Brahms byte-identical to off.
- WHAT MOVED, switch ON (the lane's compares): red bars f0259 31 -> 24, f013 23 -> 22; blue 470 -> 460, 358 -> 355. p1: Horns
  48 pitch and length right, the extra note gone. p2: pitch +2, extras 2 gone, ties wrong -> right 5 (2 of them hidden) and
  unwritten -> right 2, slurs wrong -> right 4, wrong way 0. p9: pitch and length unwritten -> right 5 each, extras 5 gone, ties
  wrong -> right 2 and unwritten -> right 3, slurs wrong -> right 5. pp 3, 5, 7, 8 and Brahms pp 1, 4: nothing moved.
- WRONG WAY: p1 Horns 48 D5/E5 ties unwritten -> wrong in a marked bar (newly written notes; the arc at the system's edge is
  unread as today); p9 Horn 293 slur right -> wrong in a marked bar (the 293 D5 box is refused `head_cut_piece`, in 2.626's
  fenced function); p9 Horn 293 E5 tie unwritten -> wrong HIDDEN (probably the same refused D5; NOT traced); p9 Oboe 293 G5 tie
  unwritten -> wrong in a marked bar (the note waits on an unbound accidental). One more note not written: the whole-note box
  9/1/4/6/8 now abstains on its value (not traced). The hidden row fails the landing criteria as they stand.
- TESTS: the symbol's set with the switch ON 3,663 passed, 1 failed (the reach test: the new module not accounted for; fixed);
  fast tier ON and unset each 14,536 passed, 3 failed (the rule page did not name the new module; fixed). The whole fast tier
  was NOT re-run after the two fixes. Check 244; `flow_map --check` current. The branch is behind main, not merged.
- LEFT, to the ledger: Horns 49 and 50 are tagged two voices and then untagged
  (`bar_untagged_a_tie_or_slur_would_join_two_voices`) and written as a one-voice chord, which the checker scores right though
  his 2026-12-14 rule says two voices; Oboe 294 (the far head left to its ledger lines); Oboes 49, 50, 293 (unbound
  accidentals); Oboes 48 G5 (box refused); Clarinet 94 (one box for two heads); Flute 230 (above the staff).

## 2.626, round 1 (2026-12-23 afternoon; Opus lane, 131 minutes; `origin/lane-2.626` 621a02b10; switch `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING`, an allow-list, OFF; STAGED ADJUDICATE only; the lane's own re-adjudications of the saved page records; nothing checked by the manager beyond the branch head): BUILT -- FIVE HOLLOW HEADS ON A DYNAMIC ARE WRITTEN AND NO LETTER PIECE IS; NOT CLEAN YET -- FOUR NEWLY WRITTEN NOTES ARRIVE WRONG (two plain), EACH FROM ANOTHER READER'S CAUSE
- CAUSE (the lane's, verified in the code): whether a head on an f is the letter's stroke is decided by the widest FILLED disc
  of ink in the head; the cut (0.9, or 1.1 for a head fully inside the letter's box) was set 2026-10-09 (1ce074a60, the lane
  that added `on_a_dynamic_letter`) on BLACK heads only -- Sean's 9 tiles plus 13 heads, real heads 1.13 to 1.29 against f hooks
  0.66 to 0.84. A hollow head's "disc" is its ring's thickness (0.52 to 0.73), so every half note touching an f was read as a
  stroke. PROCESS LESSON: a cut measured on one kind of mark was applied to every head-classed box; a rule that carries a size
  names which kinds of mark were in the measured set.
- THE RULE (ours): a head the detector names half or whole whose own ink closes a ring round paper keeps that ink and the
  letter gives it up. NEVER a tail or hook (no closed hole); never a box holding the letter's body (the 0.4 share, unchanged);
  a worn open ring stays as today; no page size filed = cannot tell = today's answer; black heads untouched. INK: the ring
  (GATHER's `interior_white.hole_share`), the letter's share, the floor from the page's own head size (`Q.PAGE_SIZE`); BOX: the
  class, to know what to look for. Both sides of the floor (0.05 of the page's head): kept rings 0.083 to 0.239; all 12 letter
  pieces 0.000. Labelled a cut that may only narrow.
- CONTROLS: 20 tests on a fixture of real page crops (three hollow heads kept: Bassoon 94, Clarinet 296, Brahms Clarinet 69; one
  black head as today; three tails or hooks refused; the p's bowl of his tile 10 refused; a worn open ring as today; no page size
  = today). With the rule removed 7 fail.
- THE FOUR SECOND BOXES (the probe's open risk): none is written as a second note (three are owned by the neighbouring staff,
  the fourth is not written). Brahms Clarinet 69: the half-head box is kept, the whole-note box of the same ink stays refused.
- SWITCH UNSET: all four exports byte-identical to the baselines. SWITCH ON: pp 1, 2, 7, 8 and Brahms p1 unmoved; no dynamic
  changed spelling; red bars unchanged. Notes unwritten -> right: p3 2, p5 1, p9 1 (and one slur wrong -> right on p9). Right ->
  wrong 0. NEWLY WRITTEN AND WRONG, four rows: Clarinet 296 written A4 PLAIN where his is G#4 (the ink-place reader says one
  place, the half-note reader the next, and the sharp beside it is unbound); Bassoon 94 D4 written without its tie, PLAIN;
  Bassoon 296 tie unread in a marked bar; Brahms Clarinet 69 written C6 blue where his is C#6 (the accidental read as a
  natural). The two plain rows fail the landing bar as it stands.
- TESTS: the symbol's set with the switch ON 3,989 passed, 0 failed; fast tier ON and unset each 14,534 passed, 1 failed (the
  flag-docs check could not read the new row; fixed, 17 flag tests pass; the whole tier NOT re-run after that doc fix). Check
  243 (`Q.PAGE_SIZE` now has a reader past GATHER); `flow_map --check` current.
- A LIKENESS TO CARRY (the manager's): 2.625 round 1 and this round both write a new note whose TIE does not arrive, written
  plain (Horn 293 E5; Bassoon 94 D4), and the 12-23 recount saw the same ("notes newly written arrive without their tie"). One
  trace should say why a note written late is not offered to the arc binder, or why its unjoined arc is not drawn blue (2.621).
- ROUND 2 (after 2.623 lands; it owns `word_ink.py`): the word-claim path, Viola 94 and Violin 268 -- `gather.gather_page_claims`
  passes `word_ink.letter_parts(..., not_letters=)` a mask of the head's own ring or filled oval; ADJUDICATE needs nothing new.
  And the two plain rows traced to their first cause.

## Scoping: re-running one first-stage reader on a saved page (2026-12-23 evening; Opus agent, read-only, eight minutes of work plus one timing profile; a PROPOSAL -- nothing built, no roadmap item yet; the agent's figures, none checked by the manager; asked for by Sean: "Let's send an agent out to suggest how to rerun just one first stage reader on a saved page")
- WHERE A PAGE'S MINUTES GO: to the readers, not to their inputs. On Brahms the page image, the staff geometry and the detector
  boxes already come from caches (detector 10 to 20 s for three pages; OCR waiting about 5% of wall time) and a page still takes
  11 to 18 minutes. One timing profile on pocket Litolff p2 (no detector, no OCR, stopped at the margin labels): the far-head
  ledger reader 70 of 176 s; stroke maps about 40; arc trace, cv lines, key fit, head positions, page head read 6 to 10 each.
  Full-size Litolff p5 page-wide claims about 150 to 200 of 1,649 s (heads 38, beams 47, words 26, arcs 12, head read 20). The
  gather logs carry no per-step times: `run_page_pass` measures each step and `gather()` throws the numbers away. A page took
  about 93 s in October (gather-sequence doc) and 650 to 2,259 s now -- NOT explained. Full-size Litolff has no cell map and its
  detector cache is unset in the lanes' run scripts.
- WHAT A SAVED PAGE READ HOLDS: every row (boxes, strokes, claims, OCR text, commit, env, dpi, weights). Not the page image, the
  stroke maps, the page head read, the kept header and barline ink, the running ledger, the cross-page pools; all but the pools
  rebuild from the cell map and the saved boxes in 30 to 40 s.
- WHAT MUST RE-RUN WHEN READER K CHANGES: every reader after K in the page-wide pass (each reads the ink claimed before it), then
  half-note heads along the stem and family positions. Declared only in part (`CLAIM_ORDER`, `page_pass`, the flow map); the
  in-memory channels are declared nowhere, so the only safe rule is "everything after K".
- WHAT EXISTS: `claim_order replay` re-runs the barline step and header pass byte-identical on three pages in 30 to 70 s, and a
  planted change fails it; it reads only the 12-03 saved slices. THE SLASH LANE'S HAND REPLAY WAS NOT IDENTICAL: its no-change arm
  differed in 9 of 2,631 rows and found 630 heads where the gather found 632 -- "the replay matched" held for the slash rows only.
- RECOMMENDED (the agent's): widen the existing replay to "re-run from page-wide step K to the end, on a lane's own saved gather"
  (`--from STEP`, `--record`; about 150 lines plus a test, test tooling only, nothing new saved), and build a cell map for
  full-size Litolff. Estimates: four full-size pages about 15 minutes for 85; three Brahms pages about 10 for 41 to 52. Its
  control, before any use: no change and K = the first step must give every row equal and a byte-identical export on Brahms and
  full-size Litolff, on a page where the reader fires and one where it does not; a planted change must fail; the tool refuses
  when code before step K, any other switch, the PDF, dpi, weights or cell map differ. The 9-row drift is the first case to explain.
- NOT COVERED: readers before the page-wide pass (the far-head reader, the rescues, the cv lines), which hold most of a page's
  time; a change to the boxes; the cross-page pools. That needs a timer around each reader in the gather log first.

## Probe BW (2026-12-23 evening; Opus, read-only, ten minutes; Sean: "Send out 4 probes accidentals, note lengths, ink given to another mark, and dynamics. Have them all report back to you and see if you can find similarities."; STAGED; the cause "a notehead not written because another mark took its ink" of the 12-23 recount, Brahms first; the 12-22 gathered records' boxes against the night's written file; the probe's counts and readings, nothing checked by the manager; files `probe-BW/` in the manager's scratchpad -- `big_rest.png`, `big_head.png`, `big_other.png`, `dry.py`, `bothways.py`, `lost_ink.json`): ON BRAHMS THIS CAUSE IS MOSTLY NOT ABOUT INK -- 28 OF ITS 34 ROWS ARE NOTES PRINTED CLEAR, ON A STAFF TWO PLAYERS SHARE, OVER THE OTHER PLAYER'S REST; THE LEDGER MATCHED THEM TO THAT REST'S BOX BY COLUMN. NO FREE GROUP REACHES A LANE
- CAUSE (the probe's): the recount's "the detector boxed the head as a rest, accidental, fermata or dynamic 12 times" came from a
  box-led match INSIDE OUR OWN LEDGER: a lost note was matched to "the box at its place" by column, and on a shared wind staff
  that box is the other player's real rest. In every remaining loss a BOX decided, not the ink: the detector's class beat the
  ink, or a box-overlap share refused the head. PROCESS LESSON: a cause sized by a column match gets a crop look before it is
  sized (rule 7).
- SIDE BY SIDE (first losses + hanging, Litolff | Brahms): (1) a note printed clear over the other player's rest on a shared
  staff, written in one line with that player's rests (`adjudicate_voices` / export streams) 3+0 | 4+24 -- belongs to 2.572
  round 2 (`OMR_WIND_BARS_KEEP_TWO_LINES`, OFF, with Sean); (2) a hollow head touching f/ff 7+20 | 1+1 -- 2.626; (3) a ledger
  line through a stacked top head read as a slash across the stem 2+3 | 0 -- 2.623; (4) a head's own ink boxed as another kind
  and no head box (a natural over head and stem, a fermata over two merged heads, an ff box over a head) 3+5 | 0 -- free; (5) a
  head with its own box refused because a neighbour's box mostly covers it (the next note's flat, `claimed_by:accidental`,
  margin 0.08; a false f box on a stem crossing a slur, `claim_final` page_claim) 1+6 | 1+3 -- free; (6) one head box over the
  two heads of a third, written at the place between (the box centre) 1+2 | 0 -- free; (7) a rest's ink boxed as a sharp 1+1 |
  0 -- free. Totals 18+37 | 6+28, matching the recount.
- LOST AGAINST RIGHT: (1) notes starting inside a printed rest of the same bar: Litolff 146 right, 21 not; Brahms 29 right, 5
  not (the rule approximate). (2) head box 0.3 or more inside a dynamic box: Litolff 4 written, 7 lost, 10 rightly unwritten;
  Brahms 0, 2, 9. (5) head box 0.3 or more inside an accidental box: 7 written, 1 lost | 3 written, 0 lost. 33 head boxes on
  rest boxes are unwritten: 31 a rest's knob, rightly; 2 on Brahms p4 (`1/4/6/9`, `1/5/6/13`) look like a real head with a flat,
  not traced.
- TAGS (first losses, Litolff | Brahms): T1 box answered 9 | 2; T2 an earlier reader's claim 5 | 1; T3 staff line, barline or
  stem through it 3 | 1; T4 two marks touch 11 | 1; T5 never boxed or boxed as another kind 5 | 1; T6 wrong staff, voice or note
  3 | 4; T7 hangs on another loss 1 | 0; T8 a cut from another kind of mark 5 | 1; T9 read then dropped 0 | 0; T10 edge or seam
  0 | 0 (not checked); T11 no mark 9 | 1; T12 the ledger matched the other player's rest 3 | 4.
- THE CLAIMER'S SIDE (ours written where the ink was a note's): Litolff 4 (an extra fermata Flute 109, hidden; a sharp read from
  a rest giving A#4 for Ab4, Violin I 25, blue; ff spelled fff twice, Violin 94 and Viola 94); Brahms 1 (an extra f, Horn 8).
- PROOF OF REACH, group 4: NOT YET -- 3 lost on Litolff, 0 on Brahms; the dry run ("a filled oval the size of the page's own
  black head is a notehead whatever box was drawn round it", on about 5,100 accidental, fermata, dynamic and rest boxes of nine
  pages) reads 1 of 3, invents 0, changes 0 right. `claim_final`'s own docstring names its falsifier ("a print-confirmed head
  under a refusal claimed_by:...page_claim"): Brahms Horn 8 and Litolff Viola 94 are that case.
- BELONGS ELSEWHERE: dynamics -- a false f on a stem crossing a slur (Horn 8), ff spelled fff (Violin, Viola 94), ff spelled f
  (Violin 268); accidentals -- a rest read as a sharp (Violin I 25); lengths -- group 1's shifted notes in red bars; far
  noteheads -- both slash cases are heads beyond the staff with a ledger line through them (Flutes 51, Oboe 95).
- NOT VERIFIED: whether 2.572 round 2 writes the four Brahms notes; the two Brahms p4 heads on whole-rest boxes; the both-ways
  rules are approximate; nothing shown to Sean.

## Probe BV (2026-12-23 evening; Opus, read-only, eleven minutes; Sean: "Send out 4 probes accidentals, note lengths, ink given to another mark, and dynamics. Have them all report back to you and see if you can find similarities."; STAGED; the cause "a note's length wrong" of the 12-23 recount, traced head by head on the 12-22 page reads; the probe's counts and readings, nothing checked by the manager; files `probe-BV/` in the manager's scratchpad -- `g1_hollow.png`, `g1_beam_both_ways.png`, `g2_dot.png`, `g3_quarter.png`, `g45_open.png`, `heads.*.json`, `hollow_rows.json`, `both.py`, `summ.py`): TWO THINGS RECUR -- THE HEAD IS READ BEFORE THE BEAM AND THE HEAD WINS (a black head with a speck or a staff line through it is read hollow and its beam thrown away); AND ONE WRONG HEAD OVERWRITES ITS STEM-MATES. A SMALL LANE OF 5 + 3 ON LITOLFF, WITH A QUESTION FOR SEAN
- CAUSE (the probe's): (i) `rhythm.adjudicate_duration` reads the head's fill first (2.148 `_head_reads_hollow_first`, 2.220
  head ink); a black head with a white speck inside or a staff line through it reads hollow BEFORE any beam is read; his rule
  "open noteheads are never beamed except tremolo" (2026-09-30) is then applied in one direction only -- the beam read on that
  stem is thrown away and the note written a half. (ii) EVALUATE `share_stem_value` copies one head's wrong value onto heads of
  the same stem that had read their own value right: 9 of the 32 Litolff first losses, 3 of them on violin staves, against his
  2026-11-21 string rule. PROCESS LESSON: Probe AP grouped by reason word (`head_and_marks` holds five ink situations);
  grouping by WHICH MARK CARRIED THE LENGTH (head fill, beam, dot, flag) separates them. A convention coded in one direction
  loses to whichever reader runs first.
- ALREADY TRIED: Probe AP (12-21, "not one situation"); Probe AQ (stem-to-head join by box, 0 at full size); 2.615 (a lone
  eighth's flag from its own ink, landed 12-22); `omr-head-fill-2026-09` noticed "a hollow reading on a beamed stem is the
  misreading", not built; 2.418 / 2.400 (white inside the head).
- GROUPS, first losses (Litolff 32 | Brahms 9): (1) a black head read hollow, written a half 13 | 0 -- 8 heads (5 by the fill
  reader on a black box, 3 boxed as halves by the detector) + 5 stem-mates overwritten; (2) a dot 7 | 2 -- a tie's end curl read
  as a dot (Horn 88) and spread to its stem-mate, staccato read as an augmentation dot (Violin I 50, Viola 167: lane 2.629),
  Bassoons 52 and Violin 169 x2 dotted by `share_stem_value`, Brahms a speck as a second dot (Viola 63) and a real dot not
  joined (Horn 22); (3) an eighth written a quarter 7 | 2 -- beam ink at the stem but a count of 0 (Oboes 18 x2, Violin 109 x2,
  Viola 284), a flag never boxed and touched by a slur or another note (Viola 296 x2, Brahms Flute 9, Viola 11); (4) length left
  open 5 | 3 (no stem found by ink at the head, several stems, one-or-two beams, flag ink unread); (5) too many hooks counted
  0 | 2 (Brahms Flute 11, Contrabass 78). Flags are the Brahms story: 6 of its 9.
- HANGING: 63 | 24 lengths hang on those 41; another 67 | 21 wrong lengths hang on other causes (head not written 35 | 9,
  rests 13 | 1, the second's outside head 8 | 0, extra notes 7 | 3).
- TAGS (first losses, Litolff | Brahms): T1 box answered 7 | 0; T2 0 | 0; T3 staff line, barline or stem through it 5 | 1; T4
  two marks touch 4 | 4; T5 never boxed or boxed as another kind 6 | 4; T6 wrong note 4 | 1; T7 hangs on a stem-mate 9 | 0; T8
  0 | 0; T9 read then dropped (`share_stem_value`) 9 | 0; T10 0 | 0; T11 no mark 0 | 1 (Brahms Horn 22, a dotted half written a
  half); T12 6 | 3.
- PROOF OF REACH, group 1's beamed part: (1) a head turned hollow whose own stem carries beam ink joined to it (`stem_beamed`):
  Litolff lost 5 (Violin 95, Bassoon 278, Violin 281, Violin 243, Bassoon 248) with 3 stem-mates hanging; right 7 (five eighths
  already right through another box, two real halves -- Bassoon 102, Clarinet 149 -- whose beam count came from the page reading
  only, no beam ink at the stem); Brahms 0 | 0, cannot test. (2) His: "open noteheads are never beamed except tremolo"; the
  other direction is OURS -- a head on a stem that carries a beam is black; never on a stem crossed by a tremolo slash; never
  from a beam counted only from the page reading. QUESTION FOR SEAN: "A beamed note whose head shows a white speck -- is it
  always a black note, unless it is a tremolo?" (3) Dry run on the saved fields: reads 5 of 5, changes 0 of the 2 real halves,
  invents 0; the pipeline not re-run. The unbeamed half of the group (Litolff 3 lost / 17 right, Brahms 2) NOT YET: no separator.
- BELONGS ELSEWHERE: a tie's curl taken as a dot; staccatos as augmentation dots (2.629); slurs touching flags; Brahms flags
  beside an f; the detector's box covers only part of the head and the fill is read from a share of the BOX (Probe AS again).
- NOT VERIFIED: the head-to-note matching (361 Litolff, 62 Brahms heads unmatched); the right side of groups 2 to 5; which head
  carried the dot on Bassoons 52 and Violin 169; nothing shown to Sean.

## Probe BU (2026-12-23 evening; Opus, read-only, fourteen minutes; Sean: "Send out 4 probes accidentals, note lengths, ink given to another mark, and dynamics. Have them all report back to you and see if you can find similarities."; STAGED; the cause "a sharp, flat or natural wrong or missing" of the 12-23 recount; analysed on today's page reads (`l2626/real/*.off`), all 58 first losses lost in the night's files too; the probe's counts and readings, nothing checked by the manager; files `probe-BU/` in the manager's scratchpad -- `sheetA_stacked_signs.png`, `sheetB_wrong_kind.png`, `sheetT_tie_rows.png`, `groups.py`, `dryA.py`): THE LARGEST GROUP IS SIGNS STACKED BEFORE A CHORD ON A STAFF TWO PLAYERS SHARE -- ONE TALL BOX, NO PLACE FILED -- NOT A LANE YET (no ink reader cuts the column); THE "NOT CARRIED THROUGH A TIE" ROW WAS NEVER AN ACCIDENTAL LOSS
- CAUSE (the probe's): 20 of 51 Litolff first losses and 2 of 7 Brahms are ONE ink situation -- two or three signs printed one
  above the other before a chord, nearly always two players on one staff (Bassoons, Clarinets, Oboes), their ink touching. The
  detector draws one tall box over the column; GATHER then files no line or space for it (`gather.py:file_accidental_position`:
  `class_sign_stands` returns False when the strokes cannot name the sign and the box is taller than 1.5 times one glyph -- a
  limit set by 2.247 r2 for a double-sharp box on a rest on Brahms). The sign never reaches ADJUDICATE and the note is written
  plain in the key: 16 of the 20 hidden. PROCESS LESSON: Probe BF flagged "one box over two stacked signs" on 12-22 and nobody
  probed it; the recount sorts by what happened to the sign, so one situation is split across "never read", "read as another
  sign" and "bound to another note". And the ledger's tie row is circular (the pitch hangs on the tie, the tie on the pitch).
- ALREADY TRIED: 2.559 (stopped at its count); 2.599 (the filled natural landed; "a sign touching its note" dead); Probe AD
  (ink size: no contrast); Probe BC (size dead; the chord contrast holds at full size only; its stand-in dry run failed);
  Probes BE / BF and 2.622 (a sign before a ledger-line note given to the nearer staff: landed, 10 Brahms notes, nothing at
  full size); 2.611 (tie carry inside a bar: landed, 3 notes); the blue study's suggestion 8.
- GROUPS (first losses + hanging, Litolff | Brahms): A. signs stacked before a chord 20+10 | 2+0 -- both ways lost 20 / right
  104 | 2 / 130; what the lost have: an over-tall box, no place filed, no box reaching the note (lost 9 / right 1 | 1 / 0); the
  rest one place given to the wrong note, two boxes of different kinds on one sign, a natural read as a flat. B. one sign read as
  another kind 7+15 | 2+1, all blue; in 3 the INK reader overrode a natural the detector boxed right (Bassoons 49, 52, Violin
  101); Brahms Bassoon 12 a truth question (the page prints a natural). C. no sign box, nothing read 11+12 | 3+1 (Bassoon 111-112
  are the key's flats lost after a carried clef; Violin 206 the flat claimed as a key-signature mark). D. "not carried through a
  tie" 7+17 | 0 -- the TIE cause. E. a single sign given to another note or its height ambiguous 6+3 | 0
  (`adjudicate_accidental_owner`; the sign's height from its BOX). 6 more Litolff rows are wrong only because a chord note is
  missing.
- TAGS (first losses, Litolff | Brahms): T1 box answered 24 | 2; T2 an earlier claim 1 | 1; T3 lines, barline or stem 7 | 0; T4
  marks touch 20 | 1; T5 not boxed or boxed as another kind 13 | 5; T6 wrong staff, voice or note 6 | 0; T7 hangs on another loss
  9 | 0 (tie 7, clef 2); T8 a cut from elsewhere 9 | 1; T9 read then dropped 1 | 0; T10 edge 1 | 0; T11 no mark 27 | 3; T12 4 | 1.
- WHY THE TIE ROW STAYED AT 7: 2.611 carries a sign only through a tie that is DECIDED and written; in none of the 7 is the tie
  decided. Traced: p7 Violin I and II 231-232, a tie printed under the notes across the barline -- no arc verdict names those
  heads (only a slur on the staff below lists them as a nearer note on another staff); p9 Oboe 296-297 F#5, the tie lies flat
  along a staff line and `arc_is_not_an_arc` refused it `ink_is_a_staff_line` (0.45 of a space tall); p9 Oboe 297-298 A5, the
  curve's ends bound to the neighbouring heads of the two-oboe chord, so `arc_kind` decided slur (the blue "seen" curve).
- PROOF OF REACH, group A: NOT YET. (1) over-tall box, nothing filed: lost 9+1, right 5+0 (4 of the 5 saved by a second box on
  the same ink). (2) page-facts has nothing of his on stacked signs; the question: "When two or three sharps, flats or naturals
  stand one above the other before a chord and touch, is each one the sign of the note level with it, read on its own?" (3) the
  only dry run is a BOX stand-in (the box's class to every head it spans): reads 6 of 11, breaks 2 right (Bassoon 285 C3,
  Bassoon 221 F#4) -- fails. MISSING: an ink reader that cuts a stacked column into its signs where one sign's strokes end and
  the next begin, and names each from its own strokes.
- BELONGS ELSEWHERE: group D and a tie end bound to the wrong head of a two-player chord (ties); Brahms Violin 9 (the natural
  under the "f" word claim), Violin 206, p5 Violin 168 (a head box over the sign) (ink given to another mark); 6 missing chord
  notes. THE TWO-PLAYER WOODWIND STAFF runs through groups A and D and Probe BP's seconds.
- NOT VERIFIED: the touch and barline tags are from a look at crops; that `class_sign_stands` fired is inferred from box
  heights; p3 Viola 84 may be a truth slip; nothing shown to Sean.

## Probe BX (2026-12-23 evening; Opus, read-only, thirty minutes; Sean: "Send out 4 probes accidentals, note lengths, ink given to another mark, and dynamics. Have them all report back to you and see if you can find similarities."; STAGED; dynamics on both publishers, Brahms first; counts by the probe's own look at crops on the re-adjudicated 12-22 records, nothing checked by the manager; files `probe-BX/` in the manager's scratchpad -- `g1_extra_letter.png`, `g2_brahms.png`, `g3_extras.png`): A DYNAMIC'S LETTERS ARE COUNTED BY COUNTING THE DETECTOR'S LETTER BOXES -- NO STEP ASKS HOW MANY LETTERS THE INK HOLDS; A SPELLED WORD IS DECIDED WITH NO CANDIDATES, SO 66 ARE HIDDEN. NO GROUP PASSES ITS DRY RUN YET
- CAUSE (the probe's): any box that is not exactly one letter becomes a letter or kills one -- a box over two letters or
  stretched by a stem, a half-letter sliver, a box on a letter of `cresc.`, on `tr`, on "1." or on the rehearsal letter "A".
  Spelling and staff are both decided from boxes. PROCESS LESSON: the fixes so far changed one box rule at a time (twins, union
  boxes, the 2.9-space width); each is right somewhere and wrong elsewhere -- today's dry run of a tighter twin rule gains 3 and
  breaks 31.
- HOW A DYNAMIC IS READ TODAY: found by the detector, one box per letter, per bar crop (`gather_dynamic_letters`) BOX; staff by
  the letter's place against the staff lines (`_staff_it_is_printed_below`) BOX centre; duplicates (`_has_a_twin_on`,
  `_same_ink_groups`) BOX overlap; which letter when boxes disagree: ink height, the only INK step; joining and spelling: boxes
  ordered by centre, joined by gap, accepted if the lexicon knows the word (`fff`, `ffff` included) BOX; note: `dynamic_anchor`
  BOX against columns.
- ALREADY TRIED: 2.107 (a second look for letters; ink pick wrong on staff-line letters; landed "blue dyn only"); 2.587 (closed,
  nothing built); Probes F, F2, F3 (letter counts from ink, blocked by stems ending on a letter); Probe BO (letters in the staff
  lines; dry run failed); 2.303 / 2.331 (letters inside a word the text reader read or refused are dropped); 2.550 / 2.558
  (which staff and note).
- SIDE BY SIDE (first losses, Litolff | Brahms): ink of a printed word, trill, number or rehearsal letter boxed as letters and
  written (`cresc.`, `dim.`, `espr.`, `sempre`, `pizz.`, `tr`, "1.", "A", the `piu` of `piu f`) 16 (10 at the p7 seam) | 14;
  more boxes than letters (`ff` -> `fff` / `ffff`, `p` -> `pp`) 14 | 3; `sf` whose `s` is never boxed or boxed as `m` 9 | 3;
  `sf` with a box wider than one letter counted as a second `f` 3 | 0; a whole letter dropped as a twin of a part-box 6 | 2; a
  real dynamic given to the wrong staff 3 | 6 (2.590 covers "printed above a two-voice staff"); a letter withheld as part of an
  unread text line or refused 1 | 3; other 7 | 1. BOTH WAYS by box shape: a box wider than one letter sits in the written word
  for 18 of 44 lost and 22 of 299 right on Litolff, 1 of 20 and 0 of 90 on Brahms; touching alone does not separate lost from
  right (most right `sf` have s and f fused).
- TAGS (Litolff | Brahms): T1 box answered 28 | 5; T2 0 | 2; T3 lines, stem or barline through 16 | 3; T4 touching 11 | 6; T5
  never boxed or boxed as another kind 27 | 17; T6 wrong staff 3 | 6; T7 0 | 0; T8 3 | 0; T9 read then dropped 7 | 6; T10 seam or
  system end 20 | 2; T11 hidden 46 | 20; T12 word, trill or number ink no reader claimed 18 | 14.
- THE HIDDEN 66: `adjudicate_dynamic` returns a spelled run as a plain value with no candidates and no margin; only a run it
  cannot spell goes blue. The doubt is computed and thrown away: letter scores (lost letters 0.27 to 0.45),
  `letters_dropped_as_duplicate`, `same_ink_collapsed`, `band_offset_spread` ("RECORDED, NOT USED"), boxes wider or shorter than
  a letter. On box width alone a blue mark would have flagged 18 of Litolff's 44 lost and turned 22 right ones blue.
- PROOF OF REACH, the word / trill / number ink group: NOT YET -- the right side (word letters already withheld correctly) not
  counted; his words exist (*"if it makes a word we know"*, *"surrounded by other letters the context solves it"*, 10-09) but
  `tr`, "1." and "A" are not ruled; no dry run. The twin-rule dry run FAILS (Litolff reads 3, breaks 30; Brahms 1, breaks 2).
- HAIRPINS (2 | 18): mostly a separate cause -- never found by the hairpin reader, or anchoring left open.
- NOT VERIFIED: 10 p7 seam extras are written in the night read and withheld in the 12-22 one; the tags are the probe's look.

## The four probes side by side (2026-12-23 evening; the manager's reading of Probes BU, BV, BW, BX, each tagged alike; Sean: "Have them all report back to you and see if you can find similarities."; the tag counts are the probes' own, on first losses, and overlap; the likenesses below are OURS and none is checked on the print)
- THE TAGS ADDED UP (first losses of the four causes, Litolff | Brahms; about 160 | 54 first losses): written wrong or left out
  with NO MARK 82 | 25; never boxed, or boxed as another kind 51 | 27; the answer came from a BOX 68 | 9; two marks touch or are
  one piece of ink 46 | 12; staff line, barline or stem through the mark 31 | 5; wrong staff, voice or note 16 | 11; read then
  dropped 17 | 6; an edge or seam 21 | 2 (20 of them dynamics at the p7 seam); hangs on another loss 19 | 0; a cut from another
  kind or publisher 17 | 2; AN EARLIER READER'S CLAIM ONLY 6 | 4 -- the claim order is NOT where these four causes lose.
- LIKENESS 1 -- ONE BOX IS TAKEN FOR ONE MARK. Nothing asks the ink "how many marks stand here, and where does each begin and
  end". Two or three signs stacked before a chord under one tall box (nothing filed, 20+10 | 2); the two letters of `ff` under
  one box, a sliver or a stem counted as a letter (17 | 3), a letter dropped as a "twin" of a part-box (6 | 2); one head box over
  the two heads of a third (written at the place between); a black head half-covered by its box and its fill read from a share
  of the box. The same step the far-head probes stopped at (the head's own ink) and the same tool the half-note reader is (one
  head or several, along the stem). A reader that cuts touching or stacked marks apart BY INK is the shared missing piece.
- LIKENESS 2 -- THE DOUBT IS KNOWN AND THROWN AWAY. A sign boxed before a note and never read leaves the note written PLAIN in
  the key (16 of 20 stacked signs hidden): "cannot tell" has become "no accidental", which rule 8 forbids. A dynamic spelled from
  doubtful boxes is DECIDED with no candidates (66 hidden) though its letter scores, dropped twins and odd box widths are all
  recorded. Lengths show the other way works: 0 | 1 hidden, because that reader carries its candidates through.
- LIKENESS 3 -- THE STAFF TWO WIND PLAYERS SHARE. Stacked signs stand before two players' chords; 28 of Brahms's 34 "ink given
  to another mark" rows are one player's note over the other's rest; tie ends bound to the other player's note (Probe BR, about
  13 | 2; Oboe 297-298 here); the seconds of 2.625; a dynamic above a two-voice staff (2.590). CORRECTION: Probe BW said 2.572
  round 2 (`OMR_WIND_BARS_KEEP_TWO_LINES`) is OFF and with Sean, and the manager repeated it to him -- it LANDED ON 2026-12-17
  (DECISIONS; flags doc). So the 28 Brahms rows are what the two-lines form still leaves, and why is NOT traced.
- LIKENESS 4 -- A RULE APPLIED IN ONE DIRECTION, OR A LATER STEP OVERWRITING A READ. A head read hollow throws away the beam on
  its stem (his rule "open heads are never beamed" used one way only: 5 + 3); `share_stem_value` copies one head's wrong value
  over stem-mates that read their own right (9; 3 on violin staves, against his 11-21 string rule); the accidental ink reader
  overrode a natural the detector boxed right (3); a whole letter dropped as a twin (8).
- LIKENESS 5 -- THE DETECTOR'S NAME FOR A BOX IS FINAL. Word, trill, numeral and rehearsal-letter ink boxed as dynamic letters
  and written (16 | 14); an `s` never boxed (9 | 3); flags never boxed (most of Brahms's lengths); a head's ink boxed as a
  natural or a fermata; a rest boxed as a sharp.
- SMALLER: a tie lying flat along a staff line taken for the line; letters on staff lines; a line through a black head reading
  hollow (all "a line through the mark").
- QUESTIONS THE PROBES RAISED FOR SEAN, not yet put: "A beamed note whose head shows a white speck -- is it always a black
  note, unless it is a tremolo?" (BV); "When two or three sharps, flats or naturals stand one above the other before a chord and
  touch, is each one the sign of the note level with it, read on its own?" (BU); `tr`, "1." and a rehearsal letter as never a
  dynamic (BX); truth questions at Brahms Bassoon 12 (a natural printed) and the flute's p at Brahms p1 bar 13.

## 2.631, round 1 (2026-12-23 evening; Opus lane, forty-two minutes; `origin/lane-2.631` 6bc4afe87 -- scripts `benchmarks/loss-ledger-2601-2026-12/l2631/` (`finder.py`), sheets `out/print/2631-r1/`; nothing under `tools/` changed; Sean: "Build the finder for noteheads beyond the staff as groundwork, not as a fix. Prove it finds the head and its ledger lines on the ones we already get right, then apply your rule."; the lane's counts, the step-0 labels not checked on the print, nothing checked by the manager beyond the branch): THE FINDER AGREES WITH HIS PLACE ON 1,024 OF 1,213 LITOLFF HEADS WE WRITE RIGHT AND 407 OF 428 ON BRAHMS -- AND STOPPED AT THE GATE: 12 + 1 DISAGREEMENTS IT COULD BRING TO 0 ONLY WITH TUNED NUMBERS. HIS RULE WAS NOT APPLIED TO THE LOST HEADS
- CAUSE (the lane's): on Litolff a head is about 1.35 staff spaces tall, taller than a space, so a head resting in the space
  beyond a ledger line reaches out to where a hidden ledger one space further would sit, give or take 0.2 of a space: the head's
  own edges cannot tell "on a line" from "resting beside it". What decides is whether a line is drawn THROUGH the head, and that
  line is often covered by a neighbouring head or the stem. PROCESS LESSON: full-size Litolff's ledger lines are spaced WIDER
  than its staff lines -- staff to first ledger a median 1.12 spaces (p90 1.33), ledger to ledger 1.10 (p90 1.27); Brahms 0.99
  and 1.00 -- which measures his rule never to carry the staff spacing past the outer line (tightening "a space apart" to
  Brahms-like limits dropped 293 Litolff heads to "cannot tell"). And each head's clef must come from the written file (the
  detector's clef boxes left 352 heads with a doubtful clef).
- THE CASES (truth pages; clef from our written file): Litolff heads on or beyond a ledger line right 867, one place off 40,
  further 6, unwritten 28; in the first space beyond the staff right 346, off 7, unwritten 16. Brahms 295 / 1 / 2 / 6 and
  133 / 0 / 0 / 3. Novello pp 4, 5: 68 far heads by our own pitch.
- THE FINDER (ours; outside the pipeline; every value from ink except WHICH head of a stack is ours, which the box centre
  picks): the head's edges from its own ink, the stem told apart by its length; the outer staff line at the head's x; each
  ledger a thin stroke the full width of the head, counted outward, the spacing taken only from the ledgers seen; the inner edge
  (touches the last line = in the space beyond; stands clear = on the next line); the outer edge (about half a head past the
  last line = the line is through it; a whole head = resting beyond; only its cap = the space before); where the outer edge
  cannot choose, a stub just outside the head's own edge (a stub = on the line; white on a free side = in the space; both sides
  covered = cannot tell). NEVER a place without both edges agreeing, never the staff spacing extended, never a place from the
  box. Sizes from the page's own head and line sizes; cut-offs as fractions set halfway between the places a head could sit.
- ON THE RIGHT HEADS: Litolff 1,213 -- agree 1,024, disagree 12, cannot tell 177 (black 742 / 9 / 139; hollow 282 / 3 / 38;
  above 697 / 5 / 137, below 327 / 7 / 40; single 961 / 10 / 160, chord 63 / 2 / 17; no ledger 337 / 1 / 8, one 445 / 5 / 94,
  two 159 / 5 / 46, three or more 83 / 1 / 29). Brahms 428 -- agree 407, disagree 1, cannot tell 20. Largest "cannot tell" on
  Litolff: the far edge too far so a line was not seen 84; the ladder not a space apart 42; the edges disagree 25.
- THE 13 DISAGREEMENTS BY WHAT THE INK SHOWS: a neighbouring head's thin edge taken as a ledger stub (Viola C3 44, Violin I B3
  51, Violin I Bb3 58); a line through the head or at its edge decided by a fraction of a space where a second head or the cap
  overlaps (Flute C6 168, Bassoon F2 248, Trumpet G3 292, Brahms Horn D4 78); a tilted thick-ringed hollow head whose ring's flat
  top or bottom reads as a line inside the head (Flute D6 230, Bassoon Eb4 297); a short ledger between staff and head not seen
  (Violin B3 295); NOT EXPLAINED -- Clarinet Bb5 246 (two places higher), Flute G6 250, Violin Ab3 284 (a beam lying on the
  staff may have moved the staff line).
- WHERE IT WOULD GO (named, not built): GATHER, a filed fact beside `gather.gather_far_head_ledger_positions`, replacing the
  box route in `ledger_grid.find_note_line`; ADJUDICATE `adjudicate_notehead_position` weighs it; later readers
  `position_and_clef_ledger_unread`, `restate_pitch`, `export._fold_far_positions`.
- LEFT, by what the ink shares: a line hidden under a touching neighbour or the stem (needs a better stub witness, not a
  cut-off); Litolff's hollow rings; ledgers missed or added in the ladder (84 + 42 cannot tell).
- NOT DONE / NOT VERIFIED: step 3 (his rule on the lost heads) and the Novello run; whether "cannot tell" falls on the heads the
  pipeline loses; the four unexplained cases. THE LANE'S QUESTION FOR SEAN (not yet put; sheets `out/print/2631-r1/
  disagree_litolff_pp7-9.png` tile 7 and the last tile of `disagree_litolff_pp1-5.png`): where a second head sits a third away
  on the same stem and the ledger line crosses where the two overlap, what tells which head it goes through?

## Probe BX, round 2 (2026-12-23 evening; the same Opus agent, read-only; Sean: "Send them all back"; STAGED; both arms re-adjudicated from the same 12-22 gathered records on today's tree; the probe's counts, nothing checked by the manager; `probe-BX/doubt.py`, `job2.py`, `doubt.*.json`, `job2.json`): MARKING THE DOUBT CATCHES ABOUT HALF OF THE HIDDEN DYNAMICS ON LITOLFF AND A THIRD ON BRAHMS -- THE LARGEST HIDDEN GROUP CARRIES NO DOUBT AT ALL (an `sf` whose `s` was never boxed is one clean `f` box)
- CAUSE / LESSON (the probe's): "the doubt is on record" was true only for faults of TOO MANY boxes; a fault of too few boxes
  leaves no trace in the record and needs a look at the ink. Each signal is counted on the right dynamics before it is trusted.
- THE UNIVERSE (12-22 reads): wrong and plain -- Litolff 28 wrong words + 7 extras = 35 (of the night's 46 hidden), Brahms 6 + 8
  = 14 (of 20); right and plain 297 | 85. Box sizes against each publisher's own right single f and p boxes.
- EACH SIGNAL ALONE (marked wrong + extra Litolff | Brahms; right turned blue): lowest letter score under 0.45 13 | 6; 45 | 15.
  A letter dropped as a duplicate 22 | 10; 237 | 72 (useless). Same-ink collapse 3 | 3; 21 | 20. A box bigger than the page's
  letters 8 | 4; 27 | 8. A box smaller 8 | 2; 22 | 3. A letter inside or beside a read or refused word 8 | 1; 12 | 5. Letters at
  two heights 3 | 1; 1 | 0. `fff`, `ffff` or `ppp` written 4 | 2; 0 | 0.
- TOGETHER: two heights or a triple letter 5 | 2 for 1 | 0 (nearly free); PROPOSED smaller box or beside a word or two heights
  or a triple letter 17 of 35 | 4 of 14 for 32 (11%) | 8 (9%) right turned blue -- the only one that catches the extras (6 of
  Litolff's 7); adding the bigger box 22 | 6 for 56 | 16.
- STILL PLAIN UNDER EVERY COMBINATION: `sf` written `f`, the s never boxed or dropped (Litolff 10); `pp` written `p` on the
  staff lines; Brahms Viola 69 `ff` as `f`, the `piu f` Cello, the Bassoon `sf` as `mf`; real dynamics on the wrong horn staff.
- CANDIDATES A BLUE DYNAMIC WOULD CARRY: the word and the word one letter shorter; the runs apart or joined; for a small box or
  word ink, "the dynamic, or no dynamic at all" -- a NEW kind of candidate, Sean's call. His 10-13 ruling ("land with blue dyn
  only") covers narrowed dynamics, not a doubtful word shown with its own letters in blue.
- WHERE: `adjudicators/text.py::adjudicate_dynamic` (`_close` would put a doubt and candidates on each word; today a spelled
  word returns plain); EXPORT `_place_directions` -> `_dynamic_guess` writes blue only for a narrowed or unspellable verdict or
  an INFER choice; dynamics have no per-word path like a note's `export.guess_of`.
- WORD INK, THE RIGHT SIDE: letter boxes withheld today by the word-ink rules Litolff 55, Brahms 47 (boxes, not marks; 3 known
  wrong withholds). Written instead: the text reader READ the word and the letter was kept anyway 3 | 3 (2.331 should have
  fired; not traced); it found a text candidate and refused it with no reading 3 | 8 (`dim.`, `sempre`, `pizz.`; `piu` x5, `1.`,
  `cresc.`); it found no text at all 2 | 3 (`tr` x3, the rehearsal A, a notehead). No ornament box stood on the three `tr`; no
  reader of rehearsal letters or player numbers exists but the text reader. "Standing beside a read or refused word" catches 9
  of 10 | 10 of 11 written word-ink letters and 71 of 297 | 18 of 85 right dynamics: usable as a doubt, FAILS as a rule to
  withhold. PROOF OF REACH NOT YET (marks not counted on the withheld side; `tr`, numbers, rehearsal letters not ruled; the
  refused readings keep no text so no dry run).

## Probe BU, round 2 (2026-12-23 evening; the same Opus agent, read-only, eight minutes; Sean: "Send them all back"; the probe's counts and readings, nothing checked by the manager; head places from today's head reader; `probe-BU/job1d.py`, `job2.py`, `sheet_r2_disagreements.png`, `sheet_r2_cannot_cut.png`): CUTTING A STACKED COLUMN OF SIGNS APART BY INK IS NOT A LANE YET -- IT READS 6 OF 22 LOST AND PUTS A WRONG SIGN ON 14 RIGHT NOTES; MARKING THE UNREAD SIGN'S NOTE BLUE FLAGS 13 HIDDEN-WRONG NOTES FOR 15 RIGHT ONES TURNED BLUE
- CAUSE / LESSON (the probe's): in a column before a two-player chord the signs stand side by side, offset sideways, their
  uprights overlapping in height. The single-sign reader `accidental_family.read_type` tells a sharp from a natural by how the
  two uprights are offset in height; a cut that hands it one upright from each of two signs fakes a sharp or a natural (Brahms
  flat-and-natural columns read "sharp", Litolff sharp-and-natural columns "natural"). A sign's uprights must be paired by the
  INK THAT JOINS THEM (its bars), not by where they stand -- and that test barely helped, because lifting the staff lines also
  cuts the bars. Today's per-cell strokes on stacked columns are mostly blobs (`no_stem`).
- THE DRY RUN (cut halfway between neighbouring chord notes; one sign = one or two uprights standing beside each other joined by
  a bar, no wider than this page's own sharp; sizes from the page's right single signs; named by `read_type` unchanged; placed
  by a flat's bowl, a natural's square, a sharp's middle; the sign within 0.35 of a space of one chord note -- a measured cut,
  OURS): Litolff lost 20: reads right 5, wrong sign 3, cannot tell 12; Litolff right 104: 46 / 3 / 55; Brahms lost 2: 1 / 0 / 1;
  Brahms right 130: 68 / 11 / 51. INVENTS: 14 right notes get a wrong sign (most on Brahms p4 bars 61-68, a flat or natural read
  as a sharp). CANNOT CUT: Litolff sharps fused with their neighbour into one black mass; uprights joined end to end across two
  signs; a flat's bowl merged into the neighbouring sharp; sign ink run into heads or beams (p1 Clarinet 18, Violin 25).
  Group E single signs: the sign's own ink middle gives his note on 3 of 6, cannot tell 3, wrong 0.
- PROOF OF REACH: NOT YET. Next step named, unproven: the same dry run on each sign's ink taken BEFORE the staff lines are
  lifted, joined only through strokes that touch.
- MARK THE DOUBT, ACCIDENTALS (every unfiled or refused sign box and the note just right of it within the box's height; boxes
  Litolff / Brahms; wrong-and-plain notes that would be marked; right-and-plain that would turn blue): an over-tall box with no
  place filed 12 / 2; 7 / 1; 4 / 0. One sign tall, strokes cannot name it 3 / 0; 1 / 0; 1 / 0. Claimed by a page claim 20 / 7;
  3 / 0; 5 / 0. Claimed by a barline 12 / 6; 1 / 0; 1 / 0. Refused as not an accidental 4 / 0; 0; 4 / 0. TOTAL 51 / 15 boxes;
  12 / 1 marked; 15 / 0 turned blue. The over-tall row alone: 8 marked for 4 turned blue.
- WHERE: the fact "a sign stands here unread" is a GATHER `glyph_box` with no `accidental_staff_position` row
  (`file_accidental_position` -> `class_sign_stands` False) or `accidental_is_not_an_accidental` with a claimed reason; the
  first stage that knows its note is ADJUDICATE `adjudicate_accidental_owner` (never asked about a box with no place filed);
  the flag would be set where EVALUATE `apply_printed_accidental` sets a pitch's guessed state; EXPORT turns that blue.
- NOT VERIFIED: some "cannot tell" may be truth-join misses; "right-and-plain" includes notes whose pitch the key already
  gives; nothing seen by a musician.

## 2.628, round 1 (2026-12-23 evening; Sonnet lane, two hours; `origin/lane-2.628` c5185690c; switch `OMR_FILLED_CLEF_ONLY_CLEF_BLUE`, an allow-list, OFF; STAGED EXPORT only (`export.guess_of`, `clef_unseen`); the lane's own re-exports of the saved page records; the manager scored the lane's saved compare files for pp 2, 5, 7, 8, 9 and they agree): BUILT AND CLEAN -- UNDER A FILLED CLEF ONLY THE CLEF IS BLUE; 214 NOTES OF THE LITOLFF MOVEMENT TURN PLAIN, NO PITCH CHANGES; TO LAND
- CAUSE (the lane's, verified in the code): `export.guess_of` walks a pitch verdict's basis and returns the first `infer:`
  decider, so a clef filled by INFER (`infer:fill_clef_gap`) paints every note of the line blue -- and the filled clef itself
  was NOT flagged (2.481's `clef_unseen` reads only `no_clef_mark_read`; a filled clef carries `clef_from_other_systems` or
  `clef_from_instrument_convention`). PROCESS LESSON: his 12-22 ruling and 2.481 were built for the adjudicator's "clef from
  the name" case only; a ruling about a KIND of guess needs every writer of that guess listed, not the one the question named.
- THE RULE (ours, under his "Just the clef in blue"): a note whose place was read plainly keeps a plain pitch when its clef
  was filled in; the clef carries the blue (the "clef" word over the line's first bar, 2.481's mechanism). NEVER a note after an
  unread clef-like mark (`carry_clef_past_unread_mark` untouched); never a note with a doubt of its own.
- THE MOVEMENT (last night's Litolff file): 265 blue notes carry the filled-clef reason on eight staff-lines; 214 carry only
  that and turn plain; 51 keep another reason and stay blue. Brahms has none.
- HIS PAGES (switch ON against unset; unset byte-identical to the baselines on f078 and f0259): p7 seven notes blue -> plain (6
  right, 1 wrong -- Viola 212, a flat nobody read; he was told of it); p9 forty blue -> plain (20 judged, all right); pp 2, 5, 8
  nothing; no pitch changes anywhere. The scorer counts the two new blue "clef" words (p7 Viola 206, p9 Cello 288) as "extra,
  right -> wrong, blue": that is the flag itself -- the CHECKER should score a blue clef word as marked (to do in round 2).
  Brahms ON byte-identical to unset (the lane's unset export differs from the saved `br014.off.musicxml` baseline in 316 lines,
  arc rows first: an OLD baseline, not traced).
- TESTS: six controls from saved real rows; the fast tier ON 14,517 passed / 4 failed and unset 14,519 / 2 before the fixes (a
  flag-doc row, a stale generated page, two old-mechanism tests now pinned to the switch off and also asserting the new
  behaviour); the whole tier NOT re-run on the final head (the landing's run is the gate). Check 244.
- NOT VERIFIED: pp 4 and 15 (66 and 101 of the notes) have no saved record -- the dry run only; LilyPond output not run; 57
  filled-clef notes carry no `rg` id, not traced.
- ROUND 2 (queued): the same for a key filled for the part (Sean: "Yes, just the key in blue").

## Probe BW, round 2 (2026-12-23 evening; the same Opus agent, read-only, eighteen minutes; Sean: "Send them all back"; STAGED EXPORT re-run on the 2.626 lane's unset re-adjudications of the 12-22 records with functions patched in memory; the probe's counts, nothing checked by the manager; `probe-BW/trace2572.py`, `dry2.py`, `bars_*.json`, `dry2_br.json`, `br_p4_horn76_twin.png`): WHAT THE TWO-LINES FORM STILL LEAVES ON BRAHMS -- 18 OF 28 ROWS ARE ONE THING: A PIECE OF THE NEIGHBOURING STAFF'S MARK, CUT OFF AT THE EDGE OF THE BAR'S STRIP AND RIGHTLY REFUSED, IS COUNTED BY EXPORT AS "A GLYPH OF THIS BAR NOT WRITTEN" AND STOPS THE TWO PLAYERS BEING PLACED IN TIME. A SMALL LANE: 2 BARS, 18 ROWS, WIRING ONLY, DRY RUN CLEAN
- CAUSE (the probe's): the staff below's rests or the staff above's tip show inside the bar's strip; GATHER refuses them as cut
  off (`rest_clipped_by_crop` / `clipped_fragment`); EXPORT's `_place_items_in_time` then trips its `if unplaced:` test ("a note
  we did not write may be what fills the gap"), the two players are not placed in time and each line is written in sequence --
  the other player's rest first, so the playing player's notes slide later (Horn 68: E5 at beat 1, E4 at beat 0.5). PROCESS
  LESSON: which bar a mark belongs to was decided by the strip's BOX, not by the refusal's own reason; 2.572's FINDINGS listed
  "the clipped boxes in Clarinet bar 11" as open and nobody followed it. His ruling exists (2026-09-22: such pieces "are the tips
  of notes belonging to the NEIGHBOURING staff, each of which is fully boxed in its own staff's cell").
- THE SEVEN FIRST-LOSS BARS: Brahms Horn 68 (tagged two players; placement refused `a_glyph_of_the_bar_was_not_written` by the
  staff below's rests cut at the strip's bottom edge; written as two lines not placed in time, red); Brahms Clarinet 10 (decided
  two voices, the bar adds up, placement refused by a piece cut at the top edge, the bar given back to one line); Brahms Oboe 9
  (one stem carries both players' notes; the detector boxed an eighth flag AND a sixteenth flag on it, `flags_disagree`, both
  heads `duration_narrowed`, so the bar is never tagged) -- 1 + 9 rows; Litolff Flute 167 and Clarinet 163 (the resting player's
  whole-bar rest: lane 2.627's); Litolff Clarinet 159 (a head never boxed, merged into the chord's blob).
- GROUPS by the first missing fact: G1 a neighbour's cut-off piece, Brahms 3 + 15; G2 the resting player's whole-bar rest,
  Litolff 2 (2.627); G3 a value left open by two flag boxes, Brahms 1 + 9; G4 a head never boxed, Litolff 1. Every bar is marked
  red (T11 0 | 0).
- PROOF OF REACH, G1: (1) two-player wind bars whose placement was refused ONLY by cut-off pieces: Litolff 39 (33 all right, 6
  with some loss), Brahms 20 (17 right, 3 with some loss) -- most fall back to one line that adds up. (2) His 2026-09-22 ruling;
  ours: a mark cut off at the edge of a bar's strip is another bar's mark, never a note of this bar left unread; NEVER ignore a
  refused piece of the bar's own ink (a cut head, an open value, a rest taken for a flag). (3) Dry run (`dry2.py`:
  `_place_items_in_time` skips only refusals whose reason says "clipped"; whole export, nine pages): reads 6 of his notes
  (Clarinet 10, Horn 68, every note right), 6 extra notes become 0, changes 0 right notes, invents 0; Litolff no note changes.
  The dry run scores NOTES only: in Litolff f013 and f0259 the patched and unpatched files differ with no note changed -- rests,
  ties and other marks there unchecked.
- SETTLED: the two Brahms p4 boxes are no loss (both drawn on the Horn's Eb5, filed in the Contrabassoon's strip above; the
  Horn 76 Eb5 is written right through another box).
- NOT VERIFIED: why Flute 9 and Clarinet 163 still fail to be placed after the patch; whether G2's bars are among 2.627's 14.

## 2.625, round 2 (2026-12-23 evening; a fresh Opus lane, two and a quarter hours; `origin/lane-2.625-r2` 75d1269e3; switch `OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, OFF; STAGED; re-adjudications of the saved page records, both arms the lane's own; the manager scored the lane's saved `cmp.on2.*` files for all nine pages and read the last code change -- they agree with the report): CLEAN -- THE HIDDEN HORN 293 TIE WAS CAUSED ONE BAR LATER, BY A HEAD BOXED AGAIN OUTSIDE ITS UNIT; ON HIS PAGES 50 ITEMS MOVE TO RIGHT, 0 RIGHT GO WRONG, 0 HIDDEN; TO LAND
- CAUSE (the lane's): round 1's hidden wrong tie (p9 Horn 293 E5) and its right -> wrong slur were ONE cause, and not the refused
  D5 round 1 guessed. Horn 294's D5 is boxed three times: one half-note box inside the stem walk's unit, two "whole" boxes outside
  it. The arc binder removed only the unit's member, so the two outside boxes counted as notes the E5 tie 293 -> 294 passes, and
  the tie was written as a slur in a bar no longer red. FIX: `second_on_one_stem.read_second` carries both heads' INK centres as
  the walk read them; `ownership._ink_second_mates` takes every box of the end's own bar that holds exactly ONE of those centres
  (never a box holding both or neither). PROCESS LESSON: round 1 guessed a cause and did not trace it; wiring a GATHER ink unit
  through means every consumer recognises the unit's head BY ITS INK, not by unit membership.
- ALSO: the 2.333 "unread note" spot that appeared over a written D5 once its bar was no longer red -- `export._file_dropped_heads`
  now skips a box holding the ink of a written head of the second (fires once); the "+1 note not written" was a duplicate box of
  Horns 50 D5, now written once.
- HIS PAGES, ON against unset (the manager's count from the lane's files): p1 6 moves (pitch 2, value 1, extra gone 1, slur 1 to
  right; two Horn 48 ties unwritten -> wrong in a MARKED bar: the arc crosses the system's edge and stays unread); p2 17 to right
  (ties 7, two of them were hidden wrong; slurs 5; pitch 2; value 1; extras gone 2); p9 28 to right (pitch 5, value 5, ties 6,
  slurs 7, extras gone 5), Oboe 293 tie unwritten -> wrong MARKED and seen -> wrong BLUE (the next note is a pitch off: an
  accidental not bound); pp 3, 5, 7, 8 and Brahms pp 1, 4 nothing. TOTAL wrong -> right 26, unwritten -> right 20, seen -> right 4;
  right -> wrong 0; right -> gone 0; hidden 0. Red bars 31 -> 24 (pp 2, 5, 9 record) and 23 -> 22 (pp 1, 3 record).
- TESTS: 30 controls (the new ones from the real p9 rows, failing without the change); the symbol's set 4,648 passed / 0 failed ON
  and unset; the whole fast tier ONCE, ON, on the final head: 14,546 passed / 0 failed; unset proven by byte-identical exports
  (three Litolff records; Brahms equal but for run serial numbers). The pages were read before the last code commit (a43a2984c):
  that commit adds only "a record with no verdicts reads nothing" for test stand-ins (three lines, read by the manager). Judged
  Brahms 77 right / 9 wrong both arms. Check 244. NOT VERIFIED: the Litolff judged set, the whole movement, any look at the print.
- B STANDS FOR THE LEDGER (Horns 49/50 written as a one-voice chord): the chain starts at bar 51, a BLACK second in a wind bar
  that `_wind_columns` (box x) does not stand in one column; with the D5 tie 50 -> 51 bound, bars 50 then 49 are untagged. The fix
  is in the wind-column test for black seconds (2.519's ground).
- LEFTOVERS TO THE LEDGER: the black second in a wind bar (Horns 51); Oboes 49, 50, 293 (unbound accidentals); Horns 48 (the arc
  at the system's edge); the Horn 293 -> 294 D5 tie (no arc for it in any run); the 294 D5 boxed three times, GATHER giving one
  stroke three page heads.

## 2.623, round 7 (2026-12-23, 14:10-18:20; a fresh Opus lane; `origin/lane-2.623-r7` 6d8ed70a1 -- code 55fb8b0a5, then only the flow map and a print sheet; switch `OMR_SLASH_READ_IN_ORDER_BY_INK`, OFF; STAGED GATHER; real page reads with the switch ON on the final code against the 12-22 / today's baselines; the manager scored the lane's saved compare files for full-size pp 1, 3, 7, 8 and Brahms pp 1, 4 and checked the final code's slash counts on pp 2, 5, 9 against the round-6 records -- they agree): CLEAN BY THE DEFINITION RECORDED THIS MORNING -- THE MEMORY PEAK WAS THE LANE'S OWN AND IS GONE; NOTHING OF HIS GOES WRONG; TO LAND (Sean: "Land the slash lane when it comes back clean")
- CAUSE (the lane's, measured): with the switch on, the head's turn (`slash_in_order.head_turn`, from `file_one_claims`) made
  one PAGE-SIZED ink mask per head and kept them all -- full-size p5 has 582 heads at 39 MB each; that one step rose 17.5 GB on
  the p5 replay, every other step under 0.9 GB; a peak inside each page, nothing carried between pages. PROCESS LESSON: round 6
  ran 31 real-mark tests, every one on a crop-sized page, so none could show a cost that grows with page area times the number
  of heads; a lane that holds one array per mark needs ONE replay on a full page with a memory sampler before its first gather.
- THE FIX: each head's ink kept as a crop of its own window with its origin (`strokes_ink_crop`, `head_oval_ink_crop`); the
  page's working arrays dropped once the slash's turn is done. That step 16.7 GB -> 0.02 GB and 29 s -> 3.6 s; the p5 replay's
  rows identical to round 6's code (2,637 rows; the same 18 slashes, the same 8 heads declined); four new tests.
- PEAKS, switch ON against the switch-off baseline: full-size pp 0,1,3 8.8 GB (11.2); pp 0,7,8 9.3 (10.9); Brahms pp 0,1,4
  13.8 (14.5; the cell map loading at the start); Novello pp 4,8 7.8 (7.5).
- HIS BARS: full-size p1 two notes unwritten -> right, one pitch wrong -> right, one slur seen -> right (Violin I bar 43; not
  traced to the slash change); pp 3, 7, 8 nothing; Brahms p1 two notes unwritten -> right, two pitches wrong -> right, two slurs
  wrong -> right, two ties and one hairpin unwritten -> right; p4 nothing. right -> wrong 0, unwritten -> wrong 0, right -> gone
  0 on every page. ONE row the criteria do not cover: Brahms p1 one slur drawn blue (seen, kind open) is now unwritten, in a
  marked bar -- NOT TRACED. Pages 2, 5, 9 were read in round 6 (clean, scored then); on the final code the slash turn's replay
  reads the same number of slashes there as the round-6 records (12, 18, 16).
- SLASHES LOST with the switch on, none his: full-size p1 stem 3062 (no bar at the old slash's height), p8 stem 2157 (the stem
  is held by a READ rest), Brahms p0 stem 792 (paper between bar and stem), Brahms p1 stem 4438 (no pair), Novello p4 stem 1699
  (two noteheads in the crop) and p8 stem 1271 (the tail of a treble clef) -- the lane's readings of crops, no truth for Novello
  (`out/print/2623-r7/novello_slash_differences.png` on the branch). Gained: full-size p0 stem 1250 (no truth).
- HIS 16 BRAHMS p0 SLASH BOXES all still read; 8 heads declined. Brahms judged tiles 414 scored, 0 moved.
- COUNTS off -> on: red bars 23 -> 22, 15 -> 15, 16 -> 16, 30 -> 30; notes not written 546 -> 545, 400 -> 400, 1001 -> 999,
  320 -> 318; blue 358 -> 352, 247 -> 247, 284 -> 271, 156 -> 154.
- TESTS on da0f3aeea: the whole fast tier ON 14,552 passed / 0 failed and unset 14,552 / 0. Check 244; flow map current.
- THE TWO VALUES STILL READ FROM A BOX (dry, every page read): stem ends from the stem's own ink instead of the stroke's box --
  221 to 720 stems per page move their ends, the slashes read change by 0; a claim that names only a rectangle holds nothing --
  5 to 59 claims per page, slashes and declined heads change by 0. Both carried to the ledger.
- NOT VERIFIED: the unset export of pp 0,1,3 and 0,7,8 equal to the baselines is trusted (proved in round 6 for pp 0,2,5,9
  only); no judged score for full-size Litolff (none exists); the 6 heads declined on Novello p8.

## 2.631, round 2 (2026-12-23 evening; a fresh Opus lane, one hour; `origin/lane-2.631` d611cf6fd; nothing under `tools/` changed; a finder OUTSIDE the pipeline, `l2631/r2/finder2.py`; the lane's counts and readings, none checked on the print; the manager looked at the disagreement sheet): THE FINDER NOW PLACES A FAR HEAD BY COUNTING LINES -- AND THE GATE FAILS WIDER: 35 HEADS WE ALREADY WRITE RIGHT DISAGREE (Litolff 32, Brahms 3). WHAT IS LEFT IS ONE MISSING STEP: NOTHING TELLS FROM THE INK HOW MANY HEADS TOUCH AT A LINE AND WHICH HEAD THE LINE GOES THROUGH
- CAUSE (the lane's): round 1's 13 disagreements and 126 "cannot tell" came from deciding by distance; read by counting (Sean
  2026-12-23: "we've measured all the spaces and know that many of these spaces are not even ... measurements don't work"), what is
  left is not spacing but the missing step above -- likeness 1 of the four probes (one mass of ink taken for one mark). PROCESS
  LESSON: round 1 re-found a fact already measured and ruled on (page-facts 2026-10-01; ROADMAP 2.44); a finder brief starts from
  the page-facts paragraph on ledger lines and the autumn benchmarks (the manager's miss in both briefs).
- WHAT A LEDGER LINE'S INK IS: a stroke as thick as the staff line (1.0 to 1.9 times it, both publishers); where it runs through
  a head it sticks out on BOTH sides (the shorter stub 0.07-0.38 of a head width Litolff, 0.10-0.35 Brahms). That rules out a
  neighbour's edge (thin then thick: "covered", not a stub) and a hollow ring's flat edge (never past both edges of the head).
- THE FINDER (ours): lines counted outward from the staff; a head is ON a line when its own ink stands on both sides of it, IN A
  SPACE when it only touches one; how many heads are in the ink from its height against the page's head height; a stack is all
  on lines or all in spaces. NEVER a stroke between staff and head that is neither a full line nor paper; never a head that
  touches no line; never a place from the box.
- THE GATE, right heads (agree / disagree / cannot tell): Litolff round 1 1,024 / 12 / 177, round 2 960 / 32 / 221; Brahms 407 /
  1 / 20, then 399 / 3 / 26. Of round 1's 126 given up by measuring: 37 agree, 10 disagree, 79 cannot tell.
- THE 35 DISAGREEMENTS by what the ink shows (`out/print/2631-r2/disagree_litolff.png`, `disagree_brahms.png`): about 12 two
  heads a third apart, each with a line through it, the outer head's line-ends hidden by the other head (the count comes out one
  line short); 5 a hollow head in the first space with a mate's ledger at its far edge, the thick ring bulging past it and read
  "through"; 5 a line at the head's staff-side edge not read (Flute Bb5 bars 103-108: the head's ink swallows the stubs); 4 a mate
  inside the staff joined to the head, the staff line read "through"; 2 a line too many; 7 not explained.
- CANNOT TELL (Litolff 221, Brahms 26): the head meets no line, hidden by the stem, a chord mate or the head's bulge 146 + 7; a
  half-seen stroke between staff and head (a stub on one side only) 46 + 15; heads and lines do not fit 13 + 4. Untried: a stub
  found on ONE free side with the other side covered.
- MEASURED DISTANCES STILL USED TO DECIDE (the lane's own list, NOT none): head count from ink height in head heights (cuts at
  1.32 / 2.2 / 2.95); "through" needs head ink a line-thickness each side; the stub minimum 0.10 of a head width; the staff may
  slide 0.6 of a space to find its lines at the head; the box's middle picks which head of a stack is ours (identification).
- NOT A RESULT (the gate failed): on the lost heads the finder speaks on 34 of 47 written one place off -- 22 at his place, 8 at
  ours.
- THE LANE'S QUESTION: where two notes a third apart touch beyond the staff and one head covers the ends of the line through the
  other, what on the page says a line runs through the covered head? MANAGER (ours, to put to Sean in a musician's words): two
  heads on one stem standing straight above one another and touching are a third apart (a second stands on the other side of the
  stem), and a third is line-to-line or space-to-space -- so the covered head's line FOLLOWS from the other head's; no stub is
  needed.

## Probe BV, round 2 (2026-12-23 evening; the same Opus agent, read-only, eighty minutes; Sean: "Send them all back"; STAGED; dry runs on the REAL path -- the saved gathered records re-adjudicated and re-exported with the rule patched in at call time, scored with the bar-truth scorers; the unpatched arm reproduced the 12-22 runs exactly on two Litolff records; the probe's counts, nothing checked by the manager; `probe-BV/r2/`, `j3.py`, `j3_rows.json`): "A BEAM ON THE STEM KEEPS THE HEAD BLACK" READS ALL 8 TARGETS AND CHANGES NO RIGHT LENGTH -- BUT ONE EXTRA NOTE APPEARS (Bassoon 278) AND ONE NEW WRONG PITCH IN BLUE (Violin 95): NOT YET, UNTIL THOSE TWO ARE EXPLAINED. THE OTHER TWO JOBS ARE NOT LANES
- CAUSE / LESSON (the probe's): jobs 1 and 2 share a root. `adjudicate_duration` reads the head's fill BEFORE the beams; once a
  black head reads hollow, rule 2.43 ("open heads are never beamed except tremolo") sets its beam count to ZERO, so the beam
  joined to its stem -- a witness from a different mark -- is thrown away; then the stem-value vote (`stem_value.py`) makes the
  whole stem a half if any head on it is a decided hollow, and `share_stem_value` writes that onto every stem-mate. The string
  exception (2.447, `_string_note_keeps_its_length`) keeps a head's own length only when its beams and flags equal the stem's,
  so it fired in no case we have. A RULE THAT SILENCES ANOTHER WITNESS (by zeroing its count) TURNS ONE WRONG READING INTO THE
  STEM'S ANSWER; the order of reads inside ADJUDICATE decides what survives.
- JOB 2, a beam on the stem keeps the head black (acted on 13 Litolff heads, 1 Brahms): the 8 targets come right (Violin 95
  Bb4/Bb5, Violin 243, Bassoon 248 G2/G3, Bassoon 278 F4/Ab4, Violin 281 -- the 5 lost and 3 stem-mates); also 11 values written
  right where nothing was, 12 extra notes gone, red bars down 2, 2, 3, 0; Bassoon 102 and Clarinet 149 stay halves; 0 values right
  -> wrong. FAILS ON TWO ROWS: Bassoon 278 an extra Ab4 written at beat 2 (the bar adds to 2.5 against 2: the one right -> wrong,
  p9); Violin 95 beat 1 Bb5 written Ab5 in blue (the one unwritten -> wrong, p3). TREMOLO GUARD: 107 heads on cells where his
  truth has a slash -- none had beam ink at the stem, so the guard (the stem's Q.STEM_SLASH row) skipped nothing and has NOT been
  shown able to fail. THREE LINES: the situation 8 lost | 7 right on Litolff, 0 | 0 Brahms; the rule (ours; the convention is
  2.43's own, read the other way): a head whose stem carries a beam is black unless a tremolo stroke crosses the stem; dry run
  reads 8, changes 0 right lengths, INVENTS 1. NOT YET.
- JOB 1, `share_stem_value` does not overwrite a stem-mate decided from its own marks: strings only -- fires on 5 + 1 stems, moves
  one bar (Violin 95: two wrong halves gone, two notes newly right in blue, one new wrong pitch in blue); every staff -- loses 14
  right pitches and 3 right ties (decided heads in conflict leave the file). NOT A LANE.
- JOB 3, flags both ways (unbeamed notes he marks an eighth or shorter): flag boxed and right 132 | 313; right from ink with no
  box 13 | 4; left open 2 | 3; too many hooks 0 | 1; never boxed 9 | 17 (almost all beamed notes or stem-mates, not flag cases).
  2.615's reader stays silent on the opens through its own conditions ("beams clear of the head"; flags disputing the old tip
  reader); with the gate lifted it reads 4 of 5 and invents 0 on 1,221 quarter-or-longer heads. Reach 2 notes a publisher; the
  hook count untested. NOT A LANE.
- THE PROBE'S QUESTIONS: (1) a hollow head and a beamed head on one stem on a string staff -- which is the note? (2) is a beamed
  stem with a hollow-looking head ever a half without a stroke on it? MANAGER: (2) is rule 2.43's own convention (open heads are
  never beamed except tremolo) and is not put to Sean again.
- NOT VERIFIED: the Brahms head acted on; three Brahms rows did not reproduce as lost; job 3's blue count fell 470 -> 431 and
  247 -> 241 with no duration verdict changed (the drop is in INFER's clef gap-fill; cause unknown); f078 and Brahms baselines
  not compared with saved runs.

## The four probes' second rounds side by side (2026-12-23 evening; manager; OURS)
- WHAT BECAME A LANE: one -- the neighbouring staff's cut-off piece (BW; ROADMAP 2.633, 18 Brahms rows, wiring only).
- ONE STEP SHORT: "a beam on the stem keeps the head black" (BV job 2): 8 lost notes and about 20 more items, invents 1.
- NOT LANES: cutting stacked signs apart (BU: 14 right notes broken); `share_stem_value` (BV); flags (BV: reach 2); the twin and
  box rules for dynamics (BX).
- MARKING THE DOUBT, sized by two probes: dynamics 21 hidden wrong marked for 40 right turned blue; accidentals 13 for 15.
  About 34, not the 100 the first rounds suggested. The largest hidden groups carry NO doubt on record (an `sf` whose s was
  never boxed; a tall box that files nothing is the one exception, 8 for 4).
- LIKENESS A -- ONE READING SILENCES ANOTHER BEFORE BOTH ARE WEIGHED: a head read hollow zeroes its stem's beam (BV); a spelled
  word is DECIDED with no candidates though its letters were doubted (BX); a refusal that is not this bar's counts as this bar's
  unwritten note and stops the placement (BW); a too-tall sign box files nothing, so its note is never asked (BU). In each the
  second witness exists in the record and is dropped by the ORDER of two steps, not by a missing reader.
- LIKENESS B -- A MARK'S OWN THIN STROKES GO WITH THE STAFF LINES: the bars that join a sharp's or natural's uprights are cut
  when the staff lines are lifted (BU); `pp` on the staff lines is written `p` (BX); a flat tie on a staff line is refused as a
  line (BU round 1); a ledger line's stubs at a head (2.631). Not yet counted as one cause across marks: a candidate for the
  recount.
- LIKENESS C -- TOO FEW BOXES LEAVES NO TRACE: the `sf` with no s, a head merged into its chord's blob, a staccato never boxed,
  a sign fused with its neighbour. Only a look at the ink beside a read mark finds these; no flag in the record can.

## Probe BV, round 3 (2026-12-23, 19:15-19:20; the same agent, read-only, three minutes; the two failing rows of "a beam on the stem keeps the head black" traced; the probe's readings, not checked): BOTH FAILING ROWS ARE HEADS ALREADY WRITTEN WRONG THAT MOVED -- THE RULE INVENTS NO HEAD; TWO OLDER FAULTS STAND BEHIND THEM, AND THE TREMOLO GUARD STILL HAS NO CASE THAT CAN MAKE IT FAIL
- Bassoon 278 (p9; the print: an eighth rest, then three beamed eighth chords F4 + Ab4 on one stem). Unpatched we write Ab4 a
  quarter, a half, an eighth ending at beat 3.5 (past the bar's end, scored wrong there) and F4 in another voice from beat 0.
  Patched the half-read Ab4 and its F4 become eighths (right) and the third Ab4 -- THE SAME HEAD -- moves from beat 3.5 to beat
  2, where the scorer pairs it as right -> wrong. Behind it: (i) the first Ab4 reads its own eighth (DECIDED, beam read) and
  EVALUATE `share_stem_value` overwrites it with the stem's quarter, its F4 mate left open (`beams_ambiguous`, `several_stems`)
  -- job 1's fault; (ii) the heads sharing one stem are exported in two voices, the bar's rest only in voice 1, so F4 lands at
  beat 0. No live lane owns either (2.625 is seconds; this is a third).
- Violin 95 (p3; his bar: Bb4 + Bb5 together, then C6, Bb5, Ab5, eighths). The beat-1 Bb5 head is written in NEITHER arm: at
  GATHER its ink is taken by an accidental (`claimed_by:accidental`). Patched, the Ab5 (right for its own head) moves up to beat
  1 and is paired with his Bb5; the bar is blue (counts 1.5 of 2). An older claim-order fault; no live lane owns it.
- THE TREMOLO GUARD: 62 stems on the saved pages carry a tremolo stroke row; every hollow head on them shows no beam ink, so
  the rule never reached its check. No stem with both a stroke and beam ink, no two-note tremolo (hollow heads joined by
  beam-like bars) in the saved pages. A real case is still owed (rule 7).
- THE THREE LINES, restated: the situation -- a head read hollow whose own stem carries joined beam ink: Litolff 8 lost | 7
  right, Brahms 0 | 0; the rule (ours; rule 2.43's convention read the other way): a head whose stem carries a beam is black;
  NEVER where a tremolo stroke crosses the stem, NEVER a two-note tremolo between two stems (both untested); dry run reads 8,
  changes 0 right lengths, invents 0 heads -- and the bar-truth gate still shows one right -> wrong (p9) and one unwritten ->
  wrong in blue (p3), both from the two older faults above.

## 2.633, round 1 (2026-12-23 evening; Sonnet lane, ninety minutes, then a read-only trace; `origin/lane-2.633` 802f83ef5; switch `OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS`, an allow-list, OFF; STAGED EXPORT wiring only (`_place_items_in_time`); each record adjudicated once and exported unset and ON on the lane's head; the manager read the lane's saved score files for all nine pages -- they agree): BUILT; BRAHMS CLARINET 10 AND HORN 68 COME RIGHT, LITOLFF'S JUDGED BARS UNMOVED; ONE ROW STOPS IT -- A WRONG SLUR IN CLARINET 10 LOSES ITS RED-BAR COVER. THAT SLUR IS ONE PRINTED ARC WRITTEN TWICE (an older fault). ROUND 2 FIXES IT AT THE CAUSE
- CAUSE (the lane's, verified in the code by it): a neighbouring staff's tip or rest at the edge of a bar's strip is rightly
  refused as cut off; EXPORT's `_place_items_in_time` counted that refusal as "a note of this bar not written" and would not
  place the two players in time. LESSON: EXPORT trusted "a refusal exists" and never asked why it was refused.
- HIS RULING: DECISIONS 2026-09-22 (the six `clipped_fragment` boxes "are the tips of notes belonging to the NEIGHBOURING staff,
  each of which is fully boxed in its own staff's cell") covers HEADS; the rest form (`rest_clipped_by_crop`) is OURS, not
  confirmed. "CUT OFF" IS DECIDED BY THE BOX today (the glyph box's edge within 1 px of the cell's crop edge;
  `notehead_precision._clipped_fragment`, `family_precision._rest_clipped_by_crop_refusal`) -- a weakness carried to the ledger;
  the lane connected the decision, it did not rebuild the reader.
- THE RULE: a mark cut off at the strip's edge is another bar's mark and does not stop the two players being placed in time;
  NEVER a refused piece of the bar's own ink (a cut head inside the strip, an open value, a rest taken for a flag). Only the two
  fates `not_a_notehead:clipped_fragment` and `not_a_rest:rest_clipped_by_crop` are skipped, and counted
  (`two_voice_bars_placed_past_a_cut_off_piece`, `two_voice_cut_off_pieces_not_counted`). Ten tests on seven real saved bars;
  with the fate list emptied Horn 68 and Clarinet 10 are refused again.
- WHAT MOVED, ON against unset (unset byte-identical to main on all four records): Brahms p1 Clarinet 10 -- pitch wrong -> right
  2, unwritten -> right 1; value 1 + 1; rest unwritten -> right 1; extras gone 2; ties unwritten -> right 2. Brahms p4 Horn 68 --
  pitch 2 + 1, value 1, rests 2 + 1, staccatos 2 + 1, extras gone 2. Litolff pp 1, 2, 3, 5, 7, 8, 9: nothing on his judged bars.
  Red bars Brahms 16 -> 14; Litolff unchanged; blue 358 -> 355 on one record (p3 bar 78, unjudged: an "unread" word gone, three
  notes blue -> plain; the scrap was the staff below's cut-off head, crop checked by the lane). Bars placed past a cut-off
  piece: Brahms 22, Litolff 16 + 13 + 6; only Clarinet 10 and Horn 68 change a note's beat. In 20 unjudged Litolff bars a one-line
  chord becomes two placed voices with the same pitches and beats; three dynamics there take another note as host. Judged scores
  identical off and on, all four records.
- THE ONE ROW (Brahms p1 Clarinet 10, "slur right -> wrong, HIDDEN"), TRACED: the lower player's long curve under the two G4s of
  bar 10 into bar 11's G4 is printed as two ties. The record reads its ink TWICE: page-arc runs 120 and 121 write the two ties
  (right, his truth) and the arc-kind verdict on the same boxes writes a SLUR from the first G4 to bar 11's G4. Both arms write
  the same ties and the same slur on the same notes; only the beat label differs (3.5 inside the red bar unset, 0.5 with the
  switch on), so the scorer shows one wrong slur as a gone / appeared pair. The dedup at `export.py` about line 5465 drops a slur
  joining exactly the same two notes as another reading; a slur spanning a three-note tie chain survives. AN OLDER FAULT: ONE
  ARC'S INK WRITTEN TWICE (the north star: all ink is accounted for one time). `crop_br_p1_clarinet_10_11.png` in `l2633/`.
- TESTS: the whole fast tier ONCE, ON: 14,586 passed / 1 failed (the two new counters needed their AWAITING_NIGHT entry; added;
  81 related tests re-run, the whole tier not). The symbol's set unset 760 passed / 1 failed (`test_staged_meaning`, fails on a
  clean main too). Check 244.
- LEFT: Brahms Oboe 9 (two flag boxes on one stem); Flute 9 (next refusal: a value not read); Litolff Clarinet 163 not found in
  these records. NOT VERIFIED: that every skipped piece lies well beyond its own staff; the per-arc count over all 57 bars.

## 2.631, round 3 (2026-12-23 evening; a fresh Opus lane, 45 minutes; `origin/lane-2.631-r3` f9a8a49c8; nothing under `tools/` changed; the finder outside the pipeline, `l2631/r3/`; sheets `out/print/2631-r3/`; the lane's counts and its own look at the sheets): NOT PROVEN -- PLACING IS NOW ALMOST ALL COUNTING, AND THE WALL IS THE FIRST STEP: HOW MANY HEADS ARE IN A LUMP OF INK. HOLES AND NARROWINGS COUNT HEADS RIGHT ONLY 72-86% OF THE TIME; ABOUT 30 OF THE 36 DISAGREEMENTS ARE A WRONG HEAD COUNT
- CAUSE (the lane's): on Litolff two black heads a third apart often merge with NO narrowing between them (read as one head
  touching a line at each end); two hollow heads a third apart meeting at a line have their white centres lined up along the
  slant, exactly like one hollow head with a line cut through its centre. PROCESS LESSON (the lane's): the head count against
  his number of notes should have been the gate BEFORE any placing; a count that agrees 72-86% cannot carry a rule that needs
  zero wrong. MANAGER'S OWN MISS: the round-3 brief asked for a head count by holes and waists and did not name the work already
  done on exactly this -- Probe AY's seven rounds ("one head or several, read from the ink": ask each line and space along a
  stem whether a head like the page's own sits there; a yes can be trusted, a no cannot), Probe BA (hollow heads are wider than
  black ones), and lane 2.614, LANDED 12-22, which reads the hollow heads along a stem at GATHER
  (`Q.HALF_NOTE_HEADS_ALONG_STEM`). Round 4 starts from those.
- THE GATE after each step (agree / disagree / cannot tell; Litolff of 1,213, Brahms of 428): round 2 960 / 32 / 221 and 399 /
  3 / 26; heads counted by holes and narrowings 816 / 139 / 258; + the third rule and "a line at the head's staff-side end not
  read is cannot tell" 775 / 108 / 330 and 349 / 7 / 72; + a stub on one free side 778 / 111 / 324; + a line through a hollow
  head crosses its hole 770 / 112 / 331; + a place only from a line through or touching 748 / 53 / 412; + another head between
  the staff and ours is cannot tell 705 / 39 / 469 and 297 / 7 / 124; + touching means no paper between, a slanted hole's halves
  joined: 721 / 29 / 463 and 297 / 7 / 124.
- THE HEAD COUNT against his notes at the stem: hollow, by holes -- Litolff 232 of 323 (two heads read as one hole 45; no closed
  hole 41); black, by narrowings -- Litolff 763 of 890 (74 two-head lumps read as one, 47 single heads read as two), Brahms 347
  of 421 (51 read as one). The narrowing's depth does not separate one head from two on his heads (single heads reach 0.71
  line-thicknesses at the 90th percentile; the median two-head lump is 0.71).
- THE THIRD RULE (Sean 12-23) placed 53 Litolff heads (49 agree, 4 disagree) and 24 Brahms (22, 2).
- THE 36 DISAGREEMENTS: two black heads merged, counted as one 11 + 3; one black head given a narrowing too many 2 + 2 (a ledger
  line's ragged edge); two hollow heads read as one hole 6, a three-head stack read as two 1; count right but lines off 9 + 2 (a
  ledger running on into the neighbouring heads of a beamed run read as touching 3; a line lost inside a chord mate 1; a line
  too many above a hollow D6 2; unexplained 3 + 2).
- CANNOT TELL (463 | 124): two readings disagree 155 | 64; another head between the staff and ours 98 | 54; a line at the head's
  staff-side end not read 97 | 3 (reading it as a line would be right on 64 and wrong on 33); the head meets no line 53 | 1; no
  closed hole 38 | 2.
- NUMBERS STILL DECIDING: sizes from the page's own ink (line thickness, head width) -- allowed; CUTS with no clean boundary on
  his heads: a narrowing deeper than one line thickness; half-holes joined within a line's thickness; "through" a black head =
  nearer its middle than its edge; inherited: smallest hole 3% of a head's area, smallest stub 0.10 head width, staff slide 0.6
  of a space. Gone: the head count from height; the thickness and tolerance tests for through / touching.
- NOT A RESULT (the gate failed): lost Litolff heads one place off (47) -- speaks on 15: 8 at his place, 4 at ours, 3 elsewhere.
  His seven 12-15 far heads: silent on all it could see. Novello pp 4-5 (no truth): speaks on 54 of 68, 50 at our written place.
- THE LANE'S QUESTION (not put to Sean: page-facts already holds his 12-14 words on the hollow third on one stem, and 2.614 reads
  it): is the height of the pair -- two notes tall against one -- the way to tell two hollow heads a third apart from one head
  with a line through it?

## 2.633, round 2 (2026-12-23 night; a fresh Opus lane, 25 minutes; NOTHING BUILT -- `origin/lane-2.633-r2` 4e007aea1 is round 1 with main merged in; STAGED; each record re-adjudicated once on the merged tree, the rule applied by a scratch wrapper; `l2633/r2/proto.py`, `proto2.py`, `boxslurs.py`): ROUND 1'S TRACE OF THE CLARINET 10 SLUR IS WITHDRAWN -- IT IS NOT ONE CURVE WRITTEN TWICE. IT IS THE UPPER PLAYER'S LONG TIE WITH ITS LEFT END BOUND TO THE WRONG NOTE, BY THE OLD BOX PATH, AFTER THE PAGE PASS ABSTAINED. "AN ARC'S INK IS WRITTEN ONCE" REACHES NOTHING ON EITHER PUBLISHER
- CAUSE (the lane's): the wrong slur is the upper player's long tie, the dotted-half Bb4 into bar 11's Bb4. The page pass read
  that curve as run 118 and ABSTAINED: its left end was left open (`continues_in_another_curve`, candidate `2/2/4`). Under the
  existing rule that a box seen only by an abstained run keeps its old arc, the BOX path wrote the curve anyway (`arc_kind`
  decided slur on `2/2/18`), putting the left end on the lower player's G4 over the dotted half by a margin of 0.018 of a space
  (the record keeps the runner-up). The two ends then differ in pitch, so it is a slur G4 -> Bb4. The lower player's two ties
  (runs 120, 121) are a different curve in different ink: slur strokes {3191, 3497}; ties {3165, 3209, 3214, 3289, 3324} and
  {3366, 3374, 3532, 3548, 3562}; no overlap. RULE 8's fault (a fallback converts "cannot tell" into an answer) -- and the old
  reader standing beside the new one (Sean 2026-11-13). PROCESS LESSON: round 1's trace matched the readings by the NOTES they
  join and the boxes nearby, not by their INK; the record already carries the ink (page strokes per reading) and comparing it
  would have caught it.
- THE DRY RUN OF "ONE PRINTED CURVE IS WRITTEN ONCE" ("the same ink" = every page stroke of the slur is among the strokes of the
  written ties; by ink, no box test; all written tie runs carry their strokes): slurs bound at both ends whose ink is wholly in
  written ties -- 0 on Brahms pp 0, 1, 4 and 0 on full-size Litolff pp 0, 1, 2, 3, 5, 7, 8, 9. Eight Brahms slurs share ONE
  stroke with a tie (a slur touching its tie where they meet): kept. Six single boxes decided slur whose ink is wholly in ties
  were not being written anyway (files byte-identical). REACH 0: no lane, nothing built.
- WHERE 2.633 STANDS: round 1's gains (Clarinet 10, Horn 68) stand; the one failing row stands -- an older binding fault the
  cut-off switch uncovers. The two ways on, neither proven, neither in 2.633's fence: where the page pass abstained on an end and
  the old path's end won by a near-tie, write the arc with that end unread; or mark such an arc blue from the margin the record
  keeps. The ground of 2.620 / 2.621 and of the abstained-run fallback measured in 2.305 r3.
- NOT VERIFIED: whether his truth's upper Bb4 tie is lost today because its ink went to this slur (likely); that `page_strokes`
  and `tip_ink.own` mean the curve's own ink in every case.

## 2.627, round 1 (2026-12-23, 15:30-20:00; Opus lane; `origin/lane-2.627` 541a6255d, 69 commits behind main, not merged; switch `OMR_RESTING_PLAYERS_WHOLE_BAR`, an allow-list, OFF; STAGED ADJUDICATE (`rhythm._page_ink`, `_rest_by_line_and_side`) + EXPORT (`_resting_players_whole_bar`); re-adjudications of the saved page records, both arms the lane's own; the manager scored the lane's saved compare files for full-size pp 1, 2, 3, 5, 7, 8, 9 -- they agree): BUILT -- THE RESTING PLAYER'S WHOLE REST IS THAT PLAYER'S WHOLE BAR; ON HIS PAGES 29 ITEMS MOVE TO RIGHT, 0 RIGHT GO WRONG; ONE OLDER WRONG PITCH (Flute 167, C6 for his D6) LOSES ITS COVER AND STANDS PLAIN
- CAUSE (the lane's): the 2.531 rule (a rest hanging from a line is a whole rest, one sitting on it a half) is right, but on
  EVERY saved record no page claim that carries `page_strokes` has a `family`, so `rhythm._page_ink` named the rest's own
  claimed ink by its stroke-list text and the rule refused it as `ink_owned_by:whole_rest`. Where the rest was read, 2.257's
  three conditions refused it its own voice whenever the notes did not fill the bar. At Flute 167 the boxed rest and the 2.600
  search read ONE block twice (the stroke's centre lies half a pixel above the box's top edge, so a box-centre test missed it).
  PROCESS LESSON: a field that is empty on every record makes a correct rule look as if it misfires -- count a field on a real
  record before tuning the rule that reads it; joining marks by box centre fails by a fraction of a pixel, join by shared ink.
- THE RULE, three steps: (a) a claim with no family whose owner is the whole rest or a rest is the rest's OWN ink (never ink
  owned by a dynamic, an arc, a head); (b) a decided whole rest beside a chord on a shared wind staff is the resting player's
  whole bar, its own voice from beat 1, sized to the meter in force (never a half rest, a one-player staff, or notes stemmed
  both ways; the size from the meter, never the bar sum); (c) one block seen twice is one rest -- joined by shared stroke,
  never by box. 2.257's "the others fill the meter" is replaced by the ink reading plus "a whole rest is the bar"; "no stem
  down" is dropped (one line is stemmed by pitch), its case kept as a never.
- HIS PAGES, ON against unset (unset byte-identical to the baselines; Brahms ON = OFF): rests unwritten -> right 15 (p5 nine);
  extras gone 7; pitch wrong -> right 2, unwritten -> right 2; values unwritten -> right 3. right -> wrong 0, right -> gone 0.
  TWO WRONG-WAY ROWS: p5 Oboe 159 a wrong whole rest gone (his eighth rest is never read: the same first cause as Clarinet 163);
  p5 FLUTE 167 beat 1.5 -- pitch unwritten -> wrong, PLAIN, HIDDEN: the head is read C6 (his D6) in both arms; unset it was
  written four beats late inside a red bar, ON it stands at its beat in a bar no longer red. An older far-head misread (one
  place off beyond the staff: 2.631's ground), uncovered. Red bars 31 -> 29 on the pp 2, 5, 9 record; notes not written -1,
  -8, -1; blue +2 (Oboe 159).
- TESTS: controls on real rows (Flute 166, 223, 167, Oboe 268/33; the nevers Flute 284 a dynamic, a Brahms arc, Mozart half
  rests; the one-player and two-voice nevers are DERIVED from real bars, not his marks); the symbol's set unset 1,376 passed; ON
  one old synthetic test of 2.257's bar-sum rule pinned to the switch off with the new rule asserted on the real Oboe 268 bar;
  the whole fast tier ONCE, ON, final head: 14,530 passed / 0 failed. Check 244.
- LEFT FOR THE LEDGER: Flute 160 (boxed as a quarter rest); Flute 284 (its stroke's owner calls the ink a dynamic though a
  whole-rest claim also names it); Clarinet 277 not traced; Clarinet 163 and Oboe 159 (an eighth rest never read); about 18
  Brahms whole-rest blocks that hang but are refused as owned by an arc, head, ledger line or accidental (not checked); 2.600's
  exclusion by box centre (`rest_search._other_players_whole_rest`) should go by ink.
- NOT VERIFIED: a resting player in the UPPER voice (Brahms Horn 21: the rule always puts the rest in the lower voice); pp 4
  and 6; nothing run against today's main.
- A LIKENESS ACROSS TONIGHT'S LANES (manager, OURS): 2.627 (Flute 167's pitch), 2.633 (Clarinet 10's slur) and 2.625 round 1
  (Horn 293's tie) each make a bar add up and thereby strip the red bar from an OLDER wrong reading inside it, which the
  checker then counts as hidden. The red bar was the only mark those readings had.

## 2.629, round 1 (2026-12-23, 15:30-20:30; Opus lane; `origin/lane-2.629` 4707a0f99; switch `OMR_STACCATO_DOT_ON_ITS_OWN`, an allow-list, OFF; STAGED ADJUDICATE (`rhythm.adjudicate_dot_role`, new `staccato_ink.py`) + EXPORT (`_place_dot_role_marks`); re-adjudications of the saved page records; the manager scored the lane's saved compare files for full-size pp 1, 2, 3, 5, 7, 8, 9 and Brahms pp 1, 4 -- they agree): CLEAN -- 17 WRONG STACCATOS COME RIGHT (Litolff 13, Brahms 4) AND ONE UNWRITTEN ONE IS WRITTEN RIGHT; NOTHING ELSE MOVES, NOTHING RIGHT GOES WRONG. TO LAND
- CAUSE (the lane's): `adjudicate_dot_role` decided "staccato" from where the dot's BOX sat and nothing else -- it gave the dot
  to the head whose box centre was nearest, the home staff first with no distance limit, and never asked whether the ink under
  the box is a dot at all. So an f's knob and the full stop of "cresc." became staccatos, and a dot printed between two staves
  went to a home head 2-13 spaces away while a head of the other staff stood within one. PROCESS LESSON (the lane's): its first
  dry run refused a dot wherever a word claim held its ink and lost two real Brahms staccatos (a word reader listing the dot
  among the letters of "a 2"; a word-claim box never read) -- a claim made from a rectangle or a reader's letter list is not
  evidence about a dot; only what a reader actually READ is.
- THE RULES (OURS except where quoted; they run only on a dot already decided "staccato"; augmentation dots and abstentions are
  never asked): A. IS IT A DOT AT ALL -- a small round dot standing on its own; refused where its ink runs on past the dot or is
  more than one piece, where it is the full stop of a READ word ending in ".", or where all its ink lies inside a dynamic the
  letters reader READ (f, ff, sf). NEVER refused for touching a staff line or another mark at a point (Sean 2026-10-09,
  2026-11-26); never on a word's rectangle or letter list; never on an unread dynamic. B. WHICH NOTE -- the head whose INK stands
  nearest the dot's ink in its column, on this staff or the one above or below in the same bar; it moves only where that head is
  strictly nearer than today's owner (on both publishers the right head is 0-1 space away, the far one 2-13; no cut-off number).
  C. ONE PRINTED DOT IS WRITTEN ONCE -- a note carries one staccato however many copies of the dot name it. INK OR BOX: the dot's
  shape and place from stroke ink; a head's place from its own ink, or its box where none was filed (labelled "box").
- HIS PAGES, ON against unset (unset byte-identical to the baseline on all four records; the Litolff ON files byte-identical to
  the dry run): staccato wrong -> right Litolff p1 6, p3 2, p5 2, p8 1, p9 2; Brahms p4 4, and unwritten -> right 1; pp 2, 7 and
  Brahms p1 nothing. Every other kind 0 moved. right -> wrong 0, right -> gone 0, unwritten -> wrong 0. Litolff wrong staccatos
  24 -> 11, right 77 kept; Brahms 9 -> 5, right 191 -> 192.
- CONTROLS: 15 real marks with their pixels (two sf knobs, the ff knob, the "cresc." stop refused; staff-line touches and two
  dots touching another stroke kept; Oboe 103 and Cello 71 moved between staves; own-staff and the twin copy unchanged; "a 2" and
  the unread dynamic kept), each shown failing without its guard. GAP: no real staccato on these pages touches a slur or beam in
  its pixels, so that never has no real-mark control. TESTS: the symbol's set 628 passed ON and 628 unset; the whole fast tier
  ONCE, ON, final head: 14,551 passed / 0 failed; two old 2.124 tests (several dot rows on one head) pinned to the switch off
  with the new rule asserted beside them. Check 244.
- LEFT FOR THE LEDGER: Litolff still wrong 11 (p1 1, p3 2, p5 3, p7 2, p8 2, p9 1); Brahms Horn 68; Horn 78 (the dot's ink is
  held by its own note's claim); a piece at share 0.56 against the 0.5 cut (Litolff p7); staccatos never boxed Litolff 9, Brahms
  14; the Brahms p4 accents dropped at `articulation_owner` not looked at; truth questions Brahms Viola 70, Cello 78, Contrabass
  76, Clarinet 78. NOT VERIFIED: whole movements; a third publisher; that "a letter's knob is not a staccato" has been put to
  Sean in words (his truth pages mark the four knob cases as no staccato).

## 2.631, round 4 (2026-12-23 night; a fresh Opus lane, 37 minutes; `origin/lane-2.631-r4` e15c92a50; nothing under `tools/` changed; the finder outside the pipeline, `l2631/r4/`; 15 sheets `out/print/2631-r4/`; the lane's counts; the manager looked at the wrong-count sheet and read his truth for those bars): NOT YET PROVEN, BUT THE WALL MOVED -- THE HEAD COUNT IS NOW RIGHT (0 wrong on black heads, both publishers; 2 "wrong" hollow counts are one chord where the PRINT shows two heads and his truth three). THE GATE: Litolff 762 agree / 7 disagree / 444 cannot tell (round 3: 721 / 29 / 463), Brahms 350 / 1 / 77 (297 / 7 / 124)
- CAUSE (the lane's): round 3 counted heads by holes and waists, which miss when two heads touch, a ring is worn open or a line
  crosses the head, and a wrong count put the whole stack a third off. Round 4 counts heads from their SOLID CORES: the ink in
  the head's own columns with lines, stems, slurs and ties worn away by a disk one staff line thick, in units of THIS PAGE'S own
  head height (black and hollow each against its own). Holes and waists only confirm. PROCESS LESSON: a count is its own stage
  with its own gate -- most of round 3's disagreements were count errors showing up as line errors (6 of its 36 remain).
- TAKEN FROM THE EARLIER WORK: Probe AY -- "a head like this page's own sits here", a yes trusted, a no never (an unsettled gap
  is cannot tell); Probe BA -- hollow and black heads differ in size, each counted against its own; 2.614 -- its hollow-hole
  reader confirms a count, never places.
- STEP A, THE HEAD COUNT (right / wrong / cannot tell): Litolff black 835 / 0 / 55, hollow 269 / 2 / 52; Brahms black 401 / 0 /
  20, hollow 2 / 0 / 5; the lost heads' stems Litolff 48 / 0 / 5, Brahms 2 / 0 / 1. (Round 3: hollow 232 of 323; black 763 of
  890 and 347 of 421.) A third and a fourth inside one two-head lump overlap in length (two merged black fourths, p1 Flutes 18,
  p3 Flute 101), so a two-head lump is not trusted to tell a third from a fourth.
- THE TWO "WRONG" COUNTS ARE A TRUTH QUESTION: full-size p5 Flute, the tiles labelled bar 169 -- the print shows two hollow
  heads, on the first and third ledger lines, the second ledger line empty between them. His truth (generated, carried from the
  pocket page; `imslp984073/6.json`): bar 168 `An5+C6+Eb6/2~`, bar 169 `A5+C6+Eb6/2` (his words: "112 Nat sign only on the A",
  "113 good"), bar 170 `An5+Eb6/4`. To put to him with a proper whole-staff crop: is a C6 printed on that stem?
- STEPS B-D: two rules added (OURS): two printed lines never stand closer than half a space (of two strokes that close keep the
  one seen with both ends); a head may stand right against the staff's outer line and hide no ledger line only where it stays
  clear of the next ledger line out and that line stands one space from the staff. "Another head between the staff and ours"
  98 | 54 -> 49 | 23.
- THE 8 DISAGREEMENTS LEFT: a tilted hollow head whose ring reads as a line (Flute D6 221, 230 -- round 3's fault too); a line
  at the head's edge decided by a fraction of a space (Flutes C6 74, Flute G6 250, Violin A5 297, Brahms Bassoon Cb4 12);
  Bassoon 278 (black ink typed as a half note; the stack a third low); Bassoon 281 (his two notes on one stem carry two clefs:
  the comparison's error, not the finder's).
- STEP D, "a line at the head's near end not read" (111 cases), DRY RUN ONLY, not in the gate: ledger lines stand a space
  apart -- the head's near end a full space out from the last line read means the stroke at its end is the next ledger line and
  the head hangs beyond it; half a space out means that line runs through the head (stubs both sides of its middle). On his
  heads: "on the line" 0.29-0.65 of a space (median 0.44), "space beyond" median 0.90 (mostly 0.59-1.36). Cut 0.55 / 0.70 with
  cannot tell between: Litolff 84 agree / 15 cannot / 7 disagree (6 of the 7 are the dry run scoring the wrong head of a
  two-head stack), Brahms 4 / 0 / 1; real misses Oboe 247 (0.79), Brahms Bassoon 75 (0.29).
- NUMBERS STILL DECIDING: sizes from the page's own ink (line spacing, line thickness, the page's head height and width per
  kind); CUTS, each with both sides shown on his heads: one head or two by lump length past one head (one head to 0.47 | 0.34 |
  0.32, two from 0.97 | 0.90 | 0.92, cannot tell between); the paper gap that chains the next oval (under 0.40 of a space;
  cannot tell 0.40-1.00); crumbs; two lines never closer than 0.5; the next line out within 1.25 of the staff.
- INK OR BOX: count, head rows, lines, through or touching, gaps -- ink; the box gives the columns to look in and the starting
  row. BLACK OR HOLLOW STILL COMES FROM THE RECORD'S TYPE (a box value): the share of hole does not separate the kinds on
  Litolff's thin slits.
- NOT A RESULT (the gate is not passed): lost Litolff heads one place off (47) -- at his place 14, at ours 7, elsewhere 1,
  silent 25; further off (6) ours 1, elsewhere 1, silent 4; Brahms (3) at his place 1, silent 2.
- NOT VERIFIED: step D inside the finder; a third publisher; Brahms hollow (7 cases); the cannot-tell sheets beyond the first of
  each group.

## Probe BY (2026-12-23 night; the 2.633 round-2 agent, Opus, twenty minutes, read-only, nothing built, no commits; STAGED; the four saved records re-adjudicated once, a scratch wrapper at export; `l2633/r2/probe/`; the probe's counts, "right" by the scorer's place-matching, no crop looked at): AN ARC WRITTEN PLAIN THOUGH THE PAGE PASS ABSTAINED ON IT -- 59 ON HIS PAGES: 37 RIGHT, 13 WRONG, 9 NOT JUDGED. PROOF OF REACH: NOT YET -- nothing in the record tells the wrong from the right; marking them all costs 32 right arcs for 11 wrong ones
- CAUSE (the probe's): where the page pass abstains on an arc, the 2.223 box-curve binder still writes it plain (it traces the
  same ink, from GATHER's system curve on the detector box; `ARC_KIND` page binding, `TIE_PAIR` `paired_by_page_binding`). It is
  a second reader of ours, not the retired old box path. WHAT WAS TRIED: 2.305 round 3 -- dropping every arc of a box tied to
  an abstained run removed 43 arcs a plate, 11 of them his right Brahms p0 arcs, so they were kept "until the fallback is
  retired (Sean's call)"; Sean 2026-11-13, of keeping the old binder for what the page arc reader declines: "I don't want to use
  old methods because new ones don't work - that is patchwork that doesn't help us actually work better" -- on 11-16 the old box
  path and tie pairing were retired, the 2.223 curve binder was counted as our own reader and kept; 2.608 reads an open end from
  the arc's own line but refuses ties; 2.620 stopped with no buildable rule; 2.621 draws every traced line not already in the
  file, its "never twice" checked only by the notes an arc joins.
- COUNTED BOTH WAYS (59 fallback arcs on his truth pages): RIGHT 37 -- Brahms 15 (10 slurs, 5 ties), Litolff 22 (6 slurs, 16
  ties); WRONG 13 -- Brahms 5, Litolff 8; not judged 9. Why the page pass abstained: `end_far_beyond_head` 19, no page run 10,
  `continues_in_another_curve` 9 (+2 at a system's edge), `two_columns_at_end` 9, `head_on_the_arcs_far_side` 3,
  `nearer_note_on_another_staff` 2.
- THE MARGIN BY WHICH THE CURVE BINDER CHOSE ITS END IS NOT A BOUNDARY (right | wrong): under 0.05 of a space 2 | 1; 0.05-0.1
  1 | 0; 0.1-0.25 0 | 2; 0.25 and over 34 | 10.
- THE 13 WRONG (hidden = plain in an unmarked bar): Brahms p1 Oboe 8 three slurs, hidden; Brahms p1 Clarinet 10 a slur where he
  has none (in a red bar today, hidden with 2.633's switch on); Brahms p1 Horn 8 a tie for his slur, blue; Litolff p2 Bassoons
  81 a slur on another note, hidden; p2 Violin I 81 a slur one note short, hidden; p5 Violin 148, 160 slurs where he has none,
  hidden; p8 Bassoon 251 the same, hidden; p9 Bassoon 296 the same, hidden; p9 Bassoon 298 a slur for his tie, blue; p9 Cello
  283 a tie where he has none, hidden. TEN OF THE 13 ARE HIDDEN ON MAIN TODAY.
- THE RULE CANDIDATES, DRY: (a) every fallback arc blue -- marks 11 wrong plain arcs (Brahms 4, Litolff 7), turns 32 right
  plain arcs blue (15, 17); right -> wrong 0, invents 0, with the cut-off switch off and on; (b) blue only under a margin --
  DEAD (no boundary); (c) the abstained end unread -- the same 11 at best, 32 right arcs lose an end; slurs only -- marks 10,
  costs 16; "a fallback slur whose page run said continues in another curve" -- 4 wrong | 0 right on Brahms, 0 | 0 on Litolff,
  all four in two bars of one page: one publisher, not proof.
- CLARINET 10's UPPER TIE: in his truth (bar 10 `Bb4/2.~ || r/8 G4/4~ G4/4.~`; his note on bar 11: both players "tied in from
  bar 10, one tie above and one below") and LOST today -- its ink (run 118) is written twice instead, as the wrong plain slur
  from G4 and as 2.621's dashed blue "seen" curve from the dotted half.
- WHERE THIS LEAVES IT (manager): no lane -- the reach is 13 wrong arcs and no rule separates them. The first cause is the page
  pass ABSTAINING (59 times on nine pages): each abstain reason is its own ink situation for the ledger recount
  (`end_far_beyond_head` 19 the largest). 2.633's one failing row is one of a family of ten already hidden on main.

## 2.628, round 2 (2026-12-23, 19:00-21:00; Sonnet lane; `origin/lane-2.628-r2` 2edede9ec, main merged; switch `OMR_FILLED_KEY_ONLY_KEY_BLUE`, an allow-list, OFF; STAGED EXPORT (`guess_of`, the key's flag) + `lilypond.py` + the scorer `bar_truth.py`; each record adjudicated once and exported unset and ON; the manager scored the lane's saved compare files for all nine pages with the old and the new scorer -- they agree): CLEAN -- WHERE THE PART'S KEY WAS FILLED IN AND NOT READ, THE KEY CARRIES THE BLUE AND THE PLAINLY READ NOTES UNDER IT GO BLACK: 56 notes on his pages (53 right, 3 wrong and inside red bars), no pitch changes, nothing right goes wrong. TO LAND
- CAUSE (the lane's): `export.guess_of` walks a note's basis and returns the first `infer:` decider, so a key INFER filled in for
  the part (`infer:fill_part_key`) painted every note under it blue -- while the filled key itself was flagged by nothing (no
  blue key, no word). LESSON: round 1's again -- list every writer of a guess before ruling on it.
- EVERY WRITER OF A GUESSED KEY (STAGED): INFER `fill_part_key` (`key_from_document_majority`, `key_from_other_systems` -- his
  ruling; `key_kept_own_printed`, the staff's own earlier printed key kept -- OURS, treated the same); ADJUDICATE
  `adjudicate_key_signature` (`markers`, `fitted_no_markers`, `key_slots`: neither key nor notes blue today, not covered by his
  ruling, NOT TOUCHED -- `fitted_no_markers` is 13-14 staves in each Litolff record: a ledger candidate); ADJUDICATE
  `adjudicate_key_change` (2.380: already a blue "key" word / a red "key?"); EVALUATE `respell_accidental` only applies the key.
- THE RULE (OURS, under his "Yes, just the key in blue"): where the part's key was filled in and not read, the key signature
  carries the blue (the key element coloured on the line's first bar, a blue "key" word over the first bar of every line the
  filled key governs; LilyPond the same, text generated, NOT compiled); a note whose place was read plainly, with no doubt of
  its own, is written black. NEVER a note with a doubt of its own (only the reason "the key was filled" is lifted); never the
  key written plain.
- HIS PAGES, ON against unset (unset byte-identical to today's main on all four records): notes blue -> black p3 23 (20 right,
  3 wrong), p9 6 right, p7 2 right, Brahms p1 25 right; not judged 0. NO pitch changes; right -> wrong 0, right -> gone 0 on
  every kind. The three wrong ones (p3 Violin 109: Bb4 for his Bb5, and an extra Bb5; Violin 112: a tie not written) sit in
  bars the file marks red (not hidden); causes not traced. Blue marks 358 -> 337, 431 -> 423, 241 -> 241, Brahms 284 -> 262.
  Whole-movement dry run on last night's files: Litolff 58 filled-key notes, 48 turn black; Brahms 67, 65.
- THE SCORER (Job B, `bar_truth.py`): a blue "clef" or "key" word is a guess flag, not a mark -- no longer counted right, wrong
  or extra; counted as "guess flags: N". Before: 11 such rows on his pages (p2 3, p3 2, p7 2, p9 1, Brahms p1 3) and round 1's
  two "extra clef" rows; after: 0; every other line of every page unchanged.
- TESTS: controls on real rows from full-size p7 (four of ten fail with the rule removed; the three scorer tests fail with the
  flag-word rule removed); round 1's clef controls pass in all four switch combinations; the whole fast tier ONCE, ON, on the
  pre-merge head: 14,597 passed / 0 failed (not re-run after the merge: the landing's run is the second). Check 244.
- NOT VERIFIED: LilyPond compiled; a line where the filled key is unchanged from the line before (the word is the only flag);
  Litolff pp 4, 10, 15 (dry run only); page-facts says a filled key is flagged "with its candidates" -- the word only is written.

## 2.631, round 5 (2026-12-23 night; a fresh Opus lane, 39 minutes; `origin/lane-2.631-r5` 0cd8eff21; nothing under `tools/` changed; the finder outside the pipeline, `l2631/r5/`; nine sheets `out/print/2631-r5/`; the lane's counts; the manager looked at the lost-heads sheet): THE GATE PASSES ON THE HEADS WE WRITE RIGHT -- Litolff 906 agree / 0 disagree / 303 cannot tell, Brahms 368 / 0 / 60. ON THE LOST HEADS IT IS NOT READY: of Litolff's 52 it speaks on 25 -- 16 at his place, 8 at OURS, 1 elsewhere -- and is silent on 27; Brahms 3: 1 at his place, 2 silent
- CAUSE (the lane's): most of round 4's seven disagreements were not misreadings of the page -- three were the COMPARISON (his
  pitch scored under our clef, Bassoon 281; our file's two pitches of a second put on the wrong heads, Flute 230, 250), one a
  one-row sliver in front of the staff line counted as a line (Flute 221), and the rest "through or touching" measured as a
  distance in spaces instead of read from the line's own stubs. PROCESS LESSON (the lane's): check the scorer before tuning the
  reader; and agreeing on heads we already write right does not carry over to the lost ones.
- CONTROL: round 4 reproduces exactly (762 / 7 / 444, 350 / 1 / 77) with `R4_OWNINK=0` (round 4 ran that way though its
  committed code defaults to 1).
- THE GATE STEP BY STEP (the Flute 168-169 rows, truth open, left out): his place under his page's clef 763 / 6 / 440 and 350 /
  1 / 77; a second's two heads paired by the side of the stem 765 / 4 / 440 and 349 / 2 / 77; THROUGH OR TOUCHING READ FROM THE
  STUBS 874 / 2 / 333 and 369 / 0 / 59; lines counted from the staff's own outer line 875 / 1 / 333; the ink's kind must match
  the record's 874 / 0 / 335; a line looked for at the head's end every time 906 / 0 / 303 and 368 / 0 / 60.
- THE RULES (OURS): THROUGH OR TOUCHING -- a ledger line through a head shows its stubs level with the head's widest row; a
  line the head only touches shows them level with its top or bottom; never decided where the stubs are hidden or stand near the
  boundary. The full-space / half-space distance only confirms (107 Litolff heads: the two agree 75, disagree 10 -> cannot tell;
  stubs alone right 87, wrong 13). BLACK OR HOLLOW FROM THE INK -- a hollow head has paper enclosed inside it, the head's ink
  (or its stem) straight to the left, right, above and below; never white outside the head's own core; where ink and record
  disagree, cannot tell. Kind table (record -> ink): Litolff black 887 black / 2 cannot / 1 no core; Litolff hollow 309 hollow /
  8 black (Flutes 56, Violin 95, Violin 243, Bassoon 278-279: solid in the binarised ink, not looked at in grey) / 2 no core;
  Brahms 421 and 7 all agree.
- LEFT OFF: the touching-thirds stack rule (page-facts section 3) gains 34 | 15 but makes one wrong (Flute 110 Bb5), because
  round 4's rule that grows a head's tip by up to half a head swallowed the ledger line it touches. That tip rule has no
  boundary shown and should go.
- CANNOT TELL (Litolff | Brahms): the next oval neither near nor clear 83 | 23 (needs the thirds rule); another head between
  ours and the staff 48 | 24 (the upper note of a chord: needs the count carried on from the lower note's own place); hollow,
  hole and stubs disagree 36 | 1; two readings disagree 30 | 3; a line unsure or hidden at the head 53 | 6; head meets no line
  21 | 1; a lump between whole heads 19 | 2; ink kind against record 7 | 0.
- THE LOST HEADS (a RESULT: disagree is 0): at OURS -- p1 Oboes 32 G5 (two heads), Flutes 18, Clarinets 18, Violin I 43, p3
  Bassoon 89, p7 Viola 231, p8 Oboe 249; elsewhere p3 Oboe 102. THE MANAGER'S LOOK at the sheet (binarised tight tiles, NOT fit
  for a verdict): Oboes 32 stand right against the staff's top line with no ledger line (the staff-edge rule); Oboe 249 is the
  upper head of a touching third whose lower head sits on the top line (the thirds rule left off); Viola 231 could not be told
  from the tile. Round 6 looks at each in grey with the whole staff.
- NOVELLO pp 4-5 (the lane's look, no truth): 68 heads -- at our written place 53, differs 3 (the finder looks right on all
  three: our file one place high), silent 12.
- NUMBERS STILL DECIDING: from the page's own ink (the core's wearing size, head heights and widths, half a line's thickness
  around the stub boundary); CUTS with both sides shown: the stub boundary at a quarter and three quarters of the core height
  (his "through" heads 0.31-0.67; "touching" 0.17 or less black, 0.35 or less hollow, or 0.82 and over); enclosed paper (black
  under 1 line-thickness squared, hollow from 2). STILL USED WITHOUT A FRESH BOUNDARY: the next-oval gaps (0.40 / 1.00), step
  A's cuts, the half-head tip growth.
- NOT VERIFIED: the Novello reading; the kind disagreements in grey; the lost-heads sheet beyond the manager's look.

## Uncovered losses, counted by cause (2026-12-23 night; Sean: "Land the land and count the loss", DECISIONS 2026-12-23; the manager's list -- each row is a wrong reading written THE SAME with the lane's switch off and on, that lost its red bar when the lane made the bar add up; for the recount, ROADMAP 2.601)
- full-size p5 Flute bar 167, beat 1.5: C6 written for his D6, plain (uncovered by 2.627). FIRST CAUSE: a far head read one
  place off beyond the staff (the ground of the finder, 2.631; one of Litolff's 47 "one place off").
- Brahms p1 Clarinet bar 10: a slur G4 -> bar 11 Bb4 where he has none, plain (uncovered by 2.633), and the upper player's
  Bb4 tie into bar 11 not written. FIRST CAUSE: the page pass abstained on the curve's left end
  (`continues_in_another_curve`) and the 2.223 box-curve binder bound it to the wrong note (Probe BY: one of 13 wrong among 59
  arcs written after an abstain; ten of the 13 already hidden on main).
- full-size p9 Horns bar 293 / Oboe 293 (2.625, landed earlier tonight): ties written wrong inside bars still marked -- NOT
  hidden; listed here only because the same thing will happen when those bars come right.
- full-size p3 Violin bars 109 and 112 (2.628 round 2): a Bb an octave low, an extra Bb5, a tie not written -- blue lifted,
  the bars still marked; causes not traced.

## 2.632 -- the replay tool for a first-stage change (2026-12-23, 15:30-21:40; Opus lane; `origin/lane-2.632` d3a6679fb, 58 commits behind main; STAGED GATHER tooling only: `tools/omr/staged/claim_order_replay.py`, two test files, a paragraph in `docs/running.md`; the manager read the lane's `chain.out`): BUILT AND PROVEN BY IDENTITY -- replaying both publishers' saved page reads on unchanged code gives back EVERY ROW of the record and a BYTE-IDENTICAL MusicXML; a page takes 1 to 5.5 minutes instead of a 5 to 30 minute fresh read. TO LAND (a tool; no switch, no default)
- CAUSE (the lane's): a first-stage change could only be proven by a fresh page read because nothing could rebuild what the
  reading held in memory when the page-wide pass started. The slash lane's hand replay rebuilt the boxes from their saved rows
  but dropped one in-memory mark ("this tall box was read for its heads"), so two tall boxes merged into a neighbour (630
  heads, not 632) and 9 rows drifted. PROCESS LESSON: a replay is proven by giving the saved record back exactly, row for row
  -- never by agreeing with itself; every input it rebuilds is re-filed and compared with the record, and every in-memory fact
  that lives in a row's detail is restored.
- WHAT IT DOES (`python3 -m tools.omr.staged.claim_order_replay --record X --from STEP --out Y [--page N] [--changed-switch
  OMR_X] [--force]`; `--list-steps`): rebuilds each page's inputs by the gather's own calls in the gather's order (checked
  against the gather's source; refuses if a reader is added after the pass); restores the boxes with every fact kept in memory;
  re-runs the pass through the gather's own driver and the two readers after it -- steps before `--from` must give back their
  saved rows, steps from it on are filed afresh; NEVER re-runs the OCR and roster steps (their saved rows are filed again);
  stamps `provenance.replay` `proof: true / false`.
- THE IDENTITY CONTROL (every row in filing order, ids and every field; only wall-clock and memory keys set aside): full-size
  Litolff pp 0, 2, 5, 9 -- 154,782 rows, 0 differ, MusicXML byte-identical, from the first step, from the tremolo step and from
  the clef step; Brahms pp 0, 1, 4 -- 175,671 rows, 0 differ, byte-identical, the same three starts.
- SHOWN FAILING: an undeclared `OMR_PAGE_TREMOLO=0` is refused; declared, the 11 slashes of Litolff p2 go and 230 beam rows + 4
  head claims change; `OMR_KEY_PER_SYSTEM` declared is refused (code before every replayable step reads it); the hand replay's
  omission planted on Litolff p5 gives 630 heads and 8 of the slash lane's 9 drifting rows (the ninth, a beam-ink census row,
  not reproduced or chased).
- TIMINGS (seconds a page, fresh read | replay): Litolff p0 291 | 71, p2 1,237 | 136, p5 1,649 | 260, p9 1,848 | 245; Brahms
  p0 881 | 105, p1 650 | 251, p4 864 | 323. Peak memory 9.6 GB. `--from` does not shorten it (the earlier steps re-run as the
  self-check).
- IT REFUSES: a dirty record; any `OMR_*` setting different from the record's other than those named; a named switch nothing
  spells, or that code before the step reads; a definition under `tools/omr` changed since the record's commit and reachable
  from code before the step (worked out from the source each run); a rebuilt input that does not match the record; a step that
  reaches an outside process. `--force` goes on and stamps `proof: false`.
- NOT COVERED: readers BEFORE the pass (the detector, rescues, far heads -- most of a page's time; a fresh read still); a
  change to the boxes; cross-page readers (kept, not re-run). NOT VERIFIED: the slow identity test run under pytest itself; a
  real code change (only switches were planted); a record from another commit.
- TESTS: 22 unit tests, each control planted to fail; the whole fast tier once: 14,591 passed / 0 failed; check 244.
- WHAT IT CHANGES FOR A LANE (manager): a GATHER lane whose change sits at or after the page-wide pass proves itself with a
  replay of the saved records (minutes, 10 GB) and a fresh read only for what the replay refuses.

## 2.631, round 6 (2026-12-23 night; a fresh Opus lane, 37 minutes; `origin/lane-2.631-r6` 256147776; nothing under `tools/` changed; the finder outside the pipeline, `l2631/r6/`; sheets `out/print/2631-r6/`; the lane's counts; the manager looked at the sheet of the nine and read his truth for those bars): THE PROOF OF REACH IS WRITTEN -- on the right far heads Litolff 965 agree / 0 disagree / 244 cannot tell, Brahms 394 / 0 / 34; on Litolff's 52 LOST far heads the finder reads 21 at his place, 7 at ours, 1 elsewhere, silent 23 (Brahms 3: 1 at his place, 2 silent). ON THE 7 "AT OURS" THE PRINT SEEMS TO SIDE WITH THE FINDER: two are the comparison, the rest are questions about his truth
- CAUSE (the lane's): looked at on the page image with the whole staff, in none of round 5's nine was the finder misreading the
  print into a wrong pitch -- two were the COMPARISON (our file lost an eighth rest or a head, so the bar's notes are shifted
  one eighth and the boxed head was paired with his previous note: p1 Flutes 18, p1 Violin I 43); one a box drawn over two
  heads (p3 Oboe 102: the finder's two heads are his F5+A5; WHICH head the box means is still a box answer); one a real gap
  (p7 Viola 231: Litolff's ledger lines stop at the stem, so a line through the head shows its end on one side only); the
  others places where the print seems to differ from his bars. PROCESS LESSON (the lane's): round 5, and the manager, judged
  these from binarised tight tiles and read them as finder faults -- a lost head is a reader fault only after the page image,
  whole staff, has been read against both his truth and our pairing.
- CONTROL: round 5 reproduces exactly (906 / 0 / 303, 368 / 0 / 60; lost 16 / 8 / 1 / 27 and 1 / 0 / 0 / 2).
- THE STEPS (Litolff | Brahms; lost Litolff his / ours / elsewhere / silent): a ledger end seen on one side only with the stem
  at the other edge counts as a line, hollow heads only (the same for black heads cost 8 right Brahms heads; "a line through
  beats a line at the edge" broke Brahms Horn 78 and goes against his 2026-10-06 ruling): 903 / 0 / 306 | 368 / 0 / 60, lost
  16 / 7 / 1 / 28. The half-head tip growth REMOVED and the thirds rule ON, with one counting rule added (a gap filled only by
  a ledger line running between two heads is not the heads touching: p2 Bassoons 79, a fourth): 932 / 0 / 277 | 383 / 0 / 45,
  lost 17 / 7 / 1 / 27. The count carried up the stem from the lower head's own place (never past a head two heads tall or
  nearer than a fourth): 959 / 0 / 250 | 394 / 0 / 34, lost 18 / 7 / 1 / 26. A line through the OUTERMOST head on its stem is
  that head's own (never where a head stands further out: Horn 78): 965 / 0 / 244 | 394 / 0 / 34, lost 21 / 7 / 1 / 23.
- THE 23 STILL SILENT: another head between 6 (thirds whose lower head cannot be placed, an octave with the lower note in the
  staff, a fourth, a merged fourth, an "f" beside the head); a worn ring cut by its line 5 (hole and line-ends disagree; no
  counting rule found); the box sits on an in-staff head 3 (Violin 109 twice a pairing matter); ones and twos (a second, Flute
  250; Trumpets 44 black in the print, hollow in the record).
- PROOF OF REACH (CLAUDE.md section 6): (1) THE INK SITUATION -- a far head, placed by its ledger lines: lost Litolff 52,
  Brahms 3; right 1,209 and 428 (the truth-open Flute 168-169 rows kept out). (2) THE RULE (OURS, six sentences): count the
  heads on the stem from their solid ink, never from their height; a line whose ends stand level with a head's middle runs
  through it and the head is on that line (one side is enough where the stem hides the other; never where both ends are
  hidden); two heads touching each other are a third apart (never through a line's ink between them); a chord's upper head is
  counted on from the lower head's own place (never past a head that cannot be read); a line through the outermost head is that
  head's own (never with a head further out); black or hollow is read from paper enclosed in the head (never where ink and
  record disagree). (3) THE DRY RUN on every far head of those pages: reads 21 + 1 lost heads at his place, 7 at ours, 1
  elsewhere, silent 23 + 2; right heads changed 0; invented 0 (it reads only where a box exists).
- INK OR BOX: count, rows, lines, through or touching, kind -- ink. STILL BOX: the columns to look in, and WHICH HEAD OF A STACK
  THE BOX MEANS (the cost shows in Oboe 102). WHAT GATHER DOES NOT FILE TODAY: the page's head size per kind, the stroke map
  (thin against thick), the staff's lines measured at the head's x, each box's solid core, the stem columns.
- NOVELLO pp 4-5 (look only): 51 at our written place, 3 differ (the print shows the head against the line the finder names;
  our file one place high), 14 silent.
- NUMBERS: sizes from the page's own ink; cuts with both sides shown (the ledger-end boundary at a quarter and three quarters
  of the head; enclosed paper for the kind; step A's lump cut, not refreshed). DROPPED: the next-oval gaps, the half-head tip
  growth. STILL USED WITH NO BOUNDARY SHOWN, all of which only SILENCE: 1.25 spaces for a head against the staff, 0.55 / 0.70
  end-line distance, 1.5 heads for "one head between", 0.3 of a head for "head ink further out", two line thicknesses for thin.
- HIS TRUTH, read by the manager for the questioned bars (`imslp984073`, carried to the full size): Oboes 32 `r/8 G5/8*3` (his
  words were about the p and the two voices, not the pitch) -- the print's top line seems to run through the three heads;
  Bassoon 89 `Cb3+D4/2`, bar 90 `Cn3~+Dn4/2` (he noted the naturals; only the lower note was asked on 12-18) -- a ledger line
  seems to cut the upper head; Oboe 249 `F5+Ab5/2` (his words: "missing a fermata") -- the top line seems to run between the
  two heads; Flute 168-169 (round 4). ONE SHEET TO SEAN, `out/print/questions-1223/print_differs_from_answers.png` (page image,
  clef and key beside each bar). NOT ASKED: Clarinets 18 -- his own words there ("the first two notes that you filled in are a
  third too high") settled it on 12-13; the lane's reading of the "second chord" is to be checked as a pairing matter (the
  lost rest shifts the bar by an eighth, as in Flutes 18).
- OPEN BEFORE A BUILD (manager): where the finder is SILENT on a far head, today's box-centre reading would stand beside it --
  an old reader beside the new one (his 2026-11-13 ruling); what a silent far head is written as is his call.

## Sean's answers on the print-against-truth sheet (2026-12-23, 22:45; DECISIONS the same day): ALL FOUR PLACES ARE AS THE PRINT AND THE FINDER HAVE THEM -- THEY ARE NOT LOSSES, THE TRUTH FILE WAS
- His words: "Oboes bar 32 F bassoon bar 89 C oboe 249 G flute 168 is a box around 2 notes A Nat and Eb." Against the truth file:
  p1 Oboes 32 `G5/8*3` -> F5; p3 Bassoon 89 upper `D4` -> C (the finder: Cb4); p8 Oboe 249 `F5+Ab5` -> G on top (the finder: Eb5 +
  G5; the lower note not in his words); p5 Flute 168-169 `An5+C6+Eb6` -> two heads, A natural and E flat (round 4's finding).
- WHAT IT CHANGES IN 2.631 ROUND 6: of the 7 lost far heads the finder read "at ours", 4 rows (Oboes 32 twice, Bassoon 89, Oboe
  249) are RIGHT in our file today and wrong in the truth; with Flutes 18 and Violin I 43 (the comparison) that leaves ONE not
  settled, Clarinets 18 (one strip sent to him). Litolff's lost far heads are 52 - 4 = 48 at most until the truth is regenerated
  and the page re-scored; the Flute 168-169 rows held out of the gate come back as right.
- CAUSE AND PROCESS LESSON (ours): the truth file's pitch in these bars is the reading his sheet was pre-filled with; his words
  there were about another mark. A loss counted against his bars is looked at on the page image, whole staff, before it is a
  loss. OWED: how many truth bars carry a pitch he never spoke to -- a count for the bar-truth session, not a lane.
- p7 Viola 231 (the manager's look at the page image): the lower head is cut by a ledger line below the alto staff -- D3, as his
  bar says; the finder's Eb3 is the finder's own gap (a ledger end seen on one side only), as round 6 said. Not asked.
- ADDED 23:10, Clarinets 18 (his words: "Clarinets 18 box is around an E"): the boxed head is E, as the finder reads it; the
  "his A3" was the comparison's pairing. So of round 6's seven "at ours": four the truth file, three the comparison (Flutes 18,
  Violin I 43, Clarinets 18), finder wrong on none. BY CAUSE: the three comparison rows are not far-head losses -- their bars
  lost a rest or a head earlier (their own first cause) and the scorer shifted the rest of the bar.

## The 23 lost far notes the finder is silent on, shown to Sean (2026-12-23, 23:30; four sheets `out/print/2631-silent-lost/`; DECISIONS the same day): PLAIN NOTES, THIS STAFF'S OWN -- THE CAUSE IS UPSTREAM, NOT IN THEIR INK
- His words: "All of those notes look very easy to read, and we are reading other notes around them that look very similar. I do
  not think that those notes are particularly far away from the staff and it doesn't seem like an issue of crowding." "None of
  them belong to a different staff".
- WHAT THE FINDER'S OWN SAVED ROWS SAY (the manager's read of `l2631/r6/sil.fs.E1.json`; not checked against the pipeline
  record): we WRITE every one of the 23, and 19 are ONE line-or-space off the recorded note (4 further). Eleven are a head in a
  chord of notes a third apart whose ink is one fused lump two heads tall (Flutes 45, 46, 50, 54; Flute 101, 229; Bassoon 209,
  298 twice; Viola 293, 295); the rest are single heads (Trumpets 44, 48, 288; Horn 169; Viola 168; Flute 111, 250; Bassoons
  79). NOT LOSSES AT ALL, or not of this cause: Oboes 32 (his answer tonight: F -- the middle one of the three), Bassoon 90
  (recorded D4 beside bar 89 which he corrected to C: likely the same carried-over pitch), Violin 109 twice (the pairing), and
  of the two Brahms rows one has its box on the 9 of a 9/8 time signature (Horn 8) and one is inside the staff (Clarinet 73).
- OWED (sent to round 7 as its first job): each of the remaining ones traced through the stages on the saved record beside a
  like-looking neighbour we read right -- which rule placed it (ledger-line count or box middle), what it counted, and where the
  two part ways; then grouped by that first cause. Until then no ink rule is built for them.

## 2.631, round 7 (2026-12-23, 22:55-23:25; a fresh Opus lane, 26 minutes; `origin/lane-2.631-r7` f88620c7e; nothing under `tools/`; `l2631/r7/` -- `pair7.py`, `sc7.py`, `own7.py`; the lane's counts, not checked by the manager): SEAN'S GUESS COUNTED -- NO SILENT HEAD IS THE OTHER STAFF'S. TWELVE OF THE "LOST FAR HEADS" WERE NEVER FAR-HEAD LOSSES; 41 | 1 ARE. NO NEW RULE SURVIVED: THE FINDER STAYS SILENT ON 247 | 34 RIGHT HEADS
- CAUSE AND LESSON (the lane's): the silent heads are silent for a reason inside their own staff -- what the one line at the
  head's own edge does to it (through or only touching), and chord-mates that hide lines. Twelve "lost" rows came from the
  comparison (paired by an onset our file had shifted) or from the truth file. FIX THE COMPARISON BEFORE COUNTING WHAT A READER LOST.
- CONTROL: round 6 reproduces row for row. THE COMPARISON REBUILT: his events paired with ours in the bar's print order (left to
  right by our boxes; where counts differ, only pairings every best alignment gives), heads on a stem paired from the staff
  outward, exact matches never undone, and an override table of his five answers of tonight with their quotes. New gate: Litolff
  969 agree / 0 disagree / 247 cannot tell, Brahms 394 / 0 / 34.
- LOST FAR HEADS BY FIRST CAUSE, Litolff 53 rows: 41 TRULY LOST BY THE FAR-HEAD READING (the finder: 22 at his place, 0 at ours,
  0 elsewhere, 19 silent); 5 the truth file (Oboes 32 three times, Bassoon 89, Oboe 249); 2 a rest or head lost earlier in the
  bar (Flutes 18, Violin I 43); 1 print against recorded bar (Clarinets 18); 1 a box over two heads (Oboe 102); 2 our octave
  Bb4 paired late (Violin 109 twice); 1 an extra event in our file (Flute 250). Brahms: 1 lost (Bassoon 62, read at his place),
  2 extra events in our file.
- HIS GUESS ("a good amount of those far notes that it can't tell might be notes in different staffs"), by ink (`own7.py`):
  whose ladder of ledger lines reaches the head -- own staff only | neighbour only | both | neither | no neighbour: Litolff
  silent-right 197 | 0 | 0 | 21 | 26, agreeing 851 | 0 | 1 | 51 | 66, silent-lost 11 | 0 | 1 | 6 | 2; Brahms silent-right 25 | 0
  | 0 | 0 | 9, agreeing 336 | 0 | 0 | 2 | 56. The neighbour's ink in the head's own columns: 30% of silent against 24% of agreeing
  (Brahms 40% | 28%); head past the middle of the gap 4% | 5%. "Ownership before placement" dry run: Litolff +2, Brahms breaks
  Horn 78 -- DROPPED. THE GUESS DOES NOT HOLD (he said the same of the 23 on the sheets: "None of them belong to a different staff").
- SILENT HEADS BY THE ONE REASON (right | lost; Litolff, Brahms): the line at the head's own edge read two ways, unsure or hidden
  84 | 5, 9 | 0; another head between the staff and ours 60 | 6, 20 | 0; a hollow head's ring and the line through it disagree
  45 | 5, 2 | 0; head count unsure 27 | 1, 2 | 0; the head meets no line 23 | 0, 1 | 0; ink kind against record or box on paper
  8 | 2, 0 | 0. LIKENESS: 152 | 10 (Brahms 12) are one thing -- what the line at the head's edge does to it.
- RULES TRIED AND DROPPED: "notes side by side at the same height in one bar stand on the same line" (1007 / 0 / 209, 399 / 0 /
  29 but two lost heads read at our wrong place, and its boundary overlaps: the same place differs by up to 0.47 of a head, a
  different one by as little as 0.00 -- a measurement in the sense of his "measurements don't work"); "count the ladder" (wrong on
  67 | 23 heads the finder already reads).
- THE NUMBERS: two line thicknesses for thin -- clean on both publishers; step A's lump cut -- both sides shown, cut at the
  extreme; end-line distance 0.55 / 0.70 -- the two sides overlap 0.52-0.65 (it only silences); 1.25 spaces, 1.5 heads, 0.3 of a
  head -- no clean boundary.
- STACK ORDER: of 128 Litolff stems with two or more heads the finder's order names the same head as our file on 118, a
  different one on 0, and on 10 our file wrote a different number of heads (Brahms 72, all the same).
- WHAT GATHER FILES TODAY: head size per kind, head ink and oval -- there; the staff's lines only per bar; ledger rungs from box
  plus ink; each box's solid core and the stack order -- nothing. NOT VERIFIED (the lane's): whose ink the neighbour ink is; the
  rung detector shown failing; Clarinets 18's lower note; a third publisher with truth.
- MANAGER, WITH SEAN'S WORDS ON THE SHEETS (the section above): the finder's ink rules have stopped gaining, and he reads the
  lost ones as plain notes like their neighbours. NEXT IS NOT ANOTHER INK RULE: the 41 are traced through the pipeline's own
  stages beside neighbours read right (round 8, read-only).

## 2.631, round 8 -- THE TRACE (2026-12-23, 23:25-23:50; a fresh Opus agent, read-only, 26 minutes; `origin/lane-2.631-r8` 89d5b3278; nothing under `tools/` or `data/`; the saved records re-adjudicated once on main; `l2631/r8/groups.json`; sheets `out/print/2631-r8/`; the agent's counts -- the manager looked at the group-A sheet: each lost note and its right twin are the same mark): THE LOST NOTES OFF THE STAFF ARE LOST UPSTREAM OF THE LEDGER READER -- ON 27 OF 41 THE PLACE IS A BOX ANSWER. THE LARGEST GROUP: THE BOX'S MIDDLE DECIDES WHETHER A NOTE'S LEDGER LINES ARE COUNTED AT ALL
- CAUSE (the agent's): for 11 of Litolff's 41 the place of the BOX'S MIDDLE decides whether the note counts as beyond the staff
  (GATHER `gather_far_head_ledger_positions`, gate `far_head_needs_ledger_read`). A note on the first ledger line whose box
  middle falls just short is treated as a note in the first space: nobody counts its ledger lines and it is written one place
  toward the staff. The reverse too: a note in the first space whose box middle reaches past is sent to the ledger reader, which
  finds no ledger, refuses, and the box's guess is written blue. PROCESS LESSON: seven rounds sharpened a ledger reader that
  never sees the heads the box shuts out. TRACE A LOST MARK'S ROUTE THROUGH THE SAVED RECORD BEFORE REFINING ITS READER. Sean,
  shown the 23: "All of those notes look very easy to read, and we are reading other notes around them that look very similar."
- NOT A LOSS: Litolff p3 Bassoon 90 (the print has a ledger line through the head: C4, as we write; recorded D4 carried from bar
  89). Questionable, kept: p1 Trumpets 44 (not settled on the page image), p1 Violin I 43, p5 Flute 168's A5 row. 41 Litolff + 1
  Brahms (Bassoon 62) traced.
- THE GROUPS, by the first place a lost head and its right twin part ways (lost | right heads down the very same route,
  Litolff; Brahms; what the finder reads for the lost ones):
  A1 the box puts a note that is on ledger 1 in the first space; no ledger count is ever asked (GATHER gate, then
     `restate_pitch`): 7 | 346; 0 | 133; finder 4 at his place, 3 silent. All seven below the staff; box middles 9.02-9.42
     against the right twins' 9.67-10.56; of all Litolff heads truly on ledger 1 that take this route, 7 of 10 are written
     wrong; six written PLAIN.
  A2 the box puts a note in the first space on ledger 1; the count refuses; box written blue: 4 | 3; finder all 4 at his place.
  B  the count refuses for another reason; box middle written blue (`adjudicate_notehead_position` -> `restate_pitch`
     fallback): 9 | 13; 0 | 2; finder 4 at his place, 5 silent. Six of nine in chords stacked in thirds.
  C  a "line" found inside the head is taken as its own, and the real ledger at the head's edge is counted as one in between
     -- always one place too far out (`find_note_line_on_ink`, `ledger_grid.py`): 7 | 78; 0 | 11; finder 6 at his place. ONE
     FACT SEPARATES: the last ledger counted "in between" touches the head's edge on 6 of 7 lost and 1 of 76 right (0 Brahms).
  D  counted from the box because the head's ink was not one head (`derive_note_first_step`, box path): 7 | 146; 1 | 58; wrong
     about 9% of the time against about 2% when the ink is read.
  E  counted on the head's ink at its edge, and wrong (the ink path): 7 | 628; five of seven are chord heads. D and E are
     leftovers, mostly stacked heads where it is unclear which line is whose.
- INK OR BOX FOR THE PLACE: A1, A2, B, D -- BOX (27 of 41); C, E -- ink, the wrong line chosen.
- IS THE DECIDING FACT ON THE RECORD WHERE THE DECISION IS MADE: A -- no (ledger rows are filed only for heads the box already
  puts beyond the first space; the line would have to be read); B -- no; C -- yes (the edge ledger and the head's ink outline are
  both on the rows the decision reads); D -- the "not one head" fact is there (`head_ink`), the box reading stands anyway; E -- no.
- WHAT OWNS THE VALUE AND WHAT WAS TRIED: page-facts section 3 (a far head is placed by its ledger lines only), ROADMAP 2.56
  (commit 6b76e6ad). A: page-facts "a head touching the outer line with no ledger is an on-staff note", applied through the box
  middle; 2.312 and 2.255 work inside the reader, AFTER this gate. B: 2.248 r3 made these blue. C: Sean's 2026-10-06 rule ("a
  visible ledger at the head's staff-side edge beats a rung hidden inside the head") is built as `edge_vs_through_evidence`,
  measured in fixed bands on the BOX, and did not fire on these seven. D: the chord-blob split (bcd0ca800). E: 2.631 rounds 3-7.
- NOT VERIFIED (the agent's): no crop read for each of C, D, E; Trumpets 44's print; why the box middle sits low on the A1
  heads; how often A happens on a third publisher.
- MANAGER: A and C together are 18 of 41 with one likeness -- the note's own ink is not asked (A: whether it has a ledger line
  at all; C: which line is the head's own), against his 2026-12-16 rule that boxes identify and the read comes from the ink. The
  finder (outside the pipeline) already reads 14 of those 18 at his place. Proposed to Sean as one lane; B, D, E stay on the
  ledger.

## 2.630, round 1 (2026-12-23, 22:15-23:50; Sonnet lane; `origin/lane-2.630` ab0b761f0; switch `OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN`, an allow-list, OFF; STAGED EXPORT `_mark_kept_onsets`; the lane's counts; the manager checked the branch (6 files), unset = main byte for byte on all four records, and scored the nine compare files: no mark moves between right, wrong and not written): CLEAN -- 19 NOTES BEFORE A HOLE TURN FROM BLUE TO PLAIN, 16 CHECKED RIGHT, 0 WRONG, 3 NOT JUDGED; LANDING DISPATCHED
- CAUSE (the lane's): a bar with a hole makes every note read before it a "kept" note, written blue only because "its beat rests
  on nothing having been missed before it"; where other instruments' plainly read notes stand on that beat the reason is
  answered. PROCESS LESSON (the lane's): it first placed each head by its box, then moved to the head's own ink (`Q.HEAD_INK`,
  the trimmed oval) -- the file came out identical on these records, so the box hid no error here, but the value is now ink.
- THE RULE AS BUILT: a note before the hole, with no doubt of its own, turns plain when at least one other staff has a plainly
  read head on the same beat in a bar that adds up, standing in its column, and no plain head of ANOTHER beat stands in its
  column; a witness is never itself a guess and every earlier event in the witness's voice is plain. NEVER a note after the hole,
  a rest, a note with its own doubt; the bar stays red. "The same column": within half the system's median head width -- the
  boundary shown both ways: right notes sit 0 to 0.16 head widths from a same-beat head, wrong ones 0.71 or more; a sweep from
  0.1 to 1.0 gave 0 wrong. INK OR BOX: where each head stands -- ink; the beat -- our file's own onset.
- DRY RUN ON THE REAL PATH (his nine pages; the study's 53 | 2 were not reproduced): blue kept notes before a hole with no other
  doubt 23 (Brahms 17, Litolff 6); the rule turns 19 plain -- 16 right, 0 wrong, 3 not judged (Litolff page 0, no truth); it
  refuses the 3 Litolff notes whose column names another beat and 2 Brahms ones: ALL FIVE of his judged-wrong ones stay blue.
  Rests before the hole 6 (none judged right; left blue, his word was "notes"); 42 notes after a hole stay blue.
- THE PROOF: unset byte-identical to main (MusicXML and report) on f013, f0259, f078, br014; ON changes only the guess mark and
  colour of the turned notes; blue marks 334 -> 333, 413 -> 411, 241 -> 240, Brahms 262 -> 247; Brahms p1 11 and p4 4 turned, all
  right; Litolff p5 one, right. Controls from seven real bars, each guard shown failing (28 tests); the whole fast tier ONCE, ON:
  14,691 passed / 0 failed. Check 244.
- TO THE LEDGER: the LilyPond writer still marks every kept note blue (its call of `_mark_kept_onsets` lacks the column facts) --
  the two written files disagree on these 19, on the careful side; ON, the column pass copies the parts once (7-15 s a record
  here; a whole movement's memory not measured). NOT VERIFIED: whole-movement reach; the symbol set with the switch unset.

## 2.634, round 1 (2026-12-23 22:10 - 12-24 00:50; Opus lane; `origin/lane-2.634` cb17fdad0; switch `OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK`, an allow-list, OFF; STAGED ADJUDICATE, helpers beside `rhythm.adjudicate_duration`; the lane's counts; the manager checked the branch (8 files), unset = main byte for byte on all five records, and scored the nine compare files -- the moves below are the scorer's): READY -- A BEAMED NOTE READ AS A HALF BECAUSE ITS HEAD LOOKED HOLLOW IS AN EIGHTH AGAIN; TWO WRONG-WAY ROWS, BOTH OLDER READINGS UNCOVERED; LANDING DISPATCHED
- CAUSE (the lane's): a clean beamed eighth was written a half when its head looked hollow (a worn black head, or a black head
  boxed as a half): the fill is read first, rule 2.43 then zeroes the beam count of any hollow head, the stem becomes a half
  and `share_stem_value` copies that to its stem-mates. His 2.43 convention ("open noteheads are never beamed except tremolo")
  was only ever applied one way -- hollow, so no beams -- never "beamed, so black". PROCESS LESSON (the lane's): WHEN A
  CONVENTION IS ADOPTED, WRITE DOWN BOTH DIRECTIONS AND GIVE EACH ONE AN OWNER.
- THE RULE AS BUILT: a note whose stem carries a beam is black, provided the beam also reaches another stem whose head is black
  by its own ink. NEVER when a tremolo stroke crosses the note's own stem; NEVER when every head on the beam reads hollow (a
  two-note tremolo); NEVER on a beam count alone -- the beam's ink must meet this stem. Joining by ink only. Written READ
  (plain); the old fill reading is kept in the detail with its margin.
- WHAT MOVED (full-size Litolff, his pages; ON against unset): p3 Violin 95 -- lengths 2 wrong -> right and 2 not written ->
  right, 1 pitch not written -> right, 2 extras gone, staccatos 2 wrong -> right and 2 not written -> right; p7 Violin 243 --
  length 1 + 1, pitch 1, extra 1; p8 Bassoon 248 -- lengths 2 + 4, pitches 4, extras 4 gone; p9 Bassoon 278 -- lengths 3 + 4,
  pitches 4, extras 5 gone. pp 1, 2, 5 and Brahms pp 1, 4 and the tremolo page (pdf 49): nothing. Red bars 22 -> 21, 22 -> 20,
  15 -> 12. 19 heads turned: 3 plain, 6 blue (the export's onset guess in bars still short from an older lost head), 10 twin
  boxes not written in either arm. Real halves Bassoon 102 and Clarinet 149 stay halves (no beam ink meets their stems; the
  beam count alone would have turned both).
- UNCOVERED, both traced by the lane as the same glyph and pitch in both arms, only the beat moves; counted here by their own
  causes, not held (general criteria as amended 12-23): p9 Bassoon 278, an extra Ab4 (checked right -> wrong) -- the stem's heads
  are exported in two voices and `share_stem_value` keeps one a quarter; p3 Violin 95, Ab5 written blue where his Bb5 stands
  (not written -> wrong, blue) -- at GATHER an accidental claims the head's ink.
- THE TWO-NOTE TREMOLO CONTROL IS REAL: Brahms Symphony 1 finale, pdf page 49 of our own Breitkopf plate (found through the
  reference encoding); 237 heads looked at, none turned, 128 silent as "every head on the beam reads hollow"; one tremolo mate
  boxed black whose ink reads hollow stays silent. STILL OWED: a real hollow head with a counted beam on a slashed stem (none in
  the five records; the control pairs a real slash row with a real worn head).
- TESTS: 25 controls on real heads, each guard shown failing; symbol set 1,934 both arms; whole fast tier ONCE, ON: 14,714
  passed / 3 failed, all three the generated rule page not naming the new reason -- named, regenerated, those tests pass (the
  whole tier not repeated). Check 244.

## 2.635, the dry runs (2026-12-24 00:00-01:40; Opus lane; `origin/lane-2.635` 7c4fc35a5 -- the switch and part C's gated branch only, NOTHING TO LAND; scratch `l2635/`; the lane's counts; the manager looked at the two right heads part C moved on a wider cut of the page): PART A PASSES WITH THE FINDER'S READING (8 OF 11 AT HIS PLACE, 0 RIGHT MOVED, SILENT ON 3); PART C STOPS -- IT MOVES A RIGHT HEAD IT CANNOT TELL FROM ITS LOST ONES
- CAUSE (the lane's): the far-head reader never asks about a note whose box middle says "first space", and it trusts any mark it
  finds inside a head as the head's own line; Litolff's first-ledger stubs are tiny (median 0.16 of a space; 33 of 199 measure
  nothing past the head), so reading the head's own ink works only with a reader that stays silent where it cannot say. PROCESS
  LESSON (the lane's): asked to reuse the round-6 finder, it first tried two readers of its own; both moved right heads, the
  finder none. START FROM THE READER THAT HAS ALREADY SHOWN IT ABSTAINS.
- A, THE SITUATION BOTH WAYS (his place first space or ledger 1; box says first space or ledger 1): lost 11, all Litolff (7 on
  ledger 1 read as first space, 4 the reverse); right Litolff 345 first space + 260 ledger 1, Brahms 133 + 103. THE RULE (ours):
  where the finder's reading of the head's ink speaks, its answer stands; where it is silent, today's answer stands unchanged;
  never the box middle, never a ledger invented. DRY RUN (the saved round-6 rows cover every head; matched by page and box):
  READS 8 OF 11 AT HIS PLACE (Trumpet 278, Viola 228, Viola 231, Cello 249; Oboe 156, 289, 294, Trumpet 252); silent on 3 lost
  (Trumpets 44, Trumpet 288, Viola 293) and on 88 right Litolff + 6 right Brahms heads; CHANGES 0 RIGHT HEADS, INVENTS 0. One
  recorded pitch differs -- p8 Oboe 249, first space with no ledger = G5, his 12-23 correction: the finder is right, the recorded
  bar was not.
- A, TWO READERS THAT FAILED (kept as findings): (i) the pipeline's own far-head reader, asked about box-first-space heads,
  reads 6 of 8 but MOVES 20 RIGHT HEADS, every one by `ink:rung_through_the_middle` -- it finds a "line" inside heads that sit
  in the first space (Litolff Bassoons 24, Violin I 45, Violin 88, Oboe 110 twice, Horn 111, Violin I 54, Bassoon 159, Violin
  274, 276, Viola 290, 297, Oboe 248, Violin 252; Brahms Bassoon 10, 11, Violin 61, Clarinet 74, 75, Horn 78 -- Clarinet 74/75
  are fused chords whose stub is the chord mate's); (ii) the lane's own "a stub on both sides" test reads 4 of 8 and moves
  Brahms Horn 78. `ink:rung_through_the_middle` is the same fault as group C: to the ledger.
- C, THE RULE TRIED (ours): a ledger at the head's staff-side edge with no paper between it and the head's ink only touches
  the head, so the note is in the space beyond. DRY RUN (the pipeline's reader, switch off against on, his pages, both
  publishers): reads 3 of 7 lost at his place (Flute 213, Flute 219, Violin 157; Trumpets 18, Oboe 87, Bassoons 79, Flute 245
  unchanged); Brahms nothing moves (290 right, 6 lost); MOVES 2 Litolff heads labelled right: p1 Violin I 43 (-4 read -3) and
  p8 Flute 250 (-8 read -7). Both are rows round 7 named as comparison rows (an earlier lost head shifts the bar's pairing), so
  their "right" label is weak -- but looked at with the whole staff (manager), Violin I 43 has a ledger stub through its lower
  part and a second ledger beneath it, like its neighbour on ledger 2: the rule's -3 is WRONG there on the print. Flute 250 the
  manager reads as the lower head of a pair sitting on ledger 3 (the rule's -7), not settled. WHY THE RULE CANNOT SEPARATE THEM
  (the lane's): the head-ink trim takes off the fused ledger, so on Violin I 43, Flute 250 and the lost Flute 213 alike the line
  sits just past the trimmed ink; "through the bottom of the head" against "touching it" needs the UNTRIMMED outline -- the
  stub-against-rows reading of finder rounds 5-6. C GOES BACK TO THE LEDGER with that as its next question; its branch code is
  not to land.
- NOT VERIFIED: a third publisher; reach beyond his pages; nothing built or tested for A.
- MANAGER: A is built next in the same lane (a fresh agent, branch `lane-2.635-a` off main), as a port of the finder's reading
  for heads the box puts at the first space or ledger 1, today's answer kept on silence.

## 2.635 (A), built (2026-12-24 01:45-04:35; Opus lane; `origin/lane-2.635-a` ddfa3896f; switch `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK`, built OFF; scratch `l2635a/`; the lane's counts, the compare files scored again by the manager): A NOTE AT THE STAFF'S EDGE IS PLACED BY ITS OWN INK -- 13 PITCHES COME RIGHT ON HIS LITOLFF PAGES, 0 RIGHT MOVED, BRAHMS UNTOUCHED; READY TO LAND

- CAUSE: the reader decided "on the first ledger line" or "in the first space" from the middle of the note's box. On full-size
  Litolff the box sits about half a line-or-space off, so heads in the first space were written a line away (and four of them
  blue).
- PROCESS LESSON (the lane's): the saved Brahms record br014 was gathered before page sizes were filed, so the new reader was
  silent on all 381 Brahms heads. Before a saved record is a lane's proof, check that it holds every fact the rule reads. A
  fresh 3-page Brahms gather (37 min) gave the real Brahms arm.
- THE RULE (ours, on his rulings of 10-01, 10-28 and 12-16): a note at the staff's edge is on the first ledger line when a
  short line runs through its head and shows past it on either side; it is in the first space when no such line is there.
  NEVER placed from the middle of the box. NEVER a ledger line invented (a head touching the outer line with no ledger line is
  on the staff). Where the ink cannot say the reader is silent, today's answer stands exactly and the silence is counted.
  Every size is the page's own measured head and line size.
- INK OR BOX: which heads are asked is still chosen by the box (box place -2, -1, 9 or 10: the box identifies). The place on
  the staff was BOX (box centre) and is now INK (the short line through the head, at the head's own x against the local staff
  lines). Owner, value and kind untouched.
- WHERE IT LIVES: new `tools/omr/annotate/first_ledger_ink.py` (the 2.631 round-6 finder's reading, ported);
  `ledger_grid.first_ledger_or_first_space` beside `far_head_needs_ledger_read`; filed at GATHER inside
  `gather_far_head_ledger_positions` as `Q.OFF_STAFF_BY_OWN_INK`; taken first by `adjudicate_notehead_position`
  (reason `off_staff_by_the_notes_own_ink`), which falls through to today's code on silence.
- THE PORT AGAINST THE SAVED ROWS: 852 of 852 heads read as the finder's saved E1 rows.
- CONTROLS (21 tests on 8 real judged heads cut from the page, Litolff full size and Brahms), each guard removed and the
  tests seen failing: place taken from the box 2; silence turned into first space 2; silence turned into ledger 1 4 (incl.
  no ledger invented); the short-line minimum removed 10; every answer filed on the head 3; the switch a deny-list 4. One
  guard could not be made to fail (a silent fact speaking at ADJUDICATE: a silent fact is an abstention, never a row).
- UNSET = MAIN: the written file is byte-identical on f013, f0259, f078 and br014 (manager: `cmp`). The verdict hashes differ
  on br014 and f0259 without a fixed hash seed (one detail list changes order; identical with PYTHONHASHSEED=0, the lane's).
- WHAT MOVED, ON against unset (manager's scoring of `l2635a/proof/cmp/*.json`): right->wrong 0 on every page.
  Litolff full size: p1 pitch wrong->right 1 (Trumpets 44); p2 slur unwritten->right 1; p3 extra wrong->right 1 (Horn 90);
  p5 pitch 1 (Oboe 156, blue->plain); p7 pitch 2 (Viola 228, 231), extra 1 (Violin 218); p8 pitch 2 (Cello 249, Trumpet 252,
  both blue->plain), tie and slur now scored right 1 each (Trumpet 251); p9 pitch 3 (Trumpet 278, Oboe 289 blue->plain,
  Oboe 294), ties wrong->right 3 and unwritten->right 1. Written files: blue notes 281->279 (pp 0,2,5,9), 176->172
  (pp 0,7,8); red marks 164->153 (pp 0,2,5,9).
  Brahms pp 1 and 4 (fresh gather, both arms): nothing moved. One head changes place (Bassoon 62, C4 -> B flat 3, his page
  agrees) but it is the second head of a folded pair and the written note is the other head's in both arms.
- UNCOVERED (same in both arms, traced on the written files by the manager: no tie line changes at either note; to the loss
  ledger, not held): p7 Viola 231 D3 and p9 Oboe 294 G5 -- his page has a tie, neither arm writes one; the row could not be
  scored while the pitch was wrong. First cause not traced (the tie's binding). Brahms Bassoon 62: the folded pair keeps the
  wrong head's B double sharp in both arms.
- REACH on the records: Litolff 1,252 heads asked, 253 ledger 1, 362 first space, 637 silent, 17 pitches changed; Brahms
  (fresh) 381 asked, 139 / 169 / 73 silent, 1 changed. Page 0 of each Litolff record is 31 silent of 44.
- TESTS: the symbol set, ON and unset, 1,194 passed with the same 6 failing in both arms and on main (the
  NOTEHEAD_STAFF_POSITION_INK capture tests and measure_yes x2). Whole fast tier ON on the final head: 14,787 passed, 0
  failed. `staged.check` 244, as the base.
- NOT VERIFIED: a third publisher inside the pipeline; a whole movement; Brahms p0 and the other frozen-sample pages; the
  Litolff silences (3 lost heads the finder is silent on: Trumpets 44's partner, Trumpet 288, Viola 293 stay on the ledger);
  why the two uncovered ties lose their binding. No tiles: no question arose.
- MANAGER: clean under the general criteria and the uncovered ruling of 12-23. Sent to land.

## 2.626, round 2 (2026-12-24 05:10-08:35; Opus lane; `origin/lane-2.626-r2` ba8bdcf1c, round 1 merged; same switch `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING`, OFF; scratch `l2626r2/`; the lane's counts, the compare files scored again by the manager): ONE MORE NOTE BACK (VIOLIN 268), NO DYNAMIC RESPELLED, RIGHT -> WRONG 0; STILL HELD BY TWO HIDDEN ROWS -- CLARINET 296 WRITTEN A PLACE OFF AND PLAIN, BASSOON 94 PLAIN WITHOUT ITS TIE

- CAUSE (the lane's): the two heads round 1 could not reach were not lost to the letters' INK but to a RECTANGLE. p8 Violin
  268: an `ff` standing outside the staff files its whole box, the G5's oval lies 0.99 inside it, and the head is refused as
  the word's. p3 Trumpet 98 (found in the lane's own page read once Violin 268 was fixed): the `f`'s rectangle was the next
  thing to take a G3. p3 Viola 94 is NOT reached: its refusal is ADJUDICATE `ink_owner`'s dynamic-BOX claim, where the head's
  ring and the `f` are one piece of ink; the word claim has no say in it.
- PROCESS LESSON (the lane's): the dry run counted what the word claim's saved letter ink holds; the readers that refuse the
  heads ask the rectangle and the dynamic box. It measured the wrong reader, promised 2 heads and the page gave 1. A probe is
  run against the reader that actually refuses the mark, not the one the brief names.
- THE RULE (ours, on his 12-02 words): where a dynamic's letters run into a notehead, the head's own ring (closed round
  paper) or filled oval (as wide as this page's own heads) is the note's; the letters give that ink up and keep the rest.
  NEVER a letter's tail or hook (neither shape); never ink lying mostly beside the head's box (the p's bowl of his tile 10,
  "Not a note - dynamic p"); never a box holding the bulk of the letters' ink; no page head size filed = today.
- INK OR BOX: the head's own ink INK; its size from the page's own measured heads (`Q.PAGE_SIZE`); the box only says where to
  look. A head is held by the share of its ink that is the letters' ink, never by how much of it sits in a rectangle. The
  dynamic's spelling: unchanged on every page, both arms.
- BUILT, all behind the same switch: `word_ink.head_own_ink`, `word_ink.heads_given_back`; in `gather.gather_page_claims`
  `_file_sparing` (letters give back each head's own ink), `_a_head_keeps_its_ink` (a spelled dynamic outside the staff
  claims by ink only where a head inside its box keeps its own ink), `_file`, helpers `_page_head`, `_boxes_by_key`; and,
  OUTSIDE THE BRIEF'S FENCE, three lines in ADJUDICATE `ink_owner.ask`: a dynamic claim that measured this head by its
  letters' ink and found it not the letters' is never also asked of it by its rectangle (what fixed Trumpet 98). The manager
  read those three lines: gated by a detail GATHER files only with the switch on. No fixture test of its own yet.
- DRY RUN (every READ dynamic claim on his truth pages, both publishers): 24 heads given their ink back, each with its own
  ring or oval (hollow hole 0.09-0.18 of the page's head; black disc 0.55-0.61 of a space); 12 letter pieces boxed as heads
  all still refused (8 black on a stroke, disc 0.26-0.39; 4 hollow on a tail, hole 0). The body-share guard never fires on
  either publisher -- it has no real case behind it.
- WHAT MOVED, ON against unset (manager's scoring). Fresh gather of full-size pp 0, 3, 8, final code: p3 pitches
  unwritten -> right 2 (Bassoon 94 D4, Violin 94 B flat 4), values 2, tie unwritten -> right 1 (Violin 94, blue), tie
  unwritten -> wrong 1 (Bassoon 94, the note PLAIN: HIDDEN, a hold); p8 pitch and value unwritten -> right 1 each (Violin 268
  G5, plain). Forced replays of the old saved records (NOT proof: the code check refuses them): p5 pitch and value 1 each;
  p9 pitch 1, values 2, slur wrong -> right 1, pitch unwritten -> wrong 1 (Clarinet 296 A4 PLAIN, his G#4: a hold), tie
  unwritten -> wrong 1 (Bassoon 296, in a marked bar), and at Clarinet 296 an arc now drawn as seen where his page has no
  slur (to look at: likely the tie's own arc); pp 1, 2, 7 and Brahms p1 nothing; Brahms p4 value 1, pitch unwritten -> wrong
  1 (Clarinet 69 C6 blue, his C#6). Right -> wrong 0 on every page. The four wrong rows are round 1's four.
- THE TRACES (the lane's): Clarinet 296 -- EVALUATE `consequences.restate_pitch` reads only a DECIDED half-note place, so
  the along-the-stem reading (G4) is dropped and the box's place (A4) goes out plain. Likeness on his pages: 3 heads; the
  along-the-stem place right 3 of 3, the written place right 0 of 3, 2 of them plain. Bassoon 94 -- the arc binder (2.223)
  binds the tie to a twin box that is folded later and judges same-or-different place by box centres; the tie is read as a
  slur and dropped (the likeness of Horn 293, 2.625). Bassoon 296 -- the same binder: box centres against the ledger lines,
  arc left unread. Brahms Clarinet 69 -- the accidental reader: the sharp read as a natural, its owner abstained.
- CONTROLS: 10 tests on real crops (kept: Viola 94's ring, Violin 268's oval with the ff keeping both letters, a black head
  on an sf; refused: a black box on an ff stroke, a half box on an f tail, a sliver of one head boxed twice, the p's bowl;
  today: no page size, a non-head box, the switch off). Each guard removed in turn fails its own tests; the body-share guard
  fails only the test tying it to round 1's constant.
- UNSET = MAIN: a re-read of the fresh gather on main's tree (d426a8386) and on the lane's (unset) writes the same file byte
  for byte. REPLAY: with nothing changed the replay reproduced the fresh gather on both pages.
- TESTS: symbol set unset 1,045 passed; whole fast tier ON on ba8bdcf1c 14,821 passed, 0 failed.
- NOT VERIFIED: pp 5, 9, 1, 2, 7 and Brahms 1, 4 rest on forced replays; `ink_owner.ask` has no test of its own; no third
  publisher; Viola 94 not fixed.
- MANAGER: not clean. Two HIDDEN rows hold it, by the same bar that held 2.625 round 1 for Horn 293: Clarinet 296 (a wrong
  name written plain) and Bassoon 94 (a plain note without its tie). Round 3: those two connects, dry run first; Viola 94 in
  `ink_owner`; a test for the `ink_owner.ask` lines; real reads of pp 5, 9 and Brahms 1, 4 last. Bassoon 296 (marked bar)
  and Brahms Clarinet 69 (blue; the accidental reader) go to the loss ledger under their own causes.

## Probe BZ: the ties his page has and our file does not write, by first cause (2026-12-24 08:50-09:15; Opus, read-only; scratch `probe-BZ/` with `cls.json`, `own.json`, `runs.lit.json`, `runs.br.json`, `crops/`; the probe's counts -- by the scorer's rows, then the probe's rule for the first cause; nothing checked by the manager beyond which truth the scorer reads): NOT A LANE -- OF 129 ROWS 69 HANG ON A WRONG OR MISSING NOTE AND 23 ARE MADE BY OUR TEST FILES; 37 ARE TIE-READING LOSSES AND NO ONE CAUSE REACHES BOTH PUBLISHERS

- WHY IT WAS ASKED: four lanes in two days each left a tie unwritten on a right note (Horn 293, Bassoon 94, Viola 231, Oboe
  294), and the manager counted about 75 "tied on his page, not in ours" rows in the changed-rows list of today's compare
  files. That was a count by KIND of row.
- PROCESS LESSON (the probe's): counting the kind of row made ties look like the next lane. The scorer's own first-cause
  naming (`bar_truth.name_first_losses`) already puts most of them under notes; and proof files that hold pages which do not
  follow one another MAKE a lost tie at every page end.
- THE LEDGER, 129 rows (full-size Litolff pp 1, 2, 3, 5, 7, 8, 9: 106; Brahms pp 1, 4: 23), each under one first cause:
  - start note wrong (a NOTE loss): Litolff 37 (accidental only 15, a line or space off 11, a chord's note missing 9, missing
    alone 1, further off 1); Brahms 10 (wrong length 3, rest or value 3, missing 2, written as a rest 1, further off 1).
  - end note wrong (a NOTE loss): Litolff 21 (a line or space off 9, accidental 7, a chord's note missing 3, missing 1,
    further off 1); Brahms 0.
  - end note on another page -- a TEST-FILE EFFECT: Litolff 14 (p1 bar 48 x10, p3 bar 112 x4), Brahms 9. Every one is the
    last bar of a page whose next printed page is not in the record (f013 holds pp 0, 1, 3; br014 0, 1, 4); EXPORT's join
    across a break (`_edge_to_next_first_note`) refuses `partner_page_not_in_record` / `no_next_system`. No page-end tie is
    right anywhere in the sample. NOT VERIFIED that they join on consecutive pages (from the code only).
  - end note not in his truth: Litolff 1. Reverse (ours tied, his not): Litolff 2, Brahms 1.
  - TIE-READING, both notes written right: Litolff 33, Brahms 4 (6 of the 37 already drawn blue).
- THE 37, by what the page-wide binder (`adjudicate_page_arc_binding`) did. A LIKENESS: 33 of 37 stand on a tied TWO-NOTE
  CHORD on a wind or brass staff (Litolff 29 of 33).
  - A, both ends joined but "same line or space" not settled or answered "different": Litolff 18. Not settled 13 (the two
    ends' places conflict 6, between two places 3, a place not read 3, accidental unknown 1; 4 of the 13 drawn blue: Flutes
    45, 46, Bassoon 254, Viola 251); answered "different" and written as a slur 5 (Trumpets 297, 298, Timpani 251; Flute
    288 and Horn 89, the end joined to the chord's other note).
  - B, no arc traced on that note's heads (GATHER, `page_arcs.gather_page_arcs`): Litolff 8; six are the SECOND tie of a tied
    chord whose other tie was traced (Horn 101, 102 G3, Flute 94 Bb5, Flute 251 D6, Bassoon 251 D3, Horn 293 D5); Horns 62,
    Cello 94.
  - C, arc traced, one end not joined: Litolff 7 (Clarinet 158, Flute 294, 296, Oboe 293 F5, Oboe 294, Clarinet 94 Bb4,
    Viola 231; Oboe 294's lower tie runs along a staff line).
  - Brahms 4: Bassoon 14 E4 (across a system break), Bassoon 71 G4 (written as a slur), 2 already blue.
- PROOF OF REACH FOR GROUP A: NOT MET. (1) by the binder's own rule (both ends joined to heads the file writes at one pitch,
  answer not "same"): Litolff 293 right, 8 lost as unique pairs (Horns 101 and 103, Horns 53 and 54, Trumpets 297 and 298,
  Viola 251, Bassoon 254); Brahms 0 lost. (2) the rule (OURS, on his "same pitch is read from POSITION" 11-03 and "boxes
  only for identifying" 12-16): a tie joins two heads on the same line or space, each end's place read from that note's own
  ink, never one end from ink and the other from its box. (3) dry run: reads 8 (2 already blue), changes 0 right, INVENTS 1
  (Litolff p1, C6 to C6 inside one bar under an arc; his bar is not tied), 4 more not settled. X = 8 on one publisher, 0 on
  the other.
- INK OR BOX TODAY (`adjudicators/ownership.py`, about lines 3740-3900): which head an end joins -- the arc's own ink (but it
  can land on a twin box, or on a word's letters: Timpani 251's end landed in "ten."); each end's line or space -- from one
  of four sources (the box `_head_step`; the note's ink `_ink_end_step`; the ledger count; `_local_position` from the box);
  the deciding test in `_relation` -- the gap between the two BOX CENTRES. All 6 conflicts had equal ledger places and were
  refused because the box centres stood 0.48 to 0.89 of a space apart; the "between" cases mix one ink end with one box end
  (Horn 101: ink 6 against box 5). Trumpets 297, 298 followed the first guess of a blue head.
- TWIN BOXES do not separate lost from right (the probe's look, not a reader's rule): chord columns with more boxes than
  notes 140 ties right, 44 lost; one box per note 100 right, 16 lost.
- WHAT HANGS: group A fixed would remove 5 slurs written where he has ties and clear about 9 red bars (a look, not counted).
- THE TRUTH BEHIND THE LITOLFF ROWS is the carried truth (`fs2608/truth/imslp575951`, his pocket answers carried to the full
  size per DECISIONS 2026-12-20, not yet approved by him): his words name the tie in 7 of the 33 bars (Flutes 45, Horns
  101-103, Horns 62, Timpani 251-252); in 26 the file only carries it. Brahms 0 of 4.
- NOT VERIFIED: the Litolff binder trace is from the 12-22 results (30 of 33 outcomes match today's file); Brahms run counts
  roughly right; the 6 right ties in the situation not looked at; reverse rows not traced.
- ALREADY TRIED ON TIES: 2.271/2.595 (joining across a system break), 2.305 (one page-wide pass), 2.460 (equal places make
  one position), 2.474 (each note of a chord carries its own tie), 2.593 r14 (arc ends at the place read from the note's
  ink), 2.604, 2.608 (an open end read from the arc's own line), 2.621 (an unjoined arc drawn blue), 2.626 r2.
- MANAGER: no tie lane opens. TO THE LEDGER BY CAUSE: under ACCIDENTALS 22 ties hanging (15 + 7); under A NOTE A LINE OR
  SPACE OFF 20 (11 + 9); under A CHORD'S NOTE MISSING 12 (9 + 3); `_relation` judging same-or-different by box centres (8
  pairs, Litolff only, a box answer where the ink is read elsewhere); the second tie of a tied chord not traced (8); one end
  not joined (7). MEASURING: a tie at the last bar of a page whose next page is not in the record is "not judged", never
  lost -- 23 rows of every lane's compare are made by the test files (a scorer change, not built; ask before touching
  `bar_truth.py`, the truth session's file).

## The ledger recounted BY CAUSE on today's main, both publishers (2026-12-24 10:05-10:25; Opus, read-only, nineteen minutes; Sean: "What can we work on today?"; main 84faca515; the saved gathers RE-ADJUDICATED on main, not gathered -- Litolff full size pp 1, 2, 3, 5, 7, 8, 9 from `fs-title-1222/` (gathered 12-22), Brahms pp 1, 4 from `probe-AY/records/br014` (gathered 12-21, no page sizes); the sort into causes is the agent's `cause.py`, OURS; nothing looked at on the print; the manager read `table.txt` and `fs/summary.txt` against the report -- they agree; files `ledger-1224/` in the manager's scratchpad: `run.sh`, `arm.py`, `cause.py`, `cmp.txt`, `table.txt`, `causes.fs_bra.json`, `arms/*.on.*`)
- CAUSE of the biggest move (the agent's, not traced): a second's outside head written as the next note went 46 -> 3 on Litolff,
  plausibly 2.625. PROCESS LESSON, and a manager's error: the files the manager named as "today's main on his pages"
  (`l2635a/proof/*.on.*`, `l2635a/brfresh/`) were made on the 2.635-A lane tree ddfa3896f, which does not hold 2.634; one bar on
  p3 differs from main, and their mini-records were deleted so the ledger could not trace them. The agent re-adjudicated on main
  instead. THAT RE-RUNS ONLY THE STAGES AFTER THE PAGE IS FIRST READ: 2.623 (slash in order by ink) and 2.624 (clef by its
  shape) did not run, so the slash and clef rows below are STALE. A recount says, for each landed switch, whether its stage was
  re-run; a lane's ON arm is never called "main" unless its tree is main.
- TOTALS: Litolff 461 first losses + 227 hanging (rows sum 233, the same kind of mismatch as 12-23); hidden 218, blue 130, in
  red bars 113 (12-23: 520 + 320; 236 / 146 / 138). Brahms 191 + 76; hidden 86, blue 37, red 68 (12-23: 197 + 91; 91 / 36 / 70).
  The ledger agrees with the bar-truth scorer on every kind and page. Brahms control: the fresh gather on the lane tree scored
  without a record gives 196 + 60, hidden 86 -- Brahms' totals move by about 15 hanging rows with which gather is read.
- THE TABLE (first + hanging, Litolff | Brahms; hidden/blue/marked of the first losses; then 12-23 -> today, first + hanging):
  head placed a line or space or more off 53+33 | 5+17 (27/20/6 | 1/3/1; 102|22 -> 86|22); note length 27+36 | 9+24 (0/8/19 |
  0/0/9; 95|33 -> 63|33); tie not joined 61 | 18 (8/35/18 | 4/5/9; 60|12 -> 61|18); slur not joined or bound otherwise 46 | 26
  (16/25/5 | 9/10/7; 47|25 -> 46|26); head not written, other refusal or never boxed 20+31 | 4+9 (9/0/11 | 1/0/3; 48|13 ->
  51|13); head not written, its ink taken by another mark 16+31 | 3+13 (9/0/7 | 1/0/2; 55|34 -> 47|16); extra note 21+11 | 5+6
  (41|13 -> 32|11); rest lost or wrong 13+21 | 7+0 (44|9 -> 34|7); sign never read 18+17 | 4+1 (14/4/0 | 3/1/0; same); words
  23 | 16 (18 | 12 hidden; same); sign read as another sign 12+17 | 3+1 (same); staccato 15 | 15 (13 | 13 hidden; 30|21 ->
  15|15); dynamic written where none is printed 15 | 13 (same); slash 25 | 1 (NOT RE-RUN); accidental not carried through a tie
  7+17 | 0 (same); dynamic letters miscounted 17 | 5 (same); sf with the s not read 18 | 3 (same); sign bound to another note or
  left open 14+6 | 0 (same); dynamic not read 9 | 11 (same); hairpin 2 | 18 (same); whole-bar rest written at a later beat
  2+12 | 1+5 (34|6 -> 14|6); grace 4 | 6; extra rest 4 | 5; trill 5 | 4; accent 0 | 9; fermata 8 | 0; clef 4 | 0 (NOT RE-RUN);
  a second's outside head written as the next note 2+1 | 0 (46|0 -> 3|0).
- FAMILIES: accidentals (four causes) 108 | 9 = 117, still the largest and FLAT; dynamics (four causes) 59 | 32 = 91, hidden
  46 | 19, still the most hidden and FLAT. No lane has landed on either since 12-23.
- WHAT MOVED, with the landing that plausibly explains it (not traced): seconds 46 -> 3 (2.625); whole-bar rest at a later beat
  34 -> 14 and rests 44|9 -> 34|7 (2.627); staccato 30|21 -> 15|15 (2.629); note length on Litolff 95 -> 63, Brahms flat
  (2.634); head off 102 -> 86 (2.635 A); extra notes 41 -> 32 (2.625); ink taken 55|34 -> 47|16 (2.633 or the other Brahms
  gather -- not separable). GREW: ties on Brahms 12 -> 18 and 6 of Litolff's 7 new tie rows are ties at the end of a line read
  as a page -- the test file, as Probe BZ found; clef 2 -> 4 (two invented tenor clefs from the old gathers, p3 Cello 83 hidden,
  p9 Bassoon 274 in a red bar); grace 0 -> 4 (p8 Oboe 268, in the p7/p8 join).
- THE FIVE BIGGEST REMAINING, with what was tried: (1) HEAD A LINE OR SPACE OFF 86 | 22, hidden 27 | 1 -- on Litolff 35 of 53
  have the BOX itself one place off and the pitch taken from the box, 17 have the box at his height and the reading still one
  off; Brahms' 5 are two or more places off. Tried: 2.593 (landed), Probes AA, AC, AT, AM, AY r1-7 and 2.614 (landed), BM, 2.631
  r1-8, 2.635 A (landed), 2.635 C (stopped). (2) NOTE LENGTH 63 | 33, hidden 0 -- nearly all blue or in red bars; 6 on Litolff
  are one head's wrong value carried to its stem-mates. Tried: Probes AE, AP, AQ, BV r1-3, 2.634 (landed). (3) TIES 61 | 18,
  hidden 8 | 4 -- 15 | 8 are ties at a line's end (test files). Probe BZ closed it NOT A LANE this morning. (4) SLURS 46 | 26,
  hidden 16 | 9 -- 18 | 10 with no named ends in the saved record, 11 a curve read at the note and not bound. Tried: Probes X,
  AI, AJ, AK, BY, 2.594 (landed), 2.608, 2.620, 2.633 r2. (5) HEAD NOT WRITTEN, OTHER 51 | 13, hidden 9 | 1 -- 6 given to
  another staff, 4 | 2 never boxed. Tried: Probe B, Study Z, Probes AB, AW, BW. Close behind: ink taken by another mark 47 | 16
  (2.626 open on the head on a dynamic).
- NEW SINCE 12-23: Litolff 16 new first-loss rows, 75 gone; Brahms 6 new, 13 gone; 2 | 2 of the new are hidden. The new ones:
  Flute 167 (C6 for his D6, plain; the known uncovered row of 2.627); the two invented tenor clefs; line-end ties on page
  reads; p8 Oboe 268 graces and a slur in the join; p3 Violin 95 a head given to another staff; Brahms Clarinet 10's tie beside
  the wrong slur (the known 2.633 row).
- NOT VERIFIED: nothing on the print; the Litolff truth is the CARRIED truth, not approved by him, and does not yet hold his
  12-23 corrections from the print-against-truth sheet (those four places still count as losses here); pre-filled pitches in
  bars he spoke to about another mark; slash and clef rows; on Brahms the 2.635-A reader was silent (no page sizes in that
  record). OWED: a traceable read of today's main on his pages needs a fresh page read or the replay tool -- the full re-gather
  gives it.

## Probe CB: a sharp or natural read from its own ink alone, written blue (2026-12-24 10:40-10:50; Opus, read-only, eleven minutes; Sean: "Start the probes - we can add more when the count get back"; STAGED; the blue-guess study's suggestion 2; counts on `ledger-1224/arms/*.on.*` (main 84faca515, re-adjudicated saved gathers) scored by `bar_truth`, each sign's ink reading from the 12-22 records joined by glyph id; the probe looked at all 25 signs its rule would turn plain on the page; the manager looked at `probe-CB/novzoom.png` -- three of the five Novello "naturals" shown are rests under a beam, as the probe says; files `probe-CB/` in the manager's scratchpad: `signs.json`, `build.py`, `cat.py`, `yz.py`, `whole.py`, `nov.py`, `sheet_A*.png`, `sheet_B*.png`, `sheet_C0.png`, `sheet_N.png`, `novzoom.png`): NOT A LANE AS WORDED -- ON THE TWO TRUTH PUBLISHERS 25 OF 25 RIGHT, ON NOVELLO THE FUSED-INK "NATURAL" IS A SIXTEENTH REST INSIDE A BEAMED GROUP, 5 OF 5
- CAUSE (the probe's): GATHER reads a sign's kind from its strokes (`accidental_family.read_type`); EXPORT makes it blue through
  `export.one_ink_guess_of` -> `accidental_family.guess_of` -> `reads()`, reason `accidental_family`. Plain: the ink names a
  kind that agrees with a single detector label, or a natural at stagger margin 0.25 or more (2.263b; his 2026-11-04 "All 12
  are naturals"). Blue: the detector drew no box (`page_accidental_ink`, no label to agree with), the detector offered rival
  kinds, label and ink disagree, a key box, or the ink cannot tell. The fused-ink reader (`_cluster`) files its margin as
  `features.read_margin` and sets `margin` None: never plain by design. Kind from the strokes, owner from the head beside it --
  ink; only the seed is a box. PROCESS LESSON: "ink-only, N of N right" on two plates measures the ink reader against itself;
  the third publisher is where it broke.
- (1) BOTH WAYS, truth pages (right | wrong | not judged): no-box stroke-read sharps, blue: Litolff 5|0, Brahms 5|0. Fused-ink
  naturals, blue: 7|0, 7|0; fused sharps Litolff 1|0; fused flats 1|0, 2|1. Rival kinds, ink picks one, blue: sharps 3|0 and
  1|0|3, naturals Brahms 2|0|3. Ink says sharp, label natural or flat, blue: Litolff 1|2, Brahms 2|0. PLAIN: label agrees --
  sharps 56|1, 61|0; naturals 163|0, 54|0; rival-kind naturals plain by the 0.25 bar 63|2, 77|1. Ink cannot tell, blue:
  21|8|5, 14|1|5.
- (2) THE RULE, OURS: "a natural has two uprights, the left rising above and the right hanging below, joined by two slanted
  bars; a sharp has two level uprights crossed by two bars" (beside it: natural stagger 0.45 of a staff space or more, sharp
  0.2 or less). Never a sign the detector called something else; never a mark pressed against a barline, stem or rest.
  BOUNDARIES: sharp against natural -- Litolff's thin naturals at Bassoons 49 and 52 read as level-stemmed sharps; the label
  was right, the ink wrong, and with no box there is no label to catch it. Natural against a piece of another mark -- right on
  both truth plates (Cello 275, Violin 279, Contrabass 229, Cello 260), wrong on Novello. His words bear only partly: "All 12
  are naturals" set the bar for naturals, not sharps; "accidentals should go with notes..." is about owner, not kind. For a
  no-box sign the ink is the ONLY witness.
- (3) DRY RUN (every no-box sharp or natural turns plain): Litolff 13 signs, Brahms 12, all right, 0 wrong; 21 notes carrying
  them and 17 later notes in the bar turn plain, all right; 0 right changed. Four of the 25 sit in stacked columns before a
  chord (counted apart). Whole-movement reach, NOT JUDGED, 12-23 night files: about 39 Litolff and 117 Brahms notes (an
  estimate; fused signs cannot be told from "cannot tell" in the file).
- THIRD PUBLISHER (Novello, Dvorak 8; `probe-BI/nov.record.json`, 12-22 code, pp 4, 5, 8; sizes from its own ink): the rule
  would turn plain 2 sharps (both real, the probe's reading) and 5 fused "naturals" on p8 -- ALL FIVE ARE SIXTEENTH RESTS
  INSIDE A BEAMED GROUP (a slanted stroke with two hooks read as an offset natural, `read_margin` 0.16-0.60). Five wrong signs
  would be written plain. What today's file writes for those five could not be confirmed (the old Novello file has no glyph ids).
- VERDICT: NOT A LANE. Narrower and NOT YET: stroke-read sharps with no box are 10 of 10 right on the truth pages and 1 of 1 on
  Novello (about 15 Litolff and 71 Brahms notes in the movement), but Bassoons 49 and 52 show the reader turning a thin natural
  into a sharp and a no-box sign has no second witness; a witness from another source (the key: a sharp on a note the key
  flats) would have to be dry-run first.
- FOR THE LEDGER (third publisher, its own first cause): a rest under a beam read by the fused-ink accidental reader as a
  natural -- the reader never asks whether the ink is a rest. Hidden wrongs today outside this rule: Litolff Bassoon 84,
  Clarinet 221, Clarinet 155 (stacked columns, Probe BU's ground); Brahms Bassoon 12 (the queued question).
- NO QUESTION FOR SEAN arose. NOT VERIFIED: ink readings are from the 12-22/12-23 records, not re-adjudicated on main; the
  Litolff truth is the carried truth; the Novello right/wrong calls are the probe's own reading; the whole-movement split.

## Probe CA: a whole rest we found, written blue only because its bar holds other boxes (2026-12-24 10:25-10:55; Opus, read-only, twenty-eight minutes; Sean: "Start the probes - we can add more when the count get back"; STAGED EXPORT; the blue-guess study's suggestion 6; the saved gathers re-read on main 84faca515 with a hook that captured every other box in each found-rest bar and its fate -- the four written files byte-identical to `ledger-1224/arms/*.on.musicxml`; the probe looked at all 18 blue bars on the page; the manager looked at the Brahms sheet and one Litolff sheet (7 bars): each is a whole rest alone in its bar and every other box is a note of the staff above or below; files `probe-CA/` in the manager's scratchpad: `dry.py`, `out/*.on.found.json`, `crops_f013_blue.png`, `crops_f0259_blue.png`, `crops_br014_blue.png`, `crops_nov_blue.png`, `crops_nov_plain.png`): NOT YET -- 17 OF 18 WOULD TURN PLAIN, ALL RIGHT, 0 WRONG; IT WAITS ON SEAN'S WORD (the rule re-words a landed line of ours) AND HAS NO REAL WRONG FOUND REST TO PROVE ITS NEVER
- CAUSE (the probe's): `export._place_found_whole_rests` writes `guess = None if (whole_rest_plain_enabled() and not
  _bar_has_other_head_or_rest_box(...)) else guess`, rule word `empty_bar_whole_rest_found`. `_bar_has_other_head_or_rest_box`
  asks only whether ANY head or rest box stands in the bar's cell, whatever became of it (2.230 m2, 10-29). Since 2.315 (11-17)
  a found rest is written at all only when every box in the bar has already been named as someone else's mark
  (`_NOT_A_GAP_REASONS`, `_clipped_piece_of_the_next_staff`, 2.445's rest-box test). So on every rest that reaches the file the
  blue test is a bare box count and the stricter check before it has already settled the question. PROCESS LESSON: when a
  stricter gate lands in front of an older blue rule, nobody re-asks what the older rule still means; it keeps firing on cases
  it no longer describes.
- STILL BLUE ON TODAY'S MAIN: all 18 of the study's truth-page blue found rests (Litolff 15, Brahms 3); 2.633 turned none. The
  study's "34 right" = these 18 + 11 other-player rests + 5 `whole_rest_hangs`.
- (1) BOTH WAYS, truth pages (the Litolff truth is the carried truth): found rests BLUE 15 right 0 wrong | 3 right 0 wrong;
  found rests PLAIN 88 right 0 wrong | 1 right 0 wrong; box-detected whole rests plain (not this situation) 648 right 1 wrong |
  154 right 3 wrong (Litolff Clarinet 163, Brahms Horn 21 and 75; the rule touches none). Whole movement, 12-23 night files,
  not judged: 24 | 72 blue found rests.
- (2) THE RULE. HIS (2026-10-01): "If a bar has no notes it should expect to find a whole note rest ... If it finds it then the
  bar is complete." OURS: a whole rest found in the bar is the bar, written plain, when every other mark in that bar is shown
  on the page to belong to another staff or another mark -- a note on the other staff's own lines or tied to it by its ledger
  lines and stem, a piece cut off at the bar's edge, a barline's ink. NEVER where any mark in the bar might be this staff's
  own note left unread (those bars get no rest today and stay red); never where a note was given to the other staff only
  because it stands nearer. THE BOUNDARY: his whole-rest m2 tile 2 (Brahms p12 m88, "no") was a box-detected rest in a bar
  holding a black head and beam of its own staff -- kept blue, and not a found rest (the probe's reading of that tile, not
  re-checked). RE-WORDS the DECISIONS line of 2026-10-29 "plain when the bar is otherwise empty, blue when another head or rest
  shares it" -- that line is ours, drawn from his tiles.
- (3) DRY RUN, outside the pipeline. BROAD (any positive naming of the other boxes except nearness): Litolff 14 of 15, Brahms
  3 of 3 turn plain, all right; 0 right changed, 0 wrong turned plain, 0 invented. Stays blue: Litolff Timpani 41 (one of four
  heads went to the lower staff by nearness). INK-ONLY (only ledger, stem or ink-claim naming): Litolff 8 of 15, Brahms 0 of 3.
- INK OR BOX: that the rest is there, its shape, that it hangs from its line -- INK. Whose each other box is: `ledger` /
  `ledger_and_stem` (17 | 2 boxes) ink; `inside_staff` (7 | 5) BOX (the box's centre against the other staff's lines);
  `distance` (1) BOX; cut-off-piece tests BOX; `claimed_by:barline` ink. The blue/plain flag itself: BOX presence. A fix that
  leans on `inside_staff` still answers from a box -- which is why ink-only reaches 8.
- THIRD PUBLISHER (Novello pp 4, 5, 8, an older record, no truth): 3 blue found rests, 3 plain under the broad rule, 2 under
  ink-only; those 3 and 12 of the 29 plain ones are real whole rests by the probe's own reading.
- VERDICT: NOT YET. With Sean's yes a lane of 17 on the truth pages (14 | 3), at most 24 | 72 in the movement; 8 if it must be
  ink-only as built today. MISSING: his answer; and a real wrong found rest to make the never fail -- none exists on the truth
  pages or in his judged tiles.
- NOT VERIFIED: the two read-time switches did not run in the re-read; cells paired by number; the whole-movement split by
  owner reason; the Novello record predates 2.635-A.

## 2.626, round 3 (2026-12-24 08:00-11:55; Opus lane; `origin/lane-2.626-r3` b3c9dbde4, rounds 1 and 2 and main merged; switches `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING` (rounds 1-3), `OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE` and `OMR_ARC_END_ON_A_TALL_BOX_TAKES_ITS_HEAD` (new), all allow-lists, OFF; STAGED GATHER + ADJUDICATE + the restated pitch + EXPORT's blue; FRESH page reads of full-size Litolff pp 3, 5, 9 and Brahms pp 1, 4 on the final head, read without the title page; scratch `l2626r3/` -- `fresh/cmp.*.json` ON against unset, `fresh/cmp3.*.json` round 3 alone, `a2/` the cached records; the lane's counts, THE COMPARE FILES SCORED AGAIN BY THE MANAGER and each moved row's plain / blue / marked state read from them): CLEAN -- BASSOON 94 CARRIES ITS TIE, CLARINET 296 AND BASSOON 157 ARE NO LONGER HIDDEN (wrong, now blue), RIGHT -> WRONG 0, NOTHING NEW WRITTEN WRONG AND PLAIN OUTSIDE A MARKED BAR; TO LAND
- CAUSE (the lane's): all three were one fault -- a value answered from a BOX though the ink had already said something else.
  Clarinet 296 and Bassoon 157: the half-note reader read the head's place along its stem and held it back only because an
  accidental beside it was not bound to a head; `restate_pitch` then wrote the box's place, plain. Bassoon 94: the tie was bound
  to a box 2.8 spaces tall holding the head, the tie's end and a dynamic's stroke, and tie-or-slur was judged at that box's
  place. Viola 94: the `f`'s box covered the whole head, so the ink-owner check gave the head's ring to the letter. PROCESS
  LESSON: a reading that is held back must still travel downstream as a doubt, or the next stage quietly falls back to the box.
- (a) A HALF-NOTE PLACE READ BUT NOT DECIDED IS BLUE (`half_note_heads_along_stem.undecided_place`,
  `consequences._half_note_undecided_verdict` from `restate_pitch`; EXPORT paints it through `stacked_upper_guess_of`; switch
  `OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE`). Where the place read along the stem and the box's place name two different notes,
  the ink's note is written blue with the box's note as the other choice. Never where both give one name; never a far head;
  never where no single place was read; never past the space just outside the staff; never a box refused as a head. Dry run:
  three judged heads where the two differ -- Oboes 49 (his F5), Bassoon 157 (his A3), Clarinet 296 (his G#4) -- the ink's
  place is his in all three; no right head changes (107 right and 10 wrong heads where the two agree are untouched). The
  written place: INK; the other choice: the box, labelled so.
- (b) AN ARC END BOUND TO A BOX TALLER THAN ONE HEAD BELONGS TO THAT HEAD'S ONE HEAD-SIZED BOX on the same staff
  (`arc_claim.head_for_a_tall_box_end` from `ownership._tall_box_ends_to_their_heads` in `_page_binding`; switch
  `OMR_ARC_END_ON_A_TALL_BOX_TAKES_ITS_HEAD`). Never a head-sized bound box; never with zero or two head-sized boxes; never
  another staff's box. Dry run: only Bassoon 94 changes kind (his: tied); two other tall cases keep theirs; Brahms has none.
  STILL BOX, and said so: which head is chosen by box sizes and the page-head group, and tie-or-slur is still judged from box
  positions (`positions_local`) -- on the ledger with Probe BZ's `_relation` row.
- (c) THE CLOSED RING IS KEPT IN THE INK-OWNER REFUSAL TOO (`notehead_precision._dynamic_ink_ring_kept` in
  `_ink_owner_refusal`, round 1's rule and switch): reads Viola 94 on round 2's cached record; on the FRESH read round 2's
  GATHER step already gives the ring back, so (c) changes nothing there. (d) A FIXTURE TEST for round 2's `ink_owner.ask`
  lines from the real Trumpet 98 rows.
- CONTROLS: `test_staged_2626r3_controls.py`, 29 tests from real marks (Clarinet 296, Bassoon 274, Bassoon 94's boxes, the p5
  twins, the p2 tall box, Viola 94's pixels, the ff letter piece, the Brahms `f` tail, Trumpet 98); each of the 9 guards taken
  out fails at least one test.
- PROOF, FRESH READS, ALL SWITCHES ON AGAINST UNSET (the manager's scoring; unset = main byte for byte on both records,
  `cmp`): p3 Bassoon 94 pitch, value, tie unwritten -> right, plain; Viola 94 pitch, value, tie unwritten -> right, plain;
  Violin 94's lower note newly written B4 BLUE where the truth has Bb4 (the flat is not read in that bar: the upper note is B5
  plain in BOTH arms -- an older accidental loss; this move is round 2's). p5 Bassoon 157 Bb3 plain -> Ab3 BLUE (truth A3;
  wrong both ways, no longer hidden); Cello 168 C2 pitch and value unwritten -> right, blue. p9 Clarinet 296 newly written G4
  BLUE (truth G#4), its value right; Bassoon 296 Eb4 pitch and value unwritten -> right plain, its extra slur gone (wrong ->
  right), its tie unwritten -> wrong inside a bar MARKED "arc: tie or slur unread". Brahms p4 Clarinet 69 newly written C6 BLUE
  (truth C#6; the sharp read as a natural, round 2's move), value right; Brahms p1 nothing. RIGHT -> WRONG 0 on every page;
  UNWRITTEN -> WRONG WRITTEN PLAIN AND UNMARKED 0.
- ROUND 3 ALONE (ON against round 2's switch only): three rows move -- Bassoon 94's tie wrong -> right; Bassoon 157 and
  Clarinet 296 wrong plain -> wrong blue. On the cached records with the title page (pp 1, 2, 3, 5, 7, 8, 9; Brahms 1, 4):
  right -> wrong 0; Oboes 49 comes right (Eb5 -> F5, and its tie), blue.
- TESTS (the lane's files, read by the manager): the whole fast tier once, all three switches ON, on b3c9dbde4 -- 14,871
  passed, 0 failed; the symbol set unset 513 passed.
- FOR THE LEDGER, each under its own cause: Violin 94 (a flat not read: Bb5 written B5 plain, Bb4 now B4 blue); Brahms
  Clarinet 69 (a sharp read as a natural); Bassoon 296's tie (marked); Bassoon 157 and Clarinet 296 are now blue with the
  accidental still missing (A3 written Ab3 from the key; G#4 written G4) -- accidental losses, no longer place losses; (b)'s
  tie-or-slur by box positions. NOT VERIFIED: the fresh reads have no title page (red bars are not marked the same way there;
  the marked state of Bassoon 296 is the scorer's `seen: marked` in both the fresh and the cached files); Oboes 49 was not in
  the fresh sample; no third publisher.

## Probe CD: the marks written wrong with no warning, across every kind, by what was on file when each was written (2026-12-24 12:55-13:05; Opus, read-only, ten minutes; Sean: "add both probes"; STAGED; the 304 hidden first losses of today's recount (Litolff full size 218 | Brahms 86) sorted one by one from `ledger-1224/` and the 12-22 verdict rows; 19 looked at on the page by the probe; the manager checked that `probe-CD/classified.json` sums to the totals below and that the "decided, not written" count agrees with the ledger's own stage table (Litolff 18 rows, 12 hidden; Brahms 14 rows, 5 hidden); files `probe-CD/` in the manager's scratchpad: `classified.json`, `hidden.txt`, `crops/`, the scripts): WHERE WE HELD A DOUBT IT WAS NEARLY ALWAYS FILED ON A NEIGHBOURING BOX, NEVER ON THE MARK THAT WAS WRITTEN -- AND THE BROAD DOUBT SIGNALS COST MORE RIGHT MARKS THAN THEY REVEAL WRONG ONES; THREE NARROW MECHANISMS ARE WORTH A LANE, NONE HAS ITS THREE LINES YET
- CAUSE (the probe's; `export.guess_of` read from the 2.628 cause line, not re-traced): a refused or unplaced sign box, a
  refused rival head box, an arc read whose binding abstained, a fermata or dynamic decided and not written -- the doubt sits
  on ANOTHER box. STAGED EXPORT writes the default plain beside it (the note in the key, the bar without the refused head, no
  arc, no fermata); its blue path asks only the written note's own pitch and length. PROCESS LESSON: asking "is there a doubt
  on file FOR THIS WRITTEN MARK" misses most of it; and only a narrow signal tied to one engraving fact passes a dry run.
- TOTALS (Litolff | Brahms): D1 a doubt on file and dropped 81 | 26 (72 | 23 once letter twins are counted as noise); D2 one
  reader, no candidates, no second witness 60 | 25 (69 | 28); D3 nothing read and nothing marks the gap 30 | 33; D4 the truth
  or the scorer is the question 24 | 1 (23 seam rows at p7 bars 216-222 and p8 bar 268, 13 of them dynamics); stale, apart:
  slash 21 | 1, clef 2 | 0.
- BY FAMILY (D1 / D2 / D3 / D4): dynamics 23|10 / 9|8 / 1|1 / 13|0; accidentals 18|1 / 1|0 / 5|2 / 4|0; heads a line or space
  off 9|1 / 17|0 / - / 1|0 (route trace is Probe CC's); heads not written 11|2 / 4|0 / 2|0 / 1|0; slurs 6|2 / 8|5 / 1|1 / 1|1;
  ties 2|3 / 3|1 / 3|0; words 6|2 / 2|2 / 8|8 / 2|0; staccato 0|1 / 7|2 / 6|10; hairpins 1|4 / 0|5 / 0|1; fermata 3|0 / 2|0 /
  - / 1|0; trill - / 2|2 / 2|1 / 1|0; rests 2|0 / - / 2|0; extra notes - / 5|0; accents - / - / 0|9 (no detector class at all).
- D1's MECHANISMS, across kinds (hidden made visible | right turned blue): (1) A REFUSAL ON A NEIGHBOURING BOX NEVER REACHES
  THE WRITTEN NOTE 34 | 2 -- signs 16 | 1 (a sign seen beside the note but refused, its owner left open, bound to another
  head, or its height never read; the note written in the key, plain) and heads 17 | 1 (a head box refused while its
  chord-mate makes the bar add up; a rival box at his place refused or given to another staff 6 | 0). Dry runs: signs not
  re-run on today's verdicts (the lock was held; Probe BU round 2's 13 hidden for 15 right stands); heads, 12-22 verdicts,
  Litolff, per bar -- the NARROW refusal reasons (on a dynamic letter, stem-end ink disagrees, tremolo slash crosses stem,
  claimed by a word) mark 10 bars holding a hidden loss for 5 bars all right. (2) EXPORT DROPS A DECIDED READING AND LEAVES NO
  MARK 12 | 5 -- fermatas 3, dynamics 3 | 4, a whole rest, a head 1 | 1, a hairpin anchored page-wide, 2 accidentals not carried
  through a tie, a word 0 | 1; costs 0 right by construction. (3) A DYNAMIC SPELLED WITH NO CANDIDATES THOUGH ITS LETTERS
  DISAGREE 14 | 2 usable -- an `s` boxed on this or the neighbouring staff in the bar and missing from the written word
  catches 11 for 3 right on Litolff, a triple letter (`fff`, `ppp`) 3 for 0; Brahms 2 for 3. (4) AN ARC READ, ITS BINDING
  ABSTAINED, written plain without it or by the box route to the wrong note 8 | 5 -- lane 2.637's ground. (5) A MARK REFUSED
  OR LEFT OPEN, NOTHING WRITTEN, NO MARK 6 | 8 (hairpins inside a word or tip unbound 0 | 4, a dynamic owned elsewhere 1 | 2,
  refused text whose reading is not kept 5 | 1) -- no dry run possible. (6) BOX AND INK PLACE DISAGREE, THE LATER READ WINS
  PLAIN 3 | 1 (Oboe 87, Flutes 213 and 219, Brahms Bassoon 62) -- Probe CC's.
- MUST STAY AS IT IS (each costs far more right than it reveals): "more letter boxes than letters written" (203 of 298 right
  Litolff dynamics, 65 of 91 on Brahms -- confirms Probe BX); marking abstained arc runs (146 | 65 marks for 0 | 3 hidden);
  unexplained staff-band ink as a bar mark (covers 9 of 28 D3 bars and reddens 545 of 1,971 clean bars on Litolff; 1 of 32
  for 18 of 368 on Brahms); the broad head refusals as a bar mark; an unfiled sign box used alone (1 of 16 for 8).
- D3: no fact on file covers most of it -- staccatos, words, `1.`, `a2`, rehearsal letters, accents, trills. `Q.INK` keeps
  only a per-bar summary; `cell_ink_pieces` only head- and rest-sized pieces inside the staff band.
- THREE CANDIDATES AND WHAT EACH LACKS: (A) EXPORT drops a decided reading -- lacks line 1, the per-site trace counted both
  ways (ROUND 2 SENT, read-only). (B) a refused or unplaced sign beside a note reaches that note as blue -- lacks a dry run on
  today's verdicts and his word on the cost (ASKED). (C) a dynamic with an unread `s` or a triple letter written blue with its
  candidate -- lacks the rule in his words and a third publisher.
- PAGE LOOKS (the probe's own, 19): Oboes 21 a printed natural refused as claimed; Clarinet 155 stacked signs; Bassoon 211 a
  flat before the upper head of a second bound to the other head, and "dimin." above boxed as dynamic letters (the hidden
  extra `f` of that bar); Flutes 39 `sf` with its `s` boxed, written `f`; Flute 94 `ff` written `fff`; Brahms Bassoon 74 `sf`
  read `mf`; Trumpet 249's extra `f` probably the timpani's `tr` under its fermata; Violin I 42 a slur the page reader left
  open and the box route wrote to the wrong note; Violin 94 a hollow head refused "on a dynamic letter" with no letter
  touching it; Clarinet 252 a fermata decided and not written; Oboes 32 eighths just above the top line written on it by the
  box centre; Contrabass 145 "Basso pizz." read "Basso."; Brahms cello accents bar 59, the oboe's "1." bar 13; Bassoon 88 an
  arc joining two heads at one height across the barline that the truth calls a slur (a truth question).
- NOT VERIFIED: the sign and head dry runs are on 12-22 verdicts, Litolff only (2.626 has since changed the "on a dynamic
  letter" refusals); right notes matched for only 1,754 of about 6,500; pre-filled truth rows not separated; the EXPORT sites
  not traced to their functions; every page look is the probe's own.

## Probe CC: THE TRACE of every note still written a line or space off, inside the staff and beyond it (2026-12-24 12:30-12:55; Opus, read-only; Sean: "add both probes"; STAGED; re-adjudicated the saved gathers on tree 1d2a6f46f = main with lane 2.626, no change under `tools/`; 53 of Litolff's 55 first losses and Brahms' 5 traced; 12 heads looked at on the page by the probe; the manager looked at two of its crops -- Oboes 32 zoomed: the three heads sit ACROSS the top line, so the probe's truth question stands; a hollow head on p7 resting on top of its last ledger line: the picture of group 2; files `probe-CC/` in the manager's scratchpad: `arms/routed.json` every head right and lost with its route, `arms/*.dry635.json`, `crops/`, `arm_cc.py`, `match.py`, `trace.py`, `group.py`, `dry635.py`): MOST OF THESE NOTES WERE PLACED BY AN INK READER THAT READ WRONGLY, NOT BY THE BOX -- THE RECOUNT'S "35 OF 53 FROM THE BOX" WAS WRONG; THE ONE LIKENESS THAT CROSSES ROUTES IS A HEAD RESTING ON ITS LAST LEDGER LINE WRITTEN ON THE NEXT LEDGER OUT (14 | 1 lost against 315 | 121 right), AND IT LACKS ONLY A FINDER
- CAUSE (the probe's): on Litolff 37 of 53 were placed by an ink reader. Most are lost in ADJUDICATE, beyond the staff, in the
  ledger count (`adjudicate_notehead_position` taking `Q.FAR_HEAD_LEDGER_POSITION`): of the 36 beyond the staff half the places
  come from the head's ink extent and half from a box edge or middle. Inside the staff 16 of 17 were placed from ink (2.593's
  GATHER `_head_places_from_ink`, or 2.614 along the stem); `restate_pitch` fell back to the box for exactly ONE in-staff head
  (Horn 234, written blue). PROCESS LESSON: the recount's "35 of 53 have the box one place off and the pitch taken from the
  box" let WHERE THE BOX SITS stand for WHERE THE ANSWER CAME FROM -- of 41 Litolff heads whose box middle is half a place or
  more from his, 25 were written from an ink reading. Name the reader that wrote the place before naming a box cause.
- INK | BOX: Litolff 53: ink 34, box 19 (beyond the staff 18 | 18; inside 16 | 1); 46 are one place off. Brahms 5: ink 3,
  box 2 -- only Bassoon 62 is truly one place off (a box route); the other 4 are two to ten places off and are the matcher
  pairing a head that is not his note with his unwritten note.
- 2.631 r8's GROUPS ON TODAY'S MAIN (2.635 A landed): A1 7 -> 2 (5 now right), A2 4 -> 0, B 9, C 7, D 8 unchanged, E 7 -> 6.
- GROUPS, Litolff, one place off, by the route shared with his right notes (lost | right on that route): (1) ledger count
  refused, written at the box middle, BLUE (r8 B) 9 | 14; (2) counted ON a ledger from a line found inside the head (r8 C)
  8 | 53 -- in 7 of the 8 his note is in the space just inside, toward the staff; (3) 2.593 read the ink inside the staff
  wrongly 8 | 2208 -- 3 are Oboes 32 (a truth question), 2 are r8's A1 remnant (Trumpet 288, Viola 293), 3 are chord heads
  whose ink merges (Oboe 102, 229, 273); hollow 3 of 8 against 9% of right and in a chord 6 of 8 against 46% of right --
  neither separates; (4) smaller: beyond the last ledger found at the head's staff-side edge, from ink (r8 E) 6 | 223, the
  same from the box edge (r8 D) 5 | 65, 2.614 along the stem 3 | 479 all hollow, ON a ledger through the middle 2 | 211, six
  singles. Brahms: Bassoon 62, ON a ledger through the box middle, 1 | 3.
- THE LIKENESS ACROSS ROUTES: his note is in the space beyond a ledger, the head RESTING on that ledger, and we wrote it ON
  the next ledger out: Litolff 14 lost (7 from group 2, 6 from group 1, 1 box middle) | 315 right in that place; Brahms 1
  (Bassoon 62) | 121. His rule exists (page-facts, cited by Probe AT): "a visible ledger at the head's staff-side edge beats
  a rung hidden inside the head". The deciding fact is NOT on the record (only the `ledger_reason` text); r8 measured it
  outside the pipeline -- the last ledger touches the head's edge on 6 of 7 lost and 1 of 76 right; 2.635 C tried the
  connection and stopped because it moved a right head. LACKS LINE 3: a finder that sees that ledger on the ink (where AA,
  AC, AT, BM and 2.635 C each stopped). ROUND 2 SENT, read-only: the finder dry-run on all 15 lost and all 436 right.
- THE EDGE RULE (r8 A1's remnant): a note on the first ledger line below whose head also touches the staff's bottom line,
  a short line visibly running through it and past it (Trumpet 288, Viola 293); the 2.635 A reader went silent ("witnesses
  disagree") so 2.593's first-space reading stood. Dry run with the 2.635 A reader itself at all 638 Litolff edge heads: reads
  2 of 2, changes 0 of 6 right heads with the same disagreement, invents 0. Size 2; Brahms cannot test it (the saved record
  has no page sizes). ON THE LEDGER, not a lane.
- GROUP 1's dry run ("write the ink-centre place first") reads at most 2 of 9; 7 have no ink place at all. Not finished.
- TRUTH QUESTIONS, not losses: Litolff p1 Oboes 32, three notes, carried truth G5 -- the heads sit across the top line in
  three flats, so F5, which is what we wrote (the manager's zoom look agrees); Clarinets 18 (a smudged bar), Viola 284, Oboe
  273's F5 against C5, Oboe 111, Bassoon 298 (chord pairings two or more places off); Violin 109 (a beat shift, not a place);
  Bassoon 111 (a clef carried past an unread mark); Brahms Horn 8, Cello 16, Clarinets 66 and 73 (pairings).
- OTHER PAGE LOOKS (the probe's): Oboe 229 a half note on the middle line with its hole cut by the line, read as the space
  (Probe AS's situation); Viola 66 a half note in a space whose ring crosses the line below, read along the stem as on the
  line; Oboe 273 two black heads a third apart merged into one lump, both written a space low.
- DISAGREES WITH PROBE CD on Oboes 32 (CD: "written on the top line by the box centre", a loss; CC: placed by 2.593's ink
  reader, and right). CC traced the reader; CC's reading is taken.
- NOT VERIFIED: the Litolff truth is carried, not approved, and lacks his four 12-23 corrections; hollow or black is the
  detector's class; in-chord is a box-overlap count; right twins are counted by route, not paired head by head; 2 of the 55
  Litolff first losses did not reappear as off on this tree (not checked why); the page looks are the probe's.

## Probe CC, round 2: a finder for a head RESTING on its last ledger line (2026-12-24 about 13:00-13:10; the same Opus agent, read-only, outside the pipeline, no re-adjudication; every far head on the truth pages read from the rasters; files `probe-CC/r2/` in the manager's scratchpad: `finder.py` (`read2`), `run.py`, `reads.json`, `score6.py`, `changed.json`, `nov.py`, `nov_changes.json`, two Novello crops; NOT looked at by the manager): THE RULE PASSES THE THREE LINES AT SIZE 3 -- 3 OF 15 LOST AT HIS PLACE, 0 RIGHT CHANGED OF 436 (AND 0 OF 715 OTHER RIGHT FAR HEADS), 0 INVENTED -- AND IS SILENT ON THE OTHER 12 FOR THE OLD REASON: THE NOTE'S OWN INK CANNOT BE ISOLATED IN A CHORD. NOT A LANE ALONE; IT BELONGS TO WHICHEVER LANE BUILDS THAT
- CAUSE (STAGED ADJUDICATE, `adjudicate_notehead_position` taking `far_head_ledger_position`): the ledger reader takes the
  head's own ring, or a lump inside it, for one more ledger through the middle, counts the real ledger at the head's edge as
  one "between", and writes the note ON the next ledger out. PROCESS LESSON: rest-or-through is easy once asked alone; what
  fails is finding the note's own ink where it is fused with chord neighbours, stems or a second head -- where AA, AC, AT, BM
  and 2.635 C all stopped (the probe's own ledger count was off by one on about 90 right heads at first try). The rule works
  only as a SECOND WITNESS to the pipeline's count, never as the count.
- THE FINDER, in a musician's words (OURS): a ledger line meets the head when ink runs across the head's whole width and shows
  past it on both sides (a hollow head's ring never shows past its own width). RESTS ON IT: no head ink continues on the staff
  side of that ledger and the head is on its far side -- the note is in the space beyond that ledger. THROUGH IT: the head
  continues on both sides -- nothing changes. NEVER: a line it cannot see showing past the head; the staff's own outer line;
  ink that is not one whole head (wider or narrower than this page's heads, taller than wide); a count the pipeline's own
  count does not allow; any move where the pipeline gave no count. Nothing is measured against a staff space (Sean 12-23);
  the only size is the staff line's own thickness at the head. Every value read from ink; the box says only where to look;
  one fixed number not from the page (the stub shows 2 px past the head).
- DRY RUN: Litolff lost 14: 3 at his place (Trumpets 18 black, Oboe 87 hollow, Violin 157 hollow), 0 elsewhere, 11 silent;
  right 315: 0 changed, 108 agree, 207 silent; the other 542 right far heads 0 changed. Brahms lost 1 (Bassoon 62) silent;
  right 121: 0 changed, 63 agree, 58 silent; the other 173 right 0 changed. Why silent: 6 have no pipeline count (r8 group B),
  Flute 213 and Violin I 43 no ledger seen meeting the head, Flute 219 part of the head found, Bassoons 79 line thickness
  unreadable, Flute 245 two heads stacked. Flute 167 (p5) moved to his place BY LUCK (no ledger touches it on the page):
  a page question, not a gain.
- 2.635 C's two movers: p1 Violin I 43 beat 0.5 -- the finder is silent; the probe's crop shows the head on a short stub with
  one line between it and the staff (his B5), against the manager's earlier whole-staff reading of ON ledger 2: a truth
  question. p8 Flute 250 -- two black heads side by side, ON ledger 4 as written; silent (two heads wide).
- NOVELLO pp 4-5 (70 far heads): 25 agree, 43 silent, 2 changed (p4 staff 15, p5 staff 16, black heads with a natural, ON
  ledger 3 -> the space beyond ledger 2; the probe's own look agrees with the finder; not Sean's).
- VERDICT: meets the gate at size 3 on Litolff, 0 on Brahms. NOT OPENED. The 12 silent cases need the head's own ink
  isolated in a chord -- the same wall as the one-head-or-several reader (parked at round 7) and Probe BM. ON THE LEDGER as a
  ready second witness for that lane.
- NOT VERIFIED: the cut-offs (one line's thickness, half the head on its far side, head widths within 25-30% of the page's)
  were chosen by looking at these dry runs, not measured on marks Sean has judged; the carried truth; the Novello reading.

## Probe CE: Sean's "Yes, blue" counted on today's files -- a sign seen before a note and not tied to one (2026-12-24 about 12:45-13:10; Opus, read-only; re-adjudicated the saved gathers on today's main with lane 2.626; every sign box and every right note on the truth pages, no sample; the manager looked at two of its sheets -- `sheet_wrong_0.png`: five hidden-wrong notes, each with a real sign or a stacked column of signs standing right before a two-note chord; `sheet_right_0.png`: right notes that would turn blue, two of the five an EIGHTH REST boxed as a double sharp, three the chord's other note; files `probe-CE/` in the manager's scratchpad: `dry.py`, `score.py`, `bynote.py`, `nov.py`, `cases.json`, `notes_wide.json`, the sheets, `led_fs/`, `led_bra/`): AS HE PRICED IT THE RULE HOLDS -- 15 WRONG NOTES MADE VISIBLE FOR 15 RIGHT TURNED BLUE -- BUT 8 OF THE 15 RIGHT ARE EIGHTH RESTS BOXED AS SIGNS AND 7 ARE THE CHORD'S OTHER NOTE, AND THE LARGEST GROUP OF UNPLACED SIGNS FILES NOTHING AT ALL TODAY. NOT YET: THE SIGN'S OWN INK MUST BE READ FIRST (ROUND 2 SENT)
- CAUSE (STAGED): EXPORT's `export.guess_of` / `one_ink_guess_of` look only at the written note's own pitch and accidental
  readings. (i) A sign left open in ADJUDICATE -- `adjudicate_accidental_owner` abstains `ambiguous_height` or
  `one_ink_absorbed`, sometimes with its candidate heads listed -- is never part of any note's evidence. (ii) THE LARGER
  GROUP: a sign whose height was never read is dropped in GATHER (`gather.file_accidental_position`, rule 8:
  `class_sign_stands` False -- the box over-tall, or the strokes rule out the detector's kind) and files NO ROW AND NO
  REASON, so no later stage can see a sign was there. The connection belongs in ADJUDICATE (where the abstention and its
  heads exist), EVALUATE sets the guess, EXPORT writes it; for (ii) the fact must first be filed at GATHER. PROCESS LESSON:
  a refusal that files nothing can take no later ruling -- every refusal files its box and its reason.
- LINE 1, every sign box (Litolff 845 | Brahms 595): tied to a note 417 | 362; same ink tied through another box 239 | 175;
  key signature 53 | 30; (a) refused as claimed by a barline or another page mark 12 | 5 (ink the reader refused as not a
  sign -- excluded by the ruling's own wording); (b) owner left open 14 | 0; (c) given to another staff 5 | 1 (reaches no
  note of its own staff); (d) height never read 31 | 10; (e) no note in reach 74 | 12. Only (b), (d), (e) are this rule.
- LINE 3, dry run on today's verdicts, once per note, heads on the sign's own staff only, 0 pitches changed, 0 invented
  (wrong made visible, in brackets those whose two readings include his answer / right turned blue): WIDE 14 (11) / 15 on
  Litolff and 1 (1) / 0 on Brahms -- (b) 6 (4) / 3, (d) 10 (6) / 10, (e) 2 (1) / 4; without double-sharp boxes 14 (11) / 10;
  NARROWEST (no double-sharp box, the filed height within half a line or space or a box one sign tall, at most two heads)
  6 (6) / 3, Litolff only.
- THE 15 RIGHT TURNED BLUE: 8 are eighth rests boxed as signs (five double-sharp boxes: Clarinets 22, Cello and Bass 81, Horn
  278, Bassoon 250, Contrabass 250; three flat boxes: Violin 299, Violin 248 twice; only 3 have a rest box on file) and 7 are
  the chord's other head or the next note inside the tall box's height (Clarinets 18 A3, Clarinet 101 B5 and C5, Bassoon 285
  C3, Clarinet 302 E5, Bassoon 211 Eb4, Viola 298 Eb4).
- THE GUESS WOULD CARRY THE WRONG KIND (the box's) at Violin 170 (sharp box, his A natural), Bassoon 261 B2 (sharp box, his B
  natural), Clarinet 302 (flat box, his C sharp): stacked columns of two different signs in one box.
- INK OR BOX TODAY: the sign's height box; its kind ink where filed, the detector's class where not; its reach sideways box
  edges; the head's place box and ink.
- NOVELLO (old-tree record re-exported): wide 3 notes blue -- one a real unread flat, two a stem; narrowest keeps the flat.
- THE PROBE'S QUESTION ("could go with either note: both blue, or only the note the sign stands level with?") is NOT put to
  Sean: page-facts already has "an accidental goes with its note"; OURS: the note the sign's own ink stands level with; both
  only where the ink cannot say. What is missing is the reading of that ink, not a convention.
- VERDICT: NOT YET. Next: read each unplaced sign's own ink outside the pipeline -- a sign or a rest; one sign or a column of
  two; the kind and the line or space of each -- then count again (round 2, read-only). The filing gap (ii) is a GATHER
  wiring item for whichever lane builds this.
- NOT VERIFIED: the twin test is a box-overlap rule of the probe's; notes joined to the truth by bar and written pitch;
  Brahms rasters not checked for coordinates; the carried truth; every page look beyond the two sheets is the probe's.

## Probe CE, round 2: each unplaced sign's OWN INK read outside the pipeline (2026-12-24 about 13:15-13:45; the same Opus agent, read-only, round-1 records, no re-adjudication; the page raster with the five staff lines found at the sign's own x, the pipeline's own `stroke_map.map_strokes` and `accidental_family.family_row` / `read_type`; the manager looked at `r2/sheet_nots_0.png`: the six signs the ink calls "no upright" on it are all real flats, above the staff or cut by ledger lines -- so "no upright" must never mean "not a sign"; files `probe-CE/r2/` in the manager's scratchpad: `ink.py`, `run.py`, `an1.py`, `an2b.py`, `reads_v.json`, `notes.json`, two sheets): WHERE THE INK READS A KIND AND A PLACE THE RULE IS CLEAN -- 8 WRONG NOTES MADE VISIBLE FOR 1 RIGHT TURNED BLUE, BOTH PUBLISHERS, AND NO EIGHTH REST PASSES; LITOLFF'S FUSED STACKED COLUMNS (5 NOTES) STAY OUT OF REACH. A SMALL LANE IS READY: GATHER KEEPS A REFUSED SIGN'S READING, ADJUDICATE TIES IT TO THE NOTE IT STANDS LEVEL WITH
- CAUSE (STAGED GATHER): `gather.file_accidental_position` returns False and files nothing when
  `accidental_family.class_sign_stands` is False (the strokes cannot name the kind and the box is over-tall, or the shape
  rules out the detector's kind). `adjudicate_accidental_owner` then finds nothing and EXPORT writes the note in the key,
  plain. The fact exists only at GATHER and dies there. PROCESS LESSON: a reader that refuses files what it read and why.
- SIGN OR NOT: of the 7 eighth-rest boxes of round 1 the ink says "no upright" on 2, "cannot tell" on 5, "a sign" on 0. Of the
  real signs tied to notes (Litolff 417 | Brahms 362): reads a kind 382 | 339, that kind agrees with the record's 380 | 338,
  cannot tell 25 | 17, "no upright" 9 | 2 -- and those are nearly all REAL signs on or beside ledger lines. So the usable side
  is the positive one: only ink that reads as a sharp, flat or natural counts as a sign; rests never pass; 1 real sign in 12
  on Litolff and 1 in 20 on Brahms fails to read a kind and stays "cannot tell".
- ONE SIGN OR A COLUMN: Probe BU cut halfway between the chord's notes and stopped. By ink: of Litolff's 31 boxes taller than
  one sign none shows an empty row between two signs (the sharps fuse into one mass); separate bodies read in 9 (two signs in
  2, one in 7). Brahms: one gap split (Bassoon 64, which then reads right). On columns the kind fails: Clarinets 18's sharp
  and Clarinet 302's sharp read as flats at the wrong place.
- THE RULE (OURS): "a sharp, flat or natural whose own ink we can read goes with the note it stands level with, just before
  it; where the ink cannot say which note, those notes are guesses." NEVER ink that does not read as a sharp, flat or natural
  (a rest, a stem, a beam); never a note on another staff; never a note the sign already agrees with; never a place halved
  off the box.
- DRY RUN, once per note, 0 pitches changed, 0 invented (wrong made visible / right turned blue): INK READS KIND AND PLACE --
  Litolff 7 (7 with his answer among the two) / 1, Brahms 1 (1) / 0, Novello 1 real flat. Visible: Oboes 21, Clarinet 101 B4,
  Viola 298 F#4, Violin 218 C#4, Oboe 231 A4, Bassoon 263 B3, Brahms Bassoon 64 C#3 (as listed by the probe; seven named).
  ALL would come out RIGHT if the sign were simply tied to that note with its ink kind. The 1 cost: Clarinets 18 A3 (the
  column's sharp misread as a flat) -- so written PLAIN it would be one right note made wrong; written BLUE (his ruling) it is
  one right note blue. FALLBACK (ink cannot tell, heads within its height), apart: Litolff 5 (4) / 3 -- two of the 3 are
  eighth rests (Clarinets 22, Violin 248) -- NOT USABLE. NOT CAUGHT of round 1's 15: Clarinets 18 C#4, Clarinet 302 C#5,
  Bassoon 211 Gb4.
- INK OR BOX: sign or not, kind, the sign's place, the head's place, the staff lines locally -- ink; sideways reach to the
  head -- the head's box left edge; which staff -- the record's cell.
- VERDICT (the probe's: NOT YET; the manager's reading): the INK ARM meets the three lines -- one situation counted both ways
  on both publishers (8 lost | 718 tied signs read at their record's kind), the rule in a musician's words under his
  2026-12-22 "accidentals should go with notes" and 2026-12-24 "Yes, blue", a dry run reading 8, changing 0 right when written
  BLUE at a cost of 1 right note blue, inventing 0. SIZE 8 first losses (plus what hangs on them), and it closes the filing
  gap. Put to Sean as a small lane (GATHER files the refused sign's family reading and ink box; ADJUDICATE ties it). The fused
  columns go back to the ledger under "a stacked column cannot be cut by its ink".
- NOT VERIFIED: the probe's line erase and search window are its own, not the pipeline's (no `LocalStaff`); "level" = within
  half a line or space, its own cut; the truth joins are by bar and written pitch; the carried truth; Novello p8 rendered
  from the PDF; page looks beyond the one sheet are the probe's.

## 2.637, round 1: ties and slurs judged by ink -- THE DRY RUN, nothing built (2026-12-24 12:55-13:30; Opus lane agent, branch `lane-2.637` f3591f552, scripts `benchmarks/loss-ledger-2601-2026-12/l2637/` on that branch; base re-adjudication on ba39a9682; no file under `tools/` changed; the manager looked at two of its crops -- Bassoons 36: the two tied heads stand at the same place on the page, so the ink reader's "one apart" is a real reader error; Oboe 94: a two-note chord with TWO ties, the traced curve is the UPPER arc and does belong to the upper heads -- the ink is right there and the file's tie on the lower pair is right only because a second, lower arc exists): THE GATE DID NOT PASS BUT IT IS CLOSE -- ON 629 RIGHT ARCS READ BY INK ALONE, 7 DISAGREE AND 71 ARE SILENT; THE WALL IS THE HEADS' INK PLACES (2.593 puts the two heads of one tie on different lines or spaces), THEN WHICH HEAD OF A CHORD, THEN FALSE HEAD BOXES ON BEAM INK
- CAUSE (STAGED ADJUDICATE): `ownership._relation` calls two heads the same note only if their BOX CENTRES are close; an ink
  place can confirm or raise a conflict, never decide. Which chord member an end belongs to is chosen by box centre height
  (`arc_claim._chord_member_at_height`). That gate was kept because the ink place readers were never trusted to stand alone,
  and this run shows why. PROCESS LESSON: a "judge it by ink" lane measures the ink readers it will rely on, on right marks,
  before any wiring.
- THE MAP: (1) the curve's two ends -- `page_arcs.gather_page_arcs`, `core_ends` -- INK. (2) which head each end belongs to
  -- `arc_claim._bind_end_by_rule` -- BOX+INK (distance to a box-sized area at the ink centre, the box centre if none filed;
  chord member by box centre height; a tall box by its edge). (3) the head's line or space -- `ownership._head_step` -- INK
  where filed (ledger count, 2.614, 2.593), otherwise the rounded staff position (BOX). (4) tie or slur --
  `ownership._relation` -- BOX.
- THE GATE ON RIGHT ARCS, ink only, silent where nothing is filed (agree / disagree / silent): Litolff full size pp 1, 2, 3,
  5, 7, 8, 9 -- ties 342 / 4 / 40, slurs 60 / 0 / 14; Brahms pp 1, 4 -- ties 153 / 0 / 8, slurs 74 / 3 / 9.
  Litolff ties: Bassoons 36 Eb4 and Bassoon 243 F3 (both heads at one place on the page, 2.593 reads them one apart -- reader
  errors); Oboe 94 F5 (the ink names the upper head of a two-note chord; see the manager's look above); Clarinet 91 B4 (the
  ink names the neighbouring head of the chord; not looked at). Brahms slurs: Flute 11-12 (the end lands on a "notehead" box
  that is beam ink); Violin 18-20 (a long slur's end between the last flat and a low ledger note; the rule picked the flat);
  one more not resolved from its crop.
- ARC INK UNBOUND TODAY (for "all ink claimed"): in the binder on Litolff pp 1, 3 -- 35 runs abstained end_unbound, 24
  system_edge, several step_conflict / step_between; in this dry run 54 right Litolff arcs (40 ties, 14 slurs) and 17 right
  Brahms arcs have a traced curve whose end the ink alone cannot give to one head.
- THE LOST (his ties the file loses that an ink-named run touches): Litolff 36 -- 11 read at his answer, 17 as a slur, 8
  silent; Brahms 4 -- 2 and 2. The "slur" counts may include a different curve from the same note (not separated). INVENTS
  1: Litolff p1 C6-C6 (the control pair; his page has no tie, the binder abstains today).
- NOT DONE: the slur losses of the recount; the third publisher; Clarinet 91 and the third Brahms slur on the page.
- THE MANAGER'S READING: this is the reading Sean asked for and it stays open (his 2026-12-16 "I don't mind a bunch of
  rounds"; 2026-12-22 building lanes run front-end rounds). ROUND 2 SENT, still a dry run: a second witness from a DIFFERENT
  source for "same place" (the curve's own ink -- do a tie's two ends stand level?), disagreements re-scored per ARC on the
  page (a chord with two ties has two arcs), a slur's end never given to an accidental, false head boxes on beam ink counted
  out under their own cause, and the unfinished counts.

## 2.637, round 2: ties and slurs judged by ink -- the second dry run, nothing built (2026-12-24 13:35-14:15; the same Opus lane agent, branch `lane-2.637` 51f8e6dbc with main merged, scripts `l2637/inkarc.py`, `gate2.py`, `heights3.py`, `anal2.py`, `anal3.py`, `dupcount.py`, `trace1.py`, `novlook.py` and the `r2_*.txt` tables on that branch; crops in the manager's scratchpad `l2637/c7`, `c8`, `c9`, `nov/`; NOT looked at by the manager beyond round 1's two crops): THE COMBINED GATE PASSES -- 0 RIGHT TIES OR SLURS BECOME A WRONG DECIDED ANSWER ON EITHER PUBLISHER -- BUT AT A PRICE OF ABOUT 190 OF 707 RIGHT ARCS TURNED BLUE, MOSTLY FROM NOISE IN THE CURVE'S OWN MEASURE. NOT BUILT; ROUND 3 LOOKS FOR THE CHEAPEST RULE THAT STAYS AT 0
- CAUSE AND LESSON (the lane's): round 1's wall was partly its own dry run -- it read 2.593's ink place even where that row
  says two readings fit. Through the pipeline's own accessor (`head_place_second.plain_step_of`, which refuses those rows)
  only 1 of 342 right Litolff ties with both places filed still has two places, Brahms 0 of 153. A dry run that re-reads a
  filed fact goes through the pipeline's own accessor for it, never the raw row.
- WALL 1, a NOTEHEAD cause: two places on a right tie come from a head boxed twice or overlapped by a chord neighbour's box
  (Bassoons 36: boxes 2/8 and 2/6 overlap, one left between two readings; Bassoon 243: the head split between two half-off
  boxes, its twin reads one place high, plain). Right Litolff ties by end box: overlapping another box 133 (124 one place, 4
  between two readings, 4 no place, 1 two places); clear 166 (158 / 1 / 7 / 0); touching a chord neighbour only 87 (77 one
  place, 10 none). Brahms 161, all one place.
- THE SECOND WITNESS, the curve's own ends against the five lines at each end's x, DOES NOT SEPARATE CLEANLY: tie ends
  median 0.47 (Litolff; 299 of 363 under one line or space) and 0.25 (Brahms; 143 of 150); slurs between notes one apart
  median 1.13 and 1.01 but 19 of 45 and 24 of 50 under one. The trace cuts a tip early at a barline or a gap.
- THE COMBINED RULE TRIED: same place + curve level + no note between + same accidental -> tie; two places + curve not
  level -> slur; notes between or another accidental -> slur; the witnesses disagree or one is missing -> blue, never the box.
- THE GATE at "level = ends less than one line or space apart" (decided right / blue / silent / decided wrong): Litolff ties
  386: 285 / 80 / 21 / 0; Litolff slurs 74: 38 / 22 / 14 / 0; Brahms ties 161: 143 / 10 / 8 / 0; Brahms slurs 86: 51 / 25 /
  10 / 0. Blue by reason: Litolff ties 54 "heads one place, curve not level", 25 a witness missing, 1 two places and level;
  slurs 22 | 25 "two places, curve level". At half a line or space Bassoon 243 is decided wrong.
- WALL 2: Oboe 94 -- one arc traced, it belongs to the upper heads; the file's lower tie has no traced arc of its own. Clarinet
  91 -- a head boxed twice, two arcs traced, the file right by its own arc. Right chord ties resting on fewer traced arcs
  than ties: Litolff 3 of 24 chords, Brahms 1 of 9.
- WALL 3, kept out under their own causes: Brahms Flute 11 a "head" box 2.7 spaces wide on beam ink that
  `notehead_is_not_a_notehead` did not refuse; Brahms Violin 18-20 the curve ends above the last note's STEM TIP and the
  nearest head ink is the previous note's -- missing rule: an end touching its note's stem tip belongs to that note.
- THE LOST, each matched to its own curve (Litolff | Brahms): lost ties at a line end 15 | 10 (a page read, not a movement);
  reads a tie, his answer 7 | 2; own curve blue 11 | 0; reads a slur 2 | 0; the curve ends elsewhere 6 | 2; silent 8 | 2. Lost
  slurs: reads a slur, his answer 5 | 4; blue 14 | 4; reads a tie (wrong) 2 | 0; ends elsewhere 7 | 4; silent 6 | 2.
  INVENTS 0 new (Bassoon 88 is today's own wrong tie, from a head place error). The C6-C6 pair stays undecided (its ends
  stand 1.4 apart).
- NOVELLO (an older record, the lane's own look at 20): of 49 pieces with both ends named, 37 agree, 7 blue, 5 lack a place;
  a hairpin edge traced as an arc is left blue.
- EVERY TRACED CURVE AND WHERE IT ENDS (Litolff | Brahms): written plain 433 | 244; blue 30 | 3; red 0 | 1; NOWHERE IN THE
  FILE 170 | 83 -- end_unbound 60 | 31, system_edge 39 | 34, step_conflict 21 | 0, bound but not in the file 21 | 8, no
  binding row 12 | 8, step_between 6 | 0, step_unread 6 | 0, other 5 | 2. (Input to the 2.639 audit.)
- THE FOUR VALUES TODAY, unchanged: ends ink; which head box and ink; line or space ink where filed, box otherwise; tie or
  slur box.
- THE MANAGER'S READING: 0 wrong is the gate; 27% of right arcs blue is not a landing. The cost comes from always asking a
  noisy second witness. ROUND 3 (dry run): the heads' ink alone decides where both places are filed plain; the curve is
  asked only in the trouble class (an end's head boxed twice or overlapped, or a place left between two readings); and the
  silent cases counted three ways (blue / the curve alone where it is clear / today's answer kept and named "box").

## 2.636, round 1: a whole rest found alone in its bar is written as read when the other notes are the neighbouring staff's BY THEIR OWN INK (2026-12-24 12:55-14:30; Opus lane agent, branch `lane-2.636` cea4d82ce; STAGED EXPORT only; switch `OMR_WHOLE_REST_ALONE_IN_ITS_BAR_IS_PLAIN` built OFF; checked by the manager against the tree and the lane's saved files in the scratchpad `l2636/` -- 7 files changed, `export.py` +109 and `head_place_ink.py` +2 the only code; the unset arm's written file is byte-identical to main's on f078 (`cmp`); ON against unset the written files differ only on the found rests (f013 nine, f0259 four, br014 two, f078 none: the blue colour and the guess note removed, nothing else); the manager's own scoring of the nine compare files: nothing moved on any page; judged tiles identical in both arms on all four records; fast tier ON 14,894 passed, 0 failed): CLEAN -- 15 OF THE 18 BLUE FOUND WHOLE RESTS ON HIS PAGES TURN PLAIN (LITOLFF 13 OF 15, BRAHMS 2 OF 3), ALL RIGHT, NOTHING ELSE MOVES. LANDING DISPATCHED
- CAUSE (as Probe CA found, confirmed in the tree): since 2.315 `_place_found_whole_rests` writes a found rest only when
  every other box in its bar is already named someone else's; the 2.230 m2 blue test after it
  (`_bar_has_other_head_or_rest_box`) is a bare count of boxes. The deeper cause: the stricter gate's owner reasons
  (`inside_staff`, `distance`, the cut-off-piece test) answer from BOXES, so the blue test could not simply be dropped.
  PROCESS LESSON: the ink fact the lane needed was already on every saved record -- the same printed head is also boxed in
  the neighbour's own bar and its place there is read from its own ink (2.593); only the page owner's verdict hid it behind a
  box-centre reason. Before saying a reason "answers from a box", ask whether the same mark's other box already carries an
  ink reading.
- THE RULE (docstring, reason word `whole_rest_alone_the_other_notes_the_neighbours_by_their_own_ink`): a whole rest found
  alone in its bar is read when every other note in that strip belongs to the staff above or below by its own ink -- it
  stands on that staff's lines or in the space just outside them, or hangs from it by ledger lines and stem, or another
  mark's ink has claimed it. NEVER a note or rest of this staff's own in the bar, read or unread; never a note given to the
  other staff because it is nearer; never a note placed only by its box's middle; never a cut-off rest scrap.
  Functions `_found_rest_alone_by_ink`, `_whose_by_its_own_ink`, `_stands_on_that_staffs_lines_by_its_ink` (named in
  `head_place_ink.INK_READERS`, follows 2.593's switch). The two other call sites of the box count (about 571 and 2962: a
  box-detected whole rest, a head box read as a whole rest) are NOT touched -- the count is their only guard for the never,
  and his tile 2 (Brahms p12 m88) is one of those.
- INK OR BOX: which mark a box is, its place on the other staff's lines, an owner from ledger lines or stem, a claim by
  another mark -- ink; whether a piece counts as cut off (2.633's test) -- still box, which is why rest scraps stay blue.
- WHAT TURNED PLAIN: Litolff p1 seven, p3 two, p5 four; Brahms p4 two. By fact: owner by ledger lines and stem (Clarinets 17,
  Flutes 38, Timpani 42, Trumpet 112, Horn 151, Trumpet 161, Timpani 165); by ledger lines (Flute 85); placed by its own ink
  on the other staff's lines (Trumpets 32, Flutes 36, Brahms Flute 72); a mix (Timpani 40, Brahms Contrabassoon 66); a
  cut-off head piece owned by its ledger lines (Flute 90, Trumpet 167). The pipeline matched the front-end dry run bar for
  bar.
- STAY BLUE (3): Litolff Timpani 41 (a head given to the lower staff by nearness); Litolff Flutes 32 (its only other box a
  rest standing outside its staff); Brahms Horn 77 (a rest cut off at the bar's edge). The last two wait on the open
  question whether a cut-off REST scrap is the other staff's.
- CONTROLS: `test_whole_rest_alone_in_its_bar_2636.py`, real rows of 13 bars; each guard taken out fails at least one test
  (ledger-or-stem owner 3; ink place needed inside the other staff 1; nearness 2; a rest scrap 1; this staff's own note 1;
  one box enough 2; the switch 1). The never control is NOT his tile itself (not recoverable without a whole-movement
  load) but the closest real bars: f078 p8 (two half notes written and a head left unread) and br014 p4 (a written half
  note).
- NOVELLO (the lane's own look): 3 of 3 blue found rests turn plain, each a whole rest hanging from its line in an empty bar.
- A SECOND whole fast-tier run was needed (the first failed the 2.593 seam test: the new reader was not named in
  `INK_READERS`).
- NOT VERIFIED: the Litolff truth is carried; whole-movement reach (at most 24 | 72 by Probe CA) not measured; bar numbers
  from Probe CA's judged list; `check` not compared with main.

## 2.639, THE AUDIT: all ink accounted for and all ink claimed -- what is seen and dropped, and what is never claimed (2026-12-24 13:30-14:55; Opus, read-only, with its own read-only sub-agents sweeping the code; STAGED; the four saved records re-adjudicated on main 5813f7a51, every switch unset; counts on the 7 + 2 truth pages only; "lost here" = a lost item of his truth in the same page, system, staff and bar -- CO-LOCATION, not proof of cause, except the 9 Brahms accents which were traced; the manager checked the code citations for `file_accidental_position` (returns False, files nothing), `gather_glyph_families` (a chain with no else), `unread_mark` (abstains `no_ink_component_rows`) and `loss_ledger.py:1174` ("no detector class" printed whenever no family row exists), and nothing else; files `audit-2639/` in the manager's scratchpad: `arms/*.audit.json`, `rows_*.json`, `post.py`, `post_report.json`, `halfb.py`, `hb_*.json`, `looks/sheet_0..7.png`): THE PIPELINE NOTICES DROPPED INK ONLY THROUGH COUNTERS -- A REFUSAL OR ABSTENTION GOES INTO A TALLY AND THE EXPORT BALANCE CHECKS THAT THE COUNT ADDS UP, NEVER THAT SOMETHING WAS WRITTEN AT THE MARK'S SPOT. AND SEVERAL KINDS OF MARK NEVER CLAIM THEIR OWN INK, SO "UNCLAIMED INK" IS MOSTLY INK NOBODY IS ASSIGNED TO READ
- PROCESS LESSON (the audit's): a count that balances is not proof the ink was accounted for. The balance has to be "written,
  or marked at its spot", checked per mark.
- HALF A, SEEN AND DROPPED, by shared mechanism (fires Litolff | Brahms; in brackets lost-here):
  (A) THE READER BUILT TO MARK UNBOXED INK NEVER RUNS: `unread_mark` abstains `no_ink_component_rows` (the Q.INK component
  rows are OFF by default) 2314 | 482 (295 | 100); `possibly_unread_mark` bars = 0 on all four records.
  (B) REFUSED HEADS AND RESTS, decided in ADJUDICATE, never marked by EXPORT (`_NOT_A_GAP_REASONS` export.py:11370,
  `_dropped_head_may_be_a_note` :11550): refused as claimed, duplicate, clipped fragment, cut piece 211 | 421 (43 | 34);
  other not-a-notehead reasons, marked only if the bar fails 344 | 51 (30 | 4); rests -- a refused rest is never given a spot
  76 | 222 (4 | 12); `mark_group_duplicate` 120 | 5 (18 | 2). `owned_by_another_staff` 592 | 208 is mostly a true twin
  (`a_written_note_on_its_ink`): correct, not a loss.
  (C) AN OWNER ABSTAINS LOOKING ONLY AT ITS OWN STAFF, counted in a `*_not_written` tally, no mark: `articulation_owner`
  `no_notehead` 0 | 12 -- TRACED: THE 9 HIDDEN BRAHMS ACCENTS ARE THIS SITE (Cello and Contrabass 59-62: the accent boxes are
  filed to the staff above and the owner finds no head there; the notes are right; the ledger's "no detector class for an
  accent" was WRONG); `accidental_owner` one_ink_absorbed 113 | 122 (20 | 7), no_candidate 163 | 22 (19 | 4),
  owned_by_another_staff 106 | 51 (14 | 3), refused_not_an_accidental 15 | 5, ambiguous_height 7 | 0;
  `half_note_head_place` reader_silent 660, accidental_beside_it_unbound 177 (Litolff only); fermatas not written 23 | 0
  (`glyph_owner` moved the box after `fermata_owner` had decided); articulations `ledger_between_staff_and_note` 16 | 4;
  hairpins anchor-note-not-written 1 | 4, tip unbound 0 | 4, inside a word 1 | 2; ornament no notehead 5 | 2; `dot_role`
  abstained 61 | 42; `dynamic` unspellable 9 | 6 (every one beside a loss).
  (D) GATHER FILES NOTHING AT ALL: `file_accidental_position` gather.py:3366 returns False 36 | 10 (17 | 1) -- lane 2.638's
  site; `gather_glyph_families` gather.py:5306 has no else -- boxes with no family row: arpeggiato 53 | 105 (what these boxes
  really are is NOT known), fingering 1 | 9, repeat dot 4 | 2, ottava 0 | 2, caesura 0 | 1, and ACCIDENTAL boxes with no
  family row: natural 10, sharp 7, flat 3, double sharp 12 | 4 -- counted nowhere; `gather_cell_ink_pieces`
  gather.py:9625-9645 drops pieces by area, width or band with no count; two page readers' returns are discarded
  (gather.py:20031, :19706) -- read in code only.
  (E) CENSUSES DISCARDED: adjudicate.py:1370-1402 throws away `reconcile_group_owners` / `reconcile_unjoined_dots` returns;
  `_place_arcs` export.py:4474 `old_box_path_retired` 440 | 217, a counter only; `_place_directions` :7171 a non-list dynamic
  -> continue; `placed_but_not_rendered` comes out NEGATIVE on all four records -- THE DIRECTION BALANCE IS BROKEN.
  (F) NO WRITER AT ALL (from the sub-agents' read, not counted): grace notes, rehearsal letters, a2 / 1. / solo, breath
  marks, LilyPond tremolo.
  Probe CD's 32 "EXPORT: decided, not written" rows re-sorted: most are misreads or one owner overruling another; only 3
  are true export drops (hairpins bound page-wide and never written: Brahms Flute 12, Cello 8; Litolff Horn 62).
- HALF B, NEVER CLAIMED. Who claims its own ink today: noteheads yes; rests yes; accidentals yes; ties and slurs yes;
  hairpins yes; clef, key, meter, header ink; dynamics and words a box or rectangle; augmentation dots, articulations,
  fermatas, trills box only; stems, beams, flags only as leftovers at the ADJUDICATE settle (page stems and beams exist,
  OFF); tremolo slashes a box filed as ink; barlines a box of staff height only -- THE CONNECTORS BETWEEN STAVES ARE CLAIMED
  BY NOBODY; rehearsal letters no; repeat dots no. Unclaimed ink (the audit's own partition and staff-line mask, not
  `claim_readout`): Litolff 13.4% of non-staff ink on 7 pages, Brahms 8.6% on 2; ABOUT 79% | 58% OF IT IS AT A BARLINE'S X
  (the connectors); the rest mostly stem, beam and flag pieces and their junctions. In 80 page looks the real symbols with no
  claim and no box were few: 2 whole or half rests on a line, about 7 dots, a rehearsal "A", a repeat dot, a ledger line, a
  meter digit piece, a beam. THIS EXPLAINS PROBE CD's 545 REDDENED CLEAN BARS: the "unexplained" in-staff ink is stems, beams
  and flags, which claim only after that check looks.
- FOUR STRUCTURAL CHANGES (none dry-run; costs NOT COUNTED): (1) ONE EXPORT RULE, "WRITTEN, OR A RED WORD AT ITS SPOT", driven
  from the counters that already exist and the existing spot writers (`_dropped_head_spot_xml`, `_red_words_markup`,
  `_attach_dropped_head_spots`): closes C, E and the boxed part of D -- fermatas 23 | 0, articulations about 16 | 18 (the 9
  Brahms accents), hairpins 2 | 11, ornaments 5 | 2, dots about 61 | 42, accidentals with no row about 68 | 14, repeat dot,
  fingering, caesura, ottava. (2) feed `unread_mark` from the page claim map's leftovers instead of the OFF component rows
  (closes A). (3) the unclaimed kinds claim their own ink: barline connectors, stems, beams and flags at GATHER, dots,
  articulations and fermatas by ink (2.378-scale). (4) owners ask the neighbouring staff by ink before abstaining (the 9
  accents come out PLAIN rather than red). Plus: every GATHER early return files a reason row (2.638 is the first).
- WHAT MUST NOT BE MARKED, and how the record knows: a box whose ink a WRITTEN mark already holds (twins, duplicates, key
  slots, meter digits). The guard is "its claimant was WRITTEN", not "it was claimed": a head claimed inside a whole rest
  that was never written is itself a loss.
- DISCLOSED by the audit: it used `pkill -f` once on its own waiting script (the pattern matched only that script).
- NOT VERIFIED: "lost here" is co-location only; Half B is the audit's own pixel partition; the GATHER filters and discarded
  returns were read, not counted; the arpeggiato boxes are unidentified; the sub-agents' sites not named above and the
  no-writer list were not checked by the audit agent; no dry run of any change; the carried Litolff truth.

## 2.637, round 3: ties and slurs judged by ink -- the third dry run finds a rule that stays at 0 (2026-12-24 14:15-15:15; the same Opus lane agent, branch `lane-2.637` 6903de3ff; scripts `l2637/variants.py`, `gain.py`, `gainsum.py`, `heights4.py` and tables `r3_variants_tip.txt`, `r3_gain_summary.txt`, `r3_gain_full.txt` on that branch; nothing under `tools/` changed; NOT looked at by the manager): THE RULE "V2n" HOLDS 0 RIGHT -> WRONG AND 0 UNWRITTEN -> WRONG PLAIN ON BOTH PUBLISHERS -- THE HEADS' OWN INK DECIDES, THE CURVE IS ASKED ONLY FOR A TROUBLED HEAD, AND A CURVE THE BINDER LEAVES UNBOUND TODAY IS WRITTEN BLUE, NEVER PLAIN. BUILD DISPATCHED (a fresh agent, switch OFF)
- CAUSE AND LESSON (the lane's): round 2 always asked the curve, whose end heights are noisy; the heads' ink alone is right
  almost everywhere a plain place is read (its one failure a head boxed twice, Bassoon 243). The larger risk showed only on
  the GAIN side: the binder leaves some curves unbound today because the evidence conflicts (most often one note read at the
  wrong place), and any "decide from ink" rule would write those plain and wrong (his tie C4-C4 read C4-B3 and written a
  plain slur). A gate run only on the arcs that are right today cannot see the new wrongs a rule writes where today's file
  writes nothing: the gain side is part of the gate.
- THE GATE ON RIGHT ARCS (decided right / blue / silent / decided wrong): V1 heads' ink alone -- Litolff ties 341 / 0 / 44 / 1,
  slurs 60 / 0 / 14 / 0, Brahms ties 153 / 0 / 8 / 0, slurs 76 / 0 / 10 / 0. V2 = V2n, the curve asked only in the trouble
  class -- Litolff ties 318 / 24 / 44 / 0, slurs 53 / 7 / 14 / 0, Brahms as V1. V3 (round 2) -- 285 / 57 / 44 / 0, 38 / 22 /
  14 / 0, 143 / 10 / 8 / 0, 51 / 25 / 10 / 0.
- THE TROUBLE CLASS: an end's head box overlaps another head's box by at least a third (a box test that only says WHEN to
  ask the curve, never the answer), or the ink reader left the place between two readings (ink). Right Litolff ties: 133
  overlapping, 166 clear, 87 touching only; Brahms 1, 148, 12. The ink-touch version also holds at 0 and costs 4 more blue.
- THE GAIN SIDE against today's file, silent arcs blue (Litolff ; Brahms): V2n -- wrong -> right ties 5 slurs 2 ; 1 / 0;
  wrong -> blue 9 / 1 ; 0; unwritten -> right 0 / 2 ; 0 / 2; unwritten -> blue 4 / 8 ; 1 / 3; UNWRITTEN -> WRONG PLAIN 0 ; 0;
  right -> blue 31 by the trouble class plus 58 silent ; 0 plus 18; right -> wrong 0 ; 0; curves nowhere in today's file ->
  blue 76 ; 24. V1 and V2 write 24 ; 10 new wrong plain arcs and V3 15 ; 9 -- all on curves the binder refuses today.
- SILENT ARCS (no plain place read, or no ink ends: 58 Litolff, 18 Brahms right arcs): (a) blue -- all 76 turn blue and 8
  Litolff ties wrong today become blue; (b) the curve alone where it is clear decides none (no safe bound for a tie); (c)
  today's answer kept -- no right arc turns blue, the 8 wrong ties stay unmarked, and the answer is named "box".
- A BETTER END HEIGHT (the curve's ink a quarter of the way in from each note) separates WORSE: slurs flatten too. Dropped.
- THE C6-C6 PAIR (p1 Violin I 43, his slur over two C6s): V1 and V2 would write a plain tie; V2n keeps it blue because the
  binder refuses it today; its ends stand 1.4 lines-or-spaces apart.
- THE MANAGER'S DECISIONS: build V2n, switch OFF, by a FRESH agent. Silent arcs are built BLUE -- treatment (a) -- under
  Sean's standing rules (nothing uncertain written unmarked; a fix that still answers from a box is not finished); the cost
  (76 right arcs blue on his pages, with 8 wrong ties made visible) goes to him WITH THE LANE'S RESULT at landing, not as a
  question now. NOT COUNTED YET and the build's first job: of the 76 | 24 curves that would newly be drawn blue, how many
  are real ties or slurs on the page and how many are other ink (a hairpin's edge was traced as an arc on Novello).
- NOT VERIFIED: the gain side matches his arcs to traced curves by our own notes' cells and onsets; "nowhere" assumes the
  binder's status equals presence in the file; only named cases were looked at on the page; Novello not re-run; a chord
  can appear twice in the gain table.

## 2.638, round 1: a sign whose own ink can be read goes with its note, and the note is blue (2026-12-24 13:25-17:10; Opus lane agent, isolated worktree, branch `lane-2.638` c56b5b572 -- only ROADMAP changed after the fast-tier head db609e01c; STAGED, GATHER files + ADJUDICATE narrows + EXPORT writes; switch `OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE` built OFF; the manager compared the lane's saved files in `l2638/arms/` and `l2638/fresh/` and scored its nine compare files; crops NOT looked at by the manager): BUILT AND CLEAN ON WHAT IS READ SO FAR -- 6 WRONG PLAIN NOTES ON HIS PAGES TURN BLUE WITH HIS ANSWER AS ONE OF THE TWO READINGS (Litolff 5, Brahms 1), 0 RIGHT NOTES TURN BLUE, NOTHING RIGHT -> WRONG. TWO OF THE FOUR FRESH PAGE READS WERE STILL RUNNING WHEN THIS WAS FILED; THE LANDING WAITS FOR THEM
- CAUSE (the lane's): where the family reader names no kind, GATHER files nothing for the sign; where the owner reader sees
  a sign and abstains (`ambiguous_height`, `one_ink_absorbed`), no note's evidence records it, so EXPORT writes the note in
  the key, plain. Two readers can each see the sign and still leave it unaccounted.
- PROCESS LESSON (the lane's): the dry run must use the pipeline's own raster as well as its readers -- on the cell's own
  staff-erased raster Oboes 21 is lost (one ink body, "more than two stems") and Clarinets 18 drops out ("flat too small"),
  so Probe CE's 7 | 1 became 5 | 0 on Litolff; Brahms 1 | 0 as CE had it.
- THE RULE: a sharp, flat or natural whose own ink we can read goes with the note of its own bar that stands level with it,
  just after it; where that note is written without the sign it is a guess, blue, carrying both readings; the pitch is never
  moved. NEVERS: ink that does not read as a sign (a rest, a stem) is never a sign; the reader's silence is never taken as
  "not a sign"; never another staff's note; never a note the sign agrees with or one another sign is tied to; never a place
  halved off a box; never every head the box spans. Numbers beside the rule, in staff spaces: one sign is 1.3 tall or more
  and 1.4 wide or less; level = within half a line-or-space; just after = the existing reach of 1.75.
- INK OR BOX: the sign's kind ink; its line or space ink (counted on the five lines at its own x); which note -- the
  ink-read place and the reach from the ink's right edge; the note's place its ledger place or its ink place where filed.
  STILL BOX: the heads' left-right extents used in the reach test.
- WHAT MOVED ON HIS PAGES (plain -> blue, his answer one of the two readings): Brahms p4 Bassoon 64 C3 (his C#3); Litolff p3
  Clarinet 101 Bb4 (B4); p7 Violin 218 C4 (C#4) and Oboe 231 Ab4 (A4); p8 Bassoon 263 Bb3 (B3); p9 Viola 298 F4 (F#4).
  Nothing on Brahms p1, Litolff p1, p2, p5. Three notes already wrong and blue now also carry his answer (Clarinet 223,
  Violin 229, Oboe 94). Off his pages, not checked: Brahms p0 bar 5 Bb5 turns blue.
- THE MANAGER'S CHECKS: switch unset against main on re-adjudications of the four saved gathers -- written file and verdicts
  identical on all four; switch on against unset -- 6, 6, 19 and 12 changed lines (f013, f0259, f078, br014), the notes
  named above; the manager's scoring of the nine compare files: nothing right -> wrong on any page; the judged output is
  the same in both arms on the fresh Litolff pp 0, 1, 3 and fresh Brahms reads (it differs only in its header line); fresh
  on against fresh unset differs by renumbered observation ids. Fast tier, switch ON, head db609e01c: 14,915 passed, 0
  failed. The accidental set with the switch unset: 404 passed.
- CONTROLS: 33 tests from real pixels and rows; each guard taken out fails tests (a sharp, flat or natural only: 8,
  including three real rests and the Clarinets 18 column; one note one sign: 4; nearest note only: 1; level: 2; halving the
  box: 4; agrees with the written note: 2; already tied: 1). Two controls cannot fail (silence is not a no; another staff's
  sign) -- named as such.
- OUT OF REACH, unchanged, for the loss ledger: Oboes 21; the fused columns (Clarinets 18, Violin 170, Bassoon 285, 221,
  261, Clarinet 302); signs whose ink reads no kind (Litolff 28 + 64, Brahms 9 + 11); signs that read a kind with no note
  level just after (Litolff 10 + 2, Brahms 1).
- NOT VERIFIED when filed: the fresh reads of Litolff pp 0, 2, 5, 9 and 0, 7, 8 and the real unset Brahms gather (the disk
  fell to 25 GB from other lanes' old files; the manager cleared 31 GB and the lane restarted them at 17:10) -- those pages
  rest on re-adjudications of the 12-22 gathers until then; Novello not run; merging onto main conflicts at the places
  2.636 also added to (`head_place_ink.py` readers list, flags doc, data-flow, ROADMAP).

## 2.637, the build: ties and slurs judged by ink (2026-12-24 15:20-18:25; a fresh Opus agent, isolated worktree, branch `lane-2.637-build` 7bbe2bd9c; STAGED ADJUDICATE with a guess written at EXPORT; switch `OMR_TIE_OR_SLUR_JUDGED_BY_INK` built OFF; the manager read the lane's nine score files `l2637b/dev/sc7/` and compared its unset arm with main; sheets NOT looked at by the manager): BUILT, 0 RIGHT -> WRONG AND 0 UNWRITTEN -> WRONG PLAIN ON HIS 9 PAGES, SWITCH UNSET = MAIN -- BUT THE GAIN IS SMALL AND THE COST IS REAL: 4 COME RIGHT (2 ties, 2 slurs, all Litolff p9), ABOUT 12 WRONG ONES TURN FROM PLAIN TO BLUE, AND 64 ARCS IN ALL TURN BLUE, MOST OF THEM RIGHT TODAY. NOT LANDED; THE CHOICE GOES TO SEAN WITH THE SPLIT
- CAUSE (the lane's): most of what the ink rule could not settle came from two blind spots in how a curve's end finds its
  note's ink -- a slur printed on the stem side ends at the stem's TIP, not at the head; and one printed head boxed twice
  (each box holding half its ink), or a unison, made the end look ambiguous. Fixing both cut the "no ink end" blues from 37
  to 21 on Litolff pp 2, 5, 9 and from 28 to 15 on Brahms.
- PROCESS LESSON (the lane's): a "mark it blue" decision has to keep what the mark carries into the next bar. The first
  build withdrew the blue runs and drew only the seen curve; that silently dropped real ties and with them the accidental a
  tie carries over the barline (his B4 came out Bb4 on pp 3, 5, 9, nothing marked). So blue is written GUESSED: the run
  keeps today's kind, drawn blue, both kinds as candidates. Measure what a marking decision does to the NOTES, not only to
  the arcs.
- ROUND 3's "76 | 24 CURVES NEWLY DRAWN BLUE" WAS WRONG: it took "the binder left it unbound" for "absent from the file".
  Of them 30 | 19 are already written plain by the old path, 15 | 4 are already blue seen curves, 13 | 0 already red
  "kind unread", 1 | 0 beside another arc; only 17 | 1 are in no mark at all. Under "an unbound curve is never asked" the
  build draws none of them. Round 3's other figures reproduced on today's tree.
- THE RULE AS BUILT: a curve's end belongs to the note whose own ink it reaches -- the head, or for a slur on the stem side
  the stem's tip (never for a tie; never by a box's centre, edge or overlap); a head's place is its ledger lines, then the
  half note's stem, then the first look agreeing with its box (never the raw ink row); one place at both ends, neighbours,
  same accidental: a tie, otherwise a slur; the curve is asked only for a head in trouble; where the ink cannot say, the arc
  is written blue with today's kind, never plain and never withdrawn; an unbound curve is never asked. STILL BOX: the
  trouble test (a box overlapping another head's box by a third -- it only says when to ask); the cut of a head fused to the
  curve's own stroke; the staff lines are staff-wide here, not local.
- WHAT MOVED ON HIS PAGES (ON against unset, the lane's table: kept / blue by a troubled head / blue because the ink is
  silent): Litolff p1 54 / 2 / 8; p3 78 / 2 / 7; p2 88 / 1 / 7; p5 44 / 2 / 3; p9 85 / 3 / 12 and 2 slurs turned ties; p7 40 /
  0 / 1; p8 50 / 0 / 2; Brahms p1 162 / 0 / 12; p4 86 / 0 / 2. In all 10 blue by trouble, 54 by silence.
- THE MANAGER'S READING OF THE SCORE FILES: every page "nothing moved" except Litolff p9 (tie wrong -> right 2, slur wrong ->
  right 2); wrong items whose flag turns plain -> blue: Litolff slur 9 and tie 2, Brahms slur 1; wrong and still plain
  after: Litolff ties 35 and slurs 14, Brahms 13 and 14 (out of this rule's reach: no traced curve, a line's end, a
  misread note). The f078 written file with the switch unset is identical to main's.
- CONTROLS: 27 real judged runs in the fixture, 72 tests; each guard fails when removed (head levels, the trouble test, the
  stem end, the same-place rule, rule 5). Not caught by mutation: the overlap threshold inside the trouble test.
- TESTS: the arc set passes unset (993) and ON; the whole fast tier ON gave 14,959 passed / 8 failed, all registry checks,
  fixed and re-run as files (200 passed) -- THE WHOLE TIER WAS NOT RE-RUN ON THE FINAL HEAD (asked for in a closing round).
  Judged tiles identical in both arms. Novello: 2 arcs turn blue, one a real slur (a cost).
- A SHEET LOOK BY THE LANE of 50 newly blue arcs: 46 real printed arcs, 1 a beam traced as a curve (Brahms p1 Flute 18,
  red in both arms -- the build now keeps the red over the blue), 3 unsettled.
- OUT OF REACH, for the loss ledger: an end truly between two neighbouring heads on short arcs over quick notes; a head
  whose ledger lines were not read; the 30 | 19 old-path plain arcs on unbound runs (retiring that fallback is a separate
  decision); which of a unison's two heads owns the end.
- NOT VERIFIED: the right / wrong split of the 64 blue arcs by reason (asked for); the whole fast tier on the final head;
  Litolff judged tiles barely match full-size records; 3 sheet tiles.

## 2.637, the build's closing round: the 64 blue arcs split by reason and by his page (2026-12-24 18:30-19:05; the same build agent, counted from its saved files `l2637b/dev/on7` against `dev/un6` with the bar-truth scorer, nothing re-adjudicated; branch `lane-2.637-build` 7bbe2bd9c unchanged; not checked further by the manager): OF THE 64 ARCS TURNED PLAIN -> BLUE ON HIS 9 PAGES, 47 ARE RIGHT TODAY (THE COST) AND 10 ARE WRONG TODAY AND NOW VISIBLE; THE WHOLE FAST TIER PASSES ON THE FINAL HEAD
- BY REASON (right today / wrong now visible / other). Litolff: a troubled head and the curve disagreed 10 = 8 / 1 / 1 his
  page cannot say; silent, no ink end 25 = 20 / 5 / 0; silent, no plain place 15 = 10 / 3 / 2 wrong but already blue (Horn
  102, Trumpet 102). Brahms: trouble 0; no ink end 13 = 9 / 1 / 3 cannot say; no plain place 1, not placed against his
  page (Violin 8).
- THE WRONG ONES NOW VISIBLE (today's file -> blue): Litolff p1 Violin I 42 (slur ends a note late); p2 Flutes 54, p3 Oboe
  102, p9 Oboe 298, p9 Flute 288 (an extra slur into the next bar); p3 Horn 89 (an extra slur, the one found by a
  troubled head); p3 Clarinet 101 (slur starts half a beat late); p8 Timpani 251 (a slur where he has a tie on G2); p9
  Violin 286 (slur ends a note late); Brahms p1 Horn 8 (slur starts half a beat late). The manager's "2 Litolff ties" were
  notes that went blue, not arcs (Timpani 251 scored on the tie side; Oboe 293, where no tie is written).
- THE ALTERNATIVE, the silent branch keeping today's answer (`SILENT_IS_BLUE` off; DERIVED from the saved runs, not
  re-run): blue that remains Litolff 10, all by trouble = right 8, wrong 1 (Horn 89), cannot say 1; Brahms 0. Nine wrong
  arcs go back to plain. The 4 wrong -> right on p9 (Trumpet 297 and 298, slur -> tie by the tie rule) still come right.
- THE THREE UNSETTLED TILES: Brahms p1 Flute 8 and Viola 8 are real ties, right today, now blue (a cost); Timpani 251 is a
  real arc whose kind is wrong today, now blue.
- FAST TIER, switch ON, head 7bbe2bd9c: 14,967 passed, 15 skipped, 6 xfailed, 0 failed.
- NOT VERIFIED: a blue run is matched to his answer by bar and kind (two arcs of one kind in a bar can be confused); the
  alternative's table is derived, not a re-run.

## Probe CG: one printed notehead boxed twice, or two heads whose boxes overlap (2026-12-24 18:41-18:56; Opus, read-only, fifteen minutes; STAGED; scored on lane 2.637's switch-off arm `l2637b/dev/un6` (= main) with the bar-truth scorers; about 110 pair crops looked at by the probe; the manager looked at its sheet `probe-CG/crops/two_grouped.png` (50 pairs: Litolff's hollow heads are black ovals with a thin slanted slit, fused where they stack); files `probe-CG/` in the manager's scratchpad: `pairs.json`, `joined.json`, `items.un6.json`, `bad_one.json`, `crops/`): NOT A LANE -- THE TWO BOXES ARE NOT THE PROBLEM. EVERY STAGE ALREADY WORKS ON THE GROUP THAT GATHER BUILDS FROM THE HEADS' INK (2.290's `page_heads` / `mark_group`), AND WHERE THAT GROUPING IS RIGHT THE HEAD COMES OUT RIGHT ALMOST EVERY TIME. THE LOSSES ARE THE GROUPING ITSELF FAILING BOTH WAYS: 3 TWINS LEFT APART (AN EXTRA NOTE) AND 6 PAIRS OF REAL HEADS JOINED AS ONE (ONE NOTE WRITTEN BETWEEN THEM). Litolff 3 + 6, Brahms 0
- PROCESS LESSON (the probe's): before counting "two boxes on one head" with your own ink rule, score the pairs against his
  page first. Its own ink sort was wrong on about one pair in eight, every one a Litolff chord head; run alone it would have
  opened a lane on 21 chords that are already right.
- THE COUNT (two noteheads on one staff whose boxes overlap or come within 0.15 of a staff space): Litolff 7 pages 1,159
  pairs -- by the probe's ink sort one head 420, two heads 612, no head ink 27; honestly about 350-400 one-head pairs, mostly
  hollow half notes. Brahms pp 1, 4: 251 pairs, of which 104 are slivers with no head ink and 22 false whole-note boxes (all
  refused, never written); real one-head pairs about 12, two heads about 120. Novello not looked at.
- WHAT EACH STAGE DOES WITH A ONE-HEAD PAIR: GATHER's 2.290 joins it into one group in 287 of 400 Litolff pairs and 33 of 38
  Brahms; ADJUDICATE works per box (a twin box can carry its own ink place: Bassoon 243 reads 3 against the writing box's
  [3, 2]; Bassoons 36's box narrowed to [-1, 0]); EXPORT writes once per group (`mark_group_duplicate`).
- OUTCOMES, one-head pairs: grouped by GATHER (Litolff) 259 right, 15 wrong -- every one checked a missing or wrong accidental
  or another staff's head, not the twin; left apart (Litolff) 89 right, 8 wrong notes mostly by accidental; Brahms 11
  right, 1 extra (timing, not the twin).
- THE NINE LOSSES THIS SITUATION CAUSES (each looked at by the probe in a large crop). A TWIN WRITTEN AS AN EXTRA NOTE (the
  boxes were not grouped): Litolff p9 Oboe 298 (F#5 written F5 plus an extra Eb5), p7 Violin 220 (C#4 plus an extra C4), p7
  Flute 241 (Ab6 plus an extra G6). TWO HEADS GROUPED AS ONE (written once, between them or one off): p1 Flutes 45, p2
  Flutes 54, p9 Flute 288 (C6 and Eb6 written D6); p8 Flute 250 (a second F6 / G6 either side of the stem, written Ab6); p7
  Horn 234 (D5 and F5 written E5); p9 Viola 293 (D3 and F3 written Eb3). Brahms Flute 11 is a false box on beam ink (its
  notes are right; the cost is a slur end).
- THE RULE A MUSICIAN WOULD GIVE: one oval of ink the size of one of the page's own heads is one head -- one note, its place
  read once from the whole oval; never join two ovals: two heads a second apart either side of the stem, or a third apart
  stacked, are two notes even where the ink touches. The boundary: a hollow head with twin boxes against two hollow heads a
  second or third apart fused in Litolff ink -- body height decides (one head's height against about one and a half or two).
- THE DRY RUN DOES NOT HOLD: joining what 2.290 left apart fixes the 3 extras and breaks about 21 right chords without a
  stem test; splitting what 2.290 joined would reach the 6 but needs a count of heads inside one lump of ink, which neither
  this sort nor the one-head-or-several reader (2.631 rounds 3-8) can do reliably on Litolff hollow heads.
- FOR LANE 2.637: the 133 right ties on overlapping boxes are pitch-right already; what troubles them is a twin box's OWN
  ink place disagreeing with the box that wrote the note. Reading the place only from the box that wrote the note, or from
  the whole group, would clear the 4 "between two readings" and 1 "two places" cases -- a fix to that lane's accessor, not a
  new lane.
- BACK TO THE LOSS LEDGER: the 6 merged chords with the one-head-or-several reader (parked, read-only by Sean's word); the
  3 extras with 2.290's join test.
- NOT VERIFIED: the carried Litolff truth; the ink sort errs both ways (about 13% on the sheets looked at); "accidental,
  not twin" is the probe's reading; pairs are not heads (three boxes make three pairs); no ADJUDICATE verdicts were read
  (its re-adjudication never got the lock); Novello.

## Probe CI: stacked or unread signs, and dynamics with a wrong letter set (2026-12-24 18:41-18:57; Opus, read-only, fifteen minutes; STAGED; no re-adjudication; all 125 out-of-reach sign boxes and all 92 wrong or unread dynamic rows looked at by the probe on crops; NOT looked at by the manager; files `probe-CI/` in the manager's scratchpad: `q1_signs.json`, `q1_losses.json`, `q1_holedry.json`, `q1/`, `q2/q2_rows.json`, `q2/q2_trace.json`, `q2/sdry.json`, `q2/sheet_*.png`): NEITHER IS A LANE YET. MOST OF LANE 2.638's "NO KIND" SIGNS ARE NOT SIGNS AT ALL (stem tips, eighth rests, barlines); ONLY 13 LITOLFF NOTES AND 0 BRAHMS ARE LOST BESIDE THEM. THE DYNAMICS' FIRST WRONG STEP IS THE DETECTOR'S LETTER BOXES, NOT THE SPELLING
- PROCESS LESSON (the probe's): a reader's leftover count is a count of BOXES, not of losses. Start from the lost note and
  walk to the sign, never the other way.
- Q1, WHAT THE 125 OUT-OF-REACH BOXES ARE (Litolff | Brahms): stem tips and ledger-and-stem scraps under one sign tall
  57 | 8; eighth rests boxed as double sharps 12 | 4; barlines or stems 5 | 4; eighth flags or letters of pp / cresc. 2 | 3;
  key-signature flats read but not filed as key 9 | 0; real signs whose note is right 4 | 2; BESIDE A LOST NOTE 15 | 0.
  (2.638's "28 + 64" = signs whose height was never read + signs with no note in reach, both reading no kind.)
- Q1, THE 13 LOST LITOLFF NOTES BY FIRST CAUSE: FUSED COLUMNS 8 (two or three signs in a column are one body of ink and the
  stroke reader cannot pair each sign's uprights: Clarinets 18, Violin 170, Bassoon 221, Bassoon 261 x2, Bassoon 285,
  Clarinet 302, Bassoon 157) plus Oboes 21 (its sign refused as claimed by a page mark); a sign cut by a curve (Clarinet
  296); a flat cut by the bar's strip edge (Bassoon 211: the upright at the cell's x = 0, the box height filed wrong); a
  single sharp at a ledger line (Violin 218, already 2.638's); two that are heads one line or space off, not sign losses
  (Violin I 43, Flute 229).
- Q1, LARGER AND BACK TO THE LEDGER: of Litolff's accidental-only losses on these pages 32 | 4 have NO SIGN BOX NEAR THEM
  AT ALL -- many are runs of bars (Oboe 90-92, Clarinet 297-299, Bassoons 50-55), so they look like carries and ties;
  12 | 2 are wrong although their sign is tied; 6 | 0 are tied through a twin box.
- Q1, WHAT IS NEW: A SIGN READ BY ITS OPEN MIDDLE (the open square of a sharp or natural, a flat's bowl, which survive in
  some fused columns). Control on the 779 signs tied today: the middle is level with its own note 229 | 260, with another
  note 2 | 3, no hole found 153 | 93; kind by which uprights run past the middle matches 181 of 247 | 222 of 255, wrong
  0 | 1. Dry run on every unplaced sign: reads 3 new beyond 2.638 with his answer (Violin 170, Bassoon 211, Bassoon 261
  B3), 1 more made visible (Bassoon 285); changes 0; invents 0 (no rest, stem tip or barline has a middle); Brahms nothing
  new. SIZE 3-4, Litolff only: NOT A LANE ALONE; a second ink reading for 2.638's own reader if wanted. The columns whose
  middles are filled stay on the ledger.
- Q2, THE COUNT (fresh unset files): Litolff 46 wrong (15 extras), 14 unread, 298 right; Brahms 19 wrong (13 extras), 13
  unread, 91 right. By FIRST WRONG STEP (letter-set losses 45 | 19): G1 THE s NEVER BOXED -- one box over s and f -- 18 | 2,
  ten of them one ink situation: sf printed INSIDE the Flute staff's lines (p1 bars 39-43, p9 bars 283-287); G2 A LETTER
  BOXED TWICE counted as one more letter 12 | 2 (ff -> fff at p3 bar 94 on five staves; pp -> ppp; ff -> ffff); G3 a letter
  dropped as a twin 2 | 2; G4 other ink boxed as a letter 4 | 5 (stems; the u of piu read as m); G5 the word reader doubled
  a p 2 | 0 ("Pp dolce"); G6 a letter misnamed 3 | 1; G7 letters right, staff wrong or two staves' dynamics joined 4 | 7.
  Extras 15 | 13: on Litolff mostly word letters boxed as dynamics (the p or m of sempre x8, dimin., cresc.).
- Q2, TRUTH OR SCORER FAULTS SET APART: Brahms "piu f" x5 (the truth makes it one dynamic; piu is a word); a written ffff
  scored as nothing read (Flute 296, Oboe 241); the p7 seam rows.
- Q2, THE DRY RUNS: G1 by ink mass where the s stands reads 12 of 16 lost and turns 10 of 67 right lone f into sf -- FAILS;
  G2 counting letters by ink bodies reads 9 and disagrees on 8 | 2 right -- FAILS. Missing tool: a letter reader by shape
  that works across staff lines (Probe BO stopped at the same place). A FLAG ONLY -- a dynamic read with a tripled letter
  is written blue with one letter fewer as its other reading -- makes 6 | 2 visible with his answer and 3 | 0 more visible,
  changes 0 (no triple is printed on any of the 9 truth pages): passes, but it is a mark, not a reading.
- NOT VERIFIED: the hole cuts are the probe's own, measured on tied signs; head places from Probe CE's line finder; truth
  joins by bar and written pitch; the dynamic verdicts are from the audit's run and the files from the un6 tree (they
  differ on Violin I 63 and Horn 274); the carried Litolff truth; Novello not looked at; every page look is the probe's.

## Probe CF: the ties and slurs still wrong and written plain, each traced to its first cause (2026-12-24 18:41-18:59; Opus, read-only, eighteen minutes; STAGED; on lane 2.637's ON arm `l2637b/dev/on7` and its score files `sc7/`; no re-adjudication; all 57 cases not at a page end looked at by the probe on crops, 3 of the 19 page-end ties; NOT looked at by the manager; files `probe-CF/` in the manager's scratchpad: `trace.json`, `causes.json` (its Oboe 89 row is filed under B there; on the page it is N4), `table.py`, `both.py`, `dry.py`, `crops/sheet_00..18.png`): OF 76 WRONG OR UNREAD TIE AND SLUR ROWS, 27 ARE NOT LOSSES IN THE READING, 23 ARE NOTEHEAD OR SIGN LOSSES, AND 26 ARE ARC LOSSES IN 8 INK SITUATIONS. ROUND 1 FOUND NO RULE FOR THE ARC GROUP (its largest, 8, reads 2); SENT BACK FOR ROUND 2 ON SEAN'S WORD
- PROCESS LESSON (the probe's): the score files count a tie at the last bar of a page whose next page is not in the test
  file as a tie loss, and a tie whose two written notes differ in pitch as a tie loss when the fault is in the head. Sort
  both out before the arc ledger ranks anything; otherwise the arc count is about 2.9 times its true size (76 against 26).
- SET APART, 27: TEST FILE 19 -- a tie running to the right edge of the page and the next page is not in the record (the
  binder abstains: Litolff p1 bar 48 x5, p3 bar 112 x4; Brahms p1 bar 22 x2, p4 bar 78 x8); THE PRINT AGREES WITH OUR FILE
  7 (Brahms p1 Viola 18 and Violin 18: an inner and an outer arc printed, his truth holds one; p1 Bassoon 18; p4 Oboe 73;
  p4 Contrabass 72; Litolff p8 Bassoon 260 x2, carried truth); A CONVENTION WE DO NOT HAVE 1 (Litolff p5 Flute 168: a
  three-note chord printed with two ties, one above and one below; his truth has the middle note tied).
- NOTE OR SIGN CAUSES, 23 (Sean 12-22: then it is a notehead issue): N1 THE TIE'S FAR HEAD READ A LINE OR SPACE OFF 12,
  all Litolff (p2 Flutes 53, Bassoons 79, Viola 65; p3 Oboe 102, Bassoon 88, Horn 103; p5 Violin 156, Clarinet 158, Horn
  168; p9 Bassoon 297 -- some counted as a tie and again as an extra slur); N2 rhythm, the note at the wrong time or
  length 5, all Brahms (p1 Bassoon 12 x2, Flute 11; p4 Viola 63, Contrabass 78); N3 one head boxed twice and both written
  2 (p2 Flutes 52, p9 Bassoon 296); N4 accidental wrong at the tied note 2 (p2 Bassoons 81, p3 Oboe 89); N5 head place
  only guessed 1 (p2 Horns 53); S1 a flat before a second not given to its note 1 (p3 Clarinet 94).
- ARC CAUSES, 26 (Litolff | Brahms): A1 GATHER, the tie not traced where it crosses the barline through staff or ledger
  lines 8 | 0 (p2 Horns 62, p3 Flute 94, p3 Horn 101, p7 Violin 231, p7 Viola 231, p8 Flute 251, p8 Bassoon 251, p9 Flute
  294; mostly the lower tie of a two-note chord); A2 tie ink run into a dynamic and boxed as a trill 1 | 0 (p3 Cello 94);
  A3 touching arcs traced as one, or one slur in pieces 0 | 4 (p1 Oboe 8, p4 Bassoon 71); B the binder's same-place test
  refuses 2 | 0 (p1 Flutes 44 on a twin box; p3 Horn 101 box and ink disagree); C1 the end given to the neighbouring note
  2 | 2 (p2 Violin I 81, p5 Violin 150; Brahms p1 Violin 8, Clarinet 10); C2 the end given to the neighbouring staff's
  head 1 | 1 (p7 Violin 231 A3; Brahms p1 Bassoon 14); D a beam boxed as an arc and written plain by the old box path
  (`system_arc`) 3 | 0 (p5 Violin 148, 160; p9 Cello 283); E a tie across a line break written as a slur 2 | 0 (p5 Violin
  157, one arc counted twice).
- A1 BOTH WAYS: ties crossing a barline, traced and right: Litolff 363 (108 lying in the staff lines), Brahms 80 (17);
  lost 8 | 0; a two-tie chord column read right 109 | 22. About 45 right for each loss; nothing in the ink itself
  (crossing the barline, being a second tie) separates lost from right.
- A1 RULE TRIED (two arc pieces meeting end to end at a barline at one height are one curve): reads 2 (p8 Flute 251, p8
  Bassoon 251), changes 0, invents 0 -- it does not reach the other six (nothing boxed at all, boxed on one side only, or
  cut with each piece bound to its own head).
- ROUND 2 (dispatched 19:00 by the machine clock, same agent, read-only): (1) N1 -- the tie's own curve says its two heads
  stand at one place where we wrote two: both ways against right ties and right two-note slurs over a second; (2) D -- an
  arc box lying on a beam's ink, against every arc the old box path writes; (3) A1 -- follow the ink through the barline
  where the tracer stopped, against the 363 | 80 right; (4) C1 + C2 -- an arc's end belongs to the head its ink reaches;
  and one sheet for Sean of the 7 "print agrees" rows and the three-note chord.
- NOT VERIFIED: "lying in the staff lines" uses a saved field the probe did not check; the carried Litolff truth; no ink
  centre measured for A1; D not dry-run; the N1 heads read from the written file and crops, not traced to their reader.

## Probe CH: the barline's ink between the staves claims itself, and "something unread here" on what is left (2026-12-24 18:41-19:04; Opus, read-only, twenty-three minutes; STAGED; saved records and rasters only, nothing re-adjudicated; the probe looked at 64 connector tiles, 3 whole systems, all 337 + 99 non-fringe leftover pieces, 30 fringes, 30 Novello pieces; the manager looked at its sheet `probe-CH/crops/conn_lone.png` (32 broken-line claims: every green piece lies on barline ink, the breaks at words left unclaimed); files `probe-CH/` in the manager's scratchpad: `ch.py`, `tally*.py`, `codes_fs.txt`, `codes_bra.txt`, `ch_<pub>_p<N>.json`, `crops/`): THE BARLINE CONNECTORS ARE A LANE -- THEY CLAIM 84% | 70% OF ALL UNCLAIMED INK WITH NO WRONG CLAIM SEEN. "SOMETHING UNREAD HERE" IS NOT YET: UNDER THREE GUARDS IT REACHES 16 | 6 REAL SYMBOLS AND STILL MARKS 41 | 5 OF HIS CLEAN BARS, AND EVERY FALSE ALARM IS A MARK THE FILE ALREADY WRITES WHOSE READER DID NOT CLAIM ALL ITS INK. SENT BACK FOR ROUND 2 ON THE FOUR CLAIM GAPS
- CAUSE: most unclaimed ink is unclaimed because nobody is assigned to it. `gather.gather_barline_claim` claims a box one
  staff tall on each staff, so the barline's ink between staves, and the half line above and below the box ends, belongs
  to no one. What is left after that is mostly readers claiming a box narrower than their mark's ink (heads, words, a
  barline on a staff) or claiming no ink at all (ledger lines, the whole rest the bar writes by inference, some system-end
  lines).
- PROCESS LESSON (the probe's): an "unread here" signal measures the CLAIM MAP, not the reading. Test the claims first, then
  the signal; count each false alarm under the claim gap that caused it.
- THE STAFF-LINE MASK IMPROVED (the audit's left residue): the five recorded line heights slid together chunk by chunk so
  the mask follows the printed lines (Litolff p3 Violin I: printed lines about 14 px below the recorded ones, seen at two
  places); the system's widest extent used (p3 Horns' recorded extent starts at 827, the lines at about 566); thickness
  measured locally. Unclaimed ink is then 13.0% | 7.6% of non-staff ink (the audit: 13.4% | 8.6%).
- PART 1, THE RULE: a barline is one vertical line of ink through the staves it joins; where a barline is read on both of
  two neighbouring staves at one place, its ink across the gap is the barline's -- including the pieces of a line broken
  for a word and the half line and overshoot at its box ends. The INK is read, not the box: only columns inked across the
  gap are claimed. Never a block wider than a barline; never across a gap where no ink runs; never a stem; never a brace
  or bracket.
- PART 1, PER PAGE (unclaimed px before -> claimed by connectors + box-end caps -> left): Litolff p1 450,234 -> 351,385 +
  28,484 -> 70,365; p2 374,455 -> 303,057 + 18,386 -> 53,012; p3 357,357 -> 282,471 + 24,965 -> 49,921; p5 358,087 ->
  265,310 + 20,473 -> 72,304; p7 495,735 -> 405,449 + 31,184 -> 59,102; p8 352,178 -> 273,902 + 21,469 -> 56,807; p9
  408,560 -> 324,570 + 24,029 -> 59,961; Brahms p1 239,302 -> 135,258 + 8,788 -> 95,256; p4 264,830 -> 196,807 + 11,813 ->
  56,210. What is left falls to 2.0% | 2.3% of the non-staff ink. Bands 1,817 | 417 (3 where the barline was read on one
  staff only). WRONG CLAIMS 0 SEEN. Not reached: connectors where the barline reader missed the barline on one staff.
  Novello (the probe's look only): 15.7% unclaimed, connectors take 79%, 3.3% left.
- PART 2, THE LEFTOVERS (pieces at least half this page's own dot; stems, beams and flags by the probe's OWN approximation,
  not the page stem and beam readers): fringes -- 80% of the piece within half a line's thickness of held ink -- 192 | 40,
  of 30 looked at none a real unread symbol. Non-fringe 337 | 99, each classified by a look and his truth: (a) A REAL SYMBOL
  THE FILE LACKS 24 | 9 symbols -- Litolff: staccatos (Violin I 40, bar 103, Viola 106), words (Basso, cresc. x2, a2 at
  Horns 59, Vcl. x2, piu x3, ten. x2, pizz. Cello 254), flats (Viola 54 and 212: Gb3 written G3), the second p of Flute
  233's pp, Timpani 251 tr and its line, a wedge above Clarinet 280, tremolo slashes (Cello 281, Viola 289, 293, 294);
  Brahms: rehearsal letter A twice, "1." Oboe 15, a hairpin Violin 18, staccatos Bassoon 68 and Violin 66, piu x2, a2
  Flute 75. (b) A SYMBOL THE FILE HOLDS, by the reader that left ink unclaimed: stem, beam and flag pieces 42 | 1; ledger
  lines 32 | 14; letters outside a written word's box 27 | 15; barlines on a staff with no claim (mostly system-end lines)
  23 | 1; whole rests the bar writes by inference 17 | 0. (c) NOT A SYMBOL: page header, plate and page number 74 | 13;
  barline scraps at a staff line 24 | 10; head scraps 22 | 1; staff-line residue 20 | 11.
- PART 2, HIS CLEAN BARS IT FIRES ON (of 1,971 | 368; Probe CD had 545 | 18): after today's claims 1,417 | 283; plus the
  connectors 362 | 77; plus stems, beams, flags 267 | 43; plus the fringe guard 146 | 26; plus "touches no held ink" and
  "not in the page margin" 41 | 5. Under those guards it reaches 16 | 6 real symbols against 62 | 25 false-alarm pieces
  (59 | 18 of them (b)) and DROPS 7 | 3 real ones that touch held ink (the 4 tremolo slashes, the trill, the pp, a
  staccato; both rehearsal letters, the hairpin). `unread_mark` as written would see almost none: it wants a notehead-sized
  piece at a column other staves confirm.
- PROOF OF REACH, CHANGE 1 (filed as ROADMAP 2.643, proposed): met. CHANGE 2: NOT A LANE YET -- needs change 1 first, and
  the four claim gaps (word letters, inferred whole rests, ledger lines, stems) are its remaining cost; the probe's estimate
  with them closed is about one false alarm a page, NOT RUN. ROUND 2 dispatched for that run.
- NOT VERIFIED: the stem/beam reading is the probe's approximation; the carried Litolff truth; pieces matched to bars by
  nearest staff; five symbols his truth does not encode and the second "ten." not checked by him; the guards tested on
  these 9 pages only.

## 2.640, rounds 1-2: a mark seen and not written gets a red word at its spot -- BUILT OFF, checked, sent to landing (2026-12-24 17:45-19:05; Opus lane agent, isolated worktree; STAGED, EXPORT; branch `lane-2.640` fdb531afa, merge-base main f208b4783; switch `OMR_SEEN_AND_NOT_WRITTEN_GETS_A_RED_WORD`; new `tools/omr/staged/seen_not_written.py` with thin hooks in `export.py` (`_file_seen_not_written`) and `lilypond.py` (`_attach_seen_mark_words`); test `test_seen_not_written_2_640.py`, 22 tests on real record rows; EXPORT-only, so the saved adjudicated results were re-exported, not re-adjudicated; the manager scored the lane's nine comparison files `l2640/on/*.cmp.json` -- "nothing moved" on every page -- counted the words in its four written files and looked at the engraved Brahms page `l2640/eng/br014on-page7.png`: "accent unread" in red over the Cello and Contrabass dotted quarters): ON HIS 9 PAGES 33 RED WORDS, 27 ON THEIR OWN LOSS, 2 IN A BAR WITH ANOTHER LOSS, 4 ON BARS HE HAS ALL RIGHT (2 noise, 2 real printed marks his bars do not record); 24 HIDDEN LOSSES ARE NOW IN A MARKED BAR; RIGHT -> WRONG 0, UNWRITTEN -> WRONG 0; UNSET = MAIN BYTE FOR BYTE
- CAUSE: EXPORT's place functions COUNT a mark they cannot hang on a written note (`fermata_owning_glyph_not_written`,
  `artic_no_notehead`, a hairpin whose end note was never written, a refused rest) and write nothing at that place; a
  hairpin whose ends were never decided is not even counted (`_place_wedges` skips it). The loss lived only in a report
  nobody reads.
- PROCESS LESSON (the lane's): calling a pipeline function again "one mark at a time" from outside is a cheap, faithful dry
  run, but the per-mark reading must be checked against each function's own counts reason by reason or the copy drifts;
  that equality is now built in and the export RAISES if they disagree.
- THE DRY RUN DECIDED WHICH KINDS WENT IN (words / a real loss / noise on a right bar / ink that is no symbol / truth cannot
  say; Litolff 7 pages | Brahms 2): fermata 7/6/0/0/1 | none -- IN; accent or articulation 1/0/0/0/1 | 8/8/0/0/0 -- IN;
  hairpin 1/1/0/0/0 | 11/10/0/1/0 -- IN; a rest refused only for value, owner or height 1/1/0/0/0 | 2/0/1/1/0 -- IN;
  ornament 0 after the nevers -- IN. OUT: accidental 97 words, 67 on right bars | 22, 18 (the right-bar boxes are stems,
  eighth rests, key-signature flats, barline pieces); dot 35, 24 on right bars | 30, 23 (letter knobs of f / sf, fermata
  dots, F-clef dots, specks); "arpeggio" boxes 52 | 94 (of 24 looked at: about 12 quarter rests and 11 stems or flags,
  NONE an arpeggio); repeat dot, fingering, pedal, ottava, caesura 18 | 37 (a "pedal" box was cresc. or pizz., another a
  rehearsal A); the unspellable dynamic (already written blue).
- THE RULE: every mark we saw is written, or a red word stands at its spot saying what was seen ("accent unread",
  "fermata unread", "hairpin unread", "rest unread", "trill unread", "note unread", "mark unread"), in the bar of the
  written note nearest under the mark (over it for a mark printed below), on its own staff or the next, at that note's
  beat. Nothing is written for it: no note, rest, value or time. NEVER when its claimant is written (a second box of a
  written mark of that kind, a written note or rest on a rest's ink, a head claimed by a barline, meter, key, clef or read
  word); never on ink its own reader named other ink; never inside the letters of a written dynamic or word; never a
  second word for one printed mark; never in a bar already written red; never on a second box whose other box was written.
- INK OR BOX: BOX -- the kind, the spot and every overlap test are read from boxes. Named here; it marks, it does not read.
- CONTROLS (each never's control is a mark where only that never applies; each fails with its never off): the 8 Brahms
  accents get their word in the Cello / Contrabass bars (the brief's ninth, Violin 67, sits on an accent that IS written);
  Litolff p8 Clarinet 252 fermata; Litolff p9 Flute 284 rest beside an sf; the fermata's copy over a written fermata, the
  key-slot head, the trill box on the letters of "dimin.", the tenuto its reader named a ledger stroke, the second rest
  box -- nothing. Code mutations: 1, 4, 2 and 2 tests fail.
- WHAT MOVED ON HIS BARS (hidden -> in a marked bar): Brahms p4 8 accents, 1 hairpin (+ a dynamic and a word in the same
  bars); Brahms p1 2 hairpins; Litolff p8 3 fermatas (+ a slur, an extra, a word); p2 1 hairpin (+ a tie); p9 1 rest; p1 a
  word and a pitch. THE 4 WORDS ON RIGHT BARS: Brahms Clarinet 13 (an eighth-rest box another staff owns) and Violin 17 (a
  stem-and-flag box) are noise; Flute 24 fermata and Violin 19 hairpin are real printed marks we lack.
- WHOLE FILES (manager's count of the words written): f013 5 fermata, 1 rest, 1 staccatissimo, 1 trill; f0259 2 fermata, 1
  hairpin, 1 rest, 1 trill; f078 6 fermata, 1 trill; br014 8 accent, 7 hairpin, 3 rest. Novello 19 words; of 7 looked at 4
  hairpins and a tenuto are real, 2 "staccatissimo" boxes are stem tips.
- FAST TIER, switch ON, on 367dbde0e: 14909 passed, 7 failed -- all seven the new module missing from `reach.py`;
  registered (fdb531afa) and those seven files pass (196). THE WHOLE TIER WAS NOT RERUN after that fix; the landing's run
  on the merged tree is that run.
- NOT VERIFIED: the "head claimed by a rest no one wrote" control is real boxes with a test-set fate (no such case on the
  truth pages; 4 on Novello p8 not looked at); the six page-0 words not looked at; the Litolff truth records no accents;
  the spot rule (nearest note under the mark) and the words themselves are OURS, not Sean's.
- FOR THE LOSS LEDGER: the detector's "arpeggio" class boxes rests and stems (none of 24 an arpeggio); accidental and dot
  boxes with no written owner are mostly not signs or dots -- the same finding as Probe CI from the other side.

## Probe CI, round 2 (2026-12-24 19:00-19:16; the same Opus agent, read-only, sixteen minutes; STAGED; sent back on Sean's "Don't give up on any of the current lanes too quickly"; the manager looked at its sheet `probe-CI/r2/missed_sf.png` (seven lost sf: in each the s is printed plainly left of the f, four of them inside or across staff lines); files `probe-CI/r2/`: `sshape.py`, `lcount.py`, `c_words.py`, `e_col.py`, `f_look.py`, `dyn_data.json`, `sshape_strict.json`, `lcount.json`, `false_f.png`, `bfail.png`, `f_look_0..2.png`): THE DYNAMICS NOW HAVE ONE RULE THAT HOLDS -- "A DYNAMIC IS SPELLED FROM THE LETTERS ITS OWN INK SHOWS" READS 18 | 5 OF THE LETTER-SET LOSSES AND CHANGES 0 RIGHT DYNAMICS ON EITHER PUBLISHER (round 1's two ink rules had failed). AND 24 OF THE 32 LITOLFF ACCIDENTAL LOSSES WITH NO SIGN BOX ARE A TIE NOT READ ACROSS THE BARLINE
- CAUSE OF ROUND 1's FAILURE: it measured the AMOUNT of ink left of the f, or counted ink bodies; a barline, the dot of
  "cresc.", stems and heads all supply ink. All 23 right lone f that it turned into sf were looked at: bar 19 x5 the "sc."
  of cresc. and a barline; bar 44 x8 a barline crossing the f's waist; bars 276-279 x6 and Viola 240 a barline; Viola 168
  a barline and a head; Flute 268 a slur end. PROCESS LESSON (the probe's): measure what makes a mark that mark -- its
  letterform -- never its mass.
- (a) THE s BY ITS SHAPE: staff lines lifted at their measured thickness; in the band from the f's x-height to its
  baseline, left of its waist, an s is columns where the ink is crossed three times (top curve, spine, bottom curve).
  Never a stroke that runs past the letter's height (barline, stem); never ink joined to a head or a stem; never a body
  wider than 1.6 staff spaces (a curve running on past the f); never ink inside a word the word reader read. DRY RUN:
  Litolff 12 of 16 lost sf read, right f-words changed 0 of 133, 74 of 80 right sf seen; Brahms 3 of 3 read, changed 0 of
  60 (with the read-word never; without it Viola 63 "piu f" changes). The ten inside the Flute staff: 4 read (40, 43, 284,
  287); 39 and 285 the s's thin curves lie on the staff lines and lifting the lines cuts them; 41 and 42 the f box is too
  wide or swallows the s; 283 and 286 are a different first cause -- THE LETTERS WERE FILED IN THE NEIGHBOURING BAR'S CELL.
- (b) LETTERS COUNTED BY LETTERFORM: lines lifted, every vertical run going past the word's height by more than half a
  space removed, the word sheared upright; each f is one stroke rising from its ascender, each p one stroke down through
  its descender. As a free recount it agrees with right dynamics on f 209 of 213 | 60 of 64 and p 80 of 81 | 24 of 29 and
  would wrongly change five, so it is used only two ways: DUPLICATE -- boxes give three or more of one letter and the ink
  shows exactly two strokes: the doubled letter (reads Litolff Flute, Oboe, Clarinet 94; Flute 296; Flute 221; Oboe 241;
  Brahms Cello 59; the 10 right dynamics with three or more boxes of a letter: 0 changed); TWIN -- two boxes of a letter
  written as one and the ink shows two strokes: keep both (reads Litolff Violin 228's f count, Brahms Viola 69; 0 changed
  under the read-word never). Never reduced to ONE letter. Still lost: Violin 94 and Viola 94 (an f box from the staff
  above shifts the word's height), Clarinet 102, Viola 222, Violin 216, Flute 233, Brahms Violin 21, Trumpet 98, the two
  "Pp" -- these stay with the blue flag for a tripled letter.
- (c) LETTERS INSIDE A WORD: the rule exists (`claims.letters_of_the_word` 2.303 at GATHER, `claims.letter_is_the_words`
  2.331 at ADJUDICATE) and was run on every case. SEVEN OF THE EXTRAS HAVE ANOTHER FIRST CAUSE: at Flute, Oboe, Clarinet,
  Bassoon 217 and Violin, Viola, Cello 218 the p written is the dynamic of the read word "sempre piu p", PLACED IN THE BAR
  WHERE THE WORD STARTS; the p's own ink stands in the next bar, where his p is and ours is already right -- a placement
  loss, 7 | 0. Violin 220 and Viola 220 (mp): the u of piu boxed as m, and 2.331 refuses because m is not u. A plain
  "inside a read word's box" removal would break right dynamics (the real p of "piu p" at bars 219-220, Cello 254), so the
  word test is used only as a veto on ADDITIONS in (a) and (b).
- ONE LANE CARRIES (a) + (b) + the veto: they share one reader -- lines lifted, through-strokes removed, letters read by
  form. Filed as ROADMAP 2.644, PROPOSED. The cuts were set on these pages and no third publisher was checked, so by
  CLAUDE.md section 4 its readings are written BLUE until another publisher confirms.
- Q1 (e) FUSED COLUMNS: the detector boxes ONE sign of a stacked column (the boxes are 2.5-4.1 staff spaces tall, like
  single signs), so the column is measured on its ink: where the sign's longest upright is at least 1.3 times the page's
  single-sign upright, or reads "more than two stems", and the sign has no owner, each chord note level with its ink and
  owning no sign gets a sign of unknown kind, written blue. Makes visible Litolff 8 (Violin 170 A4, Bassoon 285 E3, Bassoon
  261 B2 and B3, Clarinet 101 B4, Oboe 231 A4, Bassoon 263 B3, Violin 268 B4) | Brahms 1 (Bassoon 64 C3); ONE RIGHT NOTE
  TURNED BLUE (Litolff Bassoon 285 C3, pitch unchanged). Not reached: Clarinets 18, Bassoon 221, Clarinet 302, Bassoon 157,
  Oboes 21 (uprights 1.12-1.15, under the cut). With round 1's open-middle reading: 10 | 1. Not a lane alone; a second ink
  reading for 2.638.
- Q1 (f) THE 32 | 4 ACCIDENTAL LOSSES WITH NO SIGN BOX NEAR (a ten-minute look, the probe's eye): PRINTED AND NEVER BOXED
  6 | 3 (Litolff Viola 84 natural, Viola 54 flat, Clarinet 149, 275, 229 sharps, Viola 212 flat; Brahms Violin 9 and Cello
  9 naturals, Viola 59 flat); NO SIGN PRINTED, THE SIGN STANDS ON THE TIED-FROM NOTE IN THE BAR BEFORE 24 | 0 (Oboe 90,
  91, 92; Bassoon 85; Bassoons 50, 51, 53, 54, 55; Oboe 169; Bassoon 169; Clarinet 276; Flute 299; Oboe 297, 298 x2, 299
  x2; Clarinet 297, 298, 299; Oboe 232; Violin 232 x2) -- the convention is a page fact (Sean 10-30: "A tie carries an
  accidental even across a bar line"), so these are THE TIE not read or not bound; odd and not traced: at Bassoons 50-55 we
  ADD a sharp where he has none; FROM THE KEY 2 | 0 (Bassoon 111, 112 after a bass clef change in mid-bar); not looked at:
  Brahms Bassoon 62. Passed to Probe CJ (running) and Probe CF round 2.
- NOT VERIFIED: nothing run in the pipeline; the cuts tuned on these pages; whether the 9 printed signs got no detector box
  or were boxed and filtered; the tie / key / printed split is the probe's eye on crops; placing a word's dynamic in its
  own letter's bar was not dry-run beyond the 7 cases.
- ROUND 3 dispatched: the letter rule on the Novello page; the placement loss both ways; the letters filed in the
  neighbouring bar's cell.

## Probe CG, round 2 (2026-12-24 19:00-19:19; the same Opus agent, read-only, eighteen minutes; STAGED; sent back on Sean's "Don't give up on any of the current lanes too quickly"; NOT looked at by the manager; files `probe-CG/r2/`: `slits.py`, `sort2.py`, `dry.py`, `dry2.py`, `placecheck.py`, `feat.json`, `slits.json`, `dry.json`, `dry2.json`, `crops/ts.png`, `t1.png`, `join.png`, `nov.png`): STILL NOT A LANE. THE SORT IS MUCH BETTER (wrong on 3% of decided Litolff hollow pairs, from about 12%), BUT NEITHER THE JOIN NOR THE SPLIT HOLDS, AND BOTH FAIL ON THE SAME TWO MEASUREMENTS THE ONE-HEAD-OR-SEVERAL READER (2.631) STOPPED AT
- THE TWO WALLS, both Litolff, mainly over ledger lines: (1) A TOUCHING HOLLOW THIRD LOOKS LIKE ONE HEAD -- the heads touch
  and the ink between the two slits is about as thin as a staff line, so the mend "a line cuts one slit" also merges a
  third; five other measures tried and none tells them apart (the gap, combined height, width at the cut, slit area,
  whether the pieces line up along one slant). (2) COUNTING LEDGER LINES PLACES A FAR HEAD BADLY -- Litolff ledger lines are
  only about 1.1 head wide and one can be hidden under a chord's other head.
- PROCESS LESSON (the probe's): the labels had to be cleaned first -- a pair called "two" because another box nearby wrote
  a different pitch was a twin box on one head of a chord; such pairs are now "unsure" and left out.
- THE SORT: hollow heads by their slits (each box takes the slit it holds most of; two slit pieces mended into one only
  where the ink between is no thicker than 1.5 lines, they are offset across by no more than 0.7 of a staff space, and
  the mended slit stays within 1.25 spaces tall). Litolff hollow against his page: one head (275) -- says one 221, two 7,
  abstains 47; two heads (96) -- says one 1, two 58, abstains 37; unison (5) -- 1, 1, 3. Black heads by the body with lines
  and stems taken out: no two-head pair called one on Litolff; 16 one-head pairs called two (partly label noise); Brahms 6
  called one, 85 two, none wrong. Novello, the probe's look at all 51 pairs: none judged wrong; 15 of 24 hollow abstain.
- THE JOIN (pairs 2.290 left apart): acts on 4 Litolff pairs -- three right (p2 keeps D3 and drops an extra Eb3; p5 keeps A3
  and drops a wrong F3; Horn 234 keeps F5 and drops a wrong E5) and ONE WRONG (p8 drops a right D5: a stacked third the
  sort calls one slit). Reads 0 of the 3 named extras (Oboe 298 two slits; Violin 220 one box holds no slit; Flute 241 one
  black body but the ledger count abstains). Brahms: nothing acts.
- THE SPLIT (pairs 2.290 joined that wrote one note): reads 1 of the 6 (Horn 234, in the staff: F5 and D5 both right). The
  other five are on ledger lines: Flute 288 and Viola 293 the sort says one slit; Flutes 45, 54 and Flute 250 it splits
  into two heads and the ledger count places them wrong. On pairs right today: 1 right note moved, 2 invented, 5 doubled
  (Litolff), 1 doubled (Brahms).
- THE PLACE READER ALONE, on single heads with one right written note: inside the staff (lines measured at the head's x)
  165 of 176 right; beyond the staff (ledger lines counted) 62 of 104 exact, about 8 off by one or two, about 34 disagree
  on which staff the head is counted from.
- NOT RUN: the 2.637 accessor idea (the lane's facts files are gone; needs a re-adjudicated record from its arm).
- NOT VERIFIED: labels from scorer verdicts matched by cell and a place window; Brahms hollow counts tiny; Novello the
  probe's look only; the mend limits chosen on Litolff.
- ROUND 3 dispatched, narrower: NO READING, ONLY A BLUE MARK -- where the sort says "two heads" on a group that wrote one
  note, or "one head" on two boxes that wrote two notes, the written notes turn blue with the other reading as candidate;
  counted both ways. If that does not hold either, the trace closes with the one-head-or-several reader on the ledger.

## Probe CF, round 2: four dry runs, each both ways (2026-12-24 19:00-19:18; the same Opus agent, read-only, eighteen minutes; STAGED; sent back on Sean's "Don't give up on any of the current lanes too quickly"; NOT looked at by the manager; files `probe-CF/r2/`: `lev.*.json`, `both1.py`, `both2.py`, `sib3.py`, `sib3.v3.json`, `beam.py`, `beam_fire.json`, `follow.py`, `run3.json`, `ends2.py`, `ends2_bad.json`, `truth_sheet.png`): TWO SMALL RULES HOLD (the chord's other tie marks 6 misread heads; a straight thick stroke is a beam, 2), TWO DO NOT (the tie at the barline: the ink follower reads 4 of 8 but finds only half the real ties; the end by nearest ink changes 27 | 5 right ends). AND A PRINTED CAUSE FOR THE TIES LOST AT THE BARLINE: IN A CHORD ON LEDGER LINES LITOLFF PRINTS THE LOWER TIE ON THE STAFF'S OUTER LINE
- CAUSE: Litolff does not print a tie with its two ends level -- it starts under the left head and ends at the side of
  the right head, and the tracer often joins a tie's end to the next curve at a barline -- so on Litolff the curve's own
  height cannot say "these two heads stand at one place"; on Brahms it nearly always can (1 right tie of 150 fails). The
  ties lost at the barline have a printed cause of their own: in a chord on ledger lines the lower tie is printed beyond
  the ledger lines, LYING ON THE STAFF'S OUTER LINE, about 2.3 staff spaces from its head (Flute 251; the same position at
  Flute 94 and Flute 294). The tracer sees that ink as part of a staff line and the binder sees an end far from any head.
- PROCESS LESSON (the probe's): a witness that works on one publisher is not a witness on the other until measured there
  (rule 7's "a rate from another population", applied to ink). And the curve tells little the heads' own ink does not
  already say: the second source that worked is the chord's OTHER tie, not the curve.
- (1) N1 BY THE CURVE'S HEIGHT -- FAILS. Three ways of reading the height at each end, lines measured locally; the best
  (a parabola through the points between the two heads): right ties called "different places" Litolff 100 of 369, Brahms
  1 of 150; right two-note slurs over a second called "same place" 13 of 19 | 2 of 3. It can never say WHICH head is
  misread. (2.637's `curve_agrees` uses staff-wide lines and judges only tie against slur; it met the same wall.)
- (1) N1 BY THE CHORD'S OTHER TIE -- HOLDS, SMALL. The rule (ours): when two chords are joined by a curve between notes at
  one place, and another curve between them joins notes we wrote on two different lines or spaces, one of those two notes
  is misread: both turn blue, each offered the other's place. Never where either chord already holds a note at the other's
  place; never on a single curve. DRY RUN over every traced curve on the 9 pages: fires 6 times, all on misread heads by
  his page (Flutes 49-50, 50-51, 52-53, 53-54; Violin 156-157; Clarinet 158-159) = 4 of the 12 N1 tie rows plus 3 misread
  heads that are not tie rows; changes 0 right arcs (0 of 22 right chord-to-chord slurs stand beside such a curve);
  invents 0; corrects nothing (both go blue). Brahms: nothing to read.
- (2) A BEAM BOXED AS AN ARC -- HOLDS, SMALL. The rule (ours): an old-path arc box whose own ink is a straight, thick
  stroke is a beam, never a tie or slur (bow under 0.15 of a staff space, at least 0.45 thick, straight within 0.25).
  Fires on 2 of the 1,276 old-path (`system_arc`) boxes on the 9 pages -- Violin 148 and 160, both beams in print; right
  arcs removed 0; the nearest real arc bows 0.23, the beams 0.06 or less. ROUND 1 CORRECTED: Litolff Cello 283 is not a
  beam -- no arc is printed there, no old-path box lies in the cell, and a tie C3 to C3 runs across a rest; what wrote it
  is NOT TRACED. The old-path plain arcs against his arcs: Litolff 27 right, 2 wrong; Brahms 22 right, 2 wrong.
- (3) THE TIE NOT TRACED AT THE BARLINE -- NOT A LANE YET. Why the tracer stops could not be named: the record files only
  page counts of rejections, not the reason per curve, and the erased-line image is not saved. The probe's own ink
  follower (between the two heads, staff lines and barline lifted by their own thickness, never across blank paper, a head
  on ledger lines may end at the staff's outer line, a bow of at least half a space, never a sign before the second note)
  reads 4 of the 8 (Horn 101, Flute 294, Flute 251, Bassoon 251), misses 4 (Flute 94 mostly inside the line; Violin 231 A4
  bows only 0.26; Horns 62 runs through "sf>p"; Viola 231 nothing found); invents 0 on 249 | 58 same-place pairs with no
  tie on his page; but finds only 202 of 384 | 56 of 82 of the right ties across a barline.
- (4) AN ARC'S END BY NEAREST INK -- DOES NOT HOLD: on right arcs it keeps 802 | 425 ends and CHANGES 27 | 5 tie ends, all
  one situation -- the end lies between two heads of one chord and its ink is nearer the neighbour (why 2.637 picks the
  chord member level with the end). Useful: the curve's TIP, not its core end, settled Violin 150 and Clarinet 10 -- one
  measured trial inside 2.637's end-by-ink rule. Litolff Violin 231 A3 is a head boxed on both staves (2.641's question);
  Brahms Bassoon 14 is a tie to the line's end never traced.
- WHERE THEY GO: (1) and (2) are small additions to lane 2.637 after it lands (sizes 4 rows + 3 heads, and 2); (3) back to
  the ledger under "a lower tie on ledger lines is printed on the staff's outer line", to be put together with Probe CI's
  24 accidental losses that are a tie not read across the barline (Probe CJ is tracing those); (4) not a lane.
- A SHEET FOR SEAN, NOT SENT (`probe-CF/r2/truth_sheet.png`, 8 tiles; an orange box marks the curve asked about): Brahms
  Viola and Violin 18 (is the small arc a slur of its own beside the long one), Bassoon 18-21 (which note the slur ends
  on), Oboe 73 and Contrabass 72 (which note it starts on), Litolff Bassoon 260, Flute 168 (three notes, two ties: is the
  middle note tied too), Bassoon 88-89 (is the upper note in bar 89 on the ledger line or above it, and is the arc a tie).
  Tiles A and B show parts of the neighbouring staves and must be re-cropped before he sees it.
- NOT VERIFIED: the tracer's stopping test per case; what wrote the Cello 283 tie; the follower's cuts set on these same
  pages; "same curve" judged by apex height; (4) uses the head's box area as its ink; no third publisher; the carried
  Litolff truth.

## Probe CG, round 3 -- CLOSED after three rounds (2026-12-24, back 19:19 by the machine clock; the same Opus agent, read-only; STAGED; NOT looked at by the manager; files `probe-CG/r3/`: `blue.py`, `tight.py`, `instaff.py`, reading `r2/dry2.json`): THE BLUE-ONLY RULE DOES NOT HOLD AS ONE RULE. HALF A (a joined group the sort calls two heads) MARKS 6 WRONG NOTES AND TURNS 21 RIGHT ONES BLUE, ABOUT 17 WITHOUT CAUSE; HALF B (two notes written on what the sort calls one head) MARKS 8 WRONG OR EXTRA LITOLFF NOTES AND TURNS 2 RIGHT ONES BLUE -- IT PASSES, SMALL. THE SAME WALL STOOD IN ALL THREE ROUNDS, SO THE TRACE CLOSES ONTO THE LEDGER WITH THE ONE-HEAD-OR-SEVERAL READER
- WHY HALF A FAILS (new, and a cause of its own): most of the right notes it would turn blue sit under a 2.290 group whose
  two boxes really do span two printed heads -- but the second head is already written right by a THIRD box outside the
  group. THE GROUPING PULLED A NEIGHBOUR'S BOX IN, and EXPORT still writes the neighbour from its own box. So "two heads
  under one written note" is true of the ink and says nothing about whether a note is missing. The true cases have exactly
  the same shape (Flutes 45: the neighbour Eb6 is written right by another box, yet the group's D6 should be C6); telling
  them apart means placing the heads -- round 2's wall. One tightening tried (no blue where another box nearby wrote a
  different pitch on the ink): it removes all 4 named wrong notes and keeps 13 right ones blue -- worse.
- HALF A, counted: of the 6 merged pairs 4 turn blue (Flutes 45, 54; Flute 250; Horn 234; not Flute 288, Viola 293 -- the
  sort says one head); 2 other wrong notes marked; right notes turned blue Litolff 19 (2.7 a page), Brahms 2; about 4 of
  the 19 earned (the second head is unread on his page: f0259 p2 F3 / Ab3, p9 D3 / F3, p9 F4 / Ab4).
- HALF B, counted (never a unison, never a stem each way): marks 8 wrong or extra Litolff notes (Flutes 45 D6, Horn 234 E5,
  Oboe 298 F5 and Ab5, Flute 241's extra G6, f0259 p2 an extra Eb3, p5 F6, p5 F3); right notes turned blue 8, of which six
  are the right partner of a wrong note on the same head (intended: each is the other's candidate) and the real cost is
  ONE true stacked third (f078 p8: D5 + F5) the sort reads as one slit. Brahms: never acts. PROOF-OF-REACH LINES, for the
  ledger: (1) one printed head with two different notes written on it -- Litolff 8 wrong or extra, 1 right pair; Brahms 0,
  0; (2) "one printed head with two notes written on it: both are guesses, each the other's other reading; never where
  there are two slits or a body two heads tall, never a unison, never a head with a stem up and a stem down"; (3) marks 8
  wrong notes, turns 2 right notes blue, reads nothing, invents nothing. Under 1.2 notes a page, Litolff only: a small item
  ready to go, not a lane of its own.
- INSIDE THE STAFF, where heads can be placed at their own x: only Horn 234 of the nine named cases lies there; a real fix
  on the sort's 16 in-staff calls reads 3, breaks 2 right notes, doubles 3, invents 2 -- no fix there either.
- CLOSED WITH TWO CAUSES NAMED FOR THE LEDGER: (i) 2.290's grouping pulls a neighbour's box into a group; (ii) two hollow
  Litolff heads a third apart touch and read as one slit. Both belong with the parked one-head-or-several reader (2.631).
- NOT VERIFIED: "earned" against "cost" judged from the carried truth by cell and place window, not from crops; Brahms has
  very few cases; no Novello truth.

## Probe CJ: the accidental-only losses, each traced to its first cause (2026-12-24, dispatched 19:00 on Sean's "Trace it", back about 19:22 by the machine clock; Opus, read-only; STAGED; saved files only, no re-adjudication; crops looked at by the probe only, NOT by the manager; files `probe-CJ/` in the manager's scratchpad: `trace.txt`, `cases.json`, `tie_rows.json`, `conflict_rows.json`, `kind_rows.json`, `blue_dry.py`, `g1_dry.py`, `crops/`): FOUR CAUSES -- A TIE WE SAW BUT THE BINDER REFUSED OR NEVER TRACED (Litolff 13 notes), A SIGN BOXED AND READ AS THE WRONG KIND (16 | 1), A SIGN PRINTED AND NEVER READ AS A SIGN (7 | 2), AND SMALLER GROUPS. THE LARGEST BUILDABLE PIECE IS A PAGE FACT THE BINDER DOES NOT APPLY: TWO FAR HEADS THEIR OWN LEDGER LINES PUT AT ONE PLACE ARE REFUSED A TIE BECAUSE THEIR BOXES DIFFER
- PROCESS LESSON (the probe's): one tie decides the alteration of every note tied after it, so one lost arc or misread sign
  costs a whole tied run. Count a run as one first cause, and check whether the tie was JOINED before calling a loss a tie
  loss: of the 24 that Probe CI's quick look put under "tie", 11 have their tie joined.
- HOW A BAR'S ACCIDENTALS ARE CARRIED TODAY (STAGED): the key by EVALUATE `consequences.respell_accidental` on every decided
  pitch with no sign verdict (after an unread clef it skips the key if any key-sign box stands earlier on that staff in
  cell 1 or later: `_key_printed_unread_before`); a printed sign by EVALUATE `apply_printed_accidental` on its own head and
  on later heads in the same cell at the same letter and octave, stopping at a nearer printed sign; across a tie by EXPORT
  (`export.py` about line 5353, `OMR_TIE_CARRIES_ACCIDENTAL` 2.252 and `..._WITHIN_BAR` 2.611, both ON) only for a decided
  tie pair, both ends written, same letter and octave, no printed sign on the tied-to note; a chain carries only as far as
  its first lost link. A refused or untraced arc carries nothing AND NOTHING IS MARKED AT THAT NOTE.
- THE 24 "NO SIGN PRINTED, TIED FROM THE BAR BEFORE" (all Litolff) BY FIRST CAUSE: (a) THE BINDER REFUSES AN ARC WHOSE TWO
  FAR HEADS READ THE SAME LINE OR SPACE FROM THEIR OWN LEDGER LINES, because their boxes or local positions differ by
  0.39-0.86 of a staff space (`step_conflict`) -- 6 notes: Oboe 90 (+ 91, 92 hang), Oboe 298 A (+ 299 A), Flute 299;
  (b) an arc end lands on unread ink (`end_unbound` / `unread_ink_at_end`) -- 3: Oboe 297 F (+ 298 F, 299 F); (c) the tie
  never traced -- 2: Bassoon 169 (the second tie of a two-note chord), Violin 232 A4 (Probe CF's A1); (d) the tie's end
  given to the neighbouring staff's head -- 1: Violin 232 A3; (e) the tied-from note never written -- 1: Oboe 169;
  (f) the tie joined, the sign upstream lost -- 5: Clarinet 276 (sharp at 275 never boxed), Clarinet 297, 298, 299 (sharp
  at 296 cut by a curve), Oboe 232 (lower stacked natural at 231); (g) the tie joined, the sign READ AS THE WRONG KIND --
  5: Bassoons 50, 51, 53, 54, 55 (the naturals at 49 and 52 read as sharps and the ties carry the sharp: why we ADD a sharp
  there); (h) a truth-fault candidate -- 1: Bassoon 85.
- SIGN PRINTED, NEVER READ AS A SIGN, 7 | 2: Litolff Viola 84 natural, Viola 54 and 212 flats, Clarinet 149 and 275 sharps,
  Clarinet 229 (a sharp boxed as a treble clef); Brahms Violin 9 (a natural touching the f), Viola 59 (a flat touching its
  head). A LIKENESS: at Viola 84, 54, 212 and Clarinet 275 GATHER filed the sign's ink just left of the head as
  `unboxed_rest_shape` (2.3-3.2 staff spaces tall) -- the ink IS seen, and the page-wide sign reader (2.285 / 2.599) did not
  claim it. Why: not traced.
- SIGN READ AS THE WRONG KIND, 16 notes from 11 signs | 1: filled naturals read as flats by the ink reader (Violin 101,
  Oboe 170, Oboe 300, Clarinet 155); naturals with no crossbar found read as sharps (Bassoons 49, 52 and the five tied
  notes); twin boxes where the wrong class won (Bassoon 170, Oboe 283, Clarinet 221, Bassoons 81 read as a double flat);
  Clarinet 283 a sharp boxed as a flat; Brahms Cello 9 (only an "arpeggio" box drawn; the page ink reader then read a flat).
- SMALLER: the key withheld after an unread clef 2 | 0 (Bassoon 111, 112: stray key-flat boxes below the bassoon staff make
  `_key_printed_unread_before` true); a stacked column before a chord 3 | 1; a sign given to the wrong chord note 1 | 0; a
  sign invented from ink that is no sign 2 | 1 (an eighth rest boxed as a sharp, a barline scrap, a scrap at a flat's
  foot); not an accidental loss 0 | 1 (Brahms Bassoon 12, scorer pairing).
- TRUTH QUESTION: Litolff Bassoon 84 and 85 -- the carried truth says A-flat3; the column shows two naturals, the ink reader
  reads the A3 sign as a natural, and Oboe 88 and Viola 84 have A natural in the same passage. Ours is probably right.
- WHAT THE NEW LANES DO: lane 2.637 (ON arm on7) changes none of the 24; lane 2.638 reaches 0 of 56.
- TIES BOTH WAYS (main's written file): barline ties joined against not joined Litolff 412 | 61, Brahms 86 | 4; notes whose
  alteration only a tie gives: right 47 | 37, lost 23 | 0.
- RULE A (a page fact already: "far-head position is ledger lines only"; the binder compares box centres even when both
  ends are ledger-read): two far heads joined by an arc across the barline, each placed by its own ledger lines on the same
  line or space, are one place; the ledger lines decide, never the boxes' heights. Never inside one bar (the one within-bar
  case, Litolff p1 Violin I 43, is a head really read a line or space off). Of the 9 such refused runs on the Litolff truth
  pages it reads 8, all his ties; changes 0 right (it only touches refused runs); invents 0; makes right the 6 notes of
  cause (a) and gains 2 more ties. MISSING FOR THE GATE: the count of RIGHT ties in the same ink situation -- the saved
  files keep the place sources only for refused runs; one re-adjudication with the binder's evidence kept for written ties
  gives it. The "across the barline" limit is ours, fitted on one plate: blue until Brahms shows a case.
- RULE B: an unjoined first note after an altered note of the same letter and octave is marked blue -- catches 9 lost,
  flags 2 right; marks only.
- KIND RULES: R1 a flat's bowl is a small loop, never more than about 1.5 staff spaces tall -- a taller "bowl" is a filled
  natural; R2 two uprights with no crossbar, the right one not higher at either end, are a natural, never a sharp. Together
  5 signs wrong -> right on Litolff, 1 on Brahms, about 11 | 2 notes with what hangs on them; 0 right changed; BOTH CUTS HAVE
  THIN MARGINS (Brahms 1.55 against 1.50; two right sharps within 0.06 of R2's line), so they may only write blue.
- NOT VERIFIED: the carried Litolff truth; the notes hanging on a fixed sign inferred from the carry rules, not re-run; the
  ink features from lane 2.638's unset arm; the four `unboxed_rest_shape` spots not traced; crops looked at by the probe
  only. ROUND 2 dispatched: the right-side count for Rule A, why the sign reader passed the seen ink, a wider-margin kind
  test.

## Probe CI, round 3: the third publisher, the placement loss, letters at a barline (2026-12-24, back 19:23 by the machine clock; the same Opus agent, read-only; STAGED; Novello pp 4, 5, 8 rendered at 600 dpi and every dynamic looked at by the probe on crops, also Litolff p0 and Brahms p0; NOT looked at by the manager; files `probe-CI/r3/`: `run13.py`, `run13.json`, `place2.py`, `place2.json`, `straddle.py`, `straddle.json`, `dyn13_0..2.png`, `flute283.png`): THE 2.644 RULE MOSTLY HOLDS ON ANOTHER PUBLISHER BUT NEEDS FOUR CORRECTIONS BEFORE IT IS BUILT; THE PLACEMENT LOSS HAS AN EXACT CAUSE AND A CLEAN DRY RUN (7 read, 0 moved wrongly); NO LOSS COMES FROM A DYNAMIC STANDING AT A BARLINE
- CAUSE (2.644 on another page): two of the rule's references were still taken from BOXES. On Novello the detector boxes
  p as f, so "an f rises to its ascender", measured against the f box's own height, accepts a p's stroke; on Brahms p0 the
  letters of a following word ("f legato", "f espr.") are counted as f or p strokes. LESSON: every height the rule compares
  against comes from the page's own clear letters. A SECOND LESSON, correcting round 2: Flute 283 and 286 were NOT filed in
  the neighbouring bar -- their sf was never boxed (inside the Flute staff); a trace that pairs letters to a bar by cell
  offset can borrow a neighbour's letters: crop the bar before naming the cause.
- NOVELLO, 63 dynamics, the rule unchanged: fires on 5 -- right 3 (a printed ff written f now reads ff: p8 staves 14, 15,
  16); neither right either way 1 (p4: "p" then "pp" printed, written ppp, the rule says pp); WRONG UNDER THE RULE'S
  WORDING 1 (p5: a printed pp whose boxes say "fffpp" and whose ink count says 2 f: the duplicate rule as written would
  assert ff). The f count reads 1-2 f on 12 Novello p or pp cells (the p boxed as f). The s by shape changes nothing wrongly
  and MISSES Novello's two printed s (0.064 and 0.097 against the 0.1 cut): THE CUT MUST MOVE to 0.06, which on the truth
  pages still changes 0 on Litolff and adds one wrong change on Brahms (Bassoon 70 mf) unless the "no m box in the word"
  never applies to both arms. Line thickness and spacing read from the page held unchanged.
- LITOLFF p0 (11 dynamics): all read as printed, no rule fires. BRAHMS p0 (14): lone f right on all 7; wrong counts where a
  read word follows (the l of legato counted as an f x2; espr. and pesante lines x3); no false s; no rule fires.
- WHAT 2.644 NEEDS BEFORE IT IS BUILT: (1) the ascender height from the page's own clear f, never from the f box; (2) the
  read-word never applied to the counting itself -- the word's ink cut out first; (3) the strict s at 0.06 with the m never
  on both arms; (4) the duplicate rule acts only where the written spelling already holds that letter.
- THE PLACEMENT LOSS (its own small EXPORT change, not 2.644): EXPORT `_place_markings` (`export.py` about line 7561)
  writes a word and its dynamic as one marking at the WORD's start (the `direction_word` cell, the left edge of the word's
  box). `_dynamics_written_at_their_notes` (2.550) drops only `dyns[1:]` -- a SECOND dynamic, as in "p cresc. f" -- and in
  "sempre piu p" the p is the first and only one, standing two cells on; so the p is written twice, in the word's bar and
  in its own. RULE (ours): a dynamic printed at the end of a word stands in the bar where its own letter is printed; the
  word stays where it begins; never moved when its letter is not found in exactly one bar; never the same dynamic written
  twice. DRY RUN on all 8 read words carrying a dynamic on the 9 truth pages: moves 7 (Flute, Oboe, Clarinet, Bassoon 217;
  Violin, Viola, Cello 218 -- the extra goes, his p at 219 / 220 is already written), 1 stays (Violin I 63), moved wrongly
  0, invented 0. PROOF OF REACH: lost 7 | 0, right 1 | 0; reads 7, changes 0, invents 0.
- LETTERS AT A BARLINE: a letter is filed in the cell whose crop the detector ran on (`gather.py` about 5590-5640), then
  joined and moved to its note's bar by ADJUDICATE `dynamic_anchor` and EXPORT `_relocate_dynamics_to_their_notes` (2.550).
  345 letter runs lie within one letter's width of a barline; 300 match a dynamic of his; 5 are filed on the other side of
  the line from his bar and ALL FIVE score right today; the about 30 wrong ones near barlines are wrong for an s, a letter
  count or no box, never for their side of the line. Sean's ruling already covers it (2026-10-09: "If it is on a note, it
  starts on the note. If it's between notes, it impacts the next one coming up."). Not a lane; no sheet made.
- NOT VERIFIED: what the pipeline writes on Litolff p0 and Brahms p0 (gather-only records); why the five opposite-side
  dynamics score right (Trumpet and Timpani 248 show written ff against his f); the 0.06 cut re-scored from saved values,
  not re-run.

## Six slow-tier tests fail on main and nothing runs them (2026-12-24 19:30 by the machine clock; found by the 2.640 landing agent's targeted run, confirmed by the manager on main d2d15a27b with no OMR_* set; EXPORT, STAGED)
- WHAT: `test_staged_export.py` (4: `test_a_bar_with_no_events_is_PADDED_and_counted_as_such`, `test_measure_yes_IS_written_when_the_meter_is_known`,
  `test_measure_yes_is_withheld_when_the_meter_is_unknown`, `test_the_owner_writes_it_and_the_other_staff_does_not`) and
  `test_staged_cli_pdf.py` (2: `test_an_underfull_bar_is_a_marked_rest_that_compiles_clean`,
  `test_an_underfull_bar_is_counted_as_unread_not_silence`) fail on plain main. Both files are marked slow by the conftest
  (`durations.json` 7.83 s for the first; the second by its content), so `-m "not slow"` deselects them and no landing gate
  has run them.
- CAUSE (five of the six, read from the code and the assertions): they expect a `<rest>` in a bar we read nothing in; since
  2.117 (Sean 2026-10-14, "use the bracket for held bars too") `_marked_empty_measure` writes a red bracket over an invisible
  gap and NO rest. The tests are stale, the exporter is doing what he ruled. The sixth (`KeyError: 'owned_by_another_staff'`
  in `report["notes_not_written"]`) is NOT TRACED.
- PROCESS LESSON: a test file that goes slow leaves every gate; a ruling that changes what the file writes then leaves its
  tests wrong and unseen. Not a loss on his pages; they do not hold a landing (the gate is the fast tier). Carried: bring the
  five to the 2.117 ruling, trace the sixth, and measure whether `test_staged_export.py` belongs back in the fast tier.

## 2.637 final: where the ink is silent the arc keeps today's answer, written plain and counted (2026-12-24 19:37 by the machine clock; branch `lane-2.637-final` 52c6116fb, switch `OMR_TIE_OR_SLUR_JUDGED_BY_INK` still OFF; ADJUDICATE + EXPORT, STAGED; the manager scored the lane's nine saved comparisons himself: p9 slur 2 and tie 2 wrong -> right, every other page nothing moved): SENT TO LANDING
- PROCESS LESSON (the lane's): its build's read scripts deleted each record's mini-record after the run and the judged score
  needs them; lane scripts keep the mini-record until judged has been scored.
- WHAT CHANGED SINCE THE BUILD: `SILENT_IS_BLUE = False` (a named option no environment variable reaches); a silent run
  returns `keep` with `why: tie_or_slur_silent_kept_box`, `source: box` and the kind of silence (`no_ink_end`,
  `no_plain_place`); `ownership.adjudicate_page_arc_binding` files the count as `detail["kind_from_box"]`;
  `export._count_arcs_kind_from_box` files `arcs_tie_or_slur_kind_from_box` in the written counters and changes nothing in
  the file. New real silent control: Litolff p1 Bassoons 36, his tie E-flat4 to E-flat4, stays a plain tie named box.
- WHAT MOVED ON HIS PAGES (ON against this tree unset): Litolff p9 Trumpet 297 and 298 slur -> tie, 4 items wrong -> right.
  10 Litolff arcs plain -> blue, all "a head in trouble and the curve disagrees": p1 Bassoons 46, Clarinets 45; p3 Trumpet 94,
  Horn 89; p2 Bassoons 77; p5 Clarinet 168 twice; p9 Bassoon 290, 292, Clarinet 296 -- 8 right today, 1 wrong (Horn 89), 1
  his page cannot say. Brahms: nothing moves, 0 blue. Right -> wrong 0; unwritten -> wrong plain 0. Judged tiles the same in
  both arms on all four records (f013 2/5, f0259 3/5, f078 1/1, br014 77/9). Novello: both arms byte-identical.
- UNSET: f078 byte-identical to main's saved file; f013, f0259, br014 byte-identical to the build's unset arm; the arc test
  set 932 passed. FAST TIER once, switch ON, 52c6116fb: 14968 passed, 16 skipped, 6 xfailed.
- FOR THE LOSS LEDGER, cause "the curve's end or the note's place is not found in the ink, so the kind still comes from the
  boxes": Litolff 54 arcs (no ink end 35, no plain place 19; on his pages 36 right and 12 wrong today, 6 unanswered), Brahms
  19 (16 and 3; on his pages 10 right, 2 wrong, 3 his page cannot say, 4 unanswered), Novello 5.
- NOT VERIFIED: nobody looked at crops of the 10 blue arcs; a blue arc is matched to his item by bar and kind (Clarinet
  168's two arcs are not told apart); the full-size Litolff truth is carried and not approved.

## Probe CH, round 2: the four claim gaps closed and "something unread here" re-run (2026-12-24, back 19:41 by the machine clock; the same Opus agent, read-only, outside the pipeline, saved files; STAGED; sheets looked at by the probe only, NOT by the manager; files `probe-CH/r2/`: `stages.py`, `ch2.py`, `table.py`, `touchv.py`, `fa.py`, `survivors.py`, `crops/`): FALSE NOTES ON HIS CLEAN BARS FALL TO 1.3 A PAGE ON LITOLFF AND 0.5 ON BRAHMS; NOVELLO STILL FIRES ABOUT 11 A PAGE BECAUSE TWO OF THE RULES NEED THE WRITTEN FILE
- CAUSE: half of what still fired in round 1 was ink we HAD read whose meaning the ink map never recorded -- letters of a
  word we write, bar rests we write by inference, ledger lines, the barline inside its staff. LESSON: two of the gap rules
  (word letters, inferred bar rests) depend on what the WRITTEN FILE says, so an unread-ink note can only be decided at
  EXPORT; a GATHER-time signal is blind to them. SECOND LESSON: every first draft of a claim rule took wrong ink (beam
  edges, hollow-head rims, a tie arc, a letter's crossbar, a word's letters boxed as dynamics) and each was caught by
  looking at about 30 claims, never by a count.
- THE GAP RULES, each on its own (px claimed Litolff ; Brahms ; Novello, then wrong claims on a look):
  (e) A BARLINE'S OWN INK INSIDE ITS STAFF (GATHER; the 2.643 rule extended): where a barline was read or a connector
  found, the columns of ink running from the top line to the bottom line are the barline's, out to its real thickness;
  never a column away from a barline place, one that does not span the staff, or a band wider than a barline --
  40,068 ; 3,833 ; 750; 0 wrong in 30 + 30 + 10. PASSED TO LANE 2.643.
  (c) LEDGER LINES (GATHER; the record has only `ledgerLine` detector boxes): a short straight line a line's thickness
  tall, a whole number of spaces outside the staff, drawn across a head or the stub beside one; never inside a staff, a
  curve, inside a head's box, a beam's edge (it needs paper above and below), inside a word box -- 7,078 ; 3,532 ; 5,962;
  first draft about 20 wrong in 75, final 0 wrong in 19 + 11 + 15.
  (a) A WORD'S LETTERS (needs EXPORT): letters chained to a word the file writes, no taller than the word; a dynamic's
  box takes only its own scraps; never a word the file does not write -- 11,821 ; 5,884 ; 328; final 22 of 22 right on
  Litolff and Brahms, 1 doubtful of 2 on Novello (a digit of the metronome mark).
  (b) THE BAR REST THE FILE WRITES BY INFERENCE (needs EXPORT): in a bar the file writes as a bar rest, a
  whole-rest-shaped block hanging from a line of that staff is the rest's -- 13,407 ; 0 ; 0; 0 wrong in 17. Of the
  inferred bar rests Litolff 113 of 114 and Brahms 4 of 4 HAVE THE INK (102 hang from the fourth line, 11 from a lower
  line because two parts share the staff).
  (d) Stems, beams, flags: NOT re-read (the page stem reader is OFF and not in the 2.632 replay); round 1's stand-in kept.
- THE SIGNAL, his clean bars flagged with the touch guard (Litolff of 1,971 ; Brahms of 368): round 1 41 ; 5 -> after
  (e) 41 ; 5 -> (c) 36 ; 5 -> (a) 31 ; 5 -> (b) 14 ; 5 -> with a new guard "a piece no thicker than a staff line lying
  along one is the line" 14 ; 1. Real-symbol pieces reached stay 26 ; 9. Of the 14 Litolff bars 5 hold a real unread
  symbol; the 9 false: 4 stem or beam stubs (the stand-in's gap), 2 ledgers at the inner end of a ladder, 1 letter of
  cresc. boxed on the staff above, 1 speck, 1 dot not in his truth.
- THE TOUCH GUARD BOTH WAYS: every symbol it drops touches held ink (the trill a ledger box and a barline claim; tremolo
  slashes their stem; the second p of pp the first; a staccato a head box; the Brahms hairpin a connector; rehearsal
  letters their frame). "Touches only a vertical stroke" keeps 3 of 10 for 6 more clean bars; "contact no more than 2
  line thicknesses" keeps 2 of 10 for 16 more. No version keeps them without bringing scraps back: the guard stays
  strict and those marks belong to their own readers.
- EVERY REAL SYMBOL REACHED, BY CAUSE (Litolff 14, Brahms 6): a word boxed then refused 7 ('dimin.' whose letters are
  also boxed as the dynamics p, m, f; the word at a fermata; part of 'sempre piu p'; the Brahms piu); read but not
  written 1 (a scrap of 'sempre piu p', p7 -- a 2.639 site); no box at all: staccatos 4, accidentals 2, a wedge, a2
  marks 4 (letters boxed as a fingering 2, a staccato, a natural), the trill, tremolos 4, the Brahms hairpin; the pp read
  as p; a word's letters boxed as a head 1; NO READER: the 2 Brahms rehearsal letters.
- NOVELLO, 36 pieces still firing on 2 pages: real marks the file probably lacks 13 (6 cautionary parentheses -- no
  reader at all -- and 7 tenuto dashes); ink we hold 23 (9 bar rests and 4 letters of 'espress.' because Novello had no
  written-file ledger for rules (a) and (b); 9 stems; 1 accidental piece).
- PROOF OF REACH for "unread ink gets a note at its spot" (holds on Litolff and Brahms, not yet Novello): (1) ink left
  after every claim, of mark size, not a scrap of held ink, not joined to it, inside the system, not a staff-line sliver:
  fires on 14 ; 1 clean bars (5 of the 14 real), on 13 ; 8 lost bars (11 ; 6 with a real symbol). (2) THE RULE (ours, not
  put to Sean): ink that nothing we read accounts for, the size of a mark and standing apart from every mark we read, is a
  mark we did not read; write a note at its spot. Never a scrap of a mark we read, never ink joined to one, never a staff
  line, never the page margin. (3) DRY RUN: reaches 20 real symbols, changes no reading, puts a false note in 9 ; 1 clean
  bars -- about one a page to dismiss. BLOCKED BY: rules (a) and (b) must run at EXPORT; stems need the page stem reader;
  Novello not met.
- NOT VERIFIED: the word and bar-rest seeds come from Probe CD's ledger of the written file; rule (d) not run; the look
  codes are the probe's own; one Litolff bar rest missed by the block test (p1 system 0 staff 0 bar 8). ROUND 3
  dispatched: Novello with a written file, stems from the record, the two ledger-ladder cases.

## 2.643 CLOSED in its first half hour, nothing built: the pipeline already claims the barline's ink between the staves (2026-12-24 20:01 by the machine clock; lane agent, Opus, read-only in the end; GATHER, STAGED; the manager looked at the Brahms sheet of 64 of Probe CH's claims coloured by the pipeline's own verdict -- the ink between the staves is green, already the barline's, on nearly every tile; Litolff and Novello sheets looked at by the lane / not opened; files `l2643/` in the manager's scratchpad: `sheet_*_conn_vs_pipeline.png`, `ro/ink_*/ink_number.txt`, `ro/cmp_all*.log`, `scripts/`)
- CAUSE: Probe CH counted unclaimed ink on A MAP IT BUILT ITSELF, in which a barline's claim is only its rectangle, one staff
  tall. The pipeline's claim register gives a barline area the whole cell stroke whose centre stands in it, and the ink
  between the staves is joined to the in-staff line -- the same stroke, already the barline's. "84% ; 70% of unclaimed
  ink" was true of the probe's map, not of the pipeline.
- PROCESS LESSON: a probe that counts claimed or unclaimed ink counts it with the pipeline's own readout
  (`python3 -m tools.omr.staged.claim_readout ink`), never with a map of its own. All three proof-of-reach lines for 2.643
  were measured on the probe's map, so the gate passed a lane that had nothing to build; the lane's own first step (read
  the pipeline's readout) caught it before any code. Now a clause of the gate (CLAUDE.md section 6) and a DECISIONS line.
- THE PROOF (the pipeline's own stroke-owner settle re-run on the saved gathers, every pixel of the probe's claims checked
  against it): already "one owner: barline" -- Litolff p1 99.4%, p2 99.7%, p3 about 99%, p5 99.5%, p7 99.8%, p8 99.6%,
  p9 99.5%; Brahms p1 97.9%, p4 99.7%; Novello p4 99.9%, p5 98.9%. Rule (e) of Probe CH round 2 (the barline's ink inside
  its staff) the same: at most 663 px a page unowned on Litolff, 812 on Brahms p1, 0 on Novello. Either claim, built, could
  move about 0.01-0.03% of a page's dark ink.
- WHAT THE PIPELINE'S OWN READOUT SAYS (for the ledger; "all ink accounted for one time"): NO OWNER -- Litolff 3.0% / 2.4% /
  2.5% of dark ink on the three records, Brahms 8.2%, Novello 1.7%; CLAIMED TWICE -- Brahms 5.3%, Litolff f013 3.6%.
  Brahms's largest no-owner class is what the readout GUESSES is staff-line residue (6.1% of all ink: the staff-line mask
  on Breitkopf, not barlines); Litolff: a claim refused for its shape 0.5-0.6%, text-like about 0.5%, staff-line residue
  0.5-0.8%. These classes are the tool's own shape guess, not checked by a look.
- WHAT FOLLOWS: Probe CH's counts of leftover ink (rounds 1 and 2) stand on the same private map and are re-based on the
  pipeline's readout in its round 3 before anything else is proposed from them. Its other gap rules (ledger lines, word
  letters, inferred bar rests) are NOT measured this way yet.
- NOT VERIFIED: the Litolff and Novello cell maps were rebuilt by the lane from today's tree (they matched the record
  stroke for stroke, but are not the record's own); the manager opened one sheet of three.

## Probe CQ: the conventions list is a frozen copy -- nothing has been written into it since 2026-10-14, and no reader asks it (2026-12-24, dispatched 20:27, back 20:35 by the machine clock; Sonnet, read-only, six minutes; the code read's suggestion 10; Sean: *"let's send out probes on all of those that were not picked up"*; the probe's counts, of which the manager checked five against the tree: the list's last commit is 8256ab8cc of 2026-10-14; `[C65]` still says "A BRACE means ONE PLAYER" where page-facts line 612 says the brace by itself names nothing; page-facts carries no registry tag at all; only `staged/check.py:205` and `staged/review/feedback.py:95` import the registry; `python3 -m tools.omr.conventions --check` says OK)
- CAUSE (the probe's): `tools/omr/conventions.py` only parses `docs/engraving-conventions.md` (121 entries; newest dated
  content 2026-09-30). CLAUDE.md section 5 makes every ruling update `docs/page-facts.md` in the same commit and never
  names the registry, so rulings land in page-facts and DECISIONS and the registry stopped moving. Its own check only
  tests that the file still parses: a control that cannot fail on this.
- PROCESS LESSON (the probe's): two homes for one fact, with the upkeep rule naming only one of them, leaves the other
  to go stale without a sound. 76 of the 102 dated page-facts bullets are later than the registry's last edit.
- WRITTEN VALUES THAT PASS THROUGH THE REGISTRY TODAY: none. No reader imports it.
- THE REGISTRY AGAINST PAGE-FACTS, where the registry still reads the old way (page-facts and DECISIONS agree with each
  other in every case; nothing here is a question about the page): `[C65]` a brace means one player -- page-facts
  2026-10-12: the brace by itself names nothing. `[C15]` no stem means a whole note -- 2026-12-09: a black head with no
  stem joined is a quarter or an eighth. `[C42]` of two stacked arcs the LOWER is the tie -- 2026-10-29 / 12-17: the
  NEARER to the staff (they differ below the staff; the code follows "nearer"). `[C36]` a slur's ink stops inside both
  outer centres, with a fixed number -- 2026-11-15: no reach number; the arc takes the closest note standing where its
  ink ends. `[C39]` a tie is drawn opposite the stems and ends at one staff position -- 2026-12-12: the side never
  decides; 2026-11-24: "the same notes" means the same sounding pitch. `[C17]` no shape test can tell a whole rest from
  a half -- 2026-12-15: above the line a half, below it a whole, whichever line. `[L28]` a whole-bar rest is centred --
  2026-10-29: "The whole doesn't need to be centered". `[C45]`, `[C47]` (dynamics): narrower than the 12-15 and 12-22
  page facts.
- ONE PAIR INSIDE PAGE-FACTS FOR A HUMAN TO READ: line 234 (an articulation belongs to the note whose notehead side
  faces it, opposite the stem) beside line 259 (2026-12-22: the note on its stem, whatever its pitch). The manager's
  reading (ours): not a contradiction -- the first says which side it is printed on, the second which note takes it --
  but line 234 should say so. And the quote at line 177 is not found word for word in DECISIONS.
- RULINGS IN DECISIONS THAT ARE IN NEITHER page-facts NOR THE REGISTRY (found by headline grep over 492 lines, not a
  full read): 2026-11-18 a beam is always a straight line, never an arc shape; 2026-11-20 a clef claims only its own
  ink and a mid-line treble clef needs its spiral; 2026-11-22 "A clef is read, never assumed"; 2026-12-15 a system that
  prints no instrument names has the staves of the one above, "not a strict rule"; 2026-12-15 two instruments sounding
  the same note name do not always carry the same accidental; 2026-12-21 the arc carries the accidental (the DECISIONS
  line itself says the wording is not agreed).
- CONSTANTS IN STAGED WHOSE COMMENT SAYS "CONVENTION" (a regex sort, not hand-checked): 168. Name a registry tag 8;
  cite Sean with a date 68; a looser pointer 65; no pointer at all 27.
- WHERE THE CODE DOES NOT DO WHAT THE CONVENTION'S WORDS SAY (the probe read the code, traced no page; each goes to the
  ledger under its own name): (1) the tie binder's accidental state -- `ownership._accidental_state` finds a printed
  sign by the sign box's centre against the head box's centre, and `_two_note_reading._column` pairs end heads by box
  centres (the place itself is read from ledger lines; the sign beside it is not). (2) Stem to head by box: `geometry.
  stem_touches_head` (box overlap plus 0.12 of a head, "NOT CONFIRMED WITH SEAN"), a 0.3 box-gap number that cites
  "every stem touches a notehead", and a flag joined to its stem by a 0.8-space box gap -- against his 2026-11-18
  "joining goes by ink". NOT TRACED: whether the page-ink stem path (ON since 12-12) bypasses them. (3) The old rest
  reader by "which line" still answers where the 12-15 line-and-side reader abstains ("today's reading stands"). (4) A
  note called off the staff by box-centre distance in `notehead_precision` (lane 2.635's ground, landed 12-23: not
  re-checked against it).
- FOLLOWS ITS CONVENTION (read in code): a whole rest is the bar; stems up right, down left; one value per stem on wind
  staves and not on strings (three docstrings drop the string exception: wording only); a tie carries the accidental;
  the nearer arc is the tie; a far head placed by ledger lines. NOT VERIFIED in code: the dot always in a space; an
  eighth only on evidence; measure locally.
- SIZED PROPOSAL (the probe's): do NOT wire the registry into readers. (a) Decide which document is the home: either
  section 5's same-commit rule names the registry too, or page-facts is the single home and the registry is marked
  historical -- the probe leans to the second (no reader needs it). (b) A cheap check, about an hour: every page-facts
  bullet carries a dated ruling and its quote is found word for word in DECISIONS -- today 102 of 113 dated (undated:
  lines 131, 137, 234, 389, 419, 422, 535, 536, 538, 600, 671) and 67 of 68 long quotes found. (c) The check the code
  read proposed ("a constant that says convention must name a registry tag") cannot be met for any ruling after 10-14;
  aimed at "names a page-facts bullet or a DECISIONS date" it flags 27 today.
- THE MANAGER'S READING (ours): not a lane. Three pieces of upkeep, none started: the nine stale registry entries and
  the six rulings missing from page-facts are doc corrections from his own dated words (held for one upkeep pass when
  the other code-read probes are back, so the docs are edited once); the home of the conventions is a one-line
  decision; the four code gaps go to the ledger and to Probe CL / CR / the second code read where they overlap.
- NOT VERIFIED (the probe's): about seven of the ten deciders were read; no page crop, no gather; whether any beam
  reader assumes straight beams.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CQ/` -- `entries.txt` (every registry entry),
  `heads.txt` (DECISIONS headlines 11-15 to 12-24), `consts.json` (the 168 constants, sorted).

## Probe CL: an answer from the box after the ink reader refused -- counted, and NOT A LANE (2026-12-24, dispatched 20:27, back 20:34 by the machine clock; Opus, read-only, eight minutes; the code read's suggestion 4; STAGED; the probe's numbers from the saved records' own rows, NOT re-run by the manager and its two sheets not opened by him; the full-size Litolff truth is carried and not approved; bars paired by cell number)
- CAUSE (the probe's): for a head's place the record mostly DOES say which reader answered -- inside the staff
  `head_place_refused` on the ink row; beyond the staff the "how" word inside `ledger_reason` plus `box_source`. The
  suggestion assumed the file could not tell the two readers apart; for notes it mostly can, though beyond the staff
  the word is buried in a reason string.
- PROCESS LESSON (the probe's): before sizing "the file cannot tell", grep the record for the reader's reason words.
- THE LIST ON TODAY'S TREE: the head's place inside the staff (`gather._ink_place_as_today`): ink refuses, the box
  centre answers; the record says so; written blue where two or more places are near, else plain. The line of a head
  beyond the staff (`ledger_grid`, ink then box): the record says so only inside a reason string; always written
  plain. `far_head_reader.frame_lines_for_head` falling back to the grid line: counted only in a process-wide tally,
  never on the record. The three `local_lines` copies and `key_object.local_line_shift`: no word, reach about 0 (Probe
  AZ). The shared measure extractor keeping the staff-wide lines: a flag set on the cell and read by nothing. Dots:
  the record says ink or grid (36 grid rows on the four records). Arcs: says so on about a third. Signs and rests are
  box-first, not a fallback (Probe BC's ground). Stem x: not checked.
- THE COUNT THAT WAS NEVER MADE (written notes on his nine pages, place only, right / wrong):
  inside the staff, ink answered, plain -- Litolff 2509 / 16 (0.6%), Brahms 957 / 2 (0.2%);
  inside the staff, box answered, plain -- Litolff 10 / 0, Brahms none;
  inside the staff, box answered, already blue -- Litolff 180 / 2, Brahms 5 / 0;
  beyond the staff, first reader, plain -- Litolff 482 / 9 (1.8%), Brahms 208 / 0;
  beyond the staff, any fallback, plain -- Litolff 335 / 14 (4.0%), Brahms 70 / 1 (1.4%), of which the line found on
  the box 128 / 6 and 57 / 1, and an ink line under the detector's box 206 / 8 and 13 / 0.
- WHAT IT SHOWS: inside the staff the fallback is already handled (since 2.593 the box answers plain for ten Litolff
  notes, all right). Beyond the staff, BLACK heads whose line was found on the box are about three times worse than on
  the ink (Litolff 79 / 4 against 543 / 8); HOLLOW heads are no worse (49 / 2 against 146 / 9); Brahms shows no
  difference anywhere.
- THE PROBE'S LOOK AT THE PAGE (all 15 fallback wrongs and all 9 first-reader wrongs, two sheets): about 9 of the 15
  are one head of a stacked pair or close chord with the box on part of two heads -- their first cause is how heads
  are grouped (Probe CG, lane 2.631), not the box line. Some may be faults in the carried truth (Oboe 111).
- BLUE, SIZED: every fallback beyond the staff blue -- Litolff 335 right notes turned blue to mark 14 wrong, Brahms 70
  for 1. Only "line found on the box" -- 128 for 6, 57 for 1. Not worth it. For the record, the cost already paid: 166
  hollow heads inside the staff are blue today from the box fallback, against 1 wrong.
- WHAT IS WORTH DOING (words in the record, no value changed; proof = a byte-identical written file on both
  publishers): file `line_how` (ink or box) and the ink reader's own reason as words on the far head's row; file the
  cell's "lines found locally" flag; optionally a per-head word where the grid line answered.
- THE MANAGER'S READING (ours): not a lane, and closed as a reach claim with a real count. The hygiene words wait for
  Probe CR's answer (which check would read them); the three-times-worse black heads beyond the staff go to the ledger
  under head grouping, where nine of the fifteen already belong.
- NOT VERIFIED (the probe's): the records are the 12-21 / 12-22 gathers re-adjudicated on main, so GATHER landings
  since are not in them; not run on Novello, the measure extractor's rate, arcs or stem x.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CL/` -- `ext.py`, `score.py`, `cls.py`, `cls.txt`,
  `rows_cls.json`, `crops/far_fallback_plain_wrong.png`, `crops/far_first_plain_wrong.png`.

## Probe CM: does any fixed shape or size cost marks on his pages -- NO; one third-publisher lead sent back for a second round (2026-12-24, dispatched 20:27, back 20:35 by the machine clock; Opus, read-only, eight minutes; the code read's suggestion 6; STAGED; counted from today's recount by cause (`ledger-1224`, tree 84faca515) by the reason each reader filed; the probe's numbers, NOT re-run by the manager, its sheets not opened by him; the full-size Litolff truth is carried and not approved)
- CAUSE (the probe's): none of the fixed sizes on the code read's list is the first cause of more than two of his marks
  on either publisher. The size refusals that fire on his pages hit things that are not his marks. His marks are lost
  at joining (a sign whose ink is one piece with a barline, a stem or a neighbour; a dot taken from the wrong ink), at
  binding, or at a slid beat. The one fixed size that did lose marks -- the C clef's bar width and bowl fill -- lane
  2.624 fixed and landed on 12-23.
- PROCESS LESSON (the probe's): the idea came from a list of constants, not from a count; one pass over the ledger's
  (stage, reader, reason) groups settles it in ten minutes (Probe BC's lesson again). A constant from one plate is a
  risk on a NEW publisher, not a loss on ours.
- BY KIND (full-size Litolff seven pages / Breitkopf two pages / Novello, no truth, record older than 2.624): sharps
  and flats -- 0 lost at a size test on any (13 and 4 lost as "no sign read"). G clef 0. C clef -- fixed; today's
  ledger still has 4 clef losses and 2 extra tenor clefs on Litolff, not traced. Rests -- 0 at a size test (1 at the
  narrow box, 6 never boxed; Breitkopf's 3 are a beat slide and two whole-bar rests written as four beats). Dots -- 4
  extra and 2 not joined on Litolff, two of the extra beside a 4-5 px speck where the page's dots are about 13 px;
  Breitkopf 1 lost, 1 extra. Flags -- 0 at size. Whole notes -- no test; never boxed on Novello (a detector gap).
  Barlines 0. Stems -- none filed under a width reason. BLACK HEAD BOX too narrow (a 1.0-space floor on the box width,
  not on the code read's list): 13 refusals and 0 first losses on Litolff, 0 on Breitkopf, 82 ON NOVELLO, 76 of them
  on page 8, not looked at on the print.
- THE 17 "NO SIGN READ" LOSSES, looked at by the probe on one sheet: most are a sign whose ink is one piece with a
  barline, a stem or a neighbouring sign (about 4.4 spaces tall as a piece); the few standing apart measure inside the
  fixed bounds (flats 2.2-2.7 spaces against a floor of 1.72 and a cap of 3.19). The cause is separating the ink, not
  size -- Probe CJ round 2's ground ("sign printed, never read").
- THE THREE LINES: not written -- at most two marks on one publisher per kind (the two speck dots, Litolff only).
  `Q.PAGE_SIZE` has no dot row; a page can give as few as 5-6 boxed dots.
- THE MANAGER'S READING (ours): on his two publishers this is closed with a count. On a third it is not: 82 refusals at
  a fixed head width on Novello is exactly where a number fitted on two plates would bite. Sent back for one round on
  that alone (sheet of all 82, both ways, a dry run with the page's own width), per his "send them back for more
  rounds ... unless it's obvious that there will be no progress".
- NOT VERIFIED (the probe's): that the two extra dots came from the specks (the mini-records are gone); the ink sign
  reader was not replayed at the 17 lost signs; the whole-bar rest crops `wr_*.png` are mis-placed -- ignore them.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CM/` -- `crop.py`, `signs.py`, `dots.py`,
  `crops/lost_signs.png`, `crops/dot_*.png`, `crops/rests3.png`.

## Probe CM, round 2 -- CLOSED: the 82 narrow black-head refusals on Novello are not heads; six whole notes are lost there for another cause (2026-12-24, back 20:50 by the machine clock; the same Opus agent, read-only; STAGED ADJUDICATE, `notehead_precision._too_narrow`; the probe's look at sheets of all 82 boxes on pages it rendered itself, NOT opened by the manager; the Novello record is of 12-22)
- CAUSE (the probe's): 73 of the 82 boxes are not noteheads -- 51 are the bumps of a wavy trill line on page 8, 17
  tremolo slashes on a half note's stem, 2 beam ink, a dynamic f, a rest or flag, a speck. The other 9 boxes sit on 6
  real WHOLE notes, each box covering part of one, and all 6 notes are missing from the written file. The width test
  is right to refuse those boxes as black heads; what loses the notes is that nothing boxes or reads a whole note as a
  whole note (Probe CH round 3's gap), not the 1.0-space number.
- PROCESS LESSON (the probe's): a refusal count at a fixed number is looked at on the print before it is called a size
  loss. The boxes were narrow because they held a fragment, not because Novello prints narrow heads.
- INK OR BOX: the test divides the detector BOX's width by the staff space. A box value.
- THE OTHER SIDE: 476 black-class boxes on those three pages pass and are kept; the written file holds 561 notes there.
- THE PAGE'S OWN SIZES (already filed on the record): black head 1.21-1.27 spaces wide (12, 34, 80 clear lone heads on
  pp 4, 5, 8); whole note 1.94 from 6 on page 8, too few on pp 4 and 5. The refused boxes on the whole notes are
  0.64-0.82 wide. DRY RUN with the page's black width in place of 1.0: reads 0 of the 6.
- VERDICT: not a lane for the width test, on any of the three publishers. TO THE LEDGER under its own cause: a whole
  note never boxed or read as a whole note -- 6 lost on three Novello pages; its size is on file and no reader asks
  it. (The second code read, out tonight, has "never seen" as its first door.)
- NOT VERIFIED (the probe's): its rendered pages agree with the pipeline's ink map on about 55% of ink pixels (another
  threshold; the boxes land on their marks in every tile); "tremolo" is its reading of the shape.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CM/r2/` -- `narrow_0..2.png` (all 82), `hollow9.png`
  (the nine boxes on whole notes, written notes in blue), `boxes.json`.

## Probe CK: the blue flats are not "a bowl read as a second upright" -- they are the lower flat of a chord, read together with the stem of the sign above it (2026-12-24, 20:23-20:39 by the machine clock; Opus, read-only; Sean: *"Send an agent out on 7"*; STAGED GATHER, `accidental_family.read_type`; the probe's numbers, NOT re-run by the manager, who opened one sheet -- `probe-CK/crops/bra_stacked.png`: Flute 61, Flute 62 and Oboe 62 each show a flat with another sign's upright standing above and to its right inside the reader's reach, and Viola 13 the foot of the p of *pizz.*; the full-size Litolff truth is carried and not approved)
- CAUSE (the probe's): on his nine pages NO right flat is written blue because its bowl was read as a second upright.
  All 8 right blue flats with two uprights are on Brahms pp 1, 4, and the second "upright" belongs to another mark above
  and to the right: seven are the lower flat of a chord with the upper sign's stem (Flute 61, 62; Oboe 62; Clarinet 61
  twice; Violin 61, 62), one is Viola 13 under the p of *pizz.* The sign's ink is grown upward along a stroke only
  partly in the box (`ink_members_and_extent`, 1.0-1.9 spaces in 7 of 8); the reader then sees two uprights with the
  right one far higher, says "unclear", and the flat is written blue with the detector's flat as its only candidate.
- PROCESS LESSON (the probe's): the blue-guess study named the situation from the reason word without cropping the
  sign. Crop first, and count by the reader's own branch.
- THE BRANCH THE STUDY NAMED (a bowl-sized second stroke) does fire, but every right flat it fires on is a twin copy
  boxed in the neighbouring staff's strip that never reaches the file; the one blue flat it writes on his pages
  (Litolff Bassoon 170) is a natural on his page; on Novello two of its three are heavy naturals labelled flat. "Bowl
  or faint natural" is a real doubt and stays blue (his 2.247 r3 ruling).
- BOTH WAYS, by the reader's own branch (Litolff full size / Brahms): blue flats with the second upright higher 0 / 8,
  all right. Blue signs that are not flats in that branch: 6 Litolff sharps, all right (a Litolff sharp's own right
  upright stands up to about 0.6 of a space higher: a publisher's shape past a cut measured on Brahms) / 0. Blue flats
  in the bowl branch 1 wrong / 0. Flats written plain today: 74 right, 1 wrong (Clarinet 155, a filled natural), 5 not
  judged / 92 right, 0 wrong, 12 not judged.
- THE RULE (the probe's words, OURS, not his): a flat is one upright with its bowl at the foot on the right. An upright
  beside it whose top AND foot both stand more than a space above the flat's own is the stem of another sign above --
  the next flat of a chord, or a letter: set it aside and read the sign from what is left. Never a natural (its second
  upright starts lower and hangs below); never a sharp (its uprights stand level). It may only CONFIRM the detector's
  flat: if what is left reads as anything else the sign stays unclear and blue. "More than a space" rests on two
  plates, so the rule narrows until a third publisher confirms it.
- DRY RUN (outside the pipeline, on the reader's saved features, the page ink and crops; the exact re-read could not
  be run -- the record keeps a sign as one stroke without its parts): Brahms turns 8 blue flats plain, all 8 right;
  Litolff 0; Novello 0. Wrong signs turned plain 0; right readings changed 0; invented 0. Whole-movement reach, an
  upper bound: Brahms about 20, Litolff about 1 -- far below the study's guess of 15 and 25.
- MARGINS (how far each stands from the one-space bar): the nearest that passes, Brahms Flute 62, by 0.13 of a space
  (thin); the nearest sharp, Litolff Cello 220, 0.56 short; Novello's second key flat 0.13 short; the filled naturals
  of Probe CJ cannot fire (each read with one upright); Bassoons 49 and 52 are 1.19 and 1.0 short.
- WHERE A BUILD WOULD GO: GATHER, `accidental_family.read_type` (the two-upright branch) with a guard in
  `ink_members_and_extent`; nothing at ADJUDICATE. Too small for its own lane; it belongs inside the sign lane (2.638)
  beside Probe CJ's work on a sign's kind.
- SIDE FINDINGS FOR THE LEDGER: two signs written plain natural where the carried truth says flat (Litolff Bassoon 84,
  Clarinet 221) look like naturals to the probe -- the carried truth may be wrong there (Bassoon 84 is already a truth
  question). Litolff's 6 right blue sharps sit just past a stagger cut measured on Brahms.
- NOT VERIFIED (the probe's): the exact re-read; Novello signs joined to notes by nearness; the whole-movement figure.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CK/` -- `table.py`, `extract.py`, `rule2.py`,
  `rows_rule.json`; sheets in `crops/`: `blue_flats.png`, `bra_stacked.png`, `bra_stacked2.png`,
  `bowl_sized_and_A.png`, `nov_bowl_sized.png`, `plain_wrong_and_controls.png`, `filled_naturals_vs_flats.png`.

## Probe CP: the frozen reader's helpers and numbers inside the product path -- NOT A LANE; one real fault found in the LilyPond writer (2026-12-24, dispatched 20:27, back 20:41 by the machine clock; Opus, read-only; the code read's suggestion 9; main 8408eb573; the probe's counts and replays, NOT re-run by the manager, nothing opened by him)
- CAUSE (the probe's): the code read counted what STAGED imports from LEGACY. An import is not a decision. Most of
  these numbers sit where no real case falls near them, or a newer STAGED reader answers first. None is a pixel number
  fitted at pocket size: each is in staff spaces, notehead widths or head heights (one 30 px fallback in chord grouping
  fires only in a bar with no noteheads).
- PROCESS LESSON (the probe's): before calling a constant "still deciding", count the cases near its boundary on the
  truth pages, or switch it off in a replay and see whether the file is byte-identical.
- ONE BY ONE: the articulation reach (0.75 of a notehead width, a box gate): about 40 boxed marks on the four truth
  records; it cuts 1 and hides a nearer head in 2; lane 2.641 leaves it unchanged. `_stem_direction`: answers every
  stem direction read from the stem's own length; where the stem ends at its heads a tie falls to "down" -- a rule-8
  fault already known (2.386 r3: 15 heads; its guard is built and OFF). Chord grouping by box centres within 0.6 of a
  head width: the cut sits in an empty valley (16 of 5,678 heads near it on Litolff, 8 of 2,546 Brahms, 10 of 876
  Novello). The clipped-notehead limit: 147 refusals on full-size Litolff, 147 right (143 overlap a head written from
  another box; the probe looked at the other 4). The low-confidence far-head rule and three ledger tolerances: 0 fires.
  Legacy slur pairing: replayed switched off -- 0 slurs from it on f013, f0259, f078 and Novello, the file
  byte-identical on f078 and Novello (Brahms not checked). The legacy arc-owner constants settle 309 of 378 Novello arc
  owners as "keep the home staff" and move none. The `_mxl_*` writers and parsers are formatting.
- THE WRITER'S DEFAULTS (rule 8): `clef or "treble"` reached 0 times (nine truth pages, Novello, eight whole-movement
  files). `duration_type or "quarter"` 0 visible (about 10,400 rests agree with their length). **`key or {}` REACHED 3
  TIMES ON NOVELLO, WRITTEN PLAIN**: Horn 1 at its first bar, Horn 2 and Trumpet at bar 8 -- the key reader abstained,
  nothing filled it, and `nov.ly` writes C major with no colour and no mark (36 bars, 42 notes; C happens to be right,
  those staves print no key). The MusicXML writes no key and no mark there either, so the old key carries on silently.
  2.619 counted 0 because it did not count Novello. On the truth pages and the whole-movement files: 0.
- A SECOND GAP, FROM THE CODE ONLY: `staged/lilypond.py` never reads `key_from_bar`, so the PDF ignores every key
  change printed inside a line, read or unread (2.380). On the Brahms movement the MusicXML reads a change at bar 189
  on 7 staves and marks 2 more red "key?"; the LilyPond PDF would keep three flats there, unmarked. No whole-movement
  .ly is on disk to confirm it.
- THE ONE BUILDABLE ITEM (the probe's): a small EXPORT fix in `staged/lilypond.py` -- a staff with no key read is
  written as MusicXML writes it (no key, a red "key?"), and `key_from_bar` is applied with its marks. Values on his
  truth pages that pass through it today: 0. Proof nothing right moves: every LilyPond bar whose run has a key read is
  byte-identical. NEVER C major for a key nobody read.
- NOT VERIFIED (the probe's): where about 135 of 1,204 Brahms slurs not from the page binding come from; arc-owner and
  stem-direction counts on the truth pages; the mid-line key behaviour (read in code only).
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CP/` -- `keys2.py`, `midkey.py`, `rests.py`,
  `artic_gate.py`, `chord_gate.py`, `slur_arm.py` (outputs in `slur/`), `clipped_orphans.png`.

## Probe CR: which of our rules the tree could check, and where each written value comes from today (2026-12-24, 20:29-20:43 by the machine clock; Opus with one reading sub-agent, read-only; the code read's sections A.5 and C; STAGED; counted on the 12-22 gathers and main's unset written files `l2637c/reads/*.unset.*`; the probe's numbers, NOT re-run by the manager; it looked at no page image; the full-size Litolff truth is carried and not approved)
- CAUSE (the probe's): the record cannot say where a written value came from. A verdict's `used` list names the mark's
  box and earlier verdicts, never the ink measurements the reader took (1789 of 2135 decided lengths on f078 and 2868
  of 3031 on Brahms list only a verdict and the box). Where the source can be told at all it is from loose words each
  reader invented (`head_place_from_ink`, `ink:` inside a reason, `page_binding`, `flag_read_from_its_ink`); for about
  half the kinds of value there is no word at all.
- PROCESS LESSON (the probe's): every box answer found in the last ten days was found by a person (his "Why do the 76
  still use the box center?!", Probe BA, the tie binder, the 2.639 audit). A rule the tree is to enforce needs a closed
  source word on every row a written value is read from; a check can count words, it cannot read intent.
- A HEAD'S LINE OR SPACE, COUNTED (written notes on his pages; wrong = letter or octave; Litolff / Brahms): inside the
  staff by its own ink 2874 written, 19 wrong (16 plain) / 1054, 4 (3). Inside the staff, ink refused, the BOX CENTRE
  answers 151 (139 blue), 13 wrong (0 plain) / 10 (all blue), 1. Beyond the staff, ledger line found on the head's ink
  773, 19 wrong (15 plain) / 238, 0. Beyond the staff, ledger line found at a BOX EDGE 169, 10 wrong (8 plain) / 61, 1
  (1 plain). A box answer is wrong three to twelve times as often; inside the staff it is nearly always blue and so
  says so; beyond the staff it is written PLAIN (144 Litolff, 60 Brahms notes) and nothing in the file says so.
  (Probe CL counted the same ground tonight by another split and reads it the same way.)
- THE OTHER VALUES, FROM THE CODE (not scored right / wrong): head kind -- the detector's class decides hollow and
  whole; only a black-classed head is asked about its ink; no word. Beam count -- ink. Flag -- box asked first, ink
  last (f078 67 by box, 106 by ink; Brahms 400, 573). Stem join -- box contact first (Probe AQ closed it). Dot's place
  -- the box centre, though the flow map tags the reader `box+ink`. Dot's note -- box edges, no word. A sign's height
  -- the top and bottom of an ink-grown box times a fixed fraction (1199 + 116 signs on Litolff, 651 + 140 Brahms). A
  sign's note -- box edge, no word. Rest place -- box top and bottom. Arc kind (decided arcs, 12-23 records): by page
  binding 314 / 658, by heads under the box's span 21 / 55, BY THE DETECTOR'S CLASS ALONE 560 / 1162. Dynamic spelling
  and bar -- letter boxes joined by box gaps, no word. Articulation's note -- box-centre distance, no word. Chord
  grouping -- box centres, then seconds by ink. Clef -- box first, though the flow map tags it `ink`. Key -- boxes,
  then raised or replaced by ink. Meter -- ink.
- EACH RULE, CAN THE TREE CHECK IT: "boxes identify; the ink is read" -- partly: a registry of each written value to
  the word that says ink or box (a value with no word is a finding: about 7 today) plus a table over any record; it
  cannot see a reader that writes "ink" and answers from the box. "Measure locally" -- only through words already
  filed (Probe AZ: 0 lost). "GATHER decides nothing" -- a box whose reader filed no row; boxes GATHER made or renamed
  (1013 on the four records). "A refusal says how close it came" -- refusals carrying a margin: notehead 30 of 219 on
  f078 and 468 of 550 on Brahms; length 4 of 183 and 23 of 504; a narrow box taken as an eighth rest 0 of 17 and 0 of
  352. "INFER chooses only among a reader's own candidates" -- confirmed unchecked for an ABSTAINED prior. "EXPORT
  raises rather than drop" -- a conservation count over every kind (2.640 marks five kinds). `export_coverage` -- make
  "no fixtures" fail. NOT MECHANICAL: whether a box only identified or answered inside a reader that carries a word;
  a probe counting on its own map.
- RANKED BY WHAT THEY WOULD HAVE CAUGHT IN TEN DAYS: (1) a source word per written value with the record table -- the
  76 box-centre heads, the 506 of 601 hollow heads placed by box centre, far heads at the box edge, the sign's height
  from its box, the tie binder comparing box centres; (2) seen-and-written conservation over every kind -- 2.639's
  dropped marks, the nine hidden Brahms accents; (3) the ink-twin seam test generalised -- 2.593 r14, 2.636. The
  others would have caught nothing found this week.
- SIZED PROPOSAL (the probe's; each needs a roadmap item, none built): A, a `provenance` registry and record command
  (flags today 216 plain notes placed by a box on nine pages, 9 of them wrong, and every dot, sign, articulation,
  dynamic and rest place as box); B, seen-and-written conservation over every kind; C, `export_coverage` cannot pass
  empty. The open-findings number would RISE by about 14 and then fall as each value gains a word or a writer.
- SIDE FINDING: at main 8408eb573 `python3 -m tools.omr.staged.check` gave 263 open and status BROKEN --
  `staged.reach` reports an unregistered module, `tie_or_slur_by_ink.py` (2.637), and `staged.inventory` 29 open. The
  manager's own run on today's main: the module is registered since the 2.637 landing (reach.py:506, main a79eb67bb); the whole check was still running when this was filed -- its number goes in the ROADMAP 2.601 note when it ends.
- NOT VERIFIED (the probe's): no page looked at; the arc, flag and margin counts are from 12-23 records older than
  main; the sub-agent's classification of kinds other than head place, far head, sign and INFER.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CR/` -- `place.py`, `place_table.txt`,
  `place_wrong_cases.json`, `used.py`, `used_f078.txt`, `used_br014.txt`, `check.txt`.

## Probe CO: old readers, dead switches and comments that say the opposite of the code (2026-12-24, dispatched 20:27, back about 20:45 by the machine clock; Sonnet, read-only; the code read's suggestion 8; counted on a pinned copy of main e4e268abc; defaults found by CALLING each switch's own function under a clean environment; the probe's lists, NOT re-checked by the manager)
- CAUSE (the probe's): a landing flips its switch and rewrites that one function's docstring; the comments in the
  other files stay ("built OFF", "default OFF", "NOTHING READS THEM"). 2.619 fixed 142 such lines on 12-22; five
  landings in two days put about 45 back. `flow_map`'s stale-text check reads docstrings only, one pattern, and skips
  any switch whose predicate reads two flags: it reports 0 today. Its "old reader beside a new one" list is typed by
  hand and covers 2 of 32 marks.
- PROCESS LESSON (the probe's): "retire as you land" means the landing deletes the opt-out arm; failing that, a check
  must compare every stated default with the value the code returns.
- THE SWITCHES: 384 read in STAGED (358 on 12-21): 328 ON, 49 OFF, 7 value options; 26 new since 12-21, 25 of them ON.
  The 12-21 count was wrong twice (`OMR_PAGE_ARCS` is ON; `OMR_KEEP_REFUSED_WORD_READINGS` is effectively ON).
- SAYING THE OPPOSITE OF THE CODE: about 45 comment lines on 20 switches (listed in the probe's report, kept in
  `probe-CO/stale_now2.json`: the slash reader, seconds on one stem, the staccato dot on its own, the page arcs, the
  cut-off piece, the beam that keeps a head black, and older ones; four say ON where the code is OFF); three rows of
  `docs/flags-2026-09.md` (lines 233, 529, 802); ROADMAP rows 2.274 ("built OFF, not merged": the page arcs have been
  ON since 2.305) and 2.306 (stops at round 19; rounds 20-25 are on branches, not on main); seven more rows say "built
  OFF" beside an ON switch, not checked one by one.
- OLD READERS THAT STILL RUN (all seven on `flow_map`'s list can run with today's defaults): the older tie pairing is
  still the main writer of ties -- decided record tie pairs 390 / 226 / 479 / 476 on f013 / f078 / f0259 / br014, of
  which the page-ink reader replaced 131 / 101 / 210 / 191, leaving about 917 of 1,571 (58%) through the older pairing
  (arithmetic across two dates: NOT VERIFIED). "The page reader stands alone" (2.305) is true only of detector arc
  boxes.
- WHOLE MODULES BEHIND OFF SWITCHES (2,761 lines): `page_stems.py` 1,104 (2.306, built and waiting; the cell join
  answers every stem today); `positions.py` 834 (a dead producer whose one reader is starved); `page_beams.py` 418
  (producer dead, two helpers live); `export_unison.py` 263 (OFF since 11-03, waiting on his tile); `second_hollow.py`
  142 (parked ten weeks). NOT behind OFF switches, against the 12-21 list: `page_arcs.py` (its own docstring still says
  "default OFF ... NOTHING READS THEM"), `page_claim_names.py`, `head_extent.py`, `head_ink.py`.
- THE RETIREMENT LIST. SAFE NOW (unreachable with today's defaults; written values passing through on his pages: 0):
  the detector-box arc tail in `export._place_arcs` and its opt-out arm; `positions.py` and the dead band read; the
  `OMR_VERTICAL_RUNS` producer. Proof without a gather: re-adjudicate and re-export the saved truth records and Novello
  with the code removed and compare the three written files byte for byte (not run). NEEDS A DECISION: the older
  tie-pair and arc-kind path (about 960 lines; it still writes most ties); `cluster_marks` and `page_marks.link`;
  `page_stems.py` (keep waiting on a proof read, or let it go); `second_hollow.py`; `meter_ocr_at_bar`; the
  `OMR_SYSTEM_ARCS_ERASE` branch. LEAVE (built OFF, awaiting a read): `page_beams`' producer, `export_unison`'s tie
  voice, `OMR_HEAD_OWN_ROWS`, `OMR_STACK_TWO_HEADS`, `OMR_STEM_STUB_CUT`, `OMR_REST_WIDTH_FLOOR`,
  `OMR_ONE_LINE_STAFF_COUNTED`, `OMR_PAGE_CLAIM_TAKES_ITS_STROKES`.
- THE ONE CHECK (the probe's): `stale_default_text` in `staged/check.py` -- call every switch's own function under a
  clean environment, then scan every comment, docstring, flags-doc row and ROADMAP landing note that names it; a
  statement of OFF with no "landed ON" in the same sentence fails when the value is ON, and the reverse. In the fast
  tier it would have failed each landing of 12-23 and 12-24 at once.
- NOT VERIFIED (the probe's): the 58%; the seven old readers re-derived from `flow_map --gaps`, not re-read; no
  re-adjudication run, so the byte-identical proofs are plans; the seven further ROADMAP rows.
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CO/` -- `final_defaults.json` (every switch and its
  default), `stale_now2.json`, `F.json`, `runtime.json`, `tree/`.

## The seven code-read probes, read together (the manager's, 2026-12-24 20:47; ours)
- NONE IS A LANE ON NOTES. CL, CM, CP and CQ each closed their suggestion with a count; that is four dead ends we did
  not walk into with a build.
- WHAT THEY SHARE: the product cannot say, for a written value, whether ink or a box answered (CR's cause; CL found
  the word buried in a reason string; CQ and CR both found the tie binder and the stem join comparing boxes; CO found
  that most ties still go through the older pairing). One small tool closes that family: a source word per written
  value and a table over any record -- 216 plain notes placed by a box on his nine pages today, 9 wrong, and the rate
  three to twelve times the ink's.
- THREE SMALL BUILDS THEY POINT TO, none started: (1) the LilyPond writer never writes C major for a key nobody read,
  and follows a key change printed inside a line (CP); (2) a check that fails a landing whose comments and docs still
  say the opposite of its switch, with tonight's 45 lines corrected and the three "safe now" dead pieces retired
  (CO); (3) the source word per written value and its table (CR, with CL's record words).
- TO THE LOSS LIST BY CAUSE: six whole notes on Novello that nothing reads as whole notes (CM r2); black heads beyond
  the staff placed at a box edge, written plain (CL, CR); arcs whose kind is the detector's class alone, 560 on f078
  and 1162 on Brahms (CR; cf. 2.637's 54 / 19 / 5 on the truth pages); the stem that ends at its heads read "down"
  (CP; 2.386's guard is built OFF); three Novello staves written in C major with no key read (CP).

## 2.638 final: a sign read by its own ink goes with its note -- nine pages scored, SENT TO LANDING (2026-12-24 20:50; the lane's scoring round, read-only, on its final head c56b5b572; the manager scored the nine saved comparisons himself -- no counted kind moves on any page, as it should when wrong plain notes turn blue -- and read the judged totals in both arms)
- CAUSE (the lane's): many signs are boxed and read, then refused or left unowned (a key-sign marker, a fused column,
  no head beside it). Where the sign's ink clearly reads sharp, flat or natural at a line or space, the reading was
  dropped and the note after it written plain at the wrong pitch. STAGED now keeps the reading, ties it to the note
  level with it just after it on its own staff, and writes that note blue with both readings.
- PROCESS LESSON (the lane's): a test that compares only hashes, with the rows they were made from thrown away, can say
  "differs" and never "where". Keep the rows, or compare row by row with `claim_order_replay.compare_records`.
- WHAT MOVED, switch unset against ON, per page: full-size Litolff p3 Clarinet 101 (we wrote B-flat, the print has
  B), p7 Violin 218 (C for C-sharp) and Oboe 231 (A-flat for A), p8 Bassoon 263 (B-flat for B), p9 Viola 298 (F for
  F-sharp); Brahms p4 Bassoon 64 (C for C-sharp): six wrong notes plain -> BLUE. Litolff pp 1, 2, 5 and Brahms p1: no
  change. Right notes turned blue 0; right -> wrong 0; unwritten -> wrong 0; red bars and unwritten notes unchanged.
- JUDGED, both arms the same: f013 2 right / 5 wrong, f0259 3 / 5, f078 1 / 1, br014 77 / 9.
- BLUE OVER THE WHOLE FILES (truth pages and the others in each record): br014 237 -> 239, f013 328 -> 329, f0259 415
  -> 416, f078 234 -> 238. The extras off his truth bars are NOT checked (among them Brahms p0 bar 5).
- "REAL UNSET GATHER DIFFERS FROM STRIPPED", explained as far as it goes: re-adjudication is deterministic (it
  reproduced the saved hashes exactly); 18 gathered rows carry the machine's clock and memory and must differ between
  any two gathers; no verdict carries a clock. So the verdict hashes differ because some gathered rows differ between
  two separate gathers of the same pages -- which rows is NOT named (the ON gather was deleted). The written file, the
  symbols, the signs and the judged scores are byte-identical. To the ledger under its own name: two gathers of the
  same page are not row-for-row identical, cause unknown.
- INK OR BOX: the sign's kind from its own ink; its line or space from its ink body against the five lines at its own
  x; its note the one level with it just after it. The box only says where to look.
- THE GATE: fast tier with the switch ON 14,915 passed / 0 failed (head db609e01c, which differs from the final head by
  one ROADMAP line). With the switch unset the written files were byte-identical to main's.
- LEFTOVERS, BY CAUSE: a sign absorbed into another box's ink (Oboes 21, lost); fused columns; the unchecked blue
  notes; NOVELLO NOT RUN on this lane. AFTER LANDING: Probe CK's stacked-flat rule (Sean: *"Add once it has landed"*).
- FILES: `/private/tmp/claude-501/s/939606582134/scratchpad/l2638/fresh/` -- `fs.p{1,2,3,5,7,8,9}.json`,
  `bra.p{1,4}.json`, `judged.<rec>.{fon,funset}.txt`, the written files `<rec>.{fon,funset}.*`, `vscan.out`.

## Second code read: where a note is lost (2026-12-24 20:58; Fable agent, read-only; full report `code-read-2-2026-12-24.md` beside this file; the manager checked three code lines and one sheet of six notes, none of the counts)
- CAUSE (the agent's): on his nine pages 34 Litolff and 9 Brahms notes are missing by first cause (a further 23 and 10
  hang on an earlier loss in the same bar), and they leave through three shared doors. (A) A head is refused in favour
  of another box or mark and nothing checks that the other one is WRITTEN: 17 | 3 lost of 1,033 | 254 through. (B) The
  head and its line or space are read, its length is left open between two values, and EXPORT withholds the whole note:
  7 | 3 lost of 12 | 8 through. (C) No head box was drawn and no reader looks for a head without one: 9 | 2.
- PROCESS LESSON (the agent's): a door in the code is not a loss until it is counted on the page -- about 25 doors were
  found, four lose notes on his pages. EXPORT's reason for each head stays in memory, never on the record.
- DOOR B IS THE ONE WITH REACH: all 10 are narrowed to exactly two lengths and are real notes (manager looked at six on
  `looks/A_length_open_0.png`: black heads, five plainly under a beam). "Choose the longer" (CLAUDE.md section 4's
  exception, ours, not built) would be right in 4 and WRONG in 5. The agent's rule for a one-hour probe: the note is
  written, blue, at the one length of its two that fills the bar when every other note is decided; never where both fit
  or neither does. Tried before: 2.427, 2.634. NOT a lane until the three proof-of-reach lines are written.
- DOOR A: one change would close it (a box is a copy only of a box that is written, decided last at EXPORT) but reach
  is about 7 | 1 against 60 bare cut pieces in complete bars -- not a recovery lane; 2.640's red word marks them.
- DOOR C: probe named (is there a head candidate under the detector's floor at these 11 places?) -- says whether this
  is a threshold or a missing finder. Joins the six Novello whole notes (Probe CM r2).
- WHERE THE GUARANTEES DO NOT HOLD: "EXPORT raises rather than drop a notehead" is a whole-file sum (two opposite errors
  cancel; no per-bar or per-head check); 15 of 34 Litolff and 2 of 9 Brahms lost notes left nothing in the file to show
  it (before 2.640; not re-measured); the reason per head is not on the record; no trace at all for the detector's
  twin collapse, boxes under the floor, one box over two heads, staves or cells dropped upstream.
- A WORDING GAP, NOT A PAGE QUESTION: `OMR_BAR_CORRECTS_ONE_NOTE` (ON, Sean 2026-10-19 "Yes", written blue) rewrites a
  decided note's length while CLAUDE.md section 4 says a decided note is never moved by the bar; three Litolff wrong
  lengths sit under it. To the documentation lane 2.647.
- A FALLBACK WRITTEN PLAIN: a black head with no stem found is decided a quarter (`rhythm.py:6106-6122`); Sean
  2026-12-09 said quarter or eighth, either -- already on the list as "ours, not built".
- NOTHING LOST ON OUR PAGES (closed by count): partial-bar gaps, cells past the last bar, relocation, unison twin drop,
  too narrow, clipped fragment, red bars, EVALUATE and INFER, MusicXML against LilyPond (one bar the other way: Litolff
  p1 bar 18, LilyPond re-decides the bar).

## Test upkeep (ROADMAP 2.646) reported and sent to landing; and lanes 2.641 / 2.642 as first reported (2026-12-24 21:09; the manager read the upkeep diff -- four files, the only non-test change seven lines of a printed summary -- and scored lane 2.641's nine saved comparisons himself)
- TEST UPKEEP, CAUSE (the agent's): the six slow-tier failures were stale tests plus one real fault in a printed summary.
  They sat in two files marked slow, so no landing gate ever ran them; a file is marked slow when its code merely
  contains a `.pdf` name. Three tests expected a rest in an unread bar (Sean 2026-10-14: the red bracket and word over
  an invisible gap); one had no page boxes for a relocation that has been ON since 2026-11-23; one expected an underfull
  bar held out (Sean 2026-10-19: written in red); the summary printed only the unread marks and not the bars written
  red -- fixed in `staged/__main__.py`, a printed line only. Ten pure unit-test files were measured so they join the
  fast tier. THE MANAGER'S CONDITION FOR LANDING: no file that is fast on main may leave the fast tier (the agent's
  entries pushed `test_key_consensus` out; the landing takes entries back until none leaves).
- STILL FAILING IN THE SLOW TIER, NOT TOUCHED: `test_staged_weight_routing` (the test names an older weights file than
  the code's default); three `test_staged_meaning` tests (the frame-token and onset-column tables have drifted from the
  code). NOT FIXED: the LilyPond report has no `bars_written_red`.
- LANE 2.641 (a mark's owner looks at the neighbouring staff; ADJUDICATE; built OFF), FIRST REPORT: 7 Brahms p4 accents
  (Cello and Contrabass, bars 59-62, boxed in the staff above over notes on ledger lines) and 4 Litolff fermatas (p1 one,
  p8 three) go unwritten -> right; right -> wrong 0 on all nine pages; judged the same in both arms (manager's own
  scoring). CAUSE of the fermatas is NOT the audit's: `fermata_owner` picks its note among every head box including one
  the head reader refused as a second box of the same head, and EXPORT writes the other box. Fast tier ON: 3 failed /
  14,904 passed -- all three are registration (the new reader reads the head's ink place without going through
  `head_place_ink`; the inventory does not see the helper's reads). SENT BACK for a short round to register, not to
  loosen. Leftovers by cause: Brahms Contrabass 59 accent never boxed; Violin 68 accent's stem unread; 6 Litolff
  fermatas on the wrong side; accidentals left to 2.638's ground (the rule reads 3 and invents 2 on Litolff).
- LANE 2.642 (writers for marks that had none; EXPORT; built OFF), FIRST REPORT: of the audit's five "no writer" kinds
  only ONE is read and then not written -- the single-slash tremolo, which the MusicXML carries and the LilyPond writer
  dropped. With the switch ON the LilyPond file gains 7 / 33 / 0 / 19 strokes (f013 / f0259 / f078 / br014); MusicXML
  byte-identical; unset LilyPond byte-identical to main. Fast tier still running at this filing. PROCESS LESSON (the
  lane's): a "no writer" list made from reading code is mostly a list of kinds no reader files either. TO THE LEDGER BY
  CAUSE: grace notes 10 (boxed as ordinary heads: 8 refused as too narrow, 2 kept as sixteenths and overfill the bar);
  rehearsal letters 2 (no reader; boxed as other marks); player markings 8 (5 never located, 1 boxed as a fingering, 1
  seen not read, 1 filed to the staff above); slashes unread at reading 31.

## Probe CJ, round 2: the tie refused across the barline has its three lines; the lost signs are a flat whose bowl meets its stem only inside the staff lines (2026-12-24, back 21:13; the same Opus agent, read-only; STAGED; f0259 and f013 re-adjudicated on main d2d15a27b with the binder wrapped in memory, nothing in the tree changed; the manager opened `probe-CJ/r2/ruleA_sheet.png`: eight ties across a barline between heads on ledger lines standing at one place, the head boxes visibly off the heads, and Violin I 43 inside one bar, which is not a tie)
- CAUSE (the probe's): one flaw three times -- a decision made from a box or a split stroke, never from the mark's own
  ink. The binder refuses a tie because the two heads' BOXES stand 0.39 to 0.89 of a space apart, though each head's own
  ledger lines put the two on one line or space. The sign reader passes a flat because lifting the staff lines cuts the
  bowl from its stem where they meet only inside the lines.
- PROCESS LESSON (the probe's): before calling a loss a kind error, look at which piece of ink the reader actually took
  as the mark -- one look per case; it would have found both causes in round 1. (Round 1's "a rest holds it" was a
  matching error and is WITHDRAWN: none of the 8 signs is held by a rest.)
- (1) THE TIE ACROSS THE BARLINE -- THE THREE LINES (for the binder, lane 2.637's ground, ADJUDICATE):
  1. ONE INK SITUATION, both ways, Litolff pp 1, 2, 3, 5, 9, both ends placed by their own ledger lines, across the
     barline, the two counts agreeing: RIGHT 48 written ties (46 his tie, 1 not, 1 not judged); LOST 6, all refused
     `step_conflict`, all his ties (Oboe 90, 91; Oboe 298 and 299; Flute 299; p1 E-flat). Round 1 found 2 more on pp 7,
     8 (not re-captured). Brahms truth pages: none. No slur was ever written where the two counts agree. The older
     box-arc path shows the same: 19 refused with counts agreeing, all his ties.
  2. THE RULE (ours, resting on page-facts "far-head position is ledger lines only"): two notes beyond the staff joined
     by an arc across the barline stand at one line or space when counting each note's own ledger lines puts them
     there; the boxes' heights never overrule that count. NEVER inside one bar (Violin I 43: both counts read the same,
     his bar is C then B -- the second count went through the box middle); never where the two counts differ. It
     counts lines and uses no distance (Sean 2026-12-23: the spaces are not even and measurements don't work).
  3. DRY RUN: reads 6, all his ties; changes 0 of the 48; invents 0 (1 inside one bar without the never). It puts right
     6 accidental losses and gains the p1 E-flat tie.
  NOT A LANE UNTIL SEAN SAYS; no row claimed. Five right ties have counts that DIFFER (one count off by one, or the
  arc's end bound to the next chord note): not reached, and evidence that the ledger count is itself not infallible.
- (2) THE EIGHT SIGNS FILED AS A REST SHAPE: 5 refused `kind_unclear:one_stem_no_bowl` (Viola 54, 212 flats; Brahms p4
  G flat; Clarinet 275 sharp; Viola 84 natural), 2 `filled_natural:held`, 1 never looked at (one curved stroke, no
  upright). Verified on p2 only: the flat's bowl starts 9 px right of its stem and touches it only inside two staff
  lines. THE GEOMETRIC RESCUE FAILS ITS DRY RUN (reaches 8, reads no kind for any, turns 3 non-signs into signs and 8
  right notes blue): dropped. Next measurement, sent back for round 3: join stem and bowl by the ink that runs through
  the staff line, and count it both ways.
- (3) A SIGN'S KIND FROM THE ENDS OF ITS UPRIGHTS -- FAILS AS A READER: agrees with his truth on 294 of 322 Brahms signs
  and 299 of 418 Litolff, where today's reader has 403 of 418; alone it would turn 110 right Litolff signs wrong. For
  the 12 wrong signs a vote among the nine nearest right signs gets 7, margins 0.03 to 0.48 of a space. Stays with the
  sign lane as a possible blue-only second look; nothing proposed.
- NOT VERIFIED (the probe's): "his tie" is a match of the truth's tie mark to the notes' letter and octave; the Litolff
  truth is carried; f078 and br014 not captured; 7 box-path ties written with counts agreeing that are not his tie, not
  traced. Files: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CJ/r2/` (`cap_rows.json`, `ruleA_sheet.png`,
  `urs_sheet.png`, `fires_sheet.png`, `sr/`, `kind_ink2.json`).
- PROBE CF ROUND 3 IS NOT SENT: it was held for this report, and the barline ties it would have traced are these.

## Probe CS: a note held back because its length is open between two values -- NOT A LANE, the door is closed with its count (2026-12-24, back 21:14; Opus, read-only, eleven minutes; STAGED; saved records, bar sums taken outside the pipeline; the manager checked that the two switches exist in the tree and opened none of its crops)
- CAUSE (the probe's): the bar is not what loses these notes. The length stays open because the flag or beam reader
  cannot count the one level on the stem, and in most cases ANOTHER MARK'S INK touches the stem end: a letter, a slur,
  an eighth rest boxed on the flag, a chord mate, a rest under the start of the beam.
- PROCESS LESSON (the probe's): the rule the code read proposed is ALREADY BUILT -- ROADMAP 2.597,
  `OMR_BAR_FILLS_WITH_THE_LONGER` and `OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD` in `inferences.two_lengths_decline`, OFF,
  measured "+1 note, 0 wrong" and closed 12-21. CLAUDE.md section 4 still says "ours, not built" (to the documentation
  lane 2.647). Grep the code for a rule before writing it as new. (`OMR_BAR_CORRECTS_ONE_NOTE` does not reach these by
  design: its gate needs a bar with no undecided note.)
- LINE 1, both ways (a head narrowed to exactly two lengths): not written Litolff 13, Brahms 9, Novello 16; of those
  LOST against his bars 7 and 3 (all ten real notes: nine eighths and one quarter); WRITTEN today 13 and 2, every one by
  a stem mate or a placed dot, never by the bar, 14 of 15 right. "Choose the longer" would be right in 4, wrong in 6.
- LINE 3, dry run: the widened rule (whichever of the two fills the bar) reads 6 of the 10, all right, changes 0 right
  -- and INVENTS 1 on Novello: the foot of a quarter rest boxed as a head would be written as a blue quarter note. The
  ruled longer-only rule reads 2 and invents the same 1. A third Novello case (a flagged eighth held between half and
  quarter) stays silent only because a stray whole-rest box over-fills its bar. The bar cannot tell a rest's foot from a
  head: 2.427's finding again.
- THE TEN, TO THE LEDGER BY FIRST CAUSE (ADJUDICATE `rhythm.adjudicate_duration`): the flag's level with another mark at
  the flag 3 (crowded by the next group's heads; boxed again as an eighth rest; crossed by a slur); the beam's level
  where another mark touches the stem 3 (an eighth rest under the start of the beam; an f through the stem; one
  unexplained); a chord mate on a string staff 2 (the stem mate's value is not shared there, Sean 2026-11-21); a dot
  beside the head 2 (the period of "a.2."; a ledger-line stub).
- THE LIKENESS: mark-on-flag and beam-touched are one thing -- letters, slurs and rests have not claimed their ink
  before the flag and beam count runs. That is claim order, and it joins Probe CN's question (other marks' ink removed
  as pixels, rectangles or not at all).
- Files: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CS/` (`collect.py`, `dry.py`, `nov.py`,
  `nov_glyph_4_0_16_6_6.png`). NOT VERIFIED (the probe's): `two_lengths_decline` was not called on a live record; the
  twelve non-loss notes rest on the ledger, not on a look.

## Probe CT: the heads nobody boxed -- the detector saw 7 of the 17 faintly; a lower cut is NOT the fix; sent back to dry-run the head-ink test (2026-12-24, back 21:15; Sonnet, read-only, twelve minutes; STAGED GATHER, the detector's boxes only; the production weights RUN on the 16 cells that hold the 17 places, nothing trained; the manager opened one sheet, `probe-CT/sheet_fs_3_1_3_12.png`: Bassoon 110, a head welded into a staff line and its ledger line with a 0.04 candidate on it, and a 0.03 false candidate on a flat beside it)
- CAUSE (the probe's): only 4 of the 17 places show nothing seen. In 7 the detector drew a head box under the 0.25 cut
  (Litolff Horns 32 at 0.19, Flute 109 at 0.14, Oboe 102 at 0.14, Bassoon 102 at 0.19, Trumpet 278 at 0.15, Viola 288 at
  0.23; Novello p5 whole note at 0.147); in 2 Novello whole notes the box has the wrong class (a black head); in 4
  nothing distinct sits at the head's ink or the head could not be located (Litolff Violin I 25, Viola 295, Brahms
  Bassoon 12 x2 -- possibly a placement fault in the ledger, not a missing box); Novello p8 bar 16 already has a
  whole-note box at 0.47 and is lost LATER.
- PROCESS LESSON (the probe's): "no box at its place" in the ledger means no box the reader kept, not that the detector
  saw nothing; the faint candidates are saved in no record, so the question could only be answered by running the cells.
- CONTROL: at 0.25 the Novello cells give exactly the saved record's boxes.
- WHAT REMOVED THEM: the confidence cut alone. Overlap pruning, the twin collapse and the per-cell cap removed none of
  the 17. The low-confidence rescue (0.10) runs only in a bar with no head or rest box at all, so it never reaches these.
- A LOWER CUT, both ways over the 16 cells (reached of 17 / false heads added): 0.20 1 / 5; 0.15 about 4 / 11; 0.10 7 /
  17; 0.05 7 / 38; 0.03 8 / 55. False ones sit on f letters, a natural, clef bodies, slur ends, beam and line crossings.
  A fixed cut reaches at most 8 and adds two to seven times as many false heads: NOT the fix.
- FOUR "boxed as something else": at Horns 32 (a natural) and Flute 109 (a fermata) the other box took a head's ink; at
  Bassoon 102 the f is real and the head sits in its bowl -- the ink holds both marks; Violin I 25 not resolved.
- WHAT IS LEFT TO TRY (round 2, sent): a faint head candidate counts only where the page's own head-ink test passes and
  the ink is no other mark's -- reached against false, not yet run. A finder for whole notes nobody boxed reaches about
  5, all on Novello. Ring halves read as black heads, and heads inside an f or under a fermata or natural box, are
  label questions for Sean one day: evidence only, no training proposed.
- Files: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CT/` (`run.py`, `draw.py`, `res.pkl`, `sheet_*.png`:
  green a kept head box, red a faint head candidate with its confidence, blue other classes). NOT VERIFIED (the
  probe's): reached and false are its own reading of the sheets (11 of 16 looked at); the Litolff truth is carried.

## Probe CT, round 2 -- CLOSED as a rescue of faint heads; what it teaches goes to the claim-order question (2026-12-24, back 21:23; the same Sonnet agent, read-only; the pipeline's own `head_ink.read_head_ink` run on every faint candidate in 12 of the 16 cells and on two whole pages at the 0.03 floor, Litolff p3 and Brahms p1; ink ownership from the pipeline's own per-pixel dumps of the 12-22 gathers; NOT looked at by the manager)
- CAUSE (the probe's): the head-ink test passes well on its own, but most of what it passes is a head we already wrote,
  boxed a second time. PROCESS LESSON (the probe's): counting what passes without a "head already written" guard is
  misleading -- the whole-page count caught it, the 16-cell count did not.
- THE RULE FAILS ITS DRY RUN. Whole pages, faint candidates 293 (Litolff p3) and 870 (Brahms p1): one oval 149 | 90; and
  no other mark owns the ink 134 | 40; and no written head owns it 28 | 7. Of the 28: 22 doubles of a written head, 3
  real heads, 3 not heads; of the 7: 4 doubles, 3 not heads (a dot on a stem, a letter ring). With a guard against a
  written head a head's width away the doubles go to 0, and it still reads about 3 real heads on the Litolff page, 0 on
  the Brahms page, and INVENTS about 3 on each. Reach of two or three heads a page against three invented: closed.
- WHY THE REAL HEADS FAIL THE INK TEST -- one likeness, ANOTHER MARK'S INK OR BOX ON THE HEAD: Horns 32 is one clean
  oval (1.27 by 1.30 spaces) refused only because a natural's BOX stands on it; Bassoon 102's head is joined to the
  stroke of a real f (66 per cent of the blob is the f's ink); Flute 109 is two stacked heads read as one tall column;
  Bassoon 110's head is one blob with its ledger line and stem foot, 1.64 spaces tall against a fixed cap of 1.5;
  Trumpet 278 IS one oval and stops only because its fill reads 0.167, between the two fill cuts (written blue it could
  pass). The Novello whole note "passes" on a fragment of its ring: not a reading.
- TWO FACTS ABOUT THE HEAD-INK READER, for lane 2.650's list and the ledger: its "another mark stands on this ink" check
  is by BOX (a sign, key, flag or dynamic box over a quarter of the ink), not by whose ink it is; its size caps (1.75
  wide, 1.5 tall, 0.6 least) are fixed numbers measured on two plates, though the staff space they multiply is the
  cell's own.
- THE MANAGER'S READING ACROSS TONIGHT'S PROBES (ours): CS (a letter, slur or rest touching the flag or beam), CT (a
  natural's box, an f's stroke, a ledger line on the head), CJ round 2 (a flat's bowl cut from its stem by the lifted
  lines) and CH round 3 (wrong owners where ink is claimed twice) are ONE situation -- two marks' ink touching, and the
  later reader measuring the joined or cut blob. It is the question Probe CN is out on; nothing is proposed until CN
  reports.
- Files: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CT/r2/` (`run2.py`, `an.py`, `r2.json`,
  `cand_scored.json`, `sheet_targets.png`, `sheet_fs_p3.png`, `sheet_bra_p1.png`). NOT VERIFIED (the probe's): real
  against false rests on its look at about 40 tiles; Nov p4, p8 and one Litolff cell not re-run.

## Probe CN: how the older readers remove another mark's ink -- NOT A LANE; the cause is ORDER and unclean claims at the joins (2026-12-24, back 21:29; read-only, about an hour; STAGED GATHER, three readers shared under `annotate/`; code-read suggestion 7; the manager opened `probe-CN/crops/ledger_changed_bra.png`: nine Brahms far heads whose ledger lines the pipeline's own ownership map colours as another mark's -- an arc's or a beam's)
- CAUSE (the probe's), two, and neither is "a rectangle where a pixel mask should be": (1) ORDER -- almost every
  rectangle-or-nothing reader runs in GATHER before the claims it would need exist: the head readers run at
  `gather.py` 19687-19995, the claims for words and dynamics, accidental ink, stems, beams and page arcs are filed at
  20012-20062; only barlines, brackets, system arcs and the stroke map exist when the head readers run. (2) THE CLAIMS
  ARE NOT CLEAN ENOUGH TO BE A "NOT MINE" MASK -- where two marks share ink the pipeline's own per-pixel map hands the
  shared ink to the other mark: the stem's claim takes a column through the head's rim, a beam sometimes claims a head's
  body, on Brahms the arc claim takes real ledger lines. A reader that removes "ink another mark owns" loses its own
  head or its own ledger lines.
- PROCESS LESSON (the probe's): a refusal count is not a loss count -- most of the far-head ledger reader's refusals
  (Litolff 655, Brahms 224) fall on boxes that are not his notes; on the heads in his truth the reader is right on
  Brahms 290 of 296 and Litolff pp 1-2 152 of 173. And foreign ink in a reader's window LOOKED like the cause (53 per
  cent of refusals against 19 per cent of reads); the dry run showed it is not.
- TODAY'S TABLE: every removal is by BOX except the arc trace in `head_place_ink`; `head_extent` / `head_ink` use sign,
  key, flag and dynamic boxes as a share test (refuse at a quarter) and other heads' boxes as "runs into another head";
  the far-head reader blanks other heads' rectangles except rows that run on past the box both sides; `key_object`,
  `stem_end_ledger_ink`, `page_own_hollow_heads` remove nothing.
- DRY RUNS, both ways (foreign-claimed ink removed outside the box; "gained" = the refusal lifted, NOT scored against
  his truth): far-head ink centre Litolff 111 gained / 141 broke, Brahms 41 / 9, Novello 2 / 10; `head_ink` 142 / 78,
  20 / 18, 10 / 9. Removing inside the box too: 108 / 261 and 150 / 296. The far-head LEDGER COUNT re-read with foreign
  ink removed and scored on his truth: Brahms pp 1, 4 reads 2, breaks 13, invents 1; Litolff pp 1-2 reads 4, breaks 12.
  The broken ones are real ledger lines the map gives to arcs, beams, signs or flags.
- WHAT WOULD HAVE TO COME FIRST: (a) ownership at the joins -- a pixel where a stem meets its head, or a ledger line
  runs into an arc, needs a reading that is not "the other mark's only" (shared ink); (b) the reads moved after the
  claims exist, or connected at ADJUDICATE. Both are the Fable study's ground (Sean 2026-12-24, whose ink is whose
  when two marks touch): passed to it.
- TO THE LEDGER BY CAUSE: the arc claim takes real ledger lines on Brahms (a claim fault of its own; also the 2.639
  audit's ground); the stem claim slices a column through its head's rim; a beam claims a head's body.
- HOUSE-RULE SLIP, reported by the probe itself: it used `pkill -f` once, on its own dry-run script. Nothing else was
  stopped by it that we know of.
- NOT VERIFIED (the probe's): the ownership map is the end-of-record state, not what exists when each reader runs; the
  ledger dry run covers 4 of 9 truth pages and no Novello; the head-reader gains are not scored against his truth; the
  Litolff truth is carried. Files: `/private/tmp/claude-501/s/939606582134/scratchpad/probe-CN/` (`dry.json`,
  `dryC.json`, `ledgerdry_*.json`, `crops/hi_C_broken.png`, `hi_C_gained.png`, `ledger_changed_bra.png`).

## 2.638 LANDED (2026-12-24 21:46; main f2af0f407; verified by the manager on the tree: `git merge-base --is-ancestor c56b5b572 origin/main` true; the switch's own function is ON for unset, empty, 1, on and OFF for 0, off, false, no; `flow_map --check` current; the landing's fast tier on the merged tree `15034 passed, 15 skipped, 6 xfailed`)
- What moved is the lane's final read (section "2.638 final" above): six wrong plain notes turn blue on nine pages, nothing right changed. Seventeenth switch ON since the 12-23 night re-gather; none measured on a whole movement.
- The landing changed, beyond its brief: the lane's two "unset files nothing" tests now set the switch to 0 (empty is ON), and comments that said "unset" or "allow-list" for this switch say "switched off" / "deny-list".
- NEXT ON THIS READER: ROADMAP 2.652, the stacked flat (Probe CK), dispatched.

## 2.642 final: the PDF carries the slash a note already has in the MusicXML -- SENT TO LANDING (2026-12-24 21:48; lane head 37585b406; the manager compared the saved files himself: the unset LilyPond file is byte-identical to main's on all four records, the MusicXML is byte-identical unset and ON, and ON adds exactly 7 / 33 / 0 / 19 tremolo strokes (f013 / f0259 / f078 / br014) and no other line; he opened one engraved Brahms page and did not find a slashed note on the half he looked at -- the strokes are confirmed in the LilyPond source, the engraving by the lane's own look at pages 9-10)
- First report and the leftovers by cause: section "Test upkeep ... and lanes 2.641 / 2.642 as first reported" above.
- FAST TIER (switch ON, head ee1c84b48): 7 failed / 14,899 passed -- all seven one fault, the new module not listed in
  the stage registry; one line added in `staged/reach.py`, those seven files plus the lane's own re-run ON: 208 passed.
  The whole tier was NOT re-run after that line; the landing's run on the merged tree is the next whole run.
- JUDGED right -> wrong 0 by construction (adjudication and MusicXML identical in both arms), not re-run.
- NOT VERIFIED (the lane's): no real slashed eighth (the guard that adds a note's own flags is proven on a made-up case
  only); no real stem whose heads disagree; the detector's own tremolo boxes are not covered.

## 2.641 final: a mark's owner looks at the neighbouring staff -- SENT TO LANDING (2026-12-24 21:58; lane head b31c538e6; the manager scored the nine saved comparisons himself -- 7 Brahms p4 accents and 4 Litolff fermatas (p1 one, p8 three) unwritten -> right, nothing right -> wrong, judged totals the same in both arms -- and read which functions the fix round touched)
- THE FIX ROUND (after 3 failed / 14,904 passed): no test, allowlist or gap list loosened. What each failing test was
  saying: (seam) the new look read a head's ink place without going through the shared definition -- it now goes
  through `head_place_ink.place_rows` and its entry function is named in `INK_READERS`; the place still comes from the
  head's own ink or its ledger lines, never a box. (gap list) the inventory follows a helper one hop only; the entry
  function now does every read itself. (derived checks) wiring could not see a read made in another module; the
  decision reads the lines of its own staff and both neighbours with an explicit subject.
- WHAT THE FIX ROUND CHANGED IN CODE (manager's read of `git diff 27393d680 b31c538e6`): only the accent look
  (`articulation_on_the_neighbouring_staff`, its call in `adjudicate_articulation_owner`) and two lines of the
  `INK_READERS` list; the fermata path is untouched since the Litolff reads. br014 (where the accents are) was
  re-adjudicated on the final head: ON and unset written files byte-identical to the earlier saved ones. The Litolff
  records were NOT re-read on the final head -- accepted, because the code their change runs through did not change.
- INK OR BOX (the lane's): the mark's place, the note's place and the gap between them, and which of several notes in a
  column: ink. Which notes are in the mark's column: a box, as a gate that says where to look. Staff lines: the
  staff-wide reading (not local -- a known gap against "measure against the staff locally").
- LEFTOVERS BY CAUSE: Brahms Contrabass 59 accent never boxed; Violin 68 accent's stem unread in its own cell; 6 Litolff
  fermatas on the wrong side; signs left to 2.638's ground (the rule reads 3 and invents 2 on Litolff).
- NOT VERIFIED (the lane's): the whole fast tier on the final head (the landing's run is it); the guard-removal runs
  were not repeated after the restructuring; three guards have no real case on these pages (stem side, too far,
  neighbour before own staff); accent reach on Litolff and fermata reach on Brahms; the 1.5-space gap on a third
  publisher.

## 2.645 final: a dynamic at the end of a word is written once, in its own bar -- SENT TO LANDING with 2.642 (one shared fast-tier run) (2026-12-24 22:06; lane head a493e039d, STAGED EXPORT, `export._place_markings`; the manager compared the saved files himself: unset MusicXML byte-identical to main on f013, f0259, f078, br014 and Novello; ON differs on f078 only, by exactly seven `<dynamics><p/>` directions removed; his own scoring of the nine comparisons: Litolff p7 `mark:dynamic` wrong -> right 7, every other page nothing moved; judged totals the same in both arms)
- CAUSE (the lane's): a word the text reader read whole ("sempre piu p") is written as one marking at the word's start,
  dynamic inside it; the 2.550 twin check only catches a SECOND dynamic. So the p was written with the word and again
  in its own bar. The bar of a dynamic is already decided upstream (`dynamic_anchor`); EXPORT now asks that verdict.
  PROCESS LESSON: the fix needed no new reading, only a join between two things the record already holds.
- THE SEVEN: Litolff p7 Flute, Oboe, Clarinet, Bassoon, Violin, Viola, Cello; the word stays ("sempre piu"), its p goes,
  the p in its own bar stays. Logged per word in `export.WORD_DYNAMIC_OWN_BAR_LOG`. Brahms and Novello: nothing matched.
- INK OR BOX -- UNFINISHED BY THE INK RULE, said plainly: the letter's bar is a BOX answer (the detector letter's box,
  its cell, the note's bar from `dynamic_anchor`), and which letters are the dynamic's own is a box answer too (letters
  whose box stands inside the word's box). The record holds no ink extent for a dynamic letter against the barline.
  The lane changes no value's source -- it removes a second writing of a value both readers already gave -- so it is
  landed; the ink reading of a dynamic letter's bar is a loss-ledger item, and lane 2.644 (dynamic letters by ink)
  is where it belongs.
- FAST TIER (switch ON, once): 14,899 passed / 5 failed, all the lane's own (a flag-docs row's wording; stub records
  without `observations`); fixed, the four affected files plus its own re-run (57 passed, ON and unset). The whole
  tier was not re-run; the landing's run is it.
- LEFTOVERS BY CAUSE: Violin 220 and Viola 220 still read `mp` -- the u of "piu" boxed as an m (a letter-reading loss,
  2.644's ground, the same in both arms). NOT VERIFIED: the p7 page image was not looked at by the lane or the manager
  in this round (Probe CI round 3 looked at the seven); the full-size Litolff truth is carried, not approved.

## The ink study: whose ink is whose when two marks touch -- fit the page's own shapes TOGETHER and account for all the ink; NOT a lane yet, one proof line missing (2026-12-24, back 22:25, filed 22:27; a Fable agent, read-only, 57 minutes; the whole report is `ink-ownership-study-2026-12-24.md` beside this file; the manager opened two sheets and read the sign dry run's own output)
- CAUSE (the agent's): where two marks touch, every reader first decides whose the ink is (a box rectangle, or the
  one-owner map) and only then measures what is left; the SHAPE of the kind is never used to say which pixels are the
  join, so a touching mark is cut, swallowed or refused. PROCESS LESSON: we kept asking "who owns this pixel";
  ownership should fall out of explaining the ink -- lay the shapes this page prints over it, and what two shapes both
  cover is the shared ink his rulings already cover (11-23, 12-01, 12-02, 12-11, 12-14). A box's KIND is a hypothesis
  too: 8 of 116 "clean" sign boxes named a flat or sharp on a natural.
- HIS THREE QUESTIONS, answered: (1) symbol types -- yes, as a check and a separator, only when all the named marks at
  a place are fitted together (one kind asked alone is fooled: a flat "fits" inside a black head); not good enough to
  NAME marks from scratch. (2) another way -- peeling thin strokes or subtracting other marks' claims reads more than
  today but cannot say which pieces make one mark and breaks clean ones; a staff line needs no special step (in the fit
  it is "may be hiding ink"). (3) a tool -- a prototype exists outside the pipeline (`sep.py`).
- THE SIZE OF THE PROBLEM (the pipeline's own per-pixel map, 11 pages): 3,487 touching places; 1,894 in right bars, 305
  in bars with a loss (bar level only -- an upper bound). Biggest rows by bars with a loss: head + head 90, a dynamic
  letter cut by a staff line 24, a head cut by a staff line 17, sign + barline 16, a sign cut by a staff line 16, head +
  slur 15, letter + letter 14, head + sign 11. 41 of 246 looked-at places were a box that is not the kind it names.
- THE METHODS ON ONE TEST SET (114 entangled, 116 clean; "read" is the method's own verdict, ~50 checked by look):
  today's blob and size check 49 read / 25 clean broken; subtract-and-restore 74 / 10; strokes without kinds 70 / 7;
  the joint fit with other marks' claims as excuses 78 / 5 refused. Two stacked heads: the joint fit reads both in 13
  of 15, today's reader 2.
- THE ONE WITH A DRY RUN -- a sign before a note that no box names, joined to a barline, a stem or another sign: reads
  13 of 17 lost (10 plain, 0 wrong among them; 3 at a lower tier), 1 WRONG at the lower tier (Litolff p5 Clarinet 149, a
  sharp called a natural), 1 cannot tell, 2 nothing; names nothing at 126 of 126 notes with no sign before them; as an
  ADD-ONLY reader changes 0 right (as a replacement of today's sign reader it would lose 10). Two earlier rounds failed
  their controls and were fixed before this one.
- MANAGER'S CHECK: `signq3.out`'s closing lines give exactly 13 right / 2 nothing / 1 wrong / 1 cannot tell and the
  control rows as reported (the three "INVENTED" on Litolff neighbour-sign controls are the ones the agent says are
  real flats its control misfiled -- NOT re-looked by the manager). On `signq3_lost.png` the laid-on sign sits on the
  printed sign in every "right" tile he looked at, and the one wrong tile is a sharp crowded by a barline and a second
  sign. On `ent_00.png` stacked Brahms heads come apart as two heads where today's blob reads one piece.
- WHY IT IS NOT A LANE YET (CLAUDE.md section 6 gate): line (1) is not met -- the 17 lost are traced cases from Probes
  CM/CJ, not a count by the sign reader's own refusal rule on both publishers' truth pages; line (2) the rule is ours,
  not his (a sheet of six lost and six right is drafted as the agent's second question); line (3) the dry run exists.
  The numbers that pass or refuse a fit were tuned in one evening on two publishers: they may only narrow.
- WHAT IT CANNOT DO (the agent's): dynamic letters cut by staff lines, rests, flags, stem ends, slurs (no shapes
  built); heads nobody boxed; a kind with too few clean examples on its page (half-note heads on Brahms p1, sharps on
  Litolff pp 1-2). Head + head, the biggest row, separates but was not scored against his pitches.
- WHAT IT SETTLES FOR TONIGHT'S OTHER WORK: Probe CJ round 3 (a flat joined through a staff line) and lane 2.652 (the
  stacked flat) are the same situation seen from the sign reader; if this mechanism is built they become cases of it.
  Probe CN's "removing other marks' ink breaks more than it reads" stands: here claims excuse ink, never erase it.
- QUESTIONS IT RAISES FOR SEAN (not yet put): may a page with too few clean examples of a kind learn its shape from
  other pages of the same printing (12-21 rules "the page's own"; other pages are not ruled); and the six-and-six sheet.

## 2.649 round 1: words that say the opposite of their switch -- 59 found, 0 left, and a check that runs at every landing; QUEUED for the second combined landing run (2026-12-24 22:29; Sonnet; lane head 3913906db; the manager compared every changed code file with its comments and docstrings stripped: 20 files identical, 2 differ -- `check.py` by the new check and its registration, `reach.py` by one registry entry -- and 2 files are new; no conflict with main)
- CAUSE (the lane's): a landing flips a switch and rewrites one docstring; nothing compares the OTHER words about that
  switch with the code. The older `flow_map.stale_flag_text` read docstrings only, one pattern, and skipped two-flag
  predicates, so it reported 0 while 54 Python lines, 3 flags-doc rows and 2 ROADMAP rows said the opposite of the code.
  PROCESS LESSON: a claim about a default is checked by CALLING the switch's own function, never by reading text; and
  every kind of place that states a default goes through that one check.
- WHAT IS BUILT: `tools/omr/staged/stale_default_text.py`, a derived check registered in `staged.check`
  (`staged.stale_default_text`). Before, on e8df2a826: 59 stale lines. After: 0. 374 switches resolved by calling their
  function; 12 UNRESOLVED and listed, never skipped (they take arguments, return values or print): BAR_CORRECTS_ONE_NOTE,
  BAR_SUM_CONFIRM_ONLY, CLAIM_ORDER_FILE, DETECTOR_CACHE, DETECTOR_VIEWS_PARTS / PHASES / WHICH, DROPPED_HEAD_MARKS,
  METER_CARRY_FROM_A_READ_CHANGE, PAGE_HEAD_CASES_DUMP, PARTIAL_BARS, RESEARCH. The control fails where it should (59
  on the real pre-fix tree; planted lines for a comment, a docstring, a flags row and a ROADMAP row).
- `staged.check` TOTAL: open=243 before and after (the new row is open=0). ROADMAP rows corrected with bold CORRECTION
  notes: 2.3, 2.56b, 2.56c, 2.274, 2.304, 2.306; flags-doc rows 233, 529, 802.
- TESTS: its own 16 plus `test_staged_check`, the three flag tests: 51 passed; reach and data-flow clean. WHOLE FAST TIER
  NOT RUN (Sean 2026-12-24 "Yes": it shares the combined landing run).
- ROUND 2, PLANNED ONLY -- the three pieces of code the probe called unreachable: (a) the detector-box tail of
  `export._place_arcs` IS REACHABLE at defaults (it writes arcs whenever a record holds no standing page-arc binding
  verdict): NOT safe to remove until the plates' records lacking that verdict are counted. (b) `positions.py` (834
  lines) and the dead `dynamic_band_position` read: not reachable at defaults. (c) the `OMR_VERTICAL_RUNS` producer: not
  reachable at defaults, but the hand-truth stem scorer still reads its rows from a record gathered with the flag -- a
  manager's decision before removal.
- LEFT, BY CAUSE: 23 stale lines in test-file comments (the check scans `staged/` only); "nothing reads it" claims near
  ON switches are about consumers, not defaults, and are not checked (PAGE_MARKS, PAGE_STROKES, STROKE_MAP,
  FILL_FROM_STROKES); ROADMAP rows whose status names no switch are not covered by the tool.
- FOR THE SECOND COMBINED RUN: after tonight's flips are merged, `staged.stale_default_text` must still read open=0 --
  it is the first real use of the check on a landing.

## 2.650 round 1: ink or box, said for every written value -- the tool is built and QUEUED for the second combined landing run (2026-12-24 22:33; Opus; lane head 2288c4a54; the manager checked on the tree: the branch changes `provenance.py` (new, 800 lines), its test, one registration in `reach.py`, one function and one list line in `check.py`, and the regenerated rule page -- nothing in the pipeline imports the tool; fast tier `14999 passed, 0 failed`; he read the saved table `l2650/final_table.txt`)
- CAUSE (the lane's): nothing in the record says "ink" or "box" as a word of its own. Each reader made up its own loose
  words; for a far head the word sits inside a reason string; for about half the kinds of value the only clue is the
  name of the branch that answered; a verdict's list of what it used names the mark's BOX, never the ink it measured.
  PROCESS LESSON: a label like "box+ink" on a reader is not an answer -- it took reading each branch AND counting right
  and wrong per branch to see which labels were wrong (one in Probe CR's split, two in the lane's own first draft).
- THE NUMBERS THAT MATTER (his nine truth pages; Litolff truth carried, not approved; right and wrong scored only for a
  head's place and a note's length):
  - A head BEYOND the staff: read from its ink 773 plain, 14 wrong (1.8%) on Litolff, 249 plain, 0 wrong on Brahms;
    placed at a BOX EDGE 73 plain, 6 wrong (8.2%) on Litolff, 21 plain, 1 wrong on Brahms.
  - A head INSIDE the staff: ink 2,521 plain, 14 wrong on Litolff, 927 plain, 1 wrong on Brahms; answered by the box
    centre 5 plain (0 wrong) and 146 blue (13 wrong) on Litolff, 10 blue on Brahms.
  - So today 99 plain notes on these pages are placed by a box, 7 of them wrong -- about four times the error rate of the
    ink readings. (Probe CR said 216 / 9: the lane reproduces that exactly with CR's split, and shows CR counted a line
    seen jutting from the head's own ink as a box edge -- 0 of those 114 are wrong -- and eight refused stacked heads as
    ink.)
  - Never asked of the ink at all, with no word saying so: a hollow or whole head's kind (the detector's class answers,
    1,097 on Litolff); a sign's height (a fixed fraction of its box, every one) and which note it belongs to (box edges,
    every one); a dot's height (box centre) and its note; which stem a head hangs on (box contact 3,304 against the
    head's ink 63 on Litolff); a rest's kind (class 1,044); dynamics' spelling and bar; which heads are one chord.
  - ALL VALUES, ink / box / both with the box deciding / unsaid: Litolff 13,818 / 11,366 / 204 / 7,983; Brahms 5,636 /
    5,337 / 104 / 2,548; Novello 2,022 / 1,822 / 50 / 1,287.
- WHAT IS BUILT: `tools/omr/staged/provenance.py`, a tool outside the pipeline, and a derived check
  `staged.provenance` with 16 open findings (4 kinds of value with no word at all, 12 said only through a reason's
  name). `staged.check` TOTAL therefore reads 259 where it read 243: the 16 are gaps that were there and uncounted, not
  new faults; round 2 brings them down by filing the words. The written file cannot change (nothing imports the tool).
  Controls: CR's table reproduced; three real far heads placed at a box edge come out "box", and "unsaid" with the word
  cut from their reason; a planted entry with no word raises the check by exactly one.
- ROUND 2, LISTED, NOT BUILT: a word with a closed set of values on each row (a far head's `line_how`, a head's
  `kind_from`, a sign's `join_by`, a dot's `dot_height_from`, an arc's `kind_from` and `ends_from`, a stem's `join_by`,
  and so on -- the lane's report lists twenty); proof is a byte-identical written file on both publishers.
- THIS IS THE RANKED LIST 12-16's ink rule asks for: the next ink lanes are chosen from this table by wrong-per-plain --
  first the 94 far heads placed at a box edge (7 wrong), then the values never asked of the ink at all.
- NOT VERIFIED (the lane's): no page image was looked at; arcs, rests, signs and dynamics are counted, not scored; 179
  Litolff and 86 Brahms written arcs were not paired to a verdict (counted unsaid); the check's "before" is by
  subtraction; on Brahms the 2.635 own-ink first-ledger reading was silent on every head in both arms -- NOT looked
  into, on the ledger as a question; the fast tier ran before the last merge of main.

## 2.648 final: the PDF writes a key only as it was read -- QUEUED for the second combined landing run (2026-12-24 22:54; Sonnet; lane head de966d4ab; STAGED EXPORT, `staged/lilypond.py` only; the manager compared the saved files himself -- unset `.ly` byte-identical to main on f013, f0259, f078, br014 and Novello; ON identical to unset on the four truth records; Novello ON differs by seven lines at three staves -- and rendered the Novello ON PDF's first page: Horn 1 stands with no key signature and a red "key?" over its first bar)
- CAUSE (the lane's): the LilyPond writer was wrong two ways. (a) A key nobody read: `bar.key or {}` printed
  `\key c \major`, plain and unmarked -- "cannot tell" turned into C major (rule 8). (b) A key change printed inside a
  line (2.380) never reached the PDF: `_collect_bars` set one key per run and never read `run.key_from_bar`.
  PROCESS LESSON: a hand-built control did not catch what the real page did -- the first Novello read showed five blue
  keys INFER had filled in (2.628 r2) disappearing under the switch; fixed, with a control that fails without the fix.
- WHAT CHANGES, ON against unset: Novello -- Horn 1 loses its plain C major and gets a red "key?" at its three line
  starts; Horn 2 and Trumpet at bar 8 lose the old signature and get a red "key?". The four truth records: nothing. On
  the saved Brahms p10 record (stands in for bar 189, which no saved record reaches): D major written at 7 staves after
  the change and 2 staves marked red on the five bars after it -- the same as the MusicXML. A guessed change is written
  blue. Switch `OMR_LILYPOND_KEY_ONLY_AS_READ`, built OFF.
- FAST TIER (switch ON): 14,999 passed / 2 failed (the flag-table row's form; an older "no marks" control that built its
  page with no key -- now built with a read key); fixed, the four affected files re-run ON: 51 passed; whole tier not
  re-run. The ON files compile in LilyPond.
- A SEPARATE FINDING, NOT BUILT: the MusicXML writer writes no key and NO MARK where a staff's key was never read
  (`_key_dict(None)` gives no key block; the unread-key mark fires only from changes) -- the same silence, in the other
  file. On the ledger under its own cause; a small build in `export.py` if Sean wants the mark there too.
- NOT VERIFIED: f078 was not re-exported on the final head (ON equalled unset before the blue-key fix, which only adds
  under ON); Novello compiled with 4 LilyPond "programming error" lines, the unset arm not checked for the same; Brahms
  bar 189 itself.

## 2.651 final: a tie across a barline between two far heads is decided by their ledger counts, not by their boxes' heights -- QUEUED for the second combined landing run (2026-12-24 22:55; Opus; lane head 8ea05af96; STAGED ADJUDICATE, `ownership._page_binding` and the new `far_tie_by_ledger_count.py`; the manager scored the nine saved comparisons himself and read the one seen -> wrong row)
- CAUSE (the lane's): the binder took each far head's place from its ledger count and then compared the two BOXES'
  heights as a second witness; boxes more than a quarter of a space apart refused `step_conflict` though both counts
  named the same line or space. A box overruled the ink count (against page-facts: a far head is placed by its ledger
  lines only). The tie was lost and with it the accidental the tie carries into the next bar. PROCESS LESSON: the count
  already records how it found the head's last line, but only inside a reason string -- the source should be a field
  (this is lane 2.650's round 2 list, `line_how`).
- MANAGER'S SCORING (switch unset against ON, the lane's saved files): Litolff p1 -- tie wrong -> right 1 (Flutes 44
  E-flat 6), slur seen -> right 1, and ONE tie seen -> wrong: Flutes 44 C6, whose blue dashed curve was this E-flat's
  arc all along; the C6 is now plain with its own tie still missing, IN A BAR THAT CARRIES THE RED WORD "arc: tie or
  slur unread" in both arms -- marked, so it does not hold the lane; its own arc is bound in neither arm and goes on
  the ledger by its own cause. p3 -- pitch wrong -> right 3 (Oboe 90, 91, 92 A-flat to A), tie unwritten -> right 2,
  wrong -> right 1. p8 -- two blue curves become plain ties (Bassoon 254, Viola 251), both right. p9 -- pitch wrong ->
  right 3 (Flute 299 F-sharp, Oboe 298 and 299 A), ties 3 right. pp 2, 5, 7 and Brahms pp 1, 4: nothing moved. Right
  -> wrong 0, unwritten -> wrong 0. Judged totals identical in both arms on all four records.
- OFF THE TRUTH PAGES: Brahms p0 Horn 4-5 and 6-7 go from blue curves to plain ties (the lane looked at the crop; the
  manager did not). Novello byte-identical.
- INK OR BOX: the two places count only where the ledger count found the head's last line on the head's own ink or the
  2.635 own-ink reader placed it; every way of finding the line that is a box answer is refused by name. No distance is
  used. The bar is the cell each head was read in; the stop note must be in the next cell.
- PLAIN, NOT BLUE (the lane's proposal, taken by the manager): 46 of 47 ties written today in this situation that he
  has judged are his; all 11 this rule wrote are his on truth or on the page; the 2.637 ink judge re-reads each and
  turned one blue on its own rule. Where the two counts differ the rule does not fire. A mode switch
  (`..._MODE=guessed`) writes them blue if a page shows otherwise.
- TESTS: 36 of its own from real captured verdicts (the six lost bind; Violin I 43 inside one bar stays refused; 11
  arcs whose counts differ stay refused; 8 written ties found at the box are refused by the rule); ten guards each
  removed, a test fails each time. The tie binder's 36 test files plus the registry and flag checks: 532 passed, 1
  failed (its flag row's form), fixed, 17 passed. WHOLE FAST TIER NOT RUN (Sean "Yes": the combined landing run).
- LEFTOVERS BY CAUSE: five right ties whose two counts differ (a ledger-count fault); the "7 box-path ties not his" are
  2 arcs, both p3 Bassoon, probably the probe's own matching -- not traced; ties already written whose count was found
  at the box are box answers written plain, untouched; p1 Flute 44 C6's own arc.
- NOT VERIFIED: only f078's unset arm was compared byte-for-byte with main; the guessed mode was not run on pages; the
  page reads ran one commit before the final head (the later commit is one cell of the flags doc).

## Probe CU: the lost sign before a note -- two proof lines written, the third fails by three invented signs; SENT BACK for round 2 with one new never (2026-12-24, back 22:58, filed 22:58; Opus, read-only, 22 minutes; STAGED; files in the scratch folder `probe-CU/`; the manager opened the six-and-six sheet and the sheet of invented signs)
- CAUSE (the probe's): a sign in front of its own note is lost UPSTREAM of reading its shape -- the owner step or the
  own-ink reader refuses its box (22 of 34), or no box was drawn (8). The study's shape fit read 26 of the 34 right from
  the ink. A sign joined to a barline is lost more often than not on Litolff (10 lost or wrong against 8 right); a free
  sign 21 against 330. PROCESS LESSONS: (1) the study's 17 "lost" were traced cases, not a count -- two of them (Litolff
  p3 Bassoon 111, 112) have no sign on the page; "nothing" was scored as a miss where nothing was right. (2) An invent
  control on a sample of 126 hid a failure that every note (4,394) exposed.
- LINE (1), WRITTEN -- the situation both ways, every note of the nine truth pages that prints a sign (all 45 lost and
  wrong-kind cases looked at on the page; each a real printed sign; the page nowhere disagrees with his truth):
  Litolff 438 -- right 385, lost 30, wrong kind written 9, note itself not at his place 14. Brahms 390 -- right 378,
  lost 4, wrong kind 2, note not at his place 6. Lost by the reader's own verdict (Litolff | Brahms): box refused 21 | 1;
  no box on the sign 6 | 2; went to another note 2 | 1; box named the wrong kind 1 | 0. Litolff refusal words, owner
  step: ambiguous_height 5, no verdict 6, no_candidate 5, owned_by_another_staff 2, is_a_key_signature_marker 1,
  one_ink_absorbed 1, refused_not_an_accidental 1; own-ink reader: ink_reads_no_kind 10, not_this_rules_sign 3,
  no_note_level_just_after 2. What the sign's ink touches (the pipeline's own readout; lost | wrong kind | right):
  Litolff nothing or a staff line 16 | 5 | 330, a barline 8 | 2 | 8, a letter 4 | 0 | 3, a head 1 | 0 | 10, a stem
  0 | 0 | 6, a slur 0 | 0 | 8; Brahms nothing 3 | 0 | 319, a letter 1 | 1 | 4. The readout found no "sign touches sign"
  though at least 6 lost cases are stacked signs by look -- the readout misses joins.
- LINE (2), WRITTEN, STILL OURS: "A sharp, flat or natural directly before a note, at that note's own line or space, is
  that note's sign when its whole shape as this page prints it is there, even with a barline, stem or staff line through
  it. Never out of another note's ink; never when two signs' shapes both fit; never when another note stands between
  the sign and this note." His words already cover: it goes with its note (12-22), in the same bar (11-25), a mark
  crossing a line owns the crossing ink (11-10, 12-01), a shape and size per kind (12-21), boxes identify (11-18,
  12-16), the natural's shape (12-17), a sign seen but not tied makes its note blue (12-24). Ours: "the whole shape as
  this page prints it", the tie-break between two kinds, the new never. The six-and-six sheet is MADE AND HELD
  (`out/print/questions-1224/signs_six_and_six_HELD.png`, key beside it) until the dry run passes.
- LINE (3), FAILS (the study's code unedited, add-only -- it speaks only where today wrote no sign): of 34 lost, plain
  tier 21 right / 0 wrong, joined tier 5 right / 1 wrong (Litolff p5 Clarinet 149 again), 3 cannot tell, 4 nothing; 763
  right notes: 0 changed; 4,394 notes with no sign printed: plain tier names 5 -- 3 REAL INVENTIONS (Litolff p3 Oboe
  155, p5 Clarinet 153, p5 Bassoon 153: each the repeated note after a signed note in a beamed group, reading the
  previous note's sign; no pitch changes), 1 truth question, 1 census slip; joined tier names 4, all inventions, 2 on
  Brahms changing the pitch (p1 Flute 12, p4 Clarinet 78). Manager's look at `look_inv_fs.png`: the three are as said.
- NOVELLO: 185 heads with no sign box before them; it named 9 -- 8 real flats or naturals the detector never boxed
  (the probe's look), 1 wrong (a sharp named a flat at the joined tier; Novello's pages have no sharp shape); 0 named
  where nothing is printed.
- THE CODE ALREADY BORROWS a shape from another page of the same printing when a page has too few (sharps and naturals
  on Litolff pp 1, 2, 3, 8; hollow heads on pp 1, 9) -- it assumes a yes to a question that is with Sean, unanswered.
- TRUTH QUESTION: Litolff p3 Oboe bar 94 beat 0 -- the page prints a courtesy flat before the A-flat; his truth has no
  "!" there. (Carried truth, not approved.)
- ROUND 2 (sent): the new never as an ink test, every case re-run, plain tier must invent 0 and be wrong 0 on three
  publishers, the joined tier reported as blue; the three pitch-changing or wrong joined cases explained; whether the 8
  "read by its ink yet wrong pitch" notes are 2.638's blue notes; borrowing switched off for a count.
- NOT VERIFIED (the probe's): which notes print a sign is derived from our written key and the bar's earlier notes, not
  checked staff by staff; truth notes matched to ours by letter, octave and nearest onset; 97 right notes where the fit
  cannot tell were not looked at.

## FIVE LANES LANDED ON ONE TEST RUN: 2.641, 2.642, 2.645, 2.646, 2.647 (2026-12-24 23:03; main 4a6149422; verified by the manager on the tree: all five lane heads are ancestors of origin/main; each of the three switches reads ON for unset, empty, 1, on and OFF for 0, off, false, no when its own function is called; `python3 -m tools.docindex --check` reads 0 dead pointers and 0 question lines outside the register; CLAUDE.md is 3,227 words; the run's last line `15250 passed, 15 skipped, 6 xfailed in 1269.79s`)
- HOW: four landing agents each prepared and pushed a branch without a test slot; one merged all four and ran ONE whole
  fast tier (21 minutes) where four would have run (Sean 2026-12-24, "How many of the lanes waiting for a machine run
  can be combined?"). No conflict under `tools/`; the keep-both conflicts were ROADMAP, the flags doc, version_memory
  and the two generated documents.
- WHAT MOVED is each lane's own final section above (2.641 final, 2.642 final, 2.645 final, Test upkeep,
  `benchmarks/docs-cleanup-2647-2026-12/FINDINGS.md`). Twenty switches are now ON since the 12-23 night re-gather, none
  measured on a whole movement.
- THE DOCUMENTATION LANDING: one evening's roughly 30 note commits broke 0 of the register's 231 rows and added 1
  question line; the check is not too brittle for nightly use. Phase 2 remains proposed only.
- LEFT: main tracks a stray `version_memory.md-e` (a `sed -i` backup from an older commit); to be removed in a notes
  commit, not by a landing.

## Probe CJ round 3: a flat's bowl that meets its upright only inside a staff line -- the cut is made by the staff-line eraser, and it is WIDE (heads, rests, stems), not a sign fault; no sign-only lane (2026-12-24, filed 23:09; Opus, read-only; STAGED GATHER, shared `staff_line_removal.remove_staff_lines_from_cell` called by `cell_map`; files in the scratch folder `probe-CJ/r3/`; the manager opened `five.png`: Viola 54 and Viola 212 are flats whose bowl sits on a line, the Brahms p4 case a flat beside an eighth rest, Clarinet 275 a sharp against a barline, Viola 84 an eighth rest)
- CAUSE (the probe's): where the staff lines are lifted, the eraser removes every column whose ink run at a line is no
  taller than twice the line's thickness (capped at 0.45 of a space). A flat on a line has the top of its bowl lying
  along the line's lower edge -- those columns are only 3 to 6 px taller than the line, so they go, and the joint
  between bowl and upright goes with them. On the page stroke map (pasted together from that output) the bowl no longer
  touches the upright; the sign reader never takes it in and refuses `one_stem_no_bowl`. In the raw raster the flat is
  one piece. PROCESS LESSON: the 2.206 eraser findings (`benchmarks/staff-eraser-2026-10/FINDINGS.md`) already name this
  "cut window" -- flat bowls, eighth-rest corners, half-note edges, tie ends -- left unfixed and never put on the loss
  ledger as a cause. A mechanism a FINDINGS names as left over goes on the ledger as a cause.
- THE FIVE CASES: Viola 54, Viola 212, Brahms p4 Viola 59 G-flat -- yes, this cut. Clarinet 275 -- no: a sharp whose two
  uprights both stand on the map; its refusal has another cause, not traced. Viola 84 -- no: the box holds an eighth
  rest, not a sign.
- BOTH WAYS, the reader's own rule, nine truth pages: `one_stem_no_bowl` refused 1,404 times (most seeds are stems and
  rests). Joining strokes where the ink runs through the line changes 86; 18 become a sign; 7 of those have a note
  beside them -- his three lost flats, Brahms Cello 9 (his B natural, read as a flat today), and 3 that duplicate signs
  already read from another seed. Of the signs read right today none gained a stroke; of about 1,600 boxed signs 7
  gained a stroke and none changed kind. DRY RUN: reads 4 at his answer, changes 0 right, invents 0. One near-miss not
  verified (Brahms p1, a natural already right gets a partial "flat" twin). NOVELLO: 4 real flats read (the probe's
  look), but THREE are bound by the reader's own `note_of` to the wrong head (a chord's lower head, a neighbour's head)
  -- the join is not at fault, but those would be signs on the wrong note. Not lane-ready for signs.
- THE LIKENESS: on the truth pages 2,187 stroke pairs are one piece in the raw ink across a line and do not touch on
  the map -- heads cut in pieces 558, rest pieces 255, a head cut from its stem 152, arc pieces 47, others. The join
  belongs in the stroke map's touches (read from the raw raster where the eraser took more than the line), not in the
  sign reader; every reader gains, and the head and rest readers' cut-offs would move -- a bigger lane than this one.
- ON THE LEDGER AS A FIRST CAUSE: "the staff-line eraser cuts a mark where its ink lies along a line", sized by heads,
  stems and rests as well as signs. NOT counted yet by what is LOST downstream of each cut pair -- that count (how many
  of the 2,187 pairs end as a lost or wrong mark of his) is the proof-of-reach probe this would need before it is a
  lane. Passed to lane 2.653 (the ink layer traces the raw ink and should not inherit the cut).
- INK OR BOX: the joint, the line thickness and the run through the line are ink; the kind is the joined strokes' ink;
  the note beside is the head's BOX (`note_of`); which boxed signs were checked is box only.
- NOT VERIFIED (the probe's): the pair counts can chain through a third stroke; the boxed signs' input was approximated
  by box overlap, not the reader's own cell map; Novello's owners by look only; which twin wins at Brahms p1.

## Probe CU round 2: the lost sign before a note -- the plain reads now pass the dry run (21 right, 0 wrong, 0 right changed, 0 invented on nine truth pages and Novello); the three proof lines are written; NOT a lane until Sean says (2026-12-24, back 23:25, filed 23:26; Opus, read-only; files in the scratch folder `probe-CU/r2/`; the manager read `score2_fs.txt`: Litolff lost 18 read right plain, 5 right and 1 wrong joined, 4 nothing; 3,437 unsigned notes silent; the two "named where none" are Oboe 94 and Clarinet 229 below)
- CAUSE (the probe's): every invention of round 1 was the reader taking ANOTHER NOTE'S sign -- five times the previous
  note's sign at a repeated note in a beamed group, once a chord neighbour's sharp. None came from reading a shape
  badly. The cure is a rule about which note a sign belongs to; no fit number was changed. PROCESS LESSON: where the
  "is a head between" test fell back to a box centre, the box was a false head every time (twice a box sitting on a
  flat, once a 100-pixel sliver) -- the test must count fitted head ink only.
- THE TWO NEW NEVERS, in a musician's words: never when another note's head stands between the sign and this note;
  a sign belongs to one note -- a sign read for another note of the staff is not this one's. "Between": a fitted head
  on the same staff whose ink centre lies right of the sign's and left of this head's by more than 0.35 of the head's
  width (0.35 is OURS and may only narrow; a chord note on the same stem falls inside it). "The same sign": the two
  fits within 0.3 space across and 1 space up or down (the 1 space is OURS).
- LINE (3), THE DRY RUN, add-only (speaks only where no sign is written today): plain reads X = 21 right (Litolff 18,
  Brahms 3), 0 wrong; 763 right notes 0 changed; 4,394 unsigned notes: 0 invented at the plain reads -- the two it
  names are Litolff p3 Oboe 94 (the page prints a courtesy flat his truth does not mark: a truth question) and p7
  Clarinet 229 (the probe's own counting slip: a unison, the sharp is the twin note's). No right read was lost to the
  new nevers. Lower-confidence reads (a sign joined to other ink), to be written BLUE: 5 right, 1 wrong (Litolff p5
  Clarinet 149, a sharp whose left upright runs into the barline, fitted as a natural; no plain never stops it; its
  blue note would not carry the sharp among its candidates), 0 invented. Novello (no truth, the probe's look): 8 real
  flats and naturals the detector never boxed, 1 lower-confidence wrong (a sharp called a flat -- Novello's pages
  have no sharp shape), 0 named where nothing is printed.
- BORROWED SHAPES (sizes a question that is with Sean, unanswered): 7 of round 1's 26 right reads used a sign shape
  borrowed from another page of the same printing and 2 a borrowed head shape; no invention did. With borrowing OFF
  Litolff reads 13 plain right (not 18), 2 lower-confidence right (not 5) and 3 lower-confidence wrong (not 1); Brahms
  is the same. So page-only X = 16, with borrowing 21.
- FROM THE TREE: the "read by its ink yet wrong pitch" notes are 7, all 2.638 doing what it was built to do (written
  blue at the key's pitch; no sign dropped). On the 8 right notes where the fit names another kind the BOX's kind is
  right and the fit is wrong (three are an upper chord note's flat taken for the lower; Brahms 4 sharps called
  naturals, 1 natural called a sharp) -- silent today because a sign is written; a reason the reader must stay add-only.
- IF BUILT: at GATHER (ink and boxes only), tied to its note at ADJUDICATE beside 2.638; never speaks where a sign is
  written; never counts "between" from a box; never names a kind the page has no shape for. It overlaps lane 2.653
  (the ink layer for every boxed symbol): the sign would be that layer's first kind wired in, not a second reader.
- NOT VERIFIED (the probe's): Novello by look only; the one-sign never tested offline and only on notes the dry run
  asked; the two numbers of ours are not measured on marks Sean has judged; Litolff truth carried, not approved.
- ALSO FOUND TONIGHT, test upkeep: `tools/omr/tests/test_staged_capture.py` (slow tier, 61 tests) fails 7 on main
  79b5a443a on stale expectations (e.g. GLYPH_BOX readers expected as two names where five are registered) -- run by
  the manager; not caused by any lane out tonight; for the next upkeep pass.

## 2.652 final: a flat under another sign in a chord is read from its own upright -- SENT to the second combined landing run (2026-12-24 23:36; Opus; lane head d490a75c6; STAGED GATHER sign reader, `accidental_family.read_from_its_own_upright` called in `family_row`; switch `OMR_STACKED_FLAT_READ_FROM_ITS_OWN_UPRIGHT`, built OFF; the manager compared the saved Brahms files himself: unset MusicXML byte-identical to main's; ON differs only by six notes losing their blue guessed-flat mark; `bar_truth` pp 1 and 4 show every kind 0 moved and no row whose flag changed is a wrong note; judged totals identical in both arms, 77 / 9)
- CAUSE (the lane's): in a chord with a sign on each of two notes printed one above the other, the lower flat's box
  takes in the foot of the upper sign's upright -- 13 to 43 per cent of that upright's ink, above the 15 per cent bar
  for growing a mark -- so the reader makes that upright part of the lower flat, sees two uprights with the right one
  far higher, answers unclear, and a right flat is written blue. Found tonight as well: the sign's place was measured
  on that stretched box, 0.6 to 1.1 of a line-or-space too high. PROCESS LESSON: Probe CK found it by saved features
  and by eye; only the real reader on rebuilt cells showed the hidden place error and that a whole-sign stroke hands
  its share to every one of its parts. Reproduce through the real functions before choosing where a fix goes.
- TWO FORMS DRY-RUN THROUGH THE REAL READER on every boxed sign of five saved records. The BOX form (a stroke mostly
  inside another sign's box is that sign's) caught 4 of the 8 and changed 6, 9 and 15 other signs on the three Litolff
  records and 4 on Brahms (a double sharp turned unread): rejected. The INK form, built: on a box labelled a flat whose
  reading is "right upright much higher", an upright that starts higher than the flat's own and whose foot stops above
  the middle of the flat's own bowl belongs to the sign above; it is set aside with every stroke above the bowl; what
  is left must read a flat at a flat's size or the sign stays unclear and blue. No new number.
- WHAT CHANGED: Brahms pp 1, 4 -- six notes blue -> plain, each with its flat right (Flute 61, 62; Oboe 62; Clarinet
  61; Violin 61, 62); blue marks 245 -> 239; red bars 14 and notes not written 1,001 unchanged. Viola 13's flat now
  reads but its note stays blue for another cause. Litolff: 0 readings change in the dry run -- NO Litolff file was
  exported. Novello: 2 readings change, both flats by the lane's look (`l2652/nov_changed.png`), no file exported.
- INK OR BOX: the kind and "is a sign above" are ink; the detector's label only confirms the box is a flat; the sign's
  place is now the kept ink's extent, not the grown box.
- TESTS: 38 of its own from real strokes (8 stacked flats, 6 controls; each guard removed fails a real control); the 13
  sign-reader test files plus registry and flag checks with the switch ON: 259 passed, 1 failed (its flag row's form),
  fixed, 17 passed. WHOLE FAST TIER NOT RUN (Sean "Yes": the combined landing run).
- LEFTOVERS BY CAUSE: Viola 13's note blue for an untraced cause; the page-level claim (`not_a_note_first`) reads boxed
  signs with its own copy of the reader and still refuses these flats' ink -- which ink is claimed, not the written
  file; the whole Brahms movement (about 20 expected) not counted.
- NOT VERIFIED: the proof is a replay of saved records, not a gather; no Litolff or Novello written file.

## Probe CV: what the staff-line cut loses -- about 8 of his marks against about 610 cut and written right; NOT a lane; the join goes into the ink layer (2026-12-24, back 23:50, filed 23:53; Opus, read-only, ten minutes; STAGED GATHER, the shared eraser; files in the scratch folder `probe-CV/`; the manager opened the sheet of twelve: tiles 1 to 3 are flats whose bowl is parted from the upright on the cut map and whole on the page, 7 and 8 quarter rests parted at a line; a second round is out for ties, slurs, dots and the readers' own reason words)
- CAUSE (the probe's): the cuts are real, and almost all are harmless downstream. On the nine truth pages: SIGNS lost
  by the cut 5 (all Litolff: Viola 54, Viola 212, Bassoons 81 -- a flat cut in two and written as a double flat --
  Violin 168, Clarinet 229), cut and lost by another cause 7, cut and right 141; RESTS lost by the cut 3 (Litolff Oboe
  159 and Clarinet 277 quarter rests unread; Horn 111 an eighth rest whose blob was written as two notes), cut and
  right 169; HEAD PLACE 0 confirmed and 4 doubtful, cut and right 301; stem join 0. Brahms: 0 lost in every row. Signs
  lost with NO cut: Litolff 79, Brahms 4 -- the cut explains about 5 of roughly 95 lost signs. PROCESS LESSON: a cut
  you can count in the ink is not yet a loss. Probe CJ's 2,187 pairs looked like a wide first cause; placing each of
  his marks at its own box shows about 98 per cent of cut marks come out right. Place each mark and look at it on the
  page BEFORE a likeness count is called a cause -- the manager filed "a FIRST CAUSE for the ledger" an hour too early.
- THE PAIR LIST REBUILT from the pipeline's own readout dumps, no chains possible: 2,065 pairs (Brahms 1,136, Litolff
  929; Novello 151); 801 have one side under 15 px (line residue, not a cut of a mark); by kind sign|sign 389,
  head|stem 178, rest|rest 156, head|head 110, arc|arc 55.
- PROOF LINES: (1) partly -- counted from the readout's ink and where each item is written, not yet from each reader's
  own refusal; (2) OURS: "Ink that runs on through a staff line belongs to the mark it continues: the line is lifted,
  the mark is not. Never join two marks that only the line connects. Never count a column as the mark's when it holds
  only the line's own thickness." (his 11-10 and 12-01 words cover the first half); (3) NOT written -- no reader was
  replayed with joined strokes.
- WHERE A FIX WOULD LIVE: not the eraser (2.206's option B closed this gap and left 4,659 new specks on Litolff and
  8,645 on Brahms; the readers' cut-offs are set on the cut ink); not a lane per reader. The join belongs in the 2.653
  ink layer, which traces the raw page. The three rests go on the ledger as "a rest cut at a line".
- NOT VERIFIED (the probe's): every loss call is a look, not a trace through the stages; ties, slurs and dots not
  attributed; the Litolff files predate tonight's landings; Litolff truth carried, not approved.

## 2.653 round 1: the ink layer as a module (no existing file edited) -- the SIGN kind passes its proof page-only; most other kinds would break marks that are right today; round 2 wires the sign kind only (2026-12-24, filed 23:53; Fable; branch `lane-2.653` 17d7564eb = `ink_shape_layer.py` 1,059 lines, its test file, one data file; STAGED; the manager checked the branch's three files and read the sign dry-run logs: Litolff 14 lost read right, 8 cannot tell, 8 nothing, 3,438 unsigned silent, 1 named at the same pitch; Brahms 3 lost read right)
- CAUSE (the lane's): a shape fit asked ONE KIND AT A TIME is fooled, and the fooling ink is always another mark's --
  a natural passing for a flat where the page had not learned naturals, a slur's thick middle for a beam, a staff line
  for a tie, a ledger line's stub for a dot. The box was the problem in none. What stops them is asking the rival
  shapes on the same ink and requiring ink of the mark's own. PROCESS LESSON: two free-shape readers stated a never in
  their definition that the code did not hold, seen only on tiles of READ marks -- a reader's reads need a look as
  much as its refusals.
- THE SIGN BEFORE A NOTE (Probe CU's rule inside the module; page-only, add-only; heads from fitted ink only): of 34
  lost signs 17 read right at the plain tier (Litolff 14, Brahms 3), 0 wrong, 9 cannot tell, 8 nothing; 0 of 763 right
  changed; of 4,394 unsigned notes 1 named (Litolff p7 Clarinet 229, the unison twin's printed sharp). Against Probe
  CU's 16: it reads 6 CU did not read plainly and misses 5 CU read (a page with no sharp shape; three naturals where a
  flat's shape also fits; one with too little ink of its own). TWO NEVERS ADDED, each from a real wrong read: a shape
  the page prints but has no place learned for is a rival, never named (Brahms p1 Violin 9, a natural read as a flat);
  a page with no shape for one of the three signs names none (a Novello p5 natural read as a plain flat; costs 4 right
  reads on Litolff pp 1 to 3). NOVELLO: 3 named, all real unboxed flats by its look. LENDING shapes between pages, as
  this module does it, is WORSE than page-only (16 plain right, but 1 wrong plain -- p5 Violin 170 -- and 1 invention
  that changes a pitch) -- the opposite of Probe CU's count (21 against 16, fewer wrong); not reconciled. Where a sign
  is already written and the fit names another kind: 3 times, right once, wrong twice -- it never overrules. 979 notes
  have no head found by ink and are not asked. "One sign, one note" fired on no note: not proven through the module.
- EVERY OTHER KIND, "would it break what is written right today" (its own definition; counts the lane's): PASSES --
  Litolff stem (0 of 216); Brahms ledger line, block rest, eighth up-flag, sharp. FAILS NARROWLY -- Litolff ledger line
  1, block rest 2; Brahms dot 1, eighth rest 2, black head 3. FAILS -- Litolff black head 36 (heads fused to a second
  head), hollow head 69 (real heads refused by a narrow margin), natural 46, flat 38, quarter rest 23, clefs 28, arc
  545, beam 68; Brahms natural 48 (p1's sharp and natural pictures are one shape), down-flag 19, arc 113, beam 120.
  For arcs and beams "right today" is an upper bound: of 40 refused "right" ones looked at, 36 are boxes on staff
  lines, hairpins or slurs. A held-out half of each page's boxes reads at the same rate as the learned half.
- "THE INK SAYS THIS IS A DIFFERENT SYMBOL": Litolff 134 boxes, Brahms 138, Novello 57; taking them would change 45
  Litolff and 24 Brahms marks that are right today, so none is taken on the layer's word. A helper's look: Litolff box
  right 30, ink right 27, neither 16; Brahms box right 23, ink right 42, neither 28. Brahms "sharp -> natural" (24) is
  NOT SETTLED: the helper says the ink is a natural all 24 times, Probe CU found the box right 8 of 8.
- ALL INK, share of each page: staff lines 43-61 per cent; traced to one mark 18-24 (Novello 10); shared 6-9; excused
  by a barline or bracket claim 9-20; left over 9-17 (by a helper's look mostly letters). Marks that are one piece on
  the raw page and parted by the eraser: Litolff 502 of 5,928 read marks (hollow heads 274, flats 166), Brahms 268 of
  3,013, Novello 61 of 656 -- the layer traces the raw page and is not cut.
- TWINS: Litolff 3,114 and Brahms 1,622 boxes are "the same ink as another box" (a helper's 80 tiles: 67 one mark);
  the 131 Litolff s boxes called the same ink as an f are the layer wrongly merging the two letters of sf.
- TWO QUESTIONS IT RAISED, HELD by the manager (not put to Sean): what to write on a page that lacks one sign's shape
  -- decided as OURS for round 2: blue with the missing kind among the candidates, counted on three publishers; and
  whether a short straight slur end that thins to a point is an arc -- parked with the arc kind, which is far from
  passing.
- ROUND 2 DISPATCHED (a fresh Fable agent, branch `lane-2.653-r2`): the sign kind only -- registered, one GATHER
  function and one new quantity, one add-only adjudicator beside 2.638's, the export sibling, switch
  `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK` built OFF; front-end rounds first, page reads last, whole fast tier at the
  combined landing.
- NOT VERIFIED: every per-kind count is the lane's or a helper's; the manager looked at no tile of round 1; nothing on
  a whole movement.

## FOUR LANES LANDED ON THE SECOND SHARED TEST RUN: 2.648, 2.649, 2.650, 2.651 (2026-12-25 00:03; main 580d65594; verified by the manager on the tree: all four lane heads are ancestors of origin/main; `key_only_as_read_enabled()` and `far_tie_by_ledger_count.enabled()` read ON for unset, empty, 1, on and OFF for 0, off, false, no; the tie's mode reads `plain`; `flow_map --check` current; `docindex --check` 0 and 0; the run's last line `15321 passed, 15 skipped, 6 xfailed in 1139.38s`)
- No conflict inside a function body; `lilypond.py` (2.642's slash call and 2.648's key change) and `ownership.py`
  (2.641, 2.651, 2.649's comments) merged without one. `staged.stale_default_text` read open=0 on the merged tree at
  its first real use -- tonight's eight flips had each updated their own words.
- `staged.check` TOTAL is 261, not the 259 lane 2.650 measured: the two extra are both from the 2.638 landing earlier
  the same evening, found by the manager -- `staged.health` "sign_by_its_ink: NO staged test names it at all" and
  `staged.brakes` "sign_by_its_ink computes a reason at run time". Not from this run. For the next upkeep pass, with
  the seven stale slow tests in `test_staged_capture.py`: the open-findings number is meant to go down.
- TWO SHARED RUNS COST 21 + 19 minutes of test time for nine lanes, where nine separate landings would have run nine
  tiers (about 3 hours at tonight's 20 minutes each, more under load); no failure had to be traced to a lane. Whether
  shared runs become the standing rule is still to be put to Sean.
- What moved is each lane's own final section above. Twenty-two switches are ON since the 12-23 night re-gather, none
  measured on a whole movement.

## Probe CV round 2: by the readers' own saved words the staff-line cut loses 5 of his marks -- 2 unboxed flats and 3 ties inside a system; CLOSED as a lane of its own (2026-12-24, back 23:58, filed 12-25 00:03; Opus, read-only; files in the scratch folder `probe-CV/r2/`; not looked at by the manager beyond the report)
- CAUSE (the probe's): the cut is harmless wherever the mark has a detector box -- the detector reads the raw page,
  and the mark's kind and place come from that box and from raw-ink readers. It costs only where a reader starts from
  stroke-map pieces with no box (the page sign reader on the unboxed flats Viola 54 and Viola 212, refused
  `one_stem_no_bowl`) or traces a mark through the eraser's output (`cv_system_arc` on `arcs_system.composite_ink`:
  three ties lying along a line break there and file `end_unanchored` -- Flutes 46 left blue, Horn 101 turned into a
  slur, Violin 112 written not tied). PROCESS LESSON: deciding by look overcalled it -- round 1's 8 became 2 once the
  readers' words were read; six had an earlier cause (the detector named the mark wrongly; an owner bound the sign to
  a duplicate box; the bar crop clipped the rest; no box at all). The reader's words come before the look.
- BOTH WAYS, nine truth pages (lost by the cut | cut and lost by another cause | cut and right): signs 2 | 10 | 141;
  rests 0 | 3 | 169; heads, stems, flags 0 (1 open, Cello 273) | 3 | 301; ties and slurs 3 (4 open) | 8 | 98; dots
  0 | 0 | 0 (no augmentation dot is cut). Brahms 0 in every row. 62 arc pairs could not be placed at a start note and
  are not counted. The 8 tie losses by another cause are ties running into the end of the system.
- WHAT FOUR LANDED READERS ARE HANDED: 2.635 (a note at the staff's edge) the raw page; 2.614 (a half note's head
  along its stem) raw ink but strokes named from the cut map; 2.637 (ties and slurs by ink) and 2.638 (a sign by its
  ink) the ERASER'S OUTPUT. So the two readers Sean asked to judge by ink judge on cut ink; the cost measured so far
  is the three ties above.
- THE 30 CUT-AND-RIGHT PAIRS LOOKED AT: 28 are real cuts of one mark (12 heads split along a line, 6 Brahms eighth
  rests split into blob and tail, 5 ties crossing a barline at a line, flags, stem tips); every non-arc one has a
  detector box over the cut.
- CLOSED: no lane. The join belongs where erased ink is consumed -- the 2.653 ink layer (raw page) and the arc trace.
  ON THE LEDGER BY CAUSE: three ties cut where they lie along a line (the arc trace runs on erased ink); two unboxed
  flats (the lost-sign reader in 2.653 reads the raw page -- check them in its round 2); Horn 111's rest (no box, the
  unboxed-rest reader filed nothing: cause unknown); Bassoons 81 (a flat boxed as a double flat at 0.67); Violin 168
  (the sign's owner chose another sharp's box); Clarinet 229 (the sharp's only box is a G clef at 0.28); Oboe 159
  (a rest clipped by the bar crop); 8 ties running into the end of a system.
- NOT VERIFIED (the probe's): ties matched by start-note geometry with windows of ours; whether `end_unanchored` is
  first caused by the cut or by the trace's own threshold (no replay); Novello not looked at this round.

## 2.644 final: a dynamic's letters re-read from its own ink -- built OFF, every change written blue (2026-12-25 00:31; Opus lane, branch `lane-2.644` head 71d0f7a5c holding main 2393b3f9c; STAGED, all five stages; the manager checked the branch, compared the files and read the score sheets -- what the manager did not re-run is marked [lane])
- CAUSE: on a scan the detector's letter boxes spell the dynamic, and spell it wrong in four repeatable ways -- a doubled or
  tripled box turns ff into fff or ffff; one box over both letters turns ff into f; the s of sf is never boxed, so sf reads f; a
  letter between two staves is boxed under both, the lower copy cut at the cell edge inside the upper, and a reader working one
  staff at a time splits the word. The spelling was lost before the boxes were joined. The reader (`dynamic_letters_ink.py`, 837
  lines, switch built OFF) counts the f and p strokes and looks for an s in the dynamic's own ink.
- PROCESS LESSONS [lane]: the dry run outside the pipeline missed the cross-staff twin boxes -- the pipeline moved 1 Brahms
  dynamic where the dry run promised 4, and only a read through all five stages showed it. Two "never" rules built from box
  neighbours both failed on real cases (Brahms Cello 63 "piu f", Litolff p1 bar 19 "cresc. f"); the never that holds is read
  from ink alone: how much blank paper lies left of the s (cut 0.65 of a staff space; words at or under 0.44, real sf at or over
  0.85 -- a cut-off measured on two publishers, so under 4.7 it may only NARROW: every change is blue).
- WHAT CHANGED IN THE WRITTEN FILE (manager's own count from `l2644/out3/*.on.musicxml` against `*.unset.musicxml`): 24
  dynamics on the five records, EVERY ONE BLUE (`#1F6FEB`), none plain, nothing else in any file moved. The lane's report says
  "31" in one place; its own lists add to 24 and so does the manager's count -- 24 stands. Brahms br014: 4 (P12 m33 f->ff, P13
  m23 fff->ff, P2 and P3 m38 f->sf). Litolff f013: 7 (P1 m40 ff->sf; P4 m39, P6 m43 f->sf; P1, P2, P3, P10 m60 fff->ff). f0259: 8
  (P1 m88, P2 m88, P5 m29, P8 m89, P9 m89, P10 m90 f->sf; P1 m90 nothing->sf; P1 m99 ffff->ff). f078: 3 (P1 m32 ppp->pp, P2 m52
  ffff->ff, P9 m79 f->ff). Novello: 2 (p8 staves 14 and 16 bar 20, f->ff).
- AGAINST HIS BARS (the lane's saved score sheets, read by the manager; only the dynamic row moves on any page): Brahms p4
  wrong->right 2, unwritten->right 2; p1 nothing. Full-size Litolff (CARRIED truth, not approved by him): p1 3, p2 1, p3 4 (2 in
  marked bars), p5 0, p7 1 + 1 unwritten->right, p8 1, p9 5 + 2 -- 15 wrong->right and 3 unwritten->right. right->wrong 0,
  unwritten->wrong 0, right->gone 0 on every page. The wrong dynamics it repairs were HIDDEN (written plain) in 19 of the 22.
  Novello's two are off his pages; the manager looked at the crop (`l2644/nov_final.png`): both print ff.
- JUDGED [lane]: totals identical in both arms on all four records (br014 77/9, f013 2/5, f0259 3/5, f078 1/1): right->wrong 0.
- UNSET ARM: `br014.unset.musicxml` and `f013.unset.musicxml` byte-identical to the main arm (manager's `cmp`; main 431e3c1ac).
- INK OR BOX: ink -- the stroke counts, whether an s is there, the blank paper left of the s, the reference f height from the
  page's own clear f. Box -- where to look, and WHICH WORD A LETTER BELONGS TO: cross-staff twins are still joined by one box
  lying inside the other. That join is a box value and goes on the ledger, not to another round here.
- TESTS [lane]: its own set 147 passed on the final head with no switch set; reach 0 unregistered; `flow_map --check` current.
  Whole fast tier NOT run on the final head (it ran once earlier at d6d7e8f29: 4 failures, both causes fixed) -- the shared
  landing run is the gate.
- LEFTOVERS, each by its own cause, for the ledger: the cross-staff join by box containment (a count only: a same-ink-body test
  keeps 673 of 686 twin pairs, loses 13, not looked at on crops); Novello p8 staff 15 bar 20 stays f where the print has ff (the
  manager saw it on the crop; the dry run read ff, the pipeline does not -- not traced); Novello p4 ppp->pp moves in the dry run
  and not in the pipeline; Litolff Violin 228 fz->ffz; the unboxed sf at Litolff Flute 283 and 286; a word dynamic (2.645) may
  be written beside a blue letter guess -- no case seen.
- LOCKS [lane's own account]: it released a page-read slot early twice (22:53, 23:33) and once ran an arm without a slot; the
  final run held its slot until all twelve pids had exited.
- NOT VERIFIED: the judged totals and the test counts are the lane's; main arms exist for br014 and f013 only; the Litolff
  truth is carried.

## Probe CY: erase everything accounted for, then read what is left -- round 1 (2026-12-25 01:01; Opus, read-only, about twenty-five minutes; Sean: "erase everything accounted for and have a reader see what is left ... Let's test this out"; STAGED, end of GATHER; tree c5c78f3fd; Brahms from Probe CW's fresh read, Litolff from `l2644/out3` unset arms; the manager looked at `sheet.png` and `tiles.png` and at nothing else -- every count below is the probe's; files `probe-CY/` in the manager's scratchpad)
- CAUSE of the round's main weakness, and a finding in its own right: the "accounted for" map is `claim_readout ink` -- GATHER's
  claims plus the stroke-owner verdict -- and it is NOT the finished read's account. Marks read later are missing from it
  (unboxed rests found by the empty-bar search, heads read by ink, signs read by ink): their ink shows as "left" though we write
  them right; about 56 head boxes on Litolff p3 have half their ink unclaimed (not traced). The manager saw it on the sheet:
  whole rests and pieces of ties stand black in "what is left" on the Litolff strip. On Brahms the staff-line eraser leaves whole
  stretches of line (5.3-6.4% of the page's ink). PROCESS LESSON: an erase-and-look pass must erase on EVERY claim of the
  finished read, and today no such map exists; and a reader trained on whole notation finds nothing in torn-off pieces.
- WHAT IS LEFT: share of the page's ink -- full-size Litolff 1.3-3.2% a page; Brahms 8.1 / 8.2%, about 2% once the missed line
  stretches are set aside; Novello 2.1 / 1.3%. Pieces above a speck: Litolff 466-858 a page, Brahms about 1,300, Novello about
  400. Sorted: EDGES of marks already read 207-522 a page (stems 66-161, heads 69-151, then rests, clefs, flags, dynamics;
  barlines few now); LINE SCRAPS 156-270 (Brahms about 700); FREE pieces 45-96 a page (words break into letters here).
- HIS MARKS, BOTH WAYS (never-boxed things on the nine truth pages: 92 -- Brahms 39, Litolff 53; Litolff truth CARRIED): ink
  standing in what is left 56 (Brahms 18: words 6 of 8, rehearsal letters 2 of 2, trills 2 of 2, staccato 6 of 10, signs 2 of
  6; Litolff 38: words 16 of 16, staccato 6 of 6, rests 4 of 6, signs 7, heads 3, trill 1 of 2, slash 1 of 2); ink claimed by
  something else 36 (every hairpin, tie and slur; all Brahms heads). Every other kind of first loss was read and claimed: a
  reader of leftovers cannot reach it. Of twelve free pieces drawn at random: 3 real marks, 2 word letters, 7 junk (the dot of
  an i, a full stop, slivers, a title letter) -- the manager's look at the tiles agrees.
- CAN A READER NAME IT (dry): (a) the page's own shapes (`ink_shape_layer`, lane 2.653, read-only): Brahms asked 461, named 22
  -- 5 right (never-boxed staccato), 3 on marks already right, 14 on nothing; Litolff asked 1,560, named 65 -- 10 right (5 never
  boxed), 20 on marks already right (whole and eighth rests the map did not hold), 35 on nothing (22 dots); silent on 46 of the
  56. Words have no shape in that layer. (b) the DETECTOR shown only the leftovers, staff lines kept (Brahms p4, Litolff p3):
  0 of 32 never-boxed things boxed right; 607 boxes on Brahms leftovers, 559 on nothing (missed line stretches called beams);
  the same detector on the FULL page at a low floor puts a right-kind box near 17 of the 32 (place matching loose). The probe's
  erase left grey fringes in the detector's image -- its forms were not clean.
- SEAN'S TWO SENTENCES: "would we find some of what is left unboxed by the first read" -- the INK is there for 56 of 92, the two
  readers tried name 10 and 0; "less on the page to confuse the reader" -- NOT for the detector: alone, a dot without its note
  and letters without their word are harder for it.
- TIME: the erase-and-sort about 2 s a page inside a read (the claim map exists); shapes reader 13-18 s a page (7-11 s of it
  learning the page, which 2.653 does anyway); detector on leftovers 48-51 s a page, the same as the first detector pass. So: a
  small extra pass for a shape reader, a second detector pass for the detector; no new gather for either.
- WHERE IT SITS: after every page-wide reader has claimed, before the single marks are decided. A NOTE at every unnamed piece:
  45-96 a page (200-270 with the bigger edges) against about 9 real marks a page on Brahms and 5 on Litolff -- noise today.
- PROOF OF REACH, round 1: (1) a staccato dot nobody boxed, standing free: lost 16 (Brahms 10, Litolff 6), ink in the leftovers
  12; (2) rule: a dot of the page's own dot size, clear of every mark read, above or below a head, is a staccato; never inside
  or after a word's letters, never on a line, never just right of a head; (3) dry run of the RAW reader (the nevers not applied):
  reads 8, changes 0 right, INVENTS 34 -- line (3) fails. Not a lane as tested.
- ROUND 2 (the manager's, under Sean's 12-24 "Don't be afraid to send them back for more rounds"): the same test on a COMPLETE
  account (every mark the finished read writes, erased with a hair's margin; line stretches by the staff's own geometry); the
  dot rule with its three nevers applied; the text reader asked of the leftover word clusters (22 of the 56 are words); the
  detector not repeated.
- NOT VERIFIED: every count; his marks were placed with generous windows; the 56 of 92 is the probe's look at crops, not a
  reader's rule; Novello has no truth; the Litolff truth is carried.

## Probe CW: what each layer ANSWERS and how much of it is right -- the first count that is not only losses (2026-12-25 01:07; Opus, read-only, fifty minutes; Sean: "Can you tell me how much each layer of the pipeline gets correct or answers what something is?"; STAGED; the four truth records RE-ADJUDICATED on main (c5c78f3fd's pipeline code) from their saved gathers, so only the stages after the page is first read ran afresh; the manager checked that every row of both tables adds to N and that `funnel.json` and `final/agg.txt` hold the report's numbers, and looked at no crop; files `probe-CW/` in the manager's scratchpad: `funnel.json`, `final/agg.txt`, `final/things.json` (one row per printed thing), `look.txt`, `look_*.png`, `arms/*.main.*`)
- CAUSE (why this was never known): the record was only ever read for losses. Read for answers it shows two layers carry nearly
  the whole score -- ADJUDICATE and EVALUATE -- and that "best guess" (INFER) and "blue" are different things. PROCESS LESSON:
  credit a layer from the verdict's own decider and the file's own guess record, never from the colour; and say which stages a
  read re-ran (here GATHER did not: the slash and C-clef rows are stale; 2.623, 2.624, 2.626's GATHER part on both publishers,
  and on Brahms also 2.610, 2.613, 2.614, 2.616, did not run; 2.635 was silent on Brahms, which has no page sizes).
- THE UNIT: one printed thing of his on the nine truth pages -- Litolff full size (CARRIED truth, not approved by him) N =
  10,246; Brahms N = 4,095. Columns: answered here | right (of them blue) | wrong | first lost here (+ hanging on it).
  LITOLFF: detector 0 | - | - | 33 (+29); GATHER 0 | - | - | 29 (+4); ADJUDICATE 6,819 | 6,680 (818 blue) | 139 | 87 (+109);
  EVALUATE 2,776 | 2,767 (82 blue) | 9 | 0 (+8); INFER 1 | 1 | 0 | 0; EXPORT 19 | 12 | 7 | 14 (+13); layer unknown 232 right |
  56 (+17) lost. RIGHT IN THE WRITTEN FILE 9,692 of 10,246 (94.6%); wrong 155; lost 219 + 180 hanging.
  BRAHMS: detector 19 (+14) lost; GATHER 21 lost; ADJUDICATE 2,740 | 2,705 (165 blue) | 35 | 31 (+38); EVALUATE 1,136 | 1,136
  (31 blue) | 0 | 0; INFER 1 | 1 | 0 | 0; EXPORT 7 | 5 | 2 | 14 (+7); layer unknown 40 right | 22 (+5) lost. RIGHT 3,887 of
  4,095 (95.0%); wrong 37; lost 107 + 64 hanging.
  WRITTEN WHERE NOTHING IS PRINTED (beside his N): Litolff 82 (58 first, 51 at ADJUDICATE); Brahms 52 (40 first, 39 at ADJUDICATE).
- BY KIND (right / wrong / lost unanswered (+hanging); Litolff | Brahms). PITCH (3,831 | 1,367): detector lost 25 (+13) | 7
  (+2); ADJUDICATE 1,446 / 76 / 27 (+33) | 343 / 8 / 5 (+11); EVALUATE 2,177 / 0 | 986 / 0; right in the end 3,633 | 1,331.
  LENGTH (3,829 | 1,364): ADJUDICATE 3,679 / 13 (+35) | 1,327 / 6 (+15); EVALUATE 13 / 9 | 2 / 0; INFER 0 | 1; right 3,749 |
  1,335; no length is first lost before ADJUDICATE. SIGNS, the probe's own subset of pitch (470 | 361): never boxed or read 15
  (+13) | 4; ADJUDICATE 193 / 25 / 11 | 119 / 4; EVALUATE 186 | 232; right 379 | 351. RESTS (1,286 | 562): ADJUDICATE 679 | 400
  right, EVALUATE 576 | 148 (all "a whole rest is the bar"). TIES (490 | 188): ADJUDICATE 304 / 8 / 34 | 154 / 7 / 10; 90 | 8
  right with the layer unknown. SLURS (126 | 117): 73 / 7 / 13 | 86 / 5 / 3; 25 | 13 lost with the layer unknown. DYNAMICS
  (343 | 110): 298 / 33 / 9 | 91 / 6 / 7. ARTICULATIONS (148 | 229): 134 | 206 right; never boxed 8 | 12. WORDS (95 | 57): 67 |
  38 right; the text reader missed 16 | 8. HAIRPINS (2 | 89): Brahms 60 right, 10 refused by the hairpin reader. SLASHES (84 |
  6) and clef changes: layer unknown (no verdict carries them). Header facts (clef, key, meter per staff): his bar truth does
  not hold them -- not scored.
- WHAT SURPRISED THE PROBE: (1) BLUE IS NOT INFER: of the right blue answers 818 | 165 are ADJUDICATE readings below the READ
  bar; 2 in all are INFER's. (2) INFER is close to silent on notes: on the four records it decided 2 lengths and 8 pitches;
  only 71 lengths reached it narrowed. (3) For a note INSIDE the staff no layer "decides" its line or space: GATHER measures it
  from the head's ink and EVALUATE names the note from that place and the clef -- 2,177 | 986 right, 0 wrong. (4) Every written
  note starts from a box of the detector or its rescue passes (Litolff 4,804 + 136, 14 with none recorded; Brahms 1,866 + 32):
  a head the detector misses is gone before any decision.
- HOW CREDIT IS READ: the written note's box id (`rg`); length = the earliest `duration` verdict holding the written value,
  followed back through `supersedes`; pitch = ADJUDICATE where a decided head-place verdict exists, else EVALUATE
  (`restate_pitch` on GATHER's ink reading); blue = the file's own `reengrave:guessed {stage, rule}`; marks with no note of their
  own (dynamics, words, articulations, ties, slurs, hairpins) are credited BY BAR, not by mark -- weaker.
- THE TOTALS AGREE with the ledger on every kind and page (Litolff 432 first + 204 hanging; Brahms 184 + 76 -- against 12-24's
  461 and 191) and with the bar-truth scorer's right, wrong and unread per page.
- THE PROBE'S LOOK: 30 things on crops, 27 agree; 2 had been charged to the detector where their own GATHER reader missed them
  (rule fixed before the final count); 1 could not be confirmed (a Brahms staccato not visible on the crop).
- NOT VERIFIED: the Litolff truth is carried; by-bar credits; "sign" is our own kind; which un-re-run switches change GATHER
  rows was taken from git log; nothing looked at by the manager on the page.

## 2.656 round 1: everything that happens at every layer -- every mark followed to exactly one end, a small account file beside each read, and a page that shows it (2026-12-25 01:17; a Fable agent, fifty-five minutes; branch `lane-2.656` b05422115, NEW FILES ONLY: `tools/omr/staged/layers.py` (1,413 lines; CLI build | show | nothing | compare | truth | follow), `layers_page.py`, `tools/omr/tests/test_staged_layers.py` (14 tests from real rows) and its fixture, `out/print/layers-1225/layers.html` + five PNGs; STAGED; Probe CW's fresh reads of main for the four truth records, a plain re-adjudication for Novello; the manager checked the branch holds new files only and looked at the page's whole-picture and bar-by-bar views; every count is the lane's)
- CAUSE: we could only ever say what was lost because only losses left a row. EXPORT files a per-mark fate for noteheads and
  rests only, no saved read keeps it, and EXPORT makes decisions of its own that file nothing (a tied note's sign, a chord's
  value, a whole-bar rest); each lane wrote its own side dump, so no two tables counted the same thing. PROCESS LESSON: an
  account follows every mark to exactly ONE end and is checked against a total it did not compute.
- THE EVENTS, per stage: the boxes -- drawn; drawn by a second look; found from ink with no box; a second-look proposal not let
  in. GATHER -- a reading taken; a reader looked and could not say. ADJUDICATE -- settled; settled as "this box is not that
  mark"; narrowed; left open. EVALUATE -- supplied; changed; confirmed; settled a narrowing. INFER -- filled a gap; chose among
  candidates. EXPORT -- written plain; blue; in a red bar; hidden copy; second box or another mark's ink; given to a written
  note; used to read another; not written, bar red; NOT WRITTEN AND NOTHING SAYS SO; end not known (0 on all five reads).
- WHAT EACH STAGE DID (Breitkopf pp 1, 4 | full-size Litolff 7 pp | Novello pp 4, 5, 8): marks followed 9,768 | 20,118 | 3,700;
  boxes drawn 8,605 + 104 by a second look + 1,059 from ink | 18,389 + 202 + 1,527 | 3,200 + 78 + 422; second-look proposals not
  let in 2,153 | 3,247 | 1,110; GATHER readings 130,365 (could not say 12,769) | 298,324 (33,884) | 54,748 (5,607); ADJUDICATE
  settled / narrowed / open 26,696 / 52 / 9,603 | 66,975 / 381 / 22,384 | 9,846 / 126 / 4,135; EVALUATE supplied / changed /
  confirmed 4,356 / 639 / 46 | 8,727 / 1,574 / 68 | 1,370 / 204 / 16; INFER guesses 4 | 27 | 14.
- HOW THE MUSIC'S MARKS ENDED (6,785 | 12,415 | 2,273): written plain 1,532 | 4,201 | 463; blue 116 | 507 | 147; written in a
  red bar 270 | 270 | 183; given to a written note 1,380 | 1,190 | 281; a second box or another mark's ink 2,615 | 5,203 | 763;
  not written, bar red 111 | 144 | 181; NOT WRITTEN AND NOTHING SAYS SO 210 (3.1%) | 396 (3.2%) | 111 (4.9%).
- THE "NOTHING" ENDS BY KIND: Breitkopf 210 -- tie box 67, dot 38, rest 36 (32 clipped by the crop edge), curve 31, slur box
  12, sign 11, note 11, arpeggio line 3, articulation 1. Litolff 396 -- tie box 112, sign 82 (65 with no head to belong to),
  curve 64, dot 55, note 41 (23 with no reason on record), slur box 18, articulation 17 (16 refused as a ledger line), rest 4,
  ornament 2, tie 1. Novello 111 -- note 34 (30 refused as too narrow), dot 28, curve 17, rest 10, sign 8, tie box 8, slur box
  5, hairpin 1. (The manager's look at one Brahms bar: two of its "signs" are boxes on stem ink -- a "nothing" end is not
  always a printed mark; the count is of boxes, each still owed a word by rule 4.2.)
- WITH HIS TRUTH (first lost per stage; agrees with Probe CW, both reading CW's ledger -- a computation, not a check): Breitkopf
  boxes 19, GATHER 21, ADJUDICATE 66, EXPORT 16, hanging 64, cannot tell 22, right 3,887 of 4,095, ours extra 52; Litolff
  (carried truth) 33, 29, 226, EVALUATE 9, EXPORT 21, hanging 180, cannot tell 56, right 9,692 of 10,246, extra 82.
- RIGHT AT ONE LAYER, WRONG AT THE NEXT (notes only): `apply_printed_accidental` turned 197 wrong pitches right and 1 right
  wrong on Breitkopf, 280 and 7 on Litolff; `share_stem_value` made 6 right lengths wrong on Litolff and repaired none (carried
  truth -- for his tiles before anything is concluded); `infer:carry_clef_past_unread_mark` left 7 wrong, 1 right on Litolff;
  the file writes something other than the last decision on record for 47 right answers on Breitkopf, 51 right and 9 wrong on
  Litolff.
- SURPRISES [lane]: EVALUATE supplies every pitch (ADJUDICATE never decides one); about two thirds of detector tie boxes are
  refused as staff-line ink (757 of 1,165 | 1,622 of 2,218 | 213 of 256); EXPORT decides and leaves no row; three deciders are
  in no registry (`reconcile_group_owners`, `reconcile_dot_owners`, `reconcile_unjoined_dots`); no ink-only reader supplies a
  written NOTE today (every written note starts from a detector or second-look box; only the unboxed-rest reader writes from ink:
  1 | 14 | 3 rests); 158 notes and 47 rests in the Litolff files carry no box stamp -- all 158 in the Contrabass part, probably
  the shared Cello staff written twice, not proven.
- STORAGE, recommended and built: ONE small account file beside each read (one row per mark: box, readers, decisions in order,
  its one end; keyed by page, system, staff, cell and the mark's place -- two reads paired by place, never by box id);
  everything else derived on each call. Measured: 661 KB (Breitkopf), 1.47 MB (three Litolff reads), 231 KB (Novello) against
  today's 518 MB mini-record + 39 MB of side dumps for the one Brahms read; build 2.7-7.5 s; show under 1 s. `layers compare A
  B` = what moved at every layer between two reads. Would replace the mini-record / extra / signs / trace side dumps, the loss
  ledger's by-stage side, and lane-built tables.
- ROUND 2 WOULD WIRE (on Sean's word): register the modules; write the account at the end of every read; fates for every kind,
  not only heads and rests; a row for each of EXPORT's own decisions; the three reconcile deciders registered; the late ink
  readers filing their ink claims so the ink account is the finished read's (Probe CY's finding).
- TESTS [lane]: its 14 pass; `test_staged_check.py` fails on `staged.reach` naming the two new modules unregistered (round 2).
  Whole fast tier NOT run.
- NOT VERIFIED: every count; the Litolff truth is carried; "given to a written note" ends are derived, not filed by the
  exporter; 12 Breitkopf and 127 Litolff heads and rests are not written with no reason on record; the page was not tried on a
  phone.

## TWO LANES LANDED ON THE THIRD SHARED TEST RUN (2026-12-25 01:22; a fresh Sonnet conductor; main 2d3db041a; the manager verified on main: both lane heads are ancestors, both switches read ON for unset, "", 1, on and OFF for 0, off, false, no from a fresh python, `docindex --check` 0/0/0, `flow_map --check` current, and read the tier's own summary line)
- LANDED: 2.644 a dynamic's letters re-read from its own ink (`OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK`, merge 03807ff4a) and
  2.652 a flat stacked with another sign read from its own upright (`OMR_STACKED_FLAT_READ_FROM_ITS_OWN_UPRIGHT`, merge
  2462dc6d3); flip and notes 64c71d2e5. Authority: Sean 12-14 "Land anything that is finished and meets our general criteria";
  12-25 "Standing rule".
- THE ONE FAST TIER on the merged tree: 15375 passed, 15 skipped, 6 xfailed, 0 failed, 20 min 54 s. No lane dropped. It ran
  before two notes-only merges of main, covered by a 20-test document set [conductor].
- CHECKS [conductor]: `staged.check` TOTAL 261 (five stale "built OFF" comments for 2.644 reworded: 266 -> 261);
  `stale_default_text` open 0; reach 0 unregistered. Conflicts only in generated and table documents.
- WHAT MOVED: see "2.644 final" and "2.652 final" above. Twenty-four switches ON since the 20261223-night re-gather, none
  measured on a whole movement; the full re-gather waits for Sean's word (DECISIONS 2026-12-25).
- NOT VERIFIED: nothing was read on pages at the landing (by rule: a landing measures nothing new).

## Probe CX: the ledger-owner rule held since October changes nothing today -- a later ruling cut off the path it acts on (2026-12-25 01:27; Opus, read-only; Sean: "Let's try this one out and see what happens - I am not super hopeful so don't spend too much time on it. Probe it"; STAGED, INFER; `OMR_INFER_LEDGER_OWNER_HEADS=1` against unset on today's main, Brahms br014 and full-size Litolff f013, f0259, f078; the manager compared the four written files of the two arms -- identical -- and read the 2.154 comment in `inferences.py`; files `probe-CX/` in the manager's scratchpad)
- CAUSE: since 2.154 landed (Sean 2026-10-16: the bar "can confirm"), `collapse_narrowed_by_bar` throws away every length the
  bar picks in a bar of more than one event; the only pick that survives is the one-event guess (2.158). The held switch lets a
  ledger-owned head beyond the staff count in its bar -- so it can only matter in a bar holding ONE event whose head stands
  beyond the staff with its owner decided by its ledger lines. No such bar is on the truth pages. The hold was set 10-15, 2.154
  landed the next day: the switch has had nothing to act on for ten weeks. PROCESS LESSON: before re-testing a held switch,
  check whether a later ruling already closed the path it acts on -- the code and one dry-run count would have said "no reach"
  in ten minutes, without two page-read slots.
- COUNTS: 0 bars and 0 notes change on all four records; written file, verdicts, rows and mini-record byte-identical between
  the arms [probe]; the four written files identical [manager's cmp]. Judged totals identical. Dry reach [probe]: bars holding
  a narrowed length that the switch would pass -- Brahms 7 of 24, Litolff 9 of 42 -- every one then dropped by 2.154; one-event
  bars it passes: 0 of 8.
- OCTOBER'S TILES: tile 10 is full-size p2 bar 73 -- today both heads are decided quarters and the whole rest a whole rest,
  right by the carried truth without the switch. Tile 6 was pocket p5 = full-size p4, not among our pages.
- PROOF OF REACH: reads 0, changes 0 right, invents 0. NOT A LANE. The probe's suggestion: retire the switch as dead (put to
  Sean; it is his held switch). It would matter again only if 2.154 were loosened or the 2.597 two-length rules turned on.
- NOT VERIFIED: that 2.154 drops each passed bar is read from the code, not traced in a run; "beyond the staff" in the reach
  count is the probe's approximation; no page was looked at (nothing changed).

## Probe CY round 2: erased on a COMPLETE account, what is left is 0.4-1.7% of a page and mostly letters -- the method is at its limit; CLOSED as a lane, two narrow readers go to the ledger (2026-12-25 01:41; the same Opus agent, read-only, about forty minutes; STAGED; the manager looked at `r2/tiles.png` and `r2/dot_reads.png` and read `r2/dotrule.json`; every count is the probe's; files `probe-CY/r2/`)
- CAUSE: round 1's leftovers were noisy because `claim_readout ink` re-runs only GATHER's claims; with every written or filed
  mark erased too (29,490 boxes; word and dynamic boxes grown to their letters; staff lines by each staff's own measured
  geometry; a 2 px margin = 0.07 of a space, which only cleans edges) the leftovers are mostly WORD ink -- a word the text
  reader never boxed, or a written word's box that stops short of its letters. PROCESS LESSON: erasing more uncovers no new
  marks, it only removes the false ones; what is left of his marks is what round 1 found (staccato dots, short words), still
  lost for their own first causes (no dot box at the head; the text reader read nothing there).
- WHAT IS LEFT NOW: share of the page's ink -- Brahms 1.71 / 0.78%; Litolff 0.39-0.83%; Novello 0.71 / 0.68% (round 1: 8.1 /
  8.2%, 1.3-3.2%, 2.1 / 1.3%). Loose pieces a page: Brahms 36 / 24; Litolff 55, 15, 27, 44, 34, 31, 6; Novello 14 / 22 -- 308
  in all (round 1 about 726). The random twelve: 8 letters (title, plate number, the tail of a written word), 4 junk, NONE a
  lost mark of his (the manager's look agrees). All 51 loose pieces on Brahms p4 + Litolff p3 by the probe's look: 15 sit on 11
  marks of his we lose (8 staccatos, two Flute "a 2", one "piu"), 3 are the tail of a "cresc." we write, 25 title or footer, 8
  junk. Of the 92 never-boxed things, ink still standing: Brahms 17 of 39, Litolff 34 of 53.
- THE DOT RULE WITH ITS NEVERS (a solid round dot of this page's own staccato size, above or below a head on the same staff at
  the distance this page's DECIDED staccatos sit -- Brahms p4 0.74-1.8 spaces from 183 of them; never in or after a word's
  letters, never on a line, never just right of a head, never a sliver): reads 9 -- 7 lost staccatos (Brahms p4 5, Litolff p1
  1, p3 1) of 19 on the four pages where it can measure itself, changes 0 right, INVENTS 2 (a piece of a stem at a line on
  Brahms p1; a scrap of a notehead on Litolff p3: the never still missing is "never a piece cut from a head or stem we write").
  It reads nothing on pages with fewer than about nine decided staccatos (Litolff pp 2, 5, 7, 8; Novello). Two flat, dash-like
  Litolff dots are refused by roundness. (`dot_reads.png` shows 19 candidates from the pass before the sliver never; the
  figures here are `dotrule.json`'s.)
- WORDS: 83 leftover letter clusters given to the pipeline's own text readers on the PAGE crop: 4 of his lost words read right
  (all Litolff p1: two "cresc.", "Basso", "cresc"), 0 wrong, 1 read where his truth has none by the probe's window (Brahms p4
  "a 2" -- probably his Flute 75, not verified), 78 unread (26 title or plate-number ink the lexicon refuses; the rest tails of
  written words and line scraps). 28 of his lost words stay unread: 23 never boxed, 4 decided and not written (EXPORT), 1 read
  as a part name. About 14 s a cluster.
- A FINDING FOR "ALL INK CLAIMED": the plain readout already holds nearly all rest, dynamic and word ink; THE HOLE IS HEADS --
  boxes with half or more of their ink unclaimed: heads read by ink 255 of 7,568 (213 on a note of his we write right),
  written notes 169 of 5,638. (Round 1's suspicion about rests was wrong: 35 of 1,574 unboxed rests, 16 of 1,895 written.)
  This goes to 2.656 round 2 (late readers file their ink claims).
- VERDICT: erase-and-read is CLOSED as a lane on round 2 -- the round brought a clean account and no new reach. To the ledger
  by their own causes: (a) a staccato dot nobody boxed, read from the page's own staccatos -- about 7 of 19, invents 2 until
  the head-and-stem-scrap never is added; (b) a second pass of the text reader on letter clusters no word box holds -- about 4
  or 5 words. What is worth keeping is the PICTURE: "what is left on this page" as a view in the 2.656 account.
- NOT VERIFIED: the piece counts and the 92 are the probe's look; places matched with windows (the "a 2" shows they can miss);
  the Litolff truth is carried; staff lines erased as straight lines with measured wander.

## 2.654 round 1: the seven failing slow tests traced -- six were out-of-date tests and are repaired, one is a real fault in the capture grader; why nothing caught them, and what now does (2026-12-25 01:49; Opus, ninety minutes; Sean: "Send opus to trace and repair"; branch `lane-2.654` 9378db52a holding main with 2.644 and 2.652, NOT landed; tests and check tools only -- `health.py`, `brakes.py`, `capture.py`, 30 test files; the manager checked on a checkout of the branch: `staged.check` TOTAL 259 (main 261), health open 0, brakes open 14, and the new `test_staged_capture_registry.py` + `test_staged_health.py` + `test_brakes.py` 74 passed; the per-test traces are the lane's)
- CAUSE: each failure came from a later commit that changed a list the test had pinned by hand (a new reader of a boxed mark;
  the clef reader retired; the note's ink place added; new `data/` folders), and the tests sat in a file the tier split calls
  slow, so no landing ran them. PROCESS LESSON: `test_staged_capture.py` needs no library, weights, venv or pdf -- it was slow
  by ONE measurement (17.2 s in the 2026-09-22 `durations.json`, over the 5.61 s line) and had grown to 212 s because
  `capture.report()` re-read `gather.py` 132 times a call. NOW: `report()` caches what it reads (output byte-identical; 8 s
  cold); the registry questions moved to a new file with no durations entry, so it runs in the FAST tier (45 tests, about 25 s;
  883 files, none left the tier) -- the next lane that adds a reader or a capture entry sees it go red at its landing.
- THE SEVEN (test | broke at | verdict): a literal score is seen too | d93b371ec (2.107) | stale -- now pins all 12 boxed-mark
  sites with their readers. a scoreless quantity | bef49d18a (2.324) | stale. a position quantity the walker can see |
  bef49d18a | stale. the exemplar is found | e21a63121 (2.593 r10) | stale -- derived from the declared position facts. a
  position quantity's VALUE counts | bef49d18a | stale. data holds no store of measured geometry | 3fa5868a9 and three later |
  stale -- each `data/` folder named with what it holds. A FAMILY WITH ONLY PAGE AND CELL FRAMES DOES NOT COMPOSE | 0e9311136,
  f6a76623b, 0727516bb | A REAL FAULT IN THE GRADER, LEFT FAILING: it credits a family with frames from every row its decision
  reads, across every site, with no own-ink check; since f6a76623b the arc strip's width on the boxed-mark row makes every
  detector family look staff-relative. Each repaired test was shown able to fail again [lane].
- THE REST OF THE SLOW TIER (36 files): the 16 that need no library, weights, venv or pdf were run -- 585 tests, 580 passed.
  `test_staged_meaning`: one stale test repaired; TWO MORE REAL FAULTS in that check's own registry, left failing (frame names
  with no entry in `FRAME_EXTENT` since a38183604 of 2026-09-29; `cell_ink_pieces` not in `KNOWN_GAPS`); `staged.meaning` is
  in no shared check, so nothing ran it. `test_staged_weight_routing` passes once the weights link exists (the first pass's
  diagnosis was wrong). 19 files that need the library, saved records, pdfs or venvs were NOT run (listed in the lane's
  report). Suggestion: run the pure slow list once per shared landing (28.5 min at two workers).
- THE TWO OPEN FINDINGS FROM THE 2.638 LANDING: `staged.health` read only files named `test_staged_*.py` -- it now reads every
  test file that imports the staged path (2 -> 0; one true gap found and closed: no test asserted that `stroke_owner`
  DECIDES); `staged.brakes` now resolves a reason word declared as an imported module's constant (15 -> 14).
  `sign_by_its_ink.py` not touched.
- STALE WORDS: 24 test docstrings now say "built OFF, now default ON" (22 from 2.649's list, 2 from tonight's landings).
- THREE REAL FAULTS REMAIN, all in checking tools, none in what the pipeline writes: the capture grader's family frames; the
  two `staged.meaning` registry gaps. Round 2 (a fresh Opus agent) is sent to repair them.
- NOT VERIFIED: the per-test commits; the new file's cost at four workers; whole fast tier NOT run (the shared landing run).

## 2.655 round 1: the code read through for what is dead -- almost nothing is orphaned (about 430 lines); the weight is OLD ARMS kept behind 332 switches and experiments never closed; 236 lines removed with the written files unchanged (2026-12-25 02:03; Fable, about 100 minutes; Sean: "Can you send a fable agent out to read through the code and clean it up by getting rid of anything that is dead or unnecessary?"; branch `lane-2.655` 2b5bb55e5 holding main 602e57a35, NOT landed; the manager checked: the branch diff is 18 files, +2 -236; the MusicXML and LilyPond files of all five records (Novello, f078, f013, f0259, br014) are byte-identical between the main arm and the lane arm in `l2655/proof/`; `staged.check` TOTAL 257 on the branch (main 261); the inventory and every size are the lane's)
- CAUSE: the 10-07 audit and the derived checks already catch code nobody calls. The weight sits where a decision was never
  closed: every lane lands its rule behind a switch and KEEPS THE OLD ARM (332 ON switches, 664 places that ask one); a lost
  experiment keeps its code "built OFF"; an unwired rule keeps its tests and the tests then count as its users; a new page
  reader lands beside the old one. Nothing in a landing says when the old arm goes. PROCESS LESSON: a name scan is a list of
  suspects -- two of the lane's own removals were wrong (a function called by name through a visitor; a report that is the
  only reader of eight filed keys), both caught by `staged.check` before the proof and put back. The proof of deadness is the
  derived checks plus the byte-identical replay after every batch.
- REMOVED (236 lines): 12 functions or methods, one pattern constant, two never-filed quantity names with their registry
  rows, one unused import (96 lines in 14 files); the head-fill experiment `OMR_HEAD_FILL_OWN_INK` with its test file and
  flags rows (132 lines; 2.351, Sean 2026-11-26 "That sounds like the wrong approach"). Proof: five records re-adjudicated and
  exported from their saved gathers, every switch unset -- written file, PDF source, verdicts, rows and reports identical
  [lane]; the two written files of each identical [manager]. GATHER does not run in a replay: the removals in `stroke_map`,
  `dyad_head_rescue`, `ink_owner`, `page_arc_bind` and the tool modules rest on reference and the checks. Tests: 4,329 passed
  on 255 chosen files [lane]; whole fast tier NOT run. `staged.check` 261 -> 257 (reach 27 -> 25, gather coverage 15 -> 13).
- LISTED, NOT REMOVED (inventory `l2655/inventory.md`, 582 lines, in the manager's scratchpad), biggest first:
  (1) THE OLD TIE-AND-SLUR PATH beside the page pass, about 2,500 lines -- it still writes arcs where a record has no page-arc
  verdict; count those arcs on both plates before touching it. (2) Five experiments closed in the documents whose code and
  tests stay, about 1,380 lines (`OMR_FAMILY_POSITIONS` with `positions.py` about 900; `OMR_VERTICAL_RUNS` about 350;
  `OMR_ARC_END_WHERE_ITS_INK_ENDS`; `OMR_DIRECTION_TEXT_SCAN_GATE`; `OMR_WHOLE_REST_STEM_RULE`) -- blocked this round by the
  test fence. (3) Two with no closing line, about 1,300 (`page_beams.py`, `page_claim_names.py`). (4) About 390 switch
  predicates that are the same two lines, about 800. (5) Seven facts filed and read by no stage, about 400. (6) Two old
  gatherers beside the page readers, about 300 (needs pages). (7) The same-side-second refusal, 248 lines, "retained,
  unwired": wire it or delete it. (8) 18 functions with identical bodies in two files, 191. (9) 62 things alive only through
  their own tests, 814. (10) THE OLD ARMS: 308 switches landed ON before the 20261223-night re-gather, 24 since; the old-arm
  line count is NOT measured. An upper bound from three replays: 188 functions (3,796 of 57,816 function lines in the
  ADJUDICATE-to-EXPORT files) were never called.
- A DISAGREEMENT FOUND: the flags row for `OMR_BAR_AGAINST_NEEDS_MAJORITY` says "default ON since 2026-12-06"; the code is OFF.
- THE LANE'S SUGGESTION FOR A RULE: each landing names when its old arm goes. (Sean 2026-11-10 "retire as you land" and
  2026-11-13 "no old reader beside the new one" already say this for page readers.)
- ROUND 2 (after 2.653 round 2 and 2.654 land and the test fence lifts): the five closed experiments with their tests; the 18
  identical bodies; then old arms oldest first, a few per commit with a replay each. The old tie-and-slur path, the
  same-side-second refusal, the two unclosed experiments and the removal of old arms are put to Sean before any is touched.
- NOT VERIFIED: the helper's verdicts on 44 of the 49 OFF switches and its landing dates; sizes marked "about"; the
  never-called figure (function level, three pages, an earlier main); hand-written documents that still name removed things
  (`docs/symbol-dossiers/clefs.md:157`, `structure.md`, one `durations.json` entry).

## 2.654 round 2: the three real faults in the checking tools are repaired -- and the repaired grader shows TEN kinds of mark with no staff-relative place of their own (2026-12-25 02:28; a fresh Opus agent, 35 minutes; branch `lane-2.654-r2` 6bcb1846c on top of round 1, NOT landed; round 2 touches `capture.py`, `meaning.py`, three test files and `durations.json`; the manager ran on the branch: `test_staged_meaning` + the two capture files + `test_tiers` 101 passed, `staged.check` TOTAL 259, and no stage file imports `capture` or `meaning` (only `check.py`); the rest is the lane's)
- CAUSE: two checking tools kept hand-written tables of what the pipeline files (the capture grader's family frames;
  `staged.meaning`'s frame and known-gap tables); lanes added readers and nobody updated the tables; neither tool ran at any
  landing. PROCESS LESSON: a check no landing runs is not a check -- all three tests are now in the fast tier
  (`test_staged_meaning` 36 tests, 24 s at two workers). Round 1 had seen two of `staged.meaning`'s faults; the check really
  failed on 67 unentered findings and 5 stale entries.
- FAULT 1, THE GRADER: it credited a family with the frames of every row its decision reads, wherever filed. Four borrowed
  rows made families look staff-relative (the arc strip's width on the boxed-mark row, reaching every detector family; a
  hairpin's row for slur and tie; a contested rest's owner candidates for time; the dynamic letters for direction). Now a
  family is credited only from its own mark. Seven changes to the code each turn a test red again [lane].
- WHAT IT WAS HIDING: ten families no longer compose -- for their own ink they have a page or cell place and NO
  staff-relative one: articulation, fermata, ornament, tuplet, rest, slur, tie (cell and page); clef, direction, time (page
  only). Dot and key still compose by their own position facts; accidental, dynamic, note, wedge unchanged. Against the
  ink-or-box tool (2.650): they agree on rest, clef and meter; they differ on dot and accidental, which "compose" here while
  their height is still a box centre there -- a family that composes can still be read from its box (CLAUDE.md 4.9). STILL
  BORROWED, for the ledger: the band columns (slur and tie take the hairpin's band; time the rest candidates'; direction the
  dynamic letters'; slur, tie and wedge the direction words' coarse band).
- FAULT 2, FRAMES WITH NO EXTENT: four crop frames given their extent from the code that cuts them (bar-number crop, volta
  band and volta numeral crop: one per system; repeat-dot window: one staff). Four unresolved expressions now followed to the
  code that builds them; a frame copied from another row is listed as copied (five sites). One site has no caller anywhere
  (`half_note_heads_along_stem.file_rows`) -- dead code for 2.655.
- FAULT 3, `cell_ink_pieces`: a real gap, entered with its reason -- the pieces are in page pixels but filed under a cell
  frame; its one reader compares page pixels with page pixels and is right.
- ALSO: 5 stale clef entries removed; 67 findings entered each with a reason (shared causes share one reason). ONE OPEN AND
  REAL, for the ledger: `movement_spans` compares each system's indent with a median pooled over every page of the document
  -- a page-pixel distance pooled across pages; how often it goes wrong is not measured.
- `staged.meaning` IN THE SHARED CHECK: not added. It would cost 8.5 s and add 87 accounted-for findings to the TOTAL (259 ->
  346) because the shared check counts explained findings as open; the fast-tier move already closes the hole. Manager: left
  out; the number that must go down stays comparable.
- NOT VERIFIED: the reasons on the 67 entries, one by one; the cost at four workers; whole fast tier NOT run (shared landing).

## TWO LANES LANDED ON THE FOURTH SHARED TEST RUN (2026-12-25 03:12; a fresh Sonnet conductor; main d55bcd341; the manager verified on main: both lane heads are ancestors, the tier's own summary line, `staged.check` TOTAL 255, `docindex --check` 0/0/0, and the Brahms written file from the merged tree identical to main's before the merge)
- LANDED: 2.654 (slow tests traced and repaired; three faults in the checking tools repaired; rounds 1 and 2, branch head
  6bcb1846c) and 2.655 round 1 (236 dead lines removed, branch head 2b5bb55e5). No switch in either. Authority: Sean
  2026-12-14 "Land anything that is finished and meets our general criteria"; 2026-12-25 "Standing rule".
- THE ONE FAST TIER on the merged tree: 15457 passed, 15 skipped, 6 xfailed, 0 failed, 18 min 57 s (82 more tests than run 3:
  the capture-registry and meaning tests joined the tier, one experiment's test file left). No lane dropped; no conflicts.
- THE WRITTEN FILE: br014 re-adjudicated and exported on the merged tree, every switch unset -- MusicXML (823,390 bytes), PDF
  source and the verdict, row and report hashes identical to main's [conductor; MusicXML by the manager's cmp].
- `staged.check` TOTAL 261 -> 255. Twenty-four switches ON since the 20261223-night re-gather, unchanged by this landing.
- NOT VERIFIED: the proof was re-run on one record at the landing (five on the lane's own branch); the 19 slow test files that
  need the library or saved records were not run.

## 2.653 round 2: the sign before a note is read from its own ink and written -- 17 wrong pitches right on his bars, none right made wrong (2026-12-25 05:13; a Fable agent, about five hours; branch `lane-2.653-r2` cfcf14697, built OFF behind `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, NOT landed at this entry; STAGED, all five stages; the manager scored the saved files of the final arms himself with main's scorer (`/private/tmp/claude-501/s/939606582134/scratchpad/l2653r2/mgr/`), compared the unset arm with main's file, ran `staged.check` and the lane's tests on the branch, and looked at the Novello and Litolff pp 1,3 crops; the rest is the lane's)
- CAUSE: the signs this recovers were lost before any reader -- no box drawn, or the staff-line eraser cut a sign lying on a
  line into pieces. The new GATHER reader reads the raw page with the staff lines left in, fits the page's own sign shapes,
  and ties a sign to the head whose fitted ink it stands before. PROCESS LESSONS [lane]: (1) running round 1's table through
  the real functions found what the pure module could not -- one head boxed twice gets its sign row under only one box
  (Litolff p8 Bassoon 263); (2) a plain read cannot be written at EXPORT alone, because a note's alter comes only from
  `Q.ACCIDENTAL`, so one EVALUATE consequence was added (`apply_sign_read_before_its_note`; the answer follows from a sign
  read plain before its note); (3) reading the final arms twice caught a wall-clock field that made the ON record differ run
  to run -- removed, with a real-pixel control that fails with it put back.
- WHAT CHANGED IN THE WRITTEN FILE, unset -> ON (saved gathers re-read with the GATHER step replayed; no gather run):

  | record | notes changed | right by truth | blue only, pitch not moved | red bars / not written | blue marks |
  |---|---|---|---|---|---|
  | Litolff full size pp 7,8 | 14 | 8 plain (were wrong) | 6 | 12 -> 12 / 399 -> 399 | 247 -> 247 |
  | Litolff full size pp 2,5,9 | 8 | 6 (4 plain, 2 on notes blue for another cause) | 2 | 20 -> 20 / 634 -> 634 | 428 -> 429 |
  | Litolff full size pp 1,3 | 5 | 0 | 5 | 21 -> 21 / 542 -> 542 | 344 -> 348 |
  | Brahms pp 0,1,4 | 6 | 3 (2 plain, 1 on a blue note) | 3 | 14 -> 14 / 1001 -> 1001 | 233 -> 234 |
  | Novello pp 4,5,8 | 5 | no truth (4 printed flats by the manager's look) | 1 | 39 -> 39 / 385 -> 385 | 228 -> 228 |

- HIS BARS, the manager's scoring: pitch wrong -> right 14 on Litolff full size (p5 2, p7 4, p8 4, p9 4) and one tie on p9
  unwritten -> right; Brahms p4 wrong -> right 3; pp 1, 2, 3 and Brahms p1 did not move. right -> wrong 0 and unwritten ->
  wrong 0 on every truth page. The Litolff full-size truth is CARRIED, not approved by Sean. JUDGED TILES: Brahms 77 right
  and 9 wrong in both arms; the full-size records hold one to three of his tiles each, none moved -- right -> wrong 0.
- THE TWO FLATS OF PROBE CV: Litolff p7 Viola 212 G-flat is written plain and right. Litolff p2 Viola 54 is read as a flat,
  but page 2 learned no sharp shape, so it is BLUE with flat and sharp as candidates; the pitch stays G and the hidden
  error is now marked.
- THREE NOTES WENT FROM BLUE TO PLAIN (Litolff p8 Bassoon 263, p9 Viola 298, Brahms p4 Bassoon 64): the 2.638 reader held
  each as a guess, this reader decides the same kind on its own read; all three right by his truth.
- A CHOICE OF OURS, not Sean's: on a page that has not learned one of the three sign shapes the reader names what the ink
  fits as a BLUE guess with the missing kind among the candidates, never plain. Litolff 5 named (4 right by his truth, 1 by
  the lane's crop, 0 wrong); Novello 1; Brahms none. No pitch moves.
- INK OR BOX (CLAUDE.md 4.9) [lane]: kind, the sign's place and extent, and which note -- INK. The BAR a sign holds for --
  BOX: the note's own cell, and the carry orders later notes by box x. Not finished under 4.9; a barline through a sign is
  caught only as ink an earlier reader claimed (Oboe 283).
- FRONT END beside round 1 (truth hosts: Litolff full size seven pages, Brahms pp 1 and 4): lost signs read right and plain
  17 -> 19 at GATHER, 16 written right; read wrong and plain 0 -> 0; right notes changed 0 of 763; no-sign notes of 4,394:
  the same one unison, one false blue (Litolff p1 Viola 44, a right note), one right by a tie.
- CHECKS, the manager's: unset arm byte-identical to main's file on br014 and f078; ON differs from unset on all five
  records; lane tests 105 passed unset and 105 ON; `staged.check` TOTAL 256 on the branch against 255 on main -- the one
  extra row is `sign_before_note_ink (ONLY-BEHIND-AN-OFF-FLAG)`, the check saying the lane is built OFF; expected to go at the
  landing flip, not yet run. The lane's: symbol set 662 passed both ways, registry tests 119 both ways, 31 guards each fail
  a test (one cannot bite, said in a test), `reach` 0 unregistered, flow map and rule page current. WHOLE FAST TIER NOT RUN.
- LEFTOVERS FOR THE LEDGER, by cause: one head boxed twice and written as two notes (Litolff p7 Violin 218); the layer
  cannot tell natural from sharp or flat (5 on Litolff pp 7,8, 4 on Brahms -- blue only); pages that learn too few shapes
  (Litolff pp 1, 2, 3 no sharp; Novello p5 no natural; Novello p8 only a sharp); the owner reader ties the sign to another
  note where this layer is right (Litolff p5 Clarinet 155 B4; one on Novello p4); add-only keeps a wrong sign another reader
  wrote (12 notes); a rival shape fitted on a neighbour's head (the false blue, Viola 44); heads not found by their ink (312
  truth hosts not asked); six lost Litolff signs where the layer reads nothing.
- NOT VERIFIED: no gather was run (the saved records pre-date 2.644, so its rows are in no arm); Novello and the off-truth
  Brahms p0 and Litolff notes rest on crop looks only; the mutation harness ran before the last two merges and the clock fix.

## THE SIGN READER LANDED ON THE FIFTH SHARED TEST RUN (2026-12-25 06:37; a fresh Sonnet conductor; main 86e26481d; the manager verified on main: the lane head cfcf14697 and the merge 94c66a37c are ancestors, the switch reads ON for unset, "", 1, on and OFF for 0, off, false, no from a fresh python, both proof files compared, the tier's own summary line read, `staged.check` TOTAL 255 with `stale_default_text` 0, `docindex --check` 0/0/0, `flow_map --check` current)
- LANDED ON: 2.653 round 2, a sign before a note read from its own ink (`OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, STAGED; merge
  94c66a37c, flip c939e6fb9). Authority: Sean 12-24 "Yes build it"; 12-14 "Land anything that is finished and meets our
  general criteria"; 12-25 "Standing rule".
- THE FAST TIER on the merged tree: first run 2 failed, 15,548 passed; both failures were tests that pin the LIST of
  registered rules, not a written result (`test_sounding_pitch` -- the writers of a note's accidental are now three, the new
  EVALUATE consequence added to the expected list; `test_ink_rules_page` -- the new rule was missing from the rule page's
  table, added in `rule_kinds.py`). Second run: 15,550 passed, 16 skipped, 6 xfailed, 0 failed, 19 min 18 s. The manager
  read the one test diff: an added name, no assertion weakened. PROCESS LESSON: a lane that registers a new rule runs the
  tests that pin the rule lists (`test_sounding_pitch`, `test_ink_rules_page`) in its own set -- they fail with the switch
  off as well, so the lane's small sets could have caught them.
- PROOF READ on the merged, flipped tree (Brahms br014, saved gather re-read through all five stages): switch unset 877,065
  bytes, identical to the lane's ON file; switch 0 876,005 bytes, identical to the lane's unset file (the manager's `cmp`).
- CHECKS: `staged.check` TOTAL 255 (the built-OFF row went at the flip, as expected); eleven "built OFF" comments reworded;
  reach 0 unregistered; rule page fresh [conductor]. Three tests that meant "unset is off" now set the switch to 0.
- WHAT MOVED: see "2.653 round 2" above (his bars: 14 wrong pitches right on full-size Litolff, carried truth, and 3 on
  Brahms p4; right -> wrong 0). Twenty-five switches ON since the 20261223-night re-gather, none measured on a whole movement.
- NOT VERIFIED: the tier was not re-run after the last merge of main (documents and the question register only); no gather
  was run -- the reader's GATHER step has only ever been replayed on saved gathers.

## 2.655 round 2: the clean-up removed two switches Sean closed and four copied helpers (237 lines); three "closed" experiments were never closed by him and stay; the old tie-and-slur path still writes 39 right arcs on his bars (2026-12-25 07:50; Fable lane, branch `lane-2.655-r2` 6353dee0d on base b574041fc; NOT landed -- waits for the next shared landing run)
- CAUSE: only two of the five experiments round 1 called closed were closed by Sean. Three were closed by our own lines (a
  flags-page verdict "candidate for delete", a ROADMAP "stays OFF, no further round") or never closed. PROCESS LESSON: "closed
  in the documents" is checked like "dead by name" -- find the closing line and ask WHO said it; `docindex dead` and DECISIONS
  return nothing for three of the five.
- REMOVED, each on Sean's quoted line (STAGED): `OMR_DIRECTION_TEXT_SCAN_GATE` (DECISIONS 2026-10-08 "yes to both - land it and
  do another round": the direction-word reader ON for scans) with `gather._scan_gate_enabled`, its branch, one `KNOWN_GAPS`
  entry and five tests; `OMR_WHOLE_REST_STEM_RULE` (DECISIONS 2026-11-05 landing 2.270, he chose "1" -- "Land it on, with the
  F-clef note as a known item for the clef work"; the stem test is part of the ink read that is ON) with its predicate, its
  operand in `adjudicate_notehead_is_a_whole_rest`, one raw env read in STAGED `export._place_notes`, and `TestStemRuleAlone`.
- KEPT ONCE (bodies AST-identical at the base [lane]): `_rest_box_iou` -> `geometry.box_iou`; `_rest_duplicate_priority` ->
  `notehead_precision._notehead_duplicate_priority`; `barline_ink._longest_run` -> `clef_pagewide._longest_run`;
  `stem_end_heads._iou` -> `detector_views._iou`. SMALL DEAD THINGS: `half_note_heads_along_stem.file_rows` and `UNIT_GAP_SP`
  (one scratch script, `l2614r7/replay.py`, calls it and will now fail), `family_precision._env_on`; `test_staged_meaning`
  now pins that no write lacks a caller-supplied frame; two symbol dossiers no longer describe quantities round 1 removed.
- NOT REMOVED, with why: `OMR_FAMILY_POSITIONS` / `positions.py` (Sean 2026-09-17 asked for it: "send an agent out to give the
  families real position information"; never closed; `text.adjudicate_dynamic` reads its band position). `OMR_VERTICAL_RUNS`
  (the "candidate for delete" verdict is OURS; `hand_truth/score.py --stem-runs` reads its rows). `OMR_ARC_END_WHERE_ITS_INK_ENDS`
  (closed only by our ROADMAP 2.595 lines; it rests on Sean's page fact of 2026-11-15) -- the lane's dry run ON vs main today
  [lane, not re-scored by the manager]: Brahms p1 (his bars) 4 slurs and 1 tie newly right, one wrong extra slur gone,
  right -> wrong 0, one tie from a blue seen arc to "not tied" in a marked bar; Brahms p4 and full-size p1 no change; full-size
  p3 (CARRIED truth) 2 slurs right, 3 written wrong and plain, one of them Cello 88-89 bound to the first note of 89 where
  Sean said 2026-12-19 "The slur is meant to reach the second quarter". So its closing reason holds on Litolff and not on
  Brahms: a decision and a possible round by cause, not dead code. Pocket Litolff pp 2-3 not re-run.
- THE MANAGER CHECKED on the branch: main b574041fc is an ancestor; 18 files, +59 -296; the two closing lines read in
  DECISIONS; no caller of either removed predicate remains in `tools/` or `backend/` (mentions left only in two old benchmark
  scripts and comments); `_whole_rest_ink_read` has ONE caller, already behind `whole_rest_from_ink_enabled()`, so dropping the
  inner tests of that switch changes neither arm; `cmp` of the lane's saved main and final files, all five reads, `.musicxml`
  and `.ly` IDENTICAL (br014 823,390 / 58,291; nov 346,776 / 58,863; f078 559,028 / 65,877; f013 698,927 / 68,213; f0259
  866,633 / 89,267 bytes); `staged.check` TOTAL 254 (main 255; the removed `KNOWN_GAPS` entry); `flow_map --check` current;
  `docindex --check` 0/0/0; the three touched test files plus `test_ink_rules_page` 61 passed. The lane's own sets: 960 and
  470 passed [lane]. WHOLE FAST TIER NOT RUN (it runs at the shared landing).
- PART D, READ ONLY -- what the old tie-and-slur path still writes (the lane's count from its own scratch export with the old
  arcs taken out at the one export reader; the manager read the five summary files and the per-read counts agree; the
  right/wrong split is the lane's): over the five saved reads 34 ties and 38 slurs come ONLY from the old path. On the pages
  his bars cover: 26 ties and 31 slurs, of which 23 ties and 16 slurs RIGHT, 2 ties and 11 slurs wrong, 1 tie and 4 slurs not
  moved (the 4 join the same two notes as a page-pass slur). By plate: Brahms pp 1,4 (his truth) ties 5 right / 1 wrong
  (blue), slurs 10 right / 4 wrong (all plain) / 3 same; full size pp 1,2,3,5,7,8,9 (CARRIED) ties 18 right / 1 wrong (plain) /
  1 not moved, slurs 6 right / 7 wrong (5 plain) / 1 same. Every old tie is a `paired_by_page_binding` pair; every old slur a
  detector curve bound at both ends; the detector-box tail of `_place_arcs` writes 0 arcs. With the old path out the dashed
  seen-not-joined curves rise by 12 / 4 / 10 / 2 / 3 per read. NOT MEASURED: the page pass itself reads `Q.ARC_BOX` and
  `Q.ARC_OWNER`, so what it would write without the old adjudicators is unknown.
- OURS: the old tie-and-slur path STAYS. Removing it changes the written file and loses 39 right arcs on his bars for 13
  wrong ones; that is a lane on the page pass (why it misses the 23 ties the page binding pairs and the 16 slurs the detector
  curve binds), not a clean-up. Counted on the loss ledger by that cause.
- WHAT REMAINS, none of it clean-up without a ruling or a lane (largest first, the lane's sizes): the old tie-and-slur path
  (~2,500 lines); `positions.py` (834 + 729 of tests); `page_claim_names.py` (755) and `page_beams.py` (418); ~390 two-line
  switch predicates; 62 things alive only through their tests (+ `direction_text.page_is_scanned`); the old arms behind
  switches that landed ON; `OMR_VERTICAL_RUNS`; the two old gatherers beside the page readers; the same-side-second refusal
  (248); seven filed-but-unread facts; `OMR_ARC_END_WHERE_ITS_INK_ENDS`; six record-reading helper pairs (mergeable only if the
  inventory check learns to follow a name import -- the reason was read on one of the six, assumed on five); four unwired
  rules; the budget's scan-gate price option in `budget.py`, the backend and the overnight script (left, web app not run).
- NOT VERIFIED: no gather run -- the scan-gate branch and the two GATHER-side helper merges (`barline_ink`, `stem_end_heads`)
  have reference, checks and tests but no page proof; Brahms p0, the Litolff title page and the pocket plate not scored in
  Part D; round 1's note about a `durations.json` entry was wrong (there never was one).

## 2.656 round 2: the every-layer account is written by every read -- each mark's end is filed by the layer that knew it; "nothing says so" 811 -> 0; 760 marks have a reason on record and a silent file; 405 dynamic letters have no reason (2026-12-25 08:44; Fable lane, branch `lane-2.656-r2` 7ae7f38e6 with main 1e773e91a merged in; STAGED; no switch, no default changed; NOT landed -- goes to the shared landing run with 2.655 round 2)
- AUTHORITY: Sean 2026-12-25 "Yes wire the account into every read".
- CAUSE: the exporter decided what became of every mark while it wrote and kept only counts by reason, so round 1 had to work
  each end out afterwards from side dumps -- that is where "not written and nothing says so" came from. Now the exporter files
  a row per mark, per note, per bar and per decision of its own as it writes (`mark_ends.Filing`, filled at every placer of
  `export.py`, handed over by `export.filing_of(report)`), and the read writes the account from those rows
  (`layers.write_at_end_of_read`, called in `__main__.py`, `movements.py`, `lane_report.py`, `backend/modules/staged_omr.py`).
  The three reconcile deciders are registered through one table (`adjudicate.RECONCILE_AFTER`). The sign reader is covered at
  GATHER, ADJUDICATE, EVALUATE and EXPORT.
- PROCESS LESSONS [lane]: (1) filing runs INLINE in the exporter, so a filing expression that raises stops the read -- the
  first lane read of `f0259` died on a curve whose key is not a row number; fixed and tested for every key shape, but the other
  filing lines are not proven unable to raise on an unseen page. (2) Following a dynamic's letters to the word the FILE holds
  found a real defect (below). (3) A scratch file named `numbers.py` shadowed Python's own module and killed four reads.
- PER RECORD [lane; the manager re-ran `layers left` on Novello and read the same 318 / 192 / 98 / 28 / 0]: marks followed
  br014 11,708, f013 7,646, f0259 9,332, f078 5,837, nov 3,700. "Nothing says so" round 1 -> now: 236, 157, 185, 122, 111 -> 0
  on all five. End not known: 0 on all five. NO REASON ON RECORD: 150, 57, 41, 129, 28 = 405, ALL dynamics. Reason filed and
  the written file silent at its bar: 244, 146, 159, 113, 98 = 760.
- LEFTOVERS BY CAUSE (for the loss ledger):
  1. `adjudicate_dynamic` counts the letters it drops (duplicate, moved out, inside a read word) without naming them: 405
     letters whose end no layer states. Beside them a smaller group where the letters' word is not the word the file holds in
     that bar: `fp` read, `f` written (br014 3, f013 2); `p` read, `pp` written (f0259 4); Novello 10. Not investigated.
  2. A DEFECT IN THE WRITTEN FILE, main today: a bar with no notes goes through `_empty_measure_xml` to LEGACY
     `_mxl_empty_measure`, which does not know the STAGED direction kinds `marking`, `dynamics_guess`, `words_guess`, and
     writes a raw internal payload as the text of a dynamic. 4 on Novello, 0 on the other four. Not fixed (this lane files only).
  3. 760 marks whose reason is on record and whose bar in the file says nothing: chiefly tie boxes on the retired box path,
     ambiguous dots, rests clipped by the crop, signs with no owner, curves not joined. Under Sean's 12-24 words ("We can write
     it in red or blue, or even just have a note in that spot") these are what 2.640's red word does not yet reach.
  4. PART 7 (late readers claim their ink) LEFT OUT, no switch built; dry run on nov, f013, br014: 228 written notes and rests
     hold no ink stroke of their own (55 of 790, 98 of 1,812, 75 of 2,346). Most are a STROKE-MAP cause -- 133 first-look boxes
     (108 rests, 25 notes) have a stroke row naming no stroke. The late stem-end heads mostly sit on ink another head already
     holds, so a late claim would contest ink: it needs a rule for two heads on one ink piece, pixels, and a probe.
  5. Still ended only by the record's evidence lists: words and markings, clefs, keys, meters, beams, stems, flags, bar
     numbering and endings; doubled-staff notes carry no mark key.
- INK OR BOX for what the account records [lane]: end / reason / who filed -- the record; "a written note stands on the same
  place" -- a BOX test and the row says so (1,107 marks); ink stroke count -- ink (ADJUDICATE's stroke-owner rows); a dynamic
  letter's end -- the text of the file's own bar; place -- the mark's key, a box address.
- THE MANAGER CHECKED on the branch: main 1e773e91a is an ancestor; 25 files, +3,916 -37 (three new modules `mark_ends.py`,
  `layers.py`, `layers_page.py`; `export.py` +364); `cmp` of the lane's main-arm and lane files, `.musicxml` and `.ly`, all
  five reads IDENTICAL on the full reads (nov 347,270; f013 701,411; br014 822,628; f078 561,998; f0259 867,716 bytes) and on
  the re-exports on the last code; `staged.check` TOTAL 254 (main 255: the trace's EXPORT-BY-REASON gap closed); `flow_map
  --check` current; `docindex --check` 0/0/0; `reach --check` 0 unaccounted, 0 unregistered; the two account test files with
  `test_sounding_pitch`, `test_ink_rules_page` and the sign reader's tests 104 passed. READ BY THE MANAGER: while a bar is
  being written each `<note>` line carries a temporary key (` rf="..."`) that is taken off when the bar closes, with a last
  guard before the file leaves; the one literal `<note>` test in STAGED export (`mark_guessed_note_xml`, which makes a guess
  blue) is called only inside the note renderers, BEFORE the key is put on, and every later pass matches `<note[ >]`. So a
  guess cannot lose its blue to the key on the paths read; the proof is the five identical files and the fast tier's export
  tests at landing. The lane's own set: 165 test files + 3 backend, 3,236 passed [lane]. WHOLE FAST TIER NOT RUN.
- CAVEAT ON "FINAL CODE" [lane]: four reads ran in full on a8ed1bb3e; after `f0259` stopped, one filing function changed
  (`_arc_filing_key`, bdb134468) and `f0259` was re-read in full; the other four were re-exported from their own saved
  after-INFER records on bdb134468 -- files identical, accounts equal. No stage code differs between the two commits.
- NOT VERIFIED: no fresh gather ran; the four real call sites were exercised through tests and the lane's read script only;
  the review viewer is not wired; truth columns are off the page (the marked-up-bar ledgers belong to older reads); a dynamic
  word is matched to its bar by the word's text; Part 7 not dry-run on f0259 or f078. RISK NAMED: a filing line that raises
  on an unseen page stops that read's export loudly; the gathered record is already saved by then, so the cost is a
  re-export after a fix, not a lost gather.
- THE PAGE: `out/print/layers-1225/layers.html` with seven views (on the branch); the manager looked at views 1 and 5.

## THE EVERY-LAYER ACCOUNT AND CLEAN-UP ROUND 2 LANDED ON THE SIXTH SHARED TEST RUN (2026-12-25 09:27; a fresh Sonnet conductor; main ebc9ad7b2; the manager verified on main: both lane heads 6353dee0d and 7ae7f38e6 and both merges 90dbf50cb and 1ce6f8615 are ancestors, the tier's own summary line read, the one test repair read, `staged.check` TOTAL 253 with `stale_default_text` 0, `flow_map --check` current, `docindex --check` 0/0/0, the two removed predicates gone and the account's hooks present from a fresh python)
- LANDED, no switch and no default changed (STAGED): 2.655 round 2 (merge 90dbf50cb: `OMR_DIRECTION_TEXT_SCAN_GATE` and
  `OMR_WHOLE_REST_STEM_RULE` removed, four copied helpers kept once, small dead things); 2.656 round 2 (merge 1ce6f8615: every
  read writes the every-layer account beside its file). Authority: Sean 12-25 "Yes wire the account into every read", his
  clean-up request, 12-14 "Land anything that is finished and meets our general criteria", 12-25 "Standing rule". No merge
  conflict in either [conductor].
- THE FAST TIER on the merged tree, ONE run: 6 failed, 15,578 passed, 15 skipped, 6 xfailed, 17 min 9 s. All six in two
  files (`test_dropped_head_marks_2_333.py` x5, `test_lilypond_unread_note_marks_2_345.py` x1), one cause, lane 2.656: its new
  filing line in `export._file_dropped_heads` reads the staff run's page, system and staff, and the test's stand-in `_Run`
  carried only `cells` (the real `StaffRun` carries all three). Repair: the stand-in takes and stores its place; no assertion
  changed (the manager read the diff). The two files then pass; THE WHOLE TIER WAS NOT RE-RUN after the repair (a test file
  only). The manager re-ran those two files with three of the lanes' own on main: 71 passed.
  PROCESS LESSON: the lane's own set (165 files) missed the two files that call the function it changed through a stand-in --
  a lane that adds a line reading a new attribute of an object runs every test that builds a stand-in of that object
  (`git grep "class _Run\|_file_dropped_heads" tools/omr/tests`). The failure is also one live case of the lane's own
  warning: a filing line that raises stops the export.
- PROOF READ on the merged tree (Brahms br014, saved gather, all five stages, every switch unset): `.musicxml` 822,628 bytes
  and `.ly` 58,186 bytes, both IDENTICAL to main's before the landing; the account was written beside the file (727,210
  bytes): 512 marks not in the written file -- 118 in a bar marked red, 244 reason filed and the file silent, 150 no reason
  on record, 0 end not known [conductor's `cmp` and `layers left`; the manager read the status file].
- CHECKS: `staged.check` 255 -> 253 (wiring 88 -> 87 from the removed `KNOWN_GAPS` entry; `staged.trace` 3 -> 2, the
  EXPORT-BY-REASON gap closed); reach 0 unaccounted, 0 unregistered; no flags-page row left for the two removed switches.
  Two comments in `tools/omr/staged/budget.py` still name the removed scan-gate switch (left).
- WHAT MOVED IN THE WRITTEN FILES: nothing, by design -- both lanes are byte-identical on all five saved reads. Twenty-five
  switches ON since the 20261223-night re-gather, none measured on a whole movement.
- NOT VERIFIED: no fresh gather ran with the account wired; the scan-gate removal and the two GATHER-side helper merges have
  no page proof; the proof read at landing covers Brahms only (the lanes' own five-read proofs are on their branches).

## Probe CZ (2.657): the 760 marks left out with nothing at their place, sorted by ink -- 345 are not marks of their own, 65 are in the file another way, 181 are truly missing, 169 cannot be told; not a lane as a whole, one candidate (a traced tie or slur the file cannot hang on two notes, 58) (2026-12-25 09:51; Opus, read-only, main 6e9b87767; STAGED; no file changed, no gather, no lock; the five accounts the reads wrote, `l2656r2/final*`)
- CAUSE -- why 2.640's red word never reached them, read from the code: `seen_not_written._unwritten_marks` lists six
  kinds only (`KINDS_IN`: fermata, articulation, ornament, hairpin, rest, a head claimed by another mark). Of the 760 boxes:
  355 ties and slurs (213 tie boxes, 51 slur boxes, 91 traced curves) have NO family there -- the traced ones are refused in
  `export._draw_seen_not_joined` (both ends at one note of ours, two voices, no note on the curve's staff) or `_pair_arcs`
  (`page_arc_abstained:system_edge`), which file a reason and write no word; 273 signs and dots were left out ON PURPOSE
  (2.640's own dry run put 67 of 97 sign words on bars he has right); 65 heads refused `not_a_notehead:*` are not listed (only
  `claimed_by:` heads are); 48 rests and 17 articulations ARE listed and are held back by the never `reader_named_other_ink`,
  which fires on any `not_a_rest:` / `not_an_articulation:` reason -- right for the articulations (ledger lines), too wide
  for `rest_clipped_by_crop`, where the reader never named other ink, it only said the box is cut by the crop edge.
  PROCESS LESSON: a never written as a reason PREFIX decides "other ink" for reasons that mean something else; a never
  names what the reader decided, not how its reason word starts.
- THE SORT (boxes; 30 of the 760 are second boxes of one printed mark; who owns the ink is from the pipeline's own
  `claim_readout` ownership maps of the same saved gathers, an earlier main; "which written mark" is a BOX test and said so):
  A in the file by another route 65 (Breitkopf 28, Litolff 36, Novello 1); B truly missing 181 = 174 printed marks (54, 105,
  22); C not a mark of its own 345 (119, 204, 22: 113 tie boxes on staff lines, beams or barlines; 44 sign boxes on stem
  tips; dots inside dynamics, words or signs; rests on stems or flags); D cannot tell 169 (43, 73, 53: 109 have no ownership
  map -- page 0 and Novello p8 -- and 32 curve boxes hold curve ink with no traced curve near). The manager re-added the
  probe's table to 760 and looked at the curve sheet: 10 of 10 are printed ties or slurs.
- B BY FIRST CAUSE (174 printed): (1) a curve traced from its ink that the file cannot hang on two of our notes 58 -- both
  ends at one note of ours 24, runs to the system edge with no partner across the break 20, two voices of ours 6, an end note
  not in the file 6, no note of ours on its staff 2; (2) a dot whose role the reader cannot tell 47 -- only 4 of 12 looked at
  are real dots, the rest specks; (3) a sign whose owner note was never found 43; (4) a rest refused because its box is cut by
  the crop edge 14; (5) a head refused as too narrow or stem-end ink disagreeing 12, mixed by the look.
- THE 405 DYNAMIC LETTERS (`adjudicate_dynamic` keeps counts per cell, so the branch per letter comes from earlier verdict
  dumps, `l2644/out3`): A 306 (110 second boxes of a written letter, mostly a neighbouring staff's copy -- box; 196 whose ink a
  read word owns -- ink; by the look most of those are letters of ordinary words, cresc., piu, sempre, dim.); B 57 (ink; 7 of
  12 looked at are real dynamics, several the p of an `fp` whose f is written; 5 letters of a word nobody read); D 42 (no
  ownership map). Word read that the file does not hold in that bar: Novello 10, all the empty-bar defect below; Brahms 3
  (`fp` read, `f` written), f013 2 (`fp` / `p`), f0259 4 (`p` / `pp`) -- not traced.
- AGAINST HIS BARS (a bar matched by the mark's box centre -- a BOX test; "his bar holds a mark of that kind", not "the file
  lacks it there": the lane's files carry no glyph places): group B, holds one / holds none -- Brahms pp 1,4 (his truth):
  curve 4/3, dot 9/5, rest 8/3, note 3/1, dynamic letters 28/3; Litolff (CARRIED, not approved): curve 13/7, dot 0/26, rest
  1/1, note 7/0, dynamic letters 6/19. Signs: his truth cannot say. On Litolff a red word for dots or letters would mostly
  land on nothing.
- PROOF OF REACH for the one candidate: (1) curves traced by the page pass on truth pages: Brahms 24 silent against 255
  written (16 dashed blue, 35 in red bars), Litolff 39 silent against 511 written; of the silent B ones, his bar holds a curve
  4 against 3 (Brahms), 13 against 7 (Litolff). (2) RULE: a tie or slur we traced from its ink and could not hang on two of
  our notes gets the red words "tie or slur unread" at its first end; NEVER where the file already joins those two notes,
  never on ink a read word holds, never a second word for one curve, never in a bar already red. (3) DRY RUN NOT DONE: needs
  the saved gathers re-adjudicated with `_unwritten_marks` patched at run time. Expected about 7 words on Brahms and 20 on
  Litolff, up to 3 and 7 of them noise.
- THE EMPTY-BAR DEFECT, confirmed (the manager counted 4 `<other-dynamics>{...` in the Novello file and 0 in br014, f013,
  f078): STAGED `_marked_empty_measure` hands the cell's directions unchanged to LEGACY `_mxl_empty_measure`, whose
  `_mxl_direction` writes any kind other than `words` as `<other-dynamics>` with the raw text, so the STAGED kinds `marking`,
  `dynamics_guess`, `words_guess`, `words_unread` come out as an internal payload. All 4 are in red "unread" bars. SMALLEST
  STAGED REPAIR [probe]: hand LEGACY only `dynamics` and `words`, write the others with STAGED's own `_direction_xml`; LEGACY
  untouched; the four truth records have no such bar.
- OURS: NOT A LANE AS A WHOLE. Most of the silence is right (345 + 65). Dots and unowned signs stay out of the red word (mostly
  not music, or his truth cannot judge). What is left to decide: the 58 traced curves, the 14 crop-cut rests (the never
  reaching too far), the 57 dynamic letters, and the empty-bar repair. Round 2 of the probe is the dry run.
- NOT VERIFIED: that the file lacks the mark in his bar for any count above; the branch that dropped each letter; the cause of
  the `fp`/`f`, `fp`/`p`, `p`/`pp` mismatches; page 0 and Novello p8 (no ownership maps); whether the 16 group-A curves in bars
  where his truth has no curve are right; the looks at crops are controls, not counts. Sheets and working files:
  `probe-CZ/look_B1b.png`, `look_B2.png`, `look_B3.png`, `look_dynB.png`, `sorted760.json`, `dyn405.json`, `tables.txt`.

## Probe CZ round 2 (2.657), the dry run: a red word for a traced curve the file cannot hang on two notes lands on 26 real missing ties and slurs on his pages, on 25 arcs the file already holds and on 5-6 pieces of nothing; the crop-cut "rests" are not rests (2026-12-25 10:28; Opus, read-only, main 00764364b; STAGED; the five saved gathers read through all five stages, MAIN and DRY arms, rules patched in at run time; nothing committed)
- CAUSE: R1 (the red words "tie or slur unread" at the first end of a curve traced from its ink and refused by
  `export._draw_seen_not_joined` / `_pair_arcs`) reaches a real loss, but that refusal does not know when the file already
  holds the same curve by another route, so about half its words name an arc the file has. R2 (a rest cut by the crop edge
  gets 2.640's word) reaches nothing: by the page image those "rests" are pieces of flags, stems, beams, a rehearsal letter
  and a "cresc." dot cut at the edge of the staff strip -- about 35 of 36 Brahms words. The never `reader_named_other_ink`
  was wrong in its wording and right in what it did. PROCESS LESSON: round 1's 14 "truly missing" rests came from the
  ownership map, which only says the detector called that ink a rest, and "his bar holds a rest" then scored a flag as a hit.
  Two checks before a word is called a hit: the look at the page, and whether the file already holds the mark.
- CONTROL: the MAIN arm is byte-identical to the five reference files, MusicXML and LilyPond; export-only arms equal full
  reads (MAIN on all five; DRY on Novello) [probe].
- WORDS GAINED, version 2 (R1 only, with one more never: not where the word's note stands more than 3 staff spaces from the
  curve's own end ink): br014 21, f013 18, f0259 25, f078 3, Novello 10 = 77. Version 1 (both rules): R1 26 / 20 / 29 / 3 / 11,
  R2 37 / 1 / 2 / 0 / 8. NOTHING ELSE MOVED: with the red direction blocks of the two words removed the DRY file equals MAIN
  character for character on all five; the LilyPond source differs only by the same red markups (br014 compiled; the others
  not). The LilyPond twin carries fewer words than the MusicXML (br014 25 of 26; MAIN already drops words the same way,
  hairpins 11 against 7) -- not traced.
- AGAINST HIS BARS, version 2 (a word's bar matched by BOX; "useful" = the scorer finds an arc of his bar missing from our
  file; "redundant" = every arc of his bar is right in our file, a bar-level test; Litolff truth CARRIED, not approved):
  Brahms pp 1,4: 18 words, 8 useful, 9 redundant, 1 noise; Litolff: 39 words, 18 useful, 16 redundant, 4 noise, 1 near.
  Right -> wrong 0 and unwritten -> wrong 0 on all nine truth pages, both versions; judged totals equal in both arms
  (Brahms 77 right / 9 wrong; f013 2/5; f0259 3/5; f078 1/1).
- THE MANAGER LOOKED at the sheet of the 26 useful words: all 26 are printed ties or slurs, and MOST SHARE ONE SITUATION --
  a tie that leaves the LAST note of a bar and runs over the barline, very often the last bar of the system (Brahms p4 cell 8
  on six staves; f013 p1 cell 14 on seven staves), refused as "both ends came out at one note of ours" or "our file has the
  two notes in two voices". OURS: the likeness is the FAR END of a curve that crosses the barline or the system break being
  bound back to the note it started from (or left with no partner); the cause is upstream in the binding, and a join would
  write the tie itself where a red word only flags it. Not yet counted both ways -- round 3.
- "REASON FILED, THE FILE SILENT AT ITS BAR", MAIN -> version 2: 244 -> 224, 146 -> 140, 159 -> 135, 113 -> 112, 98 -> 92.
- PROOF OF REACH: line 3 for the red word, version 2: 77 words over five reads, changes 0 right, invents 0; of 57 on truth
  pages 26 useful, 25 redundant, 5-6 noise. NOT YET A LANE: it needs the never "not where the file already holds an arc at that
  note", untried. R2 is NOT a lane.
- NOT VERIFIED: the redundant label note by note; Novello's words and Brahms p0 (no truth); LilyPond compiled for br014 only;
  why Litolff words all stand at onset 0 (2.640's own placement rule). Sheets: `probe-CZ2/sheets/1_R1_hits_useful_t3.png`,
  `2_R1_noise_v1.png`, `3_R2_all_v1.png`, `4_R1_hits_redundant_t3.png`; each word with its verdict in `probe-CZ2/*/*.place.json`.

## Probe CZ round 3 (2.657): the manager's reading is OVERTURNED -- 14 of the 26 missing ties cross a system break at a page's LAST system and their partner's page is not in the saved sample; a tie over a barline inside a system is right 582 times and lost 7; the join is not a lane (5 arcs) (2026-12-25 11:10; Opus, read-only, main e006d9744; STAGED; five saved gathers, MAIN / JOIN / red-word arms patched at run time; nothing committed)
- CAUSE [probe, from each curve followed through `adjudicate_page_arc_binding` and the export]: the binder never bound a
  far end back to its own note. Of the 26 useful curves, 14 cross the system break on a page's last system (Brahms p4 cell 8
  x7, f013 p1 cell 14 x7): the binder read them right (left end by ink, right end the system's edge, 2.422), the join across
  systems ran and stopped at `_edge_to_next_first_note` with `no_next_system` because THE NEXT PAGE IS NOT IN THE SAVED GATHER
  (records hold br014 pp 0,1,4; f013 pp 0,1,3); only then does `export._draw_seen_not_joined` look for the note nearest the
  edge tip, find the start note, and say "both ends came out at one note of ours". A gap in our page sample, not a reading
  fault. The other 12 are inside a system with no single likeness: 6 `end_far_beyond_head` (ties drawn as a deep cup under
  chords of half and whole notes on full-size Litolff, more than the binder's 2.0-space hold below the head it chose; under
  them: a chord member never boxed, a written note that was not a binder candidate x2, a trace that stops short), 2
  `chord_end_equidistant`, 2 `two_columns_at_end`, 1 `continues_in_another_curve`, 1 `step_conflict`.
  PROCESS LESSON: before a curve across a system break is called a loss, check that the record holds the partner's page; his
  scorer scores a tie at its start note, so a pickup piece on a page's first system looks "redundant" when its start is on a
  missing page. (OURS: the manager called a likeness from a sheet -- a count from a look -- and round 3 is the check that
  rule 2.7 asks for; it failed.)
- THE 25 "REDUNDANT", note by note: 5 are pickup pieces whose leaving piece the join DID write (the file holds this very arc;
  `_file_arcs` files the pickup only as `page_arc_abstained:system_edge`, never as given -- a FILING GAP of 2.656); 7 are pickup
  pieces on a page's first system whose previous page is not in the record (the same sample gap from the other end); 13 are
  short curves inside a bar or over a barline with mixed binder refusals, not checked one by one.
- THE SITUATION COUNTED BOTH WAYS (the reader's own traced curves leaving a bar's last note over its barline or arriving at a
  bar's first note; right / wrong at BAR level against his scorer's rows, so "wrong" is coarse; Litolff truth CARRIED):
  barline inside a system -- Brahms 125 right / 12 wrong / 0 lost; Litolff 457 / 29 / 7 lost (+9 lost where his bar shows
  nothing missing); Novello 13 written / 6 lost. System break with the next system IN the record -- Brahms 4 right / 0 lost;
  Litolff 2 right / 1 wrong / 0 lost. System break with the next system NOT in the record -- Brahms 10, Litolff 12,
  Novello 6 lost. OURS: the cross-system join is measured on SEVEN cases only; the saved sample cannot measure it. Only
  consecutive pages can -- a whole movement.
- THE JOIN DRY RUN (rule: a curve that leaves one note and whose ink ends at the next note of its staff on the same line or
  space is a tie between those two notes; never past a nearer note, to another staff, across a system break, onto a note
  already tied on that side, or where the file's two pitches disagree; near note and far tip by ink, "next note" by the
  file's heads ordered by head x -- BOX): control byte-identical; 5 arcs gained, all on his pages -- 3 blue dashed seen arcs
  become plain ties (Brahms p1 Viola 11, Violin 16; f013 p1 Flutes 45), 2 lost ties come right (f0259 p9 Oboe 288, 289);
  right -> wrong 0, unwritten -> wrong 0, no pitch moved; 2 refused where the place agrees and the file's pitches do not.
  PROOF OF REACH: reads 5, changes 0 right, invents 0 -- size 5 over nine pages: NOT A LANE.
- THE RED WORD for what is still not joined, with the never "the word's own note already carries an arc of the file on the
  curve's side": 77 -> 60 words (br014 18, f013 12, f0259 18, f078 2, Novello 10); on his pages it keeps 23 useful, 16
  redundant (12 of them the pickup cases above) and 3 noise, and loses 3 useful words where the file's own arc goes to the
  wrong note. Nothing else in the file moves. A lane here would be the red word plus the filing fix for joined pickups; the
  22 losses at a page's last system are sample gaps, not reader losses.
- WHY EARLIER LANES LET THESE THROUGH [probe]: 2.305 r4 joins only physically consecutive systems; 2.422 made these edges
  correctly; 2.595 r4's fallback to the next system's first note refuses `no_next_system`; 2.310's wording is right but the
  binder's 2.0-space hold still refuses the deep cups; 2.343 and 2.621 draw only where two different written notes are found.
- NOT VERIFIED: that the join across systems works in a whole-movement read; whether any of the 26 are among the 23 ties the
  old path writes; the 13 other redundant curves; the both-ways table is at bar level; LilyPond not compiled; judged totals are
  equal by construction (export-only patches). KEPT for a lane or the study: the after-INFER records, `probe-CZ3/main/` and
  `mainB/` (about 2 GB); every curve followed through binder and export in `probe-CZ3/cap/*.json`; `twoways.json`; sheets
  `probe-CZ3/sheets/1_joins_right.png`, `2_doubtful.png`, `3_useful26_unjoined.png`.

## The ledger recounted BY CAUSE on today's main after landings 5 and 6 (2026-12-25 11:50; the manager, read-only; Sean: "If we take into account what we might gain from everything that's landed, what are the biggest losses that are left?"; STAGED; the traced page reads of lane 2.653 round 2's ON arm, `l2653r2/final3/*.on.*`, with their mini-records -- the same reading as today's main: equal counts of notes, rests, ties, slurs, dynamics, directions, blue marks and bars against `l2656r2/dev3*/*.main.musicxml`, the files differ by the trace marks only; yesterday's scripts `ledger-1224/ledger.py` and `cause.py`; output `ledger-1225/`)
- CAUSE of the count's shape (OURS, not traced): the sign reader (2.653) and the other landings since 12-24 moved marks between
  causes more than they removed them. PROCESS LESSON: the first files the manager counted were a lane's traced arm; they were
  checked against main mark by mark before the count was used (a lane's arm is never called "main" unless its music is main's).
  The ledger gives no rows without a mini-record, so main's own untraced files cannot be counted by cause.
- TOTALS: Litolff 433 first losses + 218 hanging (12-24: 461 + 227); hidden 185, blue 134, in red bars 114 (218 / 130 / 113).
  Brahms 182 + 75 (191 + 76); hidden 72, blue 37, red 73 (86 / 37 / 68).
- THE TABLE (first + hanging, Litolff | Brahms; 12-24 -> today in brackets, first + hanging summed):
  head placed a line or space or more off 61+40 | 5+17 (86|22 -> 101|22); note length 26+35 | 9+24 (63|33 -> 61|33); slur not
  joined or bound otherwise 47 | 26 (46|26 -> 47|26); tie not joined 52 | 18 (61|18 -> 52|18); head not written, other refusal
  or never boxed 20+31 | 4+9 (same); extra note 23+11 | 5+6 (32|11 -> 34|11); rest lost or wrong 13+21 | 7+0 (same); words
  23 | 17 (23|16); head not written, its ink taken by another mark 10+12 | 3+13 (47|16 -> 22|16); sign read as another sign
  12+17 | 3+1 (same); sign never read 11+19 | 1+0 (35|5 -> 30|1); staccato 15 | 15 (same); slash 26 | 1 (25|1); dynamic letters
  miscounted 18 | 5 (17|5); sf with the s not read 18 | 3 (same); dynamic written where none is printed 8 | 13 (15|13 -> 8|13);
  dynamic not read 9 | 11 (same); hairpin 2 | 18 (same); whole-bar rest written at a later beat 2+12 | 1+5 (same); accidental
  not carried through a tie 5+13 | 0 (24|0 -> 18|0); sign bound to another note or left open 10+6 | 0 (20|0 -> 16|0); grace
  4 | 6; extra rest 4 | 5; trill 5 | 4; fermata 4 | 0 (8 -> 4); clef 3 | 0; a second's outside head 2+1 | 0; accent 0 | 2 (9 -> 2).
- FAMILIES, first + hanging, Litolff | Brahms: a head a line or space off 101 | 22 = 123 (GREW on Litolff by 15 while "ink
  taken by another mark" fell by 25 -- OURS, not traced: heads that used to be lost are now written and some sit one place
  off); accidentals (four causes) 93 | 5 = 98 (12-24: 108 | 9); note length 61 | 33 = 94; dynamics (four causes) 53 | 32 = 85,
  still the most HIDDEN (41 of Litolff's 53 first losses, 19 of Brahms' 32); slurs 47 | 26 = 73; ties 52 | 18 = 70 (of them
  15 | 10 are ties at a page's last line, a sample gap -- the study below); head not written, other or never boxed 51 | 13 = 64;
  rests 48 | 13 = 61; extra notes and rests 38 | 16 = 54; staccato, grace, trill, fermata, accent 28 | 27 = 55; words
  23 | 17 = 40; ink taken by another mark 22 | 16 = 38; slash 26 | 1; hairpin 2 | 18.
- NOT VERIFIED: nothing on the print; the Litolff truth is the CARRIED truth; nine pages only; none of the twenty-five switches
  ON since the 12-23 night is measured on a whole movement; which landing moved which row is not traced.

## THE TIES-AND-SLURS STUDY (ROADMAP 2.659; 2026-12-25 11:50; Fable, read-only, 36 minutes; Sean: "Have a fable agent look at everything we have done with ties and slurs. This is important."; the full study is `benchmarks/loss-ledger-2601-2026-12/ties-and-slurs-study-2026-12-25.md`, copied as the agent wrote it; its helper reads `ties-study/history.md`, `rulings.md`, `export_onearc.md` and its counts `tcount.json`, `tcause.json` stay in the scratch folder)
- CAUSE (the study's): Sean's two cases are ONE case on the page. At a line end (Brahms 78 -> 79, five staves) each wind chord
  has two curves stacked over the top note (its tie, and a slur going on) and one under the bottom note. We read each curve
  ALONE: its staff from where it lies between the staves, not from the note it starts at; its note the nearest head, measured
  to a BOX; its partner on the next line found only in EXPORT, one curve per note (`_join_one_pair`, `_edge_to_next_first_note`);
  tie-or-slur there from two written pitches and a box height (`export.py` about 6631). Inside a line the largest tie loss is
  not the curve: tie-or-slur is decided from the two notes' read places (`ownership.py` about 3836-3864), so a note read one
  line or space off takes its tie with it. PROCESS LESSON: two earlier closings ("stacked arcs at a break: 2 cases"; Probe CZ
  round 3 "the join gains 5, not a lane") were sized on the page sample, where the partner page is missing for 25 of 35
  line-end ties; a situation that needs two pages cannot be sized on single pages.
- COUNTS [the study's, counted by it with `bar_truth.score_file` on main's files]: ties -- Brahms 187 of his, 162 right;
  Litolff 505, 406 right. The 25 and 99 not right by first cause: THE NOTE (missing, a rest, a line or space off, its
  accidental, a chord note missing) 9 | 56; end of the page with the next page not in the sample 10 | 14; no curve traced 1 | 9;
  curve bound, kind refused or called a slur 1 | 8; an end refused 0 | 9; the binder wrote the tie and the file has none 2 | 1;
  other 2 | 2. Of Litolff's 56 on a note: about 24 have the curve bound to both notes and then called a slur or refused because
  the two notes were read at two places; 13 are written on a wrong pitch. LINE ENDS WITH THE PARTNER PRESENT (the 12-23
  whole-movement files, an older tree): 19 right of 35 (54%), against 92% (Brahms) and 83% (Litolff) inside a line. A tie with
  a slur on one of its notes: Brahms 69 of 78. Two slurs at once on one staff (Flutes 11-12): 3 of 12. Slurs: Brahms 115 of
  his, 86 right; Litolff 115, 73 right; of the 50 blue or missing, 44 are the slur's own (`two_columns_at_end` 23,
  `end_far_beyond_head` 10, `step_conflict` 6).
- THE PROPOSAL, in order: (1) a curve across a line break is made ONE curve once, in ADJUDICATE, from the ink -- the leaving
  piece's staff from the note its ink starts at, both places from the heads' ink place; same line or space = tie, else slur;
  never across a rest or a note between, never to another instrument's staff, never plain where a place is unread; a note end
  holds a LIST of arcs; it RETIRES `_across_system_spans`, `_join_one_pair`, `_edge_to_next_first_note`,
  `_with_across_system_joins`, `page_arc_bind.edge_to_first_note`. Its probe needs consecutive truth pages read together
  (Brahms 1-2, 4-5; Litolff 1-2-3, 7-8-9). (2) The curves at one note are read together, from the note outward -- needs a
  small trial first; narrower tries failed (2.474, 2.425, 2.594 r4). (3) Tie or slur where one note was read a line or space
  off -- waits on Sean's answer; about 30 of his Litolff ties. NOT TO DO: another reach-number round on single ends; kind from
  the side; a patch to the export's taken set; a new reader beside the old path.
- FOR SEAN (three questions, not yet asked): (1) two notes joined by a short curve over a barline, heads level, one read a
  line or space off: write the tie and move the second note to the first note's pitch, both blue / the curve blue with its
  kind open (today) / nothing; (2) for each boxed slur on sheet 3, the note it starts on and the note it ends on; (3) of two
  stacked curves, which is the tie -- the one nearer the note heads or the one nearer the staff (three wordings on file).
  DISAGREEMENTS LISTED, no winner picked (`ties-study/rulings.md` B1-B3): reach numbers 2.0, 1.6, 0.5, 1.2 against his "no
  reach number"; the chord sentence is OURS; the 10-09 chord rule cited at `arc_claim.py:481` and absent from page-facts;
  page-facts "second piece" against 2.595 r4 writing a plain tie with no second piece traced.
- CHECKED BY THE MANAGER: `_join_one_pair` is at `export.py:6163`; the never-a-second-tie line is at `ownership.py:7784`; the
  study's tie totals are a different population from the ledger's tie rows above (per tie of his truth, against per first
  loss). NOT VERIFIED: its counts were not re-run; the Litolff truth is carried; steps 1 and 2 have no dry run; the
  whole-movement figures are from tree 5a6ab8846, before 2.637 and 2.651; sheets 1-3 are prepared in `ties-study/` and not sent.

## 2.658: a guessed or unread word in a bar with no notes is written as the word, not as code text -- REPAIRED on its branch, ready to land (2026-12-25 12:06; Sonnet, building; Sean: "Yes repair"; STAGED; branch `lane-2.658` head d958790d7, base 17ac1f780; no switch; LEGACY untouched; the whole fast tier NOT run by the lane)
- CAUSE (the lane's, read in the diff by the manager): STAGED `export._marked_empty_measure` handed the bar's directions
  unchanged to LEGACY `_mxl_empty_measure`, whose `_mxl_direction` knows only `dynamics` and `words` and writes every other
  kind as `<other-dynamics>` with the raw payload; the four STAGED kinds `marking`, `dynamics_guess`, `words_guess`,
  `words_unread` came out as code text. Every bar WITH notes already goes through STAGED's `_direction_xml`; only the no-notes
  path skipped it. The repair writes each direction with `_direction_xml`, ordered by x, ahead of the placeholder; LEGACY still
  sizes the bar. PROCESS LESSON: where STAGED passes its own record kinds to a frozen LEGACY renderer, that renderer is given
  only the kinds it knows; the control is built from the real bars.
- TESTS (the lane's; the new file re-run by the manager): `test_staged_empty_bar_words_2_658.py` with a fixture cut from the
  four real Novello bars -- on main 5 failed / 4 passed, now 9 passed; twelve neighbouring test files 687 passed.
- THE FIVE READS, CHECKED BY THE MANAGER with `cmp` against today's main files: br014, f013, f0259, f078 `.musicxml` and `.ly`
  byte-identical (822,628 / 701,411 / 867,716 / 561,998); Novello `.ly` identical, `.musicxml` 347,270 -> 346,840 bytes, 20
  changed lines in four red bars: Oboe bar 17 "scena / scene" blue with its two candidates; Trombone bar 1 pp then "legato";
  Tuba bar 17 "dyn." blue with mf and mp; Cello bar 15 pp then "dim."; code-text payloads 4 -> 0. `staged.check` TOTAL 253,
  `flow_map --check` current, new test file + `test_staged_layers_wired.py` 34 passed. Engraved look:
  `l2658/four_bars_after.png` (through musicxml2ly, a rough layout; the words are there).
- ACCOUNT ON NOVELLO (the lane's): marks left 318 -> 312; no reason on record 28 -> 22.
- NOT VERIFIED: a real `words_unread` in an empty bar (Novello has none; the test shapes one); the fast tier on the merged tree.
- LEFTOVER, to the loss ledger by its cause: the LilyPond twin writes a held-out bar as a silent bar marked "unread" and drops
  the bar's guessed or printed word.

## THE TIES-AND-SLURS STUDY, ROUND 2: the knot of tie, slur and a note one line or space off is SMALL where a tie can help (15 of 56 notes) and has ONE cause upstream -- a hollow head on ledger lines in a chord placed one line or space off (2026-12-25 12:25; Fable, read-only, 13 minutes, run in the manager's checkout which it left unchanged; Sean: "The tie/slur/pitch off by a space all seem interrelated. We need more ideas on how to fix that including my rules I just gave." and "Have the tie and slur agent send out a sonnet research agent to get every engraving rule it can about ties and slurs"; STAGED; the round in full: `benchmarks/loss-ledger-2601-2026-12/ties-and-slurs-study-round2-2026-12-25.md`; the research helper's 101 rules: `benchmarks/loss-ledger-2601-2026-12/ties-and-slurs-engraving-rules-research-2026-12-25.md`; counts and scripts `ties-study/round2/r2.json`, `r2.py`, `an.py`, `rules_test.py`)
- CAUSE (the study's): on the Litolff plate hollow half-note heads in wind chords on ledger lines are placed one line or space
  off; each stands in a tied pair whose other head is level with it; the tie is printed, traced and bound to both heads, then
  refused or called a slur because the two heads were read at two places (`ownership._page_binding`): ten ties and ten notes
  on his seven pages, five of them in ONE chain of tied flute chords (bars 49-54). With the head's place right all ten ties
  come right untouched. PROCESS LESSON: "notes one place off" and "ties lost on a misread note" were added together as though
  one tie rule could reach them all; counted note by note and looked at on the page his rule reaches 6 to 8 of 56 -- a
  situation is sized by the cases a rule can touch, not by the kind of loss it sits beside. (OURS: the manager did that adding.)
- THE SIZE [the study's count, per scored note: Brahms 1 one place off, Litolff 56; the ledger's first losses are 5 and 61 --
  NOT RECONCILED]: Brahms 0 of them on a bound curve; Litolff 15 -- his tie with the SECOND note read off 6, the FIRST read
  off 3, both off 1, a slur with one note off 4, the carried truth's own fault 1 (Bassoon 88). The other 41 have no curve.
  "The first note and the tie set the second" (Sean 12-25) sets 6 right, carries a wrong first note onto a right second in 3.
- THE IDEAS, each dry-run on his pages [the study's]: (1) LEVEL BY INK, pair by pair -- a clean gap on Brahms (152 of 153 ties
  under half a space, 0 of 54 one-apart slurs); on Litolff the study's simple head centre reads 8 new right ties and invents
  5 wrong: DOES NOT PASS with that measure, the pipeline's hollow-head finders were not run. (2) THE CURVE'S OWN SHAPE (end
  heights, flatness, tips beside the heads, depth) -- no separation by any measure: DEAD as measured, as 2.591 / 2.593 r6
  found. (3) WHICH NOTE IS WRONG -- on the ten ties the wrong note is the BLUE one in 5 and the right note is never blue:
  "the note read plainly sets the one read as a guess, whichever comes first" reads 5, changes 0 right, invents 0; both plain
  (4): first sets second gives 3 right and makes 1 right note wrong (Flutes 52). Ten cases, one plate, carried truth. (4) THE
  TIE SENDS US BACK TO LOOK -- a simple re-read finds his place for 25 of 56 and moves 10% of the right notes: does not pass
  with a simple reader; for 29 of 56 the ink the box points at really sits at our place (the box is on other ink). (5) TIE
  AND SLUR STACKED (Sean 12-25 "closest to the notes") -- on Brahms the curve nearer by its TIP is our written tie in 39 of
  49, the outer in 8; in 7 of those 8 the slur's tip tucks in beside the head, so nearness must be read between the two
  heads over the span, not at the tip (not measured). `arc_claim.py:9` still says "closer to the staff", `arc_claim.py:482-489`
  rests on the 10-09 top/bottom rule. (6) THE ACCIDENTAL THROUGH A TIE -- the carry works 16 of 17; the fault is the first
  note's own sign.
- ORDER PROPOSED: (1) the place of a hollow head on ledger lines in a chord, from its ink (the existing finders 2.609, 2.631,
  2.635; proof of reach still owed); (2) one curve across a line break made once from ink (round 1 step 1; 16 lost of 35);
  (3) his rule with a direction -- plain sets blue either way; both plain: first sets second, both blue; replaces the
  `step_conflict` / `step_unread` / `step_between` refusals for level pairs; reach 8 to 10 ties and as many notes on Litolff,
  none on Brahms; (4) the curves at one note read together, nearness over the span. NOT TO DO: tips, flatness or end heights
  as a tie-or-slur witness; a general re-read of every head by a simple centre; "first sets second" applied blindly.
- ENGRAVING RULES FROM OUTSIDE: 101 collected; the helper could NOT reach Gould, Ross, Read, Stone or a house style book
  (those are second-hand); read at source: Audiveris, LilyPond, MusicXML 4.0, Coulon, MuseScore, Dorico. About 55 checked
  (sections 1-4, 6, 7, 11); sections 5, 8, 9, 10, 12, 13 NOT CHECKED. No rule tells a tie from a slur on our plates: every
  reader found decides by the two notes' pitch. Two finds: on our plates a slur that ENDS at a tied group ends on its FIRST
  note (Brahms 4 against 0, the older practice); one tie for a whole chord exists in old engraving (not seen). DIFFERS FROM
  SEAN'S WORDS, listed with no winner: "a curve between two notes of one pitch is not always a tie" (second-hand) -- his
  pages hold 8 | 12 bound same-place pairs he does not tie, not looked at. NOT TRUE OF OUR PLATES: a tie runs beside the
  heads and a slur over them (4 of 154, 30 of 390); a tie is flatter than a slur (Litolff ties are deeper).
- OURS, from rules already on the books (CLAUDE.md 3.3 and 4.1), told to Sean and not put as a question: a note read plainly
  is never moved by one read as a guess, so the sure note sets the unsure one in either direction; where both were read
  plainly and disagree, the first sets the second (his words) and both are written blue. The chain vote is INFER's and blue.
- NOT VERIFIED: the manager re-ran none of its counts; the Litolff truth is carried (one looked-at case is its fault); the
  curve capture is from tree e006d9744; ideas 1 and 4 were tried only with the study's own simple measures; the chain vote,
  nearness over the span and what `_stacked_tie_and_slur` measures were not done; the 41 one-off notes with no curve were not
  looked at; slur losses not re-counted; the scorer pairs 488 Litolff ties against round 1's 505, not explained. Sheets
  prepared, not sent: `ties-study/round2/sheetA_first_note_sets_second.png`, `sheetB_first_note_is_the_wrong_one.png` (to be
  cut to tiles B-5, B-6, B-7, B-10).

## THE TIES-AND-SLURS STUDY, ROUND 3: "same line or space" CAN be read from ink wherever the tree's own head readers speak; what stops the tie rule is their SILENCE on chords of touching heads, not error (2026-12-25 12:45; Fable, read-only, 19 minutes, run in the manager's checkout which it left unchanged; on Sean's three rulings of the day -- the tie is the curve closest to the notes; a slur that ends at a tied group ends on its first note; a sure note sets the unsure note it is tied to, a tie being known only by the same line or space or by a slur over it; STAGED; the round in full: `benchmarks/loss-ledger-2601-2026-12/ties-and-slurs-study-round3-2026-12-25.md`; the second research pass: `ties-and-slurs-engraving-rules-research-2-2026-12-25.md`; counts and scripts `ties-study/round3/whole_rule.json`, `heads.py`, `step1.py`, `doors.py`, `whole.py`, `chain.py`, `item5.py`; the ten heads on the page: `out/print/questions-1225/tied_heads_on_ledger_lines.png`, LOOKED AT by the manager -- red the detector's box, green the ink the pipeline took: in the flute chords the box sits half a head high or across the join of two touching heads)
- CAUSE (the study's): where BOTH heads are read by the tree's ink readers, all 383 of his ties outside the staff or read
  level inside it come out level and every one-apart slur comes out not level (one exception, Bassoon 88, where the print
  sides with the reader against the carried truth). The far-head finder of 2.631 is NOT in the pipeline, only its staff-edge
  part (2.635 A). On three of the nine misread tie heads the readers are silent: two flute-chord heads where the detector's
  box is not on one head, and one black head inside the staff that 2.593's reader misplaces. PROCESS LESSON: round 2 judged
  "level by ink" with a measure of its own and called it not passing; the tree already held the readers and none had been
  asked -- an idea is tested with the tool the tree has before it is called weak.
- DOOR 1 (same line or space, by ink, with the pipeline's own readers) [the study's dry run, outside the pipeline]: reads 5
  of the 15 tied pairs of the knot on Litolff -- 4 with both notes right; in the fifth (Flutes 52) both notes were read
  plainly and the first is the wrong one, so the tie is right and a right second note is made wrong, written blue. All 60
  pairs that are not ties are left alone; no tie invented. Brahms: nothing moves.
- DOOR 2 (a slur already outside it): reads NOTHING on his pages -- Litolff has no pair with a second curve outside it; on
  Brahms the 73 inner curves that are ties are already written as ties. Alone it would invent a tie at one true nested slur
  (Brahms Violin 18): it must not open where the ink says the heads are not level.
- THE CHAIN VOTE: sets three chains right and moves nothing right, the flute chain of bars 49-51 among them; the chain of
  bars 52-55 is out of reach (three plain readings at three places). Door 1 with the vote: 7 of the ten ties; the last three
  wait on the head's place.
- THE PAIRS OF ONE PITCH HIS TRUTH DOES NOT TIE (19 looked at): none is a curve between two ADJACENT notes of one pitch that
  is not a tie -- 13 are slurs over several notes, 2 have a printed sign on the second note, 2 are not curves, 1 is a tie the
  carried truth missed (Horn 101), 1 unclear (Flute 11, two voices). The outside rule "not always a tie" has no case here.
- THE ONE-OFF NOTES WITH NO CURVE (42; groups approximate): a single head on ledger lines with its lines miscounted about 18;
  a head in a chord where the box is not on one head about 13; a head at the staff's edge about 8. More often black than
  hollow. To ROADMAP 2.662.
- A SLUR AT A TIED GROUP (his "The one small convention is good"): Brahms 4 on the first tied note, 0 on the last; Litolff no
  clean case either way (its two departures are in bars where print and carried truth disagree). Nothing in the reader
  forbids it today: it explains no slur loss. 17 slur losses START at a tied note (round-1 step 2's population).
- ENGRAVING RULES, second pass: one modern manual read in full (Gerou and Lusk) and two early primers; Gould, Ross, Read,
  Stone and the nineteenth-century engravers' manuals remain unread. Nothing tells a tie from a slur on these plates. One
  rule worth a count: at a line break a tie's two pieces stand at one height, a slur's leave at an angle.
- ORDER PROPOSED: (1) the head's place in chords of touching heads; (2) the far-head finder into the pipeline; (3) the tie
  rule through door 1, then the chain vote; (4) one curve across a line break; (5) the curves at one note read together.
- A DESIGN CHOICE THE STUDY NAMED: where door 1 opens, the ink reading that says "level" also says WHERE; if both heads took
  that place all 5 come right, Flutes 52 too -- but that moves a plainly read note, which his rule does not cover. OURS: not
  through the tie rule; the wrong plain note is a head-place fault and is fixed where the head is read (2.662), after which
  the tie rule has nothing left to overturn there.
- NOT VERIFIED: the manager re-ran none of its counts; the 2.631 finder is not in the pipeline, so "door 1 passes" is a dry
  run outside it, and it disagrees with 4 right Litolff heads not looked at (2.631's round 6 reported 0); the curve capture
  and saved gather rows predate 2.635 A; the Litolff truth is carried (Bassoon 88-91 and Horn 101 look like its faults);
  the scorer's 488 against 505 ties is not traced; door 2 and the slur convention rest on Brahms alone.

## THE EMPTY-BAR WORDS REPAIR (2.658) LANDED ON THE SEVENTH SHARED TEST RUN (2026-12-25 12:56; Sonnet conductor; main 4aa1ac253, lane merge a19384a7c; verified by the manager on main)
- THE GATE: one fast tier on the merged tree, the log's own last line "15593 passed, 15 skipped, 6 xfailed, 24 warnings in
  1049.09s (0:17:29)", exit 0, nothing repaired. THE PROOF on the merged tree, all five stages, every `OMR_*` unset: Novello
  `.musicxml` byte-identical to the lane's file (346,840) and `.ly` to main's (58,871); Brahms `.musicxml` and `.ly`
  byte-identical to main's (822,628 / 58,186).
- CHECKED BY THE MANAGER: d958790d7 and a19384a7c are ancestors of origin/main; `landing7/tier.log` and `proof/status.txt`
  read; the diff since the last document commit is the lane's three files, the ROADMAP note and one `version_memory.md`
  entry; ROADMAP rows 2.656-2.662 and 2.601 each present once after the conductor's two table conflicts; `staged.check`
  TOTAL 253, `stale_default_text` 0, `flow_map --check` current, `docindex --check` 0 / 0 / 0.
- WHAT MOVED: nothing on his four truth reads; on Novello four red bars gained their word and the file holds no code text.
- NOT VERIFIED: the tier and proof were not re-run after two document-only merges; no whole-movement read. LEFTOVER on the
  loss ledger: the LilyPond twin drops the word of a held-out bar.

## THE NOTE-LENGTH STUDY (ROADMAP 2.660): 19 of the 26 Litolff holdouts are ONE fault in four places -- a weaker reading overrules a stronger one without the two being weighed; the other 16 are another mark's ink at the stem end or the dot where no good box was drawn (2026-12-25 13:31; Fable, read-only, 80 minutes, isolated worktree; STAGED throughout; the study in full: `benchmarks/loss-ledger-2601-2026-12/note-length-study-2026-12-25.md`; scratch `length-study/` -- `heads.json` (9,174 heads against his bars), `trace35.json`, `dry/czdry.py`, `dry/run.sh`, `dry/compare.py`, `dry/out/`; sheets `out/print/questions-1225/length_1_end_of_a_beam.png`, `length_2_black_head_with_a_streak.png`, `length_3_speck_read_as_a_dot.png`, `length_4_flag_met_by_another_mark.png`, key `length-study/sheets_key.json`)
- CAUSE (the study's; all 35 first losses looked at on the page by it): (A) `beam_ink.join_count` lets the page band reader's
  "nothing at this stem end" replace a beam the stroke reader counted on that stem -- 5, all the first or last note under a
  beam; (B) `rhythm._head_reads_hollow_first` makes a black head with a white streak a half on a hair's margin -- 4, all
  "quarter, then a quarter rest", and the four "extra rest" rows of the ledger are these bars; (C) `rhythm._attached_dots`
  never asks how big a dot is -- 6 specks (broken tie ends, pieces of a natural, a slash boxed as a head); (S)
  `stem_value.adjudicate_stem_value` lets any hollow head or any dot win the stem and `consequences.share_stem_value` then
  overwrites a DECIDED stem-mate -- 6 times on his pages, wrong 6 of 6, against his 2026-10-17 ruling ("if there are 2 and
  they disagree then it can't be decided"). Then (D) a flag where another mark meets the stem end, 10 (Brahms 6); (E) a beam
  in the bar but the note's stem not found, 4; (F) a dot never boxed, 1. Sum 35 = Litolff 26, Brahms 9.
- PROCESS LESSON (the study's): the ledger's reader word hid it -- `head_and_marks` is the catch-all return, so its 17 were
  five unrelated situations, and `bar_disagrees_with_decided` changes no value, it only marks blue. A loss is counted by the
  reading that was OVERRULED, not by the last word printed. And two of his rulings that would have stopped 11 of these were
  ruled and never wired where the decision is made.
- REAL-PATH DRY RUN (the study's; rules A, B, C patched in at call time, four saved gathers, all five stages, every `OMR_*`
  unset; its unpatched arm reproduces Probe CZ round 3's baseline byte for byte on Litolff pp 1,3): of 10,621 heads 15
  change -- 11 holdouts now his value, 2 other heads lose a false dot, 2 go from wrong to open; 0 right lengths changed,
  0 invented; Litolff pp 7,8 and Brahms: nothing moves. CHECKED BY THE MANAGER: the per-record compare files hold 7 + 8 + 0
  + 0 = 15 changes; `share_stem_value` and his 10-17 line read; sheets 1 and 2 looked at (the heads of sheet 2 are black by
  the manager's look; every note boxed on sheet 1 stands under a beam). Nothing else re-run.
- PROPOSED ORDER: (1) stop B and C at their sources and stop a single stem-mate overwriting a DECIDED head (S); (2) keep the
  beam on the end note when the same stroke is read as a beam at the group's other stems (A); (3) a hook count with no flag
  box agreeing is right 21 of 23 -- written blue, not plain. NOT a lane: the flags (D) -- "a slur start is not a hook"
  separated nothing.
- THE LEDGER-LINE GROUP (handed to 2.662): length holdouts on or beyond a ledger line 9 lost | 1,156 right; the ledger line
  touches the length reading in two only (Flutes 56: black heads on ledger lines read at the very edge of hollow); no hollow
  head read black among the 35.
- TWO QUESTIONS FOR SEAN, in the register: a half note's opening is always a clean oval hole? (sheet 2, tiles 1-4); may the
  bar choose the EIGHTH, blue, for a note under a seen beam whose stem we cannot join? (sheet 1, tiles 6-9; his 10-17 words
  allow only the longer).
- NOT VERIFIED: the Litolff truth is carried; blue against plain, red bars and hanging rows after the dry run (the bar-truth
  scorer was not run on the dry files); the stem-mate rule and the second fill reader's margin were tested on the records
  only (Bassoon 279, Trumpets 44 not read on the real path); the history table rests on a sub-agent's sweep.

## THE LEDGER-LINE STUDY (ROADMAP 2.662): THE TWIN TEST NAMES A CAUSE NO REPORT NAMED -- "a line through this head's middle, or only at its edge?" is settled by one or two pixels of ink that is NOT the head's own; and today's count of this loss is overstated because the saved gathers predate a landed reader (2026-12-25 13:34; Fable, read-only, 50 minutes, isolated worktree; on Sean's three messages of the day -- "Send an agent out on ledger lines too", his grid-and-erase idea, "Some of those tiles with ties should be very easy to read"; STAGED; the study in full with its history sweep and what other readers do: `benchmarks/loss-ledger-2601-2026-12/ledger-line-study-2026-12-25.md`; scratch `ledger-study/` -- `sdesign.py`, `run_s.py`, `s_run_final.json`, `speck.py`, `speck.out`, `twin_pairs.json`, `twin_rows.json`, `pipe.py`, `margin.py`, `arms/routed.json`, `lost_today.json`, `dump_all.sh`; sheets `out/print/questions-1225/ledger_sheet1_same_note_twice.png` ... `ledger_sheet4_is_the_truth_right.png`, the working picture `ledger_working_picture_box_between_heads.png`, key `ledger-study/sheets/sheets_key.md`)
- CAUSE (the study's): the far heads still placed wrong are not wrong for want of a finder. `ledger_grid._band_centers`
  joins a row's ink across white up to 0.9 of a space, and `_rung_row_clears_box` then asks only that the row be longer than
  the BOX by 0.05 of a space (about 1.5 pixels). A speck or a tie's tip beside the head, joined to it across white, or a box
  that swelled to take that ink in, carries the row over; the head is read "on ledger 2, rung through the middle" where its
  twin a bar away is read "in the space beyond ledger 1". PROCESS LESSON: fourteen reports since 12-17 stopped at one
  sentence and each built a sharper finder; none put a right head beside its wrong twin. A clean mark read right elsewhere
  is the control: look at the pair before building the next finder.
- THE TWIN TEST: 25 pairs (a far or edge head one off, with a right head of the same pitch and kind in the same or next
  bar). Oboe 86/87 PROVED BY EXPERIMENT -- 11 ink pixels whitened left of the wrong twin and the pipeline's own reader
  re-run on the same box: "on ledger 2" (C6) becomes "in the space beyond ledger 1" (Bb5, his). CHECKED BY THE MANAGER:
  `speck.out` holds those two lines; the speck is visible on sheet 1 tile 1; the two functions are in
  `tools/omr/annotate/ledger_grid.py`. Violin 156/157: the next arc's tip within about 4 pixels, read from pixels, no
  experiment. Trumpet 251/252 and Oboe 288/289: the box taller on the wrong twin (54 against 44 pixels) because it took in
  tie tips; the place came from the box's middle. The decision counted both ways on Litolff by the study's approximation:
  resting on a line 30 lost | 668 right, of them 282 right within 4-5 pixels of flipping; by the record's own route "on a
  ledger, rung through the middle" 8 lost | 76 right.
- THE MEASUREMENT IS STALE: the records scored today are re-reads of the 12-22 gathers and hold ZERO rows of the landed
  first-ledger reader (2.635 A, a GATHER reader). Nine heads lost today were right on 12-24 with those rows (Trumpets 44,
  Oboe 156, Trumpet 278, Oboe 289, Oboe 294, Viola 228, Viola 231, Trumpet 252, Cello 249): 9 of the "+15", and the true
  first-loss count is about 52, not 61. Two of his four clear twins are probably already right on main. A FRESH GATHER OF
  THE TRUTH PAGES IS OWED before any count of this loss is believed.
- THE GROUPS (lost | right): ink beside the note taken for a line through it 8 | 76; a note on the staff's outer line or the
  first ledger line placed from its box 9 | 207 (mostly the stale measurement); chords of touching hollow heads with the box
  not on one head about 13 (hollow boxes off their head 7 | 58 of 27 | 308, black 2 | 4); a ledger line between note and
  staff missed or miscounted about 21 | 79 (those lines are often shorter than the head above is wide); the carried truth
  looks wrong 6 (Oboes 32 three notes, Bassoon 89 and 90, Violin 95); the rest not a ledger problem.
- SEAN'S DESIGN, DRY RUN (the study's; outside the pipeline): each ledger line read from its own ink (ends showing past the
  column's heads, or a bare stroke with free ends), counted outward from the staff, each at its own height; heads placed
  by their edges against the lines; boxes say only which column. Right heads: Litolff 1,208 -- same place 805, changed 0,
  silent 403; Brahms 423 -- 335, 0, 88. Lost heads: Litolff 57 -- his place 17, our place 3 (the truth questions), silent
  37; Brahms 5 -- 1, 0, 4. Twins: read alike 9, one silent 8, both silent 8, read differently 0. NOT A PROOF OF REACH: the
  rule was tuned over seven passes on these same pages; a blind page is owed. ERASING inside a head does what he feared:
  a head resting on a line loses its ring's bottom; a hollow head ON a line has two white slivers either side of a thick
  band. So the grid uses the lines' ends and reads the head whole. HIS NEVER as a hard test ("a closed ring with white
  inside") refuses about a third of right hollow heads by the study's crude measure; as a refusal of the BOX only it is
  safe (2 lost, 11 right boxes, heads still read from ink). WHY A BOX LANDS BETWEEN TWO HEADS: two hollow heads in spaces a
  third apart with a ledger line between them show white, a thick band, white -- the same picture as one hollow head on a
  line on these plates.
- OTHER DESIGNS: (d) change how the current reader decides -- a line through the middle needs real ends on both sides, and
  never the box's middle -- proved on one head, owed on 76; (b) a chord's column read together, the weakest so far; (c) the
  2.631 finder brought in, not run (its four disagreements are chords or boxes off their heads); (e) a tie or a repeated
  bar carries a sure note's place, blue only, not run. ORDER PROPOSED: a fresh gather of the truth pages; then (d) as a
  small fix with the twins as its control; then his grid as a page-wide pass, on a blind page first; chords inside it;
  ties last.
- FOUR QUESTIONS FOR SEAN, in the register (sheets 1-4): a head sitting on top of its last ledger line is always the note
  in the space beyond?; six notes where the carried truth and the page seem to disagree; a ledger line below the head that
  does not reach past it on one side; two touching heads with a ledger line between them always a third apart (he said
  "I think so" on 12-23).
- NOT VERIFIED: the manager re-ran none of its counts; the speck cause is proved on ONE head; the grid's 0 is fitted;
  Novello pp 4-5 (no truth) agrees on 52 of 70 decided, differs on 2 not looked at; nine disagreements between page facts
  and DECISIONS are listed in its Appendix A section 5, none resolved; the staff eraser's own code was not read.

## THE DYNAMICS STUDY (ROADMAP 2.661): A DYNAMIC IS NEVER READ AS ONE MARK, ONCE, FROM THE PAGE -- 46 of the 59 reader losses; and the count was stale: 63 on his pages, not 85 (2026-12-25 13:35; Fable, read-only, 79 minutes, isolated worktree; STAGED; the study in full with its history, the hairpin half and Sean's rulings: `benchmarks/loss-ledger-2601-2026-12/dynamics-study-2026-12-25.md`; scratch `dynamics-study/` -- `ledger/fs/ledger.json`, `ledger/bra/ledger.json`, `cmpled.py`, `dynarm.py`, `run_arms.sh`, `dry1.py`-`dry3.py`, `look2.py`, `hairpins/hx_pairs.py`; sheets `out/print/questions-1225/dynamics_3_which_staff_and_doubtful_truth.png`, `hairpins_joined_ink.png`, and two DRAFTS whose boxes are not all the size of the mark, `dynamics_1_not_a_dynamic_DRAFT.png`, `dynamics_2_one_letter_seen_twice_DRAFT.png`; keys in `dynamics-study/sheets/` and `dynamics-study/hairpins/hairpins_sheet_key.txt`)
- THE COUNT WAS STALE (the study's; CHECKED BY THE MANAGER: its two ledger files hold 35 and 28 dynamic rows, 2 and 20
  hairpin rows): this afternoon's 53 + 32 was scored on re-reads of the 12-21/22 gathers, saved before lane 2.644's GATHER
  reader existed (their verdicts list `dynamic_letters_ink` as missing). With its rows filed: Litolff 35 (right 298 -> 316),
  Brahms 28 (91 -> 95); the 22 rows that left are 2.644's repair, all blue. The same fault as the ledger-line count (2.635 A):
  A SAVED GATHER DOES NOT HOLD THE ROWS OF A GATHER READER LANDED AFTER IT. The manager's four dynamics "causes" sorted by
  what the truth says, not by cause.
- CAUSE (the study's; every row looked at on the page by it): the detector looks at one staff and one bar at a time, so a
  letter printed between two staves arrives as one to five boxes, whole from one crop and cut at the edge from the other;
  `adjudicators/text.py::adjudicate_dynamic` then decides same letter or not, which copy, how many, f or p, letter or word,
  from box overlap, box width, box centre and fixed numbers. Groups (Litolff | Brahms): I ink that is not a dynamic letter
  boxed as one (a letter of cresc., dimin., sempre, pizz., espr.; a tr; a rehearsal letter; a flat; a flag) 11 | 15;
  II one printed letter seen through two crops, the cut copy kept or the small s / z dropped as "the same ink" 5 | 4;
  III printed ON the staff lines, the s or the whole dynamic never boxed 9 | 0; IV how many and f-or-p from boxes and fixed
  cut-offs on clean letters 5 | 0; V two dynamics in one bar, one dropped 0 | 4; VI the word reader doubles a letter 2 | 0;
  VII which staff 0 | 4 (two marks); truth, not the reader 3 | 1. 37 of the 59 reader losses are hidden.
- PROCESS LESSON (the study's): at least nine earlier tries at "letters from the ink" kept the box as the unit; and 2.644
  already files facts nobody reads ("this ink is not the size of an f", "one p stroke under two p boxes").
- DRY RUNS (the study's; verdict level except E): the ink's stroke count as the count reads 7, breaks 2 (a cut copy speaking
  for the whole letter); a small s or z on a lone f kept reads 2, changes 0; the whole copy over the cut copy reads 1 of 6;
  the system's other staves as a vote fixes 18, breaks 23 (cannot decide); 2.588's printed-letters switch reads 0, breaks 1.
- PROPOSED: (1) one dynamic read once on the page-wide pass, whole, from its own ink, after the word reader -- replaces the
  per-bar box rules; NOT yet dry-run clean on every lost and right case, needs front-end rounds; (2) until then blue, not
  plain, where ink already measured disagrees with what was written (un-hides 8); (3) keep the small s or z on a lone f;
  (4) hairpins: read by the two strokes (the sub-agent's prototype reads 5 of 9, re-finds 66 of 84, unchecked), and an
  empty text box does not refuse a hairpin (3).
- HAIRPINS (20 rows; a sub-agent's half, its counts unchecked): 9 touch a slur, beam, word or the next hairpin and are never
  read; 3 refused by an empty text box drawn round the hairpin; 6 lost with a note; 2 with the point between two notes;
  2 truth questions.
- QUESTIONS FOR SEAN, in the register: a dynamic between two staves -- which staff; three carried Litolff answers against
  the full-size print; sempre più p and p cresc. after his 12-22 "Piu F is a unified dynamic"; a guessed dynamic written
  with its guessed spelling (2.644 today) or as a blue dyn. only (his 10-13 words) -- A DECISIONS LINE AND LANDED BEHAVIOUR
  DISAGREE HERE; Brahms Bassoon 13; four hairpin questions.
- NOT VERIFIED: the manager re-ran nothing; Novello has no truth; Part 1 and the hairpin half are sub-agents' work.

## THE NOTE-LENGTH FIXES, ROUND 1 (ROADMAP 2.663, branch `lane-2.663` head 7651fb101, NOT LANDED): two rules read 9 holdouts and break nothing; the speck rule breaks one of his answered dots; the "flag counted with no box is blue" rule re-voices a bar; the stem-mate rule was stopped because his own tiles and his 10-17 words disagree
- CAUSE (the lane's): each of these lengths went wrong in ADJUDICATE, where a weaker reading of the head's own ink won with
  nothing weighing it against a stronger one -- the beam dropped at the end note of a group though read at the other notes'
  stems; a head with a hair of white read as a half; a speck beside a note read as a dot; a flag count with no flag box
  written plain. Head, stem and ink were read correctly upstream each time.
- PROCESS LESSON (the lane's): two rules broke things where their own dry runs could not see, and both showed only in the
  replay against his judged answers and bars. The speck rule passed every speck and every real dot of the dry run, then
  failed on a dot printed ON a staff line (the staff-line removal hides half its ink). The "colour only" rule was not colour
  only: EXPORT's `_event_duration_certain` treats any blue length as an unsure onset and re-voiced the bar. Run the judged
  replay before calling any "colour only" or "ink only" rule safe.
- THE RULES (STAGED; one switch each, all OFF, allow-list form, a row each in `docs/flags-2026-09.md`):
  A `OMR_END_NOTE_KEEPS_ITS_BEAM` (`beam_ink.join_count`) -- the last note of a beamed group keeps the beam read at its
  group-mates' stems; never a stroke read as a beam at no other stem. Values from ink.
  B `OMR_HAIR_OF_WHITE_IS_NOT_A_HALF` (`rhythm.adjudicate_duration`) -- a head with only a hair of white inside is not a
  half when another fill reader sees it black: written black and BLUE, half as the candidate; never a head with a plain
  hole. Values from ink (both fill readers).
  C `OMR_SPECK_IS_NOT_A_DOT` (`aug_dot_join.dot_is_a_speck`) -- a mark no bigger than a fifth of a notehead is a speck, not
  a dot (OURS; he has not seen the sheet). FAILS his judged answer on Brahms p14 (`glyph/14/0/1/6/3`, 2.180-review tile 12,
  he said "dot"): the dot sits on a staff line and loses its ink to the line removal. STAYS OFF.
  H `OMR_HOOK_COUNT_ALONE_IS_GUESSED` -- a flag counted with no flag box is written blue. Re-voices Brahms p1 Flute bar 11:
  bar truth right->wrong 3. STAYS OFF until EXPORT stops reading a guessed length as an unsure onset.
  S (stem mates that disagree stay undecided) -- STOPPED and reverted. His judged stem tiles in
  `tools/omr/tests/test_staged_stem_value.py` decide such stems (tile 13: a dotted and an undotted half -> two dotted halves;
  tiles 6, 7: a decided half with a black head nearest the tip -> half; tile 1: two beam counts on one stem -> the tip's),
  and his 2026-10-17 words say two that disagree cannot be decided. A question for him, not a pick.
- THE LANE'S READS (saved gathers of 12-21/22, all five stages; A, B, C on against every switch unset): Litolff pp 1,3 eight
  heads change, pp 2,5,9 nine, pp 7,8 one, Brahms pp 1,4 none; lost->right 13 by its compare files, right->wrong 0. With H
  added: Brahms p1 right->wrong 3. Its judged replay (`lane_report`, all four on): Litolff his judged tiles right->wrong 0,
  his answered pocket bars right->wrong 0 in every kind; Brahms judged right->wrong 1 (the p14 dot, rule C). Novello pp 4, 5,
  8: three changes, each right by the lane's crop look.
- CHECKED BY THE MANAGER: the branch head is 7651fb101 and touches seven files, `stem_value.py` and `consequences.py` not
  among them; the lane's switch-unset written files equal main's byte for byte on all five reads (MusicXML 701,411 /
  867,716 / 561,998 / 822,628 / 346,840 and each LilyPond twin); the replay's own lines read as quoted above. FOUND BY THE
  MANAGER AND NOT IN THE LANE'S REPORT: the replay's pocket-Litolff bars show one value right->gone in a marked bar; and
  two notes not in his bar go from blue to plain through the shared stem (Litolff p7 Horn, p5 Violin). A read with A and B
  ALONE did not exist; a small closing round takes it and looks at those three before anything lands.
- LEFTOVERS FOR THE LOSS LEDGER, by cause: a dot on a staff line loses its ink to the line removal, so its size cannot be
  read (needs a "touches a line" fact read in GATHER); EXPORT reads any blue length as an unsure onset
  (`_event_duration_certain`); holdout 21 hangs on the stem-mate question; holdout 4 (a half-class head) and the flag and
  stem groups (D, E, F of the study) were out of the lane.
- QUESTION FOR SEAN, in the register: two notes on one stem read with different lengths -- cannot be decided, or the dot /
  the hollow head / the beam-end note wins?
- NOT VERIFIED: the whole fast tier (not run, by rule); the fresh gathers (2.664 was not finished; the saved gathers were
  used in both arms); whether the three Litolff specks sit in spaces; the Litolff truth is carried, not approved.

## THE NOTE-LENGTH FIXES, THE CLOSING READ WITH THE TWO CLEAN RULES ALONE (ROADMAP 2.663, 17:26): the beam rule is clean and goes to landing; the speck-of-white rule takes the blue off one invented note and goes back for a round
- CAUSE (of the one bad case; the closing agent's trace, the crop looked at by the manager): on full-size Litolff p5 a tremolo
  slash across the stem of two hollow halves is boxed as a head (`glyph/5/1/8/11/2`, an older invented note, blue in both
  arms before). Rule B reads it as a hair of white and writes a blue guess; `share_stem_value` then writes the stem's half
  over the guess, PLAIN. An invented note went from flagged to unflagged. His 2026-12-23 page fact already says what it is
  (a slash is on BOTH sides of its stem).
- PROCESS LESSON: the lane's own compare missed it twice -- it listed the head as "pitch not in his bar" and its blue test
  did not see blue that came from the bar sum. A blue->plain change on a note his bar does not hold is looked at on the
  page before a rule is called clean; "not in his bar" is not "nothing to check".
- THE READ (saved gathers, five stages, A and B on against every switch unset; the closing agent's compare, attribution by
  each rule's own trace key, no A-only or B-only run): Litolff pp 1,3 six heads change, pp 2,5,9 six, pp 7,8 one; Brahms
  pp 1,4 and Novello pp 4,5,8 written files byte-identical to main. Lost->right 8 (rule A 5: Oboes p1 twice, Violin p3
  twice, Viola p9; rule B 3: Oboes p1, Flutes p2 twice), right->wrong 0. Blue->plain: A three right on the page (Viola p1
  and Cello p5 by crop, plus the lost->right ones), B one right (Violin p5, in his bar), B ONE NOT RIGHT (the slash above).
  Litolff p7 Horn keeps its blue for pitch; only its length's blue went.
- JUDGED REPLAY, A and B only (`lane-report-AB/report.txt`, lines read by the manager): "LANDING CHECK: judged
  right->wrong 0, unwritten->wrong 0"; "BAR TRUTH CHECK: right->wrong 0, unwritten->wrong 0 (scored: litolff p2,4,6,8,9,10;
  brahms p4; NOT SEEN: litolff p3; brahms p1)". The Brahms p14 dot (rule C) is gone from it. The one "value right->gone" on
  pocket Litolff p6 Clarinet bar 167 is still there under A: rule A made two quarters in that bar eighths, right by his bar;
  the note that "went" is a wrong-pitch eighth that moved, in a bar he marked unread -- the closing agent's reading, from a
  page crop, NOT from a tile of the written file.
- CHECKED BY THE MANAGER: the five written files against main's (three differ, Brahms and Novello the same, sizes as
  reported); the two closing lines of the replay; the slash crop (a black slash across the stem under two hollow heads).
- DECISION (the manager's, under his 12-14 "land anything that is finished" and 12-23 "land the land and count the loss"):
  rule A `OMR_END_NOTE_KEEPS_ITS_BEAM` goes to landing ON; rule B goes back for one round -- a head it has guessed keeps its
  blue when the stem then gives it a value -- and lands after. C, H stay OFF; S waits on his answer.
- FOR THE LOSS LEDGER, by cause: a tremolo slash across a stem boxed as a notehead (Litolff p5 Violin; the 2.624 slash rule
  does not refuse it); the lane report's "neither arm reproduces the record" control (OFF 18 / ON 24 of 9,275) -- the tree
  moved since the 12-20 record.
- NOT VERIFIED: an A-only read (the landing's proof read takes it); why rule A's trace is on the flagged Viola eighth of p1
  (the result is right by the crop); the Brahms "words -3" in the replay (thought to be the word reader not repeating); the
  Litolff truth is carried, not approved.

## THE TRUTH PAGES READ AFRESH ON TODAY'S MAIN (ROADMAP 2.664, 18:36): 552 first losses, not 615 -- the saved gathers were hiding 63 marks that landed readers already read
- CAUSE (of the difference): the gathers of 12-21/22 held no rows of GATHER readers landed after them; re-reading them through
  today's later stages could not add what GATHER had never filed. PROCESS LESSON: a loss count is taken on a gather made after
  the last landed GATHER reader (ROADMAP 2.601's rule since this morning); the fresh gathers are now the ones every lane and
  probe reads from.
- WHAT WAS RUN (a Sonnet conductor, about five hours, tree 9cf6723b0, no tracked file changed): five gathers one at a time
  (full-size Litolff pp 0,1,3 / 0,2,5,9 / 0,7,8; Brahms pp 0,1,4 with the cell map its 12-22 record names; Novello pp 4,5,8),
  each then read through all five stages with every switch unset, LilyPond returned 0 on all five, then the ledger by cause
  with this morning's commands. Files: scratch `fresh-1225/` -- `<name>.gathered.json`, `<name>.main.*`, `ledger/`,
  `side_by_side.txt`, `counts.txt`, `status.txt`.
- TOTALS, first losses + hanging, this morning -> fresh: Litolff 433 + 218 -> 377 + 203; Brahms 182 + 75 -> 175 + 66. Both
  publishers: 615 + 293 -> 552 + 269.
- WHAT MOVED (Litolff | Brahms, first + hanging): slash 26 -> 9 | 1; sf with the s not read 18 -> 8 | 3 -> 1; dynamic letters
  miscounted 18 -> 12 | 5 -> 3; head placed a line or space off 61+40 -> 51+31 | 5+17 -> 4+15; extra note 23+11 -> 18+11;
  head not written, other refusal or never boxed 20+31 -> 19+30 | 4+9 -> 2+3; accidental not carried through a tie 5+13 -> 4+8.
  UNCHANGED: ties 52 | 18; slurs 47 -> 46 | 26 -> 28; note length 26+35 -> 25+36 | 9+24; rests; words; staccato; signs read as
  another sign or never read; hairpins 2 | 18 -> 17.
- SPOT CHECKS (the conductor's): Litolff Trumpet bar 252 and Oboe bar 289 are now written plain G5 halves (blue A5 and Ab5 in
  the stale read); blue dynamics on Litolff pp 1,3: 7 where the stale file had none (lane 2.644's reader).
- CHECKED BY THE MANAGER: the five gathers and five written files exist with the sizes reported; `ledger/table.txt` closes on
  "fs 377 203 / bra 175 66"; the two ledger files hold 574 and 241 rows, 377 and 175 of them first losses; dynamic rows 35 and
  28 (the dynamics study's count), tie rows 92 and 24, slur rows 66 and 34.
- NOT VERIFIED: no lost bar looked at on the page; his judged answers were not replayed on the fresh reads; the Litolff truth
  is carried, not approved; the fresh written files are traced exports, so small count differences against the untraced
  files can come from that.

## THE LEDGER-LINE STUDY, ROUND 2 (ROADMAP 2.662, 18:43): last round's rule fails on the real path; a gentler one reads 14 and changes no right note; counting the lines first is not yet good enough to throw a box out
- CAUSE (the study's): whether a note off the staff stands ON a ledger line or rests on one is decided today by the few pixels
  of the line's free end beside the note -- 2 to 5 pixels on the Litolff plate, and none at all beside a close note, an
  accidental or a tie. Every rule tried this round sits on that same nub; one pixel of cut-off separates a rule that changes 4
  right notes from one that changes 146. PROCESS LESSON: round 1's design (d) rested on a count made beside the path; run on
  the real path on every case it failed. A dry run is made on the reader's own path, every lost and every right case.
- The study in full: `ledger-line-study-round2-2026-12-25.md` beside this file (a read-only Fable agent, about five hours;
  nothing committed, its worktree clean; scripts in scratch `ledger-study/round2/`).
- DRY RUNS (the study's counts; base = today's main, where 9 of round 1's 66 lost notes are already read):

  | rule | pages | lost in base | reads | right in base | changes right | invents |
  |---|---|---|---|---|---|---|
  | (d) a line runs through a note only when it shows past the note on BOTH sides | full-size Litolff pp 1,2,3,5,7,8,9 | 57 | 12 | 3,644 | 3 | 0 |
  | (d) | Brahms pp 1,4 | 6 | 1 | 1,334 | 0 | 0 |
  | (d) | pocket Litolff p4 (his own bars) | 21 | 1 | 656 | 5 | 0 |
  | (d2) take a line away only when NEITHER side of the note shows it | all ten pages | 84 | 14 | 5,634 | 0 | 0 |

  (d2) was made from pp 1,3,7,8 and frozen before pp 2,5,9, Brahms and the pocket page were read -- it was defined after two of
  the four plates had been seen. It does not remove the cause. 56 of the 84 right notes the rule can touch pass it by under
  5 pixels (the study's own measure). Novello: 3 notes move under (d), 2 under (d2); all look right to the agent; nobody has
  judged a Novello note.
- THE SAME NOTE READ TWICE: both twins at his place in 6 of 25 pairs on main, 13 of 25 with either design; of the 12 still
  apart, 8 are chords of touching notes. The tie-tip boxes (Trumpet 251/252, Oboe 288/289) are already right on main.
- SEAN'S CHECK ("we should know if that hollow head is actually on a ledger line or not, and if it falls off of one, then the
  boxes is clearly wrong"), on a grid frozen before the unseen pages: the case he describes exists -- at Flutes bar 45 and Flute
  bar 288 a box lies between two hollow heads on neighbouring ledger lines, and with the box set aside the ink reads both notes
  at his places. AS A SWITCH it fails today: on the tuned Litolff pages 88 of 336 boxes fall off, 16 of them wrong boxes (9
  lost, 7 extra) and 53 right notes it would throw out; on pocket p4 7 fall off, all right notes; on pages with no truth 7 of
  112. WHY: the count of ledger lines stops short of the box's line in 105 of 270 columns, and boxes on right notes sit up to
  half a space off their heads. The grid where it disagreed with today's reading was right five times and wrong five (the
  staff's top line set too high on the small print; lines that barely show past a note missed; once the curve of a whole note
  taken for a ledger line); it is silent on a third to a half of the notes.
- HIS DESCRIPTION OF A HALF NOTE (a streak of black with white on either side only where a line runs through a hollow head):
  of 162 hollow heads showing that streak, 161 sit on a line; the other is Bassoon bar 89. Counted once, outside the pipeline,
  untuned, without chords or Novello. OURS: this reads line-or-space from INSIDE a hollow head, not from the line's free end
  -- the one measurement of the round that does not sit on the nub.
- STOPPED, nothing buildable: chords placed together (job 3b); a rule from one free end alone.
- WAITING FOR SEAN (truth questions, sheets exist): Violin bar 95; Bassoon bars 89-90 (on his own pocket page the ledger line
  runs through the middle of the hollow head, his bar says D4); Oboe bar 249.
- NOT VERIFIED (the study's list): the full-size Litolff truth is carried; the Brahms and pocket bases are not quite main (the
  first-ledger reader is silent on those saved gathers); the dry arms re-read only the far heads the rule could meet plus ten
  controls per plate; the five pocket notes (d) changes, the fallen-off boxes with nothing written, Viola bar 288 and Brahms
  Horn bar 78 were not looked at on the page. The manager has not re-run any of these counts.

## PROBE DA: A CURVE THAT LEAVES THE END OF A SYSTEM (ROADMAP 2.659, 18:55): his first convention is already built and ON; the ties are lost because the test read never loaded the next page
- CAUSE (the probe's, the code lines checked by the manager): these ties are not lost for want of a convention. The rule of his
  convention 1 is already ON in EXPORT -- `OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE` (ROADMAP 2.595 r4, landed 2026-12-20;
  `export.py:_edge_to_next_first_note`): a curve that leaves a system ends at the first note of the same staff on the next
  system, with or without a printed entrance; same line or space = a tie, otherwise the curve is drawn with its kind unread. It
  acts only when the next system is in the same read. 22 of the 23 ledger ties leave the last system of a page and the sample
  read holds no next page: refused at `partner_page_not_in_record` / `no_next_system`. The ledger names the binder's
  `system_edge` (ADJUDICATE), which is an abstention by design, not the refusal that loses them. PROCESS LESSON: before a
  ledger reason is taken as the first cause, read the downstream refusal counters in the read's `report.json`
  (`edge_to_first_note_*`); and neighbouring pages split across sample files hide a working rule.
- CHECKED BY THE MANAGER: the switch and both refusal words exist at the lines named; the fresh reads' own counters are
  f013 partner_page_not_in_record 7 + no_next_system 4, f0259 2, f078 2, br014 no_next_system 8, nov 1 + 1; edge ties written
  f013 1, br014 2. The probe's other counts were not re-run.
- "LOST ON ANY READ" AGAINST "LOST ONLY ON A SINGLE-PAGE READ" (the probe, from the one saved whole-movement written file of the
  full-size Litolff, 12-21, older code on the 12-20 gather): of Litolff's 15 -- 4 are right in the whole read (Cello & Bass bar
  48; Violin I, Violin II, Viola bar 112); 6 are lost on any read (Flutes D6 and F6, Oboes F5, Clarinets E4 at bar 48; Cello Eb3
  bar 112; Violin bar 157, which is inside one page); 5 cannot be told (their note was at the wrong pitch in the whole read).
  Brahms's 8 cannot be checked: no saved whole-movement written file is newer than 12-01.
- HIS TRUTH, curves leaving the last bar of a system: Brahms 16 ties and 5 slurs; Litolff (carried truth) 19 ties and 1 slur.
  Right in today's files: Brahms 5 ties, Litolff 2 ties.
- CONVENTION 2 (a lone curve leaving with no curve entering is a tie), the reader's own page-arc runs: lone curve leaving, none
  entering -- 5 places, all ties in his truth, 0 slurs. Lone curve leaving, a curve entering -- 3 ties and 1 slur. A slur
  leaving with NO curve entering (his counterexample): none on 20 places (15 on his pages, 5 more by the probe's look; Novello
  looked at coarsely). BUT the reader misses printed entrances (the probe's look): Brahms p1 system 2 Flute, Oboe, Bassoon;
  Litolff p2 Clarinets, Bassoons -- so "no curve entering" cannot rest on the reader alone today.
- CONVENTION 1: ties whose entrance is NOT printed exist (the probe's look: Litolff p2 Oboes and Horns, p5 Violin; Brahms p0->p1
  Violin II, where his own note says "the first 16th is tied in from bar 7"). Two curves stacked on one side (Brahms p4 Flute,
  Oboe, Clarinet, Bassoon): the nearer is the tie in his truth every time. BOUNDARY: two curves leaving on OPPOSITE sides of a
  two-note chord are BOTH ties, one per note (Litolff p1 bar 48 Flutes, Oboes, Clarinets, Bassoons, Horns; Brahms p1 bar 22
  Horn -- his own bars mark both notes tied). "Two arcs = a tie and a slur" holds only for curves stacked on the same side.
- NEVERS the probe found: never a curve filed on the neighbouring staff (one of the Flutes' "leaving" runs at bar 48 is the
  Oboes' upper tie, and the ledger names that run for Flutes D6); never across to a system that was not read; never
  convention 2 where the next system starts with a rest (Brahms p0 Horn in C) or on a chord where only one curve was traced.
- DRY RUN (reasoned on the records, not a patched export): both systems in the read -- convention 1 reads 0 new (already
  written), convention 2 at most 1 (Litolff p5 Violin D5, not verified); changes 0 right; invents 0. Next page not loaded --
  convention 2 cannot apply; convention 1's stacked case could mark the leaving note tied on Brahms p4 (up to 8, 6 first
  losses). NOT A LANE AS WORDED. The bigger thing is the test sample (ROADMAP 2.668 sets these arcs aside in the scorers).
- TO THE LOSS LEDGER, BY CAUSE: a curve filed on the neighbouring staff (Flutes/Oboes bar 48); the page reader misses a short
  printed entrance piece at the start of a system; a chord with two ties traced as one curve; the first note of the next
  system taken from a box's centre (`_head_x_centre`) in EXPORT -- his ruling belongs in ADJUDICATE (CLAUDE.md 6.6).
- NOT VERIFIED (the probe's list): why the whole read still loses 5 Litolff page-turn ties; the Brahms whole-read outcome;
  Litolff p5 Violin's EXPORT refusal; the Brahms p4 Viola stack; Novello in detail. Sheet for Sean (boundary cases, no
  counterexample): `out/print/questions-1225/curve_leaving_system_1.png`. Scratch `probe-DA/`.

## THE SCORERS SET ASIDE A TIE OR SLUR WHOSE OTHER END WAS NOT LOADED (ROADMAP 2.668, 19:07): built on branch `lane-2.668` (ae552181f), not landed; first losses 552 -> 528
- CAUSE (the lane's): the daytime reads load chosen pages; a tie of his that leaves the last system of a loaded page for a page
  the read never loaded can never be joined, and the scorers counted it as a lost tie. PROCESS LESSON: the lost ties were a
  property of the test, not of the reader; a scorer says which systems the read holds -- from the bars the written file itself
  holds -- before it counts anything against the reader.
- WHAT WAS BUILT (a Sonnet agent; scorers only, no pipeline code, no switch): `bar_truth.py` -- new `_last_cells`, `arc_edge`,
  `_leaving_ties`, `_aside_counts`, `other_end_line`; `score_file` files no tie item for a truth-tied note that leaves a system
  whose following system the file does not hold, and keeps it in `other_end_not_loaded`; `score_slurs` marks an unpaired start
  or stop as leaving or entering; the line "other end not loaded" prints even at 0 in `compare`, `score` and the lane report's
  BAR TRUTH CHECK. `loss_ledger.py` carries the count and files no row. One paragraph in `docs/measuring.md`. The ledger rows
  come from `bar_truth.score_file`, so one fix covers the bar comparison, the lane report and the loss ledger.
- HARDENED on the manager's read of the branch: the system's last bar is the further of his last answered bar and the file's
  own last bar there, so a truth cut short inside a system never sets a tie aside whose other end is loaded.
- TESTS (`test_bar_truth_2_668.py`, 11 tests on real staves cut from the fresh reads and his bars): Litolff p1 Flutes bar 48 set
  aside and bars 44-46 counted; the same ties counted once p2's bars are in the file; p3 Violin bar 112 set aside; p5 Violin
  bar 157 (both systems on one page) stays counted, and is set aside only when system 1 is cut from the file; Brahms p4 Flute
  bar 78 slur start and Violin bar 59 stops set aside; a slur to the next system of the same page stays an item. The lane says
  each failed on the unpatched scorer. One older test (`test_bar_truth_2_475`, a one-bar page) was given a second bar. The
  lane's lines: bar-truth, loss-ledger and lane-report tests 339 passed; `staged.check` TOTAL 253; docindex clean; whole fast
  tier NOT run. RUN BY THE MANAGER on the branch: the 2_668 file 11 passed.
- THE LEDGER ON THE FRESH READS, old -> new (the lane's run with patched copies, scratch `l2668/ledger/`; the table's closing
  lines read by the manager: "fs 363 202 / bra 165 66"):

  | | full-size Litolff | Brahms |
  |---|---|---|
  | tie first losses | 46 -> 32 | 17 -> 7 |
  | cause "tie not joined" | 52 -> 38 | 18 -> 8 |
  | slur first losses | 52 -> 52 | 29 -> 29 |
  | all first losses | 377 -> 363 | 175 -> 165 |
  | set aside: other end not loaded | 15 ties | 10 ties, 8 slurs |

  One hanging row moved (a tie hanging on an unwritten head, itself leaving the page); every other cause is identical. The
  export's own refusal counters (`edge_to_first_note_*`) count curves the reader traced and so do not equal these.
- NOT VERIFIED: no page looked at; "the following system is in the read" means the file holds bars there, so a system the
  reader failed whole would also be set aside (and counted in the line); the Litolff truth is carried.
- LANDS with the next ready lane, on one shared fast-tier run.

## THE NOTE-LENGTH FIXES, ROUND 2 OF THE SPECK-OF-WHITE RULE (ROADMAP 2.663, 19:12): a head the rule guessed stays blue when its stem gives it a length; clean, goes to landing
- CAUSE (the lane's): the blue was lost in EXPORT, at one line of `export.head_ink_guess_of`. `consequences.share_stem_value`
  writes the stem's value over rule B's guess; the reader that draws blue then saw the guess's chosen length no longer equal
  to the written one and dropped the guess. The guess was in the record all along. PROCESS LESSON: a rule that only changes
  colour is followed past the stage that files it, through every later rewrite of the same value.
- THE RULE, a musician's words: a note whose own head reading was a guess stays marked as a guess when its stem then gives it
  a length -- the stem supplies the value, it does not remove the doubt the head's own ink raised. NEVER a head no guess was
  filed on; NEVER a value changed; NEVER another rule's guess. Behind the same switch (`OMR_HAIR_OF_WHITE_IS_NOT_A_HALF`);
  new `export._stem_gave_a_guessed_head_its_length`; four tests on the real p5/p9 rows. Branch `lane-2.663-b` at 5f0991279
  (two files beyond the lane: `export.py`, `test_note_length_2_663.py` -- checked by the manager).
- THE DRY RUN'S WHOLE REACH: three heads on five records. (1) Litolff p5 Violin `glyph/5/1/8/11/2`, the tremolo slash boxed as
  a head: blue dotted half on main, PLAIN half in round 1, now a BLUE half. (2) p7 Horn `glyph/7/1/4/8/1`: colour unchanged
  (already blue for pitch), the guess note adds the length. (3) p9 `glyph/9/0/3/5/3`: two plainly black heads on one stem
  before a quarter rest (the manager looked at the zoom crop: black, a quarter); it is written a half because a second box on
  the same ink (`5/4`) reads hollow and the stem shares that; the wrong half is now flagged blue for length, where main and
  round 1 wrote it plain. p5 Violin `11/3` (a clean open half, right in his bar) stays plain.
- PAGE READS against round 1's A+B arm (the lane's; sizes read by the manager): f013 698,267 the same; f0259 864,323 ->
  865,222 (the slash and p9 `5/3`); f078 561,697 -> 562,048 (the Horn guess note); Brahms 822,628 and Novello 346,840 equal to
  main. Unset arm on f0259 byte-identical to main (867,716). No value moved, no bar re-voiced.
- JUDGED REPLAY, A and B on (`l2663/r2/lane-report/report.txt`, lines read by the manager): "LANDING CHECK: judged right->wrong
  0, unwritten->wrong 0"; "BAR TRUTH CHECK: right->wrong 0, unwritten->wrong 0 (scored: litolff p2,4,6,8,9,10; brahms p4; NOT
  SEEN: litolff p3; brahms p1)". The one "value right->gone 1" is rule A's pocket Clarinet bar 167, as filed before. The
  lane's lines: symbol tests 1017 passed unset and with A and B on; `staged.check` 253; whole fast tier NOT run.
- TO THE LOSS LEDGER BY CAUSE: a tremolo slash boxed as a notehead is still written as a note (now blue); a second box on the
  same ink read hollow makes a stem of two black quarters a half, and the stem rewrites the plain black mate with no flag
  (Litolff p9 `9/0/3/5/4`, `5/0`).
- NOT VERIFIED: whether the Horn `8/1` box is a real third head; the p9 second-box reading is from one crop; carried truth.

## FRESH ANGLES ON ACCIDENTALS, TIES AND SLURS (ROADMAP 2.666, 19:25): twelve untried angles each, six that serve all three, and what every earlier try had in common
- A read-only Fable study on Sean's word (DECISIONS 2026-12-25 18:28). NOTHING HERE IS PROVEN: every count is from the fresh
  ledger (2.664) joined to the bar truth by the study's own scripts (`fresh-angles/irr*.py` in scratch), never checked on the
  print, the Litolff truth carried; the manager has re-run none of them. The study in full:
  `fresh-angles-accidentals-ties-slurs-2026-12-25.md` beside this file (Part 1 every distinct try; Part 2 irregularities; Part
  3 the angles, each with idea, why different, where to start, its never and its counted reach; a ranking; twelve places where
  rulings, or a ruling and the code, do not agree).
- THE SHARED ASSUMPTION OF EVERY EARLIER TRY (the study's): ACCIDENTALS -- a sign is settled by its own ink, on its own staff,
  alone, one sign at a time, answered once and early. TIES -- the tie is something the curve tells us about two heads we
  already trust, decided last, after a trace, two bindings and two pitches all have to be right; finding the curve is nearly
  solved (6 of 231 never seen). SLURS -- a slur is two tips each looking for the nearest head, with no definition of its own
  beyond "the curve that is not a tie".
- THREE IRREGULARITIES: (1) THE STAVES AGREE WITH EACH OTHER AND NOBODY ASKS THEM -- 26 of the 36 Litolff notes first lost by
  their sign have his sign written right on another staff at that moment (Brahms 4 of 4), while among right notes another
  staff disagrees 3 times in 1,412 (Litolff) and 0 in 679 (Brahms); across a Litolff barline a same-pitch pair is tied 449 to
  59 when another staff ties there and 36 to 276 when none does; 11 of 15 Brahms slurs lost for their own cause have a twin
  read right on another staff (Litolff 12 of 35). (2) A HELD TWO-NOTE CHORD IS TIED ON BOTH NOTES OR ON NEITHER -- 0
  exceptions in 464 chords on his pages, and 36 of the 44 Litolff ties lost for their own cause stand on such chords. (3)
  HALF THE ANSWERS ARE ALREADY ON THE TABLE -- on 17 of the 36 lost Litolff signs his sign is one of the candidates our file
  carries on the blue note; of 39 lost slurs drawn as a blue kind-open curve, 23 already stand on exactly his two notes.
- THE STUDY'S PICKS (a judgement): first X1 "the column of staves" (read the system as columns of moments; a staff's doubt is
  settled by what the others show at that moment; only ever chooses among candidates on a mark already blue or kind-open);
  second X2 "the same figure again" (a right twin within two bars on the same staff: signs 16 of 36, ties 17 of 29, slurs 21
  of 35 on Litolff). Per mark: accidentals A1 ask the other staves (with A11 the clarinet in sounding pitch), A5 the legal
  table, A3 the same figure a bar later; ties T3 both or neither, T1 start from the two notes, T4 ties come in choirs; slurs
  S1 name it last, S4 the twin slur on another staff, S2 a slur is a chain of bridged gaps. Least sure: A9, T12, S12.
- NEEDS SEAN'S WORD BEFORE ANY LANE (the study lists twelve; the main ones): "Leave it plain" / "Not always" (2.486) against
  using the other staves, even only on notes already blue; "Where two notes are about equally close, we don't choose"
  (11-15) against a second witness choosing in blue; his 12-25 limit on when a curve is known to be a tie, against the choir
  as a further way; "same pitch is never a slur" (10-09) against dotted repeated notes under a curve; no pocket-size scores
  against a second printing used only as a witness. CONVENTIONS ASSUMED, NOT CONFIRMED: both or neither (T3); a sign never
  repeats the key (A5); the layout of a chord's sign column (A6).
- THE STUDY'S OWN CAVEATS: Part 1 rests on two helper sweeps not re-checked line by line; the curve sweep left about 20 older
  sources unopened, so an "untried" claim may be wrong there; slur starts and stops paired approximately (9 rows unmatched);
  Clarinet bar 221 is the one clarinet note of 379 that disagrees with the other staves -- a likely truth slip, not looked at.
- The end of a system was left to Probe DA (above); T2, T4 and X1 say where they would build on it.
