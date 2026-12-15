# 2.524 -- the ink nobody reads (census, no build; lane-2.524, Opus)

**The read used.** I scored 2.522's fresh read of Sean's three pages (scratchpad `fresh/`, made on c60680049). I did not run a new gather: `git diff c60680049 origin/main -- tools/` is EMPTY, because the 2.519+2.520 "Land both" commit changed only ROADMAP and docs, so this is the tree origin/main has today. `bar_truth score` gives the same table as 2.522: Litolff p2+p3 187 first losses (105 hidden), Brahms p1 157 (55 hidden), 344 in all. Each first loss is counted once; items that hang on another error are left out.

## Cause, and the process lesson
**Most of what is lost on Sean's pages was read and then dropped later. Very little of it is ink that no reader picked up.**
- Of the 344 first losses, only **28 (8%) are ink that no reader touched**: no detector box at any score, no page-wide claim. 11 of those 28 are hidden.
- **25 more (7%) were seen but held under a cut.**
- **56 are a wrong reader's work**: a note, mark or dynamic written where Sean has none.
- **235 (68%) were claimed by the right reader and then misread or lost at a later stage.** These include notes a step off, carried accidentals, arcs, ties, spelled dynamics, and hairpins refused at ADJUDICATE.

The week's examples (the `p` and the flag in 2.520, 2.513's twelve unboxed hairpins, the chord's second head in 2.490) were real, but they are not the typical case.
- **Hairpins:** after 2.483 the CV hairpin reader boxes all but 4 of Brahms p1's 21 unwritten hairpins.
- **The crop:** none of the 53 never-read or under-a-cut items lies outside its own staff's cell crop. `measure_extractor._build_measure_cell` pads 4 staff spaces above and below the staff, growing to 6 where there is room, so the crops overlap the neighbouring staff. "Above the crop" in 2.520 was about a local window, not the cell.

The never-read ink that does matter has one real cause upstream: **half rests and eighth rests that touch or sit on a staff line** (10 items). The ink-rules rows already say why: "whole-rest blocks are cut to a strip by the eraser" and "eighth rests lose ink to the eraser (Brahms 714 -> 252 boxes)". The unboxed-rest reader reads the ERASED raster, so it never proposed these rests at all.

**Process lesson:** a fault traced to its end looks like "ink nobody read" because the trace stops at the first missing box. A census by place shows the boxes are usually there. Size the claim before naming the stage.

## 1. The truth-side table (first losses; L = Litolff p2+p3, B = Brahms p1; each cell is hidden/marked)
Category definitions:
- **(i) no reader:** no box of any kind at any score, no claim, unclaimed ink at the place.
- **(ii) seen under a cut:** a box or candidate of the right kind was refused.
- **(iii) wrong reader:** a mark written where none is printed, or the ink held by another kind's claim.
- **(iv) right reader, lost later.**

| kind | (i) L ; B | (ii) L ; B | (iii) L ; B | (iv) L ; B | total |
|---|---|---|---|---|---|
| head | 0/3 ; 0/1 | 3/4 ; 0/0 | 0/0 ; 0/1 | 25/32 ; 0/18 | 87 |
| slur | 0/0 ; 0/0 | 1/0 ; 0/0 | 1/0 ; 5/0 | 8/6 ; 6/10 | 37 |
| rest | 3/5 ; 0/2 | 0/1 ; 0/0 | 0/0 ; 0/0 | 1/2 ; 0/21 | 35 |
| dynamic letter | 1/1 ; 0/0 | 0/0 ; 0/0 | 1/2 ; 5/4 | 11/1 ; 3/2 | 31 |
| tie | 0/0 ; 0/0 | 0/0 ; 0/0 | 0/0 ; 0/0 | 9/5 ; 7/5 | 26 |
| extra note / rest (written, none printed) | - | - | 2/7 ; 0/15 | - | 24 |
| word | 0/0 ; 2/0 | 3/0 ; 1/0 | 0/0 ; 1/2 | 5/2 ; 6/2 | 24 |
| hairpin | 1/0 ; 3/1 | 0/0 ; 0/0 | 0/0 ; 0/0 | 0/0 ; 10/7 | 22 |
| accidental | 0/0 ; 0/0 | 1/0 ; 0/0 | 0/0 ; 0/0 | 10/7 ; 1/2 | 21 |
| articulation (staccato, fermata) | 0/0 ; 0/0 | 0/0 ; 0/0 | 8/0 ; 0/0 | 5/0 ; 0/0 | 13 |
| tremolo slash | 0/0 ; 0/0 | 5/0 ; 0/0 | 0/0 ; 0/0 | 1/1 ; 1/0 | 8 |
| grace head | 0/0 ; 0/0 | 0/0 ; 0/6 | 0/0 ; 0/0 | 0/0 ; 0/0 | 6 |
| other (trill line, rehearsal A, tenor clef) | 0/1 ; 1/1 | 0/0 ; 0/0 | 0/0 ; 2/0 | 0/0 ; 0/0 | 5 |
| flag / beam (value) | 0/1 ; 0/1 | 0/0 ; 0/0 | 0/0 ; 0/0 | 0/0 ; 0/1 | 3 |
| dot | 0/0 ; 0/0 | 0/0 ; 0/0 | 0/0 ; 0/0 | 0/1 ; 1/0 | 2 |
| **ALL** | **5/11 ; 6/6 = 28** | **13/5 ; 1/6 = 25** | **12/9 ; 13/22 = 56** | **75/57 ; 35/68 = 235** | 344 |

How the table was made:
- Each item is placed on the page from its cell box, its onset (between the written notes' glyph boxes on either side) and, for notes, its pitch through the staff's clef. The script then searches that region for every reader's output: detector boxes at any score with their verdicts, page claims, the hairpin, word and arc readers, cell stems and beams, and the unboxed-rest shapes.
- I looked at the print for every (i) and (ii) item, all 22 hairpins and all 31 dynamics. My look changed these automated calls:
  - 6 Brahms rests and 3 heads had a box of the right kind beside them: moved to (iv).
  - 4 Litolff high heads in Flutes/Oboes 18 have stacked boxes and their place is not settled: counted as (iv).
  - 2 Violin 16 hairpins were read: moved to (iv).
  - 2 items the unboxed-rest reader filed as `shape_cannot_tell` moved from (i) to (ii).
- The slurs, ties and accidentals in (iv) were NOT checked one by one. "An arc decided in the window" is a loose match, so (iv) slurs and ties may hide some (iii).

What the (i) items are (sheet 01; the key is in `01_key.txt`):
- **Rests, 10:** a half rest on the middle line with no box (Trumpets 46, Clarinets 68, 70), eighth rests merged with lines or beams (Flutes, Oboes 18; Oboes 22; Bassoons 37; Cello & Bass 18; Brahms Clarinet 9, Horn 8).
- **Hairpins, 5:** Brahms Flute 8, Viola 8, Violin 8 (bar 8's crowded staves, as 2.513 found), Flute 19 (crosses a barline); Litolff Horns 62 (a short `>` after `sf`).
- **Heads, 4:** Litolff Oboes 18 F5, Oboes 22 Ab5, Violin II 35 F4; Brahms Flute 9 B5.
- **Dynamic letters, 2:** a `p` printed inside the staff, Oboes 32 and Clarinets 32.
- **Words, 2:** Brahms Viola 15 `arco`, and Oboe 15's ending numeral `1.`.
- **Flag, 2:** Oboes 21, Brahms Viola 11.
- **Other, 3:** Brahms Cello 8 trill line, rehearsal `A` box, Litolff Cello & Bass 82 tenor clef.

What the (ii) items are:
- **Heads, 7:** refused as `stem_end_ink_disagrees` 2, `stem_end_ink_only`, `wide_box_unread`, `stacked_head_duplicate`, `belongs_to_a_nearer_staff` (1 each); plus 1 marked `shape_cannot_tell` by the unboxed-rest reader.
- **Grace heads, 6:** Brahms Violin and Cello 8; there is no grace reader (2.156 parked).
- **Tremolo slashes, 5:** the stem-slash finder saw the strokes under its cut (2.501's ground).
- **Words, 4:** `cresc.` 3 and `arco` 1, all OCR `no_reading`.
- **Others, 3:** 1 accidental (`claimed_by:page_claim`), 1 slur (page arc untraced), 1 rest (`shape_cannot_tell`).

## 2. Outside the crop
**0 of the 53 (i)+(ii) items** lie outside every cell crop of their own staff.
- The function that sets the crop is `tools/omr/measure_extractor.py::_build_measure_cell`: `PAD_ABOVE/BELOW_STAFF_LINES = 4` spaces, grown to `PAD_MAX_STAFF_LINES = 6` when there is room past `CELL_NEIGHBOUR_CLEARANCE_SPACES = 0.5`.
- Because the crops overlap the neighbouring staff, the page-wide pass and the cell both see this ink. Neither reads it.

## 3. The ink side
Method:
- Binarise at 600 dpi and remove the staff lines locally (rows within 0.3 space of each line, only where the vertical run is short).
- Take away every claimed box: decided or kept detector boxes (not `staff` or `brace`), every claim's area and page strokes, the hairpin and word readers, and the cell stems, beam strokes and page beam ink. The ink left over is grouped into connected pieces.
- **Floor: 0.12 square staff spaces** (about 30 px on Litolff). An augmentation or staccato dot is about 0.15, so the floor keeps dots and drops specks.

Unclaimed ink at or above the floor:

| page | pieces (mark-sized + thin line remnants) | mark-sized pieces at the place of a lost item | unclaimed area (sp²) of all ink with lines removed |
|---|---|---|---|
| Litolff p2 | 494 + 77 | 159 | 676 of 4,541 (15%) |
| Litolff p3 | 220 + 167 | 62 | 542 of 3,238 (17%) |
| Brahms p1 | 241 + 162 | 57 | 346 of 3,569 (10%) |

Of the 677 mark-sized pieces with no truth item there:
- the cell or page stroke map holds 408, but no reader made them a mark;
- a refused candidate overlaps 134;
- nothing at all covers 135.

**Seeded 24 of those 677, my look at the print (sheet 02; the piece is at the centre of each tile):**
- 14 are pieces of barlines or stems BETWEEN staves. The barline claim covers only the staff's own height, and Litolff's barlines are thicker than my thin-line filter allowed.
- 5 are letters of a word that was already read (`cresc.`, `arco`) where the word's box stops short of the letters.
- 2 are slivers of a claimed beam or head.
- 1 is a piece of a slur.
- **2 look like eighth rests merged into a beam start, unread** (tiles 18 and 19).
- So about 2 to 3 real unread marks in 24, roughly 1 in 10.

## 4. Size on the whole movements (12-13 night records; a pattern count over each file, candidates not truth)
| shape | Litolff mvt 1 | Brahms mvt 1 |
|---|---|---|
| head boxes refused `stem_end_ink_only` | 287 | 50 |
| head boxes refused `stacked_head_duplicate` | 170 | 32 |
| head boxes refused `stem_end_ink_disagrees` / `wide_box_unread` | 21 / 16 | 3 / 4 |
| word candidates refused `no_reading` | 308 | 860 |
| wedges seen and refused below threshold | 14 | 24 |
| unboxed-rest shapes filed | 1,665 | 7,170 |
| stem-slash strokes refused `one_sided` / `not_at_an_angle` (every stem) | 6,055 | 9,990 |

Rests with NO shape filed (the (i) kind) cannot be counted from the record, because the reader never files them. Counting them needs the ink pass run over each movement's rasters, which I did not run.

## The next page-wide reader to build, ranked
1. **Rests on the erased raster: a half rest on the middle line, an eighth rest merged with a line or beam.**
   - Reaches 10 (i) + 1 (ii) of Sean's items: 3 hidden, 8 marked. A further 2 of the 24 seeded unclaimed pieces are the same shape.
   - The ink is there, unclaimed.
   - Nearest reader: `adjudicate_unboxed_ink_is_a_rest` and the empty-bar whole-rest search. ink-rules rows 50/74/78 say the eraser cuts these rests: tried and dropped as a shape test on the erased raster.
   - Fix at the source: read the shape on the UNERASED raster, where the half-rest block keeps its line.
   - Cost of a wrong claim: high. A false rest pushes the notes after it off their beat (2.499: 4 false rests cost about 7 notes). It must stay narrow: a block hanging from or sitting on ONE line, at a beat with no note.
2. **Heads seen but refused, and unboxed heads.**
   - Reaches 4 (i) + 7 (ii): 3 hidden.
   - The ink is there; the boxes exist for 7.
   - Ground of 2.490 and 2.523 (chord members): their measured 1 real head in 5 claims is the cost.
   - 287 + 50 `stem_end_ink_only` refusals per movement means any loosening touches hundreds of heads.
3. **Words the OCR cannot read (`cresc.`, `arco`).**
   - Reaches 2 (i) + 4 (ii): all 6 hidden.
   - The candidate box exists; it is a read failure, not a missing claim.
   - 308 / 860 `no_reading` per movement.
   - Cheap and low cost: a word written in blue, or an "unread text" red mark, harms no note.
4. **Hairpins never boxed.**
   - Reaches 5 (i): 4 hidden.
   - The CV hairpin reader (2.483) is nearest. Its open cases: barline crossings, bar 8's crowding, a short `>` beside `sf` (below its 3-space accent floor).
   - 14 / 24 refused wedges per movement.
   - Cost of a false hairpin: low; the cost is a hidden omission.
5. **Grace notes.**
   - Reaches 6 (ii), all marked.
   - There is no grace reader (2.156 parked). The heads are boxed or page-claimed.
6. **Tremolo slashes.**
   - Reaches 5 (ii), all hidden.
   - Already traced by 2.501 (a reach cut 0.03 space short, and fused ink). Lowering the cut claims a black head.

Dynamic letters (2: a `p` inside the staff), flags (2) and the trill line, rehearsal box and mid-line clef (1 each) are each too small to open a lane alone.

Biggest lever overall: the 235 (iv) items are not unread ink. Of them, 36 are heads placed a step off and 17 are accidentals by carry or owner (2.494 / 2.495 ground), and 62 are arcs decided and lost at kind, end or binding (2.512's ground; checked only loosely, see section 1). These are where the hidden errors are.

## Would a red "ink here nobody read" mark be honest?
**Not as the raw census stands: it would be a false-alarm machine.**
- 1,361 unclaimed pieces sit at or above the floor on three pages. In my seeded 24 of the mark-sized ones away from any lost item, about 1 in 10 is a real unread mark. That is worse than 2.490's 1 head in 5.
- Nearly all of the false alarms are our own bookkeeping, not plate wear:
  - barline pieces between staves (the barline claim stops at the staff);
  - word letters outside the word box;
  - slivers beside boxes.
- If the barline claim spanned the system and a word claim took all its letters, about 5 of the 24 would remain, 2 to 3 of them real: roughly 1 in 2.
- So the mark becomes honest only after those two bookkeeping gaps are closed, and then only for mark-sized pieces inside a staff's own band. Even then it would catch the rests and heads above, not the 235 lost-later items, which hold most of the hidden errors.

## Sheets (print only, numbered large) in `~/Desktop/ReEngrave-manager-briefs/2026-12-14/2524-sheets/`
- `01_sean_items_no_reader_or_under_a_cut.png`: the 53 (i)+(ii) items, with the key in `01_key.txt` (plate, bar, item).
- `02_unclaimed_ink_seeded24_centre_of_each_tile.png`: the seeded 24 unclaimed pieces.

Labelled working sheets (our boxes drawn) are in the scratchpad at `/private/tmp/claude-501/s/939606582134/scratchpad/2524/sh/`. Every look in this report is mine, not Sean's.

## Not run
- No new gather (the tree is the same as 2.522's read).
- The ink pass on the whole movements, so (i)-kind rests are not sized per movement.
- No one-by-one check of the (iv) slurs, ties and accidentals.
- The thin-line filter was not tuned to Litolff's barline width.
- No tiles to Sean, no build, no landing.

Scripts: `benchmarks/ink-nobody-reads-2026-12/scripts/` on `origin/lane-2.524`.
