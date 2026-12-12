# 2.436 -- A SMALL TEST RUN SEES WHAT THE WHOLE MOVEMENT SEES, OR SAYS WHAT IT CANNOT (STAGED, test harness)

Written by the manager from the lane's report (a hook refused the lane's FINDINGS write). Commits cccd6159d, 16fcfe43f, 94171c53e.

## Answer to Sean's question: PARTLY
A 4-page run goes through every step the night does and reads each page's own ink the same way. Given the night's own GATHER rows, the
slice's ADJUDICATE/EVALUATE/INFER verdicts were identical to the whole record's, and identical again on a second run; notes written from
the night's verdicts identical (Litolff 5,789/5,789; Brahms 6,864/6,864). It cannot see what the pipeline counts over the whole movement,
nor arcs crossing into a page it did not load; and OCR that times out under load silently changes what it reads.

## Cause and process lesson
A slice is a smaller document, not a window onto the movement: several later steps decide by whole-document counts (part-key census and
`fill_part_key`/`fill_clef_gap` majorities, the far-head size pool, the bar-head meter template). Any fact a slice takes from a document
count must be labelled as such, or the slice measures a different document.

## Measured (night tree 7a8d54845 vs the 20261210-night record; Litolff p2 8 11 16 + ctx 1; Brahms p4 12 19 25 + ctx 0)
- Lacked information: Litolff p8 one far head placed from a smaller head-size pool (2 rows, 1 written pitch). Brahms: the night writes the
  Timpani key 0 by `fill_part_key`; the slice's smaller census lets markers decide -1/-2 (5 key signatures, 10 respelled accidentals; 8
  meter details and 2 system keys differ, all the same 6/8) -- a slice shows a fault the movement does not have. Page-turn arcs lost:
  Litolff 3-5 ties + 1 slur; Brahms 5-6 ties + 3-5 slurs.
- A step run differently: none (clef/key/meter restated at slice start with the same values).
- Nondeterminism: Brahms surya OCR timed out on p0, p4, p19 (p4 lost margin labels Violin/Cello/Contrabass -> 20 glyph owners, ~10
  pitches; p19 a dynamic mf vs f). Litolff none. A saved gather replayed twice: identical at every stage; a live run equals its replay.
- So a slice measures TRULY its pages' own ink, notes, pitches, owners (when OCR is clean); PARTLY far heads on held pages and anything a
  part/document majority decides; NOT AT ALL page-turn arcs and whole-movement counts.

## Harness fixes (refuse or warn only; not landed)
GATHER modules derived from what `gather.py` imports (the hand list missed beam_ink, page_arcs, page_tremolo, stroke_map, key_object,
header_ink...; 59 flags move to GATHER, e.g. `OMR_BEAM_JOINS_STEMS` replayed wrongly before, refused now). `--from adjudicate` refused when
the night's gather predates a GATHER change (`--accept-stale-gather` overrides; on main today 20261210-night is refused for beam_ink.py and
page_arc_bind.py). OCR-failed pages printed UNRELIABLE (fired on Brahms p0 p4 p19). Default night in one place (`sample.json`,
20261210-night). Each page prints "SLICE CANNOT SEE" (unloaded neighbours, document-count verdicts, pooled far heads). Tests:
`test_staged_lane_report_2_436.py` on real cases; 137 lane_report tests pass.

## Not covered / not verified
`conservation.py` (own DEFAULT_TAG 20261029-night) and `docs/running.md` still old; `one_test.py` lacks the stale-gather check. The derived
GATHER set over-includes page_arc_bind, stroke_owner, claims, geometry (may over-refuse). Document counts and page-turn arcs are warned,
not loaded (loading changes results: its own roadmap item). Night env-snapshot.txt is empty (flags assumed tree defaults); detector cache
not isolated; 4 pages per plate; OCR failure rate under load not measured.
