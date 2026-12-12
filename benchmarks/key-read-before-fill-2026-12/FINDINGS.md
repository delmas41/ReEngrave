# ROADMAP 2.428: a printed key is read before it is filled (STAGED ADJUDICATE)

Branch `lane-2.428`, read on main a30bb2de6 (2.423 landed). Flag `OMR_KEY_READ_BEFORE_FILL`, default OFF. Written by the manager from the
lane's final report (the lane's hook refused this file; precedent 2.276, 2.421, 2.426). Probe scripts in this dir; header crops (nothing of
ours drawn) in `out/print/2428/` (L1-L3 Litolff, B1-B2 Brahms).

## Cause and process lesson
The key is printed plainly on every Litolff staff-line viewed (18 of 25) and on 9 Brahms headers. Two causes, one per plate:
- **Litolff: crushed flats counted, not placed.** The detector boxes the first and last flat and misses the middle one (or misses the
  last); the stroke reader (2.201) files crushed flats as naturals. `_marker_run` counts 1-2 slots or abstains on natural/mixed labels,
  and the key object under-counts the same staves.
- **Brahms: the meter digits are read as flats.** Since 2.378 stage 4e (key read before the time signature) the key object counts the
  meter digits as a 4th and 5th flat on p0 (6/8) and p1 (9/8), on every staff, so the system agrees with itself. The 2.256 raise lifts the
  right three flats to 4-5, the document check abstains, and INFER `fill_part_key` fills the key, blue.
- **Lesson:** 2.256, 2.299 and 2.302 each fixed one count and were vetoed downstream; none asked where each boxed sign stands in the
  order, which is how a musician reads a key (the last flat names the count). And a raise from one raster had no second witness, so when an
  upstream order change fed it the meter digits nothing downstream could tell.

## Size (replay on the whole saved records)
Litolff: 7 of 25 lines, 91 of 285 fill notes; no staff moves to a value other than the fill's. Brahms: 16 meter lines on p0/p1, about 165
of 238 notes.

## Build (OFF)
- (a) Signs read by place: the first boxed sign must stand at the first sign's step; a later one is the k-th where it stands k-1 slots to
  the right at the k-th step. Never past the system count, never lowers a count, never reads a staff with no box.
- (b) A raise must be confirmed: where a header-ink raise disagrees with the system or document checks, the boxed count is decided
  instead, only where a check that spoke agrees with it.
- Real-row controls include Sean's judged Litolff 6/1/11 ("F clef, 3 flats"): fails OFF, reads ON; a one-flat clarinet staff does not change.

## Page read (OFF vs ON, `--from adjudicate`, by glyph id)
- Litolff p2 p4: 42 notes blue -> plain (2/1/2, 2/1/9, 4/1/1, 4/1/10); nothing gained or lost, no pitch or value change; red bars 38 -> 38;
  not written 652 -> 652.
- Brahms p0 p1: 145 notes blue -> plain on 12 staves; nothing else; red bars 16 -> 16; not written 605 -> 605.
- Judged: right->wrong 0, unwritten->wrong 0 (236 / 249 tiles on these pages). No question for Sean arose.

## Found outside the fence
Brahms p11 sys0 is D major; the clarinet prints one flat (clarinet in A). The staff reads -1 correctly, but the part's B-flat
transposition makes `fill_part_key` write four sharps: 19 notes on 11/0/2 and 11/1/2 have wrong pitches (crop `out/print/2428/B2.png`).

## Not verified / not reached
Four pages only; no whole movement; no fast tier on the lane; sharp keys untested (no sharp-key page in the sample); (b) has no unit
control, only the page read; `docs/data-flow.md` not regenerated. Not reached: Litolff 8/1/3 (tenor, 32 notes, first sign 0.63 step off)
and lines whose third flat has no box -- next fix is the key object's count at GATHER, stopping it at the time signature (2.378 4e).

# ROADMAP 2.432: a staff that prints no new key keeps its own last printed key (STAGED INFER)

Branch `lane-2.432`, read on main 238dcd6ee (2.423 and 2.428 ON). Flag `OMR_FILL_KEEPS_OWN_KEY`, default OFF. Census scripts
`extract_2432.py` / `census_2432.py` (run from the repo root over the 20261210-night records); crops `out/print/2432/` (nothing drawn).

## Cause and process lesson
- **It is not a clarinet in A.** The p11 staves are labelled `Klar. (B)` on the page (the record reads `B` on 53 of 53 clarinet labels;
  `adjudicate_part_key` carries offset +2 on the part, agreeing labels only; no dossier is read on this path). Sean ruled this very
  place on 2026-12-02 (DECISIONS; page-facts "A staff that prints no new key keeps its own last printed key", *"make it a general
  rule"*; print research on `research-clarinet-key-1202`): the B-flat clarinet keeps its one flat through the D-major stretch and
  prints a bare flat again at the return.
- **Why the fill overwrote a key the staff read:** the staff reads -1; `_system_checked` abstains it (`disagrees_with_system`: the
  system's concert +2 moved by +2 is +4); `fill_part_key` speaks on every ABSTAINED key and its DOCUMENT tier (`expected_fifths`:
  concert stretch + the part's crook) assumes every part follows the concert change. +4 was written: F#, B natural on 19 notes.
  The crook was right; the tier was wrong for a part that printed no change.
- **Lesson:** the 12-02 ruling changed a page fact, but neither consumer of that fact (`expected_fifths`' document tier, read by the
  ADJUDICATE check and by INFER) was re-tested against it (CLAUDE §6: "when a ruling changes a page fact, every lane whose code reads
  that fact re-tests"). And a brief's mechanism ("clarinet in A") was taken from a crop without the staff's own label or a grep of
  DECISIONS for the place -- the label was in the record and the answer in DECISIONS.

## Size (the 20261210-night records, whole movements)
Fills whose value differs from the staff's own reading: Brahms 52, Litolff 23. Nearly all are misreads the fill rightly repairs
(Litolff crushed flats; Brahms p0/p1 meter digits, fixed by 2.428; brass/timpani -1 read from note accidentals). A staff that reads
the key it and its part printed before a change the document admitted, where the document tier would move it: **Brahms 11/0/2 and
11/1/2 only** (Litolff has no key change). Parts whose held crook differs from the printed label: **0** on both plates (Brahms Klar.
B / Litolff Clarinetti in B = +2; horns, trumpets, timpani carry no offset, `NO_SIGNATURE_CONVENTION`).

## Build (OFF) -- `inferences._own_key_kept`, called in `part_key_census`
DOCUMENT tier only, on a stretch after an admitted change, where the staff's own abstained reading differs from the fill and equals
BOTH the stretch before's concert key moved by its read crook AND its own part's written key on that stretch (other systems'
headers; at least one decided witness before the change): the rule writes the staff's own reading, `key_kept_own_printed`,
GUESSED. Never on the part tier (the brass -1 misreads would be kept), never where the reading differs from what it printed before.
Controls (`test_fill_keeps_own_key_2_432.py`, REAL rows of the night record): 11/0/2 and 11/1/2 are +4 OFF (fails) and -1 ON;
must not change: 3/1/2 and 16/1/2 Klar. misread -2 (filled -1 both arms), 11/0/1 Oboe misread +1 (filled +2 both arms).

## Page read (OFF vs ON, `--from adjudicate`, Brahms p10 p11 p12 + context p0; `out/lane-report/2432/summary.txt`)
- Pitches ~19, all on 11/0/2 and 11/1/2 (part P3): F#->F, C#->C, D#->D, G#->G, B->B-flat. Print (crops `p11_klar_bar23_head.png`,
  `p11_klar_bar32.png`): one flat after the clef, `Klar. (B)`; the printed A-flats stand over plain F5; the B4 under a printed D-flat
  is B-flat. All 19 ON pitches agree with the print.
- Blue -18 +1: the export marks blue a note whose pitch the inferred key alters; under -1 only the B-flat is altered. Keys -2,
  clefs -2, meters -2: the clarinet part's attribute blocks at p11 (to +4) and p12 (back to -1) are gone; its key stays -1.
- Nothing gained or lost; red bars 26 -> 26; not written 1333 -> 1333. Judged (220 tiles): right->wrong 0, unwritten->wrong 0
  (no judged mark on these staves). No question for Sean arose (his 12-02 ruling and the print settle it).

## Not verified / next
Three Brahms pages only (no other page fires on either record); no fast tier; `docs/data-flow.md` not regenerated. The kept key is
still blue (INFER): writing it plain needs ADJUDICATE's `header._system_checked` / `_part_checked` to let a staff keep its own last
printed key at a change -- shared header code outside this lane's fence, not touched. The same tier still writes a misread staff's
key as the concert change moved by its crook where the part printed no change; no such staff exists on either record.
