# 2.378 step 0: one map, one order, one bench -- who reads what, who claims what, in what order (STAGED, read-only)

Read from `origin/main` 31a06e1e4 (2026-12-01). No pipeline run, no gather, no fast tier. Tools run: `wiring --check`, `flow_map --gaps`, `adjudicators/ink_consult` (its own static check), grep/git, and one script that printed every flag's default with a clean environment. Every file:line below is on main unless a branch is named. (Filed by the manager: the hook refused the audit agent's write.)

## For Sean (plain words)

**What we have.** About thirty different readers look at a page: one for barlines, one for clefs, one for slurs, one for noteheads, and so on. About fifteen of them take ink ("this is mine"). The rest only measure. There is already one shared list of who owns each piece of ink on a page (the page ledger, from November). But the readers mostly do not *look at* that list while they read. The list is settled after all the reading is done. So a reader that runs early sees the raw page, including ink that a barline or a slur will later take.

**Why the order keeps surprising us.** The order in which marks take ink is not written in one place. It is spread over four places that do not agree:
- the order the readers happen to run in;
- a ranking used when ownership is settled;
- a ranking used by our checking tool;
- the order of the later decisions.

The order among the "easy" page-wide marks (barline, clef, key, time signature, words, slurs, hairpins, tremolo slashes) is not decided by any rule. Whichever one was *written down first* wins. A time-signature box drawn by the detector wins over all of them, because its label sorts earlier in the alphabet. That is how the barline-before-clef, hairpin-before-slur and slash-before-note problems got in. Each was found from a wrong note, not by a check.

**How far we are from the target.** About 3 readers already work the way you described: take the page, skip what is claimed, claim only their own ink. About 6 more only need to be handed the list of what is claimed. About 10 take ink by a rectangle ("everything in this box") instead of by the ink itself. About 8 read the raw page and need real rework. And the per-bar readers (stems, beams, dots, flags, rest and notehead measurements) cannot join a page-wide order without being rewritten, so they should stay as one block at the end for now.

**What already exists.** The three open lanes have built useful pieces:
- a "whose ink is this box standing on?" question asked by ink (2.373);
- a clef reader that reads the page *after* the barline has taken its ink (2.376);
- a one-page replay with scoring against your answers (2.369).

A one-page replay of the *ownership* order already takes minutes. A replay of the *reading* order does not yet, because every reading pass re-runs the text reader and re-reads the page.

**The plan, first step.** Write the order down once, as a list, and add a check that turns red when the code does not follow the list. Nothing you see changes. Then move to the list one piece at a time, each one proven on your answered marks.

**Two questions for you** are at the end (section E).

---

## A. THE READER TABLE

Lane 2.373 (`origin/lane-2.373`, `benchmarks/claim-audit-2373/readers.csv`, 29 rows) already made an order-by-call-site table. This table is per MARK KIND instead. Where they overlap, it was re-verified on main and agrees, except where noted.

Column keys:
- **Reads**: `page` = raw page raster (`pws.page.binary` / `_raw_page_ink`); `cell` = cell raster with staff lines erased (`cell.image_no_staff`, which also has the traced arcs erased after `gather.py:18097`); `pmap` = page stroke map; `smap` = cell stroke map; `box` = detector boxes only; `hdr` = per-staff header crop; `rows` = record rows only.
- **Asks**: does it consult claims filed before it, before deciding?
- **Claims**: what it files as `Q.CLAIMED_AREA`, and in what unit. `rect` = a rectangle (`unit: area`), where the settle takes a stroke whose centre is in it, or for a page-wide claim a stroke wholly inside it. `ink` = named strokes.
- **G#** = position in the GATHER order (B.1).
- **True deps**: what it cannot work without. Anything else about its position is movable.

### A.1 GATHER (and pre-GATHER) readers

| mark | reader (file:line) | scope | reads | asks? | claims | G# | true deps |
|---|---|---|---|---|---|---|---|
| staff lines | `staff_detector.detect_staves` via `pipeline.prepare_pages` pipeline.py:55 | page, pre-GATHER | page | -- | none (erased from cells; "see-through" plan §3) | 0 | none |
| barlines (columns) | `measure_extractor.detect_barlines` (shared w/ LEGACY) + `barline_columns.gather_barline_columns` gather.py:17991 | page | page | no | none (`BARLINE_COLUMN_FIT` read by no stage) | 0, 2 | staff lines |
| barlines (claim) | `gather_barline_claim` gather.py:368, call 17989 | per cell | page (`barline_x_on_staff`) | partly: steps aside for a bracket mark (`_left_edge_marks`), not via a claim row | rect ±0.45 sp × staff height | 1 | staff lines, barline x |
| brackets / braces | `page_wide.system_rules` via `_left_edge_marks`; claimed in `gather_page_claims` :16284, call 18299 | system | page rule scan + detector box | partly (held mask; spares note boxes) | rect, `scope: system` | 53 | staff lines |
| repeat dots | `gather_repeat_dots` :14879, call 18002 | per barline | page (gray) | no | none | 6 | barline x |
| volta / bar numbers | `gather_volta_brackets` :14710, `gather_volta_numerals` :14764, `gather_printed_bar_numbers` :14561 (OCR) | system/page | page, OCR | no | none here; bar numbers become `word` rects at G53 | 3-5 | geometry |
| all detector boxes | `gather_detections` :503 (18004); rescues :811/:1069, views, stem-end heads, dyad rescue, `gather_letter_look` :12537, `arc_strip` (18019-18085) | per cell | cell | no (IoU vs boxes) | none (boxes become settle claimants at ADJ) | 7-14 | geometry |
| page stroke map | `page_strokes.gather_page_strokes` :374 (18096) | page | page + staff bands | carves barline columns first (pixels) | none | 15 | staff lines, columns |
| arcs (trace + erase) | `arcs_system.gather_system_arcs` :770 (18097) | per staff across system | cell + pmap, seeded by detector arc boxes | no (head BOXES protected) | none, but ERASES its stroke from `cell.image_no_staff` | 16 | arc boxes |
| cell stroke map + link | `gather_stroke_map` :8225 (18100) + `page_ledger.link_cell_strokes` | per cell | cell (after erase) | no | none | 17 | arc erase, pmap |
| box -> strokes | `gather_glyph_strokes` :8410 (18105) | per cell | smap + boxes | no | none (box share >= 0.5) | 18 | smap |
| noteheads (page read) | `page_heads.gather_one_heads` :861 (18110) | page | pmap + head boxes | no | none (claim at G58) | 19 | pmap |
| arcs (claim) | `gather_arc_claim` :15249 (18126) | per system arc | trace + smap | no (skips mark BOXES) | INK `[[cell, ord]]` + page strokes; home staff only | 21 | trace |
| accidentals | boxes; `gather_accidental_family` :8480 (18129); `gather_accidental_positions` :2330 (18156) | per cell | smap / cell | no | none (ADJ tier 2) | 22, 26 | boxes |
| head measurements | recentre / line cut / positions :1744 / notehead ink :10826 / stacked fit / head oval :8910 / head ink :8862 / far-head ledgers :2081 / head stem reach / letter ink (18142-18259) | per cell / box | cell, page | no | none | 23-39 | boxes; position <- line cut; far-head <- position + stem cross ink |
| ledger lines | ownership evidence :2782 (18157), `gather_ledger_ink` :9485 (18201), far-head ledgers (18240) | per cell | cell | no | none (detector `ledger` box = ADJ tier 1) | 27, 33, 38 | head position |
| dots | boxes; `gather_dot_positions` :4142 (18159); `DOT_STROKE_INK` in cv_lines | per cell | box / cell | no | none | 29, 35 | head boxes |
| flags / tuplets / aug dots | `gather_rhythm_marks` :4016 (18158) | per cell | box rows | no | none | 28 | boxes |
| articulations / ornaments / fermatas / arpeggio | `gather_glyph_families` :4315 (18162); `gather_mark_shapes` :7213 (18161) | per cell | box / page | no | none (ADJ tier 4 "mark") | 30-31 | boxes |
| dynamics | `gather_dynamic_letters` :4540 (18167) + letter look | per cell | page minus boxes | no | none here; spelled runs become `word` rects at G53 | 32 | boxes |
| hairpins (read) | `gather_wedge_boxes` :4967 (18168) | per staff | page minus point boxes + wedge boxes | no | none | 33 | boxes |
| hairpins (claim) | `gather_hairpin_claim` :15398 (18171) | per hairpin | smap along arms | no (arms minus mark BOXES) | INK `[[cell, ord]]`, no page strokes | 34 | wedge read |
| stems / beams (cell) | `gather_cv_lines` :5354 (18176); detector beams, beam ink, beam levels (18260-18265) | per cell | cell (after erase) + smap | no | none (ADJ consumers) | 35, 40-42 | head boxes |
| unclaimed ink / rests | `gather_ink` :7974 (18183), ink pieces, narrow box, `gather_unboxed_rest_ink` :8988, `gather_rest_ink_contact` :8802, `gather_empty_bar_rest_search` :9229 (18019) | per cell | cell | no ("explained" = detector BOX coverage) | none | 8, 36-39 | boxes |
| tremolo (cell) | `gather_notehead_stem_cross_ink` :12048 (18227) | per cell | cell | no | none | 37 | `Q.STEM` |
| clef | `gather_clef_seed` (18268); `gather_clef_pagewide` :15895 (18283) | page | **raw page** (:15918) | **partly, wrong list**: asks key / meter / column / bracket rects (:15925-15958); only meter is filed yet (column 18285, key 18287-89, bracket 18299 later); never asks barline (17989) | rect | 46 | staff lines |
| clef slot | `gather_clef_slot_claim` :15802 (18291) | per staff | page + smap | yes (clef / key rects) | rect | 50 | key claim |
| key signature | `gather_key_signature` :13548 (hdr); `_claim` :15558 (18287); `_object` :15660 (18289) | staff / system | hdr, boxes | claim + object: yes | rect | 44, 48, 49 | clef area |
| meter | `gather_meter` :13863 (hdr), at bars, OCR at bars (off), `gather_meter_object` :15076 (18280) | staff / system | hdr, cell, page | no | rect (object) | 45 | meter rows |
| header column | `gather_claimed_register` :15484 (18285) | per staff | page + smap | yes (clef rects) | rect | 47 | clef claim |
| margin labels | `gather_margin_labels` :16854 (18292), OCR | system | page, OCR | NOT VERIFIED | none here; become `word` rects | 51 | geometry |
| words | `gather_direction_words` :17223 (18295), "hard edge: last" | system | page minus EVERY box + OCR | no | none here | 52 | all boxes |
| words / dynamics / brackets (claim) | `gather_page_claims` :16284 (18299) | system | rows | partly | rect, page-wide | 53 | word / dynamic / label / number rows |
| claim names | `page_claim_names.gather_page_claim_names` (18303) | page | pmap | yes, first wins by `LAYERS` | page strokes. **OFF** | 54 | earlier claims |
| page rests | `page_claim_names.gather_page_claim_boxes` :628 (18306), `OMR_PAGE_CLAIM_RESTS` ON | page | pmap, box ink share | yes | INK | 55 | rest boxes |
| tremolo slashes | `page_tremolo.gather_page_tremolo` :284 (18310) | page | pmap | **boxes only** (`held_boxes`), no claim rows | INK filed (owned by box share, per 2.373) | 56 | stems, head boxes |
| accidentals (no box) | `page_accidental_ink` :904 (18314) | page | pmap | yes | INK + rect | 57 | rest claims |
| noteheads (claim) | `page_heads.file_one_claims` :821 (18317) | page | rows | `page_ink` claims only | INK, head tier | 58 | one-heads |
| stems (page) | `page_stems.gather_page_stems` :892 (18322) | page | pmap | yes | INK. **OFF** | 59 | head claims |
| beams (page) | `page_beams.gather_page_beams` :284 (18327) | page | pmap | yes | none. **OFF** | 60 | stems |
| arcs (page) | `page_arcs.gather_page_arcs` :1336 (18332) | page | pmap | rects + box centres, not `page_ink` | none (`Q.PAGE_ARC`) | 61 | earlier claims |

### A.2 ADJUDICATE

| what | function | where in `adjudicate.ORDER` (:903) | asks? | claims |
|---|---|---|---|---|
| ownership settle | `adjudicate_stroke_owner` adjudicators/stroke_owner.py:727 + `_page_ledger` :671 -> `page_ledger.pool` :140 | after clef / key, before every precision rule | IS the ledger | one owner per stroke by `stroke_owner.TIERS` (:65), then key string inside a tier (B.1). Rects select by centre / wholly-inside, so BOX. Arc / hairpin / page head claim named strokes, so INK. Tremolo / accidental_ink are filed as ink but read back as rects (`_rects` :178), so BOX unless `OMR_PAGE_CLAIM_TAKES_ITS_STROKES` (OFF). Detector boxes cover >= 0.5 + shape test: box-selected, ink-owned |
| head | notehead_precision.py:3820 | after settle | yes `ink_consult.consult` :3990 | refusal |
| ledger, accidental, rest, arpeggio, arc, dynamic, articulation, flag, tuplet | family_precision.py:1746/1970/2064/2297/2428/2469/2695/2830/2897 | after settle | yes (ink_consult static check: 0 unconsulted) | refusal |
| dot | rhythm.py:1882 | DOT_ROLE | yes :2219 | role |
| stems, beams | rhythm.py:3215 / :3113 | DURATION | yes, per-stroke mask (INK) | none |
| key marker | family_precision.py:2865 | before settle | exempt (it is the claimant) | -- |
| **never ask** | unboxed_rest.py:383, head_rest_shape.py:227, rest_search.py:57, unread_mark.py:346 (box coverage), text.py:553 dynamic, text.py:1515 direction, repeats.py:62 | various | **no** | -- |
| arc binding | ownership.py:6703 (`_unread_head_ink`) | PAGE_ARC_BINDING | partly (page strokes, rects, box centres; hairpin invisible) | -- |

The answer reaches a decider only through the cell piece's link to its page stroke: a 0.8 share and a whole view (`LINK_SHARE_MIN`, `is_view`). A fused piece (slash plus stem) links to nothing, and its claim is lost. 2.373's `box_page_ink` asks by page stroke instead; it is OFF on its branch.

### A.3 Docs and code disagree (the code wins)

1. The `gather_clef_pagewide` docstring (:15900) says it runs "AFTER the register, the key claims and the clef slot". The call at 18283 runs before them (18285-91). Its `held` list can only hold meter.
2. The gather.py:18169 comment says `OMR_HAIRPIN_REACH` is default OFF. The code returns ON.
3. The gather.py:18246 comment says `OMR_PAGE_OWNER` is default OFF. The code returns ON.
4. The gather.py:18328 comment says `OMR_PAGE_ARCS` is OFF and "nothing reads the rows". The code returns ON, the binder write is ON, and export consumes `page_arc_binding` (flow_map).
5. The `stroke_owner` module doc says tier 0 is "the register's AREA claims" and that the order "never picks a winner". In the code, tier 0 also holds barline, word, bracket, arc trace, hairpin trace and every layer claim, and the first candidate decides outright (`_settle` :361).
6. `claim_order.LAYERS` and `stroke_owner.TIERS` disagree (B.2).
7. `docs/gather-sequence-2026-10-06.md` and the plan 10-28 §10 tables predate the page-wide claims. They were not checked line by line.

## B. THE ORDER

### B.1 Today (gather.py:17974-18341, then ADJUDICATE)

GATHER, in call order (G#):
- G0: staff lines + barlines (pre-GATHER).
- G1: **barline rect** (17989).
- G2-6: barline columns; bar numbers (OCR); voltas; repeat dots.
- G7-14: detector, then rest search, rescues, views, stem-end heads, dyad heads, letter look, arc strip. All of these mutate `detections`.
- G15: page stroke map.
- G16: **arc trace + erase**.
- G17-18: cell stroke map + link; box -> strokes.
- G19: page head read.
- G20: page marks.
- G21: **arc ink claim**.
- G22-31: accidental family, head measurements, positions, ownership evidence, rhythm marks, dots, glyph families.
- G32-33: dynamic letters, hairpin read.
- G34: **hairpin ink claim**.
- G35-43: cv_lines, ink / rest / ledger / arc / head ink readers, far-head ledgers, page owners, beams.
- G44: clef seed, key / meter headers.
- G45: **meter rect**.
- G46: **clef rect (raw page)**.
- G47: **column rect**.
- G48-49: **key rects**.
- G50: **clef slot rect**.
- G51-52: margin labels, direction words (OCR).
- G53: **word / dynamic / bracket rects**.
- G54: claim names (OFF).
- G55: **page rests (ink)**.
- G56: **tremolo (ink)**.
- G57: **accidental ink**.
- G58: **page heads (ink, head tier)**.
- G59-61: page stems (OFF), page beams (OFF), page arcs.
- G62: family positions; then the deferred far-head ledgers and page owners.

ADJUDICATE:
1. structure, identity, clef, key.
2. **STROKE_OWNER settle**.
3. the precision rules.
4. owners / positions / arcs / dots / ... / DURATION (stems and beams read unowned strokes).
5. meter, voices, unread mark, rests, dynamics, directions, repeats.

Effective claim order in the settle (`live` sorted by (tier, key), stroke_owner.py:713; page_ledger.py:191):
- **Tier 0, by key string.** First a detector `timesig*` box, because `glyph/...` sorts before `obs:...` (clef boxes are dropped at adjudicators/stroke_owner.py:79). Then every rect / ink / layer claim in **GATHER filing order** (row ids `obs:%06d`, record.py:3852): barline G1, arc G21, hairpin G34, meter G45, clef G46, column G47, key G48-49, clef slot G50, word / bracket G53, page rests G55 (NOT VERIFIED which tier: owner `rest` is not in `_OWN_PATH_OWNERS`), tremolo G56, accidental_ink G57.
- Tier 1 whole rest; tier 2 head + ledger (page heads here); tier 3 accidental; tier 4 arc / hairpin box; tier 5 dynamic / mark / dot / text; tier 6 rest box.
- Then the consumers: stem, beam, flag.

### B.2 Four order lists, none derived from another

| list | where | decides | disagrees on |
|---|---|---|---|
| GATHER call order | gather.py:17974-18341 | what a reader can see; the tier-0 winner | clef before key / column / bracket while asking for them; hairpin read after the arc trace; words after arcs |
| `stroke_owner.TIERS` | stroke_owner.py:65 | the real owner | accidental before dynamic / dot; dot before rest; dynamic box after heads; all page-wide marks tied |
| `claim_order.LAYERS` | claim_order.py:89 | readout + `page_claim_names` (OFF) | stems / beams / flags before accidental; rest before dot; dynamics and arcs before heads; barline < clef < words < arcs |
| `adjudicate.ORDER` | adjudicate.py:903 | verdict dependencies | -- |

### B.3 The fixed partial order (true dependencies only)

- staff lines -> everything.
- barline x -> barline claim, repeat dots, page map carving, cells.
- detector + rescues -> every `detections` walker (in-place appends).
- page map -> arc trace, page head read, every page-stroke claim.
- arc trace -> arc claim. The arc erase -> cell stroke map and every cell CV reader. The erase is a MUTATION.
- cell stroke map -> box->strokes -> settle.
- hairpin read -> hairpin claim. Dynamic letters + words + margin labels + bar numbers -> word claim.
- meter readers -> meter object. Clef claim -> column -> key claim -> key object -> clef slot.
- one-heads -> head claim -> page stems -> page beams.
- head positions -> far-head ledgers -> page owners.
- GATHER -> settle -> precision rules -> consumers -> durations.

**Movable**, which is where every accident has been:
- the order among the page-wide claimants (barline, bracket, clef, key, meter, column, word / dynamic, arc, hairpin, tremolo, accidental ink, page rests);
- which page-wide reader reads before or after another's claim;
- each box family's tier.

### B.4 Two readers on one ink, no rule

1. **Any two tier-0 claims on one stroke**: first filed wins. An arc trace (G21) takes ink from a clef / key / meter / word (G45-53). A barline beats a bracket where `_left_edge_marks` missed it.
2. **Detector meter box vs barline rect**: the box wins by alphabet (2.371 r2, Brahms tile 17). Patched only under `barline_first` (OFF).
3. **Barline ink vs clef read** (2.376). Fixed OFF on `lane-2.376`.
4. **Hairpin line vs arc trace**: the trace (G16) runs before the hairpin is read (G33), and neither asks the other (2.377).
5. **An arc's own line vs an "unread note" at its tip**: the binder does not see the arc's ink as owned (2.369 r3). Fixed OFF on `lane-2.369-r4`.
6. **Slash / accidental ink vs head boxes**: filed as ink, settled as rects. A fused slash + stem piece links to nothing (2.371 part 3 / 2.373, OFF).
7. **Direction words vs everything boxed**: every box is blanked before the word reader looks (plan 10-28 §5.2, open).
8. **"Explained" ink**: `Q.INK` / unread mark / unboxed rest / head-ink rest count detector BOX coverage, not the ledger. A refused head box still explains its ink.
9. **Arc trace, owner or mark?** `ink_owner.TRACE_OWNERS` says traces mark and never own. The settle makes them tier-0 owners (`MARK_ONLY` is empty under the ledger). Two readers of one ledger give opposite answers.

## C. THE GAP TO THE TARGET

| bucket | readers | what is missing |
|---|---|---|
| already fit (3) | page head claim; page stems (OFF); page beams (OFF) | order still at call sites; heads ask `page_ink` claims only |
| ask the ledger only (6) | arc trace + claim; hairpin claim (also needs page strokes); tremolo (asks boxes); page arcs; page rests; accidental ink | a GATHER-time "claimed so far, by page stroke" view. The two existing shapes: 2.376 `barline_ink.ink_mask`, 2.373 `box_page_ink` |
| claim ink not box (9 + 2) | barline, bracket, clef, clef slot, key claim, key object, meter, column, words; tremolo / accidental_ink read as rects | name their page strokes: `page_claim_names` (2.269, OFF) already translates every rect; 2.373 r2 asks rects by stroke extent; 2.371 part 3 (OFF) for tremolo / accidental_ink |
| raw page, rework (8) | clef; barline columns / claim; meter object; dynamics + letter look; hairpin read; words + margin labels; repeat dots | a "page minus claimed ink" input. Words also need the reverse of blanking boxes (plan 10-28 milestone 6) |
| per-cell, rewrite to join (~10 groups) | detector + rescues; cv_lines; `Q.INK` + rest ink; head measurements; ledger ink; accidental / dot positions; rhythm marks; glyph families; key / meter header readers; meter at bars | keep as ONE block after the page-wide pass. They claim only through boxes at the settle; stems and beams are already ink consumers |
| ADJ never ask (7) | unboxed rest, head-ink rest, empty-bar whole rest, unread mark, dynamic, direction, repeats | ask 2.373's one gate |

**A bench can reuse:**
- `own_strokes(..., tiers=)` and `page_ledger.pool(..., tiers, barline_first)`: the settle order is already a parameter.
- `lane-2.369-r4`'s `r3_slices.py`, `r3_page_run.py` (one page, ADJUDICATE..EXPORT, notes stamped with glyph keys), `r3_arm.sh` and `score_judged_arcs.py` (by place).
- `judged score` (judged.py:1005), the `judged_claims` replay (2.295), and `lane_report --from adjudicate` (about 16 min for both plates).
- Detector cache and master cell map.
- The `claim_order` readout and controls; `ink_consult`'s static check; 2.373's `wiring --check` CLAIM question.

**What blocks a minutes-per-try bench of the reading order:**
1. The reading order is hard-coded in `gather.gather()`, and `lane_report --from adjudicate` refuses GATHER flags.
2. One page re-gather costs about 2 min (Litolff) to 6 min (Brahms) with the detector cache: 252 s and 697 s per 2 pages (plan 10-28 §10b). OCR (Surya) has no cache, so it re-runs every try.
3. GATHER readers MUTATE shared state (`detections` appends; the arc erase of `cell.image_no_staff`). A reorder is not pure.
4. The order lives in two stages: claims are filed in GATHER and settled in ADJUDICATE, and tier 0 follows filing order without anyone saying so.
5. Latent: `obs:%06d` stops sorting in filing order past 999,999 rows in one log (NOT VERIFIED whether any record crosses this on a shared stroke).

**Unlanded branches, what they already add (do not re-design):**
- **`origin/lane-2.373`** (16 files, +1006):
  - `claim-audit-2373/readers.csv`: the call-site order table.
  - `page_ledger.box_page_ink` / `stroke_extents` / `labels_of`: a box's ink by page stroke, the "ask by ink, not box" primitive.
  - The ONE gate `ink_owner.ask` (`OMR_INK_OWNER_ASKED`, OFF), asked by heads, rests, accidentals and dots.
  - Area claims asked by stroke extent.
  - Tremolo owns by ink (`OMR_SLASH_OWNS_ITS_INK`).
  - A derived `wiring --check` CLAIM line.
- **`origin/lane-2.376`** (11 files, +530):
  - `barline_ink.py`: rule, second rule of a double bar and repeat dots per staff, handed to the clef reader as a page mask (`OMR_BARLINE_INK_FIRST`, OFF). This is the first reader in the target shape: page minus an earlier mark's INK.
  - It files no claim row yet.
  - Controls from real Brahms slices.
- **`origin/lane-2.369-r4`** (34 files, +2113):
  - The one-page ADJUDICATE replay and the judged-arc scorer.
  - Binder fixes, all OFF: `OMR_ARC_OTHER_LINE_IS_NOT_A_NOTE`, `OMR_ARC_NO_NOTES_NO_OWNER`, `OMR_ARC_OWN_END_IS_NOT_A_NOTE`.
  - The harness is the bench's skeleton.

## D. STAGED PLAN

1. **The order as data, plus a check (no output change).**
   - *Changes:* one `CLAIM_ORDER` list in `claim_order.py`, one entry per claimant: owner, GATHER reader and call, claims it must read first, settle tier. Plus a derived check (a `wiring --check` question + a fast-tier test) that turns red on:
     - (a) a gather call order that differs from the list;
     - (b) TIERS or LAYERS disagreeing with the list (today's disagreements listed as accepted gaps, each fix removes one);
     - (c) a reader asking for a claim filed after it;
     - (d) a non-asking reader placed after a claim on its marks;
     - (e) two tier-0 claimants ordered only by key string.
   - *Untouched:* every reader and file; byte-identical.
   - *Control:* a planted swap turns (a) red. `gather_clef_pagewide`'s late `owned` list turns (c) red, with Sean's nine p10 bass-clef tiles as the named case. Brahms tile 17 turns (e) red.
   - *Sean sees:* the order on one page, in words.
2. **The settle reads its rank from the list.**
   - *Changes:* the default rank equals today's effective order, so the record stays byte-identical on re-adjudicated saved slices. An override file is for the bench only.
   - *Control:* ranking barline above the meter box flips Brahms tile 17 to `claimed_by:barline` (2.371 r2).
   - *Sean sees:* nothing.
3. **The bench (ADJUDICATE side, minutes).**
   - *Changes:* `claim_order bench PLATE PAGE --order A --order B` on 2.369-r4's `r3_page_run`. It reports file changes by place, judged right->wrong / wrong->right, and the readout classes.
   - *Control:* the same order gives zero changes; stage 2's swap reproduces tile 17.
   - *Sean sees:* "N of your answered marks changed".
4. **Page-wide readers ask the ledger at GATHER (one per lane, each OFF).**
   - *Changes:* a "claimed so far, by page stroke" view built from 2.373's labels + 2.269's claim names. In order:
     - land 2.376 (clef after barline ink);
     - 2.377 (hairpin before arc trace);
     - tremolo asks claims, not boxes;
     - page arcs and the arc claim see `page_ink`;
     - the hairpin claim names page strokes.
   - *Proof:* each lane against its own tiles (p10 clefs; p15 tie + hairpin; slash sheet incl. tile 4), re-gathering only the touched pages.
   - *Sean sees:* those wrong notes corrected.
5. **Claim ink, not box.**
   - *Changes:* rect claimants file their page strokes; the rect becomes "where it looked". Claim names ON for rect owners, then 2.371 part 3 after Sean's slash sheet.
   - *Control:* judged right->wrong 0; every `claimed_by:` Sean named keeps its claimant; no real hairpin is lost under a word rect (2.253).
   - *Sean sees:* fewer notes refused beside words, clefs and barlines.
6. **GATHER-side bench.**
   - *Changes:* an OCR result cache keyed like the detector cache, plus a "page-wide pass only" replay on one saved page (detector cache, cell map, per-cell rows from the slice), driven by `CLAIM_ORDER`.
   - *Control:* the default order reproduces the slice's claim rows exactly.

**Do NOT:**
- rewrite all readers at once;
- move per-cell readers into the page-wide pass;
- change a reader and its position in one lane;
- delete an old consult before ink parity on judged marks;
- treat `LAYERS` as the running order;
- pick an order from a whole-movement diff;
- order claims that do not exist yet (2.282).

**Three biggest risks.**
1. **The implicit tie-break.** Moving any page-wide call silently changes who owns ink, even with its flag OFF. Stage 1(e) and stage 2's byte-identity exist for this.
2. **An earlier claim inherits its box-size errors** (2.253). Do stage 5 for a claimant before moving it earlier.
3. **Two plates.** A winning order is a measurement, not a convention (CLAUDE §4). It narrows (blue) until a third publisher confirms it.

## E. Questions for Sean

1. Where a slur or tie crosses another printed mark (a stem, a barline, a letter of *dim.*), does the crossing ink belong to both marks, like a note sitting on a staff line, or only to the stem, barline or letter? (Today the slur takes it if it was read first.)
2. On 10-28 you said accidentals are read after the noteheads. Since then, accidentals the detector missed are read from their own ink *before* the notes (2.285). Should every accidental be read before the note beside it, or every one after?


## Stage 1 (2026-12-01): the order as data, and its check

Branch `lane-2.378-s1`. PATH: STAGED, test tooling and data only; no reader, call order, flag default or pipeline file changed.

**Built.**
- `claim_order.CLAIM_ORDER`: one `Claimant` per claimant (30 entries), in today's effective settle order. Each says its name in a musician's word, owner strings, filing reader (or `settle`), unit (box or ink), what it asks first, true needs, tier, key kind and ON/OFF with the predicate that decides it.
- `claim_order.check()` / `findings()`: derived from the AST of `gather.gather()`, `stroke_owner.TIERS` / `CONSUMERS`, `claim_order.LAYERS`, the owners `gather_clef_pagewide` collects into `owned`, whether a reader's source reads `Q.CLAIMED_AREA` rows, every flag predicate called under a clean `OMR_*` environment, and the real sort keys (`glyph/...` against `obs:...`). Questions (a) call order, (b) TIERS / CONSUMERS / LAYERS, (c) asks a claim filed after it runs, (d) a later reader does not ask the earlier claimant standing on its ink, (e) two tier-0 claimants of different key kinds with no order rule, plus `x:` checks of the data itself (asks, defaults, needs, calls). `ACCEPTED_GAPS` lists today's disagreements; a gap whose finding is gone is STALE and red.
- `wiring --check` question 4 (`wiring.claim_order`), three new positive controls. `claim_order.DERIVED_CHECK` is now True (wiring's DETAIL question is unchanged: 84 problems before and after).
- `python3 -m tools.omr.staged.claim_order list`.
- Import weight: numpy is already loaded by the `staged` package `__init__`, so only `claim_readout` was the extra cost; `np` and `CR` are now lazy proxies, and `import claim_order` no longer loads `claim_readout`. The 2.241 readout is untouched.

**The list as printed.**

```
 1. the time-signature box the detector drew -- claims by box; asks first: nothing; ON; tier 0
 2. barline -- claims by box; asks first: nothing; ON; tier 0
 3. slur or tie (the ink its curve runs along) -- claims by ink; asks first: nothing; ON; tier 0
 4. hairpin (the ink of its two arms) -- claims by ink; asks first: nothing; ON; tier 0
 5. time signature (read once per staff) -- claims by box; asks first: nothing; ON; tier 0
 6. clef (read from the page) -- claims by box; asks first: key_signature, meter, leading_column, bracket; ON; tier 0
 7. the header column (the left edge of the system) -- claims by box; asks first: clef; ON; tier 0
 8. key signature (per staff) -- claims by box; asks first: clef; ON; tier 0
 9. key signature (read once per system) -- claims by box; asks first: clef, meter; ON; tier 0
10. clef, where the page-wide read found none -- claims by box; asks first: clef, leading_column, key_signature; ON; tier 0
11. words, dynamic letters, bar numbers, instrument names -- claims by box; asks first: barline, meter, clef, leading_column, key_signature; ON; tier 0
12. brackets and braces -- claims by box; asks first: nothing; ON; tier 0
13. (off) every earlier rectangle turned into the strokes it holds -- claims by ink; asks first: barline, meter, clef, leading_column, key_signature, word, bracket, arc, hairpin; OFF; not settled
14. rests read on the page -- claims by ink; asks first: barline, meter, clef, leading_column, key_signature, word, bracket, arc; ON; not settled
15. tremolo slashes -- claims by box (filed as ink); asks first: nothing; ON; tier 0
16. accidentals the detector drew no box for -- claims by box (filed as ink); asks first: barline, meter, clef, leading_column, key_signature, word, bracket, arc, whole_rest, rest, tremolo; ON; tier 0
17. whole rest (the detector's box, or the empty-bar search's blob) -- claims by box; asks first: nothing; ON; tier 1
18. notehead and ledger line (the detector's box) -- claims by box; asks first: nothing; ON; tier 2
19. notehead (read once on the page) -- claims by ink; asks first: tremolo, accidental_ink, whole_rest, rest; ON; tier 2
20. (off) stems read on the page -- claims by ink; asks first: arc, tremolo, accidental_ink, whole_rest, rest, head; OFF; not settled
21. (off) beams read on the page -- claims by ink; asks first: arc, tremolo, accidental_ink, whole_rest, rest, head, stem; OFF; not settled
22. slurs and ties read again on the page (files no claim) -- files no claim; asks first: meter, clef, key_signature, leading_column, word, bracket, hairpin; ON; not settled
23. accidental (the detector's box) -- claims by box; asks first: nothing; ON; tier 3
24. slur, tie or hairpin (the detector's box) -- claims by box; asks first: nothing; ON; tier 4
25. dynamic letter or printed text (the detector's box) -- claims by box; asks first: nothing; ON; tier 5
26. articulation, ornament or dot (the detector's box) -- claims by box; asks first: nothing; ON; tier 5
27. rest (the detector's box) -- claims by box; asks first: nothing; ON; tier 6
28. stem (takes the ink nobody claimed) -- claims by ink; asks first: nothing; ON; consumer
29. beam (takes the ink nobody claimed) -- claims by ink; asks first: nothing; ON; consumer
30. flag (takes the ink nobody claimed) -- claims by ink; asks first: nothing; ON; consumer
```

**Accepted gaps** (ids, reasons in `ACCEPTED_GAPS`): clef_asks_what_is_not_filed_yet (2.376); clef_reads_barline_ink (2.376); slur_trace_before_header_marks_and_words (E1, stage 4); hairpin_read_after_slur_trace (2.377, SYSTEM trace only); meter_box_beats_barline_by_key_string (2.371 r2, Brahms tile 17); six `layers_*` gaps (LAYERS against the settle, stage 2).

**The two NOT VERIFIED items.**
1. Page rests land in NO tier. `gather_page_claim_boxes` files owner `whole_rest` / `rest` at unit `page_ink`; `_layer_claims` finds no rectangle in the row (its value is a list of stroke ordinals), so the settle never sees them; they are read by the heads' consult (`ink_owner`) and the page beams. Latent defect, not run: a page-rest claim of exactly FOUR strokes has its ordinals read as a rectangle by `_rects` (checked on a stub: `[3,4,5,6]` gives `(3,4,5,6)`).
2. Margin labels ask no claim row: `gather_margin_labels` has no `rows(Q.CLAIMED_AREA)` call (AST) and calls the PDF-text / OCR cascade. It is not a claimant; its labels become `word` rects at `gather_page_claims`. Direction words likewise ask no claim row.

**Correction from the manager (verified on main): there are TWO arc readers.** (1) The system trace `gather_system_arcs` (gather.py:18097) and `gather_arc_claim` (18126) run BEFORE the hairpin read `gather_wedge_boxes` (18168) and `gather_hairpin_claim` (18171). (2) The page arc reader `gather_page_arcs` (18332) runs AFTER them and files no claim (`Q.PAGE_ARC`). FINDINGS B.4 item 4 is right about the system trace only. The Brahms p15 case of lane 2.377 was the page arc reader, where the order was already right; the cause was a tie touching the hairpin's point (fused ink, hairpin refused, no row). So the accepted gap is worded for the system trace only and does not cite Brahms p15. CLAIM_ORDER keeps them as separate entries (`arc`, `page_arcs`). From the code: the page arc reader DOES ask the hairpin (`page_arcs.inputs_from_rows` takes the hairpin detector boxes and any hairpin claim row that carries `bbox_page_px`; whether the gathered hairpin claim row carries it was not run), and the rectangles of meter, clef, key, header column, word and bracket claims; it never asks the barline or the slur claim and no `page_ink` row. (A.1's line "asks rects + box centres, not page_ink" is right; the hairpin is an addition.)

**Found wrong or loose against the code.**
- A.1 lists the key claim and key object, tremolo and accidental ink as filed at G48-57; confirmed. A.1 "words ask: no": the heading branch of `gather_page_claims` asks every earlier area claim and the arc traces; in-staff words ask nothing.
- B.1 says tier 0 holds page rests (NOT VERIFIED): it does not (above).
- A.1 says `gather_meter_object` asks nothing: confirmed (no claim-row read).
- `claim_order` module header: `DERIVED_CHECK` was False.

**Follow-up (not done here): the wrong comments of A.3.** `gather_clef_pagewide` docstring (:15900), gather.py :18169, :18246, :18328 comments, and the `stroke_owner` module doc on tier 0.

**Not derived, listed by hand.** The musician's names, owner strings, the asks of every reader except the clef's (checked only as "reads claim rows or not"), true needs, and the contention pairs (B.4).


## Stage 2 (2026-12-01): the settle reads its rank from the list

Branch `lane-2.378-s2`. PATH: STAGED ADJUDICATE (the stroke owner's settle). No flag, no default flipped; the exported file is byte-identical on the pages run.

**The cause.** Who owns a piece of ink was decided by a ranking that lived inside the settle (`TIERS`, then the key string, which inside the first tier is GATHER filing order) and that nobody wrote as a rule. Stage 1 wrote the effective order down (`CLAIM_ORDER`); stage 2 makes the settle TAKE ITS RANK FROM THAT LIST, so the list is the one place the order lives and a bench can hand the settle another. **The process lesson:** an order that is only ever read off a sort key cannot be tested, only observed; once it is data, "reproduces today" becomes a byte comparison and "what if the barline came first" becomes a file.

**What changed (function names).**
- `claim_order.py`: `order_from_names`, `load_order_file`, `claimant_of`, `Ranking` (`of`, `of_candidate`), `ranking`, `legacy_sort_key`, `ENV_ORDER` (`OMR_CLAIM_ORDER_FILE`), `settle_reads_rank`, `SETTLE_RANK_WIRING`; `Claimant.row_reader`; `findings` gains the `s:` and `x:row_reader` questions.
- `stroke_owner.py`: `Claim.reader`; `own_strokes(..., rank=)`.
- `page_ledger.py`: `pool(..., rank=)`.
- `adjudicators/stroke_owner.py`: `_rank`, `_settle_view(..., order=)`, `_page_ledger(..., order=)` (its memo is keyed by page AND order); `_areas`, `_neighbour_staff_areas`, `_layer_claims` set `Claim.reader` from the row.
- `TIERS` stays a literal (`claim_final.static_wiring` reads its source text, on other trees too; tests patch it). It is still what says which families are area claims that decide first, and the check proves it equals the list's tiers (the stage 1 `b:tiers` questions, unchanged and green).

**How ties are broken (bit for bit).** Sort key = `(rank, key string)`; the page pool's `barline_first` rule stays as the one explicit exception in front of the rank.
- Each claimant has its own rank in the first tier, so the order between two first-tier claimants is the list's, not the filing order: they agree because stage 1's check (a) proves the call order equals the list order, and each reader files all its rows in one call.
- Claimants listed NEXT TO EACH OTHER that the settle never ordered against each other share a rank and keep the key string between them: the words and the brackets (`gather_page_claims` files both, interleaved), the detector boxes of one tier (a dot and a dynamic letter; a head box and a page head), and the consumers. A bench order that puts something between them separates them.
- Inside one claimant the key string stays (row ids `obs:%06d`, glyph keys, `page_head/`, `found_whole_rest/`): twin boxes, two barline rows, every row of one reader.
- A candidate is told to its claimant by `claimant_of(family, key, reader)`: `glyph/...` is the settle claimant of its family; `page_head/...` and `found_whole_rest/...` are theirs; a filed row is the claimant of its owner, and where two claimants file ONE owner (the clef: page-wide read / slot; the key: claim / object) by the `reader` string of its row (`Claimant.row_reader`, checked against `record.READERS`). On the two real pages that matters: 63 strokes have BOTH key claimants on them.
- A candidate of no claimant of the list: an area claim of an unknown family stands with the last first-tier claimant; anything else stands last (the old tier 99). Not met on any default path.
- `own_strokes(rank=None)` and `pool(rank=None)` keep the old `(tier, key)` sort for a caller that passes no rank (a control that breaks `tiers`, a fixture); the pipeline always passes the list's rank.

**The bench's override.** A function argument (`order` on `_settle_view`, `_page_ledger`; `claim_order.ranking(order)`; `rank` on `own_strokes` and `pool`) and one environment variable, `OMR_CLAIM_ORDER_FILE`: a JSON list of claimant names (or `{"order": [...]}`), every name once or it raises. Unset = the list as written. Registered in `docs/flags-2026-09.md` (path, not a switch).

**Where the real rows came from.** The saved GATHER rows of the 20261127-night record, one page each, `library/_shared-records/lane-2.369-r3-slices/{brahms/p8,litolff/p2}` (cut by lane 2.369 r3's `r3_slices.py`), rebuilt as `r3_page_run.py` does. Brahms p8 is the page of Sean's tile 17 (lane 2.371 r2, commit 4eb49b3ea: page stroke 4151, cell 8/1/7/9). `stage2_make_fixture.py inputs` cuts the INPUT of the settle (strokes, claims with their reader, vetoes, links, flags) for the 22 cells that link to stroke 4151 plus the 12 most contended other cells of Brahms p8, and the 12 most contended cells of Litolff p2: `tools/omr/tests/data/claim_order_settle_2378_inputs.json.gz` (1,736 strokes, 779 claims; 165 strokes have two first-tier claimants on them: bracket/column 100, key claim/key object 63, time-signature box/word 2). `stage2_make_fixture.py golden`, run on a `git archive` of origin/main (ce15631ae), is what THAT tree's own settle says of them: `..._golden.json.gz`.

**Controls (all in `tools/omr/tests/test_claim_order_settle_2_378.py`; each can fail).**
- Identity: the default order's settle on the real rows equals origin/main's golden, every cell stroke and every page stroke, candidates in the order tried. Planted: with `meter_box` and `barline` swapped in `CLAIM_ORDER` the same comparison fails. Also, claim by claim over every real stroke, `(rank, key)` sorts exactly as `(tier, key)` did.
- Tile 17: the real column, page stroke 4151, is CONTESTED by default (the detector box of the neighbouring staff, `glyph/8/1/5/9/1`, stands first by key string; 19 barline claims, a word and two dynamic boxes stand on it). With the barline listed above that box (`order_barline_above_meter_box.json`) it is DECIDED, owner the barline's first row. It is the only page stroke of the 46 cells that changes; no cell's own settle changes (each cell never saw both claimants). The same stroke on the whole page (273 cells, 3,009 page strokes, `stage2_settle_dump.py`) is again the only change.
- The check: a settle that stops handing the rank down (AST), tiers ranked the other way, two boxes of one tier ranked apart, two claimants of one owner without their own row reader, and an unknown reader string are each red.
- The old planted-order control of `test_stroke_owner_2_205` (rest box before heads) now breaks the order where it lives (the bench's own file) as well as `TIERS`.

**Identity evidence on saved pages (this tree against `git archive` of origin/main ce15631ae, same script, one process each, `OMR_SURYA_KEEP_ALIVE=0`).**
- Settle dump (`stage2_settle_dump.py`: every cell's own settle and the page's one settle, every candidate in order): Brahms p8 (273 cells, 3,009 page strokes) and Litolff p2 (352 cells, 3,388 page strokes): `cmp` identical.
- Exported file (`stage2_page_run.py`, the 2.369 r3 page run: rebuild, `pipeline.decide`, `export.to_musicxml`; ~30 s a page): `brahms.p8` (185,739 bytes) and `litolff.p2` (245,088 bytes) MusicXML, boxes and binding files: `cmp` identical.
- Surprising, not judged: the same Brahms p8 run with `OMR_CLAIM_ORDER_FILE` = barline above the meter box differs from the default in ONE written element: the quarter rest `glyph/8/1/5/9/3` (cell 8/1/5/9, the cell of the meter box) is no longer written. That is a bench result for stage 3 to put to Sean's judged marks; nothing here says which is right.

**NOT VERIFIED / not done.**
- Only those two pages were replayed; no gather, no `lane_report`, no whole movement, no judged-mark scoring (stage 3's). Row ids reach seven digits late in a whole-movement record (10 such rows in the Brahms p8 slice), where the old key-string sort puts `obs:1000000` before `obs:999999`; the rank now decides between two claimants there. Not met on the pages run.
- `ink_consult` and `claim_final` still read `stroke_owner.TIERS` for "an EARLIER claim of another kind"; they do not follow a bench order. Stage 3 must say so beside any bench result that changes who is "earlier".
- `adjudicate_stroke_owner` takes the order from the environment only (a registered decision has no extra argument); the function argument stops at `_settle_view` / `_page_ledger`.
- The accepted gaps are unchanged: none disappears (the order is the same); the `layers_*` and `e:meter_box>barline` gaps are still true of the default and are now fixable by listing, which is stage 3's measure.
- The page-rest rows (`page_rests`, no tier) are as stage 1 found them: no rank is ever taken from their entry.

## Stage 3 (2026-12-01): the bench

Branch `lane-2.378-s3`. PATH: STAGED ADJUDICATE -> EXPORT, one saved page (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`). Test tooling (`reach.NOT_A_STAGE`); no flag, no default flipped.

**The cause it answers.** Sean: "be able to move them around to see which order they should be in". Stage 1 made the order a list and stage 2 made the settle read it, but trying another order still meant hand-running three stage-2 scripts and reading two MusicXML files by eye. **The process lesson:** "what if X came first" is only cheap when the whole answer (the file, his marks, the ink) comes from one command that cannot compare unlike things; the bench runs one fresh process per order and compares from the files those processes wrote, never from a run held in memory.

**The command** (`tools/omr/staged/claim_order_bench.py`; `claim_order bench` is the same command; the existing `claim_order` forms are unchanged):

    python3 -m tools.omr.staged.claim_order bench brahms 8 --move barline --before meter_box
    python3 -m tools.omr.staged.claim_order bench litolff 2 --order default --order order_hairpin_above_arc.json --order order_word_above_arc.json

An order is `default`, a JSON file of claimant names, or the default with one claimant moved (`--move NAME --before|--after OTHER`; several moves in one run make ONE order). Two or more orders; every other order is compared with the FIRST. One fresh process per order (`_replay`): rebuild the page's saved GATHER rows, dump the stroke owner's page settle, `pipeline.decide`, `export.to_musicxml` (every note stamped with its glyph key), then the claim-tile replay; about 40 s a page on Brahms p8 and 80 s on Litolff p2 (30 s of that the claim-tile replay). The process sets `OMR_CLAIM_ORDER_FILE` for itself (the default is the variable unset, production exactly) and REFUSES to run if the order that reached the settle is not the one asked for; the order it ran under is in `<plate>.p<N>.env.json` (`order_names`, `order_is_default`, every `OMR_*`). A bad order (an unknown claimant, one dropped or listed twice) is refused in plain words before any process starts. Outputs: `out/claim-order-bench/<plate>.p<N>/<stamp>/` (or `--out`): `summary.txt`, `summary.json`, and per order the MusicXML, the boxes, the settle dump, the claims replay and the env file; the ~200 MB re-adjudicated record is deleted after the comparison (`--keep-records`). `out/claim-order-bench/` is gitignored.

**What it reports, and from where** (each order against the first):
1. The WRITTEN file by place: `lane_report.parse_symbols` + `diff_arms` (the one shared diff, matched by place, CLAUDE section 6), one line per change with the place (page, system, staff, bar) and the glyph key, up to 8 per kind; counts in `format_counts` words.
2. Sean's judged marks on the page: `judged` through `lane_report.judged_moves` on the two re-adjudicated records: right->wrong, right->lost, wrong->right, unwritten->wrong / right. The number printed first is how many of his answered marks about written notes are on the page (tiles of the plate whose glyph subject or position is on it; `compare_judged`'s own `scored` is not that: a page's slice answers "abstained" for the rest of the book, so it was not used). A page with none says "none of Sean's answered marks are on this page", never agreement.
3. Sean's answered CLAIM tiles on the page (`judged_claims.replay` over the RE-ADJUDICATED record, written as a slice of its own, never into the library; the replay of the saved slice would read the overnight's verdicts and could not move). agrees -> contradicts is right->wrong; the other moves are counted; `cannot tell` is never agreement. A replay that cannot run prints NOT RUN with the reason.
4. Which ink changed owner: the page settle of the two orders, counted by `from -> to` (the claimant that owned the page stroke, or what it was left as: contested, unclaimed).
5. The time each order took.

**What it cannot do yet.** It replays the OWNERSHIP order only: how the settle ranks the claims that stand on one piece of ink (and, below, what "earlier" means to the one consult). It does not change which reader RUNS before which (the gather call order: stage 6), so a claimant's rank means nothing for ink its reader never filed. One page at a time, from the saved slices (Brahms p2 3 5 6 7 8 11 13 15 16 17 18 19 21 23 26; Litolff p2-13 15 16); no whole movement. It reports changes, not verdicts: "better" or "worse" exists only where Sean's marks cover the place.

**Does the bench follow the order it is given? (stage 2's NOT VERIFIED item.)** `ink_consult.held_by_earlier` (called by `adjudicators/stroke_owner._ink_consult`, which fills `detail.ink_consult` of every stroke-owner verdict; `claim_final.finding` and the precision deciders READ it to refuse a box "claimed by an earlier mark") took "earlier" from `stroke_owner.TIERS`. A moved claimant moved who OWNS a stroke but not who is "earlier" to the consult: that affects a verdict under a non-default order. Now `held_by_earlier(..., order_rank=)` takes the family ranks of the order in force (`claim_order.Ranking.family_rank`: a family two claimants file takes the earlier one's rank; the consumers and unknown families stand last; the page head stands where the head does; an area claim stands where its claimant stands, not at 0). With the default order `order_rank` is None and the tiers are read exactly as before. `claim_final.py` names `TIERS` only in `static_wiring`, which reads the SOURCE TEXT of this or another tree to report wiring; it runs in no replay and cannot affect a verdict, so it is left. `adjudicate_stroke_owner` still takes the order from the environment only; the bench sets it per process (above).

**Controls** (`tools/omr/tests/test_claim_order_bench_2_378.py`, fast tier, no slice and no library path; each can fail). The written-file controls run on the REAL files the bench's own replay wrote for Brahms p8 (`tools/omr/tests/data/claim_order_bench_2378_brahms_p8_{default,barline_first}.*.gz`); the settle controls on stage 2's real-rows fixture.
- Same order twice: 0 changes. Planted (one real quarter note written as an eighth in one of the two files): 1 change, `note values ~1`, place named.
- Stage 2's swap: written file 1 change, the quarter rest `glyph/8/1/5/9/3` lost (page 8, system 1, staff 5, bar 9; gained the other way round); page stroke 4151 `contested -> barline`, the only one; no stroke of Litolff p2 moves.
- By place: the same music under other glyph ids (every key's last number + 100000, boxes re-keyed): 0 changes. The same rest written 500 px lower under another staff's key: reported.
- An order naming an unknown claimant (`'a_claimant_nobody_wrote'`), one dropped, one listed twice, or the default alone: `bench refused: ...`, exit 2, before any process starts.
- The consult follows the order (plumbing, a pure measure on one stroke): a dynamic box standing on ink the owner gave to a head is held by it with the tiers and with the default family ranks; with the dynamic listed before the head it is not.
- Not in the fast tier (they need the saved slices, ~40 s a page): `stage3_identity.py` (default-order identity against origin/main) and `stage3_first_runs.sh`.

**Identity (the default order is today's output).** The bench's default-order replay of Brahms p8 and Litolff p2 against origin/main 6c99358ce (a tree export of it, the stage-2 scripts unchanged, compared by `stage3_identity.py`): exported file byte-identical (185,739 and 245,088 bytes); every cell's own settle (273 and 352 cells) and the page settle (3,009 and 3,388 page strokes) identical, candidates in the order tried, the new `claimant` key dropped. The control fails: the same comparison pointed at the barline-first replay prints DIFFERENT (exit 1).

**The first real use** (two pages; measurements, NOT recommendations; `stage3_first_runs.sh`; orders `order_barline_above_meter_box.json`, `order_hairpin_above_arc.json`, `order_word_above_arc.json`, the last two made by `make_stage3_orders.py`; "slur" is the `arc` claimant, "words" the `word` claimant). The bench's printed output, verbatim:

```
claim-order bench: brahms page 8 (ownership order only; not the reading order)
  order default                            the default   [54 s]
  order order_barline_above_meter_box      barline now stands first, before meter_box   [58 s]
  order order_hairpin_above_arc            hairpin now stands just after barline, before arc   [58 s]
  order order_word_above_arc               word now stands just after barline, before arc   [58 s]

order_barline_above_meter_box  against  default
  WRITTEN FILE: rests -1
    rest         lost     quarter   page 8, system 1, staff 5, bar 9   glyph/8/1/5/9/3
  INK THAT CHANGED OWNER: 1 of 3009 page strokes  (contested -> barline: 1)
    page stroke 4151   contested -> barline
  SEAN'S JUDGED MARKS: 4 of his answered marks are on this page: right->wrong 0, right->lost 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
  SEAN'S CLAIM TILES: none of Sean's answered claim tiles are on this page (nothing is agreed or disagreed)

order_hairpin_above_arc  against  default
  WRITTEN FILE: NOTHING CHANGED in the exported file
  INK THAT CHANGED OWNER: 0 of 3009 page strokes
  SEAN'S JUDGED MARKS: 4 of his answered marks are on this page: right->wrong 0, right->lost 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
  SEAN'S CLAIM TILES: none of Sean's answered claim tiles are on this page (nothing is agreed or disagreed)

order_word_above_arc  against  default
  WRITTEN FILE: NOTHING CHANGED in the exported file
  INK THAT CHANGED OWNER: 0 of 3009 page strokes
  SEAN'S JUDGED MARKS: 4 of his answered marks are on this page: right->wrong 0, right->lost 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
  SEAN'S CLAIM TILES: none of Sean's answered claim tiles are on this page (nothing is agreed or disagreed)

claim-order bench: litolff page 2 (ownership order only; not the reading order)
  order default                            the default   [88 s]
  order order_barline_above_meter_box      barline now stands first, before meter_box   [73 s]
  order order_hairpin_above_arc            hairpin now stands just after barline, before arc   [74 s]
  order order_word_above_arc               word now stands just after barline, before arc   [85 s]

order_barline_above_meter_box  against  default
  WRITTEN FILE: NOTHING CHANGED in the exported file
  INK THAT CHANGED OWNER: 0 of 3388 page strokes
  SEAN'S JUDGED MARKS: 48 of his answered marks are on this page: right->wrong 0, right->lost 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
  SEAN'S CLAIM TILES: 40 on this page: right->wrong 0, right->lost 0, wrong->right 0, other moves 0

order_hairpin_above_arc  against  default
  WRITTEN FILE: NOTHING CHANGED in the exported file
  INK THAT CHANGED OWNER: 1 of 3388 page strokes  (arc -> hairpin: 1)
    page stroke 2052   arc -> hairpin
  SEAN'S JUDGED MARKS: 48 of his answered marks are on this page: right->wrong 0, right->lost 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
  SEAN'S CLAIM TILES: 40 on this page: right->wrong 0, right->lost 0, wrong->right 0, other moves 0

order_word_above_arc  against  default
  WRITTEN FILE: NOTHING CHANGED in the exported file
  INK THAT CHANGED OWNER: 6 of 3388 page strokes  (column -> word: 6)
    page stroke 138    column -> word
    page stroke 139    column -> word
    page stroke 140    column -> word
    page stroke 144    column -> word
    page stroke 147    column -> word
    page stroke 156    column -> word
  SEAN'S JUDGED MARKS: 48 of his answered marks are on this page: right->wrong 0, right->lost 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
  SEAN'S CLAIM TILES: 40 on this page: right->wrong 0, right->lost 0, wrong->right 0, other moves 0
```

Read: on these two pages the three moves change one written mark in total (the Brahms p8 rest, below) and move ink between claimants in three places (one page stroke on each of Brahms p8 and Litolff p2, six on Litolff p2) without changing a written note. None of his judged marks or claim tiles went right->wrong. That is no verdict on any order: three of the four orders on Brahms p8 have no claim tile on the page (4 judged marks only), two pages are two pages, and an order's effect on a mark nobody wrote or judged is invisible here.

**The one mark that changed** (crop `brahms_p8_rest_glyph_8_1_5_9_3.png`, cut by `stage3_crop.py`; drawn: the detector's own box `glyph/8/1/5/9/3`, class restQuarter, one thin red box exactly on it, nothing else). What the crop shows, described and not judged: the box is 8 px wide (a quarter of a staff space) and stands on the ragged left edge of the closing barline of the bar, over the lowest staff space (a little above and below it); no rest shape is visible in the box. The bar's own rest (a block hanging under the second line from the top, as a whole-bar rest does) stands in the middle of the bar, away from the box. The bar is mid-system, so no clef or time signature is in the crop. Under barline-first the barline owns that column and the box is no longer written as a rest. Sean's tile 17 (2.371 r2, "part of a barline") was the page stroke 4151 of the same column.

**Did making `ink_consult` follow the order change any written file?** No, on the runs made. The same three orders (and a fourth, `dynamic_text_box` before `head_ledger`, Brahms p8 only) were replayed by the stage-2 page script on origin/main (where the consult still reads `TIERS`; `stage3_consult_control.sh`, compared by `stage3_consult_compare.py`): the exported file is byte-identical to this tree's on all six page-and-order pairs and on the fourth. So the change makes the bench FAITHFUL without moving anything on these pages; the only evidence that the consult now follows the order is the plumbing control above, not a real case where it decided differently. The order moves the consult acts on (a box-family claimant against an area claimant) have not met a stroke they change on these two pages.

**NOT VERIFIED / not done.**
- Two pages, six replays; no gather, no `lane_report`, no whole movement. The bench has not been run on any other saved page.
- The claim-tile replay (`judged_claims.replay`) was checked only on Litolff p2 (40 tiles: 33 agree, 6 cannot tell, 1 contradicts, the same under every order tried); Brahms p8 has no claim tile. That the replay moves when the claim moves has NOT been shown on a real case.
- Which of Sean's judged marks `judged_moves` actually reads at a changed place was not audited beyond the zero counts above; `judged.score` matches tiles with no position by glyph key, which a re-adjudication keeps stable.
- The settle-dump's `claimant` names (`from -> to`) are read from the candidate that owns the stroke; a stroke owned by a claimant the list does not know prints its family.
- A family two claimants file (the meter: the detector's box and the header's row) takes the earlier one's rank in the consult; an order that splits them (`meter_object` far before `meter_box`) gets the earlier in the consult but each one's own rank in the settle. No run exercised it.
- The default-order identity covers the exported file and the settle on two pages only; `detail.ink_consult` itself was not compared field by field (the exported file is the check).

## Accidentals before or after the notes: the bench test (2026-12-01)

Sean, asked "Should an accidental be read before the notehead beside it, or after?" (with his 2026-10-28 answer quoted): *"My gut is that Notehead should come first because they're the easier one to read, but I'm not sure about that. And we may need to just test it"*.

STAGED, ownership order only (the bench cannot change which reader LOOKS first: the missed-accidental reader still read before the heads at GATHER). Eight saved pages (Brahms p3, p8, p11, p15; Litolff p2, p6, p10, p13), each re-adjudicated through EXPORT under three orders: the default; `order_accidentals_after_heads.json` (the missed-accidental ink claim `accidental_ink` ranked after the heads, so every accidental is after); `order_accidentals_before_heads.json` (the detector's accidental box ranked before the heads, so every accidental is before). Outputs: `out/claim-order-bench/accidentals/` (gitignored); the command is `claim_order bench PLATE PAGE --order default --order ... --order ...`.

- **Boxed accidentals before the heads instead of after: nothing changes in the written file on any of the eight pages** (2 strokes change owner, no written mark). For accidentals the detector boxed, the order does not matter on these pages.
- **Missed-accidental ink after the heads instead of before: the written file changes on 7 of 8 pages** -- 24 notes gained (Litolff 18, Brahms 6), 2 lost (Brahms), plus the dots, flags, beams and pitches that follow them; 22 strokes go from the accidental to contested. None of Sean's judged marks on these pages (161) and none of his claim tiles (68) moves, so his answers do not settle it.
- **The manager's look, not Sean's** (`accidental_order_notes.png`, `.json`: 21 of the 26 changed notes, the bench lists at most 8 a page; each tile one staff, the detector's own notehead box in thin red): on all 8 Brahms tiles the box stands on a sharp or a flat, not on a notehead (6 gained, 2 lost); on the Litolff tiles the box stands on a sharp where the tile is clear (12, 14-21) and tiles 9, 10, 11, 13 are too small to call. This agrees with Sean's 2026-11-30 sheet (14 of 21 boxes written as notes were part of a sharp or a natural).

Our reading (ours): noteheads already claim before the accidentals the detector boxed, which is Sean's gut, and moving those changes nothing. The one place an accidental claims first -- the ink of an accidental the detector missed (2.285) -- must stay first: ranked after the heads, a notehead box standing on a sharp is written as a note. So the order stays as it is; nothing was changed. NOT VERIFIED: more than eight pages; the Litolff tiles named above; what happens when the READING order changes (stage 6).

## Stage 4 design (2026-12-01): the first waterfall -- barlines label, header marks read what is left, boxes on held ink are dropped

Branch `lane-2.378-s4-design` (from origin/main 46cb6112e). PATH: STAGED, GATHER (barline, clef, key, time signature) and ADJUDICATE (the box gate). A design and a count; NO pipeline code changed. Added: `stage4_count.py` (the count, reads saved files only), `stage4_crops.py` (12 crops for the manager), `stage4/` (the count's JSON, the crops and `crops.json`). No page was re-gathered or re-adjudicated: every exported file read here is a default-order file the bench had already written (the manager's gap sweep and the accidental test, `env.json` says `order_is_default`).

### 1. For Sean (plain words)

What will happen to a page, in order:
1. The staff lines and the barlines are found first, as now. A barline no longer cuts its ink out of the page; it puts a label on it: "this is a barline". Where a clef, a sharp or a note runs into the barline, the overlapping bit is the clef's, the sharp's or the note's, as you said; the barline still stands whole as a barline.
2. The clef, the key signature and the time signature are then read from what is left. A reader can look at a clef both with the barline taken away and with the overlapping bit given back, so a clef squeezed against a double bar is still a clef. Each one then holds its own ink, overlap included.
3. A note or a rest that the detector boxed on ink one of those marks already holds is dropped.

The page is still turned into pieces of ink only once. Each reader looks at those pieces and their labels. Nothing is re-read for each symbol.

What you will see change:
- First, the clefs. The bass clef after the double bar on Brahms p10 (your nine tiles) gets read, so those bars get their bass-clef pitches. The same goes for the Brahms p3 clef you confirmed.
- Very few false notes go away, because very few are left. On 13 pages (about 9,800 written notes and rests) I found about five written marks standing on barline or clef ink: two thin slivers of a barline written as rests, a slur crossing a barline, part of a C clef, and a barline-and-beam crossing. Earlier work already removes most of these.

What could go wrong:
- A mark that only touches a barline or clef must keep its own ink. Two real marks on these pages, a black note beside a barline and an eighth rest just before a clef change, have part of their ink held today by the barline's or the clef's rough area. If step 3 came first, it would drop them. So step 3 comes last, after the barline and the clef hold their real ink rather than an area.
- A clef the detector never boxed and no reader read is still invisible. Your "part of a tenor clef" note on Brahms p3 is such a case. Its ink is held by nothing.

How it is proven: on marks you already answered. Those are the nine p10 bass-clef pitches, the p3 clef, tile 17 ("part of a barline"), the "part of a clef" and "part of a barline" boxes from your too-narrow and doubtful-note sheets, and the 24-tile "what does the gate remove" sheet. None of your answered marks may go from right to wrong.

### 2. The problem, counted from the exported files

**Pages.** 13 saved one-page slices, every one with a default-order exported file already on disk (no page re-run): Brahms p2, 3, 5, 6, 7, 8, 11, 13 (`out/claim-order-bench/gap-sweep/brahms.pN/default`, the manager's worktree) and p15, Litolff p2, 6, 10, 13 (`.../accidentals/<plate>.pN/default`). Brahms p10 (Sean's nine tiles) and p19 (his "most of a bass clef") have no saved slice. Command: `python3 benchmarks/claim-order-2026-12/stage4_count.py` (4 s; output `stage4/count.json`).

**How "stands on" was measured: by ink, stroke by stroke, never by box overlap.** WRITTEN = a `<note rg=...>` in the exported MusicXML (`<rest/>` inside = a rest). The box's ink = the cell strokes its `Q.GLYPH_STROKES` row names (at least half of the stroke's ink inside the box), counted whole, plus the strokes it names as `partial`, counted by the share inside. An 8 px sliver box on a barline covers no whole stroke, so leaving out `partial` hid the stage-3 rest. Each stroke is weighted by its own ink (box area × fill).

A stroke is HELD by mark X when any of these is true:
- (1) its final owner is X. That is the page's one settle where the cell stroke is a view of its page stroke (link share ≥ 0.8, `is_view`), otherwise the cell's own settle (both from the bench's `settle.json`).
- (2) it is contested with a claim of X among its candidates.
- (3) its page link is a carved barline rule. This is pure ink, whatever the settle said.
- (4) the clef reader's own ink claim names it.

A fifth, separate measure: the stroke is covered by a detector clef, key or time-signature box that no claim of that mark holds (an unclaimed header mark). "Mostly" means more than half the box's ink.

| | Brahms (9 pages) | Litolff (4 pages) |
|---|---|---|
| written notes / rests | 4,341 / 2,628 | 2,171 / 697 |
| notes / rests on any barline ink | 2 / 3 | 12 / 2 |
| notes / rests mostly on barline ink | **0 / 2** | **2 / 0** |
| notes / rests on clef ink (mostly) | 1 (0) / 1 (0) | 1 (**1**) / 0 |
| on key-signature ink | 0 | 0 |
| on time-signature ink (all contested with a barline) | 0 / 2 (the same 2 slivers) | 0 / 1 |
| mostly on an unclaimed detector clef box's ink | 3 / 1 | 1 / 1 |
| not measured: rests whose rows name no stroke | 86 | 83 |

(The 86 and 83 are mostly the empty-bar search's whole-rest blobs, keys ≥ 350000, plus detector rests with no `Q.GLYPH_STROKES` row. They are counted apart, never as clean. Partial-strokes-only boxes: Brahms 56 notes and 153 rests, Litolff 72 notes and 1 rest; they are inside the counts above.)

**The manager's look at the 12 crops** (`stage4/NN_*.png`: one staff, one thin red box exactly on the detector's own box, nothing else; not Sean's):

| crop | box | the count says | the look |
|---|---|---|---|
| 01 | Brahms p2 `2/0/5/1/4` rest | all ink contested barline / time-sig box | a sliver of the barline below the staff, not a rest |
| 02 | Brahms p8 `8/1/5/9/3` rest | same (stage 3's case) | the barline's edge, not a rest |
| 03 | Litolff p2 `2/0/7/4/12` note | 0.88 barline (owned and carved rule) | barline crossing a beam, no head |
| 04 | Litolff p2 `2/1/7/12/2` note | 0.62 owned by the barline area | **a real black notehead** beside the barline |
| 05 | Litolff p2 `2/1/3/3/3` note | 0.71 owned by the clef area | cannot tell from the crop |
| 06 | Brahms p7 `7/0/3/1/9` rest | 0.46 owned by the clef area | **a real eighth rest** just before a bass clef change |
| 07 | Brahms p8 `8/0/2/7/11` note | 0.41 owned by the barline | a tie or slur crossing the barline, no head |
| 08-11 | Brahms p3 `3/1/3/1/5`, `3/0/10/3/6`, `3/1/12/2/7`, p6 `6/0/3/0/20` | mostly under a detector clef box no claim holds | real notes or rests; the detector's clef box is too wide |
| 12 | Litolff p10 `10/1/4/3/3` note | all under a detector clef box no claim holds | the top of a C clef, written as a note |

**Sean's judged marks on these pages:**
- `glyph/3/0/12/9/21` (Brahms p3, chord-value sheet tile 9, *"part of a tenor clef"*) is WRITTEN, and NOTHING holds its ink: no clef claim, no detector clef box. The tenor clef there is unread. That is a reading miss, which no claim order can fix.
- `glyph/11/1/3/5/14` (Brahms p11, tall-head tile 20, *"part of a bass clef, just missing the double dots"*) is not written today, and its ink is held by nothing either.
- `glyph/19/0/12/3/9` (*"most of a bass clef"*) is on p19: no saved default file, not measured.
- The too-narrow "barline piece" and "part of a (C) clef" tiles (Brahms 9, 17; Litolff 1, 5, 11, 21) were REFUSED boxes, not written marks. They are controls for "stays refused, now `claimed_by:` the right mark", not part of this count.

**Read (ours).** The count is SMALL. Of about 9,800 written notes and rests on 13 pages, 5 stand mostly on ink a barline, clef, key signature or time signature holds. Of those, the look finds 3 false (01, 02, 03), 1 that cannot be told (05), and 1 more false where the held share is under half (07). One more false note stands on an unread C clef (12), and Sean's tenor-clef note is a sixth. The key signature and the time signature hold no written mark's ink at all.

The reason it is small is in the tree. The register's consult (`adjudicators/claimed_by.consult`: clef, key, meter, header column, by each box's ink share inside the claim, measured on the raw page at GATHER, `boxes_inside`) and 2.371 part 1 (`OMR_HEAD_ON_ANOTHER_MARKS_INK`, ON) already refuse most boxes on header ink. So **the waterfall is justified by the clef reads (2.376), not by false notes.**

Two crops (04, 06) show the other side: real marks whose ink today's AREA claims hold. That is the 2.253 risk measured. Step 3 must not obey today's rectangles.

### 3. How ink is LABELLED, not cut

**Today (the tree).**
- **A page piece** (`page_strokes.map_page`) is one `stroke_map.Stroke` found by the cell map's finders, run once on a page canvas: each staff's band from its erased cell raster, the page raster elsewhere. It is stored in memory with its mask (`PageMap.masks`). It is filed as a `Q.PAGE_STROKE` row of geometry only: box, kind, length, thickness, ends, touches; NO mask, so a saved slice cannot rebuild a piece's pixels. The map is built at G15 (gather.py 18096), after the detector and before the arc trace. It is kept past the cell map only because the page-arc reader is ON (gather.py 18120-18123).
- **The barline column is CUT before the pieces are made** (`carve_columns`, called by `map_page` with `barline_cols`). Along each fitted column, every ink pixel within the rule's measured width ±1 px (`CARVE_PAD_PX`), in rows that run ≥ 1 sp, is set WHITE. The removed pixels are filed as ONE `barline` page stroke, with a box and no mask.
  - So the overlap pixels where a clef, sharp, head or slur crosses the rule go to the barline. The other mark's piece is the rest of it, and is often split in two by the cut.
  - `PageLabels` paints the carved rule only where no stroke stands in its column box.
  - The CELL stroke map is NOT carved (`gather_stroke_map` reads `cell.image_no_staff`, barline included). There a head or clef fused to a barline is one cell piece, linked to whichever page label holds most of its pixels (`link_cell_strokes`; pooled only at share ≥ 0.8).
  - Measured on the page canvas (scratch probe, not committed; map rebuilt without detector boxes): Brahms p8, 27 rules, 815,341 px carved, 5,387 carved rows with a mark touching the cut on one side and 935 on both (a crossing). Litolff p2, 34 rules, 317,731 px, 3,946 and 121 rows.
- **The clef reader reads neither map.** `gather_clef_pagewide` reads the RAW page (`CP._ink(pws.page.binary)`, gather.py 15918), barline and repeat dots included. So the page map's cut never helped it: 2.376's cause.
- The key claim and object, the meter object and the header column also read `pws.page.binary`. Their claims are rectangles, settled per cell by the stroke's CENTRE inside the rectangle, or page-wide by the stroke WHOLLY inside it (`adjudicators/stroke_owner._areas` 92-116). The barline claim (`gather_barline_claim`) is a rectangle ±0.45 sp × the staff's height, per cell.
- **On `lane-2.376`** (`barline_ink.ink_mask`), the barline's ink is the rule's whole columns over its unbroken run, the double bar's second rule and the repeat dots, EXCEPT rows where a staff line runs through (ink just left AND just right of the rule). The clef reader reads `ink & ~mask` (`barline_ink.unclaimed`), and a clef box is trimmed to the ink left in it (`trim_box`).
  - The overlap pixels where a clef runs INTO the rule are therefore taken from the clef. That contradicts Sean's 2026-12-01 ruling (the overlap is the later mark's).
  - On its p10/p3 controls the clef stands clear of the rule (the dots lie between), so it did not matter there (NOT VERIFIED pixel by pixel).
- **What the ledger can record.**
  - One owner per stroke: `stroke_owner.Ownership` state is decided / merged / contested / refused / unclaimed. "Merged" is several claims of ONE family. Two families cannot both own a stroke; two claimants on one stroke read as `contested`.
  - `claim_final.MARK_ONLY` ("traces mark and never own") is empty under the ledger (`MARK_ONLY_LEDGER`), while `ink_owner.TRACE_OWNERS` says arcs and hairpins mark only. Two readers of one ledger give opposite answers (B.4.9).
  - Nothing records a pixel-level overlap. The tremolo slash × stem "both" (2026-11-23) is carried by the stem reader's per-stroke mask, not by the ledger.

**What Sean's three rulings require.**
- Staff line (2026-11-10): the crossing is the MARK's, the line is one continuous line, never claimed twice.
- Barline against a later mark (2026-12-01): the overlap is the LATER mark's, and the barline still stands whole.
- Slur or tie against a stem, barline or letter (2026-12-01): BOTH, never more than the crossing.

All three say a line keeps its identity while its crossing pixels are counted for the mark. None of them is "cut the line out".

**The smallest change that carries them** (one flag; OFF is byte-identical):
1. **A structure layer beside the pieces, not inside them.** `carve_columns` keeps doing what it does: the pieces are still made from the canvas with the rule removed, so heads stay apart from barlines and the OFF and ON pieces are identical. It also RETURNS the pixels it removed, as row runs per rule. `PageMap` gains `structure`: a page-px label image (uint8 bits: 1 = staff line, the band pixels the eraser removed, `raw & ~canvas` inside the bands; 2 = barline rule, the carved runs). It is built once per page at G15, in memory.
2. **Ask for a piece with or without its labelled ink.** A pure function next to `page_ledger.box_page_ink` (2.373): `piece_ink(page_map, strokes, with_structure)`. Without the structure, it returns the strokes' masks (today's). With it, it adds back the labelled pixels the strokes cross: on a row where the piece's ink stands on both sides of the rule, the run between; where the piece touches one side, the rule pixels beyond the rule's own median width.
   - This is 2.376's staff-line test turned around, and the same rule for staff lines and barlines.
   - The clef reader gets the same choice on the raw page: `ink & ~structure` (2.376's `unclaimed`), and the overlap rows given back for a candidate it is measuring.
3. **The ledger records overlap as a list, never as a second owner.**
   - A claim row may carry `overlap: [[rule ordinal, px], ...]`: the labelled pixels it took as its own.
   - The barline page stroke stays the barline's.
   - The one ink number (`claim_readout ink`, 2.293) counts overlap px for the later mark and subtracts them from the rule, so no pixel is counted twice.
   - For a slur crossing (Sean's "both") the same list carries `shared: true`, counted once, never as "claimed twice".
   - `Ownership` is unchanged: still one owner per stroke.

**Why no re-read per symbol.** The page is cut into pieces once, which takes 3.2-3.8 s for the map plus 7-10 s to load the page from the cell map (measured, Brahms p8 and Litolff p2, scratch probe). The structure layer adds one image op.

Each later reader walks only its own candidates:
- the barline: `system_pieces` per column, about 30 a page;
- the clef: the staff's header window and C-bar scan, plus its clef-sized boxes;
- the key run: the window right of the clef;
- the meter: `find_column` per system.

It asks the labels by lookup over the candidate's box, never by scanning the page. That is the cost they pay today, minus nothing and plus a lookup.

**What changes with the flag ON / stays byte-identical OFF.** These functions change:
- `page_strokes.carve_columns` (returns its runs) and `map_page` (keeps `structure`);
- a new pure `piece_ink`;
- `barline_ink.ink_mask` (overlap rows given back) and `unclaimed`;
- `gather_clef_pagewide` (the with/without choice);
- the claim rows of `gather_barline_claim`, the clef, the key claim and object and `gather_meter_object` (an `overlap` field, and page strokes named);
- `claim_readout`'s ink number.

OFF: `carve_columns` output and every `Q.PAGE_STROKE` row are unchanged (its extra return value is unused), and no claim row gains a field.

### 4. The steps as lanes (each lands alone, each OFF behind one flag)

**Lane 4a: the clef is read from what the barline leaves, with the overlap given back.** This is the 2.376 landing plus one amendment. It is **the cheapest and highest-value lane: do it first.**
- *Rule:* a clef that touches a barline is still a clef. The barline's rule, a double bar's second rule and a repeat sign's dots are set aside before the clef is read. Where the clef's own ink runs into the rule, that bit is the clef's. NEVER: a staff line or a C clef's own bars are set aside as barline; a box that held only barline ink is read as a clef.
- *Stage:* GATHER (the barline fact exists at G1).
- *Changes:* `barline_ink.ink_mask` (the overlap rows given back to a touching mark) and `gather_clef_pagewide`.
- *Reuses and waits on:* `lane-2.376` (`OMR_BARLINE_INK_FIRST`): its flag, controls and test data, never redesigned.
- *Claim order:* the clef `Claimant` gains `asks=(... "barline")`. Delete `ACCEPTED_GAPS["clef_reads_barline_ink"]` (`d:clef>barline`).
- *Control (real):* Sean's nine Brahms p10 bass-clef tiles (`out/print/ledger-sheets/answers_pitch_unread_clef_brahms.json`; pixels in `tools/omr/tests/data_barline_ink_2_376.npz`) and the p3 clef (`out/print/clef-barline-2376/answers_brahms_p3_clef.json`). The overlap amendment needs a real clef touching a rule: find one on p2, p3, p4 or p10, or it is NOT VERIFIED.
- *Pages:* Brahms p10, p3, p2, p4; Litolff p11 (2.376's micro pages).
- *Sean sees:* bass-clef pitches after the p10 double bar.

**Lane 4b: the barline LABELS its ink.** The rule's own ink is named by page stroke and is see-through, replacing the ±0.45 sp rectangle.
- *Rule:* a barline is a straight upright line through the whole staff. It holds that line's own ink and nothing beside it. Where another mark overlaps it, the overlap is that mark's and the barline still stands. NEVER: a head, stem or beam beside it; a bracket's line; ink taken by the column's x alone.
- *Stage:* GATHER (G1 measure, G15 structure layer).
- *Changes:*
  - `gather_barline_claim` files `unit: page_ink` naming the rule's page strokes from 2.376's `system_pieces` (the barline's one measurement), with `see_through: true`;
  - `page_strokes.carve_columns` / `map_page` gain the structure layer;
  - `stroke_owner._layer_claims` reads it as a named-stroke claim.
- *Reuses and waits on:* 4a (`barline_ink`); 2.373 (`page_ledger.labels_of`, `box_page_ink`, `BARLINE_INK`); 2.371 r2's `barline_first` rule.
- *Claim order:* the barline `Claimant` unit `rect` → `ink`, moved above `meter_box`. Delete `ACCEPTED_GAPS["meter_box_beats_barline_by_key_string"]`. Shrink `layers_header_marks_and_brackets`.
- *Control (real):* Brahms tile 17 (page stroke 4151, *"part of a barline"*; stage 2's fixture `claim_order_settle_2378_inputs.json.gz`) decided as the barline's. The two slivers (crops 01, 02) stop being written. The too-narrow "barline piece" tiles (Brahms 9, 17; Litolff 21) stay refused, now `claimed_by:barline`. **Crop 04 (a real head, our look) must keep its ink:** the test of "nothing beside it".
- *Pages:* Brahms p8, p2; Litolff p2.
- *Sean sees:* barline slivers no longer written as rests. The bench run is `claim_order bench` with the new order.

**Lane 4c: clef, key signature and time signature hold their own ink, overlap included.**
- *Rule:* a clef, a key signature's accidentals and a time signature's numbers each hold the ink of their own shape, read once on the page-wide pass, including where they cross a staff line or run into a barline. NEVER: ink outside the shape because it lies in the mark's rectangle (crop 06, a real eighth rest, our look); a note's head whose stem touches it.
- *Stage:* GATHER (each reader files its page strokes).
- *Changes:* `gather_clef_pagewide` (the clef already files `unit: ink` cell strokes, so add page strokes and overlap), `gather_key_signature_claim`, `gather_key_object`, `gather_meter_object`, `gather_clef_slot_claim`, `gather_claimed_register`. The rectangle stays as "where it looked".
- *Reuses and waits on:* 2.269's `page_claim_names` (OFF, it translates rectangles to strokes); 2.373 r2's `area_claims_by_ink` / `stroke_extents`; 4b's structure layer.
- *Claim order:*
  - units `rect` → `ink` for clef, column, key_claim, key_object, clef_slot, meter_object;
  - the clef's `owned` list in `gather_clef_pagewide` asks only what is filed before it (barline, meter), which deletes `ACCEPTED_GAPS["clef_asks_what_is_not_filed_yet"]`;
  - `slur_trace_before_header_marks_and_words` becomes answerable (Sean ruled "both" for slur crossings) but is NOT deleted here: the shared crossing is stage 5's.
- *Control (real):*
  - the too-narrow "part of a (C) clef" tiles (Litolff 1, 5, 11) stay refused and are named by the clef;
  - doubtful-notes tile 17 (`glyph/19/0/12/3/9`, *"most of a bass clef"*) and tall-head tile 20 (`glyph/11/1/3/5/14`) are refused by the clef IF the clef is read;
  - every key-run tile of 2.183 / 2.243 keeps its answer;
  - crop 06 must keep its rest.
- *Pages:* Brahms p3, p7, p11, p19; Litolff p2, p10.
- *Sean sees:* nothing he can name on most pages. Fewer notes on clef pieces where the clef is read.

**Lane 4d: a note or rest box standing mostly on ink an earlier mark holds is dropped (by ink).**
- *Rule:* a mark is not made from ink another mark already holds. NEVER: by box overlap; by a rectangle; a box whose own oval is most of its ink; a stem or barline the box merely touches counted as the box's.
- *Stage:* ADJUDICATE (the fact is complete only after GATHER's claims).
- *Changes:* `ink_owner.ask` (2.373) also counts the barline label (today `BARLINE_INK = -1` is left out as a "line" unless a claim names it) and the header marks' named strokes.
- *Reuses and waits on:* the **2.373 landing** (`OMR_INK_OWNER_ASKED`, its `ask` gate, `box_page_ink`, `area_claims_by_ink`), plus 4b and 4c. Before them it would obey rectangles and drop crops 04 and 06.
- *Claim order:* `page_heads` / `head_ledger` / `rest_box` asks gain barline, clef, key_signature and meter. No rank moves.
- *Control (real):* Sean's 2026-11-30 gate sheet (`out/print/claimed-ink/gate_removes_24.png`: 23 of 24 right; tile 24, a piece of a real eighth rest, must not lose the rest); crops 04 and 06 kept (after Sean confirms them); crops 01, 02, 03, 07 and 12 dropped.
- *Pages:* those of the gate sheet, plus Litolff p2, Brahms p7, p8.
- *Sean sees:* the ~5 false marks gone.

Order: **4a → 4b → 4c → 4d.** 4a waits only on Sean's yes for 2.376. 4b and 4c wait on 4a, and 4c on 2.373's primitives. 4d waits on the 2.373 landing and on 4b and 4c. Nothing here changes the rank of a claim except 4b's barline above `meter_box`.

### 5. Testing in minutes without re-reading the page ("stage 6-lite")

**What a saved slice holds** (`lane-2.369-r3-slices/<plate>/pN`; Brahms p8: 37,230 rows):
- `Q.PAGE_STROKE` (geometry, no masks);
- `Q.STROKE` with the link to the page stroke;
- `Q.GLYPH_BOX` (every detector box of every pass, canonical and page px);
- `Q.GLYPH_STROKES`;
- `Q.CLAIMED_AREA` (with `boxes_inside`);
- `Q.BARLINE_COLUMN`;
- the OCR products as rows (`direction_word`, `margin_label`, `printed_bar_number`);
- abstentions and verdicts.

It holds no raster, no masks and no OCR cache.

**What a replay of THESE readers needs:**
- the page raster and the cells' erased rasters. `cell_map.load_prepared` serves them from the machine-local master: 7-10 s a page, measured.
- the page map rebuilt, 3.2-3.8 s, measured without detector boxes; with `split_inputs` from the slice's `Q.GLYPH_BOX` rows the strokes must equal the slice's `Q.PAGE_STROKE` rows (the identity control);
- then re-run only `barline_ink.attach`, `gather_barline_claim`, `gather_meter_object`, `gather_clef_pagewide`, `gather_claimed_register`, `gather_key_signature_claim`, `gather_key_object` and `gather_clef_slot_claim`. None of them calls OCR (the meter object reads the OCR rows already on the log). Cost: NOT measured, expected seconds.
- the readers that ASK these claims re-run after them (from `CLAIM_ORDER.asks`): the heading words of `gather_page_claims`, `gather_page_claim_boxes`, `page_accidental_ink`, `page_heads.file_one_claims` and `page_arcs`, all reading rows and the page map.

**The smallest harness.** `stage4_replay.py PLATE PAGE --arm OFF|ON`:
1. `review.rerun.rebuild_gather` on the slice.
2. Drop the rows those readers filed.
3. Load the page and rebuild the map.
4. Re-run them in GATHER order under the arm's flags.
5. Hand the log to `claim_order_bench`'s existing per-order process: ADJUDICATE → EXPORT → the written-file diff by place, judged moves, claim tiles and ink owners.

Expected cost per arm and page: ~15 s plus the bench's 40-80 s. Its identity control: the OFF arm reproduces the slice's claim rows and the bench's default exported file byte for byte.

**What it cannot test:**
- anything the detector never boxed (Sean's tenor clef), and a clef the reader refuses on the old rules (crop 12) unless 4a's rules reach it;
- the cell readers that already ran on the old claims (`gather_stroke_map` is not affected; `Q.INK`, rest ink and the narrow-box readers read boxes);
- the arc trace's erase (a mutation of the cell raster, G16);
- a whole movement;
- Brahms p10 and p19, which have no slice: a two-page gather each.

### 6. Risks, and what would falsify the design

- **An earlier claim inherits its box-size errors (2.253): measured here.** Crops 04 and 06 are real marks (our look) whose ink today's barline and clef RECTANGLES hold (0.62 and 0.46). Lane 4d before 4b and 4c would drop them. *Falsified if:* after 4b and 4c, a real mark Sean has judged still has most of its ink named by a barline or header claim.
- **Marks that touch on purpose (2.377).** Readers that separate marks by connected ink fail where marks touch: a clef against a double bar, a head against a barline, a tie into a hairpin. The structure layer keeps pieces separate (the cut stays) and gives the overlap back by rows. *Falsified if:* a clef whose ink runs into the rule is still read wrong with the overlap given back (4a's amendment control), or the "rows beyond the rule's own width" test gives a neighbouring head's edge to the barline.
- **The detector's boxes against the page-wide read.** The clef reader is still box-led for G and F clefs and shape-led only for C clefs. A clef whose box the reader refused files no claim (crop 12: a detector clef box on a C clef, no clef claim). A clef with no box and no C-bar pass is invisible (Sean's p3 tenor clef). The over-wide clef boxes of crops 08-11 sit on real notes; a claim by box would take them. That is why 4c claims by the shape's ink, never the box.
- **Two plates.** The overlap test (rows on both sides; beyond the rule's median width) and the "mostly" share (`MOSTLY` 0.5, 2.373) are measurements on Brahms and Litolff. They may NARROW, not decide, until a third publisher confirms them (CLAUDE §4).
- **2.376 cuts the overlap.** As built, its `ink_mask` takes the rule's full columns, so overlap pixels are taken from a touching clef. Lane 4a amends this before landing ON.
- **Page facts and DECISIONS that may disagree. STOP, not picked.**
  - (i) A slur or tie crossing a BARLINE is in two same-day scopes. The "Both marks" fact (2026-12-01) says the patch belongs to both. The "Staff lines and barlines ... the LATER mark's" fact (2026-12-01) says the overlap is the later mark's. They agree on "neither loses it and nothing is claimed twice". They differ on whether the patch is counted for both or for the slur. The design carries either (the `shared` flag); question 1 below.
  - (ii) The 2026-11-10 staff-line fact says crossing ink is counted "for the mark, never for the staff". The tremolo and slur facts say "both". These are different marks, so no conflict, but a check must use the right word per pair.
  - (iii) `page_strokes`' module doc ("the barline column is carved out first ... a head that touches a barline does not fuse with it") is code, not a page fact. The cut stays for separation; only who is counted for the overlap changes.

### 7. Question for Sean (one; DECISIONS and page-facts grepped)

Found and not asked:
- whether a repeat sign's dots are the barline's: his 2026-11-29 too-narrow sheet, *"there's a lot of augmentation dots that should be claimed, and some of those bar lines and bracket should all be claimed already also"*, with "2 repeat-sign dots" among the boxes;
- whether accidentals go before the notes: answered 12-01, *"Keep as is"*;
- the staff-line crossing: answered 11-10.

1. **"Where a slur or tie crosses a barline, is that the same as a clef or a sharp running into one: the little crossing patch counts for the slur, and the barline still stands whole? Or does the patch count for both the slur and the barline?"** (His two 12-01 answers: *"Both marks"* for a slur crossing a stem, barline or letter; *"the ink where they cross over would need to belong to the new symbol not the old symbol"* for a mark running into a barline.)

### 8. NOT VERIFIED

- 13 pages only; Brahms p10 and p19 have no saved slice and were not measured. No page was re-gathered; every count is from default-order files the bench had already written in another worktree, from the 20261127-night gather (not re-made on 46cb6112e).
- "Held" uses today's settle. A cell piece fused across a barline links to whichever page label holds most of it, so a fused head + barline piece may be counted for the head. Rests with no stroke rows (86 Brahms, 83 Litolff) were not measured.
- The crop calls are the manager's look, not Sean's. Crop 05 cannot be told. Crops 04 and 06 ("real") would need Sean before they become controls.
- The canvas probe numbers (carved px, touching and crossing rows, map 3.2-3.8 s, load 7-10 s) come from a scratch script that rebuilt the map WITHOUT detector boxes (4,607 strokes against the slice's 4,127 on Brahms p8). Timing and rule counts are indicative, not the slice's map.
- That 2.376's mask takes overlap pixels from a clef is read from its code (`ink_mask`), not seen on a case.
- That the replayed GATHER readers call no OCR is read from their source (meter object reads OCR rows), not run. The harness of section 5 is not built.
- The structure-layer rule for one-sided overlap ("rule pixels beyond its own median width") is a proposal, measured on nothing.

## Stage 4b (2026-12-01): the structure layer and the page replay

Branch `lane-2.378-s4b` (from origin/main 4b788c746). PATH: STAGED GATHER (the layer) and test tooling (the replay). Nothing reads the layer; no flag; no default moved.

**Cause and process lesson.** Two faults, one shape: a measurement that cannot be re-asked. (1) The page map cuts the barline out of the raster and the eraser takes the staff lines, and then forgets both, so no reader can ask "what would this mark be with its overlap given back" (2.376's mask answers it on the raw page, for the clef only, and takes the overlap away). (2) The bench replays ADJUDICATE onward, so a GATHER-side change cannot be seen without a two-hour gather. The lesson: a change to what a reader READS is proved by re-asking that reader on the saved page, with a control that must reproduce the saved rows exactly; the first version of that control passed while a planted change did nothing (below), so the control has to be planted too.

### Piece 1 -- the see-through structure layer (OFF in the only sense that matters: nothing reads it)
- `page_strokes.carve_columns(..., removed=None)`: with a list given it also returns what the cut took (`ys`, `xs`, the fitted `xc` per carved row, `rule_width_px`); the canvas and the returned rule dicts are the same with or without it (tested).
- `page_strokes.StructureLayer` / `build_structure`, kept on `PageMap.structure`: a uint8 label image over the page (bit 1 = ink the staff eraser took out of a band, bit 2 = ink the barline carve took) plus the carved rules' rows. Built unconditionally at `map_page`: **0.07-0.11 s and one uint8 page (46 MB on Brahms 7800 x 5929) in memory**, so no guard flag. A staff line is the removed ink on a level run of 0.8 sp (`LINE_LABEL_RUN_SPACES`), bridged across gaps of 1.5 sp. (First try, 3 sp, dropped the line between a clef and a barline; Brahms p3: 1,858 of 2,240 removed line px in the control rectangle are labelled, the rest are short remnants.)
- `page_ledger.piece_ink(page_map, pieces=None, rect=None, with_structure=True)` and `page_ledger.label_share(page_map, rect)`. Names do not collide with `lane-2.373` (`PageLabels`, `labels_of`, `box_page_ink`, `stroke_extents`, `line_strokes`, `BARLINE_INK`); they sit in the same module and need no merge decision. The overlap rule is written in the module comment: a staff line is given to a piece that stands directly above and below a stretch of at most half a space; a barline's carved run is given where the piece stands against the rule on BOTH sides, and only the carved ink beyond the rule's own measured width where it stands against ONE side. NEVER the label as an owner; NEVER more than the overlap.
- **On the record: nothing new.** The layer is rebuilt from the page raster and the cells (`map_page`, 3-12 s on a page), never from a saved slice: a slice holds no raster and no masks (it holds `Q.PAGE_STROKE` geometry), so a slice-only rebuild of the layer is not possible. If stage 4b's readers later need it from a saved slice without the raster, the smallest row is one `Q.PAGE_STROKE`-style row per carved rule with its `rows_y` / `xc` runs (a few KB a page); not added.
- **Identity** (reading only, `stage4b_identity.py`, one process per tree, origin/main from a `git archive`): the `Q.PAGE_STROKE` rows `gather_page_strokes` files, every field, are byte-identical to origin/main's: Brahms p8 4,154 rows (sha256 96c75ca9bffa8e9b), Litolff p2 4,314 rows (bed4b8b004370e9a). The settle dump and the exported file (`stage2_page_run` + `stage2_settle_dump` on main, the replay's `saved` arm here, `stage3_identity`): Brahms p8 file 185,739 bytes, 273 cell settles, 3,009 page strokes IDENTICAL; Litolff p2 file 245,088 bytes, 352 cell settles, 3,388 page strokes IDENTICAL. (The settle and file arms do not run `map_page`; the page-stroke row comparison is the one that does. Both are shown.) The fixtures' own control: the page map rebuilt from the master cells and the slice's `glyph_box` rows has exactly the slice's strokes, in order, Brahms p3 5,700 / 5,700 and p8 4,127 / 4,127.
- **Controls, from REAL pixels** (`stage4b_fixtures.py` cuts them from the saved pages into `tools/omr/tests/data_structure_layer_2_378_s4b.npz`, 10 KB; `test_structure_layer_2_378_s4b.py`, fast tier):
  - Brahms p3 system 1 staff 3, the bass clef before the barline (Sean 2026-12-01 "yes bass clef"; page rule 13 at x 1963-1981; clef pieces 2493, 2504, 2517, 2520, 2522, 2533 in a 95 x 120 px rectangle). Without structure the pieces hold 2,247 px; with it 2,260; the difference is 13 px, every one a barline-labelled pixel on the rule's near side (the clef's right-hand dots stand against the rule and its carved pad), and `with & ~without` equals the given-back set exactly. The rule keeps all 1,228 of its labelled px in the rectangle: the clef gains 1% of them. **FAILS when planted:** a page map with no structure layer gives 0 px back and `label_share` barline 0.
  - Brahms p8 `glyph/8/1/5/9/3` (box 4429.2, 5464.9 to 4437.8, 5504.8): of 280 px of ink in the box, **239 (0.85) are labelled barline**, 34 staff line, 7 a piece. **FAILS when planted:** the same box moved 60 px left holds 0 barline px.
  - A drawn page for the carve invariant only (not a page rule): the head beside a rule gets pad pixels back (0 < gained < 40) and the label layer keeps the whole rule.
- **Not verified:** the overlap rule on a clef that really crosses a rule (the p3 clef only lies against it; the dots' own ink inside the rule's core cannot be told from the rule's and stays the rule's, 4 px by eye); a sharp running into a barline; the staff-line give-back on a real case (the code runs on every page; no control case was cut); the 2.376 r2 mask (`barline_ink.ink_mask`, whole rule top to bottom at its own width) was read from its description, not run: `piece_ink` returns the rule pixels only where the mark stands against them, which is the stage-4a amendment's job to confirm; a third publisher.

### Piece 2 -- the page replay (`claim_order replay PLATE PAGE [--env NAME=VALUE ...] [--out DIR] [--cap N]`, `claim_order_replay.py`)
- How: a fresh process per arm (`claim_order_bench._replay` with `BENCH_REREAD=1`) loads the saved slice, the page raster and cells from the master (`cell_map.load_prepared`, never a re-cut), rebuilds `detections` from the slice's `glyph_box` rows and the cell stroke maps (`gather_stroke_map`, no page link), then calls the SAME functions `gather()` calls in `CLAIM_ORDER`'s order (`gather_barline_claim`, `gather_meter_object`, `gather_clef_pagewide`, `gather_claimed_register`, `gather_key_signature_claim`, `gather_key_object`, `gather_clef_slot_claim`, and `gather_clef_seed` where the slice holds `clef_seed` rows), replaces the rows they file, and goes on exactly as the bench does (ADJUDICATE, EXPORT, written file by place, judged marks, claim tiles, strokes that changed owner). Arms: `saved` (the plain bench), `reread` (no change: the control), and `env` (only with `--env`: the flags set for that arm's whole process). The control line prints per arm: header rows saved / re-read, every (reader, quantity, owner) pair equal or not, and whether the exported file is byte-identical to `saved`.
- Changes to existing code: `claim_order_bench._replay` (a 6-line hook on `BENCH_REREAD`) and `run_order` (an `extra_env` argument; existing forms unchanged), `claim_order.main` (the `replay` word). No product code.
- **THE CONTROL, per page** (re-read rows against the saved slice's, content compared with ids and the ids they name set aside; then the exported file against `saved`):

  | page | header rows saved / re-read | pairs | exported file | strokes changing owner | Sean's judged marks | claim tiles | re-read seconds |
  |---|---|---|---|---|---|---|---|
  | Brahms p8 | 667 / 667, EVERY pair equal | 5 | byte-identical | 0 of 3,009 | 4, right->wrong 0 | none on page | 42 (load 10, stroke maps 8, pass A 12, pass B 10) |
  | Litolff p2 | 834 / 834, EVERY pair equal | 5 | byte-identical | 0 of 3,388 | 48, right->wrong 0 | 40, right->wrong 0 | 31 |
  | Brahms p3 | 810 / 810, EVERY pair equal | 5 | byte-identical | 0 of 4,173 | 4, right->wrong 0 | none on page | 70 (the manager's sweep was running) |

  The five pairs are the barline, clef and leading-column claims (reader `cv_claimed_register`) and the key-signature claim and key-object claims. A whole replay with the bench's two or three arms is 3-5 minutes on this shared machine (each bench arm 40-80 s alone, 80-160 s beside the manager's run); the re-read itself is 30-70 s.
- **THE PLANTED CHANGE (the control can fail):** `--env OMR_KEY_PER_SYSTEM=0` on Brahms p8: header rows 667 saved -> 642 re-read, `NOT equal: cv_key_object:claimed_area:key_signature`, exported file DIFFERS: blue marks +17 (staff 7, bars 0-4 ...), and 2 strokes `key_object -> unclaimed`. `--env OMR_CLEF_CARRY=0` on Brahms p3: 810 -> 798, `NOT equal: cv_claimed_register:claimed_area:clef`; the file changes: notes +8, accidentals +3, dots +6, ties +4, pitches ~46, clefs +2 -2, keys +1 -1, words -7; judged marks right->wrong 0. (Those are what the flag does when set on that page; they are changes, not verdicts.)
- **Three things the control found while it was being built** (each would have made the tool lie):
  1. The first version of the planted arm reported "EVERY pair equal" and no change: the rows to replace were learned from a pass run WITH the flag, so a reader the flag turns off was not in the set and its saved rows stayed in the record. Fixed: the learning pass runs without the arm's flags (`BENCH_REREAD_FLAGS`).
  2. A (reader, quantity) pair is too coarse: `cv_claimed_register` files the claims of several owners (barline, clef, leading column, hairpin, page boxes, ...); replacing the whole pair threw away 447 hairpin / page-box claims the header pass does not re-read. The key is now (reader, quantity, owner).
  3. Re-numbering the rows moves the stroke owner's settle keys (they carry row ids), so a no-change re-read first reported 1,274 of 3,009 strokes "changing owner" with the written file identical. Fixed: a re-read row equal to a saved row takes the saved row back as it was (its id and everything it names), so a no-change re-read IS the saved record row for row. In the planted arm, removed rows still shift later ids, so lines `X (n owners) -> X (n owners)` (same claimant) are renumbering, not change; the report says so; only a line naming two claimants is a change of owner.
  (And one spelling: an in-memory dict with int keys against the saved file's string keys made every `key_object` row differ; both sides now go through JSON.)
- **What the replay cannot test:** anything the detector never boxed or the slice does not hold; the per-cell header readers `gather_key_signature`, `gather_meter`, `gather_meter_at_bars`, `gather_meter_ocr_at_bars` (they keep their saved rows; a flag on them does nothing here); the arc trace's erase (the cell stroke maps are built from the master's cells, which the arc erase has not touched; the header readers that take `stroke_cells` read them for the header cell only, and the control passing on three pages says that is no difference there, not that it never could be); any page with no slice (Brahms p10, p19); a whole movement; a lane that changes `detections` themselves.
- **NOT VERIFIED:** `gather_meter_object` filed no row on any of the three pages, so its re-read is untested against saved rows (a page with a printed meter, Brahms p2 or p5, is the next control); `gather_clef_seed` was not re-run (no `clef_seed` rows in these slices; the dossier fact sheet is not on the replay's path; a slice that holds them would need it); `barline_ink.attach` (2.376): on `lane-2.376-r2` `gather_clef_pagewide` calls it itself and `gather()` calls it once before, so the replay needs the second call added when that lane lands (one line in `run_pass`, noted here, not guessed now); `--env OMR_BARLINE_INK_FIRST=1` was not run (the flag is not on main); one process at a time was kept, but the manager's sweep ran beside two of the runs, so seconds are upper bounds; the Brahms p3 and p8 controls and their identity are two plates of one publisher plus one Litolff page.

## Stage 4c count (2026-12-01): how often is a clef, key signature or time signature itself wrong or unread in the written file, and why

Branch `lane-2.378-s4c-count`. PATH: STAGED (the export of the default-order run; GATHER readers named below). A LOOK and a COUNT: no pipeline code changed, no page re-gathered or re-adjudicated. Added: `stage4c_header_count.py` (reads saved files only, about 10 s; output `stage4c/count.json` and `stage4c/count_summary.txt`), `stage4c_crops.py` (16 crops and `stage4c/crops.json`, which names whose box each crop draws) and `stage4c/sample_look_unclaimed_clef_boxes.png` (a 10-box sample sheet, not one of the 16). Pages: the same 13 as stage 4 (Brahms p2 3 5 6 7 8 11 13 15; Litolff p2 6 10 13). 317 staff-system starts map to a written part (231 Brahms, 86 Litolff); 3 staff-systems (Brahms p15 s1 st4, Litolff p6 s1 st5 and st6) are written by no part and are counted apart.

### 1. The cause, and the process lesson

**Cause.** The header readers do their one job: of 317 system-start clefs, 317 have a clef-reader claim and the file agrees with its own read on 315 (the two that differ are kind 1 below). The losses are every place ELSE a clef stands, and the cause is not "the barline took the clef's ink":
1. **A clef change is written per BAR, not where it stands** (EXPORT `export.py:_clef_changes_by_bar` 705, used at `run.clef_from_bar` 980). The 13 files hold 31 clef changes, every one at a bar start, none after a note. So a clef the page reader READ in the middle of a bar, or just before the barline, is written from the START of its bar, and the marks to its left are written under the clef printed after them: 17 bars (14 Brahms, 3 Litolff), 56 written marks (notes and rests).
2. **A clef the detector boxed is not turned into a read** (GATHER: the page reader `gather_clef_pagewide` 15895 READs 23 of the 27 change claims; the other 4 are detector-only claims of standing NARROWED whose ink nothing holds). Sean's judged Brahms p3 s1 st3 bass clef is one: found, never applied, no red mark, 44 marks after it written in tenor.
3. **A clef nobody boxed and nothing found from ink**: Sean's judged tenor (Brahms p3 s0 st12; 3 marks after it) and bass (p11 s1 st3; 13 marks after it), carried wrongly and unmarked.
The key signature and time signature at a system start are not where it goes wrong: the one verified miss is a key change printed at a line's end (below), and the time signature is never written on these pages (0 `<time>`), only marked unread.

**Process lesson.** (a) A reader's hit rate on the header (317 of 317) says nothing about the clefs that matter: the pipeline has two shapes for a clef, a header (one per staff per system, read and written) and a change, whose reading is good but which has no place to be WRITTEN inside a bar. A count must follow a mark from reader to file, not stop at the claim. (b) 39 unclaimed detector clef boxes past the header look like a reading gap; a 10-box sample look found 0 clefs (stem ends, slur ends, note bits). A detector box is where to look, not a clef. (c) 21 of 22 detector time-signature boxes in a header sit inside the staff's own key-signature claim, and the two looked at are key flats: a class name is a hint, the ink says what it is. (d) `stage4_count.py` `HEADER_CLS` takes `keyboardPedalUp/Down/Ped` for a key (`cls.startswith("key")`); this script uses the three key classes only. `export.py` 9986 has the same prefix test (not checked).

### 2. Who says it is right

Only Sean's four judged clefs on these pages, and the print. `data/hand-truth/pages/` holds Brahms Breitkopf p0 only (none of the 13 pages). No judged meter or key tile maps to these pages (the judged index carries no position for them). Everything else is "no truth": 313 of 317 starts for the clef, all 317 for key and meter. A written-versus-read disagreement or a red mark is counted as that and never called right or wrong; "look" below is OURS (the crop), not Sean's.

| Sean's judged clef | written | verdict |
|---|---|---|
| Brahms p3 s1 st3, bass clef before the first barline (12-01, x~1896) | stays C4 (tenor) for 9 bars, 44 marks after it; no red mark | WRONG, silent |
| Brahms p3 s1 st12, bass clef (12-01, x 2512-2589) | read and written, from the start of its bar: 3 heads left of it are printed tenor, written bass | clef right, 3 marks wrong |
| Brahms p3 s0 st12, part of a tenor clef (11-30) | F4 throughout; 3 marks after it; no mark | WRONG, silent |
| Brahms p11 s1 st3, part of a bass clef (11-30) | header C4 throughout; 13 marks after it; no mark | WRONG, silent |

3 of Sean's 4 judged mid-line clefs are wrong in the file, all silently (CLAUDE §4: nothing uncertain unmarked). Brahms p10 staff 10/1/3 and p19 are his too but have no saved slice (not counted).

### 3. Counts by plate, mark and cause kind (`stage4c/count_summary.txt`)

**Clef at a system start** (317): read 317; written differs from its own read 2 (Brahms p3 s0 st3, p5 s1 st3: both a change inside bar 1, kind 1; crops 05, 06). Litolff 0.

**Clef changes** (27 claims: 23 READ by the page reader, 4 detector-only NARROWED):

| kind | Brahms | Litolff | the look |
|---|---|---|---|
| read, written from the bar's own start, marks left of the clef under the wrong clef (kind 1) | 14 bars (11 mid-bar, 3 at a barline), 51 marks | 3 bars (at a barline), 5 marks | crops 01, 02, 05, 06 confirm |
| read, written from the next bar (correct for a clef at a barline) | 0 | 3 | crops 07, 08 correct |
| read at a bar's start, written at it | 0 | 3 | not looked at |
| found (detector box, claim NARROWED), ink held by nothing, not written (kind 2) | 2 clefs (p3 s1 st3, two boxes; p2 s1 st12) | 1 (p13 s0 st10) | 01 and 10 are real bass clefs; 09 cannot be told, looks like a flat beside a barline |
| never boxed, never found (kind 3) | 2 (Sean's p3 s0 st12, p11 s1 st3) | not known | crops 03, 04 |
| the file's own `clef?` marks | 7 bars (p2 s1 st12 cells 4-8; p3 s0 st3 cells 9-10) | 0 | marked, not silent |

Not found by this count (no truth): clefs nobody boxed and nobody judged. The detector's clef-class boxes past the header that no claim holds: 39 with their ink held by nothing (Brahms 11, Litolff 28), 5 on a barline's ink; 10 of the 39 were looked at (Litolff p13, Brahms p8; `sample_look_unclaimed_clef_boxes.png`): 0 clefs. The other 29 were not looked at.

**Key signature.** System starts 317; the file writes a key for 309. Written key against the key object's own read count: differs on 11 (Brahms 6, Litolff 5). Written sign opposite to the detector's accidental class: 2 (Brahms p11 st2, both systems). A key written on a staff where nothing was read (from the part key): 19 (Brahms 16, Litolff 3), no truth. Nothing written: 8, all with no accidental found in the header (crop 14: none printed, consistent). Looks: crop 12 (Brahms p11 s0 st2) shows ONE flat printed and 4 sharps written, wrong; crop 13 (Litolff p2 s0 st9) is too shattered to count, cannot tell. **Mid-staff key change, past the header:** 79 detector key boxes (Brahms 66, Litolff 13), none read, 78 with their ink held by nothing. By the page rule (a change is on every staff at one bar) ONE cluster is a change: Brahms p11 system 2, bar 11, 58 boxes (keySharp, keyFlat, keyNatural) on 11 of 14 staves, claimed only by the detector's NARROWED `detector_key_run`, written key = the header's carried key on all 11 (crop 11: a printed key change, unread; kind 2). The other 21 groups are one box on one staff. Sean's p10 key change (B natural) is off these pages.

**Time signature.** 0 `<time>` in 13 files (317 of 317 starts); the file writes the red `meter?` 26 times (2 per page, not per staff), so the loss is marked. Header: 22 detector time-signature boxes (Brahms 14, Litolff 8), 21 inside the staff's own key claim; the two looked at (crops 15, 16) are key flats. Past the header: 198 boxes; the largest group on one system is 3 of 14 staves (the page rule wants most staves), so 0 meter changes printed that the detector saw; 181 sit on another mark's ink. Truth: none. "Meter wrong" is 0 with no truth; "meter unread" is every start, marked; whether these mid-movement pages print a time signature at all is not settled.

### 4. How much would "read what is left" (barline claims first) fix

- Of the 3 judged wrong clefs: 0 shown, 1 possible. The p3 s1 st3 bass clef stands about 6 px from the barline with 4% of its ink the barline's (crop 01), exactly the geometry of p3 s1 st12, which IS read (crop 02); why st3 is not is untraced (the clef verdicts are not in the saved slices), and 2.376 r2 is the lane. The p3 s0 st12 tenor clef is fused with a notehead, not a barline (crop 03); the p11 bass clef stands apart (crop 04).
- Of kind 1 (17 bars written from the bar's start): 0. It is an EXPORT placement fault, not an ink fault.
- Of the detector-only clefs and the key change (kind 2): 0 by itself; the claims exist and are NARROWED, and the key change stands apart from any barline.
- The case it exists for, Sean's nine p10 tiles (bass clef fused with the double bar, template 0.18 against the 0.5 cut), is on p10, which has no saved slice: not counted here.
So on these 13 pages every wrong clef found is a placement fault or a plain reading miss; "read what is left" is shown to fix none and may fix one. What would fix them: write a clef change where it stands (EXPORT, 17 bars, 56 marks), and apply a clef the detector found (2.376's three judged cases).

### 5. Prior work (read and cited)

ROADMAP 2.324 (page-wide clef reader, ON, old clef readers retired; this count finds it reads 317 of 317 headers and 23 of 27 changes); 2.251 (`benchmarks/clef-change-2026-11`: "nowhere to put a clef change", found again here at the EXPORT end: the bar is the unit); 2.376 and its r2 (branch `origin/lane-2.376-r2`, not changed and not read for code: the barline mask is the whole rule, the clef read from what is left; its target is p10 and p25, and Sean's p3 answers of 12-01); 2.371 part 1 (a head on another mark's ink is refused, ON: why stage 4 found few false notes on header ink); the key rows 2.183 and 2.187 (key signature as one area claim, read once per system, ON) with `benchmarks/key-header-2026-11` and `key-object-counts-flats-2026-11`; the meter rows 2.348 (`meter?` marks a system whose meter was never decided; matches the 26 marks here) and `benchmarks/omr-meter-object-2026-10`. Page facts §2: only a clef stands before the key accidentals; flats and sharps come in the fixed order; a key or meter change is printed at one bar on every staff and HOLDS until the printed return (the rule that picked the p11 cluster and ruled out the 3-of-14 meter groups). Readers named from `flow_map --mark clef|key|meter`: `gather_clef_pagewide`, `gather_clef_slot_claim`, `_gather_clef_header_by_ink` 16206, `gather_key_object` 15660, `gather_key_signature_claim` 15558, `gather_meter_object` 15076, `_gather_meter_glyphs` 14010.

### 6. NOT VERIFIED

- 13 pages of one default-order run (the 20261127-night gather, written in the manager's worktree, not re-made on this tree); Brahms p10 and p19 have no slice. The saved slices hold note-side verdicts only: no clef, key or meter verdict is in them, so NO refusal reason word or margin for a header mark could be read. That was asked for and is not available; the only trace of a refusal is the claim's standing (NARROWED) and "ink held by nothing".
- GUESSED (blue) header marks cannot be counted: the file carries colour only on the words `clef?` and `meter?`, never on a `<clef>`, `<key>` or `<time>`.
- The part-to-staff map is checked against the note keys; the 19 keys written without a read (transposing staves, from the part key) are not judged.
- "Marks left of the clef" is by detector-box centre against the claim's x; it counts rests and notes together and does not say how many change pitch.
- 29 of 39 unclaimed clef boxes were not looked at. The p11 cluster, crop 12's one flat and every crop call are this lane's look, not Sean's; crops 09 and 13 cannot be told; crops 13 and 14 draw no box (the detector found none in the header).
- Whether these pages print a time signature anywhere is not established; the whole-movement meter carry is not in a one-page run.
- Sean's Brahms p10 key change (B natural, tiles 3 and 13) is off these pages; the same shape (detector key boxes read by nothing, written key carried) is the p11 cluster here.

### 7. For the manager

No tile is owed: crops 01, 02, 05, 06 and Sean's 12-01 answers settle kind 1. The one convention to put in a musician's words before it is a page fact: "when a clef is printed in the middle of a bar, the notes to its left stay in the old clef" (page-facts §2 says a change holds from where it is printed; the exporter writes it per bar).
## Stage 4c (2026-12-01): a clef, a key signature and a time signature hold their own ink, and the readers after them read what is left

Branch `lane-2.378-s4c` (from origin/main 3197baf8f). PATH: STAGED GATHER (`header_ink.py`, new; hook lines in `gather.gather()` and in `gather_meter_object` / `gather_key_signature_claim` / `gather_key_object`) and one ADJUDICATE read (`stroke_owner._header_ink_claims`). ONE flag, `OMR_HEADER_OWN_INK`, default OFF; OFF files nothing and every reader gets the same raster object it had. Nothing lands. Files: `tools/omr/staged/header_ink.py`, `tools/omr/tests/test_header_ink_2_378_s4c.py` (+ `data_header_ink_2_378_s4c.npz`, real pixels), `benchmarks/claim-order-2026-12/stage4c_fixtures.py`, `stage4c_owner_diff.py`, `stage4c_look.py`, and the replays' own reports in `stage4c_lane/`.

**Cause and process lesson.** A header claim is a RECTANGLE; the settle gives a CELL stroke to it when the stroke's centre is inside (`stroke_owner._areas`), and the cell map fuses what the page map keeps apart. Brahms p7 `glyph/7/0/3/1/9` (stage-4 crop 06, our look: a real eighth rest touching the tail of a bass clef): the page map has the rest as its own two strokes (992, 1009) outside the clef's rectangle, the clef as stroke 1020. **Measured, and not what the design expected:** on that page the written file and every page stroke's owner are identical with the flag ON (the page ledger, 2.284, already settles per PAGE stroke, and a fused cell piece does not join a page stroke below 0.8 share), so the rest was already safe. The concept (own ink by page stroke, ink share, not centre) is built and controlled on that crop; its value is downstream. What the replay DID find is a second cause, one stage later: **a reader that comes after a mark must be given what the mark left, and the mark's rectangle is not it.** Litolff p2 staff 0: the key object counted a piece of the CLEF's own ink at the clef's right edge (x 407, `extra_pieces`) as a third key slot. With the clef's ink set aside the key reader sees two slots, not three, and the key is filled from the part key, GUESSED (blue). The first version of the naming also showed that a rectangle is not a shape in the other direction: the clef rectangle held 60% of a staff line's own level remnant (stroke 122, 5 spaces long, both ends on the bottom line) and named it; set aside, it erased the line from the key reader's raster. Lessons: (a) before building a rule on "the rectangle held another mark's ink", measure the verdict where it is made (here the page ledger had already fixed it); (b) a mark's ink is only "set aside for the next reader" once the staff line is excluded from it (Sean 2026-11-10: the line is one continuous line, never claimed twice).

**Prior work (read).** 2.269 (page-wide claims name page strokes: its rule "wholly inside the rectangle" would have named nothing for the p7 clef, whose tail reaches 3 px past the rectangle; this lane uses the register's own half-the-ink-inside cut, measured on the stroke's mask); 2.324 (the page-wide clef reader, untouched: one hook line in `gather()`, none in `gather_clef_pagewide`); 2.371 part 1 / r2 (a head on another mark's ink is refused; the neighbour-staff clef strokes; kept separate); 2.253 (an earlier claim inherits box-size errors: the reason to name strokes, not boxes); 2.183 / 2.243 key-run tiles (the key claim's window and its `named` heads, untouched); page-facts (only a clef stands before the key accidentals; flat/sharp order; a change is printed on every staff at one bar: none of it moved); `flow_map --mark clef|key|meter` (every consumer of these rows still reads the rectangle row, which stays as "where it looked"). Sean 2026-11-10 (staff line) and 2026-12-01 (overlap is the later mark's; slur crossings are both marks', stage 5) are the rulings the code follows.

**What it does.** (1) NAMING: after each header reader (`gather_meter_object`, `gather_clef_pagewide`, `gather_claimed_register`, `gather_key_signature_claim`, `gather_key_object`, `gather_clef_slot_claim`), `header_ink.after` files, for each READ area row it just filed, one companion row (`unit: page_ink`, `source: header_ink`, `replaces` = the rectangle row) naming the page strokes holding at least half their own ink inside the rectangle, never a staff line's remnant (`is_line_remnant`), never a stroke an earlier OTHER header owner named (`held_by`), with the near misses (`refused_near`) and the labelled overlap as a list (`overlap`, from `page_ledger.piece_ink`; staff lines and the barline stay whole, never a second owner). `stroke_owner._areas` reads the companion INSTEAD of the rectangle through the ledger's own link rule (the cell strokes linked to the named page strokes), keeping the rectangle row's key so the claim stands where it stood among the tier-0 claimants; where the companion names nothing the rectangle stands. (2) READING WHAT IS LEFT: `what_is_left` hands the key claim, the key object and the meter object the page raster with the barline's labelled ink set white except what the pieces standing against the rule are given back, and (key readers only) the ink of the clef and the header column set white, in each staff's header band (cell 0); one page map, no page scan. (3) `claim_order.Claimant.unit_with` says, for the six header claimants, that the unit becomes "ink" under this flag (printed by `claim_order list`; `wiring --check` asks the flag to be OFF by default).

**What changed in the written file, per page (the replay's own report, `stage4c_lane/replay_*.txt`: arm `env` against `saved`; judged marks and claim tiles from the same report).** The control arm (`reread`, flag OFF through the changed code) is byte-identical to the saved file with every header pair equal on all six pages.

| page | written file | page strokes whose owner changed (`stage4c_owner_diff`) | Sean's judged marks right->wrong | claim tiles right->wrong |
|---|---|---|---|---|
| Brahms p3 | nothing | 2: column -> unclaimed (a level stroke 27% inside a column rectangle; a curve 41% / 54% across two) | 0 of 4 | none on page |
| Brahms p7 | nothing | none | 0 of 5 | none on page |
| Brahms p8 | nothing | 2: column -> unclaimed | 0 of 4 | none on page |
| Brahms p11 | nothing | 1: column -> unclaimed | 0 of 8 | none on page |
| Litolff p2 | **blue marks +7** (staff 0, bars 2 and 5: notes now `fill_part_key` guessed) | column -> word 1, unclaimed -> key 1 | 0 of 48 | 0 of 40 |
| Litolff p10 | nothing | column -> word 1 | 0 of 34 | 0 of 14 |

Companion rows filed: 77-97 a page (the header rows re-read minus the saved: Brahms p3 97, p7 82, p8 80, p11 96; Litolff p2 77, p10 77). The header owners hold the same number of strokes in both arms on p7 and within one or two column strokes elsewhere (`owner_diff_*.txt`). Written `<key>` and `<time>` counts are identical in both arms on every page. **Litolff p2's +7 is a change, not a verdict (only judged marks and labelled pages give a verdict; none covers it):** the cause is the false third key slot above; the written key is the same, it is now marked guessed where it had read as complete. The header there is shattered (`stage4c_lane/litolff_p2_staff0_header_x330-520_y370-500_scale5.png`, our look: the clef's lower body runs into the key window), so which count is right is not settled by us: a tile for Sean if he wants one.

**What the key and time-signature readers see differently.** KEY: with the clef's ink and the barline's labelled ink set aside, the key object's `boxes_inside` ink shares fall (Litolff p2 staff 0 box 0: 4,349 px -> 1,878) and its slot count can change (3 own slots -> 2 plus 1 placed there). On Brahms the key rows differ in their measurements only and no written mark moves. TIME SIGNATURE: nothing (see the contradiction below). **Manager's questions.** (1) Detector time-signature boxes in a staff header (cell 0), by ink (`stage4c_look.py`): on the six replay pages 13 boxes, of which 6 hold ONLY ink the key claim names (Brahms p3 1, p7 1; Litolff p2 2, p10 2), the other 7 hold none of it or no stroke at all (a box of 0 strokes is a sliver on a line); `gather_meter_object` filed no `meter` claim on any of these staves in either arm. The two crops (Brahms p15 s0 st0, Litolff p2 s1 st0) were not re-run; Litolff p2's two boxes on staves 0/0 and 1/10 are key ink. The meter reader cannot "read what the key leaves" as asked: see below. (2) `<time>` stays 0 and the red `meter?` stays 2 a page on all six pages. (3) Brahms p11 staff 0/2: the key claim and the key object name exactly one flat (strokes 588 vertical, 593 horizontal, 627 blob; detector `keyFlat` box x 794-822), no sharp; the written file is byte-identical, so the 4 sharps written there are unchanged: that is the key COUNT read, not the claim (not touched, as asked). (4) Out of scope, not built.

**Contradictions between this brief and the tree.** (a) The tree reads the time signature BEFORE the clef and the key (`CLAIM_ORDER`: `meter_object` is 5th, the clef 6th, `key_object` 9th, which takes the meter's left edge to bound its window), so the time signature cannot be read from what the key leaves; under the flag it gets the barline's labels set aside only (`SET_ASIDE["gather_meter_object"]` is empty). Reading it after the key means moving it behind `key_object` and giving the key a window bound from the clef alone: a reorder, not done. (b) Staff-line labels are NOT erased from the raster these readers get: they measure the line's own thickness on it and remove bare lines themselves (`meter_object._ink_without_bare_lines`); erasing them breaks that, and the first run showed what a staff-line remnant set white does. (c) `ACCEPTED_GAPS` is unchanged: `clef_asks_what_is_not_filed_yet` is derived from the AST of `gather_clef_pagewide`'s `owned` list, which this lane may not edit; `clef_reads_barline_ink` and `meter_box_beats_barline_by_key_string` belong to 2.376 and stage 4b; `slur_trace_before_header_marks_and_words` waits for stage 5. The list's `unit` stays what the default does; `unit_with` carries what the flag changes. `wiring --check`: 0 unaccounted, 0 stale (the new detail keys `overlap`, `refused_near`, `twins` are on `KNOWN_GAPS` with reasons: nothing reads them yet). (d) `keyboardPedal`: this lane selects no detector box by a `key` prefix; the existing `startswith(("key", "accidental"))` tests in `gather_key_object` were left as they are.

**Controls (real pixels, seen to fail first; `test_header_ink_2_378_s4c.py`, 18 tests, about 1 s).** Crop 06 (Brahms p7): the clef names stroke 1020 and not the rest's 992 / 1009; FAILS when the clef rectangle is drawn 40 px wider (the rest is then named) and under a box-overlap naming rule (planted, scratch script). Brahms p3 staff 0 key claim: names exactly the three flats' seven strokes and nothing of the first bar; FAILS with a rectangle 120 px too wide and under the box-overlap rule. Litolff p2 staff 0: the clef does not name the staff line's remnant (stroke 122); FAILS with `is_line_remnant` patched out (the first version). Litolff p2 crop 04 (a real head against a barline): `left_in_window` sets the barline's labelled ink white and every pixel of the head's own ink stays; FAILS when the mark's rectangle is blanked instead. The settle half is tested on rows and links (the cell stroke linked to a named page stroke is the header mark's, the fused piece and the neighbouring rest are not; no companion = the rectangle stands). Flag OFF: `after` files nothing and `what_is_left` returns the same object (tested); the `reread` replay arm, which runs the changed code with the flag off, is byte-identical on six pages.

**NOT VERIFIED.** A whole movement; a gather (the `gather()` hook lines run only under the flag and were not executed: the replay calls the same functions through `run_pass`; OFF identity rests on the replay control and the small edits, not on a gather); Brahms p10 and p19 (no slice); whether Litolff p2's 3-versus-2 key slots is the print (a shattered header); the overlap list is empty on all fixtures (no staff-line or barline run was ever given back to a header mark on these pages: the code runs, the case is not shown); `claim_readout ink` does not read `overlap` yet (stage 4b's design); `claimed_by` (the consult) still reads each rectangle row's `boxes_inside`, so a head standing in a rectangle is still refused by its rectangle share (an ADJUDICATE change, not made); a third publisher; seconds (shared machine). Two page strokes per Brahms page go from the column to nobody: strokes less than half inside any column rectangle that the cell rule gave to the column by centre; not judged, no written change.

## Stage 4e (2026-12-02): the header is read in the order it is printed -- clef, key signature, time signature

Branch `lane-2.378-s4e` (from `lane-2.378-s4c` 48e5a9200; not on main). PATH: STAGED GATHER. Flag: the existing `OMR_HEADER_OWN_INK` (default OFF; OFF runs the old order, the replay's `reread` control is byte-identical on all seven pages). Nothing lands.

**Cause and process lesson.** Stage 4c found that "each mark is read from what the marks before it leave" could not hold for the time signature: `gather_meter_object` ran BEFORE the clef and the key, and the key object took the meter's left edge as its window's right bound, so the key depended on a mark that on the page stands after it. Traced: the only consumer of the meter-before-key order in GATHER is `gather_key_object` (`meter_left`); the page-wide clef reader `gather_clef_pagewide` also reads READ meter rows into its "already held" list (the accepted gap `clef_asks_what_is_not_filed_yet`; its body is untouched, its input changes under the flag). Lesson: **an order that is written down only as call order hides who asked whom; the question "who reads this mark's edge" found the dependency in one grep, and a position test I built to end the key run "by the fixed order" was wrong on real flats** (below): a number that ends a run needs both sides on real marks before it is built, not after.

**What it does (flag ON).** `gather.gather()` reads the clef, the register, the key claim, the key object, the clef slot, then the time signature (`if _own_order:` branch; the OFF branch is the old call, once). The key object ignores meter rows (its window is the clef edge plus `WINDOW_REACH_SPACES`; it ends where its own run ends: the gap to the next piece and the flats' fixed-order stem chain, 2.302). The meter object reads the raster with barline, clef, column and key ink set aside (`header_ink.SET_ASIDE["gather_meter_object"]`). `claim_order.HEADER_ORDER_WITH` states this order, `claim_order list` prints it, `check` derives the flag-ON call sequence from the AST (`a2:order_with`, `a2:asks_with:*`); the default list still describes today and the settle's rank is untouched by the flag.

**Tried and dropped: ending the key run by position in the fixed order.** `end_run_by_order` (j-th piece must stand where the j-th accidental stands, `POS_TOL_STEPS` 0.5). Measured on Brahms p3, flag-free, 28 staves with a run: it cut real flats on 4 (e.g. staff 0/10 treble: A-flat measured 0.56 steps off; staff 0/4 bass: a flat measured 3 steps off because the step measure picked up the neighbouring piece). Removed, not wired. The run's end therefore rests on existing, measured mechanisms; the real-pixel control shows both stop (gap, stems).

**Controls (real pixels, `test_header_ink_2_378_s4e.py`, 13 tests, each seen failing).** Brahms p3 staff 0: the key run, no meter edge given, is the three flats and not the printed C (3.3 spaces past the last flat); fails when a detector box sits on the C, the gap is widened to 4 spaces AND the stem chain is off (the gap alone still stops at three). The C keeps all of its ink when the key's ink is set aside; fails when the key rectangle is drawn over it. Brahms p3 staff 13: a detector `timeSig1` box standing on a flat holds 645 ink px before and 37 after the key is set aside; fails when the key is not named. Order tests on the code with planted faults (meter listed first; key asking the meter; replay order).

**What changed in the written file, per page (replay `env` against `saved`; reports in `stage4e_lane/`).** Same result as stage 4c on every page:

| page | written file | Sean's judged marks right->wrong | claim tiles right->wrong |
|---|---|---|---|
| Brahms p3 | nothing | 0 of 4 | none on page |
| Brahms p7 | nothing | 0 of 5 | none |
| Brahms p8 | nothing | 0 of 4 | none |
| Brahms p11 | nothing | 0 of 8 | none |
| Brahms p15 | nothing (bytes differ, by-place diff empty) | 0 of 7 | none |
| Litolff p2 | blue marks +7 (the same +7 as stage 4c: false third key slot from the clef's ink) | 0 of 48 | 0 of 40 |
| Litolff p10 | nothing | 0 of 34 | 0 of 14 |

Page strokes that really changed owner (not renumbering) are 1-2 column strokes to unclaimed or word per page, as in 4c. The clef rows still differ (companion naming), but no written clef moved, so the clef reader losing the meter rows it used to hold changed nothing visible on these pages.

**NOT VERIFIED.** A numeric time signature (or a C) standing within two spaces of a SHORT key: no such case in the saved slices, so what ends the run there is unshown. The meter object filed no claim on any page in either arm (the single-staff `find` reports "no pair" on the set-aside raster and on the raw one, so "no time signature from key ink" is shown as ink left in the box, not as a reader result). Any gather (the `gather()` hook lines run only under the flag; the replay calls the same functions in the same order). Whether the settle should rank the meter after the key under the flag (the rank is the default list's). Brahms p10 / p19 (no slice). Third publisher.
