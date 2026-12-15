# 2.539 -- an alto clef decided as a bass clef (STAGED GATHER, `clef_pagewide`; lane-2.539)

## Cause and process lesson
CAUSE (STAGED GATHER): `gather._gather_clef_header_by_ink` -> `clef_pagewide.read_header_ink`. Where the box path read no clef, the header is read from its own ink: C by `c_bars`, then G, then F by `read_mid_f`. On these scans `c_bars` refuses the alto clef's thick bar (`bar_too_thin`: Mozart bar 0.32 space with a 0.092 thin twin under the 0.10 floor; Jurgenson bars broken by pinholes, no unbroken 3-space run in any column although the columns are 90-100% ink). `read_mid_f`'s never "no F clef on a C clef's bars" only counts bars refused for OTHER reasons (it lets `bar_too_thin` pass, since a barline is "too thin"), so the same blind spot serves both tests, and the C clef's bowl cusps pass as the F clef's two dots (`f_dot_places`). ONE witness, `clef_column + f_dot_places`, wrote every one of the wrong clefs: 14 direct READ claims (margin 3.5-4.5) and 3 INFER copies (`fill_clef_gap`). The detector said `clefCAlto`/`clefCTenor` (NARROWED) on 9 of the 14 and lost to the page-wide read; the key reader decided the right count under the wrong clef and nothing noticed.
LESSON: two tests that share a threshold share a blind spot; the second witness of a shape must not be measured by the same unbroken-run cut as the first. And a decided wrong clef is not repaired by removing it: the layers below (INFER's copy from "other systems", the part join) then answer, with their own faults (below).

## Step 0 (four saved records, STAGED, main 66f6e24 / 517962e; part = instrument label, else the slot's lineup name)
| score | viola staves | decided alto | decided bass | other decided | abstained |
|---|---|---|---|---|---|
| Litolff Beethoven 5 (night 12-13) | 31 | 31 | 0 | 0 | 0 |
| Brahms 1 Breitkopf (night 12-13) | 53 | 52 | 0 | 1 treble (printed treble: right) | 0 |
| Mozart 40 Baerenreiter | 44 | 40 | 4 | 0 | 0 |
| Tchaikovsky 4 Jurgenson (10 pp) | 15 by slot | 0 | 13 | 2 treble (p141: printed treble, the staff is not a viola: part-join fault, 2.537) | 0 |
Tchaik 13 bass = 10 direct reads + 3 INFER copies; plus a 14th direct misread (140/2/4, labelled "Viole.") whose part the join did not name. Total viola decided bass: 17 (>= 8, no stop); 18 wrong-bass staves counting 140/2/4. By the print (my look, sheets) all 18 are alto clefs.
Reverse (cello / bass / bassoon / contrabass decided alto): 0 on all four. Tenor passages (not errors): Litolff Bassoon 7 + Cello 5; Brahms Bassoon 12 + Cello 5. Other odd rows: Brahms Cello 22/1/9 is a printed BASS clef decided TREBLE (`clef_column+g_curl`; sheet 4 tile 2; one staff, not counted elsewhere, not this lane); Brahms Horn bass and Cello treble others print right.
Who said bass: 17 of 17 = `clef_pagewide` header-by-ink, witnesses `clef_column`+`f_dot_places` (14 reads; 3 INFER copies). Detector class on the staff: clefCAlto (Mozart 4, Tchaik 136), clefCTenor (Tchaik 137-140), none on 5. Key: decided -1/-2 (the right count) on all; `keysig_clef_fit` fits 1-2 flats to every clef, so it cannot tell and nothing noticed.
Sheets (print only, numbered): `~/Desktop/ReEngrave-manager-briefs/2026-12-14/2539-sheets/` -- sheet1 (17 viola decided bass), sheet2 (other non-expected clefs), sheet3 (19 real F clefs read from ink: control), sheet4 (140/2/4; Brahms 22/1/9), `2539_key.txt`.

## Built (flag OMR_F_CLEF_NEVER_ON_C_UPRIGHTS, default OFF when built, ON at landing; `clef_pagewide.c_uprights`, `read_header_ink`; one gather detail line)
Where the header ink has a C clef's uprights (columns filling 85% of the staff's height, not running on past the staff: a pinholed thick bar still counts) 0.30 space wide or more, it is NEVER an F clef whatever the dots say: the staff abstains with both candidates (C, F); no clef is supplied from the part. NEVER: a bass clef over a C clef's bars; never over a barline (a column that runs on past the staff is not an upright). The 0.30 cut sits in a gap measured on four plates: real header-by-ink F clefs 0.00-0.06 (Litolff 8, Brahms 7, Tchaik 5), the 15 wrong ones 0.47-1.10. A cut from four plates, CONVENTION ASSUMED (the brief's) and not confirmed by Sean. Not built: "the part contradicts a reading" (would let a prior override a reading).

## Controls (real pixels, able to fail)
Reader ON vs OFF on every header-by-ink read (page binaries, sibling places from the record): Litolff 10 reads, Brahms 10: 0 changed (right->wrong 0); Mozart 4/4 changed; Tchaik 11 of 17 changed (all 11 the viola alto clefs; the 6 others stay). 19 real F clefs unchanged, shown on sheet 3 (all printed bass). OFF reproduced the record's own claim on 38 of 41 reads (3 sibling-place differences, listed in the scratch run). Unit tests: `tools/omr/tests/test_f_never_on_c_uprights_2539.py` (4 pass).

## Measure (re-adjudicate + infer + re-export, OFF vs ON; a READER-LEVEL INJECTION into the saved gather rows, NOT a re-gather: the changed claims were set to kind None / NARROWED; Litolff and Brahms have no changed claim so no row differs)
Mozart: clef 4 changed, all now alto (2 by ADJUDICATE, 2 INFER `fill_clef_gap` alto); pitch verdicts changed 203 (staff 0/1/7: 102, 16/1/7: 23, 20/0/7: 23, 4/1/7: 28, plus neighbours 0/1/6 15, 0/1/8 8, 20/0/6 3, 4/1/6 1 -- a pitch next to a changed clef moved); key 2 turn from decided -2 to a guess -2 (`needs_clef` then `fill_part_key`), same value; notes written 9672 -> 9672.
Tchaik: clef 14 changed; NONE bass now. Results: 136/0/14 alto (ADJUDICATE); 139/0/2 narrowed (abstain); 139/1/2 TENOR (the detector's clefCTenor box); 140/2/4 treble (`no_clef_mark_read`); 8 staves INFER `fill_clef_gap` decided TREBLE "from other systems" (137/0,1,2; 138/0,2 (were copies); 139/2; 140/0,1; 145/0/14). Pitch verdicts changed 501 (about 20-50 per staff); keys 10 changed to `needs_clef` then guessed -1 (one gained decided 3); notes 3849 -> 3794.

## Landing test, line by line
- every viola staff on the sheet that the print shows in alto is decided alto or abstained, none decided bass: NONE DECIDED BASS (17 of 17 gone) -- but NOT MET as worded: Mozart 4/4 alto, Tchaik only 1 of 14 alto, 1 abstained, and 12 are decided treble/tenor (8 are INFER guesses copied from the p141 staves the part join mislabelled viola: 2.537; 1 from a clefCTenor detector box; 1 `no_clef_mark_read`). The fault under the fault is the part join and the copy rule, not the clef reader.
- no clef on Litolff or Brahms changes right -> wrong: 0 (reader level, 20 reads, none changed).
- two tuned plates' bar truth and judged answers unchanged: NOT RUN as measurements; no clef row on either plate changes, so the files are identical by construction (flag default OFF anyway).
- fast tier green: NOT RUN (another lane's pytest was running; the brief forbids running beside one). `check` = 251 (not above main).

## Not run
Fast tier; bar_truth compare; judged score-file; a real gather ON on any page (the Measure is an injection; a GATHER change needs the re-gather the brief forbade); Litolff/Brahms re-export; the part-contradiction rule; the p141 part join; the Brahms 22/1/9 treble-for-bass clef. Next: 2.537 (slot/part join) and a look at `fill_clef_gap` copying a clef across a part named by `family_block`.
Branch lane-2.539 (sha in the final message).
