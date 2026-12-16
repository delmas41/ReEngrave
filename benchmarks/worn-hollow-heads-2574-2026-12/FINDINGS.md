# 2.574 -- a worn hollow head read loosely: the pixel study (STAGED GATHER). STOPPED AT THE STUDY: the rule separates heads, not marks

Filed by the manager from the lane's report (Opus, 2026-12-16). `origin/lane-2.574` 1dc7059f9. Nothing wired, no gather.
Scripts and logs in this directory on the lane branch; the prototype reader `reader_proto.py` (flag
`OMR_WORN_HOLLOW_HEADS`, OFF, not wired); print sheet `out/print/2574-worn-hollow/` on the lane branch.

## Cause and process lesson
On Litolff (16 px a space) a half note's inside is no hole but a thin white SLIT leaning up to the right, usually leaking
to the paper at one end; every existing hollow reader (2.438, 2.444, 2.573) asks for an ENCLOSED white and refuses it.
The slit tells hollow from black heads; it does not tell a hollow head from the other leaning whites at a stem
(slur/line wedges, accidentals' insides, clef bowls, letters, a beam's white).
LESSON: a head rule measured only at the judged heads' own places looks clean (black heads trip it 3 in about 1,000);
the page-wide silence test with every box held is the measure that decides, and it failed (26 non-notes : 3 lost heads).

## Population (his bar truth, Litolff pp 2-3, Brahms p1; 2.571 pop.json from the 2.563 ledger; `pop2574.py`)
Read rows placed by two witnesses (ledger ink box inside the written box); 224 of 1,922 rows dropped as outside their
own bar (the ledger's column put a tied or held half note in the bar after it: Litolff bar 51 onset 0 is bar 50's
half-note chord). Hollow with a stem: Litolff 132 read + 15 lost, Brahms 6 + 1. Black: Litolff 507 + 17, Brahms 480 + 24.

## The measures (at each judged head's own place; staff spaces)
Slit white in a head window (1.3 x 1.0 sp), ink within 0.6 sp on all four sides:
- Litolff hollow: 10% 0.08, median 0.20, max 0.43 | black: 90% 0.04, max 0.12
- Brahms hollow: 0.05-0.36 (n 7) | black: 90% 0.02, max 0.10
- at 0.10: Litolff hollow 126/147, black 2/524; Brahms hollow 3/7, black 1/504. Without the four-sides test black
  reaches 0.30 (the wedge between a black head and a staff line).
Ink fill of the head window: hollow 0.49-0.91, black 0.47-1.00: separates nothing.
Gap head ink to stem, middle rows: 0.00 for every judged head with a stem found by ink (hollow and black). "A hair
clear of the stem" is NOT seen at row level on these pages (manager: the 2026-12-16 page-fact reading that a worn head
may stand clear of its stem is OURS and is not supported by this measure; left labelled, not built on).
Head on its stem: hollow at 0.03-3.5 sp from the near end, stem runs on 1.61+ sp past it (black 1.53+).

## Rule (prototype; never as tried)
A thin slit leaning up-right, ink within 0.6 sp on all four sides, >= 0.12 sp^2 in a head window, beside a stem
(0.2-1.45 sp), within 3.6 sp of its head end with the stem running on >= 1.5 sp. NEVER: held by a head box; inside
another mark's confident box or a page claim; a head on the wrong side of its stem unless a second's partner is there;
(variant) a second upright >= 2.4 sp across the slit = an accidental.

## Knock-out (every other head box held)
| | read hollow found | lost hollow found | black heads tripped |
|---|---|---|---|
| Litolff, no uprights | 105/132 (83 on his step) | 11/15 | 2 |
| Litolff, uprights | 88/132 | 7/15 | 2 |
| Brahms | 3/6 | 1/1 | 1 |
Found lost: Violin I 27 F4, Flutes 44 C6/Eb6, Oboes 48 F5, Bassoons 48 D3, Horns 48 D5, Viola 48 D3, Clarinets 55 Ab4,
Horns 50 D5, Bassoons 67 G3, Bassoons 82 Ab3, Brahms Horn 8 C3. Missed: Bassoons 24 F2 and Oboes 49 G5 (claimed),
Clarinets 53 F5 (not beside the stem), Viola 49 F3 (held). Step: the written boxes judged right are off a step on
31/132 by the same measure, so step accuracy is unsettled.

## Silence (every head box held): FAILS
No uprights: 26 non-notes (Litolff 18, Brahms 8) : 3 lost heads added (Horns 50 D5 twice, Clarinets 55 Ab4, Bassoons
82 Ab3). Uprights: 14 non-notes : 2. Non-notes: slur/staff-line wedges, naturals, sharps, flats, a C clef, "cresc."
letters, a beam's white, part-slits beside boxed heads. Inside a flag box: 0. Tremolo slashes: not measured.
Other publishers (uprights variant, no truth): Mozart p18 2, p20 5; Tchaikovsky p141 12, p143 34 (a flood).

## Not run
Gather wiring, controls in tools/omr/tests, the two page gathers, bar_truth compare, judged score-file, staged.check
(tools/ unchanged).

## Not this lane
Flutes 44 (ledger ladder counts only detector ledger boxes); Bassoons 48, Oboes 49, Viola 49, Horns 48 (boxed, dropped
later).

## Micro test 2 (2026-12-16 night): the slit AND the detector's own sub-cut head candidate (`origin/lane-2.574` 5288e84bf)
Production detector run at a 0.05 floor on every bar picture cut as the pipeline cuts them (Litolff p2 352 cells, p3
320, Brahms p1 202; read only). A slit is kept only inside a notehead-class box at or above the floor that no record
head box holds. (The read-head knock-out is generous here: the knocked-out head's own production box counts.)
| variant | read hollow (Lit /132, Bra /6) | lost (Lit /15, Bra /1) | black tripped | silence: non-notes : lost heads added |
|---|---|---|---|---|
| no uprights, 0.05 | 104, 3 | 11, 1 | 3 | 4 : 3 |
| uprights, 0.05 | 87, 3 | 7, 1 | 3 | 2 : 2 |
| no uprights, 0.10 | 100, 3 | 10, 1 | 3 | 2 : 2 |
| uprights, 0.10 | 84, 3 | 6, 1 | 3 | 0 : 1 |
(The slit alone: 26 : 3 and 14 : 2.) Non-notes left at 0.05 with no uprights rule: a slur/staff-line wedge beside a
stem (Litolff p2), a slit inside the Horns bar 48 chord 0.9 sp from the lost D5 (wrong place), an alto C clef's bowl
no claim covers (Litolff p3), an accidental's white beside a black head (Brahms p1). The owner's two heads: Horns 50
D5 survives only at 0.05; Bassoons 82 Ab3 only without the uprights rule; both together only in the 4 : 3 variant.
Other publishers (kept at 0.05 / 0.10): Mozart p18 0 / 0, p20 0 / 0; Tchaikovsky p141 1 / 0, p143 9 / 5 (not looked at).
READING (manager): two witnesses cut the flood about sixfold but no combination both reads the two heads the owner
looked at and stays silent; every cut-off rests on 1-4 heads. And the reach is small: the reader adds 3 heads on his
three pages, because most lost hollow heads already have a box and are lost later. NOT BUILT. Whether to retrain the
detector on worn half notes instead is put to Sean.
