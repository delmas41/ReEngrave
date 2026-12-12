# 2.435 -- THE SCOREBOARD: what the written file gets wrong, by general cause (STAGED, read-only)

Written by the manager from the lane's report (a hook refused the lane's own FINDINGS write; precedents 2.276, 2.421, 2.428, 2.430).
Records: 20261210-night whole movements (tree 7a8d54845). Boards: `litolff.board.txt`, `brahms.board.txt` (+ .json), rebuilt by
`board.py`; print sample by `sample.py` (seed 2435, 665 crops, >= 20 per top-5 share, drawn from the whole share; crops and answers in
`out/print/2435/<plate>/`). The crop readers were six blind model readers, NOT Sean; the lane re-read 3 and agreed. Sizes are sample
fraction x share size -- estimates. Cost weights: red/unread/partial bar 1, lost note 1, blue mark 0.25.

## Cause and process lesson
The refusal names a record files are not causes. "A refused head explains this red bar" held on the print for 0/20 Litolff and 2/20
Brahms. Litolff unread bars filed as too_narrow / another staff / narrowed were hollow half notes in 40/40. One failure sat under three
names; lanes were opened one name at a time. Rank lanes by what the PRINT shows went wrong, never by a record label.

## Top 3 general mechanisms (cost Litolff / Brahms)
1. A printed flag, dot or beam is not attached to its note (~156 / ~241). Litolff: a lone eighth's flag is not taken, written as a quarter.
   Brahms: dotted quarters written plain though the dot is read -- 35/38 sampled bars have a DECIDED augmentation dot; the night export
   reports `dot_role_not_placed.augmentation_decided_but_unattached` = 1260 on Brahms (current.json; export.py's own comment: "SHOULD BE
   RARE TO NEVER"). `beams_ambiguous` shares agree 13/20 (L), 9-11/20 (B). One fix: bind every value mark to its head by ink, in one place,
   and the duration reads that binding.
2. A hollow (half-note) head is not taken as a head (~168 / ~6): ~72 of Litolff's 102 unread bars and 26 of Sean's 36 judged-wrong
   Litolff tiles. No record label names it. One fix: a head is found by its ink ring at a staff step; the box only says where to look.
3. Two players on one staff written as one stream (~81 / ~85): rests strung in sequence instead of side by side, shared heads to one
   voice, a rest copied into a phantom voice at onset 0 (14/16 Brahms "mixed" bars; `OMR_UNISON_KEPT_FOR_BOTH` suspected, not verified).
   Agreement 14/19 (L), 11/20 (B). One fix: place events by x on the page before counting voices.

## What makes a bar red (sample-weighted; Litolff of 237 / Brahms of 305)
wrong value ~60 / ~131; missing note ~51 / ~17; missing rest ~38 / ~29; extra rest (other ink or phantom copy) ~32 / ~47; extra note
(clef, key flat, accidental, letter or tie read as a note) ~24 / ~22; two voices strung in sequence ~14 / ~39; meter 0 / 0.

## Other
- ~82 Litolff and ~177 Brahms "candidate lost notes" are not notes on the print (Brahms too_narrow 19/20, stem_end_ink_unladdered 14/15):
  the headline "printed notes written" undercounts what we write of real notes.
- Brahms unread bars m40, m216 are not bars (a repeat barline; a key-change slot).
- Brahms tremolo slashes read as beams; `beams_ambiguous` lost notes are real heads 20/20.
- Written-note check (25 per plate): wrong pitch 3 L, 2 B; one per plate a tenor clef read as bass on the bassoon staff, written READ
  (not blue). A tenor/alto clef census is the cheap next check.
- Landings after the night (2.407 r6, 2.422, 2.423, 2.428, 2.432) are not in this board.

## Not verified
Readers are not Sean; 20-item samples have wide intervals. INFER `fill_part_key` run-twice stability (the 2.429 Brahms p0 104 vs 11)
not checked; may be a GATHER difference rather than INFER nondeterminism.
