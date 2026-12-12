# 2.443 — a half note decided at two beats is written (STAGED; census + EXPORT fix)

Built OFF behind `OMR_DOUBT_HELD_WHERE_IT_LIES`. Written by the manager from the lane's report (the hook refused the lane's
own write). Branch `lane-2.443` at 127b4b114, merged with main 068b2b5e1. Scratch evidence (census JSONs, crops, page-read
reports `read1/`, `read2/`): `/private/tmp/claude-501/s/885800263654/scratchpad/c/` (machine-local, may be wiped).

## Cause: no single place, and not EXPORT

Every ADJUDICATE-decided note (not a rest, not refused as a head) followed by glyph id into the traced export, whole Litolff
movement and Brahms pages 0-17. Nothing is lost after the note list is placed: every note marked written is in the MusicXML;
red and partial bars write every event. The losses come from four earlier places:
- **2.89's hold** (`chord_value_undecided`): heads printed together that disagree on length hold the whole group. Litolff 25
  decided notes (8 halves); Brahms 0-8: 3 halves, 5 quarters, 4 dotted quarters; 9-17: 3 quarters, 2 dotted quarters.
- **EVALUATE changes a DECIDED value.** Litolff: `share_stem_value` turns halves into 3.0 x5, 0.5 x2, 1.0 x1;
  `reconcile_duration` turns one half into 1.0 (12/1/9/3/3) -- the bar moved a DECIDED note, against CLAUDE s4; quarters
  become 2.0 x30. Brahms: quarters become 1.5 ~42 times. Right or wrong on the print: NOT CHECKED.
- **Mark group:** the same ink boxed twice (black 1.0 and hollow 2.0), winner by detector confidence. ~8 Litolff groups
  (2 halves written as nothing, e.g. 9/0/0/2/7), ~6 Brahms.
- **`relocation_inside_owner_view`:** 3 Litolff halves on p10 dropped with no mark.
- Brahms 8/1/5/6/5 (from 2.441) is now written: fixed by landed lanes.

**Process lesson:** a lost-note census must compare the DECIDED value with the WRITTEN value, not only whether the note is
present -- the biggest half-note loss is EVALUATE rewriting values, and a fate census counts those notes "written". A count of
held heads must be split by kind (letter, guessed, plain) before it opens a lane (Sean's 11-30 sheet: `chord_value_undecided` is
13 real halves, 7 not notes).

## Fix (smallest of the four), OFF

`export._doubtful_heads`, called from `_chords_whose_value_would_be_voted` before `_settle_by_stem`: a head standing on a read
dynamic letter or whole rest (2.314 rule C) is held alone; so is a guessed length beside a plain reading of another length where
some head has no known stem; the plain note is then written. Never: where every head stands on a known stem; a head whose staff
was decided by nearness alone (`glyph_owner` distance); where a written head would cover a held head's box (it would lose its
2.333 "unread note" mark); plain readings that disagree. The 2nd and 3rd nevers came from the print check of read 1
(12/0/2/5/10 written on the wrong staff, a new red bar; 14/0/4/8/1 hid the held half's mark). Controls: real Litolff bars,
`test_doubt_held_where_it_lies_2_443.py`, fail OFF / pass ON; each never switched off frees its real case. 6 + 45 tests pass.

## Size and file change

Fixed 2 of ~25 lost Litolff halves (11/1/3/8/5 half, 4/1/7/4/2 eighth); Brahms 0 (pages 3, 7, 8, 15, 16).
Read 2 (`--from adjudicate`, 20261210-night): Litolff 4/11/12 notes +2, red 48 -> 48, blue -3 (4/1/7/4 now four beamed eighths
read plainly with a natural; the `pp` box held and marked unread; 11/1/3/8 slur starts on the written half); Brahms 3 unchanged.
Judged right->wrong 0, unwritten->wrong 0; every changed place checked on the print (lane's look). No question for Sean.

## Not verified / not built

- Brahms census pp18-26 unfinished (the accidental stop). Merging main brought 2.442 after the reads; only 4 test files re-run.
  `docs/data-flow.md` not regenerated.
- Not built: EVALUATE moving decided values (the largest); mark-group winner by confidence; relocation inside the owner's view;
  letter boxes not classed dynamic (6/0/8/0/17 `p`, 15/0/0/9/6-7 `ff`); hollow heads read black (16/0/0/2).
- Lane's recommendation: do not land alone (correct but 2 notes).
