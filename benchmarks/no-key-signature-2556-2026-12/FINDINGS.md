# 2.556 -- a staff that prints no key signature has none: STOPPED AT STEP 0 (count first), nothing built

Lane 2.556, branch `lane-2.556`. Path: STAGED, ADJUDICATE key reader (`adjudicators/header.py`) and the GATHER marker/template readers
it reads. No code, no flag, no gather, no page read. Records read (streamed, never loaded whole): Mahler 5 Peters (20261215-fifth),
Tchaikovsky 4 Jurgenson pdf pp 136-145 (20261215-fourth), Brahms 1 Breitkopf (20261213-night), Mozart 40 Barenreiter (20261214-third),
Beethoven 5 Litolff (20261213-night). Truth of "printed key" is MY OWN LOOK at the page crops (labelled mine, not Sean's).

## Cause and process lesson (first)

CAUSE. The count 2.552 made is real and larger than it saw, but it is NOT one mechanism. Of 60 seeded no-signature brass/timpani
staves, 40 are decided a key that is not printed (66%), 3 abstain, 17 are right (the 17 are a sample of the zero-decided ones, not all).
The 40 wrong split four ways, by the reader and the pixels it took:
 * M1  (27 of 40) ADJUDICATE `_marker_run`: the detector's accidental-shaped box in bar 1, on the staff's OWN ink, standing 4-9 staff spaces
   after the clef and touching or just before the first head, is counted as slot 1 of the signature. 30 of the 32 `markers` wrongs carry
   `place_why = no_order_fits` in the verdict detail (the by-place reader said the box fits NO slot of the fixed order) and it only ever RAISES, it
   never refuses; `_in_fixed_order` does not judge a one-kind run; nothing tests the first slot against the clef. `_family_in_bar` (head_right) is
   hard-wired False (measured 2.201: it took 4 real Litolff flats), so no role test exists.
 * M1b (5 of 40) the same run, but the "accidental" is a NEIGHBOUR staff's ink inside this cell's padded window: 3.2-4.2 staff spaces outside
   the own staff (Brahms p11 trumpet, timpani, horn rows; Tchaik p145 s0 timpani).
 * M2  (5 of 40) INFER `fill_part_key` writes the part's or the document's key on a staff that abstained: 2 take their value from the wrong
   markers of the sister staves of the same part (Mahler 2/0/5, Brahms 11/0/5: M1 propagating), 3 are Mahler p3 staves the record names Trombone
   / Tuba (they print as horns / trumpets), whose own read of 0 is refused `disagrees_with_document` / `disagrees_with_system` because the
   no-signature convention is keyed on the instrument NAME (that is the name fault, 2.552 item 4 / 2.542 / 2.547, not the key reader).
 * M3  (3 of 40) the TEMPLATE fitter (`key_signature_template.read_key_signature`, `fitted_no_markers`, no markers at all) counts one flat that is
   printed 11-20 staff spaces after the clef, after the first notes, because its header window runs to the first barline or 16 spaces
   (`staff_header.HeaderWindowConfig.max_width_spaces`), not to the first note (Tchaik 143/1/4, 144/1/2, 144/1/3).
Corroboration is circular: in 10 of the 32 `markers` wrongs the part check "agrees_with part_majority", and in 4 the template had said 0 (the
right answer) and was outvoted by the marker run (Brahms p11).

PROCESS LESSON. The detector's boxes are not the fault; the failure is that a "key signature" has no definition in the decision. The
locator measured `a key signature is printed hard against its clef (<= 2.0 spaces)`; the marker reader admits anything to about 14.5 spaces. The
control below shows that one measurement separates the two populations, but it covers M1/M1b only; M2 and M3 need different edits (and M2's
three Mahler rows belong to the naming lanes). A count taken from one score by eye (12) was low by 3.3x once the same look was extended to
every brass/timpani system start on three scores. STOPPED per the brief: the cause is more than one mechanism. Nothing built.

## Step 0 counts

Seed: 60 staves, drawn how: every horn / trumpet / timpani system-start staff on Mahler (43 found, by the record's instrument names plus
position in the brass block where unnamed; I looked at all 43: ALL print no signature), on Tchaikovsky (29 found, looked at all) and on
Brahms (168 by record name; looked at the 7 decided non-zero and 3 samples). The cap of 60 was filled by taking EVERY staff the record
decided non-zero or abstained on (45) plus 15 zero-decided ones, spread evenly (5 Mahler, 3 Tchaik, 3 Brahms, 3 Mozart, 3 Beethoven). The 17 right
are therefore a sample and say nothing about the rate of right zeros; the non-zero decisions are complete for these three scores (Mahler 16 + 1
abstained of 43 = 37% of its brass/timpani staves; Tchaikovsky 17 + 2 of 29; Brahms 7 of 168). Mozart (horn staves 3 and 4 of 44 systems: 86 decided 0, 2
abstained) and Beethoven (78 brass staves, all decided 0) have no wrong decision. Print vs record: Tchaik 7 zero-decided staves looked at and not
in the 60; 3 Mahler wrongs (p3 s0 staves 4, 5, 6) are counted as horns/trumpets by the PRINT and as Trombone/Tuba by the RECORD.

Tally: Mahler 16 wrong / 1 abstained / 5 right (of 22); Tchaikovsky 17 / 2 / 3 (of 22); Brahms 7 / 0 / 3 (of 10); Mozart 0 / 0 / 3; Beethoven 0 / 0 / 3.
Right = decided 0. All 60 print no signature (my look). All 40 wrong are on the print sheets.

| score | p/s/i | instrument (record) | record key | reader | verdict | mechanism | leftmost marker: gap from clef / to first head (sp) / off own staff (sp) / step vs slot-1 |
|---|---|---|---|---|---|---|---|
| Mahler | 0/0/7 | Trumpet | 0 | fitted_no_markers | right | ok | - |
| Mahler | 2/0/4 | Horn | 0 | fitted_no_markers | right | ok | - |
| Mahler | 2/0/5 | Horn | 1 | key_from_other_systems | wrong | M2 fill (part_majority) | - |
| Mahler | 3/0/4 | Trombone | 4 | key_from_document_majority | wrong | M2 fill (document_majority) | - |
| Mahler | 3/0/5 | Tuba | 4 | key_from_document_majority | wrong | M2 fill (document_majority) | 7.81 / - / 1.06 / 9.96 vs 4.0 |
| Mahler | 3/0/6 | Trombone | 4 | key_from_document_majority | wrong | M2 fill (document_majority) | - |
| Mahler | 3/0/9 | Timpani | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.68 / 0.53 / 0.0 / 7.99 vs 2.0 |
| Mahler | 4/0/3 | Horn | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.25 / 0.61 / 1.8 / 11.89 vs 0.0 |
| Mahler | 4/0/4 | unnamed | 1 | markers | wrong | M1 marker = own bar-1 accidental | 6.99 / 0.68 / 2.01 / 11.98 vs 0.0 |
| Mahler | 4/0/7 | Timpani | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.49 / 0.38 / 0.0 / 4.95 vs 2.0 |
| Mahler | 5/0/3 | Horn | 0 | fitted_no_markers | right | ok | - |
| Mahler | 6/0/3 | Horn | - | no_evidence | abstained | abstain: no evidence | - |
| Mahler | 6/0/4 | Horn | -1 | markers | wrong | M1 marker = own bar-1 accidental | 8.1 / 0.49 / 1.91 / 12.18 vs 6.0 |
| Mahler | 6/0/8 | Timpani | 1 | markers | wrong | M1 marker = own bar-1 accidental | 8.08 / 0.45 / 0.02 / 8.05 vs 2.0 |
| Mahler | 7/0/6 | Trumpet | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.26 / 0.19 / 0.0 / 6.74 vs 0.0 |
| Mahler | 7/0/10 | Timpani | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.19 / 0.55 / 0.0 / 5.01 vs 2.0 |
| Mahler | 8/0/6 | Trumpet | 1 | markers | wrong | M1 marker = own bar-1 accidental | 6.54 / 0.52 / 0.47 / -1.0 vs 0.0 |
| Mahler | 8/0/10 | Timpani | 0 | fitted_no_markers | right | ok | - |
| Mahler | 9/0/4 | Horn | 1 | markers | wrong | M1 marker = own bar-1 accidental | 6.23 / 0.53 / 0.0 / 6.03 vs 0.0 |
| Mahler | 9/0/5 | Horn | 1 | markers | wrong | M1 marker = own bar-1 accidental | 6.39 / 0.48 / 2.73 / 13.06 vs 0.0 |
| Mahler | 9/0/6 | unnamed | 1 | markers | wrong | M1 marker = own bar-1 accidental | 6.49 / 0.48 / 0.0 / 5.96 vs 0.0 |
| Mahler | 9/0/7 | Trumpet | 0 | fitted_no_markers | right | ok | - |
| Tchaik | 136/0/6 | Horn | 0 | fitted_no_markers | right | ok | - |
| Tchaik | 142/0/4 | Horn | 1 | markers | wrong | M1 marker = own bar-1 accidental | 6.17 / 0.67 / 0.0 / 6.8 vs 0.0 |
| Tchaik | 142/1/6 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 8.53 / 0.57 / 0.0 / -0.06 vs 4.0 |
| Tchaik | 142/1/7 | unnamed | - | mixed_marker_kinds | abstained | abstain: marker run mixed (flats + natural) | 12.47 / 0.45 / 0.0 / 6.94 vs 4.0 |
| Tchaik | 142/1/8 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 8.78 / 0.28 / 0.0 / 4.98 vs 4.0 |
| Tchaik | 142/1/11 | unnamed | - | needs_clef | abstained | abstain: clef abstained | - |
| Tchaik | 143/0/2 | unnamed | 0 | fitted_no_markers | right | ok | - |
| Tchaik | 143/0/4 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 4.15 / 4.53 / 5.68 / 18.46 vs 4.0 |
| Tchaik | 143/1/2 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 8.05 / 0.49 / 0.0 / 8.05 vs 4.0 |
| Tchaik | 143/1/3 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 8.36 / 0.62 / 0.0 / 7.28 vs 4.0 |
| Tchaik | 143/1/4 | unnamed | -1 | fitted_no_markers | wrong | M3 template fit read 1 bar-1 flat | - |
| Tchaik | 144/0/2 | unnamed | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.24 / 1.13 / 1.13 / 10.57 vs 0.0 |
| Tchaik | 144/0/3 | unnamed | 2 | markers | wrong | M1 marker = own bar-1 accidental | 6.68 / 1.52 / 0.71 / 9.62 vs 0.0 |
| Tchaik | 144/0/4 | unnamed | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.28 / 0.75 / 2.09 / 12.31 vs 0.0 |
| Tchaik | 144/0/7 | unnamed | 0 | fitted_no_markers | right | ok | - |
| Tchaik | 144/1/2 | unnamed | -1 | fitted_no_markers | wrong | M3 template fit read 1 bar-1 flat | - |
| Tchaik | 144/1/3 | unnamed | -1 | fitted_no_markers | wrong | M3 template fit read 1 bar-1 flat | - |
| Tchaik | 144/1/4 | unnamed | 1 | markers | wrong | M1 marker = own bar-1 accidental | 7.49 / 0.53 / 2.77 / 13.02 vs 0.0 |
| Tchaik | 145/0/6 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 7.63 / - / 0.0 / 6.78 vs 4.0 |
| Tchaik | 145/0/7 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 7.62 / 0.61 / 0.0 / 7.24 vs 4.0 |
| Tchaik | 145/0/8 | unnamed | -1 | markers | wrong | M1 marker = own bar-1 accidental | 7.74 / 0.32 / 0.0 / 4.12 vs 4.0 |
| Tchaik | 145/0/11 | unnamed | -1 | markers | wrong | M1b marker = NEIGHBOUR staff ink | 2.9 / 4.66 / 3.54 / 15.22 vs 6.0 |
| Brahms | 0/0/6 | Horn | 0 | fitted_no_markers | right | ok | - |
| Brahms | 11/0/5 | Horn | -1 | key_from_other_systems | wrong | M2 fill (part_majority) | - |
| Brahms | 11/0/6 | Horn | -1 | markers | wrong | M1 marker = own bar-1 accidental | 4.7 / 0.15 / 0.0 / 6.58 vs 4.0 |
| Brahms | 11/0/7 | Trumpet | -1 | markers | wrong | M1b marker = NEIGHBOUR staff ink | 4.95 / - / 3.25 / -6.56 vs 4.0 |
| Brahms | 11/0/8 | Timpani | 1 | markers | wrong | M1b marker = NEIGHBOUR staff ink | 8.47 / - / 4.15 / 15.9 vs 2.0 |
| Brahms | 11/1/5 | Horn | -1 | markers | wrong | M1b marker = NEIGHBOUR staff ink | 4.64 / - / 3.57 / 14.89 vs 4.0 |
| Brahms | 11/1/6 | Horn | -1 | markers | wrong | M1 marker = own bar-1 accidental | 4.61 / 0.29 / 0.0 / 6.29 vs 4.0 |
| Brahms | 11/1/7 | Trumpet | -1 | markers | wrong | M1b marker = NEIGHBOUR staff ink | 4.84 / - / 3.3 / -7.0 vs 4.0 |
| Brahms | 12/1/7 | Trumpet | 0 | fitted_no_markers | right | ok | - |
| Brahms | 14/0/8 | Timpani | 0 | key_from_other_systems | right | ok | 5.68 / 0.15 / 4.85 / 17.63 vs None |
| Mozart | 0/0/3 | Horn | 0 | fitted_no_markers | right | ok | - |
| Mozart | 0/0/4 | Horn | 0 | key_from_other_systems | right | ok | - |
| Mozart | 2/0/4 | unnamed | 0 | fitted_no_markers | right | ok | - |
| Beeth | 1/0/4 | Horn | 0 | fitted_no_markers | right | ok | - |
| Beeth | 1/0/5 | Trumpet | 0 | fitted_no_markers | right | ok | - |
| Beeth | 1/0/6 | Timpani | 0 | fitted_no_markers | right | ok | - |

Distances are page pixels / staff-space (`staff_spacing`), from the record's `glyph_box` page boxes matched to the `keysig_marker` row by class,
cell x and y. "off own staff" = how far the box centre stands outside the own five lines (a ledger note reaches about 2.7). First test that
departed for every M1/M1b row: GATHER `_gather_keysig_markers` admits the box (key-class or accidental-shape up to `_keysig_header_limit`); ADJUDICATE
`header._marker_run` counts it as slot 1 with no test of its distance from the clef or of the fixed step (`place_why: no_order_fits`,
`header_ink_refused: not_more_slots` on all 32).

## (c) Reverse control: the real signatures (same scores)

85 real one-sharp / one-flat signatures (clarinet staves in Mahler A: 9 one sharp, Brahms B-flat: 48 one flat, Beethoven B-flat: 28 one flat,
all decided by `markers`; print confirmed on 6 by sheet): the leftmost marker stands 0.21-1.64 staff spaces from the clef's right edge in 84 of 85
(median 1.10), 0 outside 0.31 of the own staff, the sign's step within 1.5 half-steps of the clef's slot-1 step in 84 of 85, and touches a head in
3 (Beethoven only). The one exception (Beethoven 5/1/0) is a matching gap, not a wrong key: the print has the flat hard against the clef (checked)
but the matched marker is the in-bar flat at 8.49 spaces. Wrong-marker rows: 4.15 or more spaces from the clef except Brahms p11 (4.6-4.95), 145/0/11 (2.9, a
neighbour's ink) and 143/1/3 (a box LEFT of the clef). So between 1.65 and 2.9 spaces there is a gap that contains the locator's own 2.0.
Reverse side NOT built: this is the evidence a build would stand on, not the build.

## What was not done / not run

No flag, no code, no re-adjudication, no re-export (stopped), no tests, no `check`, no judged replay, no bar-truth run. Truth is my look (60
staves, plus 6 control crops), not Sean's. Brahms unseeded brass (158 of 168, all decided 0 or by fill) not looked at. Tchaik p140/141 system 2 (7
staves, strings) not read. The template reader's own pixels are not on the record (only `n_accidentals`); M3 distances come from the glyph list.
Scratch: 17 MB at /private/tmp/claude-501/s/939606582134/scratchpad/s2556 (+ sheets 1.6 MB on the Desktop); page renders held in memory only.

## Proposed split (not started, for the manager)
 1. M1 + M1b (32 of 40): the key's first slot must stand hard against the clef and the signs ride the clef's fixed steps; a box on another
    staff's ink is not this staff's. One flag, ADJUDICATE `_marker_run` / `_in_fixed_order` (+ GATHER `_gather_keysig_markers` for the neighbour ink).
 2. M3 (3): the template window ends at the first note, not at the barline.
 3. M2 (5): 2 vanish with (1); 3 belong to the naming lanes (2.542/2.547: the no-signature convention keyed on a mis-named staff).

Sheets: /Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2556-sheets/ (sheet1-4_wrong_keys_*.png, KEY.txt): the 40 wrong, print only, clef
through the first note. Tools: `tools/` here (extract / analyse / run_all / ctl_stats / dec; paths are the scratchpad's).

## Round 2 (2026-12-15): Rule A and Rule B built, both default OFF

**Cause and lesson first.** STAGED, ADJUDICATE (`header._staff_reading` / `_marker_run`) and GATHER (`key_signature_template.read_key_signature`): the key reader took the signs it found anywhere in the first bar and asked only whether they could be a key in the fixed order, never whether they STAND where a key stands -- directly after the clef, on the staff's own lines, before any note. A flat before the bar's first note, a sign on a neighbour staff's ink, a sign three spaces off the clef all passed. Lesson: a reader that is told "find the signs in this window" needs the window's musical definition (clef to first note), not a width; and the by-place verdict `no_order_fits` is not that definition (15 of 85 real signatures carry it too), so it was recorded, not used alone.

**Built (two flags, default OFF, both in `docs/flags-2026-09.md`)**
- `OMR_KEY_OWN_SIGNS` (Rule A, ADJUDICATE): a marker is refused as this staff's key when (a) its centre lies more than 3 spaces (a ledger's reach) outside the staff's own five lines (another staff's ink), (b) it stands left of the own clef's right edge, or (c) the first sign of the run starts more than 2.0 spaces from the clef (`key_signature_locator`'s measured "hard against the clef"; real signatures 0.21-1.64 sp, wrong 2.9+). (c) is the narrowing, (a)(b) the convention. A refused run is read as a staff with no marker: the fitters speak; then the key is DECIDED 0 (`no_signature_read`) where the system key object read the header ink and holds no sign next to the clef (`own_slots` 0, no piece, same clef), else the staff abstains `own_signs_refused` with the refused key as candidate. The refused signs are not key-sign members for `ownership._keysig_marker_row`, so they fall to their notes.
- `OMR_KEY_TEMPLATE_AT_CLEF` (Rule B, GATHER reader): the template reader's signs are the run standing from the clef's right edge, each within 2.0 spaces of the last; a flat or sharp printed before the bar's first note is no longer the key. Where the clef is not found the window is unchanged.
- NEVER: a key from a sign that touches or precedes a notehead and stands away from the clef; a key taken from part, sister staff or another system by these rules; a real signature refused (first sign within 2.0 sp of the clef); where no clef box is found (b)(c) are not judged (cannot tell).

**Controls (real pixels; `tools/omr/tests/test_key_own_signs_2556.py`, 17 pass).** Six must-not-decide staves (Mahler 4/0/3, 9/0/5; Tchaikovsky 144/0/3, 145/0/7; Brahms 11/0/7 the neighbour-ink case, 11/1/6) from the saved records' own marker rows and clef boxes; six real signatures (two per publisher, Beethoven 5/1/0 included: its one marker is an in-bar flat 8 sp out and is refused, the real flat is left to the fitters). The control can fail: with the two numbers loosened to 99 the must-not-decide tests fail. Also run and green: test_keysig_marker_ink, test_keysig_second_reader, test_flag_default_direction, test_key_kind_slots(+real_cases), test_key_signature, test_key_signature_template (all touched/related files).

**Measure** (saved records re-adjudicated + re-exported, OFF vs ON, tools in `tools/readj.py keydiff.py pitchdiff.py tpl_reader.py`; keys are `key_signature` verdicts; the print answer is my look, labelled mine). Rule A is measured on the saved record (ADJUDICATE); Rule B is a GATHER reader and is measured at reader level on the header crops (`tpl_reader.py`), not in a record.

| score | seeded wrong staves | Rule A alone, saved record | Rule B at reader level |
|---|---|---|---|
| Mahler (16 wrong) | 12 marker runs | 11 -> 0 (right); 8/0/6 -> -1 (template) | 8/0/6 -1 -> 0 |
| | 4 fills | 2/0/5 fill 1 -> 0 (sister staves now 0); 3/0/4,5,6 unchanged (mis-named Trombone/Tuba, not mine) | |
| Tchaikovsky (17 wrong + 2 abstained) | 14 marker runs | 13 -> 0 (right); 142/0/4 -> -1 (template); abstained 142/1/7 -> 0 (right) | 142/0/4 None -> 0 |
| | 3 template | unchanged (GATHER) | 143/1/4 -1 -> 0, 144/1/2 -1 -> 0, 144/1/3 -1 -> 0 |
| Brahms (7 wrong; pages 0 and 11 only) | 7 | all 7 -> 0 (right): 11/0/5 (the fill: sister staves now 0) 11/0/6 11/0/7 11/0/8 11/1/5 11/1/6 11/1/7 | |
| Mozart, Beethoven | 0 wrong | 0 decided values changed | |

Marker-run wrongs (32): 30 decided 0 by Rule A alone, 2 (Mahler 8/0/6, Tchaikovsky 142/0/4) fall to the template fitter and decide -1 / stay wrong until Rule B is in the gather. Template wrongs (3): 0 at reader level with Rule B; unchanged in the saved record (GATHER). One further wrong the seed did not list, Tchaikovsky 144/0/1 (print: clef, a sharp before the first note, no signature; decided +1 by the template), is 1 -> 0 under Rule B at reader level. Fills: 2 of the 5 disappear (Mahler 2/0/5, Brahms 11/0/5), 3 do not (the mis-named Mahler trombone staves).

Controls at reader level (Rule B, 12 real staves): all keep their value except Beethoven p5 1/0 (-2 -> -1; print shows one flat next to the clef, so ON is right, my look). Mahler 0/2, 3/0, Tchaikovsky 136/12, Brahms 0/2, Beethoven 1/2, 5/1/2 unchanged.

Decided keys changed on five scores (value): Mahler 12 (all in the table above, print answer 0); Tchaikovsky 14 (13 marker-run wrongs + 142/1/7 abstained -> 0 + 145/0/11 -1 -> 0; 142/0/4 stays wrong); Brahms 9 on the two-page slice (7 wrong staves right; 0/0/6 and 0/0/7 -1 -> 0 are an artifact of the slice -- the whole-movement OFF already holds 0 there and the print shows horns/trumpets/timpani with no signature, so 0 is right); Mozart 0, Beethoven 0. Right keys changed: 0. The reason of 15 Beethoven and 4 Mozart real-signature staves changed (read from markers -> carried from document majority or key_slots), value identical: Rule A refuses some real Litolff runs' markers ('before_the_clef', 'not_next_to_clef' on 4/1/0, 5/0/1, 9/0/1 and others). That is a loss of READ status on real keys and is NOT yet explained; look before any landing.

Pitches changed (notes): Mahler 4 (3 sit on staves whose key changed: G -> G sharp, where the sharp stood against the note; 1 is the fill F sharp -> F); Tchaikovsky 4 (2 on key-changed staves, 2 on 145/0/4, G -> G sharp); Brahms slice 9 (all on staves whose key changed: 7 horn notes E -> E flat where the flat stands against the notehead in print, 2 B flat -> B on the slice artifact); Mozart 0; Beethoven 4 (E5 -> E flat 5 x3 on clarinet 5/1/0 where the print shows a flat before the beamed group; F2 -> F sharp 2 on 8/1/9 where the print shows a sharp against the note). By my look all 21 changed pitches are right; none is on a wrong staff.

**Landing test, line by line**
- >= 28 of 32 marker-run wrongs decided 0 or abstained: 30 of 32 (A alone). MET.
- all 3 template wrongs decided 0 or abstained: 3 of 3 at reader level with Rule B; not in a saved record (GATHER reader). MET at reader level only.
- none decided another key: NOT MET for Rule A alone (Mahler 8/0/6 -> -1, Tchaikovsky 142/0/4 -> -1, both the template fitter); met at reader level with Rule B on.
- 0 right keys changed on five scores: MET by value (0); reason changed on 19 real-signature staves (see above).
- bar truth: Litolff p2, p3: right->wrong 0, no change; Brahms: NOT CHECKED (no truth page held by the two-page slice's files; the p0 slice changes 2 pitches on slice-artifact staves).
- judged right->wrong 0: Litolff 0 (wrong->right 0); Brahms 0 on the pages-0-and-11 slice (wrong->right 0).
- `check` not above main: see below.

**Not run / limits.** Brahms was run on pages 0 and 11 only (the streamed rows of those two pages, OFF and ON from one stream, no copy), not the whole movement: the slice's key reading of other pages is the record's, so its OFF differs from the full OFF in the places named. Rule B is not in any saved record (needs a re-gather of the pages it touches); no gather was run. Brahms page-1 bar truth not checkable on the slice. `Mahler p3` trombone/tuba staves untouched. The full fast tier was not run.
Scratch: about 20 MB under the scratchpad (r2/).

`python3 -m tools.omr.staged.check`: TOTAL open=247, equal to main (not above). test_flag_docs_match_predicates, test_flag_triage: green after rewording the flag rows' default cell.
## Round 3 (2026-12-15): Rule A keeps a real signature (STAGED ADJUDICATE; `OMR_KEY_OWN_SIGNS`, default OFF; no new flag)

**Cause and process lesson first.** Round 2's Rule A measured "the signature stands next to the clef" from the first BOX the detector drew, against the clef's detector BOX. On Litolff (a merged scan) and Barenreiter the first box is often not the first sign: the flat hard against the clef is merged into the clef's ink and unboxed, so the detector boxed slot 2 or 3 and the first box stood 2.05-2.3 spaces out; or the first flat is set into the clef's tail so its box's left edge stands inside the clef box. Both are the same fault: the rule asked where the first BOX was, not where the signature's INK starts. The system key object (a different source: raster pieces read outward from the clef's edge, filed at GATHER) already held the answer on every one of these staves (3 read pieces, slot 1 within 1.8 spaces of the clef). Process lesson: round 2 chose its real-signature controls from the staves the detector boxed WELL (Clarinet staves with a marker at 0.2-1.6 spaces: 85 of them), so the control could not contain the staves the rule would refuse; it was a control for "a well-boxed signature passes", never "a signature passes". A control for a refusal rule must be the staves the rule REFUSES, taken from the saved rows by a diff, not by a model of what a real signature looks like. Round 3 took its controls from the round-2 OFF/ON diff itself.

**Step 0 trace (my look, labelled mine; numbers from the saved rows).** The brief's 19 staves are the staves whose key reason changed in round 2 (Litolff 15, Mozart 4). By the print they are not 19 real signatures: 13 real signatures lost a `markers` read; 4 print NO signature; 2 are real signatures that GAINED a markers read. Test that refused, per staff (first sign gap from the clef box / from the clef's ink claim, spaces):
- (a) the clef edge is a box, not the ink: Litolff 1/0/9 (alto; box edge 2.04 out, ink edge 1.70), 6/0/3 (bass; 2.02 -> 1.94), and three where the first flat is set into the clef's tail so its left edge is inside the box but its body is right of the ink: 2/0/2, 4/1/0, 6/1/7 (centre 0.16-0.43 spaces right of the edge). 5 staves.
- (d) the detector boxed only slot 2 or 3; slot 1 stands hard against the clef, unboxed, and the key object's raster pieces start there (first piece centre 1.5-1.8 spaces from the clef): Litolff 5/0/1 (box 2.6), 9/0/0 (2.1, 3.3), 9/0/1 (2.15), 12/0/1 (2.1), 12/1/7 (2.2), 13/0/3 (bass, one box at slot 3, 3.1), Mozart 7/1/7 (2.2). 7 staves. Three sheets looked at (mine): the first flat stands against the clef on every one.
- (d2) Litolff 5/1/0 (B-flat clarinet, written D minor = one flat; the print shows one flat hard against the clef): the only marker is a bar's flat 8.5 spaces out; OFF's `markers` read was that flat by accident, the real flat was never boxed. Rule A refuses the bar's flat (right); the staff's own template read is -2 (wrong, Rule B's: -2 -> -1), so ON carries -1 from the part. 1 staff, not Rule A's to fix.
- no-signature staves (value 0, reason moved from carried to own read; gains): Litolff 5/1/2 (the marked ink is the clef's own tail), 7/0/6, 13/1/6 (neighbour / bar ink), Mozart 16/0/3 (neighbour ink). 4 staves. Also Mozart 8/0/5 and 18/0/0: real 2-flat signatures whose reason went carried -> markers (neighbour ink refused), gains. 2 staves.
- (b) key change inside a line / after a clef change: NONE of the 19. (c) a real signature further than 2.0 spaces from the clef on this publisher: NONE (the 2.0 holds; every real signature has its first INK within 1.8). The STOP gate (most are (b)) did not fire.
Leftovers: Tchaikovsky 145/0/11 prints a bass clef and nothing after it (the one flat is a later mark): decided -1 -> 0 is RIGHT (my look). Beethoven p5 1/0 under Rule B: Clarinet in B-flat, concert C minor 3 flats, written D minor, the print shows ONE flat: -2 -> -1 is RIGHT.

**Built.** The rule, as a musician says it: *a key signature stands directly after its clef -- on the staff's own lines, before any note; a sign against a notehead belongs to that note. Never a key from another staff, part or system; never a real signature refused.* In `header.py` (the number stands beside it, never in it):
1. the clef edge for the distance is the clef's OWN INK, the page-wide reader's `clef_pagewide` claim (`clef_own_ink_right`), the box only where there is no claim;
2. a sign is "before the clef" when its CENTRE is left of the clef BOX's edge (not its left edge); judged only where a box was found (cannot tell otherwise);
3. a run first boxed past 2.0 spaces still stands next to the clef where the key object's own read pieces (`key_pieces_canonical`) begin hard against the clef and the sign stands on one of them; the others are refused with their signed margin (`own_signs_margin`: gap, margin).
`ownership.adjudicate_accidental_owner` declares `Q.CLAIMED_AREA` (it reads it through `own_sign_marks`; found by the first page run, an UndeclaredEvidence). NEVER: a key from another staff, part or system; a refused real signature; no key judged where no clef edge is found. Round 3 only RELAXES round 2 (checked on every staff of every named page: the kept set is a superset of round 2's on all 456 staves with markers).
Two designs tried and dropped, by a measure: (i) "before the clef" by the clef's ink claim: it overreaches a bass clef's dots into the first sharp (Mahler 2/0/3, 4/0/1, Tchaikovsky 142/0/5, 145/0/16: real first sharps refused; kept as controls), and over Litolff 4/1/9's alto clef it changed the OFF run (`mixed_marker_kinds`, measured at page level); (ii) a looser 2.0 (a number, not a convention).

**Controls (real saved rows; `tools/omr/tests/test_key_own_signs_2556_r3.py` + fixture `keysig_own_signs_2556_r3_real.json`, 24 staves; 44 pass with the round-2 file).** 18 real signatures keep their signs (Litolff 11, Barenreiter 3, bass-clef first sharps 4); 5 must-refuse staves still refuse; 4/1/9 stays as OFF; the pieces control fails when the pieces are removed (9/0/0: refused, negative margin) and the ink-edge control fails when the claim is removed (1/0/9). Round 2's six must-not-decide and six real signatures: unchanged (its 17 tests pass). Also green: test_keysig_marker_ink, test_flag_default_direction, test_flag_docs_match_predicates, test_flag_triage.

**Measure tonight (page-level ADJUDICATE, OFF vs ON, one process, saved record rows of the named pages only; `readj3.py` = round 2's readj with `--pages --both`; the slice's key reading of other pages is the record's, so a slice OFF differs from the whole-movement OFF where noted).**
- Of the 13 real signatures that lost their read: Litolff 11 and Mozart 7/1/7 keep reason `markers` and value (page runs Beethoven pp 4,5,6 and the split on the rest; the marks they hold are identical to OFF's, so the decision is the same input); Litolff 5/1/0 does not (d2, above; Rule B's). 12 of 13.
- Of the 19: 12 + the 2 gained + 4 no-signature gains are no worse; none loses a real read except 5/1/0.
- Marker-run wrongs decided 0: Mahler 11 of 12 (8/0/6 -> -1 from the template: Rule B), Tchaikovsky 13 of 14 (142/0/4 -> -1 from the template: Rule B), Brahms 6 of 6 (pages 0 and 11 slice; four of them were already 0 on the slice by carrying). 30 of 32, as round 2.
- Right keys whose value changed: 0. Whose reason changed: Litolff 5/1/0 (above) and, on the slice, 5/1/2 (the slice artifact: the whole-movement OFF holds 0); Tchaikovsky 144/0/1 and 145/0/4 (`markers` -> `fitted_no_markers`, value 1 on staves printing no signature: still wrong, Rule B's); Mozart 8/0/5, 18/0/0, 16/0/3 and Brahms 7 (reason gains, value unchanged).
- Bar-truth pages (Litolff p2, p3; Brahms p1): at split level only 2/0/2 (p2) is touched and it is kept (= OFF); Brahms: no change. No re-export.

**Landing test, line by line.** 19 of 19 keep their own read: NOT MET as the brief counts them (the 19 include 4 no-signature staves and 2 gains); of the 13 real signatures that lost a read, 12 keep it, 1 (Litolff 5/1/0) does not until Rule B is in a gather. At least 28 of 32 marker-run wrongs decide 0: MET (30). 0 right keys change value on five scores: MET (0 at page level on the pages above); reason: see above, not zero. None decided another key once Rule B is in a gather: NOT RUN (needs the gather). Judged right -> wrong 0 and the bars: NOT RUN (need a re-export). `check`: NOT RUN (machine not quiet: load 10+ with the owner's read).

**Commands for tomorrow (not run).**
1. Whole-movement OFF/ON re-adjudicate + re-export on five scores, `bar_truth` and `judged`: for each record in `library/_shared-records/` (Beethoven 20261213-night, Brahms 20261213-night, Mozart 20261214-third, Tchaikovsky 20261215-fourth, Mahler 20261215-fifth): `OMR_SURYA_KEEP_ALIVE=0 python3 benchmarks/no-key-signature-2556-2026-12/tools/readj.py RECORD OUT --both` (one at a time; it files `keys.json`, `file.musicxml`, `hosts.json`), then `python3 -m tools.omr.staged.bar_truth` compare on Litolff p2, p3 and Brahms p1 and `python3 -m tools.omr.staged.judged score-file OUT_off OUT_on --doc litolff` / `--doc brahms`.
2. Rule B in a record (small page gathers, one command per plate): `OMR_KEY_TEMPLATE_AT_CLEF=1 OMR_KEY_OWN_SIGNS=1 python3 -m tools.omr.staged.gather` (the small-gather entry of docs/running.md section "small re-gathers") on: Tchaikovsky pdf pages 142 and 144 (the three template wrongs 143/1/4, 144/1/2, 144/1/3 and 144/0/1, 142/0/4), Mahler page 8 (8/0/6), Beethoven page 5 (5/1/0, the Rule B -2 -> -1 case) plus Litolff p2 as a control, Mozart page 7 as the control; compare the template rows' `n_accidentals` against the OFF record.

**Not run.** No whole-movement re-adjudicate or re-export, no gather, no page read, no OCR server, no full fast tier, no bar truth / judged replay, no `check` (machine busy). Page-level ADJUDICATE was run only on Beethoven pp 4-6, Tchaikovsky 142-145, Mozart 7,8,16,18, Mahler 2,3,4,6-9, Brahms 0,1,11; the rest of the named pages were examined at the rule's own split (the decision is a function of the marks it is given, which are identical to OFF's wherever the split keeps everything). Beethoven p3 and p2 had no page run. Seen but not mine: Tchaikovsky 145/0/10 prints five flats and is carried as 3 (the print, my look); Mozart / Litolff other no-signature wrongs.
Scratch: about 30 MB under the scratchpad (`r3/`), header rows of the named pages only; tools `r3_*.py` there.

**Update after the owner lifted the light-only limit (run, not finished).** I started the two heavy items as detached nohup chains, one job of mine at a time, `OMR_SURYA_KEEP_ALIVE=0`, `nice`, no `pkill`:
1. `/private/tmp/claude-501/s/939606582134/scratchpad/r3/whole/run.sh`: whole-movement OFF/ON re-adjudicate + re-export (`readj3.py --both`, flag `OMR_KEY_OWN_SIGNS`) in the order Litolff, Brahms, Mozart, Tchaikovsky, Mahler; after Litolff it writes `bar_litolff.txt` (`bar_truth compare ... --plate litolff`) and `judged_litolff.txt` (`judged score-file ... --doc litolff`), after Brahms `bar_brahms.txt` and `judged_brahms.txt`; `all.log` appears when the chain ends. Litolff's OFF arm alone was past 30 CPU-minutes at the time of this report (the earlier whole-movement run took about an hour an arm).
2. `/private/tmp/claude-501/s/939606582134/scratchpad/r3/ruleb/run.sh`: waits for (1) to finish, then the small page gathers that prove Rule B in a record, OFF (both flags 0) against ON (`OMR_KEY_OWN_SIGNS=1 OMR_KEY_TEMPLATE_AT_CLEF=1`), one plate at a time: Tchaikovsky pp 142-144, Mahler p 8, Litolff pp 2 and 5, Mozart p 7 (`python3 -m tools.omr.staged PDF --pages N --out ...`, records in `r3/ruleb/*_off.json` / `*_on.json`, `all.log` at the end).
Lines therefore NOT YET RUN at the time of this report: judged right -> wrong 0; bars (Litolff p2, p3, Brahms p1); right keys unchanged on five whole scores; "none decided another key once Rule B is in a gather". Read them from the files above when `r3/whole/all.log` and `r3/ruleb/all.log` exist (keys: `bee_off/keys.json` vs `bee_on/keys.json`; the page-level comparison script is `r3_cmp.py` in the scratchpad). A job in state T was only ever suspended by the manager's throttle; none of mine was killed or restarted.

## Round 3, page proof (partial) (2026-12-16)

**NOT LANDED 2026-12-16** -- `adjudicate_accidental_owner` declares `Q.CLAIMED_AREA` in `wants` and never reads it (inventory +1, wiring SCOPE-LATENT +1; the read is in `header.own_sign_marks`); `python3 -m tools.omr.staged.check` TOTAL open=248, status=broken (main 246). Next round fixes the declaration first. Page proof stopped by the manager before the last control finished; everything below is from files on disk.

**Arms.** Tree: `lane-2.556-pp` = `origin/lane-2.556` 4e7c2806a + `origin/main` a491b98d7 (merge clean, no conflict; tests: the two lane files plus 30 key/header test files, 1045 passed, 4 skipped, single process). Flags are read at: `OMR_KEY_OWN_SIGNS` -> `tools/omr/staged/adjudicators/header.py:302` (`own_signs_enabled`, called at `header.py:446`; STAGED ADJUDICATE); `OMR_KEY_TEMPLATE_AT_CLEF` -> `tools/omr/key_signature_template.py:100` (`at_clef_enabled`, called at `:212`; GATHER reader). 600 dpi, `--weights auto --route-weights`, `OMR_SURYA_KEEP_ALIVE=0`, two chains at once, outputs under scratchpad `l2556pp/`.
- Chain 1 (the owner's pages, ON only): Litolff gather pages 1,2,3 (counted 2,3), Brahms pages 0,1 (counted 1); both flags 1; compared with the main-tree read `read3/on/` (9138a50c2, no flags).
- Chain 2 (Rule B in a real record, both flags 0 then 1): Tchaikovsky pdf pages 142-144, Litolff pages 2,5, Mozart 40 page 7, Mahler 5 page 8.

**Read noise** (`worker silent for | surya failed | crop abandoned` per gather log): Litolff chain 1 ON 0; Brahms chain 1 ON 3, re-run alone 3 (same three lines, page 0: DEGRADED TWICE); Tchaikovsky OFF 3, re-run alone 3 (DEGRADED TWICE; its key verdicts are identical across the two OFF runs: 50 of 50 staves, 0 changed), Tchaikovsky ON 0; Litolff pp 2,5 OFF 0 / ON 0; Mozart OFF 0 / ON 0. Baseline `read3/on` Litolff 0, Brahms 0. Mahler page 8: BOTH arms crashed in `stroke_map.map_strokes` (`stroke_map.py:1768`, `half = (ln[4] - ln[0]) / 8.0`, IndexError: a staff with no lines; flag-independent, so a main-tree fault, not the lane's): NO RESULT.

**3a. The owner's pages (chain 1).**
- Litolff (clean): exported MusicXML differs from main's only by `rests +1 | slurs +2` = `glyph/3/1/1/2/9`, `3/1/1/2/3`, `3/1/1/4/2`, i.e. 2.531's (set aside). Red bars 17 -> 17, unread 4 -> 4, red 14 -> 14, partial 6 -> 6, blue 186 -> 186, notes 552+390 -> 552+390 (rests 368 -> 369), notes not written 419 -> 418. Key verdicts on the 53 staves of pages 1-3: value or outcome changed 0; one reason only (3/1/3 `key_from_other_systems` -> `fitted_no_markers`, value 0). `bar_truth compare` Litolff p2, p3: right->wrong 0, unwritten->wrong 0 on every kind (the only moved items are 2.531's rest and slur, unwritten -> right 1 each). `judged score-file --doc litolff`: RIGHT -> WRONG 0 (right 42 -> 42, wrong 1 -> 1, nothing else moved).
- Brahms: **NOT A RESULT.** Degraded twice (3 timeouts each). Part names unread on page 0 ("Staff p0-s0-5" for "Horn") and 45 notes lost (hosts 846 -> 785); `bar_truth` p1 right->gone 45 and `judged` were run on this degraded file and are not evidence for or against the lane (judged RIGHT -> WRONG 0, bar_truth right->wrong 0). What can be said: its key verdicts equal the clean baseline's on 41 of 41 staves (changed 0; 1 reason-only, 1/0/8). A flags-off control under the same load was started and killed unfinished at the manager's order: NOT RUN.

**3b. Rule B in a real record (chain 2); every changed key verdict with my look at the print (crops of the header; mine).**
- Litolff pp 2,5: OFF -> ON value changed on 4 staves: 2/0/4 -1 -> 0, 2/1/4 -1 -> 0, 5/0/4 -1 -> 0, 5/1/2 -1 -> 0. Print: treble clef and no sign next to it on all four = 0 is right: wrong -> right 4, right -> wrong 0. (Note: in chain 1's three-page gather these staves read the same in both arms, so the page-2 changes depend on the gather's page context.)
- **Litolff 5/1/0** (B-flat clarinet): OFF -1 `markers` -> ON -1 `fitted_no_markers`. Print: one flat hard against the clef (-1 right). The value is kept and is now the template reader's own read from the signs at the clef; the read status moved from `markers` (the bar's flat, by accident) to the template fit. Right -> wrong 0.
- Mozart page 7: 7/1/3 -1 -> 0 (print: treble clef, nothing after it; wrong -> right 1); 7/1/4 reason only (value 0).
- Tchaikovsky 142-144: 18 staves -1 / +1 -> 0 (OFF read clean of timeouts only in the sense that both OFF runs agree; both degraded by 3 timeouts): 142/0/4 (+1), 142/1/4, 142/1/6, 142/1/7, 142/1/8, 143/0/3, 143/0/4, 143/1/2, 143/1/3, 143/1/4, 144/0/1 (+1), 144/0/2, 144/0/3, 144/0/4, 144/1/1, 144/1/2, 144/1/3, 144/1/4. Print: all 18 are a treble clef with no sign after it = 0 is right. wrong -> right 18, right -> wrong 0, right -> abstained 0. The named cases 143/1/4, 144/1/2, 144/1/3 and 144/0/1 and 142/0/4 are all now 0 (the template wrongs are gone in a record, not only at reader level). 32 other staves unchanged in value.
- Mahler page 8 (8/0/6): NOT RUN (crash above).
- Right -> wrong in all of 3b: 0. Wrong -> abstained: 0. Staves that gained another non-zero key: 0 (none decided another key on Litolff, Mozart, Tchaikovsky). Reason-only changes noted above.

**Landing test, line by line.**
- >= 28 of 32 marker-run wrongs decided 0 or abstained: MET at page level in round 3 (30 of 32); in a real record the two template-fitter cases (Tchaikovsky 142/0/4 now 0; Mahler 8/0/6 NOT RUN) -> 31 of 32 seen, Mahler 8/0/6 not run.
- All 3 template wrongs decided 0 or abstained in a gather: MET (Tchaikovsky 143/1/4, 144/1/2, 144/1/3 all 0; also 144/0/1 and 142/0/4).
- None decided another key once Rule B is in a gather: MET on the four scores that ran (0 staves with a new non-zero key); Mahler NOT RUN.
- Litolff 5/1/0 keeps its own read: MET by value (-1, print one flat); the reason is now `fitted_no_markers` (template read), not `markers`.
- 0 right keys changed value: MET (0 on Litolff, Mozart, Tchaikovsky, and on Brahms pages 0-1 41 of 41 unchanged, the last degraded).
- Bar truth Litolff p2, p3 right -> wrong 0: MET. Brahms p1: NOT RUN (degraded arm; NOT A RESULT).
- Judged right -> wrong 0: MET on Litolff (0); Brahms NOT A RESULT.
- Read noise clean on every arm: NOT MET (Brahms ON x2, Tchaikovsky OFF x2 degraded; Mahler crashed).
- `check` not above main: NOT MET (248 vs main 246; status broken: inventory +1 and wiring SCOPE-LATENT +1 from the unread `Q.CLAIMED_AREA` declaration).
Scratch: `/private/tmp/claude-501/s/939606582134/scratchpad/l2556pp/` (scripts `chain1.py`, `chain2.sh`, `keydiff.py`, `cmp_c1.py`, `crop.py`, crops, bar_truth and judged outputs).

## Round 4 (2026-12-16 night; STAGED ADJUDICATE only; no gather, no page read, no fast tier)

**Cause.** Round 3 added `Q.CLAIMED_AREA` to the `wants` of `adjudicate_accidental_owner` because that adjudicator really does read it: when `OMR_KEY_OWN_SIGNS` is on, `_keysig_marker_row` calls the key rule's `header.own_sign_marks`, and that function reads the staff's `Q.CLAIMED_AREA` rows (the clef's own ink, the key object's pieces). So the declaration was TRUE; the read was two calls away, inside a helper in the other module, and a bare-name `from .header import own_sign_marks`. The two derived checks only follow a read to a same-module helper (wiring) or a one-hop `alias.name` sibling call (inventory), so they saw a declaration with no read (inventory +1) and, with no read to judge, a quantity filed on page/staff/system declared at glyph scope (wiring SCOPE-LATENT +1).
**Process lesson.** A `wants` entry whose read lives in a helper in another module is invisible to both derived checks; the cheap and honest cure is to make the adjudicator do the read itself, in its own body, on the subject it names, not to list the check as a known gap. Round 3 found both red marks only at the flip, because it ran the checks with the flags OFF (where the read does not happen) and never once with them ON.

**What changed (no change to what either key rule decides).** `ownership._keysig_marker_row` now reads `ev.rows(Q.CLAIMED_AREA, subject=<its staff>)` itself, only when `OMR_KEY_OWN_SIGNS` is on, and hands those rows to `header.own_sign_marks(..., claims=...)`, which uses them instead of reading them again (same rows, same staff; with no `claims` it reads as before). Flag off: no new read, the record is as before. No allow-list entry, no check edited. (A first try, a module-alias import of `header`, fixed inventory but not wiring, and was dropped.)

**Check.** `python3 -m tools.omr.staged.check`: TOTAL 246, status ok with both flags ON, and 246 ok with the flags unset (main 246, ok). Round 3's merge was 248 broken.

**Open point from the page proof, by reading only: Litolff staff 5/1/0.** Rule A did refuse that real printed flat. In the ON record (`l2556pp/c2/bee_on.json`, staff/5/1/0) the detector's `keysig_marker` (accidentalFlat, x 1383) is on the staff, yet the verdict reason is `fitted_no_markers`, a reason that is reached only when `_marker_run` was handed NO markers (`header.py` `_marker_run`: `if not marks: return None, "no_markers"`), so the own-sign split removed the one flat from `marks` (`own_sign_marks`, header.py line about 648). It kept its value (-1) only because in the no-markers branch the fitters speak before the refusal branch: `header.py` lines 766-777 (`tpl_row`/`fit_row` return `fitted_no_markers`) run before `if own_slots_refused:` (line 787), which is the only place a refusal can abstain or answer 0. So this is round 2's fault in miniature (a real signature losing its own marker read) rescued by the template reader, not the template reader merely speaking first; I could not read the refusal's own reason off the record because the fitter branch drops `own_signs_refused` from the detail (a gap in what is recorded, not checked further). It needs Sean-free confirmation only by a crop of 5/1/0 (`l2556pp/crops/bee_5_1_0.png` exists) and, if confirmed, Rule A's "not next to the clef" test looked at on that one sign; I changed nothing here (brief: no change to either rule).

**Tests.** The two lane files plus the key / header / ownership / keysig files (39 files, listed in the scratchpad `2556r4/files.txt`) plus `test_staged_check`, `test_staged_out_of_pipeline_producer`, `test_staged_wiring`, `test_staged_inventory`; one process, no `-n`.
- Flags unset (OFF): 870 passed, 0 failed (37 min on the loaded box).
- Both flags ON (`OMR_KEY_OWN_SIGNS=1 OMR_KEY_TEMPLATE_AT_CLEF=1`): 870 passed, 0 failed (36 min), so no test fails ON; the two round-3 failures (`test_none_of_the_eleven_derived_checks_is_broken`, `test_the_gap_list_is_still_consistent`) pass ON.

**The proof still owed (after the re-gather has finished; the manager releases it).** From a worktree on this branch (`OMR_SURYA_KEEP_ALIVE=0`, `OMRNED_PYTHON=/Users/seanjohnson/Desktop/ReEngrave/.venv-omrned/bin/python`, four root assets symlinked):
1. Gather + export Brahms pages 0,1 with both flags ON: `python3 -u /private/tmp/claude-501/s/939606582134/scratchpad/l2556pp/chain1_brahms.py <this worktree> <new scratch dir>` (it runs `lane_report.gather_one` with `OMR_KEY_OWN_SIGNS=1 OMR_KEY_TEMPLATE_AT_CLEF=1` on pages 0,1, then `lane_report arm --plate brahms --arm on --pages 1 --from gather`). Read noise: `grep -cE "worker silent for|surya failed|crop abandoned" <scratch>/on/brahms.on.gather.log` must be 0 (the last two runs had 3 each; a run with any is NOT A RESULT).
2. `python3 -m tools.omr.staged.bar_truth compare --plate brahms --page 1 /private/tmp/claude-501/s/939606582134/scratchpad/read3/on/brahms.on.musicxml <new>/on/brahms.on.musicxml` (OFF side: the saved clean-main file `scratchpad/read3/on/brahms.on.*`; add `--off-symbols`/`--on-symbols` the matching `.symbols.json`), right -> wrong 0.
3. `python3 -m tools.omr.staged.judged score-file --doc brahms <read3 on musicxml> <new on musicxml>` (OFF then ON), RIGHT -> WRONG 0.
4. Mahler page 8, both flags ON then unset, once main no longer crashes on it: `python3 -u -m tools.omr.staged <Mahler pdf> --pages 8 --dpi 600 --weights auto --route-weights --out <scratch>/mah_on.json`, then `python3 -m /private/tmp/claude-501/s/939606582134/scratchpad/l2556pp/keydiff.py <off.json> <on.json>` (script, run as `python3 keydiff.py`), reading value or outcome changes of 0 on right keys.

## Sean's check of the changed keys (2026-12-16, after the landing)
Shown the start of each of the 23 staves whose key value changed OFF -> ON in the chain-2 records (Litolff pp 2, 5:
4; Mozart p7: 1; Tchaikovsky pp 142-144: 18), print only: *"Those all correctly read no key signature"*. Wrong ->
right 23, right -> wrong 0, now by his word (`out/print/questions-1216/key_changed_answers.json`).
