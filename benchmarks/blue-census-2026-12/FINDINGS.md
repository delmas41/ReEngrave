# ROADMAP 2.426 -- why notes are written blue or not written: a census by the deciding rule

Read-only. STAGED records of the 20261210-night overnight, both plates; read on main a70db3fa4. Lane `lane-2.426` ed8ca9edd.
The lane's hook refused this file. The manager wrote it from the lane's report (precedent 2.276, 2.421).
Scripts and data are in this directory. Crops are in `out/print/2426-census/{litolff,brahms}/`; the blue box is ours and
only marks where to look.

## Cause and lesson
A few causes colour many notes:
- **(a) Unread key headers.** About 25 unread key headers per plate colour about 300 notes. Litolff `fill_part_key` gives 308 notes on 25 staff-lines; Brahms gives 238 on 24.
  - The key is plainly printed on 8 of 8 of the biggest on Litolff and 6 of 8 on Brahms.
  - On Litolff, 63 of 363 staff keys abstain in `adjudicate_key_signature`: no_evidence 22, disagrees with doc/system/part 25, slot table 6, mixed 6, naturals 4. INFER `fill_part_key` then writes the right key, blue.
- **(b) One dropped note blues its bar.** A NARROWED duration is not written and counts as a gap. `_mark_kept_onsets` (Sean 10-14, "write kept notes blue") then blues every kept note in that bar.
  - 156 of 240 Litolff and 248 of 353 Brahms partial-bar blue notes sit in a bar with a refused head box. `duration_narrowed` is the reason for 107 and 186 of them.
  - The largest dropped bucket is duration `beams_ambiguous`: 102 Litolff and 106 Brahms boxes. All 8 viewed are real heads with the beam plainly printed.
  - The cause is upstream: `adjudicate_duration` / `one_beam_count`, fed by `page_beams` / `beam_ink`. The stem causes there are page_beam:open, band_joins_one_stem and no_vertical_touches_the_head.
- **(c) Flats and sharps are blue by policy.** `accidental_family.READ_MARGIN` is None ("until Sean sets a bar"), so every family-read flat or sharp note is blue.

**Lesson:** count by the place of the cause (staff-line, bar) as well as by note. The blue "onset" notes and the unwritten notes are one problem seen from two sides.

## Size
- **The 11-03 claim no longer holds.** It said 74% of Litolff blue notes were unread headers. Headers (fill_part_key + carry_clef) are now 318 of 1435, 22% (30% in the sample, 220 of 733). They fell by two thirds, yet total blue notes rose from 1265 to 1435.

**Blue notes, Litolff:** 1435 notes, plus 153 rests and 35 words/dynamics.

| Reason | Notes | Share | Stage |
|---|--:|--:|---|
| accidental_family | 311 | 22% | ADJ |
| fill_part_key | 308 | 21% | INFER |
| onset_from_partial_bar (prefix + suffix) | 189 | 13% | EXPORT |
| far_head_ledger_unread | 158 | 11% | ADJ |
| stem_end_ink_only | 150 | 10% | |
| bar_sum_wrong_after_claimed_gap | 51 | | |
| voice_guessed | 46 | | |
| length_of_black_head_no_stem | 31 | | |
| head_ink_hollow | 28 | | |

Every other reason is under 3%. Rests: quarter_rest_boxed_as_other 48, whole_rest_hangs 26, whole_rest_from_ink 22.

**Blue notes, Brahms:** 1349 notes, plus 369 rests and 74 words/dynamics.

| Reason | Notes | Share |
|---|--:|--:|
| accidental_family | 465 | 34% |
| onset_partial | 251 | 19% |
| fill_part_key | 238 | 18% |
| bar_sum_wrong | 102 | 8% |
| carry_clef_past_unread_mark (3 staff-lines) | 42 | |
| stem_end_ink_only | 42 | |
| length_black_head_no_stem | 41 | |
| bar_disagrees | 37 | |
| far_head | 27 | |

Rests: onset_partial 116, empty_bar_whole_rest_found 58, one_ink_merged 56, rest_value_from_ink_height 55, bar_sum 51.

**Not written (boxes), Litolff:** 319 boxes, 277 clusters, of 8686 printed.

| Reason | Boxes | On the print |
|---|--:|---|
| beams_ambiguous | 102 | |
| too_narrow | 61 | 0 of 8 real (stems, clef and accidental slivers) |
| owned_by_another_staff | ~39 | |
| other | 49 | stem_end_ink_disagrees 14, wide_box_unread 8, relocation 20 |
| clipped | 27 | |
| chord_value_undecided | 23 | 8 of 8 real |
| head_fill_from_ink | 22 | |

**Not written (boxes), Brahms:** 493 boxes, 442 clusters, of 16469 printed.

| Reason | Boxes | On the print |
|---|--:|---|
| too_narrow | 131 | 0 of 8 real |
| beams_ambiguous | 106 | |
| other | 89 | |
| chord / dot / flags | ~63 | |
| owned_by_another_staff | ~61 | |
| clipped | 36 | |

**Red bars:**

| | Litolff | Brahms |
|---|--:|--:|
| Red bars | 219 | 305 |
| "does not add up" | 237 | 305 |
| Unread bars | 102 | 64 |
| Red bars holding a refused head | 38 | 55 |

About 82% of red bars are NOT explained by a dropped head; they need their own census.

**Landings since the record:**
- 2.407 r6 (tremolo slash) touches only beams_ambiguous: Brahms +33 dotted quarters, Litolff none.
- 2.422 (arcs) touches no note bucket.

## Judged
- The scorer on both night records gives right->wrong 0 and unwritten->wrong 0.
- Sean's answers per bucket (DECISIONS):
  - Accidentals (11-26): Brahms 22 of 24 right (sharps 13 of 13, flats 6 of 6); Litolff 21 of 24 (the 3 wrong are a natural read as a flat).
  - fill_part_key: 11-26, the key is right where it can be checked (the misses are a tenor clef); 11-03, 11 of 11.
  - Far head: 12-03, "Stay blue".
  - stem_end: 12-10, 12 of 12 real.
  - Beams: 11-26, 39 of 48 notes, and his value is always one of our two. On 10-16 he said "the reader must need to be adjusted".
  - quarter_rest_boxed_as_other: 11-23, "both on".

## Proposed lanes (none dispatched)

**A. A stem joins the beam it touches by ink, before "beam count unknown".**
- Rule: a beam touching a stem's tip belongs to that stem; count its bars from the ink.
- Never: over blank paper, on a staff line, a tremolo slash or a tie. Never a value chosen by the bar sum (2.154 stands).
- Size: Litolff 102 + 107 blue neighbours; Brahms 106 + 186.
- Where: `adjudicate_duration` / `one_beam_count`, fed by `page_beams` / `beam_ink`.
- Fenced behind 2.423 and a regather after 2.407 r6.

**B. A printed key is read before it is filled.**
- Rule: the flats or sharps right after the clef are the key, in their fixed order. Fill from other systems only where no key is printed.
- Never: ink that does not stand after a clef. Never differ from the document unmarked.
- Size: Litolff 308 (21%), Brahms 238 (18%), plus carry_clef 10 and 42. Many Litolff lines are in alto or tenor clef.
- Where: `adjudicators/header.py` `adjudicate_key_signature`, `key_header_ink`, `key_kind_slots`.

**C. A sharp or flat read the same by its strokes and by the detector is READ, at a bar Sean sets.**
- Never: a natural read as a flat (3 of 24 on Litolff); a "2" or a dot read as a sign (2 of 24 on Brahms).
- Size: Litolff 311 (sharps 122, flats 46); Brahms 465 (sharps 216, flats 165). Sharps are the clean case; flats are unsafe on Litolff.
- Where: `accidental_family.reads` / `READ_MARGIN`, and the export accidental guess.
- Needs Sean's READ bar for sharps and flats (CLAUDE s4: a cut-off is a measurement); that lane cuts its own tiles.

## Not verified
- The print looks are the lane's eye on 8 random crops per bucket (seed 2426), not Sean's. 18 of about 26 montages were viewed.
- The exported file has 67 more Litolff blue notes than the symbols file (1435 vs 1368). The glyph join is by (part, bar, order), with 0 pitch or value mismatches.
- Why 119 Litolff and 84 Brahms naturals are blue with `OMR_NATURAL_READ` ON is untraced.
