# 2.392 -- every letter of a dynamic (STAGED GATHER) -- page read on main 08bfdf1e1 + merge d6cc3a3eb, 2026-12-08

Control: `test_dynamic_ink_2_392.py` 7 pass on the merged tree (OFF: the f is nobody's; ON: the dynamic holds its hook).
Read: Litolff p10, p13 and Brahms p2, `--from gather`, ON = `OMR_DYNAMIC_CLAIMS_EVERY_LETTER` (out/lane-report/2392/, not committed).

Litolff (p10, p13), by glyph id: notes lost `10/0/6/13/10` (quarter G2) and `13/0/7/8/2` (quarter G4) -- both are the hook of a printed f on the crop
(out/print/2392/p10_wide.png, p13_lost.png): the cause is fixed on these two. Gained `13/1/8/8/14` and `/2` (blue quarters, first head column of a beamed
chord group; real heads, but Sean's tile L11 `13/1/8/8/2` says an EIGHTH: written a quarter -> landing check "unwritten->wrong 1"; the beam does not reach that column).
Changed `13/1/9/8/0-2`: false natural gone (accidental -1), pitch A3 -> A-13 and the notes turn plain: the staff already writes garbage octaves (E-15, C6 in both arms),
so ON turns three garbage pitches from blue to plain. Judged right->wrong 0. Red bars 49 -> 51.
Brahms p2: NO f-hook note is removed (OFF already wrote none there -- main's ink gate landed since the census), and ON ADDS one false note
`2/0/2/2/9` (blue quarter C4) ON THE HOOK OF AN ff (out/print/2392/b2_gain.png). Judged right->wrong 0; red bars 6 -> 7.
Not found: causes B, C unread. Whole-note-touches-f question: no case arose.
Lesson: a census from before the ink-gate landing (Brahms p2: 10) is not a rate on the merged tree.

# Round 2 -- page read on the merged tree (main 2026-12-10, lane-2.392 merged with origin/main), 2026-12-10

Read: Litolff p10, p13 and Brahms p2, `--from gather`, ON = `OMR_DYNAMIC_CLAIMS_EVERY_LETTER` as built in round 1 (`out/lane-report/2392r2`, not committed; 4069 s).
File: Litolff notes +4 -4, accidentals -1, pitches ~3, blue +4 -6, red bars 48 -> 50; Brahms notes +1, accidentals -2, pitches ~4, red bars 6 -> 7.
Judged right->wrong 0 both plates; unwritten->wrong 1 (tile L11 `13/1/8/8/2`, Sean: eighth, ON: decided quarter). LANDING CHECK FAILED as in round 1.

CAUSE, by glyph id and stroke (STAGED GATHER and ADJUDICATE):
* (2) the three "garbage pitches" are Litolff `13/1/9/8/0-2`: A3 (blue, natural) becomes A-13 = A FLAT 3 (plain). They are not garbage: a real NATURAL sign (detector `accidentalNatural` 0.49, an
  `arpeggiato` 0.41 on the same ink, strokes 2270/2271/2297, one bar cut in three) stands left of the first eighth; the dynamic's rectangle covers its lower half and the foot of the f's
  hook touches it. Round 1 named every stroke the rectangle holds (2271, 2297) and grew from them, so the natural became the letters' and the accidental was lost: the key's flat then
  decides the pitch, written PLAIN. The old claim spared it (the accidental box is a DYNAMIC_SPARES family). Fixed: the dynamic never takes ink an accidental's box holds
  (`KEEP_SPARES`); the control is the real natural (SEEN FAILING: named without the keep box). Impact offline on the three gathered records: Litolff 2 of 1198 named strokes (exactly the
  natural), Brahms 2 of 327 (two strokes near `glyph/2/1/3/0/10`, a natural 0.57). Untested either way: a stem/flag/beam/rest/dot/ledger box over a letter.
* (1) tile L11 `13/1/8/8/2`: OFF `duration narrowed beams_ambiguous` (`causes: claimed_ink_at_tip`), ON `decided` quarter, `one_beam_count` read 0. The three columns are beamed eighths whose beam (blobs
  2368 and 2426, merged with the top of the ff) lies at the stems' bottoms. In OFF the rectangle claim held that ink (family dynamic: `claimed_ink_at_tip` is the fused-beam doubt built
  for Sean's beam corners, tiles 9 and 23); in ON the letters-by-ink claim refuses it (`touches_a_stem`) and nobody owns it, and the beam count walks only horizontal strokes, so a blob
  at the tip counts as no beam: "cannot tell" became a READ quarter (rule 8). The claim is right to leave the ink; the beam reader is blind to blob beam ink at a tip (the 2.402 / 2.397 cause).
  NOT fixed in this lane (beams are 2.402's; a flag-scoped tip-doubt edit in `beam_strokes.claimed_ink_at_tip` would restore OFF's narrowing and is the smallest candidate).
* (3) Brahms `2/0/2/2/9` (blue quarter C4): on the hook of the ff's second f (print crop `out/print/2392r2/b2_ffx3.png`). OFF: the rectangle claim held the hook (`claimed_by:word`).
  ON: the pieces 2183/2195/2205 are refused `notehead_with_a_stem` because a down stem's tip (2269) touches 2195 -- the page rule (touching ink is the note's) -- and the notehead reader takes the box:
  `height_spaces` 0.624, `head_fill_first not_head_sized`, head ink read HOLLOW yet written a black quarter, no ledger line. The detector's box height is no discriminator (many real heads
  box 0.6). The claim cannot decide this by ink alone; it is a head-fill / notehead question (2.418) or one for Sean (tile: a head-sized filled oval, or the f's hook, at a stem's tip).
* f-hook removals hold: Litolff `10/0/6/13/10` and `13/0/7/8/2`/slurs (both f hooks on the print), no note lost otherwise.
* Brahms p2 accidentals -2 (`2/0/9/2/3` sharp 0.8, `2/0/9/3/0` natural 0.86, real) and pitches ~4 are NOT this lane: the arms read different OCR (margin labels of staves 8, 9 and a merged label: `instrument` verdicts
  `label` -> `no_evidence`), so `glyph_owner` flips from `range_veto` (staff 9) to `distance` (staff 8) and `accidental_owner` abstains. Litolff label/word claims are identical in both arms (56/56).
  LESSON: in `--from gather` mode both arms re-run the OCR; the control line says "OFF==record NOT CHECKED". A staff-identity difference between arms is OCR, until proven otherwise: compare the label claims of the two gathered records first (`margin_label` rows).
* 2.413 (Brahms p1 `1/0/6/0/15`, a `dynamicF` box with no f ink over a stemmed head): covered for the HEAD by construction (a head a stem meets is refused to its note, never named; with no letter ink the claim names nothing and is not filed, `all_ink_on_a_note`); not read on Brahms p1; a hairpin piece inside the box could still be named.

PROCESS LESSON: a claim made smaller (by ink) is not only a gain: whatever the old, larger claim held by accident was doing work for other readers (the tip doubt, the head refusal). Before narrowing a claim, list what reads "claimed ink" downstream (`claimed_ink_at_tip`, the ink gate).
