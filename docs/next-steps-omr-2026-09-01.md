> **HISTORICAL (banner added 2026-12-24, ROADMAP 2.647).** Written as a session handoff or next-steps note around the date in its name and not kept up since. Where it says "start here" or "read this first", do not: where things stand is `ROADMAP.md`, and `docs/find-an-answer.md` says where to find anything. The text below is unchanged.

# Where the OMR work stands — 2026-09-01

Successor to `next-steps-omr-2026-08-29.md`. The change since then is that
**accuracy is measurable against an outside standard**, and the first four things
that measurement pointed at have been fixed.

## The number, and how to reproduce it

```bash
python3 -m tools.omr.omr_ned --bootstrap                 # once
python3 -m tools.omr.training.orchestral_eval --omr-ned
```

The current figure — pooled, per-work, and the opening baseline — lives in
**one place**, [CLAUDE.md](../CLAUDE.md)'s OMR-NED section, and is deliberately
not restated here: this doc was one of the three copies the `a271b1e` merge
silently left stale, because only the copy that CONFLICTED was resolved with a
fresh measurement (`ae7c259`). Lower is better; it is the metric OMR papers
report (*Sheet Music Benchmark*, ISMIR 2025). Full reading in
`benchmarks/omr-ned-2026-08/FINDINGS.md`.

**Read it next to note recall, not instead of it.** It scores recognition AND
export together, and the engraved benchmark says nothing about scan robustness.

## What the metric found, and the pattern in it

| fix | pooled | commit |
|---|--:|---|
| beams never exported | 0.3164 → 0.3045 | `d272ac3` |
| staff window fitted onto a beam | 0.3045 → 0.2716 | `f2e1991` |
| augmentation dots counted twice | 0.2716 → 0.2624 | `52ba215` |
| dynamics never exported | 0.2624 → 0.2595 | `89277a2` |
| tuplets detected and never consumed | 0.2595 → 0.2489 | `d5079d5` |
| a staff line RUNS (two windows in five did not) | 0.2489 → 0.2449 | `9276122` |
| ledger notes awarded by distance, not evidence | 0.2449 → 0.2263 | `81446a0` |
| slurs cut in two by the barline | 0.2263 → 0.2209 | `bae93b1` |
| the crop's own edge read as noteheads | 0.2209 → 0.2137 | `77f796e` |
| a dot measured against its own bounding box | 0.2137 → 0.1917 | `b445e66` |
| a YOLO beam box bounds the stack, not a stroke | 0.1917 → 0.1861 | `cf559ca` |
| a stem capped at 6 staff spaces | 0.1861 → 0.1601 | `50a3920` |
| a beam bar counted from its neighbour's ink | 0.1601 → 0.1506 | `c62b372` |
| a chord's members given opposite stem directions | 0.1506 → 0.1505 | `de99318` |
| ink across the whole bar read as a beam | 0.1505 → 0.1436 | `e4ff44b` |
| a chord written top-down | 0.1436 → 0.1439 | `b8ccc89` |

⚠️ **These rows do not chain into the current figure, and two landings are
missing from them.** Each is measured on the base that was current when the fix
shipped, and main moved under most of them. `120de2a` (ledger ladders) and
`0c85468` followed `b8ccc89` and compose with it to **0.1364 / 966 edits**,
measured on the merge itself — better than either arm alone. Read the headline
figure in CLAUDE.md's OMR-NED section, which is always the one measured ON
main; treat this table as a record of what each fix was worth where it landed.

⚠️ **Pre-fixture-fix: every row above also carries a ~105-edit floor the
current figure does not.** Until 2026-09-02 the Beethoven fixture's render
dropped the truth's 22 fermatas-over-rests (`musicxml2ly` does that), and
musicdiff charged each rest-only bar whole — ≈0.014 pooled that a perfect
reader was charged too. The render was completed on 2026-09-02 (option (a) of
the two in §3 below), so figures from that date on are measured against a page
that finally carries everything the truth claims. The rows stay quoted as
measured — history is not rewritten — they are just not comparable across that
line without adding the floor back in.

**Five of the first eight were EXPORT bugs on data the pipeline had already
computed correctly.** Beams detected and dropped, dots detected and counted twice,
dynamics detected and dropped, tuplet markers sitting unread in the JSON, slur
arcs detected and never rejoined. None was visible to any metric this repo had
before — note recall called the Beethoven page perfect (1.000) throughout.

The lesson worth carrying: when a category is large, check whether the signal
exists upstream before assuming it needs better detection. `grep -c beam
tools/omr/export.py` returned 0 while `beam_levels` sat on 271 noteheads.

## Ranked next steps

### 1. Attribute `wrong note` — DONE 2026-09-01, and the answer is SYSTEMATIC

`benchmarks/omr-ned-2026-08/WRONG_NOTE_ATTRIBUTION_2026-09-01.md`. The part of
the budget that disagrees in no pattern at all is **59 edits, 3.3%**; nothing in
it argues for detector work. Two things this step corrected on its way:
`wrong note` is `noteins`/`notedel` and NOT wrong pitches (`wrong pitch` is a
separate musicdiff category and is zero here), and aligning on pitch names — the
method in `BRAHMS_ATTRIBUTION_2026-09-01.md` — cannot see a uniformly transposed
part at all.

What it found, ranked, replaces the rest of this list at the top:

- ~~**Tuplets detected and never consumed**~~ — **DONE**, pooled
  0.2595 → **0.2489**, Mahler 0.0826 → **0.0455** (154 → 86 edits), Beethoven
  and Brahms unchanged to the edit, phase-1 layout unchanged, authored fixtures
  identical. The fifth instance of the beams/dots/dynamics shape, and it was
  export-and-resolution again: the detections were in the JSON and nothing read
  them. See the FIXED section of the attribution report.
- ~~**Brahms Violin 1's staff window is two spaces high**~~ — **DONE**, pooled
  0.2489 → **0.2449**, Brahms recall 0.800 → 0.824. Coverage went in beside
  thickness as a second signal and found **five more misfitted windows** across
  bolero and beet5-p2 that nobody had seen. Net was −28 rather than −86 because
  it uncovered the next item.
- ~~**Cross-staff attribution of ledger notes**~~ — **DONE**, pooled
  0.2449 → **0.2263**, Brahms recall 0.824 → **0.909**. Distance to the nearer
  band is not how a note is read; the ledger LADDER (evidence about the glyph)
  and the instrument's written RANGE (evidence about the part) now decide, with
  distance as the tie-break. The cell pad also had to grow — but only where
  there is unambiguously room, since cell height moves detections.
- ~~**The bassoon pair Beethoven still gets wrong.**~~ — **DONE**, pooled
  0.1506 → **0.1431**, Beethoven note row **81/81, recall 1.000, precision
  1.000**. NOT verdict ordering, which this entry guessed: the contested C4
  sits ON the first ledger, `int(distance/spacing)` read 0.994 spacings as
  needing zero rungs, and the ghost's "better" broken ladder was scored off
  the C4's own ledger line. Fixed by `_LEDGER_RUNG_EXPECTED_SLACK` (a note on
  a ledger needs that rung) plus completeness-only ladder verdicts (two
  broken ladders fall through to range, then distance). See
  `benchmarks/omr-ned-2026-08/LADDER_EVIDENCE_2026-09-01.md`.
- ~~**A spurious whole note on Beethoven's Flute 1 m1**~~ — **DONE**, same
  session: it is the descender bowl of the 'g' in "Allegro con brio", and it
  had three siblings on Brahms (a "legato" bowl, a key-sig flat's bowl, a
  bare ledger line). `_drop_unladdered_noteheads`: outside the staff, at
  least one rung expected, none found, confidence under 0.65 — fakes run
  0.45-0.53 against 0.76+ for every real outside-staff notehead. Brahms
  `wrong note` 313 → 275; Mahler and the authored fixtures unchanged.
- ~~**Seven spurious whole noteheads**~~ — **DONE**, pooled 0.2209 → **0.2137**,
  Brahms 1256 → **1201 edits**, Beethoven and Mahler unchanged to the edit,
  authored fixtures untouched because the rule never fires on them. (It was
  worth 99 edits when first measured; the ledger fix landed in between and took
  some of the same damage a different way.)
  Not a header misread, which is what the attribution report had guessed from
  three of the seven landing in bar 1: they are ink from the staff next door
  that the cell crop sliced, and a wide flat sliver is the shape of a hollow
  notehead. Two of them are the bowl of the **g** in *legato*. A notehead is a
  staff space tall and these are 0.29-0.56, against 0.77-0.99 for the notes a
  crop merely grazes — `transcribe._drop_clipped_notehead_fragments`, measured
  by `benchmarks/omr-ned-2026-08/probe_edge_fragments.py`.
- **Cross-staff attribution of ledger notes — NEW, and now the top item.** With
  Violin 1 placed correctly its highest notes (`A6`, `B♭6`) sit in the gap
  ABOVE its own cell and INSIDE the Timpani's, and export as `A♭1`/`B♭1` on a
  timpani: +59 edits on that part. `_dedupe_cross_staff_detections` awards a
  contested glyph to the nearer five-line band, and LilyPond opened that gap
  *for* those notes, so nearness is the wrong rule. Raising
  `PAD_ABOVE_STAFF_LINES` does not fix it — the note then lands in both cells
  and the same distance rule still picks the timpani. Needs the ledger lines
  (299 detected on that page) or the stem.
  **Carry this into that work: C Horn 2 needs BOTH halves and neither alone.**
  Its 7 bars (50 edits) are dropped because its `C3` — treble clef, 4.5 spaces
  below the bottom line — begins four pixels past its own cell, so the crop
  holds its ledger lines and not the note. Attribution can only choose between
  cells that hold a glyph, and today no cell holds this one. Growing the crop
  first was measured and REJECTED on its own: at pad 5 Brahms goes 0.3420 →
  **0.3732** (+128 edits), C Horn 2 is still empty, Eb Horn 3 gains the note in
  all seven bars, and page-wide dedupe removals go 135 → 390. Full geometry in
  the attribution report's DIAGNOSED section.
- ~~**Beam level ±1 and lost dots**~~ — **DONE**, pooled 0.2137 → **0.1861**,
  Brahms 1201 → **1008 edits** and its duration rate 0.889 → **0.931**,
  Beethoven and Mahler unchanged to the edit. The biggest single step the metric
  has produced, and **neither half needed the meter.** This entry proposed
  widening `_reconcile_measure_to_meter` to move a dot as well as a beam; that
  turned out to be the wrong lever twice over. Both faults were signals already
  on the page, discarded by a threshold written in the wrong unit:
  - a dot was measured against **its own bounding box** (`max(dot.height,12)*1.2`)
    rather than the staff space, so the on-a-line case — where engraving puts
    the dot half a space up — landed on the threshold and went either way. 30 of
    120 detected dots never reached a note. The window also has to be
    ASYMMETRIC, or a double stop's lower dot ties between the two noteheads and
    double-dots the upper one.
  - a **YOLO beam box bounds the whole stack**, not one stroke, so unioning it
    with the classical-CV beams put a centre in the GAP between two levels and
    welded them into one. The docstring had said "replace" since Phase 4f while
    the code said "union"; the truth is neither — CV wins where it speaks, YOLO
    covers where it is silent.
  Full reading in the FIXED section of the attribution report.
- ~~**The missing stems, and the beam bar beside them**~~ — **DONE**, pooled
  0.1861 → **0.1506**, Brahms 1008 → **761 edits**, duration rate 0.931 →
  **0.968**, `exact` measures 67% → **76%**, Beethoven and Mahler unchanged to
  the edit. This entry called the residue detector work, and it was — but
  `line_detection`, not the model, and two more constants that did not mean what
  they said:
  - **a stem was capped at 6.0 staff spaces.** A note beamed to notes far below
    it carries a longer one, so the notes furthest from their beam were
    un-stemmed, and the same distance put the beam beyond the 5.5-space fallback
    — the note lost every level it had. 8746 candidates over 13 pages of 8
    editions put the music population's end at 8 spaces and a second population
    (barlines, brackets) from 10 to the height of the cell; the constant sits on
    the 11× cliff between them, and the sweep agrees (7.0 and 8.0 tie, 9.0 costs
    6 edits and buys one barline).
  - **a beam bar was counted from its neighbour's ink.** `_stacked_bar_count`
    sampled the opened image inside the component's box rather than the label
    mask, and a sloped bar's box reaches over the bar beside it. The LilyPond
    beam ground truth was one over and is now exact.
- ~~**The Viola's double stops**~~ — **DONE**, pooled 0.1506 → **0.1439**,
  Brahms 761 → 713 edits, its note recall 0.923 → **0.950**, duration rate
  0.968 → **0.992**, `exact` measures 76% → **84.4%** and pooled wrong
  durations 18 → **8**. Beethoven and Mahler unchanged to the edit throughout.
  Three separate faults, and the `order` class was a symptom of none of them:
  - **a chord's members were given opposite stem directions.** A double stop is
    two noteheads on ONE stem, and `_stem_direction` compared each notehead's
    centre to the stem's midpoint independently — so for any interval wider
    than the stem is long, the same stem was above the lower note and below the
    upper one. `voicing` then correctly read the disagreement as divisi and
    split the chord into two voices. Direction is decided once per stem now.
  - **ink across the whole bar was read as a beam.** YOLO beams get none of the
    CV detector's "two stems must end here" test and are used wherever CV is
    silent — which is where that test refused something. A 19.6 × 0.33-space
    detection spanning an entire cell halved every duration in Viola bar 2.
  - **a chord was written top-down.** Both exporters emit `noteheads` in order
    and MusicXML takes a chord's first note as its representative, so the order
    is not cosmetic. Sorted bottom-up, as the music and every truth file are.
  ⚠️ **The last of the three makes OMR-NED two edits WORSE and is still right.**
  musicdiff sorts a chord's pitches before comparing, so it is indifferent to
  the convention by construction, while 17 more notes match and 46 leave the
  `order` class. It is the clearest case yet for this file's own advice to read
  the metric next to note recall rather than instead of it.
  The residue is 8 wrong durations: 3 are Mahler's fifth triplet group, which
  carries no marker at any confidence, and the rest are scattered.
  ⚠️ **A green ground truth is not evidence when the case is outside what it
  engraves.** `benchmarks/omr-phase4-lines` is unchanged at every stem cap tried
  because its music has no long stems.

### 2. ~~Slurs that can span measures~~ — DONE 2026-09-01

**Pooled 0.2263 → 0.2209**, Brahms 0.3302 → **0.3185**, `wrong slur` 81 → 61,
edits 1584 → 1563. Measured on top of the ledger fix, not before it — the
earlier 0.2449 → 0.2394 reading was taken on the pre-ledger base and is
superseded. `benchmarks/omr-ned-2026-08/SLURS_2026-09-01.md`.

**The event model needed nothing.** A MusicXML slur may already open in one
measure and close in another, and LilyPond's `(` `)` never cared about barlines;
both need only a number meaning the same thing at both ends. What was
per-measure was the PAIRING, not the model — so it moved to the staff, in page
pixels, the same move `transcribe._pair_ties_in_staff` makes for ties.

Three things this step is worth carrying:

- **The merge alone was an ARTIFACT.** On the pre-ledger base it moved pooled
  0.2449 → 0.2436 while edits went UP (1715 → 1724) and `wrong slur` got worse
  (77 → 86): 74 new predicted symbols diluted a 9-edit loss, because the
  denominator sums both sides. Always read the edit count beside the ratio.
- **What made it real was padding the arc box** — a slur is drawn BETWEEN its
  noteheads, so its ink stops inside both outer centres and an unpadded x-test
  drops the outer note at each end. Same correction `rhythm._beamed_groups`
  makes to a beam box. The Contrabass went from `n1 -> n4` in every bar to 7/7
  exact against a truth of `n0 -> n5`.
- **A slur-stripped truth scores 0.2171**, so all 82 Brahms slurs are worth 82
  edits and a perfect reader lands near 0.2121. This took ~38% of that — the
  same fraction the pre-ledger measurement gave, which is some evidence the two
  fixes are independent. The residue is NOT slur work: the Cello's remaining
  errors have the right note indices and the wrong pitches.
- ~~**Slurs across a SYSTEM break**~~ — **DONE**, and it needed a FIXTURE before
  it needed a fix: every excerpt in this repo is one system, so the case was
  invisible rather than rare. `e2e_fixtures.build_systems` is the first
  multi-system fixture. 0.2416 → **0.2381** on it, orchestral byte-identical.
  Two lessons in `SYSTEM_BREAK_SLURS_2026-09-01.md` worth more than the fix: a
  fixture without a `StaffGroup` is read as one-staff systems and silently tests
  nothing, and slurring every barline made the bars stop summing to four (arcs
  read as beams), which the metric charged to the SLUR because musicdiff prices a
  slur by the duration it spans.

### 2b. ~~Accidentals — the printed glyph~~ — DONE 2026-09-02

Pooled **0.1342 → 0.1242**, 952 → 889 edits, `wrong accidental` **64 → 0**.
Brahms 0.1709 → 0.1556, Mahler 0.0455 → 0.0395; Beethoven unchanged, its truth
carrying none. Ours now matches the truth exactly, 54 against 54 and 11 against
11.

The seventh detected-and-never-exported signal, and the one that hid longest,
because it was not merely detected: `_pair_accidentals_to_noteheads` pairs each
accidental to its notehead and the alteration is folded into the PITCH — then
the fact that a glyph was drawn is discarded. MusicXML separates `<alter>`
(what sounds) from `<accidental>` (what was printed); we emitted only the first.
Every edit looked like `pred [A5]4* | truth [A5natural]4*`: the pitch agreeing
and the printed sign missing.

**How it was found is the transferable part.** The obvious proactive check —
"which detector classes does nothing downstream mention?" — calls this one
CONSUMED, because it is. The question that finds it is *does everything the
truth would show survive into our output?*, answered with `grep -c` on element
names. Six of the seven were found forensically, by opening a metric bucket
after it grew; this one was found in a few greps before anyone looked at its
bucket.

### 3. ~~The `entire measure` bucket~~ — OPENED 2026-09-01, and it is the FIXTURE

This entry said: do not target it directly, open the op list, and fix whatever
it is amplifying. Done, and the answer is that most of what it amplifies is not
in the pipeline.

The bucket had already fallen 406 → 130 as its causes were fixed elsewhere,
which is the entry's own point about amplification holding. Of the 130:

| | edits | what it is |
|---|--:|---|
| Beethoven whole-bar | **105** | fermatas the fixture's render never drew |
| Mahler | 18 | whole-vs-half rest in bars that are otherwise empty |
| Brahms | 7 | one tied C4 in the Horn, an alignment artifact |

**The 105 is unreachable by construction.** The Beethoven truth carries 36
fermatas, 22 of them over rests; `musicxml2ly` drops every fermata that sits on
a rest, so the rendered page carries 14. Those 22 bars hold nothing but a rest,
so the fermata is the only thing distinguishing them, and musicdiff charges a
whole-bar delete plus a whole-bar insert for each. **A perfect reader is charged
them too.** `orchestral_eval` now says so on every run, and the finding is
written up in the attribution report.

~~Not fixed: making the render complete, or the truth smaller, both change every
historical number in this repository, and that is a decision for Sean rather
than a side effect of a benchmark run.~~ **Decided and fixed 2026-09-02
(`3f447f7`): the render was COMPLETED — option (a) — rather than the truth
shrunk.** The truth is what the work IS: those fermatas are printed in every
real edition of Beethoven 5, and stripping them would also have forked the
fixture's truth away from the Gradus reference it is cut from. The workaround
stayed proportionate — LilyPond ≥ 2.22 takes `\fermata` on a multi-measure
rest directly, so `_restore_rest_fermatas` splits the generated `R2*8` runs at
the truth's fermata bars, anchored on musicxml2ly's own `| % n` bar comments
and refusing to guess when anything disagrees.

Measured on the completed fixture: pooled **0.1342 → 0.1200** (952 → 854
edits), Beethoven **0.1519 → 0.0727** (191 → 93), Mahler and Brahms unchanged
to the edit. The reader reads **21 of the 22** restored fermatas — the one it
misses is now a legitimate charge, not a floor — and Beethoven's dominant
error moves from `entire measure insert/delete` to `wrong flag/beam`. The
pooled `entire measure` bucket falls 130 → **30**. Every pre-2026-09-02 figure
carries the old floor; see the discontinuity note under the fix table above.

On the merge with the printed-accidentals fix (`b3ef9ac`) the two compose
EXACTLY — default **0.1101 / 791**, `--direction-text` **0.0883 / 647** —
Beethoven identical to the fermata side's 93 edits, Mahler and Brahms
identical to the accidentals side's 75 and 623. Both configurations
re-recorded on the merge; the headline block in CLAUDE.md is the current
statement.

What WAS real here: `fermataAbove` had been detected all along at 0.90-0.95 and
never exported — the sixth instance of that shape — worth pooled 0.1364 →
**0.1342**, Beethoven 205 → **191**, exactly 14 edits, one per fermata that is
actually on the page. The detector reads 14 of 14.

### 4. ~~Text expressions and tempo marks~~ — DONE 2026-09-01

Pooled **0.1364 -> 0.1138** on `dc74488`, 966 -> 822 edits, `wrong direction`
151 -> **7**, and every other category unchanged to the edit. The reader's own
contribution has been -144 edits on every tree since the dot fix, while the
baseline under it fell from 0.1861 to 0.1364 — the layer's number stopped moving
and its SHARE of the budget climbed, 8.8% when this began to 15.6% now. Every direction on
the benchmark is now read exactly and placed on the correct beat; the 7 are
Mahler's `molto` (never proposed — printed against the staff below it) and the
`[` / `]` the lexicon refuses because they are not words. `tools/omr/direction_text.py`,
behind `--direction-text` (ON by default since 2026-09-02 — see 4b; needs
`.venv-surya` or Tesseract). Full reading in
`benchmarks/omr-direction-text-2026-09/FINDINGS.md`.

It was a genuinely different kind of work, as this entry said — no detections to
consume, and the detector deliberately untouched. What it reads text WITH is the
subtraction: every detection is erased from the page's ink, the curves are
refused by fill ratio, and what is left is OCRed by the Surya rung already here
for margin labels and gated on a lexicon of musical terms.

**All 14 Brahms directions and Beethoven's one were read exactly right, zero
false positives.** The remaining 61 is 54 edits of three correctly-read words
attached one beat out, plus Mahler's `molto` (never proposed — printed against
the staff below it on a 38-staff page) and `[` / `]` (not words).

Three things it settled, all in FINDINGS:

- **No distance separates a tempo mark from a title.** Mahler's title sits
  closer to its first staff than Beethoven's direction sits to that one. What
  separates them is alignment: a heading is centred on the PAGE, a direction is
  left-aligned to the music.
- **The detector reads the `p` of `espr.` as a dynamic `p`, correctly**, and
  subtracting it destroyed the word — on two staves, and only after the
  cross-staff fix changed which detections exist.
- **A mark on the wrong beat costs DOUBLE**, and the rule that places it went
  through a rejection that was itself wrong. Nearest-note scored worse on a
  POOLED comparison because a rest occupies x-space and nearness reaches
  backwards onto one — a correct mechanism, and the wrong conclusion: a rest is
  not a candidate at all. Excluding rests keeps what nearness buys and costs
  nothing. Worth 14 edits, and only visible once rules were compared MARK BY
  MARK (`score_placement_rules.py`, seconds per rule) instead of by pooled score.
- **Two of the three remaining misplaced words were not misplaced** — they sat
  on the correct note in a bar whose first note lost its augmentation dot. That
  diagnosis was right and is why nothing was papered over in the placement
  layer. The remedy proposed alongside it — widen `_reconcile_measure_to_meter`
  to move a dot — was **wrong**, and both bars were fixed without it by
  `ac5b3c3`, which found a dot measured against its own bounding box instead of
  the staff space. The printed dot had been on the page all along. Before
  proposing machinery to infer a missing signal, check whether the signal is
  already detected and being dropped.

### 4b. ~~OPEN DECISION — the `--direction-text` default~~ — DECIDED 2026-09-02: ON

**It is on by default.** `transcribe(read_direction_text=None)` reads
`OMR_DIRECTION_TEXT` (default `1`); `--no-direction-text` turns it off on both
CLIs. Full measurement in
[`benchmarks/omr-direction-text-2026-09/DEFAULT_2026-09-02.md`](../benchmarks/omr-direction-text-2026-09/DEFAULT_2026-09-02.md).

This entry framed the question as "does it help on scans?" and warned that a
scans-only default would switch it off where it was measured helping. That
warning was right and it turned out not to be the deciding question. Four things
decided it, and two of them contradicted what this entry assumed.

1. **Worth 144 edits**, and the figure is stable across trees — the same −144 on
   `bd88b32` (0.1101 → 0.0883) and on `7e0f8ec` (0.1066 → 0.0849). `wrong
   direction` is 19.7% of the pooled budget, the third-largest bucket.

2. **It is additive, and that was checked rather than assumed.** On all three
   engraved works every word placed reaches the file (1→1, 14→14, 0→0) and the
   export is identical outside its `<direction>` blocks. Same on four of five
   scan pages.

3. ⚠️ **THE COST OBJECTION IN THE CODE WAS MOSTLY NOT THIS FLAG'S.**
   `transcribe`'s comment justified the default with "~70 s to spawn llama.cpp
   and load a 650M GGUF". That load belongs to whoever asks for Surya FIRST, and
   on any page without a PDF text layer that is the margin-label reader — on by
   default since it shipped. Measured with the direction reader OFF, a scan page
   reports `label_tiers = {'text_layer': 0, 'surya': 12}`. What the flag actually
   adds is 0.5–0.8 s per candidate crop: 0.25–11.7 s per engraved work, 15.6–21.5 s
   on a dense scan page.

4. ⚠️ **AND THE FIRST COST MEASUREMENT WAS WRONG, IN THE DIRECTION THAT WOULD
   HAVE KILLED IT.** The five-page scan run reported +127% and one page at 606 s
   of OCR — ten minutes, which is not a default. It was contention: that run
   overlapped a benchmark eval and two controls. Re-measured in isolation the
   same page is **15.6 s and 17.5 s**, 11 accepted both times. The mechanism was
   checked too, and was absent — the page's longest REJECTED string is 14
   characters, so this was never the 1307-character Surya runaway that
   `SCAN_2026-09-01.md` documents. **Do not quote the +127%.**

**What did NOT decide it, and is worth separating out.** The same measurement
found that page 84 exports ~490 lines differently between two runs of the SAME
configuration — and that is the pre-existing non-determinism of the margin-label
readers, not this flag. See the entry in NOTES.md and
`NONDETERMINISM_2026-09-02.md`; it is a bigger open problem than this decision
was, and it is orthogonal to it.

Two things that follow from the flip and are easy to miss:

- `orchestral_eval --record` keys the record slot off `args.direction_text`, and
  `accuracy_record` publishes one slot as the headline. Flipping the flag
  without touching those would record into one and publish the other. The run
  constants are now named for the CONFIGURATION (`WITH_DIRECTION_TEXT`,
  `WITHOUT_DIRECTION_TEXT`) rather than for which is the default, because
  `DEFAULT_RUN` stopped naming the default the moment the flag moved.
- The headline now leads with the default configuration and states what a
  machine with no OCR rung gets beside it. Nothing about the degradation
  changed: `read_directions` still returns `[]` with `reason="no OCR rung
  available"`, which is tested.

### 5. Small and known

- Mahler regressed 0.0785 → 0.0826 when dynamics landed (8 edits on a 24-note
  excerpt). Outweighed by Beethoven's −30 but real.
- `gap_bridging_counts` does not implement its own docstring. Unresolved, and
  the prose is confident enough that someone will trust it.
- LEGATO 2 weights are not released; the watch entry in NOTES.md has the URLs,
  and `legato-1.5` is gated and needs Sean's access request.

## Do not spend time on these

Each is recorded with its measurement:

- **The system-break rule.** Five attempts, all rejected — `RULE_FIX_ATTEMPT_2026-08-31.md`.
  The ground truth is now 23 pages / 5 editions and it kills ideas in one run.
  Its three failures are one narrow case: systems printed so close their brackets
  nearly touch. LEGATO 2's segmenter is the lever, not a cleverer local signal.
- **Detector fine-tuning** on hand labels — seven documented collapses.
- **Synthetic augmentation** — disproven by a fair three-way test.
- **VLM transcription** — disproven twice here, and confirmed by LEGATO 2's own
  paper putting Gemini 3.1 Pro at 90-94 OMR-NED against Audiveris's 56-77.

## Environment

Two gitignored venvs, both bootstrapped on this machine:

```bash
python3 -m tools.omr.omr_ned --bootstrap            # musicdiff, Python >= 3.10
python3 -m tools.omr.staff_labels_surya --bootstrap  # surya-ocr
brew install llama.cpp                               # Surya's CPU backend
```

`OMR_SURYA_KEEP_ALIVE=1` is set in `~/.zshenv`; the resident server holds
~1.7 GB, and `--check` / `--stop` manage it. Both venvs self-disable when
absent, so a fresh clone degrades rather than breaks.
