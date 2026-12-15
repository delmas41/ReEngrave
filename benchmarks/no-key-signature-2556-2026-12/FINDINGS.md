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
