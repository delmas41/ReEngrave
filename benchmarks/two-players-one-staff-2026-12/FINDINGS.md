# 2.439 -- THEME 3: two players on one staff placed by where their notes stand (STAGED ADJUDICATE + EXPORT)

Written by the manager from the lane's report (a hook refused the lane's FINDINGS write). Built OFF: `OMR_VOICES_PLACED_BY_X`, head 80af3ca93
on base main 864d41d97.

## Cause and process lesson
Three first-loss places, traced bar by bar (whole-movement red bars in the 20261210-night file, Litolff / Brahms):
- A (18 / 5) EXPORT `_place_columns`: two eighths of one voice about a head apart are chained into one column; the bar is refused and written without the heads.
- B (6 / 16) ADJUDICATE `adjudicate_voices`: another staff's heads counted as a second voice; the shared rest then beats `_recorded_voice_split`'s
  "a stream has no note" guard -> a phantom rest voice. `OMR_UNISON_KEPT_FOR_BOTH` is NOT the cause (the scoreboard's suspect was a symptom).
- C (37 / 57) EXPORT voice split: a rest printed over the other player's note is strung in sequence (only stems and Q.VOICES are read).
LESSON: the cause sat in three stages and was found only by tracing real bars; placing a bar can expose an upstream misread that refusing it hid.
Census A+B+C: 61 L / 78 B (scoreboard estimate 81 / 85).

## Built (page-facts rules)
Two marks of one voice never share a moment (A). Another staff's heads make no voice; each voice prints a chord or rest of its own (B). A rest
over/under the other player's note is that player's rest at that time (C) -- only on a one-line bar that does not add up; refuses a rest over two
notes. 16 real-bar controls fail OFF, pass ON; never-cases identical; 18 touched test files 249/249 OFF and ON.

## Read (Litolff p4 p6, Brahms p6 p22; --from gather, includes 2.407 r6 and 2.423)
Red bars Litolff 51 -> 42, Brahms 39 -> 36. Judged right->wrong 0 (219 / 206 tiles). Notes not written Litolff 762 -> 760, Brahms unchanged.
"words -9/-3" are cleared red-bar labels, not lost text. Brahms ON had one OCR wall-time guard; arms isolated export-only on one gather give
the same fixed bars, none broken. On these pages: Litolff 8 of 18 theme bars (+1), Brahms 3 of 18. Whole movement not measured.
Every unjudged change cropped (`out/print/2439/`): right, except Litolff 6/0/0/8 (flutes) -- upper voice gains a right E6, but glyph 4 is
now written a PLAIN D5 quarter that looks to us like an eighth rest misread as a note (head reader, 2.438's); Brahms 6/0/2/0 -- C5 now at the
right eighth, its paired "rest" looks like a staccato wedge (written OFF too).

## Theme list (not built)
1. `adjudicate_voices` should exclude another staff's heads (source of B). 2. C bars still refused because other readings in the bar are wrong
(Brahms C fixed 2 of 15). 3. Whole rest beside notes (6 / 3). 4. Two notes at one place (15 / 14), mostly non-notes. 5. The LilyPond writer
does not call `_size_rest_alone_in_its_voice`, so C is not in the PDF. 6. Rest extent judged by box, not ink.
