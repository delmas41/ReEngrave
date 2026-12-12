# 2.440 -- every counter says what it counts: a real loss, or bookkeeping (STAGED export report; counting and labelling only)

Registry `tools/omr/staged/counter_kinds.py`; test `tools/omr/tests/test_counter_kinds_2_440.py` (10); inventory `inventory.tsv` (one row per
counter: kind, evidence, the export-side literal that increments it, best effort). Read from code, the saved
`benchmarks/acceptance/overnight/20261210-night/current.json` and existing FINDINGS only: no page read, no gather, no lane_report run.

## Cause and process lesson
`augmentation_decided_but_unattached` misled three lanes (2.127 1,108; 2.234; 2.435/2.437 1,260, ~30 real) because the decomposition lived in a
FINDINGS file and the counter kept its name and its comment ("SHOULD BE RARE TO NEVER"). The same shape sits under `notes_not_written_total`,
`arcs_not_written_total`, `dot_role_not_placed_total`: a SUM of reasons that mixes bookkeeping with real misses, read as a loss. There was no
place where a counter said what it counted, so every lane re-derived it. LESSON: a finding about a counter belongs ON the counter (registry
`NOTES` / `real_part`), and a test refuses a counter that says nothing; a number that is read by a lane is labelled where the lane reads it.

## What was built
* Four kinds. LOSS: shown on the print or in a FINDINGS file (the test refuses a LOSS without `print:`/`findings:`). ROUTE: bookkeeping by its own
  definition (a box a page arc REPLACED, a path RETIRED, a duplicate, a twin) or shown. UNSORTED: not yet shown either way -- an abstention is
  UNSORTED, never ROUTE, because it can hide a real loss (2.127: ~65 of 596 ambiguous dots sit beside a plain head). COUNT (my addition to the
  briefed three): a population or what the file holds; without it ~280 populations would bury the 3 losses.
* Wildcards only for declared families whose members are data (mark kind in `claimed_by:*`, system key, `guessed_by_rule:*`, class names). A new
  REASON in an existing section, or a new section, fails the test (control: `dot_role_not_placed.augmentation_attached_by_ink` and a new section).
* Counter = `(section, key)` of the report's dict sections; a scalar/list/empty section is `(section, "<self>")`. By that definition the night export
  holds 533 (Litolff) / 569 (Brahms) counters in 62 sections; 590 distinct names. (The brief's 549 for Brahms is a different count of the same report.)

## How many (20261210-night)
| | LOSS | ROUTE | UNSORTED | COUNT |
|---|---|---|---|---|
| Litolff (533) | 3 | 28 | 216 | 286 |
| Brahms (569) | 3 | 33 | 254 | 279 |
The 3 LOSS are 2 numbers: red bars (`bars_written_red.bars`, repeated as `written.bars_written_red`; 237 L / 305 B; 2.435 print sample) and unread empty bars
(`unread_empty_bars.bars`; 102 L / 64 B; 2.435: Litolff 40/40 sampled are real hollow half notes; two Brahms "bars" are not bars). Everything else is
unproved as a loss -- including every `*_not_written` reason, which is the point: none has been shown on the print by reason name.

## Which past numbers were bookkeeping (from the findings, now on the counters as `real_part`)
* `dot_role_not_placed.augmentation_decided_but_unattached` Brahms 1,260 (= 1,108 on 20261013): ROUTE; ~30 real (2.437), 16 real-or-flag-curl (2.127).
  Brahms `dot_role_not_placed_total` 1,945 = ROUTE 1,260 + UNSORTED 685; Litolff 171 = UNSORTED 171 (it has none).
* `arcs_not_written_total` Brahms 17,908 = ROUTE 9,795 (replaced by a page arc, retired old path, old tie-pairing refusals) + UNSORTED 8,113; Litolff 3,791 =
  ROUTE 3,137 + UNSORTED 654. Over half is boxes a written arc replaced: not lost arcs (2.316/2.360 said so for the ranking; the export total still reads as a loss).
* `notes_not_written_total` Brahms 10,288 = ROUTE 1,279 (duplicates, twins, too_narrow 19/20, stem_end_ink_unladdered 14/15 not notes on the print) + UNSORTED 9,009;
  Litolff 4,163 = 909 + 3,254. 2.435: ~82 Litolff / ~177 Brahms of the "candidate lost" are not notes. `duration_narrowed` is filled by the verdict reason
  `beams_ambiguous` (2.427: about three quarters not notes) -- a label from the deciding verdict, not a population (also in `REASON_NOTES`).
* `direction_words_not_written_total` is NEGATIVE on Litolff (-15: `placed_but_not_rendered` -28): a net the exporter takes, not a count.
* `rests_duplicated_across_voices`: ROUTE in `balance` (a copy the exporter nets out) but UNSORTED in `written`: 2.435 found a rest copied into a PHANTOM voice is a
  real extra rest (~47 Brahms bars). Same name, two meanings; 2.439 owns the voice functions and should split it.

## What each reader shows now (counting/printing only; no reader's decision changed)
* `regather_report`: `export_side` carries `counter_kinds` (tally, LOSS counters, three splits, unlabelled); the md prints a "Counter kinds" block and tags each
  "not written by reason" line. Brahms: `dot_role_not_placed 1945 = ROUTE 1260 + UNSORTED 685`, `arcs_not_written 17908 = ROUTE 9795 + UNSORTED 8113`, LOSS 305 red / 64 unread.
* `lane_report` (touched only the one `render_text` line; 2.436's changes on `lane-2.436` are not here, expect a trivial merge): "red bars [LOSS] ... notes not written (a sum of reasons, UNSORTED: NOT lost notes)". `one_test` has the same line, same wording.
* `rank_table`: footer per arm: the kind split of the three export sections it reads and the kind of its dots / red / unread rows. Not run on a real `rank.json`
  (none in this tree); the split it calls is tested on the real export.
* `claim_readout` reads the record, not the export report (grep: no counter of this registry), so it is unchanged. The overnight "paired ... not written N" summary line
  is made by a script not in this tree; its `not written` is `notes_not_written_total` (UNSORTED) and should say so where it is printed.

## Not done, and who owns it
* The derived SPLIT of `augmentation_decided_but_unattached` over a saved record is NOT built: the DOT_ROLE verdict for an augmentation dot carries
  `detector_role`/`detector_class` only, not the head it names, and `_place_dot_role_marks` is 2.437's. The parts are recorded as numbers with their source
  in `NOTES`. The owning lane should record the named head on the verdict and fold the split into the function (then ROUTE 1,260 becomes four counters).
* `beams_ambiguous`, `too_narrow`: in `REASON_NOTES` (verdict reasons, not report keys); `duration_narrowed` / `too_narrow` carry them.
* Nothing relabelled LOSS without a print: 254 (Brahms) / 216 (Litolff) UNSORTED counters are the honest backlog; a lane that measures one moves it with its FINDINGS path in `NOTES`.
