# The rules, with their history

`CLAUDE.md` states each rule in one plain sentence. This page is the other half: the same rules at full length, with
Sean's words exactly as he gave them, the date, what he was answering, and the case that taught the rule. The numbers
match -- CLAUDE.md section 6 "Landing" is `6.9 Landing` here -- so a citation of "CLAUDE.md section 6" written before
2026-12-24 still finds its text.

**One home for each thing.** The RULE is the sentence in CLAUDE.md. The HISTORY of the rule -- quote, date, cause -- is
here. A page convention (what a mark is, where it stands) is in `docs/page-facts.md`; a ruling is a line in
`docs/DECISIONS.md`; a measurement is in a benchmark `FINDINGS.md`. Nothing below is a measurement.

**To add or change a rule:** the DECISIONS line first; one plain sentence in CLAUDE.md (a test holds that file to its
word budget, `tools/omr/tests/test_docindex_2_647.py`); the quote, the date and what it answered under the matching
heading here. The same test fails when CLAUDE.md points at a heading that is not here, or a heading here is pointed at
by nothing.

Sections 2 to 7 below are CLAUDE.md as it stood on 2026-12-24 (commit e045f7c42), word for word; only the `###`
headings were added. `docs/claude-md-migration-2026-12-24.md` maps every paragraph. Sections 1 and 8 of CLAUDE.md
(what the product is; where everything lives) carry no history and stay whole in CLAUDE.md.

## 2. The ten rules


### 2.1 Brief from the tree

1. **Brief from the tree, not from a document.** `git log --all -S <thing>`,
   `ls benchmarks/`, `python3 -m tools.omr.staged.check` before the first
   line. A withdrawn investigation changes no code; open the benchmark
   directory named after the thing.
### 2.2 Say which path

2. **Say which path.** Every claim about a mechanism names LEGACY or STAGED.
### 2.3 Ask first; find the cause

3. **Ask first.** How would a human read this off the page, and which
   engraving convention governs it. One line to Sean before code. If nobody
   can be asked, write `CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT
   CONFIRMED` at the top and proceed.
   **Find the cause, not just a fix** (Sean, 2026-10-21): every lane asks
   first *why is this, and what does it teach us about our process?* -- a
   clean mark we read well elsewhere and fail on here has a cause upstream;
   find it and measure it before building a fix downstream. Every lane
   report opens with the cause and the process lesson.
### 2.4 One objective, three measures

4. **One objective, three measures.** Report against the acceptance set
   (`docs/measuring.md`). Anything a lane measures internally is a control.
   **A lane reports exactly three things** (Sean, 2026-10-21, `docs/measuring.md`
   §0): what changed in the exported file (gained/lost by kind, one line per
   plate, from the one shared command -- no lane-built tables); Sean's 12
   blind tiles on those changes; and how many of his judged answers went
   right->wrong (must be 0). **Tiles go to Sean only for a real question**
   (Sean, 2026-11-17: *"Only give tiles if you have real questions about
   things... As we get closer to dialing things in it is becoming less
   necessary"*): a convention we do not have, a change our own judged marks
   and labelled pages cannot settle, or a result that surprises us. A lane
   whose change is settled by his existing answers and the labelled page
   reports the first and third measure and says no question arose. On the frozen page sample, in minutes; the
   whole movement is the overnight's job.
### 2.5 Reach before accuracy, print before default

5. **Reach before accuracy, and print before default.** No default flips on
   agreement with our own reading. A crop is cheaper than a lane.
### 2.6 Connect, never guess

6. **Connect, never guess.** A wiring change may connect a decision, never
   let one guess. Guessing lives in INFER and is labelled.
### 2.7 A control must be able to fail

7. **A control must be able to fail.** Run it where it fails before trusting
   it where it passes. **A control for a page rule is built from a REAL
   judged case** (Sean, 2026-11-10, after 2.288 r3: a synthetic "notehead on a
   line stays refused" control passed while the real page claimed a notehead
   as a whole rest): the pixels of a mark Sean has named, never a drawing of
   what we think the case is; and every claim tile Sean answers is replayed
   on later lanes (`judged_claims`, ROADMAP 2.295). A number that is exactly another number is a
   computation, not a measurement. **Before trusting any result, ask who
   says it's right:** Sean, the print or the reference encoding is evidence;
   a model's own output, or a result whose raw data is gone, is not.
   **Check a count before it opens a lane** (Sean, 2026-10-20): a count from
   an agent's own look -- above all one that contradicts an earlier figure or
   comes from hand-picked pages -- gets a 10-minute crop look or a few tiles
   to Sean first; three of them were wrong in one day.
   **A rate from another population is not a rate on ours** (2026-10-22): a
   figure measured on training crops, other publishers or one stage alone is
   re-measured on the acceptance plates through the whole pipeline before it
   opens a lane (2.196's "20% of accidentals missed" was 2-4% on Brahms).
### 2.8 A fallback never converts "cannot tell" into an answer

8. **A fallback never converts "cannot tell" into an answer** — not "same",
   not "clean", not a whole rest that means silence.
### 2.9 No new flag, benchmark, check or handoff without a roadmap item

9. **No new flag, benchmark directory, derived check or handoff without a
   roadmap item.** Findings go in the benchmark's `FINDINGS.md`; general
   lessons become a rule here or a DECISIONS line; nothing is restated
   anywhere else.
### 2.10 The tree outranks every ledger

10. **The tree outranks every ledger** — a commit message, a report, a
    handoff, this file. `git merge-base --is-ancestor` settles where work is.

## 3. The stage model


### 3.1 Two readers

Two readers: **STAGED** (`tools/omr/staged/`) is the product path; **LEGACY**
(`tools/omr/transcribe.py`, `export.py`, `contextual.py`) is FROZEN — bug
fixes only, no new mechanisms or flags, and its flags may not be read from
`staged/`. Shared: the detector, staff/system/measure extraction, the header
readers, the text readers, the library (`docs/staged-internals.md` §1).

### 3.2 The stages

| stage | question | acts when |
|---|---|---|
| **GATHER** | what is on the page? | always — decides nothing |
| **ADJUDICATE** | what does this ONE thing mean, on what evidence? | it can read it; else abstains |
| **EVALUATE** | what follows NECESSARILY from what we now know? | the answer is forced |
| **INFER** | what is most LIKELY, given everything at once? | the answer is best — labelled |
| **EXPORT** | write it, and count what did not make it | always |

### 3.3 Does the answer follow, or is it merely best

The one question that decides a stage: **does the answer FOLLOW, or is it
merely BEST?** EVALUATE goes silent where two answers both fit; INFER alone
chooses between them, only among a reader's own candidates, and never
overturns a DECIDED verdict. EXPORT refuses to argmax a narrowing and
RAISES rather than silently dropping a notehead. The record, the
adjudicators, the derived checks: `docs/staged-internals.md`.

**Every lane is tested with all five stages running** (Sean, 2026-12-25). From 2026-09-30 the rule here read "Until further notice every test is GATHER + ADJUDICATE only" (Sean that day: refine the first two stages' reading first). Asked on 2026-12-25 *"Do we still use the infer style layers?"* and told that both later stages run on every read and landing -- INFER on by default with 7 of its 8 rules, EVALUATE's 17 rules writing mostly plain -- while this file still said tests stop after the first two, Sean: *"I want all layers running - you can take that old rule out"*. OURS: a lane's tests, dry runs and page reads go through EVALUATE, INFER and EXPORT, and its proof is the written file; `--through adjudicate` stays only where a rule names it (new detector weights, section 7). The one INFER rule held off since 2026-10-15 (`OMR_INFER_LEDGER_OWNER_HEADS`, held until the Litolff failures are understood) is a held RULE, not a stage, and is not turned on by this.

### 3.4 Claim order

**Claim order** (Sean, 2026-10-28/29; `docs/plan-2026-10-28-page-claim-order.md`
§9-10): GATHER reads a mark and CLAIMS its ink at the coarsest kind it is
sure of; meaning is decided later. Page- and system-level marks (staff,
barlines, brackets/braces, clef/key/meter, words, dynamics, arcs, repeats)
are read once on the PAGE-WIDE PASS — never per bar, never a second scan —
and claim first; a later reader may mark claimed ink but never take it.
Binding a page-wide mark to its notes (start and stop) is a later page-wide
step, after the heads are read (ROADMAP 2.223).

### 3.5 A computer-made PDF is read from its own shapes

Sean, 2026-12-31, while the reader was being built: *"That should be something that is a part of the
pipeline. So that if we have scores that come in that way, it automatically gets sent to this reader."*
A PDF exported from a notation program holds each note as a character and each stem, beam and line as a drawn
shape, so there is no picture to recognise. `tools.omr.staged` asks `vectorpdf/route.py` first; a scan, or a
music font we have not met, goes to the picture reader as before (`--as-picture` forces that). The marking
rules of section 4 hold: a bar that cannot be made out is red and empty, a doubtful one blue (ROADMAP 2.758).

## 4. What the output may say (Sean, 2026-10-12/13)


### 4.1 Nothing uncertain is written unmarked

- **Nothing uncertain is ever written unmarked.** Every symbol is READ (seen
  clearly, written plain, held to a very high bar), GUESSED (an INFER
  collapse, a bar-sum confirmation, or any reading below the READ bar —
  written AND flagged blue `#1F6FEB`, carrying its candidates) or UNREAD
  (marked red, nothing invented). *"I don't want any hidden. I can't fix
  those."*
### 4.2 Nothing boxed or seen is dropped

- **Nothing boxed or seen is dropped** (Sean, 2026-12-24: *"I don't want anything that's boxed or seen to be lost in the
  process. We can write it in red or blue, or even just have a note in that spot that there's something that we couldn't
  read. But I don't want anything dropped that could actually be a symbol."*). Ours: a reader that refuses files what it
  read and why; every box, observation or decided reading ends as the symbol written, a red mark, or a note at that spot
  (ROADMAP 2.639 audits the sites; not built).
- **A curve seen and not settled is drawn in red, never dropped** (Sean, 2026-12-30, told that the tie-order repair writes no tie where the two notes differ and the ink does not show one place: *"Why does it have to drop? The tie if the notes differ. I would rather have the arc visible, even though maybe it looks like a slur. In red. Part of what we might need moving forward is not just full bars in red, but aspects of bars in red that stand out. That way we're not dropping anything. If we have the ink for a tie or a slur, but don't know what notes it goes to, we should have that slur or tie in red instead of dropping it."* Asked "May a curve we see but cannot settle be drawn in red between the notes it reaches, with red on a curve meaning 'seen, but not settled'?": *"Yes to the red curve"*). Ours: it is written with a slur's shape (a tie between two pitches is not a valid tie in the file); its ends stand at the notes its ink reaches, by our best reading; neither note is renamed; where the bar has no written note to carry it, the note at that spot stays. Red on a curve is a second meaning of red beside UNREAD: seen, not settled.
### 4.3 A note is an eighth only on evidence

- **A note is an eighth only on evidence** — a flag or beam read on its
  stem, or a value shared from it. Bar arithmetic may CONFIRM a value the
  page already supports; it never SUPPLIES one, and never shortens a note
  with no flag and no beam seen. Two exceptions (Sean, 2026-10-17), both
  written GUESSED (blue): a bar holding ONE event (one head, or one chord
  on one stem) under a known meter may take the value that fills it; and
  where every other note in the bar is DECIDED and one note is narrowed to
  exactly two values, the bar may choose whichever of the two fills it
  (Sean, 2026-12-26, asked "may that note take whichever length fills the bar, kept blue? Yes, whichever fills / Only the longer":
  *"Whichever fills only Blue"*; until then, 2026-10-17, only the LONGER; a black head with no stem joined, quarter or eighth:
  either, Sean 2026-12-09). Both values are the note's own, narrowed from its ink; the bar never brings a third. Not built: 2.597's switch allows only the longer.
  A DECIDED note is never moved by the bar.
**A third exception, 2026-12-30: the dot one part lacks and the others print.** Probe EE (ROADMAP 2.741) found that Brahms p19 Clarinet bar 352, counted as a lost dot, has no dot on the scan though the Oboe and Bassoon beside it print theirs. Shown the tile and asked whether to write the dot in blue because the bar needs it or leave the bar red, Sean: *"Write it blue"*. Asked whether that holds as a rule ("Should a missing dot always be written blue when the bar needs it and the other parts print it?"), Sean: *"Yes, as a rule"*. The bar still supplies nothing by itself: the dot is printed, on the other parts; the bar only says one is owed. One case on his answered pages. The build (ROADMAP 2.745) showed that the note in that case is DECIDED as a plain quarter, since no dot is printed, so "a DECIDED note is never moved by the bar" could not stand beside his answer; asked whether a note read for certain as a plain quarter may be given the dot the other parts print, in blue, Sean (2026-12-30): *"Yes, write the dot in blue"*. The sentence now reads: the dot is taken DECIDED or not, and no other DECIDED note is moved.

### 4.4 The written value comes from the shape

- **The written value comes from the shape; a tuplet exists only where its
  marking is seen.** A bar that adds up only under an unmarked tuplet
  confirms nothing.
### 4.5 Only a clef stands before the key accidentals

- **Only a clef stands before the key accidentals**, and key accidentals
  come in the fixed flat/sharp order; a slot out of order is a place to
  look again, never a rest.
### 4.6 The 95% bar is not fixed

- **The 95% bar is not fixed** (*"I am not tied to 95%"*): the bar for a
  DECIDED rule is set by the cost of being wrong
  (`docs/plan-2026-10-12-inference-principles.md`); measure it on Sean's
  blind tiles per lane, never assume it.

### 4.7 How inference decides

**How inference decides** (Sean, 2026-10-13, adopted from
`docs/plan-2026-10-12-inference-principles.md`; the full checklist is there):

- **A convention is a prior; a cut-off is a measurement.** A rule resting on
  a confirmed engraving convention may decide; a rule resting on a number
  tuned on our two plates may only NARROW until another publisher confirms it.
- **Count evidence by its source, not its number.** Two readings of the same
  ink fall together and count once; a second witness comes from a different
  source. The bar sum inherits every error in the bar, so it is the weakest
  witness and can only confirm.
- **A refusal says how close it came.** Every non-structural refusal records
  its candidates and signed margin; near-misses go to Sean as blind tiles,
  which tell "keep working" (wrong cut, or measure locally) from "wrong axis".
- **Before landing, ask:** what evidence, from which source, what happens
  when the rest of the bar is wrong, and who said it's right.

### 4.8 How a rule is worded

**How a rule is worded** (Sean, 2026-11-15: *"there is a trick to only being specific when it is
required"*; `benchmarks/rule-wording-audit-2026-11/FINDINGS.md`):

- **Say the rule as a musician would; the number stands beside it, never in it.** "The stem touches its
  head", not "within 0.4 sp of the box edge". The same sentence travels unchanged from ROADMAP row to brief,
  docstring, reason word and control.
- **Be specific only at a boundary** -- where two readings both fit -- and name both (higher note right of
  the stem: a second; left: two voices).
- **Every rule states its never, in the same plain words** ("never over blank paper"). A number that refuses
  or abstains is a decision too: it needs both sides of its boundary measured on marks Sean has judged.
### 4.9 Boxes identify; the ink is read

- **Boxes identify; the ink is read** (Sean, 2026-12-16: *"every fix we try should make sure that boxes are only for
  identifying and the read must come from the ink itself"*): every value a fix touches -- place on the staff, size, kind,
  owner, where it starts and stops -- is read from the mark's own ink; a box only says where to look. Ours: a brief names,
  for each value its lane may change, where that value is read from today (`flow_map --mark X`, then the reader itself: a
  `[box+ink]` reader can still take its answer from the box centre, as a notehead's place does); a report says "ink" or
  "box" for each; a fix that still answers from a box's centre, edge or size is not finished.
### 4.10 Measure the mark, not its box; join and separate by ink

- **Measure the mark, not its box**: a box or oval is where to look. **Joining and separating go by ink too** (Sean, 2026-11-18: *"We use the boxes to identify something, but then claim only the ink. And when joining things or separating things, we use the ink to distinguish or connect, not the boxes."*): a stem joins the head whose ink it touches, a beam the stem whose ink it meets; never by box edge, box centre or box overlap.
### 4.11 Sean's words are quoted; our reading is labelled ours

- **Sean's words are quoted with what they answered; our reading is labelled ours**, goes up one level only
  (tile -> that symbol's convention) and is put back to him in a musician's words before it is a page fact.
  The cases that exposed a fault are evidence, never the rule.

## 5. Page conventions every lane needs


### 5.1 Page facts and DECISIONS never quietly disagree

Page facts and DECISIONS never quietly disagree: a ruling that changes a fact updates `docs/page-facts.md` in the same commit with its SCOPE (general or a named publisher/score/staff kind); a lane that finds them disagreeing stops and asks Sean, never picks a winner.

### 5.2 The conventions that cost lanes weekly

The full list with Sean's quotes and dates is `docs/page-facts.md`; the
registry is `tools/omr/conventions.py`. The ones that cost lanes weekly:

- A whole rest means the BAR whatever the meter. A meter or key change is
  printed on every staff at one bar (a majority of the system's staves is
  enough); a change HOLDS until the printed
  return — where the bars overturn a carry, a return was MISSED: label and
  mark, never switch silently.
- Stems: up → right, down → left. On a woodwind or brass staff every note on
  one stem shares one written value; on a string staff notes printed together may differ in length
  (Sean 2026-11-21); a whole note has no stem. An arc is OVER its notes, a hairpin
  BETWEEN; of stacked arcs the nearer is the tie.
- **The ledger lines name the owner**; where the stem disagrees the ledger
  lines decide, written plain (Sean 2026-10-28, ROADMAP 2.216 option B;
  far-head position is ledger lines only); there is no far note without one, so
  "no rungs either way" is OUR failure — abstain and count it.
- **Measure against the staff LOCALLY**, at the subject's x or its own bar's
  own lines (never a staff-wide value); a scanned staff
  tilts and ~1 px decides a near-boundary pitch.
- Litolff MERGES and Breitkopf SHATTERS: an ink component is not a mark.
  A cell index restarts per system: key a bar on (page, system, cell).
- A word printed between the staves of a brace names every staff in that
  brace, each with its own crook (`Hr.` with `(C)`/`(Es)`); a brace alone
  names nothing (it also groups Fag./K-Fag. and 1./2. Viol.). The condensed
  count is an encoding property and cannot come from the page.
- Two witnesses off one raster fall silent together; a second witness comes
  from a different source (catalog, roster, a clef-free range check).

## 6. How a session works


### 6.1 Check yourself; look before you ask

Check yourself against Sean's past answers first: `python3 -m tools.omr.staged.judged score REC --doc litolff|brahms`.
**Before a question reaches Sean, grep `docs/page-facts.md` and DECISIONS
for it** (Sean, 2026-10-28: 2.204 asked him the seconds-on-both-sides
question he had answered on 10-26). When a ruling changes a page fact, every
lane whose code reads that fact re-tests against it before its next measure.
### 6.2 Compare like with like

**Compare like with like** (Sean, 2026-10-28): reader to reader, or the
whole pipeline's exported file to the whole pipeline's exported file, matched
by place (never by box id alone: twins) -- never one arm's verdict against the
other arm's file. **Every test result is measured against a baseline from a
comparable process**: same stages run (a re-adjudicated record against a
re-adjudicated record, never against an overnight gather or a cached run),
same pages, same tree apart from the change; a baseline that no longer
reproduces (the lane report's control line) is re-run, not trusted.

### 6.3 Where

**Where.** A worktree off `origin/main`, never the main checkout; symlink
the four root assets first (`docs/running.md` §1). A lane agent is started
in the Agent tool's own isolated worktree (a hook refuses edits elsewhere);
an edit that is refused is reported, never redone through a shell script.
Never `git checkout` a
dirty file; never bare `git stash`. Claim a ROADMAP number by pushing its
row to main before building; fence lanes by FUNCTION NAME when two touch one
file.

### 6.4 Lean lanes, one shared box

**Lean lanes, one shared box** (Sean, DECISIONS 2026-10-12 "HOW LANES
RUN", after two machine crashes; ROADMAP "How to work"; widened 2026-10-29):
up to 4 lanes at once, Sonnet by default and Opus where it helps; one large
gather at a time plus small 2-page checks beside it (two small page gathers may run at once: Sean 2026-11-10); OCR servers are shut
when a run ends (`OMR_SURYA_KEEP_ALIVE=0`); the fast tier at
≤ 4 workers or serial; every lane commits and pushes at each milestone;
test output quiet (pass count + failures only); landings, answer-recording
and crash recovery go to a fresh small agent with a short brief, never by
resuming the big lane agent; blind tiles and print checks are kept in full. Machine time is free, context and tokens are not (Sean 2026-11-14, 2.306 r8/r9: a narrow change already proven by a real-tile test gets a gather of only the pages it touches; the full frozen sample runs once per round, before tiles or a landing) —
long runs are unattended nohup scripts that write a small summary, never
per-change whole-movement A/Bs. Never `pkill -f llama-server`. Sean runs
the overnight re-gather; never ask about it.

### 6.5 Evidence

**Evidence** (Sean's rules): prove a lane cheaply — tests + one page or
record + crops. Blind tiles go to Sean with nothing of ours drawn and his
answers are recorded in `answers.json` and a DECISIONS line. Who says it's
right: the print, Sean, or the reference encoding — never our own output.
A change is proposed to Sean before dispatch; ask him one plain question,
say what each crop colour means, no tables. A tile shows one staff, drawn
from the WRITTEN file, with a thin box sized to the mark at its own staff's
position (no arrows, never wider than the tile), and showing everything the
answer needs -- both ends of an arc, the staff a far head is counted from
(2026-11-01: two tile sets could not be answered). A GATHER claim is proved
by what it CAPTURES (Sean's tiles, the hand-labelled pages), not by a full
re-gather. Each lane brief names the old system's work on its symbol and
what was tried and dropped (`docs/ink-rules.md`, page-facts §5, benchmarks).
### 6.6 Apply a ruling in the stage where its fact exists

**Apply a ruling in the stage where its fact exists** (2.306 r7, 2026-11-13): a GATHER reader cannot use an answer filed later on the page or at the run's end (the page owner's ledger answer is deferred on most pages); check when the fact is filed before building on it, and connect the ruling at ADJUDICATE where it is not yet known at GATHER.
### 6.7 Name the rule that owns the value

**Name the rule that owns the value** (Sean, 2026-10-31): every lane brief
names the existing rule (page-facts, DECISIONS) that owns each value the lane
may change -- pitch, owner, value, kind -- and the lane checks its change
against that rule before measuring it (2.248 moved far heads' positions by an
ink centre; page-facts: a far head is placed by its ledger lines only).

### 6.8 No lane without proof of reach; count losses by cause

**No lane without proof of reach** (Sean, 2026-12-17: asked *"Can you find a way to improve our process so that
when we go looking for the next lane it doesn't send us on a dead end?"*, shown this gate, *"Adopt it"*; the gate's
wording is ours): a lane opens only on three lines written in its ROADMAP row by a PROBE of about an hour (a cheap
agent or the manager; a probe is not a lane and builds nothing in the pipeline): (1) ONE ink situation, counted both
ways -- lost and right -- on both publishers' truth pages, by the reader's own rule (never an overlap count, a look
at a crop, or a category of his truth; ink claimed or unclaimed is counted by `claim_readout ink`, never on a map the probe builds: 2.643); (2) the rule in a musician's words with its never -- his, or asked of him on
one sheet of six lost and six right: "what makes these the same mark?"; (3) a dry run of that rule on every lost and
every right case, outside the pipeline: reads X, changes 0 right, invents 0. The lane's size is X; where the three
cannot be written it is not a lane yet. A lane's leftovers go back to the loss ledger (ROADMAP 2.601), never to
another round on the same lane; rounds are only for bringing what is built to its landing. The next lane is chosen
from the ledger of BOTH publishers' truth pages side by side, by the stage and reason we lost each mark. **Every loss is counted
by what caused it** (Sean, 2026-12-22: *"If it is notes that they are attacthed to that are wrong then the issue isnt ties and
slurs it is a notehead issue ... Every loss or miss needs to be counted by what caused it to go wrong - that is how we should
group biggest losses and determine where to focus"*): a ranking, a lane's size and a landing's "what moved" put each lost mark
under its first cause with everything that hangs on it; a table by kind of mark is a description, never the ranking.

### 6.9 Landing

**Landing.** Every lane report is a ledger: check its claims against the
tree with one command before believing it. Merge main first; an `A/B` on a
cached run or a dirty record is not a result. **A landing measures nothing
new** (Sean, 2026-11-04 and 2026-11-16: *"the testing is too much and slowing
us down"*): once the lane's own gathers, Sean's tiles and judged right->wrong 0
are in, the gate is the fast tier on the merged tree and nothing else. Gather
again only where the merge brought in a change to the functions the lane
changed, and then only the pages that change touches; a default flip is not
such a change. A landing brief names no gather; a landing past an hour stops
and the manager decides. A session ends by updating its
ROADMAP line, adding one entry to `version_memory.md` (and `PROJECT_BRIEF.md`
where the state it describes moved) and, if it learned something general, a
rule here or a DECISIONS line — not a handoff.

### 6.10 Three test-time rules

**Three test-time rules** (Sean, 2026-12-23, asked whether there are faster ways to get the same tests done and shown these: *"Yes adopt them"*; the wording is ours): (1) a lane runs the whole fast tier ONCE, with its switch ON, on its final head, and with the switch unset only its symbol's test set -- the unset arm is proven by the exported file being byte-identical; the landing's fast tier on the merged tree is the second whole run. (2) A lane's page reads come LAST, on its final code, and are the proof: the manager compares and scores the lane's saved files and reads the pages again only where code changed after the read. (3) Agents build in parallel, but at most two lanes are in their test-and-read phase on the machine at once.

**Rule (1) changed 2026-12-25: lanes share one landing run.** On 2026-12-24, with the machine at load 60 and five lanes waiting for a test slot, Sean asked *"How many of the lanes waiting for a machine run can be combined?"* and, asked whether three builds that had not had their own whole test run might share one combined run at landing, said *"Yes"*. That night nine lanes landed on two shared runs (15,250 and 15,321 passed, 0 failed; 21 and 19 minutes of test time where nine separate landings would have run nine tiers); no failure had to be traced to a lane. Asked on 2026-12-25 *"Should lanes sharing one landing test run become the standing rule, or stay tonight only?"* -- Sean: *"Standing rule"*. The wording is OURS: the whole fast tier runs once for all lanes ready together, at their shared landing on the merged tree with no switch set (every landed switch is ON by default there); a lane itself runs its symbol's whole test set with its switch ON and unset, the registry, flag and document checks, and its page reads; a failure in the shared run is traced to its lane by the files the failing test exercises and that lane is dropped from the run, never the run repeated for all. What the rule gives up, said plainly: a lane no longer learns of a far-off test it broke until the landing. Rules (2) and (3) are unchanged.

**Rules (1) and (2) tightened 2026-12-25 evening: each rule against his judged answers first, only the pages that change, one final read, one landing per lane.** Lane 2.663 (five note-length rules) read its pages with three rules on together, then four; ran the replay against his judged answers last, where both bad rules were caught; read the unchanged baseline twice and the two-rule set three times, each read reloading whole multi-page sets for a change on about ten notes; and its clean rule was landed apart from the other, a second 18-minute test run and proof read -- all for about nine corrected notes. Sean asked *"Are we doing more testing than we need on these?"*; told that, and the four changes, he said *"Yes make those the standing rules"*. The wording is OURS: (a) before any page read a lane replays each rule ALONE against his judged answers and bars and drops what fails there; (b) a lane's page reads cover only the pages its dry run says will change, plus one control page; (c) one final read per lane, on finished code -- no second baseline, no bundle read that cannot say which rule did what; (d) a lane lands once, never rule by rule: a rule not ready waits and shares the next landing's test run. What the rule gives up, said plainly: a clean rule may reach main an hour or so later than it could have. Rule (3) is unchanged.

**Rule (3) changed 2026-12-25 night: three lanes testing at once, not two.** Sean: *"How many reader or tests can we run? Nothing else is happening on my computer"*. Measured then: four heavy jobs held about 32 of 64 GB and 6 of 10 cores, memory not under pressure; a replay of his judged answers takes about 23 GB (two workers), a five-stage page read 6 to 9 GB, a gather of three or four pages 11 to 17 GB. Told that three heavy jobs at once fit (one replay, two page reads and one gather come to 55-60 GB) and four would spill when a replay and a gather coincide, and asked "Raise the limit from two lanes testing at once to three?" -- *"Go to 3"*. A third page-read slot (`readj-3.lock.d`) stands beside the two; one gather at a time and the fast tier at 4 workers are unchanged. The limit holds while his other programs are shut; with Pro Tools or Vienna open it is two again (ours).

**Rule (2) changed 2026-12-30: one page read for all lanes landing together.** With the box lane's six pages taking six hours (each page read twice, switch off and on), every lane re-reading the same switch-off pages (byte-identical to main each time) and one lane at a time on the machine, Sean asked *"Why are these tests taking up so much time."* and then said *"We are over testing"*. Proposed to him: stop the per-lane page reads; land every lane switched off on its replay against his judged answers (right→wrong 0) and one fast-tier run; then ONE read of the 13 answered pages with all the new switches on together against one read with them off; only if a right answer goes wrong is it traced to its lane and that lane's switch turned back off. Told the cost (two lanes that interfere take an extra step to tell apart) and asked "shall I do it this way?", Sean: *"Yes do it that way"*. A lane's own page read before landing is no longer owed; a lane that changes GATHER still proves what its reader CAPTURES ([6.5]).

### 6.11 Tests

**Tests.** `pytest -m "not slow" tools/omr/tests` is the fast tier; a new
file whose code names `library/`, `omr-weights`, a venv or a `.pdf` goes
slow silently until measured. Do not edit `tools/` while a suite runs.
`python3 -m tools.omr.staged.check` — the open-findings number must go down.

## 7. The detector in one paragraph


### 6.12 Test on what we have: only the bars a rule fires on; the case book where it holds the marks

**Test only where the rule fires** (Sean, 2026-12-27 20:11, told what each kind of test is -- small tests, the case book, a saved page re-decided, a page read, the re-gathers -- and that the letter-mold retry applied the new rule to the saved page images with no page read: *"Keep it as is - it is much more specific than I hoped and I don't want to waste any more time on it. What you said the letter mold did was what I was hoping for - not more work - less - use what we have more efficiently. Use a very small part of a saved page or only the bars that we know would be affected by the change"*; the wording is OURS). Before its one final page read, a lane tests on what the last full re-gather already saved, and only where its rule acts:

- **Find where it fires, then test only there.** A quick pass over the saved looks (the night records) lists every bar the rule would act on; the lane scores only those bars against Sean's answers -- never whole pages re-decided for a change that touches a few bars.
- **A change to how we look (GATHER)** is applied to the saved page image around those bars only, offline, as the letter-mold retry did (Probe DS round 4) -- no page read and no place in the queue until the final read.
- **A change to deciding or writing** re-decides those bars from their saved looks: in the case book where it holds the marks (below), otherwise the bars cut from the saved page.
- **Small tests are not this.** They check that the code does what it says on a few bars someone picked; they do not say how many of his answers go right or wrong.
- **Then one final page read**, on only the pages where it fires, plus one check page ([6.10]).

What it gives up, said plainly: a far-off effect outside the bars the rule fires on is first seen at the final read.

**The case book** -- when a lane uses it, and when not:

**The case book standard** (Sean, 2026-12-27, after asking whether the letter molds could be tested on the case book and being told they could not: *"I need you to set up a standard for how we use the casebook. Every agent needs to know when you use it"*; the wording below is OURS, set by the manager on that ask). The case book (ROADMAP 2.676 / 2.700; `docs/running.md` "Case book") re-decides Sean's answered bars from saved GATHER rows, so a rule is scored against his answers in minutes, with no page read.

- **Use it, first,** for every rule a lane builds that decides at ADJUDICATE, EVALUATE, INFER or EXPORT on a mark the book has a drawer for. Today two drawers: *accidentals* (a sign never read, read as another sign, bound to another note or left open, not carried through a tie) and *noteheads* (a head placed a line or space off), with right notes of those marks kept as controls. For those marks it IS the "each rule alone against his judged answers" step of [6.10]: one `--arm` per rule and one with all of them, after the real-pixel tests and before any page read. Iterate on it as many rounds as the rule needs.
- **Prove it feels the change** before trusting a quiet result: `--case ID --plant` on one case of the drawer. NO EFFECT is not a pass; a rule the book reports as NO EFFECT on its own drawer has not reached its mark -- find why before any page read.
- **The gate before a page read**, per publisher: reads more than 0, changes right 0, invents 0, each invention looked at. The page read stays the proof, on only the pages the book and the dry run say change, plus one control.
- **Do not use it** for a GATHER reader or claim (the book runs no GATHER: use the saved-gather front-end dry run, the lane's code applied to the saved night record's page ink with no new gather); for a mark with no drawer -- dynamics, words, hairpins, slurs and ties, rests, rhythm -- use `judged score` and the front-end dry run until a drawer is added; for a landing (the gate is [6.9]); for the count that opens a lane (the probe's, from the loss ledger, [6.8]).
- **Which book:** the one the manager names in the brief -- the newest rebuilt after a full re-gather and proven by its empty arm, a switch's OFF arm and a plant (ROADMAP 2.700). Where `case_book stale` lists GATHER commits newer than the book, the report says so; that does not void a rule decided after GATHER. Never `admit` into or rebuild a book another lane is reading.
- **How:** `--drawer` / `--cause` subsets; `--jobs` within the tool's memory guard; no heavy lock for a run under 20 minutes. The report gives the three numbers per publisher and the run folder.
- **The brief:** every lane brief carries one line, `case book: yes -- book NAME, drawer D` or `case book: no -- REASON` (one of the reasons above).

What the standard gives up, said plainly: a lane on a mark with no drawer is still tested the slower way, on saved gathers.

### 7.1 The detector

A box the detector never drew has no subject; no stage can repair it.
Fine-tuning deletes classes in the last layer, so production is a grafted
head (`docs/detector.md`); never load `phase-j-mix`; never erase staff
lines before the detector; weights route by input domain. New weights are
tested `--through adjudicate` against a copy of production.

---
