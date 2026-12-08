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

## Stage 6 design (2026-12-02): every reader on the one page map, in the order a musician reads

Branch `lane-2.378-s6-design` (from origin/main cc03c9cca). PATH: STAGED (GATHER and the ADJUDICATE settle; the readers shared with LEGACY -- staff detector, measure extractor -- are named as shared). A DESIGN and a COUNT: no pipeline code, no page run, no gather, no test suite, no machine lock. Added: `stage6_count.py` (reads saved files only, 4 s) and its output `stage6/count.json`, `stage6/count_summary.txt`. Read for it: CLAUDE.md, ROADMAP 2.378, this file to Stage 4b, "Stage 4c count" (`origin/lane-2.378-s4c-count`), "Stage 4c" (`origin/lane-2.378-s4c`), `claim_order list`, `flow_map --mark dot|flag|tremolo`, the plan of 2026-10-28 (sections 2, 3, 9, 10), page-facts, DECISIONS. Lanes 2.378-s4e (clef -> key -> time signature) and 2.378-s5 (a word claims its letters' ink) are in flight and were not read (no branch on origin).

### 1. For Sean (plain words)

Why moving readers around changed almost nothing so far: most of the time two of our readers that "meet" on the same bit of ink are reading the SAME mark twice -- the detector's box around a notehead and our own notehead reader, the detector's box around a slur and our slur tracer, the detector's box on a "p" and our word reader. About a third of all the ink on a page is like that. They agree, so swapping them changes nothing. The places where two DIFFERENT marks fight over ink are fewer (less than a tenth of the ink), and nearly all of the real fights are between two detector boxes -- a slur's box lying over noteheads, a rest's box and a dot's box on the same blob. None of our trial moves touched those.

So the plan has three parts.

First, every reader gets the same page, cut into pieces of ink once, plus one running list of "what is already held, and by whom". A reader looks only at what is left. Staff lines and barlines stay visible to everyone, as you asked, and a crossing you said belongs to both (a slur over a stem, a slash through a stem) is kept as both.

Second, each kind of mark gets ONE reader that takes its ink. The detector's box becomes "where to look", not a second owner.

Third, the readers go in the order you would read the page: staff lines and barlines; the bracket at the left edge; the clef; the key signature; the time signature; words and dynamics outside the staves; hairpins; slurs and ties; tremolo slashes; the sharps the detector missed; whole-bar rests; noteheads; words inside the staves; then sharps, rests and dots; then stems, beams and flags; and whatever is left is counted, never thrown away.

Things you have already settled are kept: noteheads before the sharps beside them, brackets early, hairpins before slurs, words claim early, the overlap with a barline belongs to the mark that runs into it.

Each step is built switched off, proven on marks you have already judged, and lands on its own. Nothing re-reads the whole page for each symbol.

One thing I could not settle from your answers: after the noteheads, should the stems and beams come next, or the sharps, rests and dots? (Question 1 below.)

### 2. The cause, and the process lesson

**Cause (measured, `stage6/count_summary.txt`; 16 Brahms and 14 Litolff saved pages, the manager's default-order settle dumps, every page stroke weighted by its own ink).** Where two or more claimants stand on one page stroke:
- ONE mark read twice (a detector box and our reader of the same mark; or the key claim, key object and the detector's accidental box on one key accidental): Brahms 16,863 strokes, 32% of all page-stroke ink; Litolff 11,071, 25%. Contested: 30 and 6 strokes.
- TWO DIFFERENT marks: Brahms 5,243 strokes, 9.4% of ink; Litolff 2,560, 5.7%. Contested: 484 and 530 strokes -- about 87% and 88% of every contested stroke on the pages.
- Of the different-mark meetings, by what kind of claims meet: only detector boxes 2,691 / 911 strokes, contested 395 / 374; a named-ink claim against a detector box 1,751 / 907, contested 56 / 117; a rectangle among them 798 / 741, contested 33 / 39; **only named-ink claims: 3 / 1 strokes, contested 0.**

So: readers that already claim by their own ink almost never meet another such reader; the bench moves tried in stages 3-4 (barline, hairpin, word, header against the slur trace) were among claimants that either read the same mark or rarely meet, and the real contention sits inside the per-cell detector-box families that no move touched. That is why 118 of 120 bench runs changed nothing.

**Process lesson.** A claim order is only testable among claimants that (a) read different marks and (b) actually meet on ink. Before a move goes on the bench, count where the two meet; a move between two readers of one mark is not an order question but a "which reader is the reader of record" question. Second lesson: "read what is left" has nothing to work on until a reader's input is the ledger, not the raw page or its own box -- so the infrastructure (one ledger at GATHER, one driver that runs the claim halves in the list's order) comes before any reorder, and every reorder after it is a data edit.

**Where the page's ink sits today** (held = decided or merged at the page settle; share of all page-stroke ink; Brahms / Litolff):
- held through a detector box chosen at the settle: 41% / 35% (head 25% / 23%, accidental 5% / 3%, rest 5% / 4%, dot and articulation 2% / 1%, whole rest 2% / 4%, dynamic box 1% / 1%, slur box 1% / 0.3%);
- held through ink a reader named at GATHER: 13% / 7% (slur trace 10% / 5%, hairpin 3% / 0%, page heads 0.2% / 1%);
- held through a rectangle filed at GATHER: 12% / 14% (clef 5% / 7%, the header column 3% / 2%, words 2% / 3%, key 2% / 2%, barline 0.3% / 0.5% -- underweighted: the carved rule is one page stroke with no fill in its row);
- refused 9% / 15%; contested 0.4% / 0.8%;
- unclaimed 23% / 27%, of which upright strokes 15% / 20% and level strokes 6% / 3%: mostly the stems and beams, which take only what nobody claimed, per cell, at DURATION (they never appear in the page settle). Unclaimed here is NOT "unread".

### 3. The thirty claimants: what each reads, claims, needs set aside, sees through, shares, and the smallest change

All STAGED (the staff detector and `measure_extractor.detect_barlines` are readers shared with LEGACY; nothing below touches LEGACY). "Reads" uses A.1's keys: `page` raw page raster, `cell` erased cell raster, `pmap` page stroke map, `box` detector boxes, `rows` record rows, `OCR`. "Claims" is what reaches the settle: `rect` (a stroke whose centre / whole extent is inside), `box` (the detector box covers half the stroke + shape test), `ink` (named strokes). Line numbers on main cc03c9cca. **Mark** = the musical mark it reads (two claimants of one mark are witness pairs, section 2).

| # | claimant (mark) | reads / claims today | helped by having set aside | sees through | shares (Sean "both") | smallest change to put it on the map |
|---|---|---|---|---|---|---|
| 1 | `meter_box` (time sig.) | box (cell raster) / box at settle, ranks first by key string | barline (Brahms tile 17, page stroke 4151); key (4c: 6 of 13 header time-sig boxes hold only key ink) | staff lines | -- | NOT a claimant: a witness of `meter_object` ("where to look"). Drop its candidate in `adjudicators/stroke_owner._claims` once 4b names barline ink; deletes `meter_box_beats_barline_by_key_string` |
| 2 | `barline` | page (`barline_x_on_staff`), `gather_barline_claim` gather.py:368 / rect +-0.45 sp per cell | nothing (first) | staff lines | slur, letter (both); a clef / sharp / head running into it: the overlap is THAT mark's (12-01) | stage 4 lane 4b (designed): named page strokes + `StructureLayer` label, `see_through` |
| 3 | `arc` (slur/tie) | cell + pmap seeded by detector arc boxes, `arcs_system.gather_system_arcs` arcs_system.py:770, ERASES its ink from `cell.image_no_staff`; claim `gather_arc_claim` gather.py:15249 / ink | hairpin (2.377), header marks, words (tile 20 is the page reader's case), barline labels | staff lines, barline | stem, barline, letter (both) | one reader of record with #22 (section 4 lane 6g); until then: take the ledger's left-view and file a `shared` crossing list. Fence: 2.377 (`arc_claim`, `hairpin_reach`), 2.369 (`page_arc_bind`, `ownership`) |
| 4 | `hairpin` | page minus point boxes + wedge boxes, `gather_wedge_boxes` gather.py:4967; claim `gather_hairpin_claim` :15398 / cell ink, no page strokes | dynamic letters at its point, barline | staff lines, barline | a tie touching its point binds nothing (12-01) | name page strokes in `gather_hairpin_claim`; move before #3 = 2.377 (not ours) |
| 5 | `meter_object` (time sig.) | page + OCR rows + boxes, `gather_meter_object` :15076 / rect; filed nothing on the replayed pages | barline labels, clef, key (digits) | staff lines, barline | -- | split FIND (`meter_object.find_column` meter_object.py:267, the column on every staff) from READ (digits) so the read can follow the key; 4c names its ink (`OMR_HEADER_OWN_INK`, OFF) |
| 6 | `clef` | raw page, `gather_clef_pagewide` :15895 / rect + cell ink | barline (2.376), bracket | staff lines, barline | overlap with a barline is the clef's | 2.376 r2 (`barline_ink`) + 4c; its `owned` list asks only what is filed before it |
| 7 | `column` (header column) | page + smap, `gather_claimed_register` :15484 / rect | bracket (bracket x column 101 Brahms strokes, column holds 100), clef, key, meter | -- | -- | stops being a claimant once 2, 6, 8-10, 12 name their ink: it becomes "where the header is"; what it alone still holds is counted |
| 8 | `key_claim` (key) | page, `gather_key_signature_claim` :15558 / rect | clef (4c: Litolff p2 false third slot), barline, meter edge (window stop) | staff lines, barline | -- | witness of #9 (same mark: 1,607 / 961 strokes together); 4c names ink |
| 9 | `key_object` (key) | page, `gather_key_object` :15660 (`key_object.find_object` key_object.py:401) / rect | clef right edge (start), time-sig column left edge (stop), barline | staff lines, barline | -- | reader of record for the key; 4c names ink; 2.380's `gather_key_change` (mid-staff key) is not ours |
| 10 | `clef_slot` (clef) | page + smap, `gather_clef_slot_claim` :15802 / rect | key | staff lines | -- | the clef's second reader (fallback); 4c names ink |
| 11 | `word` (letters) | page minus EVERY box + OCR (`gather_direction_words` :17223 "hard edge: last", `gather_margin_labels` :16854, `gather_dynamic_letters` :4540, `gather_printed_bar_numbers` :14561); claim `gather_page_claims` :16284 / rect = the OCR box (runs over music: Litolff p4 "Fag.", p8 "sempre A") | barline, staff, header | staff lines, barline | slur crossing a letter (both) | stage 5 (in flight): letters claim their ink inside the OCR box. Then read from what structure left, NOT page minus every box (that dependency is what keeps words last) |
| 12 | `bracket` | page rule scan + detector box (`_left_edge_marks` gather.py:16808) / rect, `scope: system` | nothing (Sean 10-28: first) | staff lines | -- | name page strokes; rank above `column` and the clef (lane 6c) |
| 13 | `claim_names` (OFF) | pmap + rows, `page_claim_names.gather_page_claim_names` page_claim_names.py:182 / ink | -- | -- | -- | retire: a translator of rectangles to strokes; each claimant names its own (4b, 4c, 5). Keep as a check only |
| 14 | `page_rests` (rest) | pmap + rest boxes, `gather_page_claim_boxes` page_claim_names.py:628 / ink, **in no settle tier** (stage 1 NOT VERIFIED item 1; the four-ordinal latent) | arcs, words, header | staff lines | -- | the rests' reader of record: give it its rank in `adjudicators/stroke_owner._layer_claims` and read its ordinals as strokes, never as a rectangle (lane 6e) |
| 15 | `tremolo` | pmap, `page_tremolo.gather_page_tremolo` page_tremolo.py:284; asks boxes only / filed ink, settled as rect | stem candidates (needs, not set aside), barline | staff lines | stem (both, 11-23) | settle as ink and ask the ledger: 2.373 (`OMR_SLASH_OWNS_ITS_INK`) and 2.371 part 3 (`OMR_PAGE_CLAIM_TAKES_ITS_STROKES`), both OFF, not ours |
| 16 | `accidental_ink` | pmap, `page_accidental_ink.gather_page_accidental_ink` page_accidental_ink.py:904 / filed ink, settled as rect | rests, tremolo, header (already asks) | staff lines, barline (the overlap is the sharp's) | -- | settle as ink (2.371 part 3, OFF); must stay before the heads (bench, 12-01) |
| 17 | `whole_rest` | box or empty-bar blob / box, tier 1 | slur box overreach (arc box x whole rest 143 Brahms strokes), words | staff lines | -- | file named page strokes at GATHER from the box's ink LEFT (2.373 `page_ledger.box_page_ink`) (lane 6f) |
| 18 | `head_ledger` (notehead) | box (detector on the unerased cell) -> cell strokes at >= 0.5 share (`gather_glyph_strokes` :8410) / box, tier 2 | everything above (slashes, missed sharps, whole rests, clef, barline, words) | staff lines; ledger lines go with the head | slur end, tie end: contact, not ownership (plan 10-28 section 3) | witness of #19 (9,567 / 6,290 strokes together): the box is where the head reader looks |
| 19 | `page_heads` (notehead) | pmap + head boxes, `page_heads.gather_one_heads` page_heads.py:861; claim `file_one_claims` :821 / ink; asks only page-ink claims | everything above, by the ledger rather than page-ink rows only | staff lines | -- | reader of record for heads; `gather_one_heads` takes the GATHER ledger (lane 6f) |
| 20 | `page_stems` (OFF) | pmap, `page_stems.gather_page_stems` page_stems.py:892 / ink; asks | heads, slashes, rests, arcs | staff lines | slash (both) | already fit; replaces #28 when it lands |
| 21 | `page_beams` (OFF) | pmap, `page_beams.gather_page_beams` page_beams.py:284 / none; asks | stems, hairpins (Sean 11-29: a hairpin is never a flag) | staff lines | -- | already fit; replaces #29 |
| 22 | `page_arcs` (slur/tie) | pmap, `page_arcs.gather_page_arcs` page_arcs.py:1336 / files no claim; asks rects + hairpin, blanks by rectangle (`blank_mask` :903; Brahms arc tile 20) | words BY INK (tile 20), hairpin, header | staff lines, barline | stem, barline, letter (both) | reader of record for arcs (Sean 11-05: arcs read page level, never re-read); claims ink; the system trace and its erase retire after (lane 6g, after 2.369 and 2.377 land) |
| 23 | `accidental` | box / box, tier 3 | key (accidental x key 1,553 / 849 strokes: the key holds them), barline (Litolff p2 tile 9, natural on a barline) | staff lines | -- | box ink LEFT -> named strokes at GATHER, after heads (lane 6f) |
| 24 | `arc_hairpin_box` | box / box, tier 4 | -- | -- | -- | NOT a claimant: witness of #3/#22 (4,927 / 2,109 strokes the same slur). Its overreach onto heads (1,501 Brahms strokes, 109 contested) is the largest box-against-box fight |
| 25 | `dynamic_text_box` | box / box, tier 5 | -- | -- | -- | NOT a claimant: witness of the letters (#11; 2,272 / 2,182 strokes together), after stage 5 |
| 26 | `mark_dot_box` (dot/articulation) | box / box, tier 5 | heads, rests (Litolff dot x rest: 316 strokes, 239 contested), barline (repeat dots: Brahms too-narrow tiles 4, 7) | staff lines | -- | box ink LEFT -> named strokes, after rests; a repeat sign's dots go with the barline (2.376's mask) |
| 27 | `rest_box` | box / box, tier 6 | heads, accidentals | staff lines | -- | witness of #14 |
| 28-30 | `stem`, `beam`, `flag` (consumers) | cell stroke map, unowned strokes, at DURATION (`adjudicators/rhythm.py` `adjudicate_duration` :3806 via `_stems_connected_to_a_head` :592, `_beam_state` :352, `_attached_flags` :1026) / per-stroke mask | everything | staff lines | slash (both) | replaced by #20-21 on the ledger; flags: no page reader yet |

Not claimants and should stay so (they FIND, they do not claim): the detector and its rescues (gather.py 18004-18085, they mutate `detections`), the page stroke map (18096), the cell stroke map and box->strokes (18100-18105), the per-cell measurements (18129-18265), the per-cell header readers `gather_key_signature` :13548 and `gather_meter` :13863, repeat dots `gather_repeat_dots` :14879 (claims nothing; its dots belong to the barline's claim), voltas, bar numbers (they become `word`). Marks no reader reads at all (plan 10-28 section 10): octave lines, pedal marks, rehearsal letters in a box (Brahms too-narrow tile 22, size-rules "part of a P ... rehearsal mark"), trill lines -- their ink is unclaimed or taken by a box today.

### 4. The order Sean's principle gives

Rule, as a musician would say it: **read the marks you cannot mistake first; a mark that needs its own ink to be read right takes it; staff lines and barlines are seen first and stay whole for everyone; where two marks cross, the crossing is both marks' only where Sean said so; never take ink an earlier mark holds, and never read a mark from a box alone.** Each position below is one mark with one reader of record; a FIND step decides nothing.

1. **Staff lines** -- the page's frame; seen first, labelled, never an owner (11-10). Today: erased, not a claimant.
2. **Barlines** (with a double bar's second line and a repeat sign's dots) -- the straightest, tallest marks; labelled, the overlap is the later mark's (12-01). Today 2nd, behind the detector's time-signature box.
3. **Brackets and braces** -- the big line or curl at the left edge, "easy to see from the big picture" (10-28). Today 12th, after words; the header column holds their ink.
4. **Clef** -- the first sign inside each staff, read from what the barline left. Today 6th (reads the raw page).
5. **Time signature: where** (FIND) -- the column of figures at one x on every staff of the system; decides nothing, bounds the key's window. Today folded into 5th.
6. **Key signature** -- accidentals in the fixed order right after the clef, read once per system. Today 8th-9th, two claimants.
7. **Time signature: what** -- the figures read from what the clef and key left. Today 5th, before the clef (the s4e reorder, in flight).
8. **Clef where none was read** -- the fallback, marked GUESSED. Today 10th.
9. **Words, dynamics and numbers outside the staves** (tempo, expression, instrument names, bar numbers, rehearsal letters) -- whole words cannot be mistaken (10-28); letters claim their ink. Today 11th, read from the page minus every box.
10. **Hairpins** -- two thin straight lines meeting at a point, between the staves; read before slurs (11-29, 2.377). Today 4th but READ after the slur trace.
11. **Slurs and ties** -- one curve read once page-wide; crossings with stems, barlines and letters are both (12-01). Today 3rd (system trace) and 22nd (page reader).
12. **Tremolo slashes** -- the thick slanted bar through a stem; the crossing is both (11-23). Today 15th.
13. **Sharps, flats and naturals the detector missed** -- read from their own ink before the heads (bench 12-01: after the heads a notehead box standing on a sharp is written as a note). Today 16th.
14. **Whole-bar rests** -- the block in the middle of an empty bar means the bar (page-facts). Today 17th.
15. **Noteheads, with their ledger lines** -- the most numerous and among the easiest; ledger lines name the owner (page-facts). Today 18th-19th, two claimants.
16. **Words and dynamics inside the staves** -- after the heads (10-28 draft, layer 4; "words inside staff are almost always short"). Today mixed into 11th and the tier-5 boxes.
17. **Sharps, flats and naturals beside the notes** -- after the heads (Sean 10-28, 12-01 "keep as is"). Today 23rd.
18. **Rests** -- after the heads (10-28). Today 27th (box) and 14th (page rests, no tier).
19. **Dots and articulations** -- after the head or rest they belong to. Today 26th (with dynamics), before the rest box.
20. **Stems**, 21. **beams**, 22. **flags** -- grow from the head's edge, take what is left. Today 28th-30th. OPEN: before or after 17-19 (question 1).
23. **What is left** -- counted and marked, never dropped (north star).

**Where it differs from today's `CLAIM_ORDER`.** (a) The detector's time-signature box (1), the slur box (24), the dynamic box (25), the notehead box (18) and the rest box (27) stop being claimants: each becomes "where to look" for its mark's reader of record. (b) Brackets move from 12th to 3rd, ahead of the header column, which stops claiming (7). (c) The clef moves ahead of the time signature; the time signature splits into where (5) and what (7). (d) Words outside the staves move from after the header and slurs to before hairpins and slurs, and stop needing every box blanked. (e) Hairpins come before slurs in READING, not only in rank. (f) The two slur readers become one (the page reader). (g) Page rests get a rank. (h) Rests move before dots (accepted gap `layers_dots_before_rests`). (i) Words inside the staves get their own place after the heads. Already the same as today: barline early; missed sharps, tremolo and whole rests before heads; boxed accidentals after heads.

**Dependencies that force an order (reader A needs B's result).**
- Staff lines -> everything; barline x -> the barline claim, the page map's carve, the cells, repeat dots.
- The detector and its rescues -> the page stroke map (`map_page` splits pieces by the boxes, `split_inputs`) -> every page reader. The detector stays FIRST (CLAUDE section 7: never erase before the detector).
- Clef right edge -> key window start; time-signature column left edge -> key window stop (`key_object` docstring: "AFTER ... `gather_meter_object` (reads the meter's left edge)").
- Key claim -> key object -> clef slot.
- Dynamic letters, margin labels, direction words, bar numbers (OCR) -> the word claim.
- Hairpin read -> hairpin claim; page map + arc boxes -> arc trace -> arc claim; the trace's ERASE -> the cell stroke map and every cell reader after it (a mutation).
- Page heads read -> head claim -> page stems -> page beams; head positions -> far-head ledgers -> page owners.
- Stem candidates (`gather_cv_lines` :5354) -> tremolo.
- Rests (page) -> missed-accidental ink (it asks them).
- GATHER -> settle -> precision rules -> consumers (stems, beams, flags) -> durations; anchoring page-wide marks to notes (2.223) after heads.

**Cycles (flagged), and how each breaks.** Every one is a FIND needed by a CLAIM that should come earlier; FIND steps decide nothing, so they may run before any claim.
1. **Key <-> time signature**: the key's window stops at the time signature, and the time signature's figures should be read from what the key left. Break: split the time signature into where (FIND, position 5) and what (position 7). The s4e lane must keep `find_column` before the key.
2. **Tremolo <-> stem <-> notehead**: a slash must claim before a notehead box takes it, but the slash reader needs the stem, which needs its head. Break: the slash reads stem CANDIDATES (`Q.STEM` from `gather_cv_lines`, a FIND), never decided stems; the head box is where to look.
3. **Words <-> every box**: words should claim before heads, but `gather_direction_words` reads the page minus every detector box ("hard edge: last"). Break: stage 5 -- letters claim their own ink inside the OCR box; the boxes become where not to read, not ink removed.
4. **Hairpin read <-> point boxes**: the same shape as 3 (`gather_wedge_boxes` reads the page minus point boxes). Break: the same.
5. **Clef <-> key / column / bracket**: the clef asks claims filed after it (`clef_asks_what_is_not_filed_yet`). Break: bracket moves to 3; the clef asks only barline and bracket; key and column ask the clef.
6. **Arc trace <-> notehead boxes**: the trace protects head BOXES, yet heads claim after slurs. Not a true cycle: boxes are FIND, claims are by ink.
7. **Arc erase <-> every cell reader**: moving the trace changes what the cell readers see. Break: the erase retires when the cell readers ask the ledger (lane 6g, last); until then the trace does not move.

### 5. The build lanes

Each lands alone, OFF behind one flag, byte-identical OFF, with a control from marks Sean has judged; ordered by what it unlocks. "Replay" = what `claim_order replay` (stage 4b) must re-run for the lane.

**6a. One ledger at GATHER and one driver for the page-wide claims (unlocks every later lane; no written change).**
- *Rule:* every reader on the page-wide pass is handed the same page map and the same running list of held ink; a reader that files a claim adds it to the list at once. NEVER: a reader edits another's entry; a staff line or barline label becomes an owner.
- *Changes:* new `page_ledger.GatherLedger` (held so far, by page stroke: claimant, standing, `overlap`, `shared`; `left(rect, see_through=("staff", "barline"), share_with=())` returns the pieces and pixels nobody earlier holds, built on `piece_ink` / `label_share` (stage 4b) and 2.373's `box_page_ink` once it lands); a driver `run_page_pass(order, ...)` in a new module that calls the claim functions of positions 5-8 and the late block (gather.py 18280-18332) in `CLAIM_ORDER`'s order, and that `gather()` and `claim_order_replay.run_pass` BOTH call -- so the replay never has to be taught a lane again. Flag `OMR_GATHER_LEDGER` (path only: OFF = today's calls; ON = same calls through the driver, ledger filled, nothing reads it).
- *Control:* default order through the driver reproduces the saved claim rows and the exported file byte for byte (Brahms p8, p3, Litolff p2, the stage 4b pages); planted: a swap in the driver's order makes the replay's pair check red. Real: Brahms tile 17 (page stroke 4151, `tools/omr/tests/data/claim_order_settle_2378_inputs.json.gz`) appears in the ledger as held by the barline only under the 4b order.
- *Pages:* Brahms p8, p3; Litolff p2. *Replay:* nothing new -- it is the driver.
- *Fence:* the driver replaces `gather()`'s call lines 18280-18332, which other unlanded work also edits: 2.380 adds `gather_key_change` after `gather_key_object`, and stage 4c adds `header_ink.after` hooks there. 6a lands AFTER both (or rebases onto them) and takes their lines as listed entries; it edits no reader function. `page_ledger` functions of 2.373 (`box_page_ink`, `stroke_extents`, `labels_of`) and stage 4b (`piece_ink`, `label_share`) used, not edited.

**6b. One reader of record per mark (bench and readout only; no written change). Parallel with 6a (no shared function).**
- *Rule:* each mark has one reader that takes its ink; a second reading of the same mark is a witness that agrees or disagrees, counted. NEVER: a witness overturns the reader of record; two DIFFERENT marks are merged.
- *Changes:* `claim_order.Claimant` gains `mark` and `of_record` (the grouping of `stage6_count.MARK`); `claim_order_bench` and `claim_readout` report "one mark read twice" apart from "two different marks"; `claim_order list` prints the marks. No settle change.
- *Control:* the count of section 2 reproduced from the bench's own settle dumps; planted: grouping `rest_box` with `mark_dot_box` must make Litolff's 239 contested strokes vanish from "different marks" (a control that can fail).
- *Pages:* none (saved dumps). *Fence:* `claim_order.py` data only; s4c edits `Claimant.unit_with` in the same file (different field).

**6c. Brackets before the header column (small; after 6a).**
- *Rule:* a bracket or brace is the long line or curl that joins staves at the system's left edge; it holds its own ink, read first after barlines. NEVER: a clef, a staff line, or an instrument name; the header column takes what the bracket holds.
- *Changes:* the bracket branch of `gather_page_claims` files named page strokes and moves to position 3 in the driver; `gather_claimed_register`'s column asks it.
- *Control:* Sean's Brahms too-narrow tile 12 (`glyph/22/1/3/0/18`, *"part of a staff bracket"*, `out/print/ledger-sheets/answers_too_narrow_brahms.json`, sheet `too_narrow_brahms_24.png`): stays refused and is `claimed_by:bracket`. Brahms p22 has no saved slice: a one-page gather (about 6 min) or NOT VERIFIED. On the saved rows: the 100 Brahms strokes stage 2 found under both bracket and column (`claim_order_settle_2378_inputs.json.gz`) go to the bracket.
- *Pages:* Brahms p22 (gather), p8; Litolff p2. *Replay:* the bracket claim (in the driver after 6a). *Fence:* `gather_page_claims` is stage 5's function (words): fence by branch -- 6c edits only the bracket branch, or waits for stage 5 to land.

**6d. Header marks on the ledger (stage 4, not this design's).** 2.376 r2, 4b, 4c (`OMR_HEADER_OWN_INK`), s4e. Stage 6 only asks that s4e keeps the time-signature FIND before the key (cycle 1) and that 4c's companion rows go through the 6a ledger when both land.

**6e. Page rests in the order, and the small page-wide ink claimants settle as ink (after 2.373 lands).**
- *Rule:* a rest read on the page holds its own strokes at its place in the order; a slash or a missed sharp holds the strokes it named, never a rectangle around them. NEVER: ordinals read as a rectangle; the stem a slash crosses taken whole.
- *Changes:* `adjudicators/stroke_owner._layer_claims` (a rank for `page_rests`, ordinals as strokes); `_rects` (refuse a page-ink value); with 2.373 landed, its `OMR_SLASH_OWNS_ITS_INK` and 2.371 part 3 cover tremolo and missed sharps -- this lane does not redo them.
- *Control:* Sean's whole-rest-or-note sheet (`out/print/claimed-ink/whole_rest_or_note_24.png`, answers beside it: tiles 1-21 whole rests) and gate tile 24 (`gate_removes_24.png`, a piece of a real eighth rest, must keep the rest); slash sheet tile 4 (`out/print/small-marks-claim/tremolo_or_note_12.png`, a real half note, kept) and tiles 1-3, 5-12 (slashes, refused).
- *Pages:* the slice pages of those tiles; Brahms p8, Litolff p2. *Replay:* `gather_page_claim_boxes` (driver). *Fence:* 2.373 owns `ink_owner`, `page_tremolo`, `page_ledger.box_page_ink`, `_ink_owner_gate`, `_ink_owner_refusal`; s4c owns `_areas` / `_header_ink_claims`; this lane edits only `_layer_claims` and `_rects`.

**6f. The detector-box families claim the ink LEFT, at GATHER, each at its place (the largest lane; after 6a, 6b and the 2.373 landing; one family per round).**
- *Rule:* the detector's box says where to look; the mark holds the ink of its own shape inside it that nobody earlier holds. NEVER: by box overlap or box centre; ink another mark already holds; a staff line.
- *Changes:* one function `file_box_claims(family, ledger, ...)` (new module), called by the driver at the family's position: whole rests (14), noteheads through `page_heads.gather_one_heads` as reader of record (15), boxed accidentals (17), rests through `page_rests` (18), dots and articulations (19). The settle keeps the box candidate as a witness. Flag per round, e.g. `OMR_BOX_CLAIMS_INK` with a family list.
- *Order of rounds:* whole rests -> noteheads -> accidentals -> rests -> dots, because the noteheads' left-view is what the later three read, and the measured fights are slur box x heads (Brahms), dot x rest (Litolff 239 contested), heads x whole rest (Litolff 89 contested).
- *Control:* per round, Sean's sheets: whole rests (above); heads -- dropped-at-render sheets (`out/print/ledger-sheets/dropped_at_render_{brahms,litolff}_24.png`, real heads must stay) and the chord-value sheets (`chord_value_undecided_*_24.png`: tremolo slash, beam piece and dynamic-letter tiles must stay refused); accidentals -- gate tile 9 of `out/print/claimed-ink/gate_removes_r2_9.png` (Litolff p2, *"part of a natural sign on top of a bar line"*, refused) and the size-rules sheets (`out/print/size-rules-2372/holds_17.png`, `holds_r3_24.png`: sharps, flats); dots -- Brahms too-narrow tiles 6, 11, 23 (`glyph/8/1/2/10/5`, `glyph/8/1/6/0/15`, `glyph/8/1/10/5/5`, Brahms p8, augmentation dots) and repeat-sign dots tiles 4, 7 (`glyph/3/0/2/3/20`, `glyph/3/0/9/3/0`, Brahms p3, held by the barline); rests -- quarter-or-eighth sheet (`out/print/redbar-ledger/rest_height_brahms_24.png`, tile 23 a marcato, not a rest).
- *Pages:* Brahms p3, p8; Litolff p2, p4, p8 (2.373 r3's half notes `glyph/4/0/3/1/3` etc. must stay written). *Replay:* the driver re-runs the box claims; the settle and EXPORT follow as today. *Fence:* 2.381 (note length from its own ink: rhythm deciders; this lane files claims at GATHER, does not touch `adjudicators/rhythm.py`); 2.373's `ink_owner.ask` is the ADJUDICATE gate these claims feed, not edited.

**6g. One slur reader and words before slurs (after 2.369, 2.377 and stage 5 land).**
- *Rule:* a slur or tie is one curve read once on the page; it never runs onto ink a hairpin, a word or a header mark holds; where it crosses a stem, barline or letter, the crossing is both. NEVER: a slur continued along a word's letters (tile 20); a crossing larger than the crossing.
- *Changes:* `page_arcs.gather_page_arcs` takes the ledger's left-view (by ink, not `blank_mask`'s rectangles) and files the arc claim with a `shared` list; the system trace (`gather_system_arcs`) and its erase retire after parity on Sean's judged arcs; the direction-word reader moves to position 9 in the driver.
- *Control:* Brahms arc tile 20 (Brahms p21 s1 staff 4, the slur touching "legato", `benchmarks/arc-unwitnessed-2026-11/r5_notes.txt` on `origin/lane-2.379`); Brahms p15 tie-plus-hairpin (`out/print/arc-build/brahms_p15_s1_staff4_run.png`, *"A tie followed by a hairpin"*); the arc sheets of 11-29/11-30 (`out/print/arc-build/new_arcs_12.png`, `lost_slurs_r3_11.png`: kinds must not move right->wrong).
- *Pages:* Brahms p15, p21, p11; Litolff p5, p13 (2.379's census pages). *Replay:* the arc reader in the driver; the ERASE is the hard part (section 6). *Fence:* 2.369 (`page_arc_bind`, `ownership.adjudicate_page_arc_binding`), 2.377 (`arc_claim`, `hairpin_reach.arms_enabled`, `gather_wedge_boxes`): this lane waits for both.

**6h. Stems, beams and flags on the page (after 6f's noteheads; position decided by question 1).** `page_stems` / `page_beams` exist OFF; turning them on through the driver replaces the DURATION consumers. Control: the size-rules stem tiles (`holds_17.png` 1, 6, 7, 14, 16; stem-with-flag 12, 17) and the 11-23 slash-and-stem "both" fact. Fence: 2.381.

**Parallel.** 6a and 6b together (different files). After 6a: 6c and 6e together (`gather_page_claims` bracket branch vs `stroke_owner._layer_claims`). 6f rounds one at a time (one function). 6g after its three lanes land; 6h after 6f's notehead round. Stage-4 lanes (4b, 4c, s4e, s5) and the day lanes are not ours: 2.369, 2.373, 2.376, 2.377, 2.380 (and 2.381, which this design touches only by fence).

### 6. What the bench and replay must become

**Today's two tools.** The bench (`claim_order bench`) moves only the OWNERSHIP rank over claims read from the whole page. The replay (`claim_order replay`, stage 4b) re-runs the header claim functions on one saved page and hands the rows to the bench.

**After 6a, "move a reader and see" is:** the same driver, one order list; the bench re-runs the CLAIM halves from the moved reader's earliest position onward and never the FIND halves.

**What must re-run when a reader moves** (from its earlier position, old or new, to the end of the page-wide pass):
- every claim function in the driver from that position on (their left-view changed);
- the settle, ADJUDICATE and EXPORT (as the bench does today);
- NOT the detector, rescues, OCR, barline columns, page map, cell maps, per-cell measurements -- unless the move crosses the arc trace's erase, after which every cell reader (`gather_cv_lines`, `gather_ink`, rest and ledger ink readers, 18176-18265) must re-run. Until 6g retires the erase, the arc trace does not move on the bench.

**Cost per page** (measured where a figure exists; this shared machine, upper bounds):
- page raster and cells from the master: 7-10 s (stage 4 probe); page map 3.2-3.8 s (3-12 s in stage 4b); structure layer 0.07-0.11 s;
- the header claim re-read: 30-70 s a page (stage 4b: Brahms p8 42 s, Litolff p2 31 s, Brahms p3 70 s);
- ADJUDICATE -> EXPORT and the comparison per order: Brahms median 82 s (37-167, n = 80), Litolff median 59 s (26-89, n = 70) (`stage6_count.py`, the gap sweep's printed seconds);
- a whole one-page gather with the detector cache: about 2 min (Litolff) to 6 min (Brahms) (plan 10-28 section 10b);
- NOT MEASURED: the late-block claim functions (tremolo, missed sharps, page rests, page heads, page arcs) re-run alone; box-family claims through `box_page_ink`; OCR per page (no cache); the arc trace alone.
- Expected (NOT MEASURED): a moved reader costs the load + map (~12-15 s) + the claim halves after it (tens of seconds) + one bench arm (~60-80 s): about 2 minutes a page per order.

**Saved data that is missing.**
- Page-stroke MASKS: a slice holds `Q.PAGE_STROKE` geometry only, so every replay rebuilds the map from the master (3-12 s). Smallest fix: the replay writes a per-page sidecar (`out/claim-order-bench/cache/<plate>.p<N>.map.npz`, masks + structure layer) on first use; the identity control is the slice's rows (stage 4b: 4,127 / 4,127 on Brahms p8).
- The cells AFTER the arc erase: the master holds the unerased cells; the replay's cell maps are built from those (stage 4b NOT VERIFIED). Blocks any move that crosses the erase.
- OCR: rows are saved, raw results are not and there is no cache; a lane that changes what the word reader reads (stage 5, 6g) cannot be replayed without re-running OCR (cost NOT MEASURED).
- The page head read (`OneHeads`) lives in memory only; the replay must re-run `gather_one_heads` from the map (needs the head boxes: saved).
- Pages without a slice: Brahms p10 (Sean's nine clef tiles; 2.380's key change), p22 (bracket tile 12), p12 (tremolo gate tile 5), p25 (clef cases). **Correction to stage 4 and 4c:** Brahms p19 HAS a saved slice now (`lane-2.369-r3-slices/brahms/p19`, and a default settle dump in the gap sweep), so `glyph/19/0/12/3/9` ("most of a bass clef") can be measured.

### 7. Risks, and what would falsify the plan

- **An earlier claim inherits its box-size errors (2.253).** Moving box families to claim at GATHER makes a too-large box take ink early. Stage 4 measured two real marks (crops 04, 06) held by rectangles; a too-large detector box does the same (stage 4's crops 08-11: clef boxes over real notes). 6f claims only the ink of the mark's own shape inside the box, never the box. *Falsified if:* after a 6f round, any of Sean's judged real marks (the dropped-at-render heads, gate tile 24, crop 06's rest once he confirms it) has most of its ink held by an earlier box family.
- **Marks that touch on purpose (2.377).** A reader that separates marks by connected ink fails where they touch: tie into a hairpin's point, slur into "legato", clef into a double bar, slash through a stem. The ledger keeps pieces separate (the barline cut stays) and records crossings as lists. *Falsified if:* a "both" crossing is counted twice in the one ink number, or a touching mark loses its ink to the earlier one on a judged tile (tile 20, the p15 tile).
- **Litolff MERGES and Breitkopf SHATTERS.** On Litolff a fused piece links to no page stroke below 0.8 share and its claim is lost; on Brahms one mark is many pieces and a reader may take some. The count shows the different-mark fights sit in different families per plate (Brahms: slur box over heads; Litolff: dots on rests, heads on whole rests). *Falsified if:* an order that helps one plate makes the other's judged marks go right->wrong -- then the order is per publisher, and stays NARROWED (blue) until a third publisher.
- **Two plates.** Every share in this section is from two publishers, 30 pages, one gather (20261127-night). The order rests on Sean's conventions, not on these numbers; the numbers only rank the lanes.
- **The witness pairs are not free.** Making the box a witness (6b, 6f) means a mark the reader of record misses and only the box saw has no owner -- it must be counted and marked UNREAD, never silently dropped (rule 8). *Falsified if:* the unread count rises without a red mark in the file.
- **The driver could drift from `gather()`.** If the driver and `gather()` disagree, the bench lies. 6a's identity control (the replay through the driver reproduces the saved rows) is the guard, and every later lane re-runs it.
- **What would falsify the cause in section 2:** a bench move between two box families (e.g. the rest box before the dot box on Litolff) that changes nothing on the written file would say the contention is not where the count puts it. This is a cheap test with today's bench (an ownership move, minutes) and should run before 6f is briefed.

### 8. Questions for Sean (page-facts and DECISIONS grepped first)

Already answered, not asked: staff lines and barlines first, the overlap is the later mark's (12-01); slur crossing a stem, barline or letter is both (12-01); slash and stem crossing is both (11-23); staff-line crossing is the mark's (11-10); accidentals after the noteheads, the missed ones before (10-28, 12-01 "keep as is"); dots, rests and accidentals after the notes (10-28); brackets first (10-28); words claim first, whole words cannot be mistaken (10-28); words inside the staff are short (10-28); the layer order structure -> words outside -> noteheads -> words inside -> strokes -> leftover (10-28, approved); hairpins read first page-wide, never a flag (11-29); arcs, words and dynamics read page-wide and anchored later (10-29); arcs read page level, never re-read (11-05); a hairpin's start ignores a touching tie (12-01); repeat-sign dots and bracket pieces should be claimed by their own mark (11-29, too-narrow sheet). Still open from stage 4 and not re-asked here: whether a slur crossing a barline counts for both or for the slur.

1. **"After the noteheads are read, which should come next: the stems, beams and flags that grow out of them, or the sharps, flats, rests and dots beside them?"** (On 10-28 you put sharps, rests and dots after the notes because they are a little harder to read; you have not placed them against the stems. Today the stems take only what is left after the sharps, rests and dots.)
2. **"When a dynamic letter like p or f touches a notehead or its stem, is the touching bit both marks', like a slur crossing a stem, or does it belong to one of them?"** (Your "both" answers covered a slur crossing a stem, barline or letter, and a slash through a stem; a letter touching a note was not asked. On these thirty pages letters and noteheads meet on a few hundred pieces of ink.)

### 9. NOT VERIFIED

- Every count is from ONE default-order run per page (the manager's gap sweep in another worktree, from the 20261127-night gather, not re-made on this tree); 16 Brahms and 14 Litolff pages; no whole movement; no page re-run.
- The ink weight of a page stroke is its box area times its fill from the slice row, not its mask; the carved barline stroke carries no fill and counts as nothing (the barline's share is understated).
- "Unclaimed is mostly stems and beams" is inferred from the strokes' shapes (upright / level), not matched to the consumers' verdicts.
- The grouping of claimants into marks (`stage6_count.MARK`) is ours; in particular the detector accidental box on a key accidental is counted as the key's mark. Candidates the list does not name (`rest`, `dynamic`, `head`, `mark`, `beam_ink` with no claimant) are counted under their family; why they carry no claimant was not traced.
- Different-mark meetings include box OVERREACH (a slur's box lying over heads) as well as real touching ink; the count does not separate them.
- Line numbers are from origin/main cc03c9cca; the reads/claims columns re-use A.1 (verified on 31a06e1e4) plus an AST scan of each function's own body (helpers it calls were not followed).
- The s4e and s5 lanes were not read (in flight, no branch on origin); the 6d paragraph assumes what their ROADMAP lines say.
- Every cost marked NOT MEASURED; the 2-minutes-a-page estimate is an expectation.
- The controls named for 6c (Brahms p22) and for clef cases on p10 need a one-page gather each; none was run.
- Whether `page_rests` filing rows that the settle never ranks changes any written mark was not run (stage 1's latent item stands).

## Stage 6b (2026-12-02): one reader of record per mark -- the bench and readout can now tell one mark read twice from two marks meeting

Branch `lane-2.378-s6b` (from `origin/lane-2.378-s6-design` 269f7e4de). PATH: STAGED test tooling and data; no pipeline behaviour, no flag, no settle change, nothing written changes.

**Cause.** Moving readers on the bench changed nothing in 118 of 120 runs because about a third of the ink is ONE mark read twice (the detector's box and our reader of one notehead, slur, letter or key accidental); the two agree, so swapping them cannot change a verdict. The bench and the readout counted every meeting as a contention, so the few real fights (two different marks, nearly all of them two detector boxes) were hidden in the noise.
**Process lesson.** A bench move is only an order question between readers of DIFFERENT marks that actually meet; between two readings of one mark it is a "which is the reader of record" question. The grouping that says which is which is now data in one place (`claim_order.MARKS`), read by the bench, the readout, `claim_order list` and the stage-6 count alike -- the count script's own table was replaced by a derivation from it (its full output, ink shares included, is byte-identical: `stage6/count.json` unchanged).

**Rule, as a musician says it.** Each mark has one reader that takes its ink; a second reading of the same mark is a witness that agrees or disagrees, and is counted. NEVER: a witness overturns the reader of record; two DIFFERENT marks are merged.

**Built.** `claim_order.Claimant.mark` and `.of_record` (appended after `row_reader`; filled from `MARKS` with `dataclasses.replace`, so no claimant line is edited -- stage 4c's `unit_with` merges beside it), `claim_order.mark_of` / `same_mark`, `claim_order list` prints each claimant's mark and whether it is the reader of record or a witness; new `claim_order_marks.py` (pure count of a page settle dump's candidates; CLI `python3 -m tools.omr.staged.claim_order_marks [BENCH_DIR] [--plant NAME=MARK]`); `claim_order_bench` prints, per compared order, "of them: between two readings of ONE mark / two DIFFERENT marks / a state" under INK THAT CHANGED OWNER and the two meeting lines under each order; `claim_readout ink` splits the two-kind pairs into "kinds that can be ONE mark read twice" and "two DIFFERENT marks" (`label_reads_one_mark`: the ledger holds kinds, not claimants, so it says "can be"; the bench's dump count is exact). Witnesses (`of_record` False), from the design: the detector's time-signature, notehead, slur-or-hairpin, dynamic and rest boxes, `whole_rest`, `key_claim`, `clef_slot`, `page_arcs` (files no claim today). The slur-or-hairpin box is a mark of its own that is never of record.

**Report lines (saved default-order settle dumps, no page run).** Brahms p8: one mark read twice 852 page strokes (contested 0, refused 0; witnesses settled to one owner 852); two different marks 166 (contested 19, refused 6). Litolff p2: one mark read twice 1,017 (contested 1, refused 3); two different marks 215 (contested 41, refused 10). Bench `barline above meter_box` on Brahms p8: 1 stroke changes owner, contested -> barline (a state, not a swap between marks); contested different-mark strokes 19 -> 18. `arcs after header and words` on Litolff p2: 1 stroke, arc -> hairpin, between two DIFFERENT marks.

**Controls (CLAUDE rule 7).** (1) Section 2 of the stage-6 design reproduced from the 30 saved dumps: Brahms one mark 16,863 / different 5,243 (contested 30 / 484); Litolff 11,071 / 2,560 (contested 6 / 530). A deliberately wrong grouping breaks it (SEEN: `head_ledger` in a mark of its own -> Brahms 8,594 / 13,512). (2) PLANTED: grouping `rest_box` with `mark_dot_box` takes 224 contested strokes out of Litolff's "different marks" (530 -> 306); planting an unrelated pair (`barline` with the dots) leaves all 224 where they were (SEEN: 530 stays, 224 stay). **The tree corrects the brief by 15:** the design's 239 contested strokes are those where both boxes stand; 15 of them also carry a third mark (a head, an accidental, a slur box) and correctly stay "different marks"; 316 strokes carry both boxes (as the design said).

**Not changed, on purpose.** `adjudicators/stroke_owner.py`, `stroke_owner.py`, `page_ledger.py`, `gather.py`, `export.py` read none of the new names (a test pins it); `wiring --check`: 84 problems, 0 unaccounted, 0 stale; `check` status ok.

**NOT VERIFIED.** The readout's new line on a real slice (only `label_reads_one_mark` on labels is tested); the bench's new lines inside a full replay (rendered here from the saved dumps through the same functions); `of_record` as a roster of ONE per mark (a mark with two readers of record, e.g. the accidental box and `accidental_ink`, is left both True and is lane 6f's question); ink-weighted shares (the stroke count is reproduced; the ink shares stay in `stage6/count.json`, derived the same way); more than the two pages shown.


## Stage 6a (2026-12-02): one driver for the page-wide claims, and the ledger it fills

Branch `lane-2.378-s6a` (from `origin/integ-2.378-overnight` cf9daaaa2; not on main). PATH: STAGED GATHER. ONE flag, `OMR_GATHER_LEDGER`, default OFF. OFF = today's call lines (the `else` branch of `gather.gather()`, same lines, re-indented); ON = the same calls made by `page_pass.run_page_pass` in the list's order, the ledger filled, NOTHING reads it. Files: `tools/omr/staged/page_pass.py` (new), `page_ledger.GatherLedger` (appended), `tools/omr/tests/test_page_pass_2_378_s6a.py`, `benchmarks/claim-order-2026-12/stage6a_planted.py`, `stage6a_late_probe.py`, `stage6a_lane/` (the replays' reports).

**Cause and process lesson.** The order the page-wide readers run in was the order of call lines in `gather.gather()`; `CLAIM_ORDER` only described it and a check compared the two. So a reader could not be moved without editing `gather()`, and the replay had to be taught every lane by hand (4c, 4e and 5 each edited `run_pass`). Now the list is the order: `page_pass.plan(order)` derives the steps from `CLAIM_ORDER` (or `HEADER_ORDER_WITH` under `OMR_HEADER_OWN_INK`, or the bench's `OMR_CLAIM_ORDER_FILE`), and `gather()` and the replay both call the one driver. Lesson: an order that lives in call lines can only be audited; an order that lives in data can be moved, refused and replayed. Second lesson, from the build: the wiring check treats ANY mention of a detail key's name (`.overlap`, even `.overlap_of`) as a reader, so a new module that touches a key nobody consumes yet closes a known gap by accident; the ledger measures the overlap itself rather than reading the companion row's.

**Which steps are on the driver.** On (`page_pass.CALLS`, 23 entries): the five prelude finds (clef seed, per-cell key, meter, meter at bars, meter OCR at bars); the header block (time signature, clef, register, key claim, key object, clef slot; order per `HEADER_ORDER_WITH` with the header flag); the margin labels and direction words (finds, placed before the word claim); the word / bracket claim (`gather_page_claims`, ONE call for two claimants: an order that splits them is refused); claim names; page rests (`gather_page_claim_boxes`); tremolo; missed accidentals; page head claims (`file_one_claims`); stems; beams; page arcs. `gather_barline_claim` is a step the REPLAY runs in its place; `gather()` leaves it on its own call line (it runs before the detector, the columns and the page map exist). **Left on plain call lines:** the slur trace and its claim (the trace ERASES its stroke from the cell raster every cell reader after it reads), the hairpin read and claim (between cell readers), every detector-box family (decided at the settle), and `gather_family_positions` (not a claim). 2.380's `gather_key_change` is one entry in `CALLS` (marked) and one claimant in `CLAIM_ORDER`.

**Finds** are not in `CLAIM_ORDER`; their place is `FIND_PLACE` (prelude, or before the step that reads them) and the test pins the derived plan to `gather.gather()`'s own call lines (AST), header flag OFF and ON.

**Needs, and the refusal.** Each step's needs come from `Claimant.needs` (a claimant it needs filed first: HARD) and the finds whose rows it reads (`NEEDS_FIND`: the meter object reads the three meter readers; the word claim the direction words and margin labels); `Claimant.asks` (a claim row it consults) is a SOFT need: the written list already has seven accepted gaps (the clef asks claims filed after it, etc.), which stay accepted; an order that ADDS an ask gap is refused. The message names both: "this order runs gather_key_object (key_object) BEFORE gather_key_signature_claim, which it needs: key_object needs key_claim"; "... gather_meter_object BEFORE ... asks the key claim ... (the written list's own order does not have this gap)". Real hard needs found by reading the readers' `log.rows(Q.X)` calls: the meter object reads `METER_OCR` / `METER_TEMPLATE` (and at-bar) rows; the word claim reads `DIRECTION_WORD`, `MARGIN_LABEL`, `PRINTED_BAR_NUMBER`, `DYNAMIC_LETTER`, `SYSTEM_ARC`; nothing on the pass reads the clef seed or the per-cell key rows (ADJUDICATE does), so those are free prelude finds.

**The ledger** (`page_ledger.GatherLedger`): by page stroke (a carved barline rule stands at `len(strokes) + k`): claimant, standing, how it was placed, the labelled overlap (`overlap`, header owners only), `shared` (carried, never filled: Sean's "both" crossings are stage 5). Append-only (`held_by` = first holder; a later claimant never edits an entry). `left(rect, see_through=("staff","barline"), share_with=())` returns the pieces nobody earlier holds (a piece held only by a claimant in `share_with` stays), the ink with the structure layer's overlap given back (`piece_ink`), and `label_share`; labels are seen, never held. A row becomes strokes by: named strokes; a barline rectangle = the carved rules with ink inside it; any other rectangle = the strokes with at least half their own ink inside (`header_ink.own_strokes`, never a staff-line remnant); a row that names no stroke (a traced slur's `[[cell, ordinal]]`) is counted as `unplaced`, not guessed. Seam for 2.373: `GatherLedger.box_family_hook` (unset); 2.373's functions are neither used nor copied. The ledger rides on `pws.gather_ledger` (memory, never saved).

**Controls, seen failing first.**
- DEFAULT ORDER THROUGH THE DRIVER, saved claim rows and exported file, byte for byte (replay arms: `reread` = driver, flag OFF; `env` = `OMR_GATHER_LEDGER=1`; both against the saved file; `stage6a_lane/run_*`):

  | page | header rows saved / re-read | pairs | exported file | strokes changing owner | Sean's judged marks | claim tiles | re-read s (OFF / ON) |
  |---|---|---|---|---|---|---|---|
  | Brahms p8 | 667 / 667 | all equal | byte-identical, both arms | 0 of 3,009 | 4, right->wrong 0 | none | 42 / 50 |
  | Brahms p3 | 810 / 810 | all equal | byte-identical, both arms | 0 | 4, right->wrong 0 | none | 70 / 85 |
  | Litolff p2 | 834 / 834 | all equal | byte-identical, both arms | 0 of 3,388 | 48, right->wrong 0 | 40, right->wrong 0 | 31 / 37 |

- WITH `OMR_HEADER_OWN_INK=1` (Litolff p2, `--env OMR_HEADER_OWN_INK=1 --env OMR_GATHER_LEDGER=1`): the env arm is blue marks +7 (the same +7 as stages 4c / 4e), judged right->wrong 0 of 48, claim tiles 0 of 40; its exported file is BYTE-IDENTICAL to the env arm of the same replay run on the stage 4e code (the base branch, no driver; `run_litolff2_4e_base/env`). (That base replay's own summary step failed on a missing benchmark file in the scratch copy; the arms and files were written and compared.)
- PLANTED SWAP (`stage6a_planted.py brahms 8`: the driver's plan patched so the register is read before the clef, past the refusal): `all_equal: False`, `cv_claimed_register:claimed_area:leading_column` NOT equal (22 rows vs 22, none equal: the register finds no clef edge). The default arm, same page, is all equal. Also in the test file: the plan comparison fails on a planted swap in the plan and on a find placed in the prelude; the argument check (each step's arguments against `gather()`'s call line, by AST) fails on a changed argument list.
- PLANTED ORDERS REFUSED, both names (tests): key object before key claim; column before clef; a find read before it ran; the meter object after the key object (an ask the written list does not have); the word and the bracket split; an unknown name.
- REAL, Brahms tile 17 (page stroke 4151, `claim_order_settle_2378_inputs.json.gz`): it is a carved barline rule (ordinal `4127 + 24`), held in the ledger by the barline (21 rows, 21 holds, the barline first); with the barline's rows left out of the record it is held by nobody (the control fails where it should). Slow test, 25 s.
- Fast tests: `test_page_pass_2_378_s6a.py` 26 pass (+1 slow, passes); with `test_claim_order_2_378.py`, `test_claim_order_bench_2_378.py`, `test_header_ink_2_378_s4c.py`, `test_header_ink_2_378_s4e.py`, `test_structure_layer_2_378_s4b.py` see the end of this section. `wiring --check`: 87 problems, 0 unaccounted, 0 stale (the base's own numbers).

**What the replay can and cannot re-run from a saved slice.** CAN: the barline claim and the six header claim steps (and the clef seed where the slice holds its rows): `REPLAYABLE`. CANNOT: any FIND (the meter readers, margin labels and direction words need the raster and OCR; the OCR has no cache; direction words read the page minus every detector box); the detector; the arc trace (its erase is not in the master's cells: a move across it is not replayable, and the trace does not move); the page head read (`gather_one_heads` is memory only in a gather). **Late-block probe** (`stage6a_late_probe.py brahms 8`, `late_probe_brahms8.txt`, nothing added to `REPLAYABLE`): re-reading the late steps from the slice, EQUAL: word (69), bracket (8), page claims, page head claims (311), tremolo (7), missed accidentals (4); NOT EQUAL: `page_boxes` (the claim-boxes census row differs: `existing_claims` 823 vs 1,046, `named` 726 vs 0, because pass B drops the pairs it re-files and this step reads the rows of the steps before it), `page_head_one` (`marked_earlier_claim` 24 vs 0), the page arcs (only `seconds` / `peak_rss_gb`, which are not rows to compare; 352 rows otherwise equal, so a compare that sets those aside would make it equal: not done), and the accidental staff positions (147 vs 4). So the late block is NOT replayed tonight: two of its steps need the replay to keep the steps before them in the log, which it does not.

**What a move costs (measured; shared machine, upper bounds).** `claim_order replay brahms 8 --move barline --after clef_slot` (`run_brahms8_move`): refuse check < 1 s; the moved arm's re-read 50 s (load 10, detections 6, stroke maps 8, pass A 12, pass B 12; the six header steps 0.6-3.5 s each, the barline claim 2 s); plus one bench arm (about 40 s Brahms p8 alone, 80-90 s beside others); a whole replay with its three arms 4-5 minutes. Brahms p3: pass 85 s (the clef step alone 14 s); Litolff p2: 37 s. The result of that move: written file unchanged, judged right->wrong 0, and 2 of 3,009 page strokes change owner, barline -> arc (the ownership rank follows the same list; a measurement, not judged). Moving a reader the replay does not re-run (any late step) changes the settle's rank only, as the stage 3 bench did.

**Edits to shared files, exactly.** `gather.gather()`: one block (the 80 lines from the 2.324 clef comment to the `gather_page_arcs` call) is now `if ledger: driver else: <the same lines, indented 4 spaces>`; `git diff -w` shows 10 added lines and none changed. `claim_order_replay.py`: `reader_order()` (now `page_pass.plan` restricted to `REREAD`), `_call` removed and `run_pass` (calls the driver), `reread` (builds the page map under the ledger flag; pass A runs without the ledger; the report carries `ledger`, `ledger_dump`, `step_seconds`), `run_replay` / `main` (`--move` / `--before` / `--after`, one "moved" arm, pre-flight refusal). `reach.py`: `page_pass.py` registered. Not touched: `gather_clef_pagewide`, `clef_pagewide.py`, `barline_ink.py`, `ink_owner.py`, `gather_key_change`, `gather_page_claims` and `word_ink.py` bodies, ROADMAP, page-facts, DECISIONS.

**NOT VERIFIED.** A gather: the ON branch of `gather()` has never run in a gather (tests pin its call lines and arguments to the OFF lines by AST and bind each to the real function's signature; the six replayed steps ran through the driver on three pages); the written-file identity ON vs OFF for the late steps rests on the driver making those calls in the same order with the same arguments, and on nothing reading the ledger; the ledger's cost inside a gather (late-block row counts are in the thousands; `absorb` scans the page's claim rows after each of 23 steps) is not measured; Brahms p8's ledger report was filed with the first claimant naming (a page rest shows as `rest_box`), fixed afterwards (`claimant_of_row`) and seen on p3, Litolff p2 and the moved run; a third publisher; Brahms p10 / p19 (no slice); any move that crosses a find or the arc trace; the key-change entry (2.380) is a marked place, not built; `GatherLedger.left` was run on real pixels only through the stage 4b fixture (Brahms p8 sliver), and `see_through` is not split by kind.

**Gate run at the end:** the six test files above, fast tier: 105 passed (1 slow deselected, the tile-17 test, passed separately in 25 s); `wiring --check` 87 problems / 0 unaccounted / 0 stale; `staged.check` broken only on the base branch's own items (reach_live 3, flow_map 17), none new.
## Stage 5 (2026-12-02): a word holds the ink of its own letters, not the OCR rectangle

Branch `lane-2.378-s5` (from origin/main cc03c9cca). PATH: STAGED GATHER (the word claim names page strokes) with ADJUDICATE where the fact is filed later (the settle reads them). Flag `OMR_WORD_OWN_INK`, default OFF; OFF is byte-identical (no row gains a field).

**Cause and process lesson.** Two faults of one shape: a word claimed a RECTANGLE (where the OCR looked) instead of its INK. (1) Brahms p21, Sean's arc tile 20: `page_arcs.blank_mask` blanks only ink COMPONENTS wholly inside the word's rectangle; the letters of `legato` and the slur are ONE component, so nothing was blanked, and the OCR box stops before the final `o`, so the arc reader read one slur as two. (2) Litolff p4 / p8: an OCR box that runs over music (`Fag.`'s box reaches into bars 1-2; `sempre A` read a note as a letter) claimed five real half notes Sean judged. Lesson: a claim that is a box is a claim on whatever the box covers; a claim must name the strokes it means, and a control for it must be cut from the real pixels, because the first synthetic crop of tile 20 did not even reproduce the split (a staff cut by the crop edge reads differently: one run instead of two).

**Prior work.** ROADMAP 2.221 (words claim first, page-wide; the register's rule that a word over a head a stem stands on NARROWS), 2.254 / 2.296 / 2.301 (the word's box cut round a hairpin or a dynamic; `OMR_WORD_OWNS_ITS_INK` grows a compound marking's edge letters by components, ON), 2.284b (a dynamic's in-staff claim spares note boxes), 2.269 (`page_claim_names`, OFF: names page strokes by the same box predicate -- still a rectangle), 2.373 r3 (stops the claim being asked twice; `ink_owner.py`, not touched). page-facts: words and marks between staves (2026-10-08/09/11), the 2026-12-01 "both marks" ruling for a slur crossing a letter. The old system (LEGACY) read direction text by lexicon on OCR boxes with no ink naming.

**The rule (word_ink.py).** A letter is a page stroke with at least half of its own ink inside the rectangle (measured on the mask), plus the letters beside the rectangle's edge on the same line within a letter gap with the neighbours' height and weight (the final `o`), MINUS: a staff-line remnant, a stem (vertical, >= 2.4 sp, thin), a stroke taller than 2.7 sp or wider than 2.6 sp (slur, beam), ink an earlier clef / key / meter claim holds, ink touching a stem, and a notehead a stem touches (register 2.221; a stemless head stays the word's, as before). An instrument name's rectangle is cut at the staff's start. NEVER over blank paper; NEVER a slur's own stroke (so a crossing stays in the slur). Boundaries (both sides, measured on judged marks): stem 2.4 sp: Litolff stems 2.6-6.9, letter bars <= 1.9 (`F`, `l`); size 2.7 / 2.6 sp: legato letters 1.9, the slur pieces 5-12.6 sp wide. A detector rest / accidental / dot box is NOT a reason to refuse a stroke: the first version used them and flipped Sean's claim tile 2.288 r1 #10 (a rest box over the `cr` of `cresc.`, Litolff p2).

**Controls (real pixels, `test_word_ink_2_378_s5.py`, 9 tests, each seen failing against the old rule).** Tile 20: the OFF read is two runs, ON is one run 3460-4084. `legato` names l-e-g-a-t plus the final `o`, never the two slur strokes. The five judged half notes (gate_removes_r2_9 tiles 1, 2, 3, 6, 7): the rectangle rule holds their ink, the letters hold none. `arco` (Brahms p3) names all its strokes and no music.

**What changed in the written file, per page (replay `claim_order replay PLATE PAGE --env OMR_WORD_OWN_INK=1`; word claim and page arcs now re-read by the replay).**

| page | written file | judged right->wrong | claim tiles |
|---|---|---|---|
| Litolff p4 | rests +2 -2 (two whole rests moved bar), the four `Fag.` half notes (3/0/10, 3/0/7, 3/1/2, 3/1/3) lose their blue (no longer narrowed by the word) | 0 of 32 | 0 of 20 |
| Litolff p8 | nothing | 0 of 4 | 0 of 11 |
| Litolff p2 | nothing | 0 of 48 | **1 of 40: tile 2.288 r1 #10 (word, `cr` of cresc.) agrees -> contradicts; NOT FIXED** |
| Brahms p3 | nothing | 0 of 4 | none |
| Brahms p21 (first rule, rest/accidental/dot boxes used) | blue marks -1 (glyph/21/1/8/1/11) | 0 of 8 | none |

The Litolff p2 flip: the named strokes include the `cr` strokes (627, 669, 677, 678) and the saved cell strokes link to them, so the loss is downstream in the settle and was NOT diagnosed; with the flag OFF it cannot happen. It blocks switching the flag on. Tile 20's slur became one run at the reader (test, and offline on the whole page: that is the only run that differs on Brahms p21); the written file on the replay shows no arc change from it (the page-arc write path is not on).

**Control of the replay itself.** With the flag OFF the re-read exported file is byte-identical to the saved one on all five pages. Row pairs: the `cv_page_arcs` pair differs only in a timing / RSS field of its summary row (not a reading); on Brahms p21 one saved clef row is not reproduced (a replay limitation, the file is identical).
Replayed now: the word / bracket claim (`gather_page_claims`) and the page arc reader, on a page map built from the master cells. Not replayed: dynamics are unchanged by design; anything the detector never boxed.

**Crops** (`stage5_crops/`, left old rule, right new; red = ink the word holds, orange = OCR rectangle, green = judged half note, blue = the arc reader's own run boxes): `legato_tile20.png`, `fag_p4.png`, `sempre_p8.png`, `arco.png`.

**Shared files touched (small):** gather.py (`gather_page_claims` signature, `_own_ink` / `_file`, one call-site argument), stroke_owner.py (`_word_ink_cell_strokes`, 3 lines in `_areas`), page_arcs.py (`word_letters_of_rows`, `ink_blank`), claim_order.py (a note), reach.py (one line), claim_order_replay.py, docs/flags-2026-09.md (the flag row). wiring / reach: 0 unaccounted, 0 stale.

**NOT VERIFIED.** The Litolff p2 tile flip (cause unknown). The final rule on Brahms p21 (re-run queued, first-rule result above). Whole-page arc effects beyond the five pages. Any plate beyond Brahms and Litolff; every threshold is a measurement on those two. Letters crossed by a stem are refused (the stem's). `Klar. (B)`-style two-line names were tuned on Brahms p3 only. The rests +2 -2 on Litolff p4 were not examined. `ink_owner` / `page_ledger.area_claims_by_ink` still read the rectangle (fenced).

## Stage 5 follow-up (2026-12-02): the `cr` tile, tile 20's missing slur, and the two rests on Litolff p4

Branch `lane-2.378-s5`, STAGED (GATHER names the letters; ADJUDICATE `stroke_owner` settle; EXPORT for the slur). Flag `OMR_WORD_OWN_INK` still default OFF; the replays below are `claim_order replay PLATE PAGE --env OMR_WORD_OWN_INK=1`, one page at a time. With the flag OFF the re-read file is byte-identical to the saved one on all five pages.

**1. Litolff p2, tile 2.288 r1 #10 (the `cr` of `cresc.`) -- cause and lesson.** Cause: the cell cut each letter of the `cr` into pieces, and the word's named letters were handed on to the cell's strokes by the ledger's own LINK rule (a piece joins only where 80% of ITS ink is on the one page stroke and it is a whole or edge-cut view). That rule is for pooling one mark across cells; for a letter it dropped the two pieces of the `cr` (cell strokes 47 -> page stroke 678 holds 75% of its ink there; 50 -> 677 sees 73% of the stroke and the cell did not cut it at its edge), so the word owned the page strokes but not the cell's pieces, and the rest box standing beside them took 25% of the tile's ink (and 10% twice): `stroke_owner._word_ink_cell_strokes`, cell 2/0/2/1, `adjudicators/stroke_owner.py:92`. Nothing else (a detector box, rank, area-versus-named order) was involved: with the pieces handed over the tile returns to agrees. Lesson: a rule built for one kind of ink (a whole mark pooled across cells) was reused for another (a small named letter) without asking whether its boundary fits; I measured both sides on the page's own links before changing it. Fix (inside the word-ink code only): `word_ink.cell_pieces_of_letters` -- a piece of a letter is the letter's where most of ITS OWN ink lies on a named letter (half, the register's `INSIDE_SHARE_MIN`); NEVER a piece most of whose ink lies on a neighbour (the pieces the cell edge cut off a neighbour hold 0.29-0.42, left out), never a piece of a stroke no word named. The same pieces had been lost on 27 links of this page (the `cr`'s neighbours `esc.` and others), which is why the settle shows 959 strokes changing claimant between arms that are the same word renumbered. Control: `test_word_ink_2_378_s5.py::TheLettersOfTheCellAreTheWords` (3 tests, the real links of cell 2/0/2/1, 2/0/6/1 and 2/0/7/1; seen failing against the ledger's link rule first).

**2. Brahms p21, tile 20 (the slur under "legato") -- cause and lesson.** The slur is not missing from the record; it is refused at EXPORT. Replayed with the final rule: OFF reads two runs (3460-3656 and 3534-4084), both `abstained` (`end_unbound`, `continues_in_another_curve`); ON reads ONE run (3460-4084, `obs:046771`), BOUND and `written` (staff 21/1/4, start glyph/21/1/4/5/1, stop glyph/21/1/4/7/1: the page binding counts move 113 -> 114 written, 47 -> 45 abstained, runs 160 -> 159). `export._page_bound_slur_spans` (export.py:3841-3844) then refuses it: its two heads are in two voices (bar 15 is a two-voice bar), counted `slur_bound_ends_in_two_voices` 9 -> 10, and nothing is written (slurs in the file 104 -> 104; the diff of the file cannot see it). Lesson: GATHER's gain (two abstained runs became one bound run) is real and measurable in the record, but the written file only shows it if EXPORT can place it; the replay's written-file line is the wrong instrument for a reader change that EXPORT may refuse -- read the page-arc binding counts and the export counters beside it. Not mine to change: export is outside the word-ink code. A counter quirk to know: `written.add(curve)` (export.py:3841) runs BEFORE the two-voice refusal (3843), so `page_arc_slurs_in_file` rises 54 -> 55 for a slur that is not in the file. Final rule on p21: file change is the same as the first rule's: blue marks -1 (glyph/21/1/8/1/11, a head the OCR rectangle had narrowed as the word's, plain now), judged right->wrong 0 of 8.

**3. Litolff p4 "rests +2 -2" -- cause and lesson.** Same two rests, not four. Cause: the margin label's OCR rectangle `[281, 382, 1083, 522]` (an instrument name read 800 px wide, across bars 1-3 of staff 0) held the detector's rest boxes of bar 1 (glyph/4/0/0/1/2) and bar 3 (glyph/4/0/0/3/1) and narrowed them (`rest_is_not_a_rest` / `notehead_is_not_a_notehead`, `claimed_by:word`), so the saved file wrote bars 1 and 3 as blue "whole bar rest found" guesses (rg `cell/4/0/0/1`, `cell/4/0/0/3`: the "lost, no place in the file" lines). With the letters only, the rectangle's cut at the staff's start frees them: the detector's own boxes are read plain (the "gained" lines). Both are REAL printed whole rests (crops `stage5_crops/p4_bar1_staff0_restWhole.png`, `p4_bar3_staff0_noteheadBlackInSpace.png`: one staff, a thin red box exactly on the detector's box; the bar 3 box is classed `noteheadBlackInSpace` by the detector but the ink is a whole rest hanging from its line, and it is written as a rest). So the +2 -2 is a better reading (a guess became a plain read of a real rest); not a Sean question. The four `Fag.` half notes lose their blue as before. Lesson: a +n -n in the written file is one thing moved, not two; match gained and lost by place before counting.

**Per page with the final rule** (replay, flag ON against the saved file):

| page | written file | judged right->wrong | claim tiles |
|---|---|---|---|
| Litolff p2 | nothing | 0 of 48 | 0 of 40 (tile 2.288 r1 #10 back to agrees) |
| Litolff p4 | rests +2 -2 (the same two real whole rests of staff 0 bars 1 and 3, guessed -> plain read); blue marks -4 (the four `Fag.` half notes) | 0 of 32 | 0 of 20 |
| Litolff p8 | nothing | 0 of 4 | 0 of 11 |
| Brahms p3 | nothing | 0 of 4 | none on the page |
| Brahms p21 | blue marks -1 (glyph/21/1/8/1/11); tile 20's slur: bound in the record, refused at export (no change in the file) | 0 of 8 | none on the page |

**NOT VERIFIED.** The fix was measured on Litolff p2 for the `cr`; the other four pages show no new change from it (p2 judged and claim marks otherwise unmoved). Not run: any other page, any whole movement, the fast tier. The export refusal of tile 20's slur (two voices in bar 15) is read from the counters and the binding record, not traced to the voice assignment of the two notes. The half-share cut (`INSIDE_SHARE_MIN`) is measured on Litolff p2 only (links 0.287-0.42 left out, 0.56-1.0 kept). Whether Sean would call bar 3's box a rest was judged from the crop by the manager's eye, not by Sean.

## Stage 4f (2026-12-02): why `OMR_HEADER_OWN_INK` turned notes blue on Litolff p2 and p4 -- the clef was handed the first flat's stem

Branch `lane-2.378-s4f` (from `origin/integ-2.378-overnight` 89ac29de4; not on main). PATH: STAGED GATHER (`header_ink.py` only, under the existing flag `OMR_HEADER_OWN_INK`, default OFF; OFF byte-identical: the `reread` control arm is byte-identical to the saved file on all four pages). Nothing lands. Files: `tools/omr/staged/header_ink.py`, `tools/omr/tests/test_header_ink_2_378_s4c.py` (+ the case `l4_clef_flat` in `data_header_ink_2_378_s4c.npz`, real pixels, cut by `stage4c_fixtures.py`), `benchmarks/claim-order-2026-12/stage4f/` (crops, probes, replay reports), `stage4f_probe.py`, `stage4f_capture.py`, `stage4f_show.py`, `stage4f_ko.py`, `stage4f_fixture_look.py`.

**Cause and process lesson.** Verdict: (b), flag ON was wrong. The stage 4c report said the OFF key "had counted a piece of the clef's own ink as a third key slot". It is the other way round: OFF read the THREE flats that are printed (the piece at the clef's edge, x 407, sat in `extra_pieces` and was never counted); ON lost the FIRST flat. Litolff prints the first flat's stem half a space from the clef, and with the clef's ink set aside that stem went with the clef: on p2 the page map holds the clef's body and, after 8 px of blank paper, the stem in ONE page stroke (141, `kind: blob`, columns x 359-404 and 413-416 only); on p4 the stem is a stroke of its own (260, x 435-439) lying inside the clef's saved rectangle (x 389-440, which ends 6 px past the clef's body). Either way the naming rule (a stroke with at least half its ink inside the rectangle is the clef's, whole) gave the stem to the clef, the key object read two flats where three are printed, and the verdict chain below turned notes blue. Process lessons: (a) a flag that changes a count is explained from BOTH counts' pieces (`stage4f_capture.py` prints each slot's box), not from the earlier report's note about which piece was "extra"; (b) naming whole page strokes is not "the mark's own ink": a page stroke can span blank paper and the mark's rectangle is only where it looked -- a later reader's mark stands hard against this one (page-facts: key accidentals stand hard against the clef), so the rule must cut by ink where the next mark begins.

**What is printed, what the key reader reads, per staff (crops: `stage4f/flag0_*_look.png` = flag OFF, `flag1_*_look.png` = flag ON before the fix, `flag1fix_*_look.png` = after; one thin box per key slot the key object found, nothing else; `*_reader.png` = the raster the key reader was handed).**
- **Litolff p2, system 0, staff 0 (treble clef, 17 above it).** Printed: the clef, then THREE flats; the first flat's stem is 8 px (half a space) from the clef's body, its bowl on the middle line, the second flat tall, the third low. OFF: key object own slots 3 (the first flat a raster piece x 411-428; the second and third the detector's two boxes), detector marker slots 2, so `key_header_ink.raise_count` raises 2 -> 3 (`key_header_ink.py:61`, called at `adjudicators/header.py:449`): written -3, READ, plain. ON before the fix: own slots 2 (a "natural"-shaped piece x 427-446 from the bowl left without its stem, and the third flat), markers 2, `not_more_slots` (`key_header_ink.py:61`: `own <= marker_slots`), so the key reads -2 from the markers. The system's other staves read 3, so the system check abstains it `disagrees_with_system` (`header.py:972`), and INFER `fill_part_key` (`inferences.py:1546`, outcome `key_from_document_majority`, line 1479) supplies -3: a DECIDED verdict of an INFER decider. EXPORT marks a pitch read through a part key that INFER filled GUESSED (`export.py` near line 465: "a PITCH read through an INFERRED clef or part key is a guess too"), which is the blue: +7 notes, the ones whose pitch depends on the key (bars 2 and 5). The written key is -3 in both arms: only the standing changed.
- **Litolff p4, system 1, staff 0 (flute, treble).** Printed: the clef, three flats; the first flat's stem stands in the clef's rectangle. OFF: own slots 3, markers 1, raised to 3, written -3 READ. ON before the fix: own slots 2 (stroke 260 named by the clef), markers 1 so the key reads -2, `disagrees_with_system`, INFER fills -3, blue: 19 notes.
- **Litolff p4, system 1, staff 3 (bassoon, bass clef; the other 19 of the 38).** Printed: three flats. This staff's own reading did NOT change (own slots 3, raised from 1 marker to 3, written -3 in both arms). What changed is its peer: a system's key is corroborated where at least two staves read it (`header.py:1490`, `v >= 2`); with staff 0 now reading -2 the tally is {-3: 1, -2: 1}, nothing is corroborated, and staff 3's correct -3 is abstained `disagrees_with_system` and filled by INFER, blue. Staves 1 and 2 of the system have no key-dependent change.

**The fix (cause (b), inside `header_ink.py`, under the flag).** `key_stem`: a thin upright run of ink (at most 0.4 space wide, at least 2 spaces of ink in each column -- a flat's stem is about three; a bass clef's dot is under one) standing against the RIGHT end of the clef's rectangle (its left edge no further than 0.6 space inside it), cut off from the rest of the clef's ink by blank paper of at least 0.3 space (or a stroke of its own), is the first key accidental's stem. Measured on the stroke's mask by column, never its box. For a stroke of its own (p4 260) the clef does not name it (`key_stem: [[260, None]]` on the companion row); for a fused piece (p2 141) the stroke is still the clef's but `what_is_left` sets aside only the ink left of the blank paper (`key_stem: [[141, 413.0]]`; `left_in_window(..., stem_from)`), so the key reader still sees the stem. The key reader's own rules, the clef reader, `clef_pagewide.py`, `barline_ink.py` and `ink_owner.py` are untouched. Constants are on `header_ink` (`STEM_*`); they rest on these crops, a convention not a measurement.

**Controls (real pixels; seen to FAIL first).** `TestTheFirstFlatsStemIsTheKeysNotTheClefsLitolffP2P4`, 7 tests, the file's 25 pass. p2: the fused stroke 141 is cut at x 413 (the stem begins past the clef's rectangle at 405, on its own ink), the stem's pixels all stay and the clef's body is set aside; p4: stroke 260, whose ink is inside the rectangle by the register's own share, is not named; a real bass clef (Brahms p7) is never refused; only a clef gives up a stem. Run with `key_stem` returning None (the stage-4c behaviour) 4 of the 7 FAIL (the p2 cut, the p2 kept stem pixels, the p2 control that needs the cut, the p4 naming); the p2 "whole piece" test and the p4 "no stem is known" test plant that fault inside themselves and see the stem lost / named.

**What changed in the exported file (replay `env` against `saved`, one page at a time; reports `stage4f/replay_before_fix_*.txt`, `replay_after_fix_*.txt`).**

| page | before the fix (stage 4c flag ON) | after the fix | Sean's judged marks right->wrong | claim tiles right->wrong |
|---|---|---|---|---|
| Litolff p2 | blue marks +7 | nothing changed | 0 of 48 | 0 of 40 |
| Litolff p4 | blue marks +38 (19 staff 0, 19 staff 3) | nothing changed | 0 of 32 | 0 of 20 |
| Litolff p10 | nothing | nothing | 0 of 34 | 0 of 14 |
| Brahms p3 | nothing | nothing | 0 of 4 | none on the page |

The `reread` control arm is byte-identical to the saved file on all four (its header-row line shows `cv_page_arcs` unequal: lane 2.378 stage 5's arc reader, not this lane's). Where the rule fired (probe `key_stem_rows`): Litolff p2 staff 0/0 (fused, cut at 413) and 0/2 (a one-flat staff: the flat's own stem, whole), Litolff p4 staff 1/0 (whole); never on Litolff p10 or Brahms p3. After the fix the key object reads three slots on p2 0/0 and p4 1/0 again (`flag1fix_*_look.png`).

**NOT VERIFIED.** The rule on a clef with a real thin upright run at its right end (none seen: Brahms p3, p7 and Litolff p10, p2, p4 clef rows give no false stem; Brahms p8, p11, p15 were not re-run after the fix); a third publisher; a sharp's stem (the rule is shaped for a stem, not for a flat, but only flats were seen); that p4's 6 px overshoot of the clef's rectangle is the clef reader's own right edge (`clef_pagewide`, not edited: reported). The stem's OWNER at the settle is still the clef's on p2 (the stroke is one page stroke; the cut is for the readers after it, ownership is per page stroke): p2 207 and p4 260 (strokes of their own) go clef -> accidental, 141 stays the clef's. The meter reader, which reads after the key, sets aside the key's named ink and the clef's ink left of the cut: the cut stem is left to it (it filed no claim on these pages). One owner change on p4 (stroke 1334, clef -> head_ledger) is in both the before and after reports and is not from this rule; not traced. The fast tier and any gather were not run (as asked); no whole movement.

## Stage 5c (2026-12-02): the two regressions `OMR_WORD_OWN_INK` caused on the landing run's first real page reads (Litolff p1 metronome note, Litolff p4 `Fag.` chord head)

Branch `lane-2.378-s5c` (from lane-2.378-land-on). STAGED: GATHER (the word row) and ADJUDICATE (the ink-owner gate). No new flag: part of `OMR_WORD_OWN_INK`. Evidence: the landing run's saved ON / OFF records (`out/lane-report/land-on/subset/work/litolff.{on,off}.gathered.record.json`, read only).

**Case D, Litolff p1 sys 0 staff 0 bar 4 -- cause and lesson.** The tempo row's claim rectangle [822,1066,1388,1111] held the metronome note (OFF: head `claimed_by:word`). ON, `name_letters` names the `= 108` as letters but refuses the symbol (head strokes 1121/1127/1136/1140 `notehead_with_a_stem`, stem 1160 `stem`: register rule 2.221, a stemmed head is a note), so nothing holds it and it is a note of the staff. `claims.metronome_mark` already knew the symbol (the row carries `metronome_note`), the letters rule did not ask it. Lesson: when a rule replaces a rectangle by ink, every reason the rectangle had for holding ink must be re-asked of the ink rule; the rectangle had been quietly holding the one mark that is not a letter but is the word's. Rule (musician): a note symbol in a line of text followed by "=" and a number is part of the metronome mark, never a note of the staff. Fix: `word_ink_5c.metronome_note_ink` / `with_metronome_note` (head by ink share, then stem / flag / dot by ink contact, never a beam, never ink another word or a header holds), one call in `gather._own_ink`.
**Why a head far above the staff with no ledger lines was accepted at all (reported, head readers not changed).** Not a reader's accepting it: the detector boxed `noteheadHalfInSpace` (conf 0.30), `notehead_is_not_a_notehead` decided False. `unladdered_signal` fires (4 rungs expected, 0 found) but `notehead_precision.UNLADDERED_SHIPS = False` (held back 2026-09-22, net negative on print); `off_staff_glyph` reaches only 6.0 spaces (this head is 3.785). The ledger readers abstained (`far_head_ledger_position`: `no_page_shape`; `page_mark_owner`: `owner_no_rungs`), then EVALUATE `consequences.restate_pitch` (`OMR_FARHEAD_UNREAD_GUESSED`, 2.248 r3/r4) gave G6 from the box centre, written blue. So page-facts' "no far note without ledger lines" is met by marking it, not refusing it. Lesson: the word's rectangle was the only thing refusing this head; any unclaimed far head is written as a blue guess.

**Case B, Litolff p4 sys 0 staff 3 bar 49 (the head is `glyph/4/0/3/0/7`, Sean's gate_removes_r2_9 tile 2) -- cause and lesson.** None of the 9 strokes `Fag.` names (1,3,23,83,84,86,94,95,111) is the head (its strokes are 377,379,391,424,443,458): `name_letters` is right. The refusal is `claimed_by:page_claim`, `ink_owner` owner word share 1.0 (274 of 274 px), made by `ink_owner.area_claims_by_ink` (ADJUDICATE, via `notehead_precision._ink_owner_refusal`): it reads a word row as a RECTANGLE (rows with no top-level `page_strokes`; ours are nested in `own_ink`), and the label's `value` was still the 456-px-wide OCR rectangle (the word is 71 px). OFF the register narrowed it (blue, still written); ON the register no longer saw the head (`boxes_inside` cut to letters), so `register_ruled` was empty and the gate asked the rectangle again. Lesson: stage 5 made one reader of the word ink-honest and left the next reader (fenced) reading the rectangle; a claim must be one fact for every reader. Only one head in the 20 landing pages hit this (Litolff subset 1, Brahms 0). Rule (musician): an instrument name stands left of the staff; its claim never runs into the bars. Fix: `word_ink_5c.filed_rect` -- the label's claim row `value` is the rectangle cut at the staff's start (the cut `name_letters` already makes), the OCR rectangle kept as `own_ink.ocr_rect`. The ink-owner gate itself is not touched (fenced); it is told the truth.
**Replay versus real gather.** The replay's saved slices (`lane-2.369-r3-slices`, from the 11-27 night) hold 3180 `glyph_strokes` rows on Litolff p4 and none carries `page_ink` (0 of 3180): `ink_owner.ask` returns `missing: page_ink` and never refuses. The replay therefore cannot show any ink-owner effect; the real gather carries `page_ink` and refuses. Lesson about the bench: a replay of ADJUDICATE on a slice older than a rule cannot test that rule, and says nothing about it either way ("nothing lost" was the absence of the question).

**Controls (real pixels, `test_word_ink_2_378_s5c.py`, 9 tests).** Fag.: the stage-5 fixture `fag_p4` (tile 2 is this head): the OCR rectangle holds the head's strokes by `ink_owner.area_claims_by_ink` (seen failing), the cut claim holds none and still holds the letters. Metronome: fixture `metronome_p1` (the real Litolff p1 page map, `benchmarks/claim-order-2026-12/stage5c_fixtures.py`; the symbol's strokes are the ones the letters rule REFUSED in the landing run's row) and `beamed_p1` (a real beamed pair handed as a metronome note: never the beam). With `metronome_note_ink` disabled 3 of the 9 fail (symbol named, nothing the symbol does not touch, never a beam); the other 6 pass either way by design (Fag. controls, an unchanged row, a held stroke). Stage-5 tests: 12 still pass.

**Proof on the real pages (one-page gather of Litolff 1,2,4 on this tree, `out/lane-report/s5c/litolff-on`, against the landing run's saved ON record exported by the same arm worker, `litolff-base`).** Metronome: the head `glyph/1/0/0/3/1` is `claimed_by:word` again (as OFF); the row names strokes 1121, 1127, 1136, 1140, 1160 as `metronome_note_ink`; the blue G6 half note and the red bar ("should hold 2, counted 6") are gone. Chord head: `glyph/4/0/3/0/7` is a notehead again (half, A3, plain, no longer `claimed_by:page_claim`); the `Fag.` claim is [265,808,336.3,962] (OCR rectangle kept as `own_ink.ocr_rect`). Written file, Litolff p1+p2+p4: notes +1 (the chord head) -1 (the metronome note), rests +1 -1, accidentals +1, note values ~1, pitches ~2, blue marks +1 -1, words -1. Beyond the two cases: the cut also frees ink the `Fl.`/`Fag.` rectangles held. (a) p4 staff 0 bar 2: a real whole rest hanging from the second line (crop `out/print/s5c/p4_staff0_bar2_rest.png`) is now read as a rest, a guess made plain. (b) p4 bar 50 (staff 3): a printed natural sign left of the lower head (crop `out/print/s5c/p4_bar49_50_chord_and_natural.png`) is now read (`accidental natural printed_glyph`), so the two A heads of cells 1 and 2 go from A-flat to A-natural, written blue: a printed natural the rectangle had been holding. Both are real marks by my eye on the crop; Sean has not judged them. Sean's judged marks: right->wrong 0, wrong->right 0 (Litolff p2, p4). Claim tiles (`judged_claims`, 105 tiles of Litolff p2, p4): identical verdict on every tile (46 agrees, 5 contradicts, 1 unclaimed, 53 cannot tell, before and after); no tile moved. `python3 -m tools.omr.staged.check` TOTAL status ok.

**NOT VERIFIED.** Brahms: the cut frees 280 strokes under 46 labels, none under a notehead; not gathered. The natural sign and the whole rest above are my reading of crops, not Sean's. The gather differs from the landing's gather as well as by the change (a re-read, not a re-export); the changes listed are all explained by the two fixes, but I did not run a no-change re-gather to bound gather-to-gather noise. Whether the `Fl.` cut releases anything on other Litolff pages. The fenced `ink_owner.area_claims_by_ink` still reads any word row as its rectangle; the row is now honest, the reader is not changed.

## Stage 5d (2026-12-02): a word claims the paper its letters stand on -- every word row (Litolff p8 `sempre piu p`, the lost half note of bar 119)

Branch `lane-2.378-s5d` (from lane-2.378-s5c). STAGED: GATHER (the word row), no page read, no gather (the landing lane reads Litolff p8). Evidence: the landing run's saved ON record (`out/lane-report/land-on/full2/work/litolff.on.gathered.record.json`, read only) and stage 5's real-pixel fixture `sempre_p8`.

**Cause and lesson (Litolff p8, system 0, staff 5, bar 119, part P8; head `glyph/8/0/5/14/1`, box 1817-1842 x 1254-1271).** The direction word `sempre piu p` files `value` [1613,1247,1871,1330] and names 25 strokes as its letters (ids 2371 ... 2925), whose tight bounds are [1618,1294,1861,1327]. The head's strokes (2868, 2881, 2888, 2892, and its stem 2906) are not among them: the letters rule refuses them (`notehead_with_a_stem`, `stem`), and the row says so (`boxes_left_out`: this head 0.0 of its ink on the letters). The refusal is `claimed_by:page_claim` from the fenced ink-owner gate, which reads the row's `value` as a rectangle and holds every stroke wholly inside it: on the fixture the OCR rectangle holds 35 strokes, the 25 letters plus 10 of the staff's (the heads' ink pieces of the two sharped half notes, a staff line); the tight bounds hold exactly the 25. Same cause as case B (`Fag.`), a different word: stage 5 made the word's NAMED ink honest and left its CLAIM a rectangle, and the claim is what the next reader reads. Stage 5c cut only the instrument name. Lesson: a fix for one word kind that leaves the claim of the others a rectangle is the same bug waiting on the next page; the claim of every word is the ink it names.

**Rule (musician).** A word claims the paper its letters stand on, never the notes beside it. Never: a word that names no letter claims no paper.

**Fix (`word_ink_5c.filed_area`, one call in `gather._file` where 5c called `filed_rect`).** With `OMR_WORD_OWN_INK` on, every word row that names its letters by ink (direction word, dynamic word, instrument name) files as its claim `value` the tight bounds of the strokes it names (the metronome symbol among them where the tempo word has one; 5c's cut at the staff's start is inside it), the OCR rectangle kept as `own_ink.ocr_rect`, the same bounds per printed line as `own_ink.line_rects` (a printed line = letters whose heights overlap). The claim `value` is one rectangle, so a word of two lines files the box around both and the line boxes are on the row; I did not split one word into two claim rows. `filed_rect` (5c) is left for its tests and no longer called from gather.

**What a word with no named letters files.** A 2 px box at the centre of where the OCR looked, `own_ink.no_letters` true, `ocr_rect` kept; it holds no stroke. Not the OCR rectangle (that is what refused the notes), not a copy of another word's letters. On the landing run's saved ON record, rows with no named letters: Litolff p2 0, p4 6, p8 21 (p6 1, p10 6; none on p1, p9, p11, p16). Every one is a direction word on the `held_by_word` / `staff_line` list (the strokes are ones an earlier word of the pass already named, or staff lines: second detections of the same letters), and every one files `boxes_inside` empty already, so they claim no detector box either way. The word-claim census counts them as before (the row is still filed). Not looked at: whether any of the 6 on p4 or 21 on p8 stands over a head the OCR rectangle would have refused (the saved record carries no per-stroke boxes); the choice makes the question moot.

**Controls (real pixels, `test_word_ink_2_378_s5d.py`, 8 tests).** `sempre_p8`: SEEN FAILING first (the OCR rectangle holds the head's strokes by `ink_owner.area_claims_by_ink`, tiles 3 and 7), then the filed area holds none of them, holds exactly the 25 named letters, is the tight bounds of them. `fag_p4` (instrument name) holds the letters and no head; `metronome_p1`: the symbol's strokes stand inside the tempo word's area. Two-line grouping is a mechanism test on a shifted copy of the real letters; the no-letters test is on the real p8 rectangle. With `filed_area` disabled 7 of the 8 fail (the one that passes is the unchanged-row test, by design). 5c (9) and stage-5 (12) tests still pass; `python3 -m tools.omr.staged.check` TOTAL status ok.

**NOT VERIFIED.** No page read: whether the head is a notehead again on Litolff p8 and what else the tight claim frees on p2, p4, p8, p1 (the landing lane reads it). Brahms not looked at. The page-arc blanking (`word_letters_of_rows`) matches a word's rectangle by its filed `value`; it reads the same row, so unchanged in kind, but not run. Whether anything beyond the ink-owner gate and the page-arc blanking reads a word row's size (`read_boxes` letter heights come from the claim's rectangle: now the letters' own bounds; not measured).

## Landing run (lane-2.378-land-on, 2026-12-02; Sean: "Yes. Run it.")

The three switches (`OMR_HEADER_OWN_INK`, `OMR_WORD_OWN_INK`, `OMR_GATHER_LEDGER`) default ON on `lane-2.378-land-on`; ON against OFF, same pages both arms, `lane_report --from gather --cell-map master`. Reports kept in `landing_run/`.

* **Subset 1 (pre-5c tree, Litolff 2,4; Brahms 5,8):** the driver ran inside real `gather()`, no raise; judged right->wrong 0. Litolff red bars 42 -> 44. CAUSES: (a) Litolff p1 bar 4 (context page, still counted in the red-bar total): the metronome half note after "brio." became a written note (OFF: refused as `claimed_by:word`; ON: the word holds only its letters) -- `OMR_WORD_OWN_INK`; (b) p4 bassoon chord head bar 49 lost, margin-label own ink -- `OMR_WORD_OWN_INK`; (c) p2 bar 37 and p4 bar 72: the ball of a mid-staff bass clef was a written note; ON names it the clef's ink -- `OMR_HEADER_OWN_INK`, a removal that looks right (bar 37 stays red: "should hold 2, counted 1"). Crops: `out/print/land-2.378-on/` A-D.
* **Control (OFF equals the saved OFF):** a 2-page gather is NOT comparable to a 9-page gather: the far-head ledger and page-owner rows on p4 differ (734 keys, 323 `far_head_owner_ledger`) because they depend on which pages are gathered together (cause not traced). Same pages: the merged tree's OFF arm equals the saved OFF arm except three timing / memory fields.
* **Litolff 8 pages on the s5c tree (full2):** notes -3, rests +3 -2, accidentals +1, ties +1, values ~1, pitches ~2, blue +3 -5, words +2; red bars 127 -> 128; judged right->wrong 0. Metronome note and bassoon head fixed. New: p8 bar 119 (P8) a real sharped half note beside "sempre più p" refused as `claimed_by:page_claim` (the direction word's rectangle) -> s5d.
* **Short check (main 921c9e359 merged, s5d merged; Litolff 2,4,8; Brahms 5,8):** judged right->wrong 0, unwritten->wrong 0. Litolff: notes -2, rests +3 -2, accidentals +1, ties +1, values ~1, pitches ~2, blue +2 -3, words +1; red bars 55 -> 56 (the one new red bar is P4 bar 37, the clef ball removed; it added up before). Brahms: words +1, slurs -2 (p5, one slur, start 5/0/3/7 and stop 5/1/3/0; `Q.PAGE_ARC` rows and the page-level binding summary are identical in both arms, so the loss is downstream of the arc reader; cause NOT traced); red bars 34 -> 34. Dynamics: Litolff 180 -> 180, Brahms 51 -> 51. p8 bar 119 note written again. NEW FAULT (s5d): the 'ù' of "più" under that note is now written as a quarter rest (staff 6, bar 93 of the new numbering), shortening the bar's A half to a quarter (crop F). The rest box was freed by the tighter word bounds.

### Landing run: "two-on" (header and ledger ON, word OFF) against OFF -- which switch does what (tree b2cfea3bd, the short check's five pages)

Arm read: `OMR_HEADER_OWN_INK=1, OMR_GATHER_LEDGER=1, OMR_WORD_OWN_INK=0`, compared with the short check's saved OFF arm (same record, same pages). `landing_run/short_two_on/`.

* **Litolff (2, 4, 8):** notes -2, ties +1, blue marks +2, words +1. Red bars 55 -> 56; the one new red bar is P4 bar 37 (it added up before). Judged right->wrong 0. Dynamics 180 -> 180.
* **Brahms (5, 8):** NOTHING CHANGED in the exported file; red bars 34 -> 34; judged right->wrong 0; dynamics 51 -> 51.
* **Present in two-on (header / ledger switches):** the two clef-ball false notes removed (Litolff p2 bar 37, p4 bar 72) -- header; the p2 tie gained -- header or driver (not separated here).
* **Absent in two-on, so the WORD switch does them:** the p8 "iu" quarter rest (not written: good); the p8 bar 119 half note stays written (as in OFF); the p4 bar 49 chord head stays written (as in OFF); the p1 metronome note is not a note (as in OFF). BUT the p4 whole rests (staff 0 bars 2 and 4), the natural at p4 bar 50 and the A2 pitch change are also absent: they are word-switch gains, not header or driver. The Brahms p5 slur loss (start 5/0/3/7 and stop 5/1/3/0, the two lost entries of "slurs -2") is absent: the word switch does it; the header and the driver do not lose it, so no trace of the header / driver was needed.
* **Reading:** header + driver alone are free of the faults found (no letter written as a rest, no real head lost, no slur lost) and keep the one removal that looks right (clef-ball notes). The word switch carries both the fixes (metronome note, bassoon head, the p4 rests and natural) and the faults (the "iu" rest, the lost slur).
## Stage 5e (2026-12-02): the quarter rest on "iu" of `sempre piu p` (Litolff p8) -- a cause trace, no code

Branch `lane-2.378-s5e` (from lane-2.378-land-on b2cfea3bd). STAGED: GATHER (the word row) and ADJUDICATE (the rest's verdict). READ ONLY on the short check's saved records (`land-on/short/work/{litolff,brahms}.{on,off}.gathered.record.json`); no page read, no gather, nothing run in that worktree.

**Cause and lesson.** The "iu" is not a stroke of its own. Page stroke 2823 (box 1786-1821 x 1242-1315, 753 px) is the half note's SHARP fused to the letters "i" (with its dot) and "u" (with its accent) under it by the sharp's thin tails: by ink only 33% of the stroke lies in the letters' band (44% counting the dot and accent), the rest is the sharp. The one row that covers the line (`obs:148383`, `sempre A`, OCR rectangle [1613,1247,1871,1330], 25 letters named) refuses it as `bigger_than_a_letter` -- right, it is mostly a sharp -- so NO row names it and the row's own `boxes_left_out` lists the rest box at 0.0. There is no second detection of this line on staff 5/6 (the 21 no-letter rows of p8 are on staves 7/8). The detector never boxed a sharp on that ink: it boxed the blob `clefG`, `dynamicF`, `restQuarter` (glyph/8/0/6/14/2, 0.68) and `dynamicF`; the page accidental reader filed no claim on it (no `accidental` row in the window either arm). OFF, the rest was refused only because its BOX stood wholly inside the OCR rectangle (`rest_is_not_a_rest` decided true, reason `claimed_by:word`, the word row among its `used`: the claimed-register consult, family_precision `adjudicate_rest_is_not_a_rest`). ON the claim is the tight bounds [1618,1294,1861,1327]: the register asks what share of the box's ink is inside (about a third) and does not refuse; `ink_owner.ask` holds a stroke only if ALL of it is inside the area (2823 starts at y 1242) and no row names it; `_rest_on_an_accidentals_ink` needs an accidental claim that does not exist; `letter_look_cover` is `missing` (the second look has no dynamic letter here). Nothing left to refuse it, so it is decided a rest (`rest_is_not_a_rest` decided false, `used` the box only), `duration` quarter. The same blob's shortened neighbour is the 5d effect already reported.
Process lesson: OFF was right by accident. A rectangle refused a mark by box position, and the tight claim (5d) removed the accident. The real fault stood in both arms: a printed SHARP, fused to letters, was boxed as three other things and never read; no reader asks "is this ink a sharp". Stage 5d's "a claim is the ink it names" is correct; what it exposed is that a stroke SHARED by letters and a note part is named by nobody.

**Count (all five pages, ON record; a stroke the word row refused as `bigger_than_a_letter` or `off_the_words_line`, not a stem, head, staff line or one an earlier word holds).** Litolff p2 5, p4 4, p8 4, Brahms p5 4, p8 15 (plus `touches_a_stem`: p2 2, p8 4, Brahms p5 7, p8 6, all by stem or flag). Of these a verdict that differs ON from OFF on a box over the same ink: Litolff p8 stroke 2823 only (rest, and the head's `claim_narrowed:word` -> decided, the 5d gain); Brahms p8 stroke 1565 (the three `p` of `Ppp` joined into one 137 px stroke): the box `glyph/8/1/10/4/4` goes from `claimed_by:word` to a decided note head (B1 quarter) -- but the file is the same in both arms (notes 309 = 309 on that page, no host for that box either arm), why it is not written NOT TRACED. Litolff p8 strokes 2314, 2322, 2354 (sharps fused to letters of the first `sempre`) have a real `accidentalSharp` box and read fine. No other page has a changed verdict. Written ON and not OFF: ONE mark, the rest.

**Rule that would close it (musician's words, ours, not Sean's).** A sharp printed beside a note is the note's; where its ink runs into the letters of a word under it, that ink is BOTH marks' and neither a rest, a clef nor a dynamic is ever read on it. Never a rest on ink that is a word's letters or an accidental's. The first guess ("everything in the word's line between its first and last letter is the word's unless a note part") does not close it: by ink 67% of 2823 is the sharp, so it is a note part, and naming the stroke whole would give the word a sharp (and the register would then refuse the ink of any later accidental box on it). The same guess WOULD name Brahms 1565 (letters joined to letters, all in the line), which is the one case it fits.

**Why no fix here.** The rule needs a consumer that knows the stroke is shared: the page accidental reader reading a sharp out of fused ink, or `accidental_rest_finding` / the ink-owner gate refusing a rest on ink a row marks as shared. Both are fenced (ink_owner.py, the readers); the word row has no field they read, so a field added in `word_ink_5c` would connect to nothing, and a larger claim `value` to cover the box would be a cut-off tuned on this one stroke (it would also hold the heads' lower ink pieces). Proposal for the owner of those files: the word row files `own_ink.shared` (strokes refused as bigger than a letter that lie mostly outside its line and touch a named letter); the rest verdict refuses a box whose ink is mostly such a stroke; the sharp is a separate reader's job (ROADMAP: sharp fused to letters, boxed as clef/dynamic/rest).

**NOT VERIFIED.** The 33% / 44% is measured on the fixture's mask of this one stroke; masks of the other 32 strokes are not in the records (counts above are by the row's refusal reason and verdict, not by ink). That the sharp is unread in the file (no accidental row on it, in either arm; the half note's pitch not looked at). Why Brahms p8's `ppp` head is not written. Sean has not judged any of these marks.

## Stage 5f (2026-12-02): the sharp fused to "i" and "u" of `sempre piu p` (Litolff p8) -- why no reader looks at it; no code

Branch `lane-2.378-s5f` (5e merged in; base main 9d71ce490). STAGED GATHER. READ ONLY on the short check's saved records (`land-on/short/work/litolff.{on,off}.*`); one page image (Litolff PDF page index 8 at 600 dpi) for the pixel probe; no gather, no run in that worktree. Crop: `out/print/fused-sharp-p8/litolff_p8_bar93_head_orange_stroke2823_blue.png` (orange = the half note's detector head box, blue = page stroke 2823's box, both drawn at their own size; scripts beside it).

**Cause and lesson.** The accidental readers do not fail on this sharp, they never see it. Page stroke 2823 is ONE uncut `blob` (4.58 x 2.20 spaces, 753 ink px, the only stroke of its component): the stroke map did not cut the sharp from the "i" and the accent of "u" under it. The own-ink accidental reader (`page_accidental_ink.read_page`) seeds only on strokes of kind `vertical`; its filled-sharp reader (`sharp_stacks`) starts only from strokes that carry `joined_to` (parts the map CUT from one fused piece), and an uncut blob carries none -- both skip it with no refusal counted (a stroke that is not a seed has no reason row; that is why the record shows nothing). Past that, it would also fail on size: 4.58 sp against the stack's 1.5 x glyph = 4.19, 2.20 sp wide against 2.0. The detector gave no `accidentalSharp` box (it boxed `restQuarter` 0.68, two `dynamicF`, `clefG`), and the box reader needs a box. The three sharps that read (2314, 2322, 2354) differ in one way: the detector drew an `accidentalSharp` on them (0.68 on 2314 [1591,1242,1613,1287]; 0.59 on 2322 [1596,1552,1614,1567]; 2354 is a 4x8 px piece of 2314's sharp) and they are sharp-sized (2.85 and 2.98 sp tall), so the box reader owns them and the ink reader's `already_boxed` leaves them alone. Process lesson: a clean mark read elsewhere by BOX is read here by nobody, because the ink reader that is the only safety net for a missing box is built on pieces the stroke map has already cut; where the map cannot tell (fused to letters) it keeps the piece whole, and the finder, written for cut pieces, has no entry for a whole one. The net has a hole exactly where the box is also missing. 5e named the stroke "shared by letters and a note part"; the cause upstream of that is the uncut piece.

**1. What is written (OFF arm file, `litolff.off.musicxml`, P8 bar 93, `glyph/8/0/5/14/1`).** Half note, pitch C4, no `<accidental>`, no `<alter>`; the part's key is three flats (fifths -3, set at bar 1, no later key change on P8), which gives C natural, so the file says C natural and the print says C sharp (the sharp stands before the head, the head sits on the first ledger line below the staff: detector ledger boxes [1813,1263,1850,1269], head y 1254-1271 against the staff's bottom line at y about 1248, 1.1 sp lower). That is a WRONG PITCH written. It is blue, but for another reason: OFF the blue note carries `claim_narrowed:word` on `notehead_is_not_a_notehead` (the head is held only as "symbol" against "word_ink"); ON it carries `far_head_ledger_unread` on the pitch (candidate C4 from the box centre, no rungs read). Neither mark says "a sharp may be missing"; the ON mark is a pitch guess, so the musician is told to look at the pitch, the OFF mark is told to look at the head. The two arms write the same C4 and no accidental. Not silent-plain: blue in both arms; but the blue gives the musician no hint of the accidental.

**2. What the ink readers measured.** Nothing: no seed, no refusal row (above). What they WOULD have measured, run by hand on the real pixels (`probe_shape_on_real_pixels.py`, `accidental_shape.classify`, the family's own corner windows): the sharp's own ink cut by eye (x 1797-1820, y 1245-1295, the letters below 1295 left out) reads sharp, bottom-left 0.96, top-right 1.00, margin 0.36 (staff line rows 1247-1251 erased: 0.36); the whole stroke box reads sharp too, margin 0.24; control that fails: the half note's head box with no sharp reads "sharp" at margin 0.07, so the shape check alone has no room there and the finder's other grounds (size, hollow cells, note beside it) must stay; the read sharp 2314 reads sharp, margin 0.40. So the family reader could name this ink a sharp from its own pixels; the finder never offers it.

**3. How rare.** A proxy count from the OFF record (ours, loose: an uncut `blob` 3.4-6.0 sp tall and 1.4-2.8 sp wide, a detector head at least 0.25 within 2.5 sp to its right at its height; Litolff p2, p4, p8): ONE stroke, 2823. There is nothing else on the three pages to measure a cut-off on, no judged mark of this kind, and Sean has not seen one.

**4. The rule that would close it (musician's words, ours, not Sean's).** A sharp is printed just before its note, about three spaces tall; where its ink runs into the letters of a word beneath it, the sharp is still the note's, and only its own ink is claimed. Never a rest, a clef or a dynamic on ink that is a sharp's; never the letters' ink given to the sharp. To close it two things are needed: (a) the ink map cuts the sharp from the letters (or the finder takes the sharp's own upper part of an uncut blob), `stroke_map.split_pieces` / `page_accidental_ink.sharp_stacks` and `read_page`'s seed condition; (b) a claim that names the sharp's part of a stroke the word also holds (5e's `own_ink.shared`, which no reader reads yet). **NOT BUILT, and why:** (a) is a cut of one stroke into two by a number measured on this one stroke (N = 1 on three pages, no judged mark: rule 7 "the cases that exposed a fault are evidence, never the rule"; page-accidental-ink's own cut-offs "only narrow"); it is not a few lines (it needs the mask, a cut row, and a claim over part of a stroke, which (b) leaves nobody to consume), and a claim by whole stroke would hand the letters "i" and "u" to the accidental. The functions are `page_accidental_ink.py:read_page` (seed: `s.kind != "vertical"`), `page_accidental_ink.py:sharp_stacks` (entry: `not getattr(s, "joined_to", None)`; size: `STACK_H_MAX_FRAC` 1.5, `STACK_W_MAX_SP` 2.0) and, for the cut, `stroke_map.py:split_pieces`. No other lane's diff touches `page_accidental_ink.py` (lane-2.386 does not); `ink_owner.py`, `clef_pagewide.py`, `barline_ink.py`, `family_precision.py` untouched.

**A cheaper step that needs no cut-off (proposal, not built):** where a head's left ink is a stroke the reader could not seed and no accidental box exists, the head's pitch is written with a "possible accidental on unread ink to its left" candidate in the blue note, so the blue mark says what to check. That is a labelling change in EXPORT/ADJUDICATE (rule 8: "cannot tell" is not "no accidental"); it belongs to whoever owns the far-head ledger mark (`far_head_ledger_unread`).

**NOT VERIFIED.** That the stroke map's cut is why the blob is whole (read from the record: one stroke in its component, no `joined_to` recorded; the map's own refusal for it was not traced). The `classify` probe masks are cut by eye from a fresh 600 dpi render with staff-line rows blanked by hand, not the pipeline's erased raster. That the ON-arm file's C4 is wrong in the same way (read from the saved xml, not re-exported). The ledger-line reading of the head (C4) is mine from the detector's ledger boxes and the crop, not judged by Sean. Whether any other plate holds a fused sharp of this kind (Brahms and the other Litolff pages not counted).

## Stage 5g (2026-12-02): the Brahms p5 slur lost with `OMR_WORD_OWN_INK` ON -- the cut of an instrument name fell through its last letters

Branch `lane-2.378-s5g` (from origin/main 9d71ce490). STAGED GATHER (the word row), seen at ADJUDICATE (the page arc binder). No gather, no replay, no lock: the saved landing-run records (`out/lane-report/land-on/short/work/brahms.{on,off}.*`, read only), one 600 dpi crop of the page. Flag `OMR_WORD_OWN_INK`, default OFF; OFF unchanged (`_own_ink` runs only ON).

**Cause and process lesson.** The slur is one printed curve that runs over the line break (Brahms p5, system 0 staff 3 -> system 1 staff 3, Fag.). Its reading is the same in both arms: identical `system_arc` and `page_arc` rows, the same two heads written, the same `arc_kind` (slur). The FIRST row that differs is the page binding of its system-1 piece (`arc_kind` of `glyph/5/1/3/0/6`, and its twin `glyph/5/1/2/0/9`): OFF `left: edge` (nothing stands left of the arc's left end, so EXPORT may join it to the right-edge piece of system 0), ON `left` and `right` both `unbound: one_head_both_ends` (candidate `glyph/5/1/3/0/0`), `why: end_unbound`. `page_arc_bind.closest_binder` says "edge" only where no usable head AND no unread head-shaped ink stands at or left of the arc's end on its staff; in ON one blob does, `arc_claim.unread_head_ink` stroke 387 (x 548-579, y 4787-4809, staff 1/3, a blob touching strokes 361/366/377): it is the lower bowl of the `g` and the full stop of the instrument name `Fag.` The left end then binds the closest note, the same head as the right end, and "one head at both ends" refuses the arc, so `_across_system_spans` finds no left-edge piece and writes no slur from either note. The head, its bar and its voice are untouched: every `notehead_is_not_a_notehead` and `glyph_owner` verdict of the two staves is identical between the arms (only row ids differ); both notes are in the file in both arms.
Why stroke 387 is unread: it was held by the OLD claim (the OCR rectangle [456, 4762, 587, 4833] of `Fag.`: `unread_head_ink` leaves out ink whose centre stands in a claimed area) and the tight claim of stage 5d (the bounds of the letters the row names, [458, 4762, 535, 4818]) no longer covers it, since the letters rule never NAMED the `g`: `name_letters` cuts an instrument name's rectangle at "the staff's start", and the gather took that as the leftmost start of ANY staff in the system, less a third of a space. One staff of system 1 (staff 5) starts at 537 (`staff_extent`), 100 px left of the other thirteen (578-643, most 639): cut 528.75, the `g` starts at 540, so its strokes were not even looked at (`refused {}`, `near []`). Lesson: stage 5 made a word's ink honest and 5d made its CLAIM the ink it names, which turned the cut's one bad number from harmless (a rectangle covers a missing letter) into a hole the next reader falls through; a claim that is "the named strokes" is only as good as the rule that names them, and a count of what a word NAMES against what the OCR rectangle HELD (here 8 strokes against 13) would have shown it on the first page. Process: the landing run's two-on arm separated the switches (the slur is the word switch's) but "the arc rows are identical" was read as "the loss is in export"; the arc's PAGE BINDING row, one row later, was where it differed.

**Other arcs in the same state.** Brahms p5 and p8: this one slur only (two `arc_kind` pieces of it; 1687 arc_kind rows compared, 2 differ in page binding). Litolff p2, p4, p8: 807 rows, 5 differ, none a lost edge: p2 `glyph/2/0/8/0/4` tie goes `unread_ink_at_end` -> `system_edge` (ON gains the p2 tie, the header switch's, also in two-on); p4 four slur pieces change only which refusal they carry (`continues_in_another_curve` / `nearer_note_on_another_staff`, unbound in both). So no other arc is in this state and merely happens not to change the file. The freed ink is wider than the arcs: unread head-shaped blobs standing only in ON: Brahms p5 2 (387, and 442 = the same end-of-name blob of `K-Fag.`, staff 1/4), Brahms p8 1 (236, staff 1/3, x 570), Litolff p4 1 (658, staff 0/3), Litolff p2 and p8 none (3 and 2 fewer). Only 387 touched an arc's end.
**How general the cut was.** The old cut moved the effective cut (rectangle right edge or cut, whichever is left) on 43 of the 50 instrument-name rows of Brahms p5 / p8 and on 9 of 38 of Litolff p2 / p4 / p8: on Brahms p5 every name was cut at 524.8 / 528.8 (one staff starts at 533 / 537 in each system), on p8 at 535.8 / 591.7; names run to 561-621. Most of the names lost their last letters or stop from the word's claim without any visible effect.

**Fix (`word_ink_5c.label_clip`, one call in `gather._own_ink`, inside `OMR_WORD_OWN_INK`).** THE RULE, as a musician says it: an instrument name stands left of the staves; its letters run up to where the system's staves start -- where MOST of them start, so one staff whose lines were found early or late decides nothing; NEVER a bar's music. The cut is the MEDIAN staff start less a third of a space (the leftmost start where fewer than three staves). I first built "left of the staff the name stands by" (the staves whose lines are within two spaces of the rectangle) and measured it on the real Litolff p4 system 0 before building the control: there the `Fl.` and `Fag.` staves themselves start LATE (1133 and 1103; the other nine at 341-351), so their own start would let `Fag.`'s 456 px rectangle run over bars 1-2 again (stage 5c's case B). The median keeps 339.75 there (cut 339.75, rectangle 265-721) and 631 on Brahms p5 system 1 (names end at 610 at the most). Boundary measured on both sides: Brahms p5 starts 537 / 578-643 (median 639) against Litolff p4 sys 0 1103, 1133 / 341-351 (median 348).
**Control (real ink, `test_word_ink_2_378_s5g.py`, 6 tests, fixture `data_word_ink_2_378_s5g.json.gz` cut by `stage5g_fixtures.py`).** The strokes' own rows are the saved record's `page_stroke` rows of Brahms p5; the pixels are one crop of the page (a stroke's mask is the dark paper inside its saved box; touching strokes share ink: the letters rule only asks how much of a stroke lies in the rectangle). SEEN FAILING FIRST: with the old cut (528.75) none of strokes 361, 366, 377, 387 is named and none is even refused; with the median cut all four are named (and 362, 423, 453, the rest of the `g` and the stop), the tight claim is [458, 4762, 588, 4835] and holds 387; `K-Fag.` names stroke 442; every named stroke stands left of the cut; Litolff p4's real starts keep the cut at 339.75, left of the 721 rectangle; fewer than three staves use the leftmost. Stage 5 / 5c / 5d tests: 29 still pass. `python3 -m tools.omr.staged.check`: TOTAL status ok.

**Crops** (`out/print/brahms-p5-slur/`, copy at the loving-hellman worktree): `a_slur_start_sys0_staff3.png` (the slur's system-0 end, thin blue box = the page arc's own traced box [5327.4, 1195.6, 5496.0, 1236.5], ordinal 192), `b_slur_stop_sys1_staff3.png` (its system-1 end, blue = the page arc's traced box [909.5, 4648.7, 982.7, 4671.7], ordinal 33; green = stroke 387, the ink of the `g` / stop of `Fag.` that the tight claim left over).

**NOT VERIFIED.** No re-gather: that the slur is written again with the switch ON (the mechanism is shown on the saved rows and the real strokes; the whole chain through ADJUDICATE and EXPORT is not run); that the fix names 236 (Brahms p8) and 658 (Litolff p4), which I did not look at; that the fix moves nothing else on the 43 Brahms names (their letters named are more, never fewer: not counted). The masks of the control are bounded by the saved boxes, not the page map's own masks. Staff 5's start at 537 (the cause of the early minimum) is a staff-line reading I did not examine; the median makes it harmless but it is a detector / staff finder fact. Another source of "unread head-shaped ink" next to a word (a dynamic's letters, a bar number, a heading keep the OCR rectangle, `word_ink.SOURCES`) was not looked at.

## Word switch proof (2026-12-03): `OMR_WORD_OWN_INK` ON against OFF on the 5g tree (`lane-2.378-word-proof`, 1a9a7790e)

STAGED, GATHER (re-gathered, master cells, shared detector cache). Arms: ON = `OMR_HEADER_OWN_INK=1, OMR_GATHER_LEDGER=1, OMR_WORD_OWN_INK=1`; OFF = the saved "two-on" arm of the landing short check (`land-on/twoon/work/<plate>.on.*`, the same three switches with the word switch 0), copied READ ONLY. Pages: Litolff 2, 4, 8 (page 1 loaded, not counted), Brahms 5, 8 (page 0 loaded) from `short-sample.json`. Like with like: `git diff b2cfea3bd origin/lane-2.378-word -- tools/omr` is only the word step (gather.py one call, word_ink.py, word_ink_5c.py, the 5g test and fixture; word_ink.py's default is OFF here, and the OFF arm named the switch 0 anyway). Files: `out/lane-report/word-proof/` (run.sh, gather_on.py, cases*.py, crops*.py, report/report.txt, unjudged.txt); crops `out/print/word-proof/` (copy in the loving-hellman worktree).

**Cause and lesson.** The word switch makes a word claim only the ink it names; what the word's rectangle used to hold is then free for the next reader. That frees what was wrongly held (five wins below) and also frees the sharp fused to the letters under the half note of "sempre piu p", which a reader then takes for a rest. Lesson: a claim that shrinks to the true ink must be proved on the ink it frees, not only on what it keeps; the proof is the crop of every changed place.

**1. File changes (ON against OFF).**
* Litolff (2, 4, 8): rests +3 -2, accidentals +1, note values ~1, pitches ~2, blue marks -3. Notes written 2255 -> 2258 (rests included); notes not written 851 -> 848. Ties, slurs, dynamics, articulations, words: no change. Red bars 56 -> 56.
* Brahms (5, 8): words +1 only. Red bars 34 -> 34; notes not written 929 -> 929. Slurs 156 -> 156 (same host set), ties 340 -> 340.
* Dynamics: Litolff 180 -> 180, Brahms 51 -> 51.

**2. Sean's judged answers.** Litolff 227 tiles, Brahms 226: right->wrong 0, right->narrowed/gone 0, wrong->right 0, unwritten->wrong 0, invented->removed 0 (LANDING CHECK line of the report). Changed places no tile of his covers: 10 on Litolff, 1 on Brahms (all cropped below).

**3. Red bars.** Only the count is in the arms' symbols (Litolff 56/56, Brahms 34/34); the per-bar list is not saved, so "each new bar" is NOT VERIFIED (count unchanged; none added net).

**4. The named cases.**
* Brahms p5 slur start 5/0/3/7 (note .../8 starts, m15) and stop 5/1/3/0 (note .../11 stops, m16): WRITTEN in both arms; the 5g cut fixed the loss. Crops K1, K2: the slur is printed arching over its notes at both ends.
* Litolff p8 "iu" quarter rest (glyph 8/0/6/14/2, bar 93 of the new numbering): STILL PRESENT in ON, absent in OFF, so the known open fault stands. Crop G: the box holds the sharp fused to "i" and "u", not a rest. Consequence, crop H: the A half note under it (8/0/6/14/9) is written as a quarter (was half) and the "pp" dynamic is attached to the rest.
* Litolff p8 half note beside the sharp (glyph 8/0/5/14/1, printed bar 119, written as bar 93 of the new numbering, P8): WRITTEN in both arms (C4 half, blue). The SHARP is written in neither arm (known: the sharp is fused to the letters, 5f). Crop I.
* Litolff p4 bar 49 bassoon chord heads (glyph 4/0/3/0/7 and /10): WRITTEN in both arms. In ON their blue flag is gone (3/0 heads x2 and the 3/1 head: blue -3). Crops E1, E2, F show clear half-note heads; whether the READ promotion is right is not judged by Sean.
* Litolff p1 metronome note: NOT a note in either arm (the page-1 host set, 253 hosts, is identical; none above staff 0). Crop L: the half note after "Allegro con brio." is outside every written host.
* Litolff p4 whole rests staff 0 bars 2 and 4: GAINED (4/0/0/1, 4/0/0/3). Crops A, B: a whole rest hangs under the second line in each bar, as printed. The natural at bar 50 (4/0/3/1): GAINED (note A-12 -> A2 with the natural written). Crop C: a natural stands left of the head. Bar 51 head 4/0/3/2 A-12 -> A2 (tied from bar 50). Crop D.
* Slurs or ties lost or gained anywhere: none (host sets identical, counts equal).
* Brahms p8 8/1/10/4: a `words` row "unread note" gained on a dotted half head under "ppp" (staff 10, bar 43); the dynamic p was already there. Crop J: the print shows a real note, so marking it unread is true; nothing invented.

**5. Verdict.** 0 judged right->wrong; every named case behaves as the earlier reading said; the only new fault is the one already open (the "iu" rest and the shortened half note), now seen on the 5g tree too. Word switch stays OFF until that fault is closed.

**NOT VERIFIED.** The red-bar identity per bar; the OFF arm was read on tree b2cfea3bd, not re-read on 1a9a7790e (the diff between them is word-step only); the p4 blue->READ promotions and the bar 51 pitch carry are my reading of the crops, not Sean's; page 1 and the Brahms page 0 context pages are not counted; whole-movement not run; the crop of the p1 metronome box is placed by eye.

## Stage 6g (2026-12-03): the slur trace, the arc claim, the wedge read and the hairpin claim are on the one driver

Branch `lane-2.378-s6g` (off main 24a05010d; not on main). PATH: STAGED GATHER. Flag `OMR_GATHER_LEDGER_EARLY`, default OFF. OFF = today's call lines (the `else` of each `if page_pass.early_enabled()` in `gather.gather()`); ON = the same four calls made through `page_pass.run_early` on those same lines. No reader body, claim row or fenced file changed. Files: `page_pass.py`, `gather.py` (four call sites), `tests/test_page_pass_2_378_s6a.py`, `docs/flags-2026-09.md`, `stage6g_run.sh` / `stage6g_proof_main.py` / `stage6g_compare.py` (the page proof).

**Cause and process lesson.** Stage 6a made the driver the one list of the page-wide claims, but four page-wide readers stayed on call lines outside it, because each stands where the driver cannot yet run (the trace erases ink the cell readers would read; the wedge read stands between the dynamic letters and the direction words). So the list that states the order stated only part of it, and the ledger met the arc and hairpin claims only as one lump ("before the pass"), never as steps. Lesson: a reader that cannot MOVE can still be LISTED and called through the driver on its own line; the list and the ledger then name every claimant, and the later move is a one-line change. Second lesson: a ledger that absorbs "everything not yet seen" at its first call hides which reader filed what; the arc and hairpin were in the ledger on the OFF arm too, only unnamed.

**What the driver now lists.** `CALLS` gained `gather_system_arcs`, `gather_arc_claim`, `gather_wedge_boxes`, `gather_hairpin_claim`; `EARLY` lists them with the barline claim (the barline stays a direct call). The trace and the wedge read are finds placed before their claims. New needs: arc claim after the trace; hairpin claim after the wedge read; direction words after the wedge read (they subtract every detection). `RESULT_ATTR` hands the trace's return value to the arc claim through the `Ctx`. The plan reads: barline, trace, arc claim, wedge read, hairpin claim, clef, ... as `gather()` does.

**Rule, in plain words.** Every reader on the page-wide pass is called from the one list, in the list's order. Never: a call moved across the arc erase or across the direction words; a reader body edited; a claim row changed.

**Controls (can fail).** The plan's early steps equal `gather()`'s call lines by AST; a planted swap (hairpin claim before the wedge read) breaks the equality. Refused with both names: arc claim before the trace, hairpin claim before the wedge read, wedge read after the direction words (also through a written order that files the hairpin after the words). Each `run_early` sits in the `if` whose `else` holds the old call line; each driver call passes the call line's own arguments (AST). `run_early` keeps the trace's return, files the arc claim on the ledger, and the pass that follows carries the same ledger (same page map and same log; a second log never inherits it). `test_page_pass_2_378_s6a.py` 28 + new tests pass; with `test_claim_order_2_378`, `test_claim_order_bench_2_378`, `test_header_ink_2_378_s4e` 91 pass; flag-docs and flag-direction tests 10 pass; `tools.omr.staged.check` TOTAL open=261 ok (main: 261).

**Page proof, Brahms p8 (index 8), dpi 600, `--weights auto --route-weights`, master cell map, one gather per arm under the lock** (`out/lane-report/s6g/`, summary.txt). Compared: the whole saved record (every row of observations 37283, abstentions 3970, verdicts 11203, and the other sections) key by key with run-time stamps and the flag's own env-override entry set aside (wall, RSS and `ms` timings); and the exported MusicXML byte for byte. Result: records identical row for row; MusicXML 174895 bytes, sha 1fefec5aedfc on both arms, BYTE-IDENTICAL. Ledger probe (read-only wrapper, `stage6g_proof_main.py`): ON arm, before the clef step the ledger has steps `gather_system_arcs, gather_arc_claim, gather_wedge_boxes, gather_hairpin_claim` filed as their own entries (OFF: one "before the pass" lump); the holds are the same in both arms (first-holder strokes arc 358, barline 25 before the clef; rows arc 143, barline 528, hairpin 79), and the same again before the direction words and the page claims.

**Seen on the way (another lane's, nothing changed).** On Brahms p8 the hairpin's 79 claim rows hold NO page stroke on the ledger (first holders show arc and barline only): the hairpin claim names no page strokes, so the ledger cannot say who holds a hairpin's ink. That is for the lane that makes the ledger read (6f / the arcs-and-hairpins page claim), not this one.

**NOT VERIFIED.** One page, one plate (not Litolff, not the whole movement); the arc-held-before-header-steps evidence is the ledger's own counts, not Sean's reading; with `OMR_GATHER_LEDGER` OFF and the early flag ON only the routing is covered by unit tests, not by a gather; the ROADMAP row and `version_memory.md` are not updated (left to the manager: the 2.378 row is one long line other lanes edit).
## Stage 6h (2026-12-03): the bench's saved pages are re-saved, and the replay says "cannot tell" where a page cannot answer

STAGED GATHER (the re-save) and the stage 4b replay. Branch `lane-2.378-s6h`.

**Cause and lesson.** The replay's saved pages (`lane-2.369-r3-slices`, cut 2026-12-01 from the 11-27 night record) were saved before the ink checks: their `glyph_strokes` rows carry no `page_ink`, so the ink-owner gate (2.373) answers "missing" for every box it is asked about and decides nothing. On 12-02 the replay of the word switch on Litolff p4 therefore said "nothing lost" while a real page read lost a chord head: it could not ask the question and printed the silence as an answer. Lesson: a replay built from saved rows tests only the rules whose facts were saved; a saved page must say when it was saved, and the replay must count what its rules could not see and refuse (CLAUDE.md rule 8), not let "no change" stand for "could not tell".

**Diagnosis checked (10 min, before building).** Old Litolff p4 slice: 3,180 `glyph_strokes` rows, `page_ink` on 0 (Brahms p5: 4,795 rows, 0). Live replay count on it (arm env, `OMR_WORD_OWN_INK=0`, below): the gate was asked 1,224 times and answered "missing" 1,224 times (accidental 104, dot 9, head 984, rest 127). On that slice the word-switch arm's exported file is byte-identical to the saved one: the false "nothing lost", reproduced.

**What changed.** `claim_order_replay.py`: `--slices DIR` (a root holding `<plate>/p<N>`); default = `lane-2.378-slices-20261203` where it holds the page, else `lane-2.369-r3-slices`; the printed header names the set, its date, its commit and `page_ink` on N of M boxes. Each arm's child counts every `ink_owner.ask` answer (`install_gate_counter`, a wrapper; the answer passes through unchanged); `verdict()` is CANNOT TELL if any arm answered "missing", wrote no count, or the slice holds `page_ink` on 0 boxes; it is printed first and last, written to `summary.json`, exit code 3. Two small edits to `claim_order_bench.py` (outside the lane's named files, needed because the child reads its slice there): `SLICES` reads `BENCH_SLICES`, and the child writes `<stem>.gate.json` when `BENCH_GATE_COUNT=1`. No reader function changed, no new flag (the two env names are the replay's private channel to its own child).

**Re-save** (`benchmarks/claim-order-2026-12/stage6h_resave.py`; tree 9aa15d8d1 = main 24a05010d + this lane's replay change; master cell map, shared detector cache, every switch at main's default; each plate's loaded pages gathered together as the night record did). Saved to `library/_shared-records/lane-2.378-slices-20261203/<plate>/p<N>` with a stamp (date, commit, source, gather seconds); the old directory is untouched.
* Litolff pages 1 (context), 2, 4, 8: 730 s for 4 pages = about 183 s per page; `page_ink` on 2774/2774, 3180/3180, 2502/2502 boxes (p2, p4, p8).
* Brahms pages 0 (context), 5, 8: 1,698 s for 3 pages = about 566 s per page (machine load 5-6 beside other lanes); `page_ink` on 4795/4795 (p5), 2771/2771 (p8).

**Control (Litolff p4, `replay litolff 4 --env OMR_WORD_OWN_INK=0 --slices <set>`; the default is ON, so env = word switch OFF against saved = ON; files `out/lane-report/s6h/control_{new,old}.log`).**
* NEW slice: gate asked about 1,225 times per arm, "missing" 0 (all arms); verdict "can tell"; exit 0. The switch OFF arm differs from saved: rests +2 -2 (the two staff-0 whole rests of bars 1 and 3 lost, as the word proof gained them with the switch ON), blue marks +3 (the bassoon chord heads 4/0/3/0/7, 4/0/3/0/10 and 4/0/3/1/3, the ones the switch ON makes plain). The replay now sees what the real page read saw. Sean's judged marks 32 and claim tiles 20: right->wrong 0.
* OLD slice, same command: "CANNOT TELL", gate "missing" on 1,224 of 1,224 asks, exit 3; the arm's file is byte-identical to saved (the old false answer, now refused).

**Tests.** `tools/omr/tests/test_claim_order_replay_6h_2_378.py` (8, tiny temp fixtures, no library): set choice and fallback, a named root never replaced by another, slice facts and header, cannot-tell on "missing", on a count not written (rule 8) and on a slice with no `page_ink`, the counter passes answers through. With the neighbouring claim-order, page-pass, header-ink and structure-layer files: 110 passed.

**NOT VERIFIED.** The re-saved pages were gathered once; a second gather of the same page was not compared with it (the earlier lane noted far-head rows can vary with the page set; the page sets match the sample's loaded pages). On the new Litolff p4 slice the re-read control is not row-equal for two header pairs (`cv_claimed_register:claimed_area:clef`, `cv_page_arcs:page_arc`) though its exported file is byte-identical to saved; not traced. The other saved pages in the old directory (Litolff 3, 5-7, 9-16; Brahms others) are still old and will answer "cannot tell". Whole-movement not run; fast tier not run beyond the files above.

## Stage 6j (2026-12-04): work down the open items 2.378 added -- 261 on main, 242 here (240 before 2.378)

**Cause.** `python3 -m tools.omr.staged.check` was not run at a landing: each 2.378 stage landed on its own gates (fast tier, its own controls) and the check's number was never part of one, so 21 open items arrived with nobody looking at them. Most were not 2.378 leaving a value unread. They were the DERIVED CHECKS going blind to 2.378's new shape: a driver that calls its readers through a table of late-bound names, a flag flipped ON whose old text stayed in the module docstring, a bench whose output file name contains a detail key's name, a GATHER function that reads what another GATHER function wrote. A derived check that cannot see the new shape reports a wiring that works as a wiring that does not (13 of the 21), and a number that moves for that reason teaches nobody anything. **Process lesson:** the open-findings number is read BEFORE and AFTER every landing that adds a module under `staged/` or turns a flag ON, and the landing names which of its items are real (the lane's own) and which are the check's blindness; a flag flip is a change to the check's answer (`reach_live`, `flow_map` stale text), not only to the pipeline's.

**Attribution** (checked at `6ba9d1a4b`, the commit before 2.378's first line on main, against this tree; per-item list from the checks' own functions, line numbers stripped): 240 before, 261 on main, 242 here.

| group | before | main | here | whose |
|---|---|---|---|---|
| `reach_live` | 3 | 16 | 3 | 2.378: 13 (the driver ON by default, read as OFF) |
| `flow_map` stale text | 1 (`clef_pagewide`) | 2 (`header_ink`, `page_pass`) | 0 | 2.378: 2 added; the `clef_pagewide` one left in another lane |
| `source_text_tests` | 50 | 53 | 50 | 2.378: 3 (`test_claim_order_2_378`, `test_claim_order_marks_2_378`, `test_page_pass_2_378_s6a`) |
| `wiring` DETAIL `Q.CLAIMED_AREA.*` | 0 | 4 | 3 | 2.378 stage 4c: `overlap`, `refused_near`, `twins`, `key_stem` |
| `wiring` CLAIM deciders line | 0 | 1 | 1 | 2.373 (landed after the 2.378 base); left alone |
| `reach` `document_identity` | 1 | 0 | 0 | 2.372, closed |
| `wiring` `Q.DIRECTION_WORD.gate` | open | STALE (check BROKEN, exit 2) | open | 2.378's bench and replay |

**Fixed (the cause each time).**
* `reach_live` +13 (`clef_seed`, `direction_word`, `key_change_group`, `keysig_*`, `margin_label`, `meter_*`, `page_arc`): `page_pass.CALLS` calls each reader as `_g("name")(...)` / `_m("mod", "name")(...)`, a call `flow_map` could not follow, so with `OMR_GATHER_LEDGER` ON by default the only call it saw was the `else` branch (default OFF). `flow_map` now follows a late-bound lookup (`return getattr(<module>, <last parameter>)`) in a module-level table of lambdas to the function it names, called by whichever function of that module indexes the table (`run_page_pass`, `run_early`). It is the real edge, not an exemption. Controls (`test_flow_map_2_331.TestACallTableIsACallByWhoeverIndexesIt`, a throwaway tree): a reader the table names is filed by default; one only the OFF branch calls is behind the flag; with the driver behind a default-off flag its readers are too. The three left (`dynamic_band_position`, `meter_ocr_at_bar`, `second_hollow`) are the same three as before 2.378.
* `flow_map` stale text +2: `header_ink.py` and `page_pass.py` module docstrings said "default OFF" for flags the code returns ON; the text is corrected.
* `wiring` `Q.CLAIMED_AREA.key_stem`: `header_ink.stem_from_by` reads it, in a GATHER file, and the DETAIL question took any GATHER mention for the write site. It now counts a later function of the file that reads `<row>.detail.get("k")` / `["k"]` (directly or through a name bound from `.detail`) for a quantity the file names, and never the function that writes the key. Measured: it closes this one key and no other of the 88. Controls in `test_staged_wiring.TestAGatherFunctionReadingARowsDetailIsAReader`.
* `wiring` STALE `Q.DIRECTION_WORD.gate` (the check read BROKEN, exit 2, on main): `claim_order_bench` and `claim_order_replay` name `<stem>.gate.json`, and the DETAIL scan reads `.gate` anywhere as a mention. Both are instruments (test tooling, `reach.NOT_A_STAGE`), so each now declares `DERIVED_CHECK = True`, as `trace`, `capture` and the review viewer do. The gap is open again where it was before 2.378 (its entry in `KNOWN_GAPS` stands) and the check exits 1, not 2.
* `source_text_tests` -3, each replaced by a behavioural test: `test_claim_order_2_378` swaps two calls in a `gather()` written from the real derived sequence into a temp file; `test_claim_order_marks_2_378` re-executes `stage6_count` with `claim_order.mark_of` patched (derived, not typed) and imports the deciding modules in a fresh process to see the counting module is not loaded, and `test_claim_order_settle_2_378` runs the settle of the real rows with every mark scrambled, every `of_record` flipped and `mark_of` / `same_mark` made to raise (same verdicts as the golden); `test_page_pass_2_378_s6a` runs the real `gather()` with every `gather_*` reader replaced by a recorder and compares what the call lines call with what the driver calls (same readers, same objects in the same places, same order; header flag ON and OFF; early steps through the driver and on their own lines), with controls that plant a wrong argument and a dropped step.

**Left, and why.** Three stated gaps, dated, with their stage named in `KNOWN_GAPS`: `Q.CLAIMED_AREA.overlap` (a reader is stage 4b's one-ink readout, not scheduled), `refused_near` (a blind tile to Sean when a header mark is in question), `twins` (a count for a lane report). Written on purpose for a person or a later readout; no production stage is meant to read them, and adding one to make a number fall would change what a stage does. They stay in the count. The 2.373 CLAIM-deciders line and the other lanes' items are not touched (by group here: wiring 88, source-text 50, reach 27, capture 18, flow_map 17, gather_coverage 15, brakes 11, inventory 9, reach_live 3, trace 3, health 1).

**Not changed.** No reader, no adjudicator, no export line: only `flow_map.py`, `wiring.py`, the `DERIVED_CHECK` marker of two instruments, two docstrings, tests and the generated `docs/data-flow.md`.

## Stage 6c (2026-12-04): a bracket or brace holds its own ink, read right after the barlines and before the clefs

Branch `lane-2.378-s6c` (main 2cd50edcb + `lane-2.378-s6g`; not on main). PATH: STAGED GATHER (the bracket's filing) and the ADJUDICATE settle (the rank, the read of the companion). Flag `OMR_BRACKET_OWN_INK`, default OFF. Files: `bracket_ink.py` (new), `gather.py` (one call line, one guard in the bracket branch of `gather_page_claims`), `adjudicators/stroke_owner.py` (`_header_ink_claims`: one condition), `claim_order.py` (`BRACKET_ORDER_WITH`, `ranking()`), `page_pass.py` (`step_reader`, `written_names`, `CALLS`, `EARLY`), `claim_order_replay.py` / `claim_order_bench.py` (the replay learns the step), `reach.py` / `wiring.py` / `flow_map.py` (the derived checks' registries), `tests/test_bracket_ink_2_378_s6c.py`, `docs/flags-2026-09.md`, scripts and crops in `benchmarks/claim-order-2026-12/stage6c/` and `out/print/bracket-own-ink/`.

**Cause and process lesson.** The bracket was filed last. `gather_page_claims` files the words AND the bracket, so the left-edge mark the barline pass had read once (`page_wide.system_rules`) waited for the clef, the header column, the key, the time signature, the direction words and the margin labels; the header column's rectangle (the strip from the staff's start to the clef) lies over the bracket's ink; and the settle's rank put the bracket after the column. So the plan said "bracket first" (page-facts, Sean 2026-10-28) and the tree said "column first". Re-measured on today's tree with the re-saved pages (`library/_shared-records/lane-2.378-slices-20261203/`, the stage's own settle, `stage6c/count_both.py`): page strokes under BOTH a bracket claim and a header-column claim, and who holds them: Brahms p8 7 (all of its 7 bracket strokes), p5 5 (of 5), p0 3 (of 3); Litolff p2 3 (of 4), p4 4 (of 6), p8 2 (of 2), p1 0 (no bracket); 24 strokes on 7 pages, every one decided as the COLUMN'S. The design's "about 100 Brahms strokes" is the same fact over the 16 Brahms pages (3 to 7 a page), so the count stands in order of size. Does the written file come out wrong because of it? NO: on the 12-03 slices no clef, note or rest is made from bracket ink; both claims refuse a box on it, so the written file does not depend on which of the two holds the stroke (the replay below: the switch changes no byte of the written file on five pages). What the order gets wrong is the OWNER of ink (the column's strokes are the bracket's), the name a refusal cites, and the ink a later reader is told is left. Sean's Brahms too-narrow tile 12 (`glyph/22/1/3/0/18`, "part of a staff bracket") is the real-pixel case: on the saved 20261202-night record it is refused by SHAPE (`too_narrow`), owns no stroke (`glyph_strokes []`), and no claim row names it; it stands on a thin line at the left of the system that is ONE page stroke 3,032 px tall (page stroke 403), held today by the header column (`out/print/bracket-own-ink/brahms_p22_tile12_on.png`). So the control the design asked for ("stays refused and is `claimed_by:bracket`") is not true of today's tree: the glyph is refused by shape and claimed by nobody. Process lesson: a derived check proves the list and the call lines agree with each other, not that the list says what the page-facts say; "who holds this stroke" was one query on the saved settle, and it had never been asked of the bracket. Second lesson, from the build: a bracket's rectangle is where the reader looked, not the mark: it overran a clef's left tip by 10 px (Litolff p2 page stroke 154) and the first replay gave the tip to the bracket (`clef -> bracket: 1`); and a half-share rule cannot name a line longer than the mark (tile 12's stroke): the rectangle gave the rule a wrong answer in both directions.

**The rule, as a musician says it.** A bracket or brace is the long line or curl that joins staves at the left edge of the system. It holds its own ink, read right after the barlines and before the clefs; the header column takes what is left. NEVER: a clef, a staff line, a barline between bars or an instrument name is bracket ink; never ink to the right of the long line that joins the staves; the header column never takes what the bracket holds. (CONVENTION ASSUMED: the left-edge mark's ink is the page strokes mostly inside the rectangle the barline pass drew, plus the long line that runs along the whole mark. WHAT WOULD FALSIFY IT: a bracket stroke more than half outside its rectangle that is not a long line, or a stroke of a clef or a note more than half inside one. NOT CONFIRMED beyond Brahms p0/p5/p8/p22 and Litolff p2/p4/p8; the cut-offs (half the stroke's ink, 80% of the mark's height, 1 px past the line) are measured on those pages only: they may narrow, not decide, until another publisher confirms.)

**What was built (flag ON; OFF is the bracket branch of `gather_page_claims`, byte for byte).** (1) `gather_bracket_claim` is that branch lifted out, called from `gather.gather()` on its own line at the first moment the page map exists: right after the barline claim and the page map, before the arc trace and every header reader. It files the same rectangle rows (same fields, `boxes_inside`, standing) and, for each READ bracket or brace, a companion row (the one a header mark files: `source` "header_ink", `unit` "page_ink") naming the page strokes that are its own ink: `header_ink.own_strokes` (half of the stroke's own ink inside the rectangle, never a staff line's remnant, never a carved barline rule) plus the long vertical stroke that runs along the whole mark (`through_lines`), minus any stroke wholly right of the long line that joins the staves (`line_right_edge`; `name_ink` returns them as `right_of_line`). A systemic barline names nothing (the mark IS a line; its rectangle stands). (2) `gather_page_claims` leaves the branch where the early step filed (`bracket_ink.filed_early(pws, log)`: asked of the later reader, so the two never both file nor both skip). (3) The header column reads what is left with no edit to `header_ink`: its `after` finds the bracket's strokes `held_by` the companion. (4) The settle reads the companion of a system-scope row (`stroke_owner._header_ink_claims`, one condition) and, under the flag, ranks the bracket right after the barline (`claim_order.BRACKET_ORDER_WITH`, `ranking()`, `Ranking(flagged=True)`, still "the production order" for the settle's other readers). (5) The driver: `page_pass.step_reader` makes the bracket claimant's step `gather_bracket_claim` under the flag (the words' function then files the words alone), `written_names()` puts it after the barline, `EARLY` lists it (the plan has it, `gather()` calls it on its own line, the replay runs it in place). `OMR_BRACKET_OWN_INK` needs the page map (OMR_PAGE_CLAIMS, ON) and the bracket claim itself (OMR_CLAIM_BRACKETS_FIRST, ON); with either off the old branch files.

**Controls (each can fail; `tests/test_bracket_ink_2_378_s6c.py`, 16 tests).** Order, source only: the flag is off by default and the rank is the written list; ON the bracket's rank follows the barline's and every other claimant keeps its place; `gather()` calls the bracket once, after the barline claim and before the arc trace, the clef and the register and the words; the driver's plan has the step right after the barline only with the flag (a replay that ran both filed the bracket twice: the first replay of this lane did, which the plan test now pins). Real pixels: (a) Brahms p8, the real brackets and braces name strokes, none a staff line, none a stroke of the real clefs beside them (the saved page's clef rectangles); a bracket rectangle PLANTED wide over the clefs names a clef stroke, so the control could fail. (b) Litolff p2, the real bass clef of `Fag.`: its 2 x 12 px left tip (page stroke 154) lies in both rectangles and is NOT named (`right_of_line`); with the line cut taken away (planted) it is named. (c) Sean's tile 12, Brahms p22: the box stands on page stroke 403 and a READ bracket names it; with the long-line rule taken away (planted) nothing the box stands on is named. The refusal of the box is not touched (it is a shape refusal, `too_narrow`, in `notehead_precision`).

**The three measures (the one-page replay, `claim_order replay PLATE PAGE --env OMR_BRACKET_OWN_INK=1`, `out/lane-report/s6c/replay/`; arms: the saved slice, the same pass re-read with no change (the control), the pass re-read with the switch; the 2.369 slices, the master cell map, no gather; run on the final tree, 696282a74 plus the long-line rule).** What changed in the exported file, switch ON against the no-change re-read: NOTHING on all five pages (Brahms p8, p5; Litolff p2, p4, p8): MusicXML and box files byte-identical (`cmp`). Sean's judged marks right->wrong: 0 on every page (answered marks on the page: Brahms p8 4, p5 21; Litolff p2 48, p4 32, p8 4), and his claim tiles right->wrong 0 (Brahms p5 4, Litolff p2 40, p4 20, p8 11; none on Brahms p8). Page strokes that changed owner because of the switch, all column -> bracket and no other move: Brahms p8 6 (329, 335, 358, 359, 369, 378; 359 is the 2,952 px left line), p5 4 (554, 564, 571, 573; 573 the left line), Litolff p2 1 (128, the left line), p4 2 (119, 128), p8 1 (102): 14 strokes, against the 21 under both claims on these five pages in the count above (the other seven do not change owner in the replay: they are strokes the bracket's own rule does not name, or that the saved page read differently; not traced one by one). None changes from or to a clef, a key, a note or a word. A first replay (before the line cut) had one stroke change from `clef` to `bracket`: the 2 x 12 px tip of the Litolff p2 `Fag.` bass clef; the cut removed it (control (b)). The control arm differs from the saved slice by itself on Litolff p4 (two whole rests gained, two lost, four blue marks lost, the switch OFF): the slice was gathered before the word switch landed; it is the re-read's difference, not the switch's. The lane report from real gathers is below.

**Found, NOT this lane's.** (1) The replay cannot take Brahms p22: its slice is cut from the 20261202 record, which already holds header companion rows; the replay keeps a saved companion verbatim when it equals a fresh one while the rectangle it `replaces` is rewritten, so `rebuild_gather` raises `DanglingRowId` (the 6h lane's re-saved slices do not have this). Tile 12 was therefore checked on the pixels directly, not through the bench. (2) The thick bar left of Brahms staves (the carved rule the barline pass takes out) is not a page stroke and no bracket names it; who holds it is the barline claim's rectangle, unchanged here. (3) The half-share rule (`header_ink.own_strokes`) has the same blind spot for the header column on a line longer than its strip; not touched (fenced). (4) With the flag ON the page-claim census row no longer counts the bracket (it is in its own `bracket_claim_census` row); nothing reads either.

**The lane report from real gathers (`stage6c/run_gathers.sh`, Brahms p8 + context p0 and Litolff p2 + context p1, `out/lane-report/s6c/short-sample.json`, OFF and ON, four gathers one at a time under the lock, finished 08:39 on the tree of 56c03c91b; the report step first crashed on a path (`--out` must be the directory that holds `work/`), then ran from the four saved records with `lane_report ... --reuse --out out/lane-report/s6c`, no new gather: `report2.log`).** Written file, per page: Litolff p2 NOTHING CHANGED (751 notes and rests OFF, 751 ON, 751 paired; red bars 18 -> 18; notes not written 293 -> 293); Brahms p8 NOTHING CHANGED (433 / 433 / 433; red bars 13 -> 13; notes not written 411 -> 411). Sean's judged answers: Litolff 209 tiles, Brahms 206 tiles: right->wrong 0, right->narrowed/abstained/gone 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0, invented->removed 0; no changed place without a tile. Landing check: judged right->wrong 0. The exported MusicXML is byte-identical OFF against ON on both plates (Litolff 400,574 bytes sha d20ce3a72a7e; Brahms 353,296 bytes sha 75a7f3c0e1c8). The records (`stage6c/compare_arms.py`, `compare_arms.txt`, rows compared by content with row ids set aside): they are NOT row-for-row equal, as designed. ON adds the bracket companion rows (Litolff 1, Brahms 4: `claimed_area`, `cv_page_claims`, owner bracket, unit page_ink), the page census abstentions differ by the bracket's own census row (2 -> 4 on each plate), and on Brahms the header column files 13 `page_ink` companion rows it did not file OFF (it now names ink the bracket left it). Every other difference is the same count on both sides (rows whose text changed only by the ids they name: `stroke_owner` verdicts 22 and 36, a few duration / stem / voice verdicts on Brahms), and none reaches the file. The bracket's rectangle rows are the same set in both arms, so the bracket is filed once, not twice.

**Derived checks.** `python3 -m tools.omr.staged.check`: 261 open, status ok, the same as main. (The first version of the branch read 264: two recorded-only detail keys, `right_of_line` and `line_right`, and a test that read source text. The keys were removed from the row; `bracket_ink.name_ink` still returns them for the tests and any tile, but nothing is written that nothing reads. The source-text tests were replaced by behavioural ones: the settle's read of a system companion is run on a fake row and fails when the system scope is withheld.) `docs/data-flow.md` regenerated with no `.venv-surya` in the worktree root (`test_flow_map_2_331` 11 passed there). Tests on the final tree: `test_bracket_ink_2_378_s6c` (16), the claim-order, page-pass, wiring, reach, stroke-owner, header-ink, page-ledger, flag-docs and flow-map tests: green. The fast tier as a whole was not run.

**NOT VERIFIED.** The OFF path against a main-tree gather (OFF is the old branch by construction and by the replay's control arm, not by a row-for-row gather compare); Brahms p22 through ADJUDICATE and EXPORT (only the pixels, tile 12); any page but the seven in the saved set; any other publisher; the ledger's view of the bracket (it reads the companion as one more claimant, nothing reads the ledger); a whole movement; whether Sean wants a tile on the long-line rule (no question arose: his tile 12 and the saved judged marks settled the cases; the rule is his answer put in a musician's words, "part of a staff bracket" on the thin left line, and is for him to confirm before it is a page fact).

## Stage 6l (2026-12-06): the barline claim is read first (flag `OMR_BARLINE_CLAIM_FIRST`, default ON since 2026-12-06)

STAGED GATHER order data + ADJUDICATE settle. Branch `lane-2.378-s6l`. Files: `claim_order.py` (`BARLINE_ORDER_WITH`, `barline_first_on`, `barline_first_order`, `flagged_order`, `ranking`), `page_pass.written_names`, `claim_order_bench` (one condition), `tests/test_barline_claim_first_2_378_s6l.py`, `stage6l_fixture.py` + `tests/fixtures/barline_first_brahms_p8.json`.

**Cause and process lesson.** The one-page sweep (stage 6i) found one of 75 trials that changes the music: on Brahms p8 the quarter rest `glyph/8/1/5/9/3` (system 1, staff 5, bar 9) is written because page stroke 4151 is CONTESTED between the detector's `timeSig4` box (`glyph/8/1/5/9/1`, rank above the barline) and the barline's own claims; Sean looked at the crop: "Part of a barline - not a rest". With the barline claim first the stroke is the barline's and the rest is not written. A reader that claims late leaves its ink contested for whoever asks earlier; structure (staff, barlines, brackets) claims first (plan section 10).

**What the switch does.** ON: the barline stands before `meter_box` in the order the settle ranks by (`ranking()`; read by the ink consult too, as the bench's move 1 was) and in `page_pass.written_names()` (the driver's order). The order is DATA; `gather()` already calls the barline claim first, so there is no second call path and no reader body changes. `page_pass.plan` does not refuse it; its violations equal the OFF list's (the written list's accepted `ask` gaps). With `OMR_BRACKET_OWN_INK` ON the bracket still stands right after the barline, in both states of this switch (tested).

**Control (REAL pixels, can fail).** `fixtures/barline_first_brahms_p8.json`: 98 observations + 10 abstentions of the saved Brahms p8 cell 8/1/5/9 and the filed claim areas of its system and staff. Page stroke 4151: switch ON `decided / barline`; switch OFF `contested`, owners none (test `test_real_case_control_fails_with_the_switch_off`).

**Proof on whole pages** (real gathers, OFF then ON, 2026-12-06; Brahms p8 and Litolff p2; `out/lane-report/s6l/`). Bench, five pages x this move: one change (Brahms p8 false quarter rest gone), judged right->wrong 0. Real gathers OFF vs ON: the Brahms p8 written file loses exactly one quarter rest (part P6, bar 23 of the file, a bar that already holds a whole rest: the mark Sean ruled "Part of a barline - not a rest"); red and blue marks unchanged; Litolff p2 MusicXML byte-identical; judged answers moved 0.

**Landed ON 2026-12-06** (Sean: "Yes" to "Shall I land it on now?"). **NOT verified:** the whole frozen sample (Sean chose to land on this evidence; his overnight run is the wide check).

## Stage 6k (2026-12-04): a hairpin says which ink on the page is its own (`OMR_HAIRPIN_PAGE_INK`, built OFF)

**Cause.** STAGED GATHER. `gather_hairpin_claim` filed `[[cell, stroke ordinal]]` per staff, strokes of the per-CELL stroke map, and named no page stroke; the barline, clef, key, time signature, word and arc claims name page strokes (`page_strokes`), so the running ledger showed 79 hairpin rows and no hairpin-held stroke on Brahms p8 and could not answer "whose ink is this?" for a hairpin. **Process lesson.** A claim is only on the ledger if it names page strokes; a count of rows ("79 rows") says nothing about held ink, so ask the ledger for strokes. And the brief's "nothing reads the new field yet" was wrong: `page_strokes` on any `Q.CLAIMED_AREA` row is read by name, not by owner, by about twenty readers (page stems, beams, heads, claim names, ink owner, ownership, rhythm, stroke owner ...). Here the written file did not change, but a field of this name is a claim every later reader obeys.

**Counted first, on the saved page** (`stage6k_count.py`, saved Brahms p8): 79 hairpin rows for 42 hairpins; 37 hairpins are filed as two rows (one per staff whose padded cells the hairpin meets), 5 as one. 134 cell strokes named, 133 carry a `page_stroke` link on their `Q.STROKE` row, 1 does not. Of the 65 (hairpin, page stroke) pairs, 42 are named by BOTH rows of the one hairpin: the same ink is filed twice, as two rows, for most of the page's hairpins. The ledger tolerates this (it counts claimants, not rows), so it is left as filed and reported, not changed. No hairpin row on the page recorded a `crossing`, but 18 rows have an upright unnamed stroke (a stem or barline) meeting the hairpin's box (`stage6k_find_crossing.py`); none of the 65 named page strokes also holds a cell stroke that no hairpin names (`stage6k_shared.py`).

**Built.** Flag `OMR_HAIRPIN_PAGE_INK` (default OFF; flags row added). With it ON the row also carries `page_strokes` (each page stroke once, in the arm strokes' order), read from the `page_stroke` link `gather_stroke_map` already filed on each claimed arm stroke's own row (`gather.hairpin_page_strokes`); nothing re-measured. An arm stroke with no link is listed in `page_strokes_unlinked` and counted (`no_page_link`), never filled in. Which cell strokes are claimed, the `[[cell, ordinal]]` value and `stroke_owner._hairpin_claims` are unchanged. Edit: `gather_hairpin_claim` and two new functions beside it only.

**Control (real pixels).** `tools/omr/tests/test_hairpin_page_ink_2_378_s6k.py` with `fixtures/hairpin_page_ink_brahms_p8.json`, cut from the saved page: the hairpin of system 1 staff 2 (row obs:136972), crossed by a barline. Its three arm strokes name page strokes 3546, 3783, 3784; the barline's page stroke 4152 (two cell strokes) and a head piece and a slur piece are not named. A planted wrong link (an arm stroke re-linked to the barline's stroke, or a neighbour's) is caught by the same check. 10 tests, fast tier; `staged.check` total 260, as main.

**Page proof (Brahms p8, gathered OFF and ON on this tree, `out/lane-report/s6k/`, `stage6k_summary.txt`).** MusicXML BYTE-IDENTICAL (174895 bytes). Records: same row counts (37283 observations, 3970 abstentions); the only differences are the new `page_strokes` on the 79 hairpin rows plus one census count: `page_claim_names`' `existing_claims` 898 -> 977, i.e. the 79 hairpin rows are now counted as existing page-stroke claims (a reader reads the field; no row changes). Ledger probe before the clef step: first-holder strokes `hairpin` 65 ON, none OFF; unplaced hairpin rows 79 OFF, 0 ON. Of the 79 rows, 79 got page strokes (107 page-stroke entries, 65 distinct); 1 arm stroke of 134 could not be linked (obs:029716, staff 8/0/10, cell 6 stroke 4; the row still names page stroke 2278): abstained, listed on the row, counted.

**Clash with `origin/lane-2.377`.** Its only change to `gather.py` is 3 lines inside `gather_wedge_boxes` (~line 5068), about 10000 lines from `gather_hairpin_claim`; `git merge-tree` merges `gather.py` cleanly. Its conflicts (ROADMAP, flags doc, `page_arcs.py`) are the same with or without this branch.

**NOT VERIFIED.** Other pages (Litolff); the written file on any page but Brahms p8; a hairpin whose page stroke is merged with a crossing at page level (none on p8: the shared-stroke count is 0). The double filing (two rows per hairpin) is reported, not resolved.

## Stage 6m (2026-12-07): a hairpin's ink is filed once (`OMR_HAIRPIN_PAGE_INK`, still default OFF; no new flag)

**CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED.** ASSUMED: a wedge between two staves is one mark, so its page ink is one claim; which staff owns it is not decided here (page-facts 2026-10-31: a hairpin is owned by the staff above it, decided in ADJUDICATE; its notes are ROADMAP 2.223's). Both candidate staves stay on every row of the wedge (`staves`). The row that carries the ink is the first in staff order only because the rows must be ordered somehow; it names no owner. FALSIFIED BY: a consumer that must find a wedge's page ink on the row of ONE particular staff (none reads `page_strokes` of a hairpin row today but the ledger and `ink_owner`, which ask the page stroke, not the staff). NOT CONFIRMED by Sean (no question to him arose: nothing about the written file moves).

**Cause (STAGED GATHER).** The wedge is READ ONCE: one `Q.WEDGE_BOX` row per hairpin (CV reach read, `gather_wedge_boxes`; 42 on Brahms p8). It is FILED per staff: `gather_hairpin_claim` walks every cell of every staff whose box meets the wedge's, each staff's own padded crop cuts the arms into its own cell strokes, and one `Q.CLAIMED_AREA` row is written per staff (`per_staff`). So it is read once and filed twice, not scanned twice. The doubling is already there with the switch OFF: on the saved Brahms p8 page 79 rows for 42 hairpins (37 as two rows, 5 as one); the rows name DIFFERENT cell strokes (one per crop), so OFF it only shows when the strokes are looked up on the page (`stage6k_count.py`: 42 of 65 (hairpin, page stroke) pairs are reached from both rows). Litolff p2: the saved slice holds no hairpin row (0 wedges). The OFF rows are what `stroke_owner._hairpin_claims` reads per staff and are left exactly as they are. **Process lesson.** Stage 6k copied a per-crop filing into a page-wide field: a new page-level field must be filled once per MARK, so ask "how many rows does one mark file?" before naming page ink on a row; and "79 rows" is not "79 hairpins" (CLAUDE §3: page-wide marks are read once, and what they claim is claimed once).

**Built (fix at the source of the doubling, inside the 6k switch).** `gather.hairpin_page_ink_fields` (new, pure) and its one call in `gather_hairpin_claim`. With `OMR_HAIRPIN_PAGE_INK` ON a wedge's rows still are one per staff with the same cell strokes; the FIRST row in staff order carries `page_strokes` = the union of the page strokes every staff's arm strokes lie on, each once; the other row carries no `page_strokes` (so the ledger and `ink_owner` see no second claim) but `page_strokes_named_on` (the staff of the row that names it); every row of a wedge met by two staves carries `staves`. Twins are known by the page stroke (the ink) the `Q.STROKE` link filed, never by box. OFF: nothing changes (the helper is not called). No fix was made behind the OFF default because the doubling OFF is the per-staff filing consumers read; making it one row would change `stroke_owner` inputs and is a separate lane's choice.

**Control (real pixels).** `tools/omr/tests/test_hairpin_ink_once_2_378_s6m.py` with `fixtures/hairpin_rows_brahms_p8_2_378_s6m.json` (`stage6m_fixture.py`): all 79 hairpin rows of saved Brahms p8 and their 134 cell strokes with page links. On the 6k filing (each row names its own staff's page strokes, reproduced in the test) 42 page strokes are named by two rows of one hairpin: the test asserts that, so the control is shown to FAIL there; on the new filing 0, the same 65 distinct strokes, no stroke named by two hairpins, the per-staff rows and cell strokes untouched, the one unlinked stroke stays said on its own row. 8 tests; the 6k tests (10) pass unchanged.

**Page proof (real gathers, Brahms p8 and Litolff p2, OFF then ON).** `out/lane-report/s6m/summary.txt`, from `stage6m_run.sh` / `stage6m_compare.py`: MusicXML byte-identical or what changed by kind; red / blue marks; Sean's judged right->wrong; hairpins, rows, distinct strokes named, strokes named more than once (must be 0 ON).

**Clash with `origin/lane-2.377`.** It edits `gather_wedge_boxes` (3 lines, ~line 5068) and `page_arcs.py`; this lane edits `hairpin_page_ink_fields` (new) and `gather_hairpin_claim` only. No overlap in functions.

**NOT VERIFIED.** The written file on any page but the two proved; which staff a wedge between two staves belongs to (ADJUDICATE); the 2.223 binding.

## Stage 6n (2026-12-07): a hairpin is filed once, for the staff above it (`OMR_HAIRPIN_STAFF_ABOVE`, built OFF)

**Cause (STAGED GATHER).** The second row was never a second hairpin; it is the staff below's list of ITS OWN cell strokes. `gather_hairpin_claim` files `Q.CLAIMED_AREA` rows of `[[cell, ordinal], ...]`: cell strokes, which exist per staff crop (each staff's padded cell cuts the wedge's arms into strokes of its own), and `stroke_owner._hairpin_claims` reads them per cell. Drop the lower row and the staff below's readers see arms they can take for beams and stems. Nothing else reads the lower row as a hairpin: the written `<wedge>` comes from the one `Q.WEDGE_BOX` row (filed on the staff the wedge was read under, i.e. the staff above, by `cv_hairpins`' band under that staff's bottom line), not from `Q.CLAIMED_AREA`; the page-ink readers (`page_ledger`, `ink_owner`, `claim_readout`, `page_claim_names`) read `page_strokes`, which 6m already put on one row. So the doubling is a bookkeeping shape (per-crop lists filed as per-staff rows), not an ownership claim, and it was never wrong about ownership.
**Process lesson.** "Read once, filed twice" is a property of the coordinate frame: a claim made in CELL strokes has to be keyed by the cell that cut them, so the unit that looks like "one row per hairpin" is really "one row per crop". The fix for such a doubling is to move the per-crop part inside the one row (keyed by its staff), never to delete it. 6m named the same cause for the page ink and stopped short of the cell strokes.

**Built.** `hairpin_reach.staff_above_enabled` (flag `OMR_HAIRPIN_STAFF_ABOVE`, default OFF, needs `OMR_HAIRPIN_REACH`); `gather.hairpin_claim_rows` (pure: which rows ONE hairpin is filed as; both arms go through it, OFF returns exactly today's rows), `hairpin_row_staff_above`, `hairpin_folded_page_fields`; `stroke_owner._hairpin_claims_folded` (reads the row's `also` for the cell's own staff, tier 0 as before). ON: one row on the staff above, `also = {"page/system/staff": {strokes, shares, pixels, crossings}}` for each other staff's crop, `staves` (the crops that met the wedge), the page ink named once as in 6m. The staff above is the staff the wedge's own `Q.WEDGE_BOX` row sits on; a wedge the staff above's crop cut no stroke of keeps today's rows and is counted (`staff_above_not_filed`): never given to the staff below, never dropped, no home invented. No fenced function touched (`gather_wedge_boxes`, `page_arcs.py` not edited).

**Count before building (saved Brahms p8, 2026-12-03 record).** 43 CV reach wedge reads; 42 filed, 1 abstained `arms_run_along_no_filed_stroke` (obs:136869, no row at all). 79 rows for 42 hairpins: 37 hairpins have two rows, 5 have one. In all 42 the first row in staff order is the wedge's own `Q.WEDGE_BOX` staff, and that staff is the staff above by the page ink (the wedge's top lies below that staff's bottom line and below no other staff's: `staff_lines` rows, page y; one staff-line y per staff, tilt not measured, the box top stands for the ink top). No wedge is filed for the staff below only; none lies above the top staff of its system. The five Litolff slices in `_shared-records/lane-2.378-slices-20261203/litolff` hold no hairpin at all (0 wedge reads), so there is no Litolff count. NOT MEASURED: a wedge between two systems (a row on the next system's first staff), a wedge seen by three staves: none on this page.

**Control (real pixels).** `tools/omr/tests/test_hairpin_staff_above_2_378_s6n.py` with `fixtures/hairpin_rows_brahms_p8_2_378_s6n.json` (`stage6n_fixture.py`): the 79 rows, 42 wedges' own staff, staff lines and 134 cell strokes. ON: 42 rows, each on the staff above, none for a staff below, every lower stroke on `also`; page ink as 6m named it; a real two-row wedge with the staff above's row removed is filed as OFF files it and counted (built to fail on a filing that drops non-first rows); every cell of every staff gets the same strokes ON as OFF through the real `_hairpin_claims`; a same-numbered cell of a staff the wedge never touched gets none; with the flag OFF the reader ignores `also`.

**Page proof (real gathers, Brahms p8, OFF then ON, 180 s between the lock holds).** `out/lane-report/s6n/summary.txt` (`stage6n_run.sh`, `stage6n_compare.py`; the worktree's `out/` is not committed): exported MusicXML BYTE-IDENTICAL (175085 bytes, sha 21e8ffe9dd91), `<wedge>` elements 70 and 70, written-file changes OFF -> ON: nothing changed; colour marks identical (59 red, 19 blue); Sean's judged answers moved 0, right->wrong 0. Hairpin rows: OFF 79 for 42 hairpins (37 x two, 5 x one), ON 42 for 42 (37 carry `also`); distinct page strokes named 65 and 65, named by more than one row 0 and 0. The written file does not move because `_place_wedges` reads the wedge row and the lower row's strokes are still the hairpin's.

**NOT VERIFIED.** Litolff (no hairpin on the saved slices); the pages other than Brahms p8; the whole movement; the staff-below-only and cross-system wedge cases on a real page (covered by the real-row control only). The flag is OFF; nothing here proposes ON.

## 2.390 round 2 page read (2026-12-08, merged tree c4dc995eb): the sharp reaches the file, on the written box (STAGED GATHER + EXPORT)

**Cause (still holds on main).** `adjudicate_accidental_owner` names one of a notehead's two boxes and the one-mark-one-note write keeps the other: two stages, two tie-breaks, so a printed accidental sometimes stands on the box the file never writes. The `OMR_WORD_OWN_INK` switch is now ON by default, and with both 2.390 flags OFF the page still writes the false quarter rest and the bar-31 sharp-less C. **Process lesson:** a mark with two boxes needs ONE owner chosen where it is written, not one chosen at each stage.

**Read** (Litolff p8, `--from gather`, both flags ON vs both OFF, `lane_report`, 601 s): rests -1 (the false quarter rest on the *più* bar; the half note back), note value ~1 (quarter to half), accidentals +13, pitches ~9, blue +1/-1, red bars 16 -> 16, notes not written 259 -> 260. Judged (163 tiles on these pages): right->wrong 0, unwritten->wrong 0.
**Split by arm** (round-1 gathered record exported with the twin flag OFF vs ON, `run_arm`): ROUND 2 alone changes 14 written notes, all of them a printed accidental the page reader had already read, now written on the written box (6 naturals, 4 flats, 3 sharps after round 1's one; one pitch only). ROUND 1 alone owns the rest/value change. So "nothing else on the page moves except as round 1 showed" is NOT true: round 2 moves 14 notes, all accidentals.
**Print check.** 9 of the 13 gained accidentals are on crops (`tiles/sheet.png` of the read): each has the printed sign standing directly before its head (tile 5 is the sharp of the *più* bar, written C sharp). 4 not looked at.
**Count on saved pages** (no page read): the saved Litolff whole-movement record (`beethoven5-litolff-mvt1-whole-20261202-night`, 12,752 notes), export twin flag OFF vs ON: the rule changes 17 written heads, 15 notes differ in the file (accidentals 712 -> 726); the lead's "22 of 711" is thus 17 of 712 here. That record predates round 1.
