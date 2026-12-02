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
