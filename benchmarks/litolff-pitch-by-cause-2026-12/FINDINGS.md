# 2.454 — wrong pitches on Litolff, by cause, from Sean's bar truth (STAGED; stopped by the stop rule, nothing built)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.454` 97a2b121f (main cb05ddef7 merged). Tools here:
census.py (`--all`), lost.py, chain.py, sheet.py, gather_read.py, local_lines.py (FALSIFIED -- not a measure to trust); score.py/fill.py/
read_page.py and truth/2.json, truth/3.json copied read-only from `claude/bar-truth-2448-e2cf67`. Crops (machine-local): lane worktree
`out/print/2454/`.

## Cause and lesson
No single fixable source reaches ~10. Largest: the detector never draws the second head on a chord stem (24); the landed rescue readers
(2.438, 2.444) reach 5 of these. Next: heads one step off on merged/stacked heads (22 + 10 far heads). The bar's staff-line grid is NOT the
cause: `_find_five_lines` agrees with the grid within 1 px on every case checked; the lane's own earlier "tilt" count (~13) came from its own
crude line measure and was wrong. Measuring the head from its own ink instead of its box, or lines locally, breaks 2-4x as many right notes
as it fixes (fails the never-cases).
**Lessons:** check a homemade line/position measure against the pipeline's line finder before it counts cases. A fresh gather of only 3
pages is not comparable to a full run: the far-head reader needs >= 8 clean sample heads to set the head size; with too few, every far head
abstains (+~45 wrong pitches; p2 39 -> 62). The census uses the adjudicate read of the 20261210-night gather.

## Census (main d8021ab07 incl. 2.447 + 2.449; score.py official: p2 39 wrong / 34 unread / 458 right = baseline; p3 40 / 14 / 224)
| cause | count | where |
|---|---|---|
| chord member never boxed (16 hollow, 8 black) | 24 | GATHER detector |
| chord member boxed then dropped (off-step box unwritten, `stacked_head_duplicate`, far head ledger unread) | 7 | ADJUDICATE / EXPORT |
| one step off, stacked/merged heads (box centre off) | 22 | GATHER position from the box |
| one step off, far head (ledger count) | 10 | ADJUDICATE far-head ledger |
| accidental sign never boxed (not crop-checked) | ~11 | GATHER detector |
| accidental boxed, no owner (`ambiguous_height`, `no_candidate`) | 5 | ADJUDICATE accidental owner |
| accidental carried by a tie from a head already wrong | 3 | follows the head |
| accidental misread (sharp as natural; flat owner beat natural) | 2 | detector / ADJUDICATE |
| nothing written at the onset (beamed head/rest lost, whole bar unread) | 16 | GATHER / EXPORT |
| rest written at the onset, or onset/voice mismatch (scorer matter) | 14 | EXPORT / scorer |
| wrong clef | 0 | -- |
Today's GATHER (fresh read, far heads aside) fixes 3 chord members via 2.444 and 5 p3 notes written as rests (one player's whole rest put
inline: Fl 71-74, Cl 69). CHECKED by Sean: every listed pitch is wrong/unread against his truth. NOT CHECKED: the cause split (ours).

## Proposed (not started)
- Chord heads never boxed (19 after 2.444): 8 black heads on one stem (Hn p2 b32 E4+E5, Ob 41, Fag 40, Cl 19); 6 hollow thirds same side the
  2.444 rings miss (Ob 45, Cl 47, Vla 46/47, Fl 48, Vla p3 55); 3 hollow seconds across the stem (Hn 48, Hn p3 50, Cl p3 50).
- Two 2.444 ring heads refused `stem_end_ink_only`: `glyph/2/1/1/14/5`, `glyph/3/0/9/0/9` (2.438/2.444 owner).
- Far-head pool minimum: what a short gather does when it cannot collect 8 sample heads (a one-page run is a product case).
