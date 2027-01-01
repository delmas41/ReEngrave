# ReEngrave — CLAUDE.md

The spec: what the system is, the rules a session works under, and where
everything else lives. Each rule is a plain sentence here; its full wording
and history — Sean's words, the date, the case that taught it — is in
[docs/rules.md](docs/rules.md) under the number in brackets, e.g. `[6.8]`.
This file restates no measurement, and a test holds it to a word budget: a
new rule is one sentence here, its quote and date in `docs/rules.md`, its
ruling a DECISIONS line.

**Read in this order before you start:** this file; [ROADMAP.md](ROADMAP.md)
(your work is an item on it or it is not work); [docs/DECISIONS.md](docs/DECISIONS.md)
(append-only, newest lines first — Sean's rulings outrank anything below);
then only the §8 doc your lane needs.

**Looking for an answer** — what Sean said, what was tried on a mark, where a
lane stands, what is dead, which questions wait for him:
[docs/find-an-answer.md](docs/find-an-answer.md).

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
   `ls benchmarks/`, `python3 -m tools.omr.staged.check`,
   `python3 -m tools.docindex dead <thing>` before the first line. A
   withdrawn investigation changes no code. `[2.1]`
2. **Say which path.** Every claim about a mechanism names LEGACY or STAGED. `[2.2]`
3. **Ask first, and find the cause.** How would a human read this off the
   page, and which engraving convention governs it: one line to Sean before
   code; if nobody can be asked, write `CONVENTION ASSUMED / WHAT WOULD
   FALSIFY IT / NOT CONFIRMED` at the top and proceed. A clean mark read well
   elsewhere and failed here has a cause upstream: find and measure it before
   building a fix downstream. Every lane report opens with the cause and the
   process lesson. `[2.3]`
4. **One objective, three measures.** A lane reports exactly three things,
   against the acceptance set (`docs/measuring.md`), on the frozen page
   sample: what changed in the exported file (by kind, one line per plate,
   from the one shared command — no lane-built tables); Sean's blind tiles on
   those changes; how many of his judged answers went right→wrong (must be
   0). Tiles go to Sean only for a real question — a convention we lack, a
   change his judged marks cannot settle, a result that surprises us;
   otherwise say no question arose. Anything else a lane measures is a
   control. `[2.4]`
5. **Reach before accuracy, and print before default.** No default flips on
   agreement with our own reading. A crop is cheaper than a lane. `[2.5]`
6. **Connect, never guess.** A wiring change may connect a decision, never
   let one guess. Guessing lives in INFER and is labelled. `[2.6]`
7. **A control must be able to fail.** Run it where it fails before trusting
   it where it passes; build it from a REAL judged case — the pixels of a
   mark Sean has named, never a drawing of the case — and replay every claim
   tile he answers on later lanes (`judged_claims`). Ask who
   says a result is right: Sean, the print or the reference encoding is
   evidence; a model's own output, or a result whose raw data is gone, is
   not. A number that is exactly another number is a computation. A count
   from an agent's own look, or a rate from another population, is checked on
   our plates (a crop look, a few tiles, the whole pipeline) before it opens
   a lane. `[2.7]`
8. **A fallback never converts "cannot tell" into an answer** — not "same",
   not "clean", not a whole rest that means silence. `[2.8]`
9. **No new flag, benchmark directory, derived check or handoff without a
   roadmap item.** Findings go in the benchmark's `FINDINGS.md`; general
   lessons become a rule here or a DECISIONS line; nothing is restated
   anywhere else. `[2.9]`
10. **The tree outranks every ledger** — a commit message, a report, a
    handoff, this file. `git merge-base --is-ancestor` settles where work is. `[2.10]`

---

## 3. The stage model

Two readers: **STAGED** (`tools/omr/staged/`) is the product path; **LEGACY**
(`tools/omr/transcribe.py`, `export.py`, `contextual.py`) is FROZEN — bug
fixes only, no new mechanisms or flags, and its flags may not be read from
`staged/` (`docs/staged-internals.md` §1 lists what they share). `[3.1]`
A computer-made PDF whose music font we know goes, by the same command, to
`tools/omr/vectorpdf/`, which reads the PDF's own shapes. `[3.5]`

| stage | question | acts when |
|---|---|---|
| **GATHER** | what is on the page? | always — decides nothing |
| **ADJUDICATE** | what does this ONE thing mean, on what evidence? | it can read it; else abstains |
| **EVALUATE** | what follows NECESSARILY from what we now know? | the answer is forced |
| **INFER** | what is most LIKELY, given everything at once? | the answer is best — labelled |
| **EXPORT** | write it, and count what did not make it | always |

`[3.2]` The one question that decides a stage: **does the answer FOLLOW, or
is it merely BEST?** EVALUATE goes silent where two answers both fit; INFER
alone chooses between them, only among a reader's own candidates, and never
overturns a DECIDED verdict. EXPORT refuses to argmax a narrowing and RAISES
rather than silently dropping a notehead. Every lane is tested with all five
stages running. `[3.3]`

**Claim order.** GATHER reads a mark and CLAIMS its ink at the coarsest kind
it is sure of; meaning is decided later. Page- and system-level marks (staff,
barlines, brackets/braces, clef/key/meter, words, dynamics, arcs, repeats)
are read once on the PAGE-WIDE PASS — never per bar, never a second scan —
and claim first; a later reader may mark claimed ink but never take it.
Binding a page-wide mark to its notes is a later page-wide step, after the
heads are read (`docs/plan-2026-10-28-page-claim-order.md`). `[3.4]`

---

## 4. What the output may say

- **Nothing uncertain is ever written unmarked.** Every symbol is READ (seen
  clearly, written plain, held to a very high bar), GUESSED (an INFER
  collapse, a bar-sum confirmation, or any reading below the READ bar —
  written AND flagged blue `#1F6FEB`, carrying its candidates) or UNREAD
  (marked red, nothing invented). `[4.1]`
- **Nothing boxed or seen is dropped.** A reader that refuses files what it
  read and why; every box, observation or decided reading ends as the symbol
  written, a red mark, or a note at that spot. `[4.2]`
- **A note is an eighth only on evidence** — a flag or beam read on its
  stem, or a value shared from it. Bar arithmetic may CONFIRM a value the
  page already supports; it never SUPPLIES one, and never shortens a note
  with no flag and no beam seen. Three exceptions, all GUESSED (blue):
  a bar holding ONE event under a known meter may take the value that fills
  it; where every other note in the bar is DECIDED and one note is
  narrowed to exactly two values, the bar may choose whichever
  fills it; and a bar one dot short takes it where other parts print it, DECIDED or not. No other DECIDED note is moved. `[4.3]`
- **The written value comes from the shape; a tuplet exists only where its
  marking is seen.** A bar that adds up only under an unmarked tuplet
  confirms nothing. `[4.4]`
- **Only a clef stands before the key accidentals**, and key accidentals
  come in the fixed flat/sharp order; a slot out of order is a place to look
  again, never a rest. `[4.5]`
- **The bar for a DECIDED rule is set by the cost of being wrong**, not fixed
  at 95%: measure it on Sean's blind tiles per lane, never assume it
  (`docs/plan-2026-10-12-inference-principles.md`). `[4.6]`

**How inference decides** `[4.7]`: a convention is a prior, a cut-off is a
measurement — a rule resting on a confirmed convention may decide, one
resting on a number tuned on our two plates may only NARROW until another
publisher confirms it. Evidence is counted by its source: two readings of the
same ink count once, and the bar sum, which inherits every error in the bar,
can only confirm. Every non-structural refusal records its candidates and
signed margin.

**How a rule is worded** `[4.8]`

- Say the rule as a musician would; the number stands beside it, never in
  it. Be specific only at a boundary — where two readings both fit — and
  name both. Every rule states its never; a number that refuses is a
  decision too, measured on both sides on marks Sean has judged.
- **Boxes identify; the ink is read.** Every value a fix touches — place on
  the staff, size, kind, owner, where it starts and stops — is read from the
  mark's own ink; a box only says where to look. A brief names where each
  value is read today (`flow_map --mark X`); a report says "ink" or "box"
  for each; a fix that still answers from a box's centre, edge or size is
  not finished. `[4.9]`
- **Join and separate by ink too**: a stem joins the head whose ink it
  touches, a beam the stem whose ink it meets; never by box edge, centre or
  overlap. `[4.10]`
- Sean's words are quoted with what they answered; our reading is labelled
  ours, goes up one level only and is put back to him in a musician's words
  before it is a page fact. `[4.11]`

---

## 5. Page conventions every lane needs

`docs/page-facts.md` is the one home of a page convention, with Sean's words
and dates. Page facts and DECISIONS never quietly disagree: a ruling that
changes a fact updates `docs/page-facts.md` in the same commit with its SCOPE
(general or a named publisher/score/staff kind); a lane that finds them
disagreeing stops and asks Sean, never picks a winner. `[5.1]`

The ones that cost lanes weekly `[5.2]`:

- A whole rest means the BAR whatever the meter. A meter or key change is
  printed on every staff at one bar and HOLDS until the printed return;
  where the bars overturn a carry, a return was MISSED: label and mark,
  never switch silently.
- Stems: up → right, down → left. On a wind staff every note on one stem
  shares one written value; on a string staff they may differ; a whole note
  has no stem. An arc is OVER its notes, a hairpin BETWEEN; of stacked arcs
  the nearer is the tie.
- **The ledger lines name the owner** and place a far head, over the stem
  where they disagree; "no rungs either way" is OUR failure — abstain and
  count it.
- **Measure against the staff LOCALLY** (the subject's x, its own bar's
  lines), never a staff-wide value.
- Litolff MERGES and Breitkopf SHATTERS: an ink component is not a mark. A
  cell index restarts per system: key a bar on (page, system, cell).
- A word between the staves of a brace names every staff in it, each with
  its own crook; a brace alone names nothing. The condensed count cannot
  come from the page.
- Two witnesses off one raster fall silent together; a second witness comes
  from a different source.

---

## 6. How a session works

**Look before you ask or measure.** Check yourself against Sean's past
answers: `python3 -m tools.omr.staged.judged score REC --doc litolff|brahms`.
Before a question reaches Sean, look for his answer:
`python3 -m tools.docindex sean <words>`, then grep `docs/page-facts.md` and
DECISIONS. When a ruling changes a page fact, every lane whose code reads it
re-tests before its next measure. `[6.1]`

**Compare like with like**: reader to reader, or exported file to exported
file, matched by place (never by box id alone) — never one arm's verdict
against the other arm's file. A baseline comes from the same stages, pages
and tree apart from the change; one that no longer reproduces is re-run. `[6.2]`

**Where.** A worktree off `origin/main`, never the main checkout; symlink
the four root assets first (`docs/running.md` §1). A lane agent works in the
Agent tool's own isolated worktree; an edit a hook refuses is reported,
never redone through a shell script. Never `git checkout` a dirty file;
never bare `git stash`. Claim a ROADMAP number by pushing its row to main
before building; fence lanes by FUNCTION NAME when two touch one file. `[6.3]`

**Lean lanes, one shared box.** Up to 4 lanes at once; one large gather at a
time; the fast tier at ≤ 4 workers; commit and push at each milestone;
landings, answer-recording and crash recovery go to a fresh small agent,
never by resuming the big lane agent. Machine time is free, context and
tokens are not: a proven narrow change gathers only the pages it touches,
the full frozen sample runs once per round, long runs are unattended scripts
that write a small summary. Never `pkill -f llama-server`. Sean runs the
overnight re-gather; never ask about it. `[6.4]`

**Evidence.** Prove a lane cheaply — tests + one page or record + crops. A
change is proposed to Sean before dispatch: one plain question, what each
crop colour means, no tables. Blind tiles carry nothing of ours; a tile
shows one staff from the WRITTEN file with a thin box sized to the mark, and
everything the answer needs; his answers go in `answers.json` and a
DECISIONS line. A GATHER claim is proved by what it CAPTURES, not by a full
re-gather. Each brief names what was already tried on its symbol
(`python3 -m tools.docindex mark <mark>`, `docs/ink-rules.md`, page-facts §5). `[6.5]`

**Apply a ruling in the stage where its fact exists**: a GATHER reader cannot
use an answer filed later; connect it at ADJUDICATE. `[6.6]` **Name the rule
that owns the value**: a brief names the page fact or DECISIONS line that
owns each value its lane may change — pitch, owner, value, kind — and the
lane checks its change against that rule before measuring it. `[6.7]`

**No lane without proof of reach.** A lane opens only on three lines written
in its ROADMAP row by a one-hour PROBE that builds nothing in the pipeline:
(1) ONE ink situation counted both ways — lost and right — on both
publishers' truth pages, by the reader's own rule (never an overlap count, a
look at a crop, a category of his truth, or a map the probe builds: ink
claims come from `claim_readout ink`); (2) the rule in a musician's words
with its never; (3) a dry run on every lost and every right case: reads X,
changes 0 right, invents 0. The lane's size is X. Leftovers go back to the
loss ledger (ROADMAP 2.601), never to another round on the same lane; the
next lane is chosen from both publishers' ledger, and **every loss is
counted by what caused it** — its first cause with everything that hangs on
it, never the kind of mark. `[6.8]`

**Landing.** Every lane report is a ledger: check its claims against the
tree before believing it. Merge main first. A landing measures nothing new:
once the lane's own gathers, Sean's tiles and judged right→wrong 0 are in,
the gate is the fast tier on the merged tree and nothing else — gather again
only the pages touched by a merged-in change to the lane's own functions; a
landing past an hour stops and the manager decides. A session ends by
updating its ROADMAP line and adding one entry to `version_memory.md` — not
a handoff. `[6.9]`

**Three test-time rules.** (1) The whole fast tier runs ONCE for all lanes
ready together, at their shared landing on the merged tree; a lane lands
once, never rule by rule; a lane runs its symbol's test set ON and unset
(unset proven by a byte-identical exported file) and the registry and flag
checks; a failure in the shared run is traced to its lane and that lane is
dropped. (2) Before any page read a lane replays each rule ALONE against
Sean's judged answers (on only the bars it fires on, `[6.12]`) and
drops what fails; the page read comes LAST, once, for all landing lanes,
every new switch ON against off, and is the proof; a
right→wrong is traced to its lane. (3) At most three lanes are in their test-and-read phase on the
machine at once. `[6.10]`

**Tests.** `pytest -m "not slow" tools/omr/tests` is the fast tier; a new
file whose code names `library/`, `omr-weights`, a venv or a `.pdf` goes
slow silently until measured. Do not edit `tools/` while a suite runs.
`python3 -m tools.omr.staged.check` — the open-findings number must go down. `[6.11]`

---

## 7. The detector in one paragraph

A box the detector never drew has no subject; no stage can repair it.
Fine-tuning deletes classes in the last layer, so production is a grafted
head (`docs/detector.md`); never load `phase-j-mix`; never erase staff
lines before the detector; weights route by input domain. New weights are
tested `--through adjudicate` against a copy of production. `[7.1]`

---

## 8. Where everything else lives

| read | when you need |
|---|---|
| `docs/find-an-answer.md` | the front door: each kind of question, and the one place or command that answers it |
| `python3 -m tools.docindex` | the index, read fresh from the documents on every call: `sean WORDS`, `mark KEY`, `lane N`, `probe XX`, `losses`, `waiting`, `switch OMR_X`, `dead WORDS`, `toc PATH` |
| `docs/rules.md` | the history of every rule in this file: Sean's words, dates, the cases |
| `docs/running.md` | setup, worktree symlinks, every CLI, the small/full re-gathers, the web app, deployment |
| `docs/staged-internals.md` | the record model, scopes, adjudicators, EVALUATE/INFER/EXPORT, the derived checks and their blind spots |
| `docs/data-flow.md` | where every mark is read and where it goes, with its gaps (generated: `python3 -m tools.omr.staged.flow_map --mark X` / `--quantity Q.X` / `--consumer F` / `--gaps`). Read a mark's block before changing its reader; rerun the generator at every landing |
| `docs/page-facts.md` | every engraving/plate convention with Sean's quotes and dates |
| `docs/measuring.md` | the acceptance set, A/B rules, test tiers, flags |
| `docs/ink-rules.md` | every old rule, sorted by kind, with fires and fate (generated) |
| `docs/data-sources.md` | library, rosters, dossiers, fact sheet, conventions registry |
| `docs/detector.md` | weights, labels, fine-tuning facts, labeling UI |
| `docs/flags-2026-09.md` | the verdict on every flag |
| `docs/<stage>-sequence-*.md` | the order inside each stage |
| `docs/plan-2026-09-22-from-here-to-a-finished-score.md` | why the roadmap looks as it does |
| `docs/plan-2026-10-12-inference-principles.md` | READ/GUESSED/UNREAD and the cost-of-error bar |
| `benchmarks/<name>/FINDINGS.md` | every measurement, one directory each |
| `docs/chronicle-2026-09.md` | May–Sept history; search it, never brief from it |
| `docs/claude-md-migration-2026-12-24.md`, `docs/claude-md-migration-2026-10-13.md` | where each line of an older CLAUDE.md went |

```
tools/omr/staged/      product pipeline     tools/omr/            shared readers + frozen legacy
tools/omr/tests/       tests (fast tier)    tools/omr/training/   datasets, training, head surgery
tools/omr/annotate/    labeling UI          tools/library/        score library + IMSLP provenance
tools/docindex/        the documentation index (reads the documents; keeps no copy)
data/dossiers/         97 per-work facts    data/hand-truth/      Sean's labeled pages
benchmarks/            FINDINGS per lane    out/print/            crops and blind tiles for Sean
library/, omr-weights/ gitignored, machine-local       backend/, frontend/   the web app
```

`PROJECT_BRIEF.md` is the short "what and where"; `version_memory.md` the
change log; `PROJECT_STATUS.md` and `NOTES.md` are frozen history.
