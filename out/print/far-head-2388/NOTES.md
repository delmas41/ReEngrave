# ROADMAP 2.388 notes (lane-2.388, 2026-12-02 night). STAGED path.

## Cause 1: why the far head with no ledger line is written blue
`notehead_precision.UNLADDERED_SHIPS = False` governs one thing: whether ADJUDICATE's `notehead_is_not_a_notehead` says True for a
low-confidence head whose SAME-CELL boxed ladder is empty. It never decided what EXPORT writes. The head it lets through reaches EVALUATE
`consequences.restate_pitch` (and `move_glyph` for a re-owned head): with `OMR_FARHEAD_UNREAD_GUESSED` (default ON, 2.248 r3) a far head
whose ledger count abstained gets a DECIDED pitch from the box centre, reason `position_and_clef_ledger_unread`, and
`export.far_unread_guess_of` writes it blue. "Marked", not "refused": the value existed and nothing read the absence of ledger lines as a
reason to hold the head back. Real row: Litolff p1 `glyph/1/0/0/3/1` (landing run record): boxed ladder expected 4 found 0, CV
`ledger_rung_ink` False at all 4 steps, `page_mark_owner` `owner_no_rungs`, far-head reader `no_page_shape`, pitch G6 blue.

## Cause 2: why a page's far-head ledger rows change with the other pages gathered
`gather.FarHeadState` (and `far_head_reader.pooled_shape`, `MIN_PAGE_SHAPE_HEADS = 8`). A page measures the head SIZE from its own clean
on-line heads; below 8 of them (every page of the merging Litolff plate) it borrows the median shape POOLED over the pages gathered BEFORE
it in the same run (`state.pool.extend`), and a page with no shape yet is HELD until the pool reaches 8, then read with the pool AS IT
STANDS AT THAT MOMENT; whatever is still held at the end of the run abstains `no_page_shape`. So the same page gets `no_page_shape`
(alone or in a short run), or a shape from a different pool (order and page set), and both `far_head_ledger_position` and
`far_head_owner_ledger` rows (they share the shape) differ. Run-level state in GATHER, `gather.gather_far_head_ledger_positions`; not in
`page_ledger.GatherLedger`. Not fixed tonight: a deterministic fix needs a document-level shape source (two passes, or a fixed per-document
shape), not a small change. 1130 of the landing subset's far-unread heads carry `no_page_shape` (357) or `reowned_geometry_on_new_staff` (771).

## Evidence kept
`real_rows.json`: the real rows (observations, abstentions, verdicts) of the refuse case and four far heads Sean judged real notes (2.248
r4 tiles 1, 4, 6, 11). Tile 1 (a C4 on its ONE ledger line; boxed ladder 0 of 1, CV none) is why the witness needs 2 or more expected rungs.

## Population (read from the saved landing subset record, Litolff p1,2,4, not a run)
1130 distinct far-unread heads (1312 verdict rows; some heads carry two); the narrowed rule flags 347 of those ROWS (p1 6, p2 109, p4 232), not deduped by head. Unjudged; the queued script's summary counts by head.
