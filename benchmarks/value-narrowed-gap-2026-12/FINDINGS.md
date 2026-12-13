# 2.459 — a real note with a stem is not left with its length undecided (STAGED) — round 1: census, stop rule

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.459` 0f87327cb; read on main 62c23e29c, 20261210-night
slices. Scripts here (census.py, crop.py, page_probe.py); crops `out/print/2459/` (lit_01..07, bra_01..04, keys); scratch
`/private/tmp/claude-501/s/885800263654/scratchpad/2459/`. Print checks are OURS.

## Cause and lesson
Not a missing bar fill: ADJUDICATE loses the stem's evidence five ways, none >= 10 alone; two lead -- no stem found
(`beam_strokes.stems_by_ink` over the GATHER stroke map) and another mark's ink at the stem tip taken as a possible beam/hook (slur/tie ends,
ledger lines, tremolo slashes, words). **Lesson:** 2.457's "6 of 6 real stemmed notes" was a hand-picked sample; a crop of all 113 shows ~20
are not notes and the real ones split five ways. The 12-09 exception was built on that diagnosis and fills nothing (rule 7: check a count
before it opens a lane).

## Census (113 value-undecided notes: Litolff 73, Brahms 40; ~85 real)
1. No stem joined, 11 real (L 10, B 1): stem cut by the bar crop's top edge 4 -- existing OFF `OMR_STEM_FROM_PAGE_INK` (2.386) writes all 4
   right on Litolff p6 (narrowed 31->26, partial 14->12, red 17->16; p2, p10 unchanged; read before only on p15 and p6); stem broken by staff
   lines 2 (finder takes `vertical` strokes only); stem-direction verdict against the ink 2 (INK_SIDE OFF per 2.318 r4); two verticals 1; other 2.
2. Another mark's ink at the stem tip ~17: page beam reader `claimed_ink_at_tip` B 6 (2 tremolo slashes, 2.458) + L 1; `band_joins_one_stem`
   / doubt ~9 (ledger lines, slur ends, words); GATHER `cv_stem_tip` 6 Brahms dotted quarters narrowed to dotted 8th/16th -- the right value is
   not a candidate (tip ink equal both sides, 0.05 vs 0.06, `too_little_ink`: a slur crossing, not a flag).
3. Chord mates' dots disagree ~10 Brahms (2.456's fence; Sean 11-30 "Not necessarily").
4. Beam/flag seen, count unread: a few. 5. Not notes: ~20.

## Built OFF: `OMR_NO_STEM_NOTE_BY_THE_BAR` (INFER `inferences._no_stem_guesses`, GUESSED blue; 71d18692d)
Fills 0 notes on Litolff p2, p3, p4, p6, p10, Brahms p0, p25 (every such bar has another unsure note). Risk: Brahms p25 a bass clef boxed as a
black head is turned away only because the meter is undecided. Do not land. Measures: no file change; judged r->w 0.
