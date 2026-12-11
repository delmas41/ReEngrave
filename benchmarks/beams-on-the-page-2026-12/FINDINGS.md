# Beams read on the page (ROADMAP 2.402 / 2.419 / 2.407) -- FINDINGS

Earlier rounds' findings are in the ROADMAP 2.407 and 2.419 rows (on their lane branches); this file starts at 2.407 r5.

## 2.407 r5 (2026-12-10) -- past a beam a stem crosses no paper (STAGED GATHER `beam_ink._own_end`)

Cause (print + r4 ON record): of r4's 9 lost beams, 5 (2/0/1/5 x3, 2/0/3/1/0 x2) were one GATHER cause: the stem-end walk crossed one or two
rows of paper past the beam into a letter (an ff's hook under the beam's corner; a p's bowl over the beam) and read a one-stem band or a
second level there. The export breaks a group where a written note carries no beam ink (`groups_sharing_beam_ink`), but the narrowing
that emptied it was wrong upstream. The other 4: 2/1/9/4/8 (a natural's bars stacked as beam levels, 2.419's), and three file-compare
artifacts (onset re-pairing at 13/0/10/5/0 and 13/0/1/8/1; a chord member at 2/0/10/1/7).

Rule: between the levels of its own stack the stem's stroke fills the gap, so paper on the stem's own line past a beam is where it ended;
beyond it only the stem's own stroke going on is still the stem. Stem ends, pp2/13/16 (12,116): rule off == r4 exactly; on, 9 tips
moved, 4 readings changed (all toward the print), 0 moved where nothing stands past the beam.

Read (Litolff 2+13+16, --from gather, tag 20261202-night, tree 7eb7d9ce8, `out/lane-report/2407r5`): red bars 49 -> 48, notes not written
1008 -> 1003, beams +5 -4 ~3, values ~4; judged right->wrong 0, right->narrowed 0, unwritten->wrong 0. Stop rule passed.
Not verified: Brahms, the frozen sample, 2/1/9/4/8.

## 2.407 r6 (2026-12-11, WIP: stopped for a machine restart) -- a tremolo slash is not a beam (STAGED GATHER `beam_ink.read_end`)

Cause (20261210-night record, main 7a8d54845; checked on the record rows, not yet on a read of the merged tree):
1. The page tremolo pass (2.276) DOES find the slashes and files a claim: `glyph/15/1/9/4/8`'s stem (page stroke 1680) has two `tremolo` claims
   (page strokes [1660, 1663] and [1658, 1661, 1686]).
2. The beam pass DOES ask the claim (`_claimed_mask`): the slash ink is left out of the band ink, so no band stands at the tip. But then the
   no-band branch of `read_end` treats every claim except letters as ink of unknown kind that "may hide a beam" (rule 8), and two slashes stacked at
   the tip stack as a beam would: the tip reads narrowed 0-1, `claimed_ink_at_tip`. So it is a claim the beam pass asks but misreads: the slash's
   kind (2.71: never a beam level) is known and not used. Not the order.
4. No beam stroke is filed on these stems: L/R none at the tip, 0 levels, joined to no stem; the narrowing is the claimed-ink fallback alone.
5. Litolff 2/1/9/4/8 is NOT the same failure: no claim; the natural's two bars beside the down stem stand as unclaimed band ink stacked with the
   real beam, read narrowed 3-4 "open" (an accidental is not claimed before the beam pass). Left out of this round.
Size: of 100 `beams_ambiguous` notes on Brahms 11, 12, 15, 16 (20261210-night), 45 sit on a stem a tremolo claim names (43 of them read
`claimed_ink_at_tip`); my look at crops of all 45: every one is a stem with slashes and no beam. 7 more are slashed stems whose claim names a
neighbouring stroke; the rest are other owners' claims (two Brahms 12 beamed eighths under a slur among them), untouched by this rule.
Lesson: the landing's Brahms p2 read held no tremolo strings, so the one page chosen to land on could not show a slash; a reader that learns a
mark's KIND from an earlier claim (letters, r3) must be told every claimed kind that is known not to be its mark, not only the one that hurt last.
Built (OFF, `OMR_TREMOLO_SLASH_IS_NOT_A_BEAM`): `_claimed_mask` returns the tremolo claims' ink; `read_end`'s no-band branch leaves out slash ink
that touches no unclaimed band ink (`_slash_joins_nothing`); a slash touching a band stays "cannot tell". NOT DONE: real-pixel controls (a dev
gather of Brahms p15 dumping the band-ink inputs was stopped), the page read, judged scores.
