# Running ReEngrave

Setup, the two pipelines' CLIs, re-gathers, the web app and deployment.
Moved out of `CLAUDE.md` §5, §11 and §12 on 2026-10-13
(`docs/claude-md-migration-2026-10-13.md`). Read this when you need to run
something; `CLAUDE.md` holds the rules.

## 1. Setup

```bash
cd /Users/seanjohnson/Desktop/ReEngrave
docker compose up -d                 # web app at http://localhost, API :8000
docker compose logs -f backend
docker compose build backend && docker compose up -d backend   # after code changes
```

`docker compose restart` does not pick up `.env` changes; `up -d` does. Admin
bypass of the payment gate: `ADMIN_EMAILS=you@example.com` in `backend/.env`.
Hot-patch: `docker cp <file> reengrave-backend-1:/app/<path> && docker
restart reengrave-backend-1`.

Weights are gitignored under `omr-weights/`, mounted into the container:
`deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt` (scan production),
`deepscoresv2-yolov8l-imgsz2048-ft-30ep.pt` (engraved, by routing),
`deepscoresv2-yolov8l-hollow-ft-2026-09-03.pt` (prior). Never load
`phase-j-mix`.

### A lane agent works in the worktree it was started in (2026-10-29)

A hook lets an agent Write/Edit only inside its own session's worktree, so a lane that makes its own with `git worktree add` gets every edit refused. Start lane agents with the Agent tool's `isolation: "worktree"`; inside it, `git fetch && git switch -c lane-X origin/main` and `git push origin HEAD:lane-X`. An edit that is refused is reported, never redone through a shell redirect or script.

### A git worktree has none of the four repo-root-relative assets

Symlink all four or the scan side fails while the engraved side looks healthy:

```bash
ln -sfn /Users/seanjohnson/Desktop/ReEngrave/.venv-surya .venv-surya
ln -sfn /Users/seanjohnson/Desktop/ReEngrave/.venv-omrned .venv-omrned
ln -sfn /Users/seanjohnson/Desktop/ReEngrave/tools/omr/training/data/weights tools/omr/training/data/weights
export OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python
```

The library (`library/`, 6.4 GB) is machine-local and resolves to the main
checkout from any worktree.

### Cloud sessions

A cloud container has no weights and no library and can only re-export or
re-adjudicate a committed record. **Its clone is SHALLOW** (121 commits from
2026-10-01 on the 2026-10-07 audit): `git log -S`, `--follow` and blame
bottom out at the graft, so rule 1's brief needs `git fetch --unshallow
origin main` (or a blobless bare fetch into the scratchpad) before any "when
was this added" or "not merged" claim (0.8 found 41 such rows on main).

## 2. The staged pipeline (product path)

```bash
python3 -m tools.omr.staged score.pdf --pages 0-2 --weights omr-weights/<file>.pt --out rec.json
python3 -m tools.omr.staged score.pdf --pages 0 --weights <...> --musicxml out.musicxml
python3 -m tools.omr.staged score.pdf --pages 0 --weights <...> --musicxml out.musicxml --lilypond out.ly --pdf out.pdf
python3 -m tools.omr.staged score.pdf --pages 0-2 --weights <...> --against legacy.omr.json
```

Options: `--pages`, `--weights`, `--dpi`, `--conf`, `--imgsz`, `--out`,
`--against`, `--musicxml`, `--lilypond`, `--pdf`, `--no-surya`, `--no-ocr`,
`--work-id`, `--sheet`, `--no-roster`, `--movements`, `--progress`,
`--through <stage>`.

- ROADMAP 2.758: a computer-made PDF in a music font we know is read from its
  own characters and lines (`tools/omr/vectorpdf`), no weights needed, a whole
  symphony in under a minute; the first line printed says which reader ran and
  why. Movements are parted by themselves (`out-mvt1.musicxml`, ...), `--out`
  is a report, not a staged record, and the `.ly` comes from `musicxml2ly`.
  `--as-picture` reads it like a scan. By hand:
  `python3 -m tools.omr.vectorpdf score.pdf --out-dir DIR [--pdf]`.
- ROADMAP 4.2: `--movements "1:0-11,2:12.1-20"` names movement boundaries by
  PDF page (or `page.system`); a meter/key carry never crosses one, and
  `--musicxml`/`--lilypond`/`--pdf` then write one file per movement
  (`out-mvt1.musicxml`, ...). `tools.omr.staged.export` takes the same option
  to split an existing record with no re-gather. Omitted, a document is one
  movement.
- `--pdf` compiles the `.ly` with the `lilypond` binary (reusing
  `--lilypond`'s own text when both are given); `lilypond` absent still
  writes the `.ly` and exits 0.
- There is no `--dossier` and there will not be one: a dossier reaches the
  pipeline only through a human-confirmed fact sheet (`--sheet`,
  `docs/data-sources.md`), so the measurement path is structurally unable to
  consume a truth file.

Operational facts worth more than they look:

- Run a long gather WITHOUT `--musicxml` and export separately: the CLI
  imports the exporter AFTER the gather, so an edit to `export.py` mid-run
  reaches it, while an edit to an already-imported module does not. Land
  every edit before the run; the provenance stamp names the tree that
  FINISHED, not the code that ran.
- Cost on a scan: ~93 s/page with the margin-label rungs, ~20 s/page more
  with the direction-word reader (3-36 s, 2026-10-08; it was 267 s before
  the width-scaled token cap), which now runs on scans -- the switch that
  skipped it was removed 2026-12-25 (ROADMAP 2.655). Unattended: `OMR_SURYA_KEEP_ALIVE=0`
  so the run owns its own processes. **Never `pkill -f llama-server`** -- the
  resident server is shared with other sessions; use
  `python3 -m tools.omr.staff_labels_surya --stop` only when nothing else is
  reading.
- A record with the ink layer is ~115 MB/page on Breitkopf; ROADMAP 1.1
  persists the ink summary instead. Read a record file ONLY via
  `record_io.load_record` (ROADMAP 1.1b pools in the file).

Other staged commands:

```bash
python3 -m tools.omr.staged.check                     # every derived check, one number
python3 -m tools.omr.staged.export rec.json --out out.musicxml
python3 -m tools.omr.staged.trace --run rec.json --subject glyph/1/0/2/4/1
python3 -m tools.omr.staged.trace --run rec.json --family note
python3 -m tools.omr.staged.readout show rec.json --page 3 --staff 2 --cell 4 [--through gather] [--format jsonl|csv]
python3 -m tools.omr.staged.readout diff base.json arm.json --arm code|weights [--family note]   # GATHER+ADJUDICATE only
python3 -m tools.omr.staged.readout html arm.json [--against base.json] --out page.html        # the print, coloured per stage
python3 -m tools.omr.factsheet draft score.pdf --record rec.json -o sheet.json
python3 -m tools.omr.factsheet show sheet.json
python3 -m tools.omr.acceptance_quick --doc beethoven5-litolff [--against other.record.json]  # the SMALL re-gather; add --full for the exported second view
```

`readout` (ROADMAP 1.5) only reads a record: it refuses one whose GATHER
holds no glyph (a gather run without `--weights auto`) and matches two runs'
symbols by box overlap, never by glyph index.

**Prove a page-wide reader change in minutes (ROADMAP 2.632).** A change to a reader ON the page-wide pass (a
claim step from the clef on, or the two readers after it) is proven on a lane's own `--through gather --out`
record, not by a fresh page read:

```bash
python3 -m tools.omr.staged.claim_order_replay --list-steps          # the steps, in order, what each reads and files
python3 -m tools.omr.staged.claim_order_replay --record X.gathered.json --from gather_page_tremolo --out Y.gathered.json \
    [--page N] [--changed-switch OMR_NAME ...] [--force]
```

It re-runs that step and every step after it on each page (the steps before it are re-run too and must give the
record's rows back), keeps every other row, and writes a gathered record in the same format; go on with the usual
re-adjudicate + export. It REFUSES, saying why, when code that runs before the step differs from the record's commit
(derived from the source, not a list), when any `OMR_*` setting differs from the record's other than the ones named
`--changed-switch` (and a named switch that code before the step reads), on a dirty record, or when the page cut
again from the PDF / cell map does not give the record's staff geometry, barline columns, page strokes and stroke maps.
`--force` goes on and stamps `provenance.replay.proof: false`. The OCR and roster steps are never re-run (their saved
rows are filed again). Not covered: a change to a reader BEFORE the pass or to the boxes (a fresh read), cross-page
readers. A replay of an unchanged tree gives the record back row for row (wall-clock and memory keys aside) and a
byte-identical MusicXML (ROADMAP 2.632's control, both publishers).

**One command (ROADMAP 4.1, merged 2026-09-28; the whole-work gate not yet run -- see its ROADMAP row):** `python3 -m tools.reengrave
import <work_id> [--edition ID] [--movements SPEC] [--yes] [--dry-run]` ranks
editions (`build_wishlist`'s logic), uses a held one or opens IMSLP for the
one click and watches `~/Downloads`, then runs `tools.omr.staged` per
movement into `out/<work_id>/`. Never defeats the IMSLP download gate.

**Does this change work?** Before a page read: `python3 -m tools.omr.staged.does_it_work --on OMR_X` (`docs/measuring.md`, "Does it work?").

## 2b. The lane report (ROADMAP 2.188; the one command every lane reports with)

```bash
python3 -m tools.omr.staged.lane_report --flag OMR_X --out out/lane-report/2.NNN          # OFF=0 vs ON=1
python3 -m tools.omr.staged.lane_report --flag OMR_X=2 --flag OMR_Y=0:1 --plates litolff --out DIR   # ON=2 ; OFF=0 ON=1
python3 -m tools.omr.staged.lane_report --out DIR                                          # no flag: OFF==ON, must print "NOTHING CHANGED"
```

Runs the tree OFF and ON through EXPORT on the **frozen page sample** (`benchmarks/lane-report/sample.json`, 8 pages per
plate drawn once with seed 2188 from the 20261020-night records and replayed from the night named by `lane_report.DEFAULT_TAG`
= `20261029-night` (ROADMAP 2.244: no `--tag` to remember; a `--tag` with no record raises), plus each plate's opening page
loaded for its meter/key, never counted). **Litolff is the FULL-SIZE scan (ROADMAP 2.689, Sean 2026-12-26 "Drop it entirely"):**
`--plates litolff` reads imslp575951 from its own night `PLATES["litolff"]["default_tag"]` = `20261226-night` (slices under
`lane-report-slices-20261226-night/litolff-fullsize/`), on the sample's pages carried by place from the pocket draw
(full-size page = pocket page - 1: pages 1,3,5,7,8,9,10,15, opening page 0); its judged answers are the carried ones (doc
`litolff-fullsize`) and its bar truth `litolff-fullsize`. A pocket slice, arm or shared baseline is REFUSED by name. No
full-size cell-map master exists yet: build one (`python3 -m tools.omr.staged.cell_map build` on the full-size pdf) before the
first `--cell-map master` gather of it., one fresh process per (plate, arm), `--workers N` (default 2, max 4). It prints, per plate, what changed in
the exported MusicXML by kind (`+` gained `-` lost `~` changed; notes, rests, accidentals, dots, flags, beams, ties, slurs,
articulations, fermatas, ornaments, tuplets, note values, pitches, blue marks, dynamics, wedges, words, clef/key/meter), red bars,
the OFF==record control, and Sean's judged answers going right->wrong / right->gone / wrong->right; and writes
`DIR/tiles/` (12 tiles + `sheet.png`, neutral orange box, seed `--seed`, default 2188), `DIR/key.json` (outside the tile
folder), `DIR/report.txt|json`, `DIR/work/` (each arm's MusicXML). **Stage:** `--from auto` (default) replays the saved GATHER
rows through ADJUDICATE..EXPORT (`adjudicate`); a flag named in a GATHER module (`gather.py`, `positions.py`, ...) is re-gathered
for both arms (`gather`, the detector, slow); `--from adjudicate` on such a flag is refused. A flag named nowhere in the tree is
refused unless `--allow-unknown-flag` (the can-it-fail control). The first run cuts the sample pages out of the 8.8 GB Brahms
record (streamed, one reader at a time under `.record-load.lock`) into `library/_shared-records/lane-report-slices-*`. Wall time:
about 16 min for both plates at 2 workers (Brahms is ~13 min an arm). The sample is frozen: `lane_report sample` refuses to
re-draw without `--force`, Sean's word.

**Shared OFF reading (ROADMAP 2.328; Sean 2026-11-19).** A GATHER lane (`--from gather --cell-map master`) used to re-read the 16 sample pages twice, change off then on (about 4 h with Brahms). The OFF reading is the same for every lane whose tree is main plus its own flagged-off change, so it is read once per main commit and saved, machine-local, under `library/_shared-records/sample-baselines/<main commit>/<plate>/` with a manifest (main commit, tree hash of `tools/omr`, plate, exact page list, tag, cell map, every `OMR_*` env var, date).

- Make it (the manager, once per main, on a CLEAN checkout of a main commit with the machine free): `python3 -m tools.omr.staged.lane_report --make-baseline --from gather --cell-map master --plates litolff,brahms --out out/lane-report/baseline-<main sha>` (it refuses a dirty `tools/omr` or a HEAD that is not on `origin/main`; if the flag you will test already exists on main, add `--flag OMR_X` so it is read at its OFF value).
- Use it (a lane): the usual command plus `--baseline shared --check-page litolff:1 --check-page brahms:5` (pages from the frozen sample; one per plate; a shared baseline saved before ROADMAP 2.689 read the pocket Litolff and is refused for `litolff`). The tool first reads that ONE page with your flag off on YOUR tree and compares it with the shared reading; only if they are identical does it read just the ON arm.
- It REFUSES, prints `SHARED BASELINE REFUSED ... reading this lane's OWN off arm` with each reason, and reads its own OFF arm as before, when: the baseline commit is not an ancestor of your HEAD; your branch has merged a later main commit that touches `tools/omr`; the page list, plate, tag, cell map or `OMR_*` environment differ; a saved file is missing or changed; the flag already existed on the baseline tree without its OFF value recorded; the check page differs (the report says which kinds) or holds no written mark; or there is no `--check-page` for that plate. Your own change under `tools/omr` is allowed (it is the change under test), and the check page is what proves it is flag-off identical.
- The report's control line names the baseline's main commit, its date and the check page's result. Without `--baseline` nothing changes.

**Changed places nobody has judged (ROADMAP 2.244).** The report also prints, per plate, `NOT JUDGED: N changed places no tile of
Sean's covers` (by kind; every place in `DIR/unjudged.txt` as plate, page, system/staff/cell, kind, side, value). A judged tile
covers a change only if it is on the same page, its box overlaps the change's box (same cell, for a tile that has a `position`),
and its question speaks to that kind (a value tile covers a note's value, not the accidental in front of it). `--unjudged-tiles N`
(<= 12) cuts blind tiles for them into `DIR/unjudged/` (`tiles/`, `key.json` outside, one orange box, the plain question in the README).

**Judged tiles are matched by PLACE (ROADMAP 2.244).** A tile with a `position` (page, system, staff, cell, page box; every
lane tile since 2.231) is found in each record by that cell plus an overlapping glyph box of the same kind, then scored at the glyph
key found there; the id is only a tie-break. A tile with no position keeps the old key. `judged score REC --doc litolff` (on a full-size record: his answers carried there, doc `litolff-fullsize`; a pocket record is refused) prints
`matched: by place N (K at another id than asked) | by id key, no position M | position but no mark here P`; `--by key` is the old
rule; `--derive-position` gives the old mark-sized tiles the position their key and box name and lists every tile that scores
differently by place than by key.

**Several lanes, one test (ROADMAP 2.244).**

```bash
python3 -m tools.omr.staged.one_test --flag OMR_A --flag OMR_B=2 --flag OMR_C --out out/one-test/DATE \
    [--plates litolff,brahms] [--from auto|adjudicate|gather] [--cell-map master] [--tiles 9] [--unjudged-tiles 12]
```

Merge the lanes' branches into ONE tree first, then run this on that tree. It runs the frozen sample once per arm -- `base` (every
flag OFF), `only-<FLAG>` (each alone), `all` -- on the same stages, cells (`--cell-map master`), detector cache and OCR, and prints
per arm the three measures against `base` (file change by kind, judged right->wrong and unwritten->wrong, changed places not
judged), then INTERACTIONS: the places where `all` differs from the union of the singles, and the judged right->wrong only the
combination causes. One blind sheet is drawn across the lanes and the interactions (each key names the tile's arm). The first
output line is the CONTROL line (tree + uncommitted-change hash, stage, night, pages, cells, detector cache, OCR); the command
RAISES `ArmMismatch` instead of comparing arms that differ in any of them (`--reuse` re-reads and checks the arms under `DIR/work`).

**Read the page once (ROADMAP 2.189).** `YoloDetector._predict` is the one seam to ultralytics' `predict`
(`tools/omr/detector_cache.py`). With `OMR_DETECTOR_CACHE=DIR` (or `python3 -m tools.omr.staged ... --detector-cache DIR`) it stores, per
model call (every pass: production cell, 2.172 views, 2.179 stem-end, rescue floors, `detect_image`, the second weights, routed weights),
the head tensor's CANDIDATES -- every anchor whose best class beats the conf floor -- BEFORE NMS, and on a hit re-runs the same
`non_max_suppression` + `scale_boxes` with the caller's `iou` / `agnostic_nms`. So a lane that changes how boxes are merged, NMS'd
(IoU, class-agnostic within a family), or anything after, is served from the cache and equals a fresh read. It cannot serve a lane that
changes the conf floor, the crop the model sees (pixels, `imgsz`, view, shifts, anti-alias), the weights, or multi-label NMS: those are a
MISS (the key is sha256 of weights-file hash, ultralytics+torch versions, device, conf, imgsz, shape/dtype/pixel-hash of every image), never
a reuse. A corrupt, partial, mismatched or checksum-bad entry RAISES `DetectorCacheError`. `lane_report --from gather` uses one shared,
persistent cache (`library/_shared-records/detector-cache`, gitignored; `--detector-cache DIR|off`) for OFF and ON and for every later run
on the frozen sample; the first run of a sample page reads it, every later one does not. `LANE_REPORT_SAMPLE=file.json` points the report at a
smaller page list (a control; the report says it is not the frozen sample). Cache OFF unless a dir is given; each process prints
`detector-cache: N hit, M miss, ... MB` on exit.

**A page-read script passes it (ROADMAP 2.768).** `python3 -m tools.omr.staged` and any script that calls it read without the saved
answers unless told. Pass the one flag, with the shared directory's absolute path so that every worktree uses the same one:
`--detector-cache /Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/detector-cache` (a landing runner that deletes `OMR_*`
from its environment takes `OMR_DETECTOR_CACHE=<that path>` among its `KEY=V` arguments instead). New weights, a different render of
the page, a different crop, `imgsz` or conf floor, or another ultralytics or torch version is a miss and is read fresh. The process
prints `detector-cache: N hit, M miss` on exit: a second read of the same pages should say 0 miss.

**A score's words are learned before it is read (ROADMAP 2.756, ON).** Once per score, and again after the words reader's own source or the lexicon
changes: `python3 -m tools.omr.staged.word_store build SCORE.pdf` (one process, about half an hour for an 87-page score). Where no store fits, the read
knows only its own pages' words, prints that it has none and files it on the record.

**Read the same cells (ROADMAP 2.231, the master cell map).** Cells are cut fresh in every gather, so an upstream staff or
barline change moves them and two arms can read different cells. A MASTER (`tools/omr/staged/cell_map.py`, machine-local
under `library/_shared-records/cell-maps/<pdf-sha16>-dpi600/`, gitignored) freezes per page every staff, barline, the
page-wide columns and every cell's box and line ys, plus a sha256 of every pixel array, with a version tag naming the cells
(`cm-...`). `python3 -m tools.omr.staged PDF --pages ... --cell-map library/_shared-records/cell-maps` (or `lane_report
--from gather --cell-map master`) LOADS the cells instead of re-cutting: no `detect_staves`, no barline pass; the cells are
cut at the stored boxes and proved hash-equal to the master; a pdf/dpi/page the master lacks, a render that differs, or a
cut that does not reproduce RAISES (`CellMapError`), never re-cuts. The record's provenance names the master
(`provenance.cell_map`); lane tiles' `key.json` carry `cell_map` and `position` (page, system, staff, cell, page box).
`cell_map build PDF --pages ...` writes a master (a page that cuts differently is refused without `--force`: rebuild only
deliberately, after a staff/barline change lands); `cell_map moved PDF --pages ...` lists every staff, barline, column and
cell (`p s st c`, old -> new) the CURRENT tree cuts differently -- a lane whose job is cells reports this; `cell_map verify`
is the same with exit 1 on any difference; `cell_map against-record PDF REC` checks a master against a record's
`cell_box`/`staff_lines` rows. Findings: `benchmarks/master-cell-map-2026-10/FINDINGS.md`.

**Capture readout (ROADMAP 2.236).** `python3 -m tools.omr.staged.claim_readout REC [--pages 0,4] [--truth auto] [--tiles DIR] [--out DIR] [--env OMR_ARC_CLAIM=0]` says, per page, how much of the page's dark ink (px and share) is claimed once, twin-claimed (one kind, two boxes), contested (two kinds, `settled` or `open`) or unclaimed, by owner kind, with the strokes of the padded cells de-duplicated in page pixels (module doc: the master cells are re-cut, matched stroke for stroke to the record, and OR-ed into one canvas), and ranks GATHER's to-do list. REC is a lane-report slice (`brahms:20261029-night`, `litolff:20261226-night` -- the full-size slices since ROADMAP 2.689), a slice directory, or a `.record.json` under 5 GB (cut once, GATHER rows only, into `library/_shared-records/claim-readout-slices-*`); the 19.6 GB Brahms record is refused. `--truth auto` scores each of Sean's labelled boxes (aligned hand truth, same master) as right / nothing / wrong kind / split; `--tiles DIR` writes 12 tiles of the biggest unclaimed or contested ink (one staff, one thin box, key.json beside the folder). `claim_readout controls REC --page N` runs the controls that can fail (the arc register drops with `OMR_ARC_CLAIM=0`, a planted double claim shows contested, an identical copy of the rows reads identically, and the re-run stroke owner equals the record's saved verdicts where it holds them). About 15 s a Brahms page, 60 s a Litolff page, one process, no OCR server. **Claim-order check (ROADMAP 2.241).** `python3 -m tools.omr.staged.claim_order REC [--pages ...] [--tiles DIR] [--env NAME=V]` (also `claim_readout order ...`) lays the page-claim order (staff, barlines/brackets, clef/key/meter, words/dynamics, arcs/hairpins, whole rests, heads, stems/beams/flags, accidentals, rests, dots) over the same canvas and classes every piece of ink as ORDER-OK, EARLIER-UNREAD, ORDER-VIOLATION (a later layer owns ink an earlier one read, by pair), OPEN, SPLIT-ACROSS-CLAIM (a clef or bracket the stroke map cut) or NO-READER; `claim_order controls REC --page N` runs its controls, `claim_order tip` (from a tree with the 2.239 split) its clef-tip control, `claim_order merge-tiles OUT pool.json...` cuts 12 tiles over plates.

**Loss ledger (ROADMAP 2.601; CLAUDE.md section 6 "No lane without proof of reach").** `python3 -m tools.omr.staged.loss_ledger [--baseline latest|<commit>|none] [--read PLATE:PAGE:FILE.musicxml[:MINI-RECORD.json]] [--out DIR]` reads a SAVED read (the newest `sample-baselines/<commit>/` by default; a `--read` page, e.g. `litolff-fullsize:2` / `brahms:1` outside the frozen sample (a `--read litolff:` is the pocket truth and refused), replaces the baseline's reading of it) and writes `ledger.json` / `ledger.csv` / `summary.txt` (default `out/loss-ledger/<commit>/`): every truth item `bar_truth score` calls not right, each first loss with the stage WE first lost it, the reader and its reason word (from the mini-record, symbols and arc extra only, matched by place), grouped by (kind, stage, reader, reason) with both publishers side by side, and the fields the saved read lacks. Read-only; streams the mini-record; about 10 s and under 1 GB for both plates. A page with no record is "not traceable"; where the record cannot say, "cannot tell" and the missing field. Since round 2 an arm's mini-record also keeps, as its last key `lean_reads`, the reads that name a stage (`lane_report.LEAN_GROUPS`: accidental, pitch, mark reading, words, ink reads with no box, arc trace, articulation, slash, clef, rest refusal; on the counted pages, without the evidence lists), and `.extra.json` is written even when empty; an older read still works and says "cannot tell". `loss_ledger companion --pages litolff:2,brahms:1` (lane_report plates: `litolff` is the full-size scan, whose p2 is the pocket p3), run on the same clean main commit right after `lane_report --make-baseline`, reads Sean's truth pages outside the frozen sample the same way and saves them in `<baseline>/<plate>/companion/`, which the ledger then reads by default.
**Note journey (ROADMAP 2.679).** `python3 -m tools.omr.staged.note_journey read --plate PLATE --pages 1,4 (--written PREFIX [--record REC.json] | --gathered GATHER.json | --record REC.json --export) --out DIR` writes one row for EVERY note of Sean's answered bars on those pages (`journey.PLATE.pN.jsonl`, with `extras.*` for notes of ours he does not have and `summary.*`): for the note's existence, pitch and length, what each stage held against his answer -- RIGHT, OPEN-WITH-HIS, OPEN-WITHOUT-HIS, WRONG or SILENT at GATHER (each reader named), ADJUDICATE, EVALUATE, INFER (with EVALUATE's second pass) and EXPORT (read off the written note itself) -- the first stage that had his answer, every stage where it changed with the row that changed it, and one story phrase. `--written PREFIX` uses an exported read as it stands (`PREFIX.musicxml`, `.mini-record.json`, `.symbols.json`; with `--record` the page rows are cut from the saved record in a stream and kept as `PREFIX.rows.pN.jsonl.gz`); `--gathered` re-decides a saved gather of a few pages on this tree (never a movement). Every page is RECONCILED with `bar_truth score` note by note and the run exits 1 where they differ. `note TABLE --page P --who Clarinet --bar 101 [--beat 0.5] [--pitch B4]` prints one row in plain words; `compare TABLE_A TABLE_B` lists the notes whose story changed and the first stage where; `analyse TABLE...` prints the funnel, held-then-lost by stage and rule, and not-right by first cause; `check-trace TABLE... --n 20` holds N rows per table against `trace.trace` of their marks; `cut TABLE --page P --bars Clarinet:101,... --out DIR` cuts a few bars into a small read that stands alone (the test fixture). A checking tool (`reach.NOT_A_STAGE`): it reads saved reads and changes nothing the pipeline does.

**Case book (ROADMAP 2.676; module doc `tools/omr/staged/case_book.py`).** A rule tried on Sean's answered bars from ADJUDICATE on, no page read: `python3 -m tools.omr.staged.case_book run --name v1 --drawer accidentals --env OMR_X=1` (unset against ON; per publisher reads / changes right / invents / other items moved; pictures and `summary.json` under the book's `runs/<time>-p<pid>/`); first prove the field is felt with `--case ID --plant SUBJECT:QUANTITY:DELTA` (NO EFFECT is "NOT a pass", rc 1). The time goes to deciding each bar's slice (20-50 s a bar, one core), not to loading. **Several bars side by side:** `--jobs 4` runs four children at once, each a chunk of one read's cases and one arm; the summary is the same as one after another (only times differ). A memory guard reads the largest peak this book's children measured for those reads (runs' `summary.json`, the admission) against `psutil` available memory less 2 GB, and says so when it lowers the number. **Several switch settings in one pass:** `--arm a:OMR_A=1 --arm b:OMR_B=1 --arm all:OMR_A=1,OMR_B=1` decides the unset arm once and prints one block per arm, in the order given (`summary.json` `arms`); every other `OMR_` switch stays unset; `--arm none:` is the unset arm again (must say NO EFFECT); a plant goes into every named arm, never the unset one. `admit --jobs N` uses the same workers. `build`, `admit` and `check-reference` hold the book's lock (`<book>/.manifest.lock/owner.json`) for their manifest write: a second writer stops with the owner's pid and age; a lock whose owner is gone is reported STALE and never removed by the tool. Never `admit` into or rebuild a book other lanes are reading. **When a lane uses it, and when not: `docs/rules.md` 6.12.**

**A new book version after every re-gather (ROADMAP 2.700; Sean 12-27: "Have the casebook auto-updated with every regather").** `python3 -m tools.omr.staged.case_book build-night --tag 20261226-night [--name v3] [--jobs 2]` cuts each of the night's two whole-movement records (`library/_shared-records/<doc>-mvt1-whole-<tag>.record.json`, streamed, never loaded whole) to a saved GATHER read of Sean's answered pages (every truth page of the edition, the headers of every system of every page, closure), builds and admits the book under the night's name (an existing version is never rebuilt in place), then PROVES it: (1) not stale (no GATHER commit since either gather; the night's pinned worktree guarantees it), (2) the arm `none:` (every `OMR_` switch unset against itself) on admitted cases of each publisher says NO EFFECT. It writes `<book>/night-summary.json` and prints one line; exit 0 only if both proofs pass. On any failure it logs, parks the new directory as `<name>.failed-<time>` and exits 1: the previous version is never touched, so lanes keep reading it. The night launcher runs it as its last stage (below). A lane should still prove its own tester can fail (`--plant`, or `--arm off:OMR_X=0` for a switch that is ON).

**Updating a book instead of rebuilding it (ROADMAP 2.700; Sean 12-27: "There should be a much easier way to update the casebook. Can't we just transfer changed notes to the casebook?").** `python3 -m tools.omr.staged.case_book update --from v3 --tag 20261230-night --name v4` cuts the new night's records, cuts each case's slice again from them and hashes its rows (`case_hash`: the slice's rows with every row id replaced by the row's place and rank, so renumbered ids do not count, plus his answers for the bar). A case whose hash is unchanged is CARRIED with its reference and admission as they are (its ids file is re-cut from the new read; `carried_from` names the older book); only the pages that hold a changed, added or re-answered bar are decided again (the page-in-context reference, the slow part), and only the changed and added cases are admitted again. It prints, per read, carried / redone / added / dropped and the pages decided and carried (also in the manifest's `update` and `night-summary.json`). An unchanged ADJUDICATE-to-EXPORT code is not checked: the reference and admission say what the page decided on the tree the case was built on (`built_on`); the proofs below say the new book is not stale for GATHER. `build-night` calls `update` when an earlier proved `light` book exists (`--from none` forces a full build) and falls back to a full build when the update fails; the failed attempt is parked as `<name>.failed-<time>`. **Light slices** (`slice_level: light`): a case carries its own page's system openings and first bars and those of the page where the meter template was last read and the first page that reads one (`light_header_pages`), not every system of every page of the movement (a whole-movement read made `book` slices of 98k Litolff and 280k Brahms rows; admission took 6-7 minutes a Brahms case). A case whose light slice does not reach the header its reference reached is refused as `header not reached`, counted, never helped by an injected value. `case_book relight --from v2 --name v2light [--limit-per-read 20]` cuts an existing book again at the light rule without deciding any page (reference kept, admission set to not tried, the old one kept as `previous_admission`) -- the way to measure it and to convert a book.

## 3. The two re-gathers

(Sean, 2026-09-30; `docs/measuring.md` §2 has the A/B rules.)

- **SMALL** (by day, iteration only): `python3 -m tools.omr.acceptance_quick
  --doc <beethoven5-litolff|brahms1-breitkopf> [--against other.record.json]`
  gathers from the movement's first page through the count page (never the
  count page alone -- a lone page loses the meter/key carry and misreports
  the hold-out count in both directions), in minutes, `--through adjudicate`
  by default. It never writes `current.json` and never substitutes for the
  overnight run.
- **FULL** (overnight, Sean runs it -- never ask): both movements,
  `benchmarks/acceptance/overnight/regather_20260930.sh` (`TAG=...`,
  `THROUGH=adjudicate` by default), compared by `compare_20261009.sh`. Only a
  through-infer full re-gather feeds `benchmarks/acceptance/current.json`.

  **The night launcher is in the repo (ROADMAP 2.700): `tools/omr/night/`.** `start.sh TAG SHA40 [both|litolff|brahms]` (manager) makes the worktree `.claude/worktrees/overnight-<TAG>` pinned to that commit (it must be on origin/main), copies `night.sh` and `wrap.sh` into the night's raw directory (`$RAW`, default `../ReEngrave-measure-raw-<TAG>/night`, so a running bash never reads a script that changes) and launches `wrap.sh` detached. `wrap.sh` holds the heavy-job lock for the whole night. `night.sh` keeps every safeguard of the 12-26 launcher: waits for the replay lock (`/private/tmp/claude-501/reengrave-replay.lock`) and for any `lane_report`; stops under 70 GB free at the start; refuses a worktree that is not the clean pinned commit; a disk watchdog (under 10 GB free kills the gather and writes `DISK_ABORT`); the gather per score THROUGH infer with `exit` and `'duration':` checks; `summary.txt`, `night.log`, `free_gb.series`; and `ALLDONE <status>` as the last line of `night.log`. LAST STAGE: only when every score of the night ended ok (status `ok`) and both records exist, it runs `case_book build-night --tag TAG` (log `$RAW/case_book.log`, one line in `summary.txt`); a failed case-book build is logged and never changes ALLDONE (`NIGHT_CASE_BOOK=0` skips the stage; a one-half re-run skips it). The copies of the 12-26 launcher outside the repo are history; the next night starts from here.

## 4. The legacy pipeline (frozen; benchmarks and the web app until Phase 3)

```bash
python3 -m tools.omr.transcribe score.pdf --pages 0-4 --out out.json --overlays-dir overlays/
python3 -m tools.omr.export out.json --format musicxml --out out.musicxml
python3 -m tools.omr.export out.json --format lilypond --out out.ly && lilypond out.ly
python3 -m tools.omr.training.orchestral_eval --omr-ned --record   # the engraved 11-work figure
python3 -m tools.omr.accuracy_record --check
```

The web app: `POST /api/scores/{id}/process/omr?omr_engine=local` ->
`backend/modules/local_omr.py` -> legacy `transcribe` + `to_musicxml`, capped
by `OMR_MAX_PAGES` (5); `omr_engine=staged` is wired (ROADMAP 3.3) but
`local` remains the default. Export: `backend/modules/export_module.py` ->
legacy `to_lilypond` -> `lilypond` binary. Review:
`backend/modules/claude_vision.py` renders MusicXML with Verovio, rasterises
the PDF, diffs each pair with Claude Vision, and a human accepts/rejects each
diff; `apply_corrections_to_musicxml` is a stub that adds an XML comment
(ROADMAP 3.4 replaces it with corrections filed as evidence in the record).
The `claude_vision` OMR engine (`claude_vision_omr.py`) is a secondary reader
and is not on the roadmap.

## 5. Web app internals

- Auth: JWT access (8 h) + httpOnly refresh cookie (7 d); `AuthProvider`
  wraps the app; axios auto-refreshes on 401.
- DB: SQLite via aiosqlite at `/app/data/reengrave.db` (Docker volume `db`),
  SQLAlchemy 2.0 async, models in `backend/database/models.py`. **No
  migrations** -- schema changes drop the DB (`docker compose down && docker
  volume rm reengrave_db && docker compose up -d`).
- Storage: `/app/uploads/{score_id}/...` (PDF, `{stem}.omr.json`,
  `{stem}.musicxml`, `snippets/`), `/app/exports/`, Gradus and comparison
  uploads under `uploads/gradus/` and `uploads/compare/`.
- Verovio is Python bindings, not a CLI; SVG -> PNG via cairosvg ->
  rsvg-convert -> inkscape.
- Payments: Vision comparison is $5/score or admin; Gradus, theory checks
  and local OMR are free. nginx `^~ /uploads/` must precede the static regex.
- Maestro theory layer (`theory_layer.py`, `maestro_bridge.py`) is host-side
  Node, off by default, not in the container.
- Frontend: React + Vite + React Query; pages under `frontend/src/pages/`;
  `docker compose build frontend` after any change (Vite bakes env at build).
- Known stubs: correction patching (above), the PDF crop in `DiffCard` (a
  placeholder; no PDF.js or Verovio in the frontend since 3.6d). The
  `audiveris_*` names were retired 2026-10-08 (3.6e).
- The stage review viewer (ROADMAP 3.4) cannot be opened from the app's
  browser pane on localhost; Chrome refuses port 5060 (`ERR_UNSAFE_PORT`).

## 6. Deployment

`scripts/setup-vps.sh`, `scripts/deploy.sh`, `docker-compose.prod.yml`
(Traefik, Let's Encrypt); 4 vCPU / 8 GB minimum.
