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

## 2.427 (2026-12-11, sized and stopped; nothing built) -- a stem joins the beam its ink touches (STAGED ADJUDICATE `rhythm._one_beam_count`, the `beams_ambiguous` ruling)

**CORRECTION (2026-12-11, after Sean asked "Why are the previous readers not finding those dynamics? That should have been ink claimed long
before measure math."; manager-written from the lane's read-only answer).** The "about 90 not notes" below is a counting error. Of the 125,
69 are ALREADY refused as notes by `notehead_is_not_a_notehead` -- 50 by a claim (clef 20, key 7, bracket 6, beam 5, rest 4, leading_column 3,
word 3, accidental 2), 19 by shape -- and export never writes them (`not_a_notehead:claimed_by:*`). They carry `beams_ambiguous` only because
`adjudicate_duration` runs on every head box and its inputs (`adjudicate.py` Q.DURATION: BEAM_STROKE, FLAG, AUG_DOT, NOTEHEAD_CLASS) never
include the not-a-notehead refusal: a label, not a loss. Of the 56 kept as heads, about 20 are not notes (our eye): 4 dynamics (two never boxed as
dynamics; two with a `dynamicF` box but no word claim filed, the head claim owning the ink -- 2.423's 4/1/5/4/3 again), 4-5 rests or bar dashes and
about 4 Brahms p16 tremolo slashes whose ink the HEAD claim owns, and a pencil mark, a hairpin/arc piece, a beam piece. Cause of that residue: the
page head claim takes ink under a head box where the word, rest or tremolo claim was never filed. Lessons: count a loss by what the file finally does,
never by the reason a later decider files; and ask WHO claimed the ink first, not only whether it was claimed.

Read on main a30bb2de6 (2.423 landed ON; 2.407 r6 ON). One-page gathers `--through adjudicate` of Litolff 6, 12 and Brahms 16, 6 (pages with the
most `beams_ambiguous` on the 20261210-night records; Brahms 11 and 15 were 2.423's own read; `dev/dump_2423.py`), sorted by `dev/sort_2427.py` (`data_2427/sorted_*.json`); every remaining
head cropped on the print (`out/print/2427-stem-joins-beam/after2423_*.png`; the orange box is the detector's, ours, a place to look).

**Cause (and the process lesson).** The bucket is not a counting fault of `_one_beam_count`: about three quarters of what it holds are not notes, and
the real notes in it are dropped for causes upstream of the count. The census (2.426) sampled 8 boxes from lost-note clusters, all real heads with a
beam printed; over every `beams_ambiguous` verdict on four pages it is about a quarter real, and of those a third are unbeamed quarters. Lesson
(rule 7, "check a count before it opens a lane"): a bucket named by the deciding verdict's REASON is not a population of the thing the reason
names -- "beam count unknown" is filed for any box that reaches the duration decider, clef, letter and slash boxes included; size a lane on the
print over the whole bucket of a few pages, not on a sample drawn from another list.

**Size.** Night records (pre-2.423, whole movement): Litolff 273 / Brahms 234 `beams_ambiguous` duration verdicts (the census's 102 / 106 count unwritten-box
clusters, a subset). Of those, the cell's stroke map finds no stem at the head (`no_vertical_touches_the_head`) for Litolff 170, Brahms 91;
the rest narrow on a page beam reading (Litolff open 19, band_joins_one_stem 17, doubt 14, claimed ink 7, two stems disagreeing 23; Brahms claimed ink 85,
band_joins_one_stem 21, two stems 10). On the four pages after 2.423 + 2.407 r6: 141 -> 125 (Litolff 6+12 82 -> 77, Brahms 6+16 59 -> 48; none new).
The 125, by the print (our look, every crop): about 31-37 real heads, about 90 not notes -- C/F/G clefs and key flats (Brahms p6 is 24 of 25 such:
clefs, the brace/barline, a pencil mark, a dot, a rest), f/ff letters, eighth rests, beam pieces, tremolo slashes boxed as heads, wide boxes under
beams. Their drop is right (nothing invented), and their cause is the head box / not-a-notehead decision, not the beam count.

The real heads, by cause:
- Stem not found in the cell (~12-15): Litolff 6/0/0/10/4 and /6 (beamed eighths), 12/0/0/6/0, 12/0/0/7/3, 12/0/9/13/4 (unbeamed quarters, no beam
  printed at all). ADJUDICATE, but in the stem search (`beam_strokes.stems_by_ink`), not the count. Tried, read only, the existing switch
  `OMR_STEM_FROM_PAGE_INK` (2.386, OFF, inside `_one_beam_count`) on the two Litolff one-page records (`dev/whatif_2427.py`, `data_2427/wi_*.json`):
  p6 + p12 gain 7 values that the print supports (two eighths, five quarters) but it also gives values to an f (6/1/2/10/4) and an ff (12/0/10/8/4)
  boxed as heads, writes a tied HALF (12/1/5/1/4, hollow on the print) as a quarter, and moves two decided quarters on ledger-line boxes
  (12/1/10/8/1, /2) to eighths. Not safe to connect until the not-a-head boxes are refused upstream; not built.
- A slur crossing a chord stem's tip (~5, Litolff p12 Cl. 12/0/2/0/1, /0/4, /4/1, /4/3, 12/0/2/3/2: two-head quarter chords, stem down): read
  `band_joins_one_stem`; 2.423's rule leaves it because the chord's lower head stands at the tip (its foot guard). GATHER (`beam_ink`).
- Tremolo slashes still read as possible beam levels (~6, Brahms p16 16/0/10/4/1, 16/0/10/7/1, 16/0/11/8/0, 16/1/11/1/0, /1/1, 16/0/11/2/12:
  slashed dotted quarters, `claimed_ink_at_tip` / no stem): GATHER, 2.407 r6's residue (slash claim missing or partial).
- One head on two stems, both voices beamed (~4, e.g. Litolff 6/0/1/8/3, 12/1/3/11/5): page-facts "a note with stems up and down is always 2 voices";
  each voice's own count is read; writing two notes is EXPORT's, not the count's.
- A real beamed head read open/doubt at its own tip (~4, Litolff 6/0/0/10/12, 12/1/7/8/1, 12/1/8/8/2, 12/1/8/2/1): GATHER `_side`.

Sean's judged answers on night-bucket heads (17): 8 are not notes or are rests (a key flat, an f, part of an F, a fermata, four rests), 4 are halves
(2418 sheet) -- writing any of those from a beam count would be wrong; 1 dotted quarter, 2 eighths, 2 other. The narrowing keeps all of them unwritten, never wrong.

Nothing is built: the count itself (`_one_beam_count`'s join of the page readings, the min/max over two stems) is right on every case looked at; each
fix belongs to another owner. Proposed, by size on these four pages: (1) refuse not-a-head boxes before the duration decider (clefs, key flats, letters,
slashes, rests boxed as heads -- ~90 of 125); (2) then reconsider `OMR_STEM_FROM_PAGE_INK` with the count from the page band readings at the page stem's
tip; (3) GATHER `beam_ink`: a slur at a chord stem's tip (the 2.423 foot guard asks a head at the end, a chord's lower head is not the foot), the slash residue.
Not verified: the other 12 sample pages; the real/non-head split is our eye, not Sean's; the page-stem what-if is two Litolff pages only.

## 2.423 (2026-12-11, built OFF, page read done) -- a beam joins stems (STAGED GATHER `beam_ink.read_end` -> `_not_a_beam`, flag `OMR_BEAM_JOINS_STEMS`)

Read on main a70db3fa4 (2.422 landed); lane tree 64e097292. One-page gathers `--through adjudicate` of Litolff 2, 4 and Brahms 11, 15 dumped the
band-ink inputs at every stem end (`dev/dump_2423.py`; census `dev/census_2423.py`, per-band witness `dev/bands_2423.py`, OFF/ON per end `dev/whatif_2423.py`).

Cause (one cause, several marks). Each false beam is a mark another reader SAW but whose ink no claim held when the beam pass read: the ff on Litolff
4/1/5/4/3 (detector boxes `dynamicF` 0.67 there; no `word` claim), the slurs at Brahms 15/1/12/9/3 and 15/1/12/11/1 (no `arc` claim on them), the
slashes on three Brahms p11 dotted quarters (no `tremolo` claim), the natural on Litolff 2/1/9/4/8 (boxed `accidentalNatural` 0.49, no `accidental_ink`
claim). The beam pass defines band ink as "thick ink nobody claimed", so it inherits every earlier reader's miss; and at a tip it asked of the outer
band only that it touch some other upright more than half a space away (the f's own stroke 0.7 sp off passed), or, touching none, that it be longer
than a flag -- then "cannot tell" -- never Sean's 12-10 witness, stems front and back, which 2.419 asked only of a thin level and of a reach past a
stem's end. Process lesson: a reader defined by what is LEFT inherits every miss upstream; define the mark by what it IS (a beam joins stems), and
the upstream misses stop costing a value.

Size (sample pages, note tips whose page reading is narrowed or moved by a band the print lacks): Litolff 4 -- 1 (F5; others narrowed there are
real beams the cell walk missed, a staff-line band beside a head, a C-clef bar read as a stem); Litolff 2 -- 1 natural (not this rule's: its inner
levels are the natural's bars under a REAL beam, outer level joined front and back) plus 2 readings at the head end (another cause, kept); Brahms 15
-- 2 slurs (plus 3 claimed-ink tips, kept: another branch); Brahms 11 -- 3 slashed dotted quarters read as 1-2 beams (decided wrong, not undecided)
plus 9 claimed-ink tips (slashes the claim holds; read at the head end -- another cause). Six notes this rule can reach (natural excluded).

Rule (built OFF): band ink at a stem's tip whose outer band is joined by ink to no second stem front and back is not a beam; that side reads none.
Never at an end standing at a notehead box (0.25 sp, OURS: it may be the stem's foot, where ADJUDICATE read the count at the heads -- without this guard
Litolff 2/0/8/13/9's beamed eighth goes to a quarter); never on a stroke under 2 sp (a hollow head's rim taken for a stem, 2/1/4/14/6); a page with no
head boxes moves nothing. The natural (2/1/9/4/8) is NOT fixed: its cause is the unclaimed boxed accidental, upstream of the beam pass.
Controls: `tools/omr/tests/test_beam_joins_stems_2_423.py`, real pixels, 15 crops (6 fixed fail OFF / pass ON; 9 kept incl. Sean's judged eighth's
group, one- and two-beam groups); each guard fails when removed. Existing beam_ink tests pass OFF and ON (207 + 254).

Page read (`lane_report --from gather`, Litolff 2,4 + Brahms 11,15, tag 20261210-night, workers 2; `out/lane-report/2423/`), checked by glyph id:
- Litolff: notes +2 (4/1/5/4/3 F5 half, written in voices 1 and 2 -- the head carries stems both ways -- blue GUESSED, tie start; the tie into
  4/1/5/5 gained, its "arc from unread note" word gone); red bars 38 -> 38; notes not written 653 -> 652.
- Brahms: 11/1/9/3/3 and 11/1/10/6/3 dotted 16th -> dotted quarter (16th flags -2); 11/1/10/3/1 dotted quarter blue -> plain; 15/1/12/9/3 dotted
  quarter gained with its tie stop and crescendo; 15/1/12/11/1 quarter gained (with its natural; its chord partner 11/3 carries the dot, 11/1 does
  not -- dot binding not checked); two chord partners blue -> plain; red bars 31 -> 30; notes not written 990 -> 988.
- Judged (Sean's answers on these pages, 236 Litolff + 214 Brahms): right->wrong 0, unwritten->wrong 0; judged score tables identical OFF and ON.
No question for Sean arose: every change is settled by his 12-10 beam rule and his 2.407 r6 slash ruling and the print.

## 2.407 r6 (2026-12-11, built OFF, page read done) -- a tremolo slash is not a beam (STAGED GATHER `beam_ink.read_end`)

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
that touches no unclaimed band ink (`_slash_joins_nothing`); a slash touching a band stays "cannot tell".
Resumed after the restart (second agent, tree 01a8f4178): the first build fixed NONE of the p15 stems. A one-page dump of the band-ink inputs showed
why: the tremolo claim's mask (filed in the page map's reduced frame, brought back to page px) misses the slash's own edge by a row, so that row
stands as one-row band ink the slash touches, and the guard kept it "cannot tell". Fix: band ink lying wholly on the slashes' own rim
(`SLASH_RIM_SPACES` 0.1 sp, OURS) is the slash's; band reaching past the rim (a beam running on, a slash the claim holds only in part) still keeps
the guard. p15, every stem end (2,772) OFF vs ON: 16 of 18 slashed "cannot tell" tips read no beam; the rest unchanged; no end that read a beam moved.
One more change is an eighth rest's stroke (15/1/2/7: the tremolo finder claimed the rest's hook, 2.389b's family): no beam either way, no note.
Controls (real p15 pixels, `test_tremolo_slash_not_a_beam_2_407r6.py`, `dev/make_fixture_2407r6.py`): 15/1/9/4/8 + 3 slashed stems (one down)
fail OFF, pass ON; a 3-stem beamed group, a two-beam stem, another owner's claim at a tip and a part-claimed slash keep their reading; the guard
and the rim each fail when loosened. No slashed beamed group stands on p15. r5 and 2.419 controls pass with the rule on.
Read (Brahms 11+15+16, Litolff 2, --from gather, tag 20261210-night, tree 01a8f4178, `out/lane-report/2407r6`):
- Litolff 2: nothing changed in the file (red bars 15 -> 15, not written 297 -> 297).
- Brahms: notes +33 (p11 8, p15 15, p16 10), all dotted quarters (32 plain, 1 blue: 15/1/10/9/2), 0 notes lost, 0 values changed; beams +0 -0;
  dots +33, accidentals +13, wedges +6 (the written notes' own); notes not written 1590 -> 1557; red bars 55 -> 58.
- The 3 new red bars each write the right dotted quarter beside an event that was already wrong (print crops `out/print/2407-tremolo/r6_newred_*`):
  P11 b23 a slashed dotted quarter read as a half; P11 b25 a slashed dotted quarter read as a dotted 16th; P11 b56 (p16) a chord member written as
  a second onset. Hidden while the bar held an unwritten note.
- Judged: right->wrong 0, right->narrowed 0, unwritten->wrong 0 on both plates.
- Of the 16 p15 heads the by-switch file lists, 13 back; not back: 15/1/10/11/2 (the claim holds only part of a slash: "cannot tell", rule 8),
  15/1/12/9/3 and 15/1/12/11/1 (no slash: a slur crosses the stem tip and is read as a one-stem band; crop `r6_notback_15_1_12_9.png`).
Stop rule: notes not written -33 and beams even, red bars +3 (each truthful). Not verified: Brahms p12, the frozen sample, the fast tier, OFF==record
(re-gather mode), Litolff 2/1/9/4/8 (a natural's bars, different cause), the slashes read as beam levels where no claim stands (P11 b25).
