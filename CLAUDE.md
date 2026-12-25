# ReEngrave — CLAUDE.md

The spec: what the system is, the rules a session works under, and where
everything else lives. It restates no measurement — every number is produced
by a tool it names or lives in a benchmark `FINDINGS.md`. Loaded into every
session, so it stays short; the detail is in the docs §8 indexes.

**Read in this order before you start:** this file; [ROADMAP.md](ROADMAP.md)
(your work is an item on it or it is not work); [docs/DECISIONS.md](docs/DECISIONS.md)
(append-only, newest lines first — Sean's rulings outrank anything below);
then only the §8 doc your lane needs.

---

## 1. What the product is

ReEngrave reads a scanned or engraved orchestral score (a PDF, normally an
IMSLP edition in the score library) and produces MusicXML and a
LilyPond-engraved PDF of the same music, to be cleaned up by a musician, not
re-entered.

**Definition of done** (plan §4): one command, a whole movement, MusicXML
and a LilyPond PDF, in which every bar the reader could not read is MARKED
as unread and never invented, every staff is named or held out and counted,
meter/key/clef are right or abstained, and the cleanup — counted in
fix-actions per page — is small enough that Sean would rather fix than
re-enter.

**North star** (Sean, 2026-10-26): all ink is accounted for one time.

Sean is a musician who reads these plates. He is the cheapest evidence in the
project. Ask him.

---

## 2. The ten rules

1. **Brief from the tree, not from a document.** `git log --all -S <thing>`,
   `ls benchmarks/`, `python3 -m tools.omr.staged.check` before the first
   line. A withdrawn investigation changes no code; open the benchmark
   directory named after the thing.
2. **Say which path.** Every claim about a mechanism names LEGACY or STAGED.
3. **Ask first.** How would a human read this off the page, and which
   engraving convention governs it. One line to Sean before code. If nobody
   can be asked, write `CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT
   CONFIRMED` at the top and proceed.
   **Find the cause, not just a fix** (Sean, 2026-10-21): every lane asks
   first *why is this, and what does it teach us about our process?* -- a
   clean mark we read well elsewhere and fail on here has a cause upstream;
   find it and measure it before building a fix downstream. Every lane
   report opens with the cause and the process lesson.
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
5. **Reach before accuracy, and print before default.** No default flips on
   agreement with our own reading. A crop is cheaper than a lane.
6. **Connect, never guess.** A wiring change may connect a decision, never
   let one guess. Guessing lives in INFER and is labelled.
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
8. **A fallback never converts "cannot tell" into an answer** — not "same",
   not "clean", not a whole rest that means silence.
9. **No new flag, benchmark directory, derived check or handoff without a
   roadmap item.** Findings go in the benchmark's `FINDINGS.md`; general
   lessons become a rule here or a DECISIONS line; nothing is restated
   anywhere else.
10. **The tree outranks every ledger** — a commit message, a report, a
    handoff, this file. `git merge-base --is-ancestor` settles where work is.

---

## 3. The stage model

Two readers: **STAGED** (`tools/omr/staged/`) is the product path; **LEGACY**
(`tools/omr/transcribe.py`, `export.py`, `contextual.py`) is FROZEN — bug
fixes only, no new mechanisms or flags, and its flags may not be read from
`staged/`. Shared: the detector, staff/system/measure extraction, the header
readers, the text readers, the library (`docs/staged-internals.md` §1).

| stage | question | acts when |
|---|---|---|
| **GATHER** | what is on the page? | always — decides nothing |
| **ADJUDICATE** | what does this ONE thing mean, on what evidence? | it can read it; else abstains |
| **EVALUATE** | what follows NECESSARILY from what we now know? | the answer is forced |
| **INFER** | what is most LIKELY, given everything at once? | the answer is best — labelled |
| **EXPORT** | write it, and count what did not make it | always |

The one question that decides a stage: **does the answer FOLLOW, or is it
merely BEST?** EVALUATE goes silent where two answers both fit; INFER alone
chooses between them, only among a reader's own candidates, and never
overturns a DECIDED verdict. EXPORT refuses to argmax a narrowing and
RAISES rather than silently dropping a notehead. Until further notice every
test is GATHER + ADJUDICATE only (Sean, 2026-09-30). The record, the
adjudicators, the derived checks: `docs/staged-internals.md`.

**Claim order** (Sean, 2026-10-28/29; `docs/plan-2026-10-28-page-claim-order.md`
§9-10): GATHER reads a mark and CLAIMS its ink at the coarsest kind it is
sure of; meaning is decided later. Page- and system-level marks (staff,
barlines, brackets/braces, clef/key/meter, words, dynamics, arcs, repeats)
are read once on the PAGE-WIDE PASS — never per bar, never a second scan —
and claim first; a later reader may mark claimed ink but never take it.
Binding a page-wide mark to its notes (start and stop) is a later page-wide
step, after the heads are read (ROADMAP 2.223).

---

## 4. What the output may say (Sean, 2026-10-12/13)

- **Nothing uncertain is ever written unmarked.** Every symbol is READ (seen
  clearly, written plain, held to a very high bar), GUESSED (an INFER
  collapse, a bar-sum confirmation, or any reading below the READ bar —
  written AND flagged blue `#1F6FEB`, carrying its candidates) or UNREAD
  (marked red, nothing invented). *"I don't want any hidden. I can't fix
  those."*
- **Nothing boxed or seen is dropped** (Sean, 2026-12-24: *"I don't want anything that's boxed or seen to be lost in the
  process. We can write it in red or blue, or even just have a note in that spot that there's something that we couldn't
  read. But I don't want anything dropped that could actually be a symbol."*). Ours: a reader that refuses files what it
  read and why; every box, observation or decided reading ends as the symbol written, a red mark, or a note at that spot
  (ROADMAP 2.639 audits the sites; not built).
- **A note is an eighth only on evidence** — a flag or beam read on its
  stem, or a value shared from it. Bar arithmetic may CONFIRM a value the
  page already supports; it never SUPPLIES one, and never shortens a note
  with no flag and no beam seen. Two exceptions (Sean, 2026-10-17), both
  written GUESSED (blue): a bar holding ONE event (one head, or one chord
  on one stem) under a known meter may take the value that fills it; and
  where every other note in the bar is DECIDED and one note is narrowed to
  exactly two values, the bar may choose the LONGER when it fills the bar
  (a black head with no stem joined, quarter or eighth: either, Sean 2026-12-09; ours, not built).
  A DECIDED note is never moved by the bar.
- **The written value comes from the shape; a tuplet exists only where its
  marking is seen.** A bar that adds up only under an unmarked tuplet
  confirms nothing.
- **Only a clef stands before the key accidentals**, and key accidentals
  come in the fixed flat/sharp order; a slot out of order is a place to
  look again, never a rest.
- **The 95% bar is not fixed** (*"I am not tied to 95%"*): the bar for a
  DECIDED rule is set by the cost of being wrong
  (`docs/plan-2026-10-12-inference-principles.md`); measure it on Sean's
  blind tiles per lane, never assume it.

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

**How a rule is worded** (Sean, 2026-11-15: *"there is a trick to only being specific when it is
required"*; `benchmarks/rule-wording-audit-2026-11/FINDINGS.md`):

- **Say the rule as a musician would; the number stands beside it, never in it.** "The stem touches its
  head", not "within 0.4 sp of the box edge". The same sentence travels unchanged from ROADMAP row to brief,
  docstring, reason word and control.
- **Be specific only at a boundary** -- where two readings both fit -- and name both (higher note right of
  the stem: a second; left: two voices).
- **Every rule states its never, in the same plain words** ("never over blank paper"). A number that refuses
  or abstains is a decision too: it needs both sides of its boundary measured on marks Sean has judged.
- **Boxes identify; the ink is read** (Sean, 2026-12-16: *"every fix we try should make sure that boxes are only for
  identifying and the read must come from the ink itself"*): every value a fix touches -- place on the staff, size, kind,
  owner, where it starts and stops -- is read from the mark's own ink; a box only says where to look. Ours: a brief names,
  for each value its lane may change, where that value is read from today (`flow_map --mark X`, then the reader itself: a
  `[box+ink]` reader can still take its answer from the box centre, as a notehead's place does); a report says "ink" or
  "box" for each; a fix that still answers from a box's centre, edge or size is not finished.
- **Measure the mark, not its box**: a box or oval is where to look. **Joining and separating go by ink too** (Sean, 2026-11-18: *"We use the boxes to identify something, but then claim only the ink. And when joining things or separating things, we use the ink to distinguish or connect, not the boxes."*): a stem joins the head whose ink it touches, a beam the stem whose ink it meets; never by box edge, box centre or box overlap.
- **Sean's words are quoted with what they answered; our reading is labelled ours**, goes up one level only
  (tile -> that symbol's convention) and is put back to him in a musician's words before it is a page fact.
  The cases that exposed a fault are evidence, never the rule.

---

## 5. Page conventions every lane needs

Page facts and DECISIONS never quietly disagree: a ruling that changes a fact updates `docs/page-facts.md` in the same commit with its SCOPE (general or a named publisher/score/staff kind); a lane that finds them disagreeing stops and asks Sean, never picks a winner.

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

---

## 6. How a session works

Check yourself against Sean's past answers first: `python3 -m tools.omr.staged.judged score REC --doc litolff|brahms`.
**Before a question reaches Sean, grep `docs/page-facts.md` and DECISIONS
for it** (Sean, 2026-10-28: 2.204 asked him the seconds-on-both-sides
question he had answered on 10-26). When a ruling changes a page fact, every
lane whose code reads that fact re-tests against it before its next measure.
**Compare like with like** (Sean, 2026-10-28): reader to reader, or the
whole pipeline's exported file to the whole pipeline's exported file, matched
by place (never by box id alone: twins) -- never one arm's verdict against the
other arm's file. **Every test result is measured against a baseline from a
comparable process**: same stages run (a re-adjudicated record against a
re-adjudicated record, never against an overnight gather or a cached run),
same pages, same tree apart from the change; a baseline that no longer
reproduces (the lane report's control line) is re-run, not trusted.

**Where.** A worktree off `origin/main`, never the main checkout; symlink
the four root assets first (`docs/running.md` §1). A lane agent is started
in the Agent tool's own isolated worktree (a hook refuses edits elsewhere);
an edit that is refused is reported, never redone through a shell script.
Never `git checkout` a
dirty file; never bare `git stash`. Claim a ROADMAP number by pushing its
row to main before building; fence lanes by FUNCTION NAME when two touch one
file.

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
**Apply a ruling in the stage where its fact exists** (2.306 r7, 2026-11-13): a GATHER reader cannot use an answer filed later on the page or at the run's end (the page owner's ledger answer is deferred on most pages); check when the fact is filed before building on it, and connect the ruling at ADJUDICATE where it is not yet known at GATHER.
**Name the rule that owns the value** (Sean, 2026-10-31): every lane brief
names the existing rule (page-facts, DECISIONS) that owns each value the lane
may change -- pitch, owner, value, kind -- and the lane checks its change
against that rule before measuring it (2.248 moved far heads' positions by an
ink centre; page-facts: a far head is placed by its ledger lines only).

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

**Three test-time rules** (Sean, 2026-12-23, asked whether there are faster ways to get the same tests done and shown these: *"Yes adopt them"*; the wording is ours): (1) a lane runs the whole fast tier ONCE, with its switch ON, on its final head, and with the switch unset only its symbol's test set -- the unset arm is proven by the exported file being byte-identical; the landing's fast tier on the merged tree is the second whole run. (2) A lane's page reads come LAST, on its final code, and are the proof: the manager compares and scores the lane's saved files and reads the pages again only where code changed after the read. (3) Agents build in parallel, but at most two lanes are in their test-and-read phase on the machine at once.

**Tests.** `pytest -m "not slow" tools/omr/tests` is the fast tier; a new
file whose code names `library/`, `omr-weights`, a venv or a `.pdf` goes
slow silently until measured. Do not edit `tools/` while a suite runs.
`python3 -m tools.omr.staged.check` — the open-findings number must go down.

---

## 7. The detector in one paragraph

A box the detector never drew has no subject; no stage can repair it.
Fine-tuning deletes classes in the last layer, so production is a grafted
head (`docs/detector.md`); never load `phase-j-mix`; never erase staff
lines before the detector; weights route by input domain. New weights are
tested `--through adjudicate` against a copy of production.

---

## 8. Where everything else lives

| read | when you need |
|---|---|
| `docs/running.md` | setup, worktree symlinks, every CLI, the small/full re-gathers, the web app, deployment |
| `docs/staged-internals.md` | the record model, scopes, adjudicators, EVALUATE/INFER/EXPORT, the derived checks and their blind spots |
| `docs/data-flow.md` | where every mark is read and where it goes, by mark and by fact, with its gaps (generated; ask it: `python3 -m tools.omr.staged.flow_map --mark X` / `--quantity Q.X` / `--consumer F` / `--gaps`). Read a mark's block before changing its reader; rerun the generator at every landing |
| `docs/page-facts.md` | every engraving/plate convention with Sean's quotes and dates |
| `docs/measuring.md` | the acceptance set, A/B rules, test tiers, flags |
| `docs/ink-rules.md` | every old rule sorted convention / erasure workaround / double-count workaround / other, with fires and fate (generated; ROADMAP 2.207) |
| `docs/data-sources.md` | library, rosters, dossiers, fact sheet, conventions registry |
| `docs/detector.md` | weights, labels, fine-tuning facts, labeling UI |
| `docs/flags-2026-09.md` | the verdict on every flag |
| `docs/<stage>-sequence-*.md` | the order inside each stage |
| `docs/plan-2026-09-22-from-here-to-a-finished-score.md` | why the roadmap looks as it does |
| `docs/plan-2026-10-12-inference-principles.md` | READ/GUESSED/UNREAD and the cost-of-error bar |
| `benchmarks/<name>/FINDINGS.md` | every measurement, one directory each |
| `docs/chronicle-2026-09.md` | May–Sept history; search it, never brief from it |
| `docs/claude-md-migration-2026-10-13.md` | where each line of the old 6,000-word CLAUDE.md went |

```
tools/omr/staged/      product pipeline     tools/omr/            shared readers + frozen legacy
tools/omr/tests/       tests (fast tier)    tools/omr/training/   datasets, training, head surgery
tools/omr/annotate/    labeling UI          tools/library/        score library + IMSLP provenance
data/dossiers/         97 per-work facts    data/hand-truth/      Sean's labeled pages
benchmarks/            FINDINGS per lane    out/print/            crops and blind tiles for Sean
library/, omr-weights/ gitignored, machine-local       backend/, frontend/   the web app
```

`PROJECT_BRIEF.md` is the short "what and where"; `version_memory.md` the
change log; `PROJECT_STATUS.md` and `NOTES.md` are frozen history.
