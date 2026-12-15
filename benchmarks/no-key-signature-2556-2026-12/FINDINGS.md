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
