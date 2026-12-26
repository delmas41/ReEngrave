# DYNAMICS STUDY — ROADMAP 2.661 — 2026-12-25

Sean, 2026-12-25: *"Let's send another agent out on Dynamics also. Have it figure out what is keeping all of those last ones from
being read."*

Read-only study. Nothing in the repository was changed, nothing gathered, nothing landed. Tree: `16cf30ef2` (origin/main at the start).
Number labels: **[counted by me]**, **[ledger, checked]**, **[ledger, not checked]**; inside part 1 the history sweep uses [C] = called
or checked against the tree and [L] = from a ledger. Every mechanism names its path; every value says "ink" or "box".

`CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED`: the full-size Litolff truth is CARRIED from the pocket edition and not
approved by Sean; wherever a Litolff row is called a loss, it is a loss against that carried truth and I looked at the page. Three
carried rows do not match what is printed (part 3, group T; question Q2).

## THE CAUSE, AND THE PROCESS LESSON

**The cause.** A dynamic is never read as ONE mark, ONCE, from the page. The detector looks at one staff and one bar at a time, so a
letter printed between two staves reaches the reader as one to five boxes — whole from one crop, cut at the crop's edge from the other.
The bar's reader then answers every question a musician would answer by looking at the ink — the same letter or another? which copy
shows all of it? how many strokes? f or p? a letter standing by itself, or a letter of `cresc.`? a letter at all? — from how boxes
overlap, how wide they are, where their centres lie, and six fixed numbers. 46 of the 59 reader losses are this one cause. Of the
rest, 9 are dynamics printed ON the staff lines (the s of sf is never seen there), 4 are two marks printed above the staff they belong
to, and 4 rows are the truth, not the reader.

**The process lesson, in three parts.**
1. **Today's count scored a tree without the newest dynamics lane.** The 85 came from re-adjudications of gathers saved before lane
   2.644's reader existed. With its rows filed, the list is **63** (35 + 28), 22 rows repaired, all blue. A ledger of saved gathers must
   say which GATHER readers its records hold — the reads listed `dynamic_letters_ink` as `missing` and nobody read that line.
2. **The four causes on the table were four truth values** ("sf read as f", "one f too many"), not causes. Sorted by what the reader
   did, "sf read as f" alone is three different things (the s never boxed on the staff lines; the s boxed by the other staff's crop
   and thrown away as a duplicate; the s boxed as an m).
3. **Nine earlier tries at "read the letters from the ink" kept the detector box as the unit** (part 1 §5). The one that landed (2.644)
   landed blue, per bar, and is read one way only. My own dry run of "the ink's count is the count" repeats the lesson: it reads 7 and
   breaks 2, and both breaks are a cut copy's ink speaking for the whole letter. The unit has to be the printed mark.

Contents: PART 1 history against the tree · PART 2 how a dynamic is read today · PART 3 every loss followed · PART 4 what would read
them · PART H the hairpins (the hairpin half of this study, in full).

---

# PART 1 — THE HISTORY, AGAINST THE TREE (dynamics and hairpins; ROADMAP 2.661)

Read-only sweep. Tree read: worktree `/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac839ea434ac042cf`, HEAD `16cf30ef2`, an ancestor of `origin/main` `bbef1a33e` (one document-only commit ahead; no `tools/` difference) [C]. Nothing in the repository was changed (`git status` clean at the end [C]).

Labels: **[L]** = a number as a document gives it — ledger, not checked. **[C]** = counted / called / checked by me in the tree (switch calls with every `OMR_*` unset, `git merge-base --is-ancestor`, grep presence). "ours" = closed, parked or landed by a manager or lane with no specific word from Sean. Path named on every row: STAGED = `tools/omr/staged/`, LEGACY = `tools/omr/*.py` (frozen).

Not opened by me (so not in the table beyond a mention): `benchmarks/omr-staged-dedupe-*` ("`ffff` is one `ff` detected twice"), `omr-staged-notations`, `omr-additive-vs-gated` §4.3, `omr-owner-domain`, `omr-reading-vs-reproduction`; ROADMAP 2.331 (status column empty), 2.384 (status column empty); `docs/plan-2026-10-28-page-claim-order.md` §9-10; `benchmarks/dynamics-own-losses-2587-2026-12/FINDINGS.md` and `hairpins-joined-2589` (their ROADMAP rows were read instead).

---

## 1. The table (chronological)

| lane / probe | tried | measured | today on main + closed by |
|---|---|---|---|
| 09-03 hairpins, "ninth export gap" (LEGACY + early STAGED; `benchmarks/omr-hairpins-2026-09`) | make a detected hairpin reach the file as `<wedge>` in both exporters | detector fires on no hairpin on 5 scanned pages [L] | live (writer path); closed by us |
| 09-04 dynamics band (LEGACY; `omr-dynamics-band-2026-09`) | find dynamics by the band under the staff: "position before shape" | the idea transfers, the measured cut does not; band corpus dropped runs "dominated by a lone `s` (15 of 31)" [L] | history; ours |
| 09-04..07 CV hairpin probe and reader (shared reader `tools/omr/hairpin_detection.py::detect_hairpins`; `omr-hairpin-cv-2026-09`) | read hairpins by classical vision, since the detector does not box them; isolation ("a hairpin touches nothing") as the test | 471 band components -> 44 candidates; 198 truth wedges vs 1 detected; fill ratio does NOT work; exported 2 -> 106 of 198; behind LEGACY `OMR_CV_HAIRPINS`: 96 hairpins vs 3, 11 of 20 rows worse, pooled +76 edits [L] | reader LIVE in STAGED (`gather.gather_wedge_boxes` gathers it whatever the LEGACY flag says); LEGACY `OMR_CV_HAIRPINS` OFF [C]; default kept off by us on the edit metric (metric later retired by Sean 09-08) |
| 09-08 hairpin re-pricing (`omr-hairpin-cv-2026-09/RERUN_2026-09-08.md`) | re-run the A/B after the stitch repair, predicting the cost would vanish | +76 -> +82; rows worse/same/better 11/8/1 unchanged; Brahms p2 +37 unchanged; split: wedge +35, structural +69, other -22 [L] | prediction refuted; flag stayed OFF; ours |
| 09-08 dynamics into STAGED + `OMR_PARTIAL_DYNAMICS` (LEGACY `export._partial_dynamics_mode`; `omr-dynamics-staged-2026-09`) | gather `Q.DYNAMIC_LETTER`/`Q.WEDGE_BOX` in page pixels; export a partly-read letter run | the cell frame put 24% of letters in the staff above; kept 159 runs/216 letters, dropped 20 runs/49 letters, 15 of 20 a prefix of nothing (`ppmsf`); median-width re-assembly 159 -> 162, dropped still 20 [L] | gather LIVE; `OMR_PARTIAL_DYNAMICS` returns "off" [C]; refused by us |
| 09-10 `adjudicate_wedge_anchor` + `_place_wedges` (STAGED ADJUDICATE/EXPORT; `omr-staged-wedge-2026-09`) | bind a read hairpin to start/stop notes and write it | Brahms 47 `WEDGE_BOX` rows (46 from the CV reader), Litolff 0 [L] | LIVE (`ownership.adjudicate_wedge_anchor`, `export._place_wedges` exist [C]); ours |
| 09-28 2.6c "a hairpin separates staves" (STAGED ADJUDICATE) | a note between a staff and the hairpin under it belongs to that staff, before distance | #19/#20 resolve [L] | LIVE: `ownership._hairpin_separates` in tree; `14f55059`, `cb7f531a` on main [C] (row still says second half "not merged"); Sean's convention, DECISIONS 2026-09-28 |
| 2.18 / 2.18b (STAGED ADJUDICATE) | a hairpin or slur the detector boxed as `beam` must not count as this note's beam (stroke past the stem tip) | of 104 `duration_narrowed` heads on Breitkopf p1: A 39, E 25, C 19, B 16 [L] | `63247979`, `f3764c9c` on main [C] (rows still say "not merged"); "closed with Sean 2026-10-08 in the 0.8 close-or-keep pass" |
| 2.25 / 2.25b (STAGED ADJUDICATE) | a stroke inside a read hairpin's box is not a beam (`wedge_box`) | spurious-stroke sources: `other_staff_via_pad` 150/7, `arc_box` 139/0, `wedge_box` 68/0 [L] | `2fb92b6f` on main [C]; the hairpin exclusion REVERTED 2026-10-09 (page-facts line 678 "REJECTED"; comment at `adjudicators/rhythm.py:901`: 2 of 2 wedge-tagged crops were real beams [L]); reverted on Sean's tiles and his 10-09 beam words |
| 2.27d between-staff dynamics on a grand staff (STAGED) | a dynamic between the two staves of a braced pair serves both; gated on a decided brace | proved inert on orchestral systems [L] | `264534db` on main [C]; Sean 09-29 "build ... anyway"; closed 10-08 pass |
| 10-08 2.66 (STAGED) + the same-day OCR-string drop | direction-word box grows to its print, "never a dynamic"; drop a dynamic letter that sits inside an OCR string | Sean's tiles 4 of 5 right [L] | `db1772bb` on main [C]; the drop was approved ("yes to both - land it and do another round", DECISIONS:1562) then SUPERSEDED the same day by "I am not sure if we should try to separate dynamic markings from descriptive words..." (1563) |
| 10-08/09 2.68 and its sub-lanes: sempre/più, letter-neighbours, dynamic-owner, twins (STAGED EVALUATE/ADJUDICATE) | pair word + dynamic as one marking (`Q.MARKING`); a dynamic belongs to the staff printed above it (it sits below its staff); one ink = one letter (twins merged); `Q.DYNAMIC_ANCHOR` | Sean's judged bars 17 of 20; twins 9 of 10; letter-neighbours 3 -> 6 of 10 [L] | LIVE; `44e4bc91` on main [C]; done 10-09, Sean "a"; rules in his words (1568, 1574, 1575, 1587, 1594, 1595). Left open in the row: dynamics still filed per cell; dynamic words not anchored; `legato` g/t boxed as `f` |
| 10-09 2.74 (STAGED ADJUDICATE) | a beam joins two stems, is straight and THICKER than a hairpin's line | thresholds ours | LIVE; `3529c3a6` on main [C]; Sean 10-09 "The thickness on a beam is always more than a hairpin" |
| 10-09 2.76 (STAGED ADJUDICATE) | a notehead box that is a dynamic letter's ink is refused (`on_a_dynamic_letter`) | tiles 9/9 [L] | LIVE; `9455797b` on main [C]; Sean 10-09 "Land not a note" |
| 2.91 / 2.105 | `sf` ink boxed as a notehead and the `s` as two `rest16th` — named, not fixed | one judged tile (2.90 tile 9) | moved into 2.107; ours |
| 10-13 2.107 (STAGED GATHER `gather_letter_look` + INFER `collapse_dynamic_by_ink`) | a second detector look under head/rest boxes reads letters the detector never boxed; INFER picks among narrowed spellings by ink | ink pick wrong 2 of 2 (`mp` for `pp`, `mf` for `sf`); reach Litolff 16 pp: 3 read + 2 narrowed of 1,528; Brahms 27 pp: 1 of 6,018 [L] | letter look LIVE (called unconditionally at `gather.py:19761` [C]); `OMR_DYNAMIC_INK_PICK` OFF [C], guarded code still in `inferences.collapse_dynamic_by_ink`; Sean 10-13 "land with blue dyn only" |
| 10-15 2.109 (STAGED EXPORT, LilyPond) | the LilyPond writer writes dynamics, guessed ones blue `dyn.` | Brahms 434 dynamics not written (held bars) [L] | LIVE; `6dbf600c` on main [C]; Sean's crops 10-15 |
| 10-15 2.139 (STAGED ADJUDICATE) | a direction word (`marc.`) must not become a blue `dyn.` | tiles 8/8 [L] | LIVE; `OMR_DYNAMIC_LEXICON_WORD` True [C]; Sean 10-15 "Blue dynam should be marcato" |
| 2.131 / 2.138 / 2.180 | "wedge" here = the staccatissimo wedge, NOT a hairpin (`OMR_WEDGE_RESCUE`, `OMR_DOT_POSITION_OVER_WEDGE`) | — | both True [C]; listed only so the name is not mistaken for hairpin work |
| 10-27..29 2.210 -> 2.222 | an `ff` joined to a stem boxed as a notehead: "does the box hold one head" | 3 of 4 non-notes are on no stem [L] | 2.210 closed into 2.222 (Sean "Close into 1 lane go"); 2.222's status column still reads "claimed ... build lane starting 2026-10-29" |
| 10-29 2.221 m1 (STAGED GATHER) | words and dynamics claim their ink first, page-wide | Brahms p0 hand-truth marks claimed 17 -> 49 of 60 [L] | LIVE; `OMR_CLAIM_WORDS_FIRST` True, `d78dfd623` on main [C]; Sean 10-29 page-wide rulings. m4 (words inside the staff) NOT built |
| 10-31 2.223 (STAGED, `hairpin_bind.py`) | one page-wide pass binds each arc / word / dynamic / hairpin to a start and stop | wedges Litolff -3, Brahms +9 -7; tiles 11/12 [L] | LIVE; `OMR_HAIRPIN_BIND_PAGEWIDE` True, `92dca664a` on main [C]; Sean 10-31 "Fix then land". Named next, not done: hairpins across a system break; word/dynamic anchoring |
| 10-31 2.240 steps 1-3 (STAGED) | one `Q.PAGE_MARK` per box; "a read hairpin divides staves" for page ownership | (row read for hairpins only) | landed ON 10-31 per row [L]; Sean "Land now and fix in step 3" / "we can land" |
| 10-31 2.245 (STAGED GATHER) | one cause for wrong-kind boxes: a "hairpin" narrower than 1.6 staff spaces is a letter; part of a hairpin read as an arc | 1.6 sp is ours | LIVE; `OMR_BOX_KIND_SIZE` True, `af5fec85a` on main [C]; Sean 10-31 "Fix them land - we are close" |
| 11-02 2.253 "hairpins after words" (STAGED; `benchmarks/page-claim-order-2026-11`) | move the hairpin reader after the word claim so letters are not read as hairpins | step 0: letters-as-hairpins ~0 after 2.245; the real loss is REACH — 47 of ~119 reference wedges on the Brahms frozen pages [L] | NOTHING BUILT (`111a4d5ae` on main is the count [C]); turned into 2.254 on Sean 11-02 "yes open it" |
| 11-02 2.254 (STAGED GATHER, `hairpin_reach.py`) | reach: short wedges, word boxes over hairpins | Brahms wedges +27 (p19 +25), +7 (p8); tiles kind 12/12, spans 7/7, words 5/5; ORDER-VIOLATION 0.39 -> 0.41; right->wrong by place unproven [L] | LIVE; `OMR_HAIRPIN_REACH` True, `ea379fc9e` on main [C]; Sean 11-02 "Land on as is". His across-the-system hint: 87 of 105 reads have a sibling [L] — "Measured, not built as a search" |
| 11-04 2.261 (STAGED GATHER) | 2.254 read a beam joining two stems as a hairpin; refuse it | Litolff 3 judged right->wrong before; tiles 12/12 after [L] | LIVE; `OMR_HAIRPIN_NOT_A_BEAM` True [C]; Sean 11-04 "Land it" |
| 11-10 2.284 / 2.284b (STAGED GATHER) | dynamics claimed page-wide, inside the staff too | 24 in-staff dynamic claims, 0 px foreign ink [L] | LIVE; `2674e0f20` on main [C]; Sean 11-10 "Yes, land it" (his concern about box sizes recorded, DECISIONS:607) |
| 11-11 2.296 (STAGED GATHER, `claims.py`) | a printed dynamic is claimed as a dynamic, not as a word | Sean's 14 Brahms p0 `f`: 14/14 owned as dynamic (10/14 before); file unchanged [L] | LIVE; `OMR_DYNAMIC_OWN_CLAIM` True [C]; Sean 11-11 "Land what you can overnight...". Open items (a)-(h) in the row incl. 40 `twin_letters_disagree` runs and an `f` written where he reads `sf` |
| 11-11 2.301 (STAGED GATHER) | a dynamic holds its own ink only (`fp` where he reads `p`) | tiles 11 of 12 [L] | LIVE; `OMR_WORD_OWNS_ITS_INK` True, `3dd07f3de` on main [C]; Sean 11-11 "add the rule fix then land" |
| 11-11/12 2.303 (STAGED) | letters inside a printed word are the word's (`mp` in `sempre`); an unread word takes its sibling's reading | 12 of 12; 14 of 15; 23 of 38 changed places unjudged [L] | LIVE; `OMR_LETTERS_ARE_THE_WORD`, `OMR_UNREAD_WORD_SIBLING` True, `25bab2ce9` on main [C]; Sean "Land it". Not wired: word+dynamic pairing for a guessed word |
| 11-19 2.320 / 2.322 (small tests) | notes written on dynamic letters; "dynamics and words claim after heads" | at least 12 of 4,308 Litolff, 4 of 4,562 Brahms notes; one owner 89.6% / 87.8% [L] | NO LANE both; closed by us ("words already claim first") |
| 11-27..29 2.365 / 2.366 / 2.367 (STAGED) | a beam's ink lost to a hairpin/word claim; a stem tip that ends on a hairpin; a hairpin needs two arms | 40 notes with `claimed_ink_at_tip` on 14 strokes; Sean's 24 tiles: 14 real beams, 2 corners, 8 rightly not beams [L] | `OMR_HAIRPIN_TWO_ARMS` True [C]; Sean 11-29 "Land the 2 beam leftovers"; ROADMAP status column EMPTY for all three rows |
| 12-01 2.377 (STAGED GATHER; branch `lane-2.377`) | a hairpin claims its ink before an arc is traced; a hairpin read by two straight arms meeting at a point | on the branch row: +7 p15, +7 p13, +1 p8, 0 false; wedges p15 14 -> 21 [L] | NOT ON MAIN: `OMR_HAIRPIN_ARMS`, `OMR_ARC_STOPS_AT_HAIRPIN` exist only on `lane-2.377` (7 commits ahead) [C]; main's ROADMAP status column empty; opened on Sean 12-01 "Start that fix - hairpin first"; never closed by anyone |
| 12-02 2.378 stage 5h (STAGED; branch `lane-2.378-s5h`) | a dynamic's claim shrinks to its own letter ink | ~30 of 175 dynamics shrink [L] | NOT ON MAIN: `OMR_DYNAMIC_OWN_INK` branch-only [C]; parked, Sean "Do it" to the parking |
| 12-04..07 2.378 stages 6g, 6k/6m, 6n (STAGED GATHER) | hairpins read on the one page driver; from page ink; filed once on the staff above | Brahms p8 42 hairpins / 79 rows, byte-identical; 79 rows -> 42 [L] | LIVE; `OMR_HAIRPIN_PAGE_INK`, `OMR_HAIRPIN_STAFF_ABOVE` True [C]; Sean 12-04 "Land both on", 12-07 "Yes, turn on" / "On". Not read: Litolff, the whole sample |
| 12-02..07 2.383 (STAGED ADJUDICATE, `ink_owner.py`) | dynamics (and four other deciders) ask the one ink gate | Brahms judged right->wrong 0, red bars 92 -> 90 [L] | LIVE; `OMR_INK_GATE_MORE_DECIDERS` True (`ink_owner.more_asked`), r7 `1eacfcb01` on main [C]; Sean 12-07 "Land with both on"; r7's rule "CONVENTION ASSUMED, not confirmed by Sean" |
| 12-03..10 2.392 (STAGED; branch `lane-2.392`) | every letter of a dynamic is read (`OMR_DYNAMIC_CLAIMS_EVERY_LETTER`) | two rounds; no landing proof | NOT ON MAIN (5 commits, branch-only) [C]; parked by us 12-10 "Reopen after a letter is split from a beam by ink (2.407)"; Sean 12-09 "I guess it is possible" answered one question only |
| 12-08 2.390 (STAGED) | a sharp fused with the letters of `più` is still a sharp | — | landed ON, `0c5ec00bd` on main [C]; Sean "Land both on" |
| 12-08 2.401 (STAGED) | a dynamic never takes a notehead it touches | — | LIVE; `OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES`, `OMR_WORD_GIVES_UP_A_HEAD_BY_INK` True, `4f546ca1b` on main [C]; Sean 12-08 "land on". One named case not built -> 2.413 |
| 12-08..11 2.407 (STAGED GATHER, `word_ink.py`) | a word or dynamic holds its letters by ink, never a beam crossing its box | — | LIVE; `OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK` True, `67d0dc82a`, `e87f04e46` on main [C]; Sean 12-10 "Read one Brahms page then land", 12-11 "Land it" |
| 12-09 2.413 (branch `lane-2.413`) | a dynamic is read only where its letters' ink is (a `dynamicF` box, score 0.43, over a real head) | 4,026 dynamic boxes read; 103 head refusals by a dynamic's ink (Litolff 53, Brahms 50); of 56 looked at, 52 are a real f/p/sf hook, ONE a real note [L, the lane's own look, not judged] | NOT BUILT; branch holds cause-and-count only [C]; ours |
| 12-11 2.431 / 2.434 | who claims first (a boxed dynamic before the head claim); a sharp also boxed as a dynamic | run-on trial gained 0 of 78 [L] | 2.431: cause and size, nothing kept (branch `lane-2.431`, 1 commit [C]); 2.434 STOPPED before build (Sean "Build scoreboard."); Sean 12-11 "Why are the previous readers not finding those dynamics? That should have been ink claimed long before measure math." |
| 12-13/14 2.483 (STAGED GATHER) | straight-armed hairpins: 33 of 79 on Sean's Brahms page not written | Brahms p1 hairpins right 46 -> 56; 23 remain in six causes [L] | LIVE; `OMR_HAIRPIN_STRAIGHT_ARMS` True, `fa1cb82d2` on main [C]; landed by the manager under Sean's standing "Land anything that is finished and meets our general criteria" — ours |
| 12-14 2.487 (STAGED ADJUDICATE) | spell a dynamic from its letters; the `s` of `sf` by ink | 6 of 9 fixed (of 12 asked); `s` by left-third ink separates 3 of 7 — STOPPED AT THE TRACE [L] | LIVE; `OMR_DYNAMIC_LETTER_SPELLING` True, `b4eae2bb0` on main [C]; Sean 12-14 "Land all 3" |
| 12-14 2.496 (STAGED; branch `lane-2.496`) | the orchestra as witness: a dynamic printed down the system is read on every staff | landing test FAILS: 7 of 15; 4 of 12 changes false [L] | NOT ON MAIN: `OMR_DYNAMIC_ORCHESTRA` branch-only [C]; held by us ("the orchestra witnesses WHERE a marking is printed, not WHICH") |
| 12-14 2.513 (trace; branch) | where non-note marks are first lost on Sean's bars | hairpins: never boxed 12, refused at ADJUDICATE 8, bound to an unwritten note 4 [L] | trace only, `c77d67be1` NOT on main [C]; stopped by us |
| 12-14 2.520 (STAGED ADJUDICATE) | the ink of a dynamic is never counted as a beam | — | LIVE; `OMR_BEAM_IS_A_BEAM` True, `e42121e36` on main [C]; Sean 12-14 "Land both". Not fixed: a hairpin wedge counted as a beam (Brahms p16), an `ff` crossbar (p18) |
| 12-15 2.550 (STAGED ADJUDICATE/EXPORT) | a dynamic belongs to the note it stands at, not the bar crop its letters fall in | dynamics wrong->right 3; anchor bar differs from written bar 22/58/6/11 [L] | LIVE; `OMR_DYNAMIC_AT_ITS_NOTE` True, `71c84b0d7` on main [C]; but `export.MOVE_ONE_PIECE_DYNAMICS = False` (plain one-piece moves built, off in code) [C]; Sean 12-15 "Land it". Class (b), a dynamic box on word ink, not built |
| 12-16 2.558 | a dynamic belongs to the staff it is printed under | 239 gap dynamics, all on the staff above [L] | stopped at the count: the rule was in place since 2.68; `3b619e50e` NOT on main [C]; ours ("manager's mistake" noted) |
| 12-16 2.587 (three rounds; `benchmarks/dynamics-own-losses-2587-2026-12`) | the dynamics' own losses: an own-box second look; a look at a named place (the "closer look" for letters) | second look right->wrong 4 for wrong->right 7; named-place look reads 2 of 12 at usual scale, 5 smaller [L] | CLOSED, nothing built; `d9d176f4c` (print sheet) NOT on main [C]; ours. Its named build ("the detector's second look at letter_look's scale, GATHER") never taken |
| 12-16..18 2.588 (STAGED, `word_near_miss.py`) | the closer look across a system places a playing WORD on its staff | words Litolff +1, Brahms +2; red bars 82->82 / 69->69; judged right->wrong 0 [L] | `OMR_WORD_INK_ECHO_ALL_WORDS` True [C]; Sean 12-18 "yes any word". r1 switch `OMR_UNREAD_LINE_PRINTED_LETTERS` False [C] (allow-list, never landed; 2.590 found it turns a Flute `f` into `fp` [L]) |
| 12-16..18 2.589 (STAGED GATHER/ADJUDICATE) | hairpins joined to other ink; a tip not blocked by barline ink | Brahms +4 hairpins on the sample; p1 unwritten->right 3 [L] | LIVE; `OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK` and `OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS` True, `62ec3878a`, `8908d2041` on main [C]; Sean 12-18 "That should just be 1 hairpin each." Leftover: the tip's note is still found by box nearness |
| 12-16 2.590 | in a two-voice bar the dynamic above the staff is that staff's | count only | stopped at the count; `d4ed3f28b` NOT on main [C]; ours |
| 12-18 Probes F, F2, F3 (ledger `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`) | F: cause of dynamics losses; F2: letters read from ink; F3: again with a stem set aside | F: `adjudicate_dynamic` spells detector boxes; F2 reads 13 of 34 lost, changes 10 of 251 right — gate fails; F3 reads 16 of 34, changes 1; blocker = a stem ending on a letter [L] | NO LANE x3, ours. F's "Breitkopf unreadable" corrected by F2 (wrong raster). F3 named two missing tools (below) |
| 12-18 Probe G; 12-19 Probe W (words) | which words are lost and why | — | NO LANE, ours; G's "saved reading holds no text-reader output" corrected by 2.601 round 4 |
| 12-18 Probe I + 2.601 round 4 (hairpins "read, then lost") | is a decided hairpin dropped at EXPORT? | 62 decided anchors, 59 written; the lean read lacked `wedge_anchor`; "no wiring gap in EXPORT" [L] | NO LANE; `966d6aa18` on main [C]; ours |
| Probe T | is touching ink the likeness? | "touching is not the likeness" [L] | NO LANE; ours |
| 12-19 2.602 rounds 1-3 (STAGED; Opus study then builds) | a better way to identify, label and claim words and dynamics: (a) catalog with "close" — built; (b) kind by typeface — FAILS; (c) text lines claim first — FAILS; (d) the page's own exemplars — NOT PROBED; (e) second reading — worse; (f) two rules built | "closest staff" wrong 3 of 10, "fights confirmed facts in 6 of 26"; probes on letter count / closest staff: none passes; R3 dynamics +5 [L] | R3 LIVE: five word switches True (`OMR_KEEP_REFUSED_WORD_READINGS`, `OMR_WORD_INK_ECHO`, `OMR_WORD_NEAR_MISS_CATALOG`, `OMR_WORD_LETTER_NOT_DYNAMIC`, `OMR_WORD_DYNAMIC_WRITTEN_IN_ITS_OWN_BAR`), `565506e21`, `36a618db2` on main [C]; opened by Sean 12-19 "Can you send an opus agent out..."; sent to the ledger by us: "one `f` boxed twice needs a per-letter stroke reader; word letters read as dynamics need line-of-type grouping" |
| 12-22 2.617 | scorer fix only (how dynamics/words are checked) | — | `d5280a524` on main [C]; Sean 12-22 "Yes fix it" / "Land the checker fix when ready" |
| 12-23 "The slash and the claim order" (manager, code read, nothing run) | why a slash wins ink a dynamic should already hold | `page_tremolo` asks no claim row; its give-up test is a BOX test; the slash reader was never connected to the letters' ink (2.407) [L] | no build; opened by Sean 12-23 "A dynamic or word should already be claimed. How is this happening?" |
| 12-23 Probe BO | dynamic letters read across staff lines by ink | dry run FAILS "as 2.107's did" [L] | NO LANE; ours. Named what must exist first: local staff-line removal that restores crossing strokes + a stroke reader (2.402 r5 `staff_line_rows` / `restore_on_lines`); cheapest next probe: the 4 `s` boxes dropped as twins |
| 12-23 evening Probe BX r1-r2 (the dynamics probe of the four) | count letters by boxes; doubt signals on a spelled dynamic | 66 hidden; doubt signals catch 17 of 35 Litolff, 4 of 14 Brahms for 32 and 8 right turned blue [L] | NO LANE; ours; proposed a blue doubt "the dynamic, or no dynamic at all — a NEW kind of candidate, Sean's call" — not found asked |
| 12-23/24 2.626 r1-r3 (STAGED) | a notehead that touches a dynamic keeps its own ink (filled oval, or a ring closed round paper) | fast tier 14884/0 [L] | LIVE; `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING` True, `29421ea44`, `b3c9dbde4` on main [C]; landed under the standing "Land anything that is finished..." — ours |
| 12-23 2.629 (staccato) | a staccato is never the knob of an `f` or `sf` | Litolff extras 24 (one piece with a larger mark 8 to 10); one-piece rule removes 10, changes 0 right [L] | OPEN per row; Sean 12-23 "Open all" |
| 12-24 Probe CD (hidden losses, all kinds) | sort the 304 written-wrong-with-no-warning marks by what was on file | dynamics by class D1/D2/D3/D4: 23 and 10 / 9 and 8 / 1 and 1 / 13 and 0 (Litolff and Brahms); 13 of 23 p7-p8 seam rows are dynamics; "a dynamic spelled with no candidates though its letters disagree" 14 and 2 [L] | read-only; no lane; ours |
| 12-24 Probe CI r1-r3 | r1: `s` by ink mass, letters by ink bodies; r2: "spelled from the letters its own ink shows"; r3: third publisher (Novello) | r1 G1 reads 12 of 16, turns 10 of 67 right lone `f` into `sf` — FAILS; G2 reads 9, disagrees on 8 and 2 right — FAILS; r2 reads 18 Litolff, 5 Brahms, changes 0; r3 Novello 5 fire, 3 right; placement loss 7 and 0 [L] | r1 no lane (ours); r2 became 2.644; r3 corrected r2's "letters filed in the neighbouring bar" and became 2.645 |
| 12-24/25 2.644 (STAGED GATHER `dynamic_letters_ink.py` + ADJUDICATE) | a dynamic is spelled from the letters its own ink shows; every change written BLUE | 24 dynamics change; Brahms 2 wrong->right + 2 unwritten->right; full-size Litolff (carried truth) 15 + 3 [L] | LIVE; `OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK` True, `03807ff4a`, `71d0f7a5c` on main [C]; Sean 12-24 "Starts builds"; landing by the manager; the rule's wording "not yet put to Sean". Leftover: cross-staff twin join still by box containment |
| 12-24 2.645 (STAGED EXPORT) | a dynamic at the end of a word is written in the bar where its own letter stands | seven doubled `p` on Litolff p7 gone [L] | LIVE; `export.word_dynamic_in_its_own_bar_on` True, `cf618c81a` on main [C]; rule ours |
| 12-25 Probe CY r2 | erase every accounted mark; read what is left | leftover 0.4-1.7% of a page, mostly letters; 83 leftover letter clusters -> 4 lost words read right [L] | CLOSED as a lane; ours |
| 12-25 2.656 r2 | every layer files each mark's end | 405 dynamic letters with NO reason on record (150, 57, 41, 129, 28), all dropped inside `adjudicate_dynamic` unnamed [L] | `7ae7f38e6` on main [C]; a tool, no switch; Sean 12-25 "not just what is lost" |
| 12-25 2.657 Probe CZ r1-r3 | what are the 405? | 306 accounted another way (110 second boxes, 196 word-owned ink), 57 truly missing (7 of 12 looked at are real dynamics), 42 cannot tell [L] | NOT A LANE; subject passed to 2.659; Sean "Yes" to the probe; closed by us |
| 12-25 2.658 (STAGED EXPORT; branch `lane-2.658`) | a guessed or unread word in a bar with no notes is written by STAGED's own direction writer | — | NOT ON MAIN: `d958790d7`, 1 commit ahead, not an ancestor of HEAD or `origin/main` [C]; the row says "REPAIRED ... ready to land"; Sean 12-25 "Yes repair" |
| 12-25 2.661 | this study | today's count (Litolff and Brahms): `sf` with the `s` not read 18 and 3; letters miscounted 18 and 5; dynamic written where none printed 8 and 13; dynamic not read 9 and 11; hairpins 2 and 18; hidden 41 of 53 and 19 of 32 [L] | OPEN; Sean 12-25 "Have it figure out what is keeping all of those last ones from being read." |

---

## 2. The switches (each predicate CALLED from fresh python with every `OMR_*` unset — "OMR vars left: 0") [C]

| switch | default today (called) | function that reads it | guarded code exists? |
|---|---|---|---|
| `OMR_DYNAMIC_OWN_CLAIM` | ON | STAGED `claims.dynamic_own_enabled` (`claims.py:374`; also needs `words_first_enabled()`) | yes (`gather.py`, `claims.py`) |
| `OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK` | ON | STAGED `word_ink.letter_ink_enabled` (`word_ink.py:427`) | yes |
| `OMR_DYNAMIC_AT_ITS_NOTE` | ON | STAGED `adjudicators/text.dynamic_at_its_note_enabled` (`text.py:51`) | yes; but constant `export.MOVE_ONE_PIECE_DYNAMICS = False` (`export.py:7722`) keeps one part off in code |
| `OMR_DYNAMIC_LETTER_SPELLING` | ON | STAGED `text.dynamic_letter_spelling_enabled` (`text.py:56`) | yes |
| `OMR_DYNAMIC_LEXICON_WORD` | ON | STAGED `text.dynamic_lexicon_word_enabled` (`text.py:334`; also read in `lilypond.py`) | yes |
| `OMR_DYNAMIC_INK_PICK` | **OFF** | STAGED `infer.dynamic_ink_pick_enabled` (`infer.py:258`) | yes — `inferences.collapse_dynamic_by_ink` still in tree |
| `OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK` | ON | STAGED `dynamic_letters_ink.enabled` (`dynamic_letters_ink.py:42`); wired at `gather.py` (`gather_dynamic_letters_ink`) and `text.py` | yes |
| `OMR_WORD_DYNAMIC_WRITTEN_IN_ITS_OWN_BAR` | ON | STAGED `export.word_dynamic_in_its_own_bar_on` (`export.py:8111`) | yes |
| `OMR_WORD_LETTER_NOT_DYNAMIC` | ON | STAGED `claims.word_letter_not_dynamic_enabled` (`claims.py:536`) | yes |
| `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING` | ON | STAGED `notehead_precision.hollow_head_on_a_dynamic_enabled` (`notehead_precision.py:3252`) | yes |
| `OMR_INK_GATE_MORE_DECIDERS` | ON | STAGED `ink_owner.more_asked` (`ink_owner.py:409`) | yes |
| `OMR_CLAIM_WORDS_FIRST` / `OMR_WORD_OWNS_ITS_INK` / `OMR_LETTERS_ARE_THE_WORD` | ON / ON / ON | STAGED `claims.words_first_enabled` / `word_ink_enabled` / `letters_are_the_word_enabled` | yes |
| `OMR_UNREAD_WORD_SIBLING` | ON | STAGED `text.unread_word_sibling_enabled` | yes |
| `OMR_UNREAD_LINE_PRINTED_LETTERS` | **OFF** | STAGED `text.unread_line_printed_letters_enabled` (2.588 r1, allow-list) | yes, never landed |
| `OMR_WORD_OWN_INK` / `OMR_WORD_GIVES_UP_A_HEAD_BY_INK` | ON / ON | STAGED `word_ink.enabled` / `word_ink.head_by_ink_enabled` | yes |
| `OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES` | ON | STAGED `ink_owner.stem_past_the_letter_enabled` | yes |
| `OMR_KEEP_REFUSED_WORD_READINGS` / `OMR_WORD_INK_ECHO` / `OMR_WORD_NEAR_MISS_CATALOG` | ON / ON / ON | STAGED `word_near_miss.keep_readings_enabled` / `echo_enabled` / `catalog_near_miss_enabled` | yes |
| `OMR_WORD_INK_ECHO_ALL_WORDS` | ON | STAGED `word_near_miss.echo_all_words_enabled` | yes; the older constant `ECHO_ALL_PLAYING_WORDS = False` is still at `word_near_miss.py:106` |
| `OMR_BEAM_IS_A_BEAM` | ON | STAGED `adjudicators/rhythm.beam_is_a_beam_enabled` | yes |
| `OMR_BOX_KIND_SIZE` | ON | STAGED `box_kind.enabled` | yes |
| `OMR_HAIRPIN_REACH` | ON | STAGED `hairpin_reach.enabled` (`hairpin_reach.py:36`) | yes |
| `OMR_HAIRPIN_STAFF_ABOVE` | ON | `hairpin_reach.staff_above_enabled` (`:45`; needs REACH) | yes |
| `OMR_HAIRPIN_NOT_A_BEAM` | ON | `hairpin_reach.not_a_beam_enabled` (`:60`) | yes |
| `OMR_HAIRPIN_TWO_ARMS` | ON | `hairpin_reach.two_arms_enabled` (`:72`) | yes |
| `OMR_HAIRPIN_STRAIGHT_ARMS` | ON | `hairpin_reach.straight_arms_enabled` (`:391`) | yes |
| `OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS` | ON | `hairpin_reach.reach_isolated_without_point_marks_enabled` (`:410`) | yes |
| `OMR_HAIRPIN_BIND_PAGEWIDE` | ON | STAGED `hairpin_bind.bind_enabled` (`hairpin_bind.py:53`); callers `arc_claim`, `ownership`, `export` | yes |
| `OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK` | ON | `hairpin_bind.tip_ignores_barline_ink` (`:69`) | yes |
| `OMR_HAIRPIN_PAGE_INK` | ON | STAGED `gather.hairpin_page_ink_enabled` (`gather.py:16553`) | yes |
| `OMR_CV_HAIRPINS` | **OFF** (LEGACY) | LEGACY `transcribe._cv_hairpins_enabled` (`transcribe.py:3178`) | guards only the LEGACY exporter; STAGED gathers the CV reader regardless |
| `OMR_PARTIAL_DYNAMICS` | **"off"** (LEGACY) | LEGACY `export._partial_dynamics_mode` (`tools/omr/export.py:1464`) | yes, LEGACY only |
| `OMR_WEDGE_RESCUE`, `OMR_DOT_POSITION_OVER_WEDGE` | ON, ON | `gather.wedge_rescue_enabled`, `aug_dot_join.dot_position_over_wedge_enabled` | staccatissimo wedge — NOT hairpins |
| `OMR_DYNAMIC_CLAIMS_EVERY_LETTER` | **NOT IN THE TREE** | none; only on branch `lane-2.392` | no code on main |
| `OMR_DYNAMIC_ORCHESTRA` | **NOT IN THE TREE** | none; only on branch `lane-2.496` | no code on main |
| `OMR_DYNAMIC_OWN_INK` | **NOT IN THE TREE** | none; only on branch `lane-2.378-s5h` | no code on main |
| `OMR_HAIRPIN_ARMS`, `OMR_ARC_STOPS_AT_HAIRPIN` | **NOT IN THE TREE** | none; only on branch `lane-2.377` | no code on main |
| (no switch) `gather_letter_look` (2.107) | always runs | STAGED `gather.py:13635`, called at `:19761` | — |

`docs/flags-2026-09.md` agrees with every called default above [C]. `python3 -m tools.docindex switch` reports "no predicate of that name is read from the environment" for the two branch-only dynamic switches I asked it about [C].

---

## 3. Sean's rulings on dynamics and hairpins (quote, date, where recorded)

Line numbers are `docs/DECISIONS.md` unless another file is named.

1. 2026-10-08 — *"I am not sure if we should try to separate dynamic markings from descriptive words because they only mean something together. I think we should expand our library/catalog of words to include small phrases..."* (line 1563; supersedes the same-day 1562 "yes to both - land it and do another round").
2. 2026-10-08 — word and dynamic are one marking when *"Same line, close"* (1568); *"Yes, wire the export"* (1569).
3. 2026-10-09 — *"That is piu. When p is by itself it is piano when it is surrounded by other letter the context solves it. There is no such thing as iu or sem-re. It has to be sempre or piu."* (1574).
4. 2026-10-09 — *"This need to be a deductive rule"* / *"It's not just always a word - only if it makes a word we know"* (1575).
5. 2026-10-09 — *"Send the dynamic rule. It sits below the staff it belongs to."* (1587).
6. 2026-10-09 — *"Hairpins and dynamic markings will often cross many bars. Can we make dynamics system specific rather than cell specific?"* / *"They will still need a single point to start or end - connected to a note"* (1594).
7. 2026-10-09 — *"If it is on a note, it starts on the note. If it's between notes, it impacts the next one coming up. It's meant to give the musician a heads up."* (1595); tile 10 *"p cresc. with f on beat 1 of next measure"* (1598).
8. 2026-10-09 — *"The thickness on a beam is always more than a hairpin"* (1592); *"A beam must not only connect to its note but also to another note..."* with his open question whether ink once read as a hairpin may still be a beam (1590; no ruling).
9. 2026-10-13 — *"sf should be read as a dynamic - it is letters"* (ROADMAP 2.107 row; repeated in DECISIONS line 189).
10. 2026-10-13 — *"Sf - sforzando is a very specific dynamic treatment - not a "usual dynamic". can it just say dyn? in blue"* (1707); *"or even better - maybe the closest dynamic we can guess with the info that we have?"* (1708); then *"land with blue dyn only"* (1710).
11. 2026-10-15 — *"Blue dynam should be marcato"* (ROADMAP 2.139 row).
12. 2026-10-28 — *"Words inside staff are almost always short"* (824).
13. 2026-10-29 — *"Also arcs as well as words and dynamic markings need to be treated system or page wide not based on individual measures."* (810); *"Same with arcs and dynamics (hairpins)"* (795).
14. 2026-10-30 — *"the actual symbols reach past cell and should be read page wide."* (`docs/page-facts.md` line 193).
15. 2026-10-31 — *"hairpins are always below the staff any notes next to a hairpin below it belong to the staff below any notes above a hairpin belong to the staff above"* (735; page-facts 251).
16. 2026-11-02 — *"Those short wedges are hairpins"* (703).
17. 2026-11-02 — *"all hairpins are below and those from the crop belong to the staff above, not the notes they are closest to. Accents can be above or below but are always only for one note. Hairpins can be one note in length also but only hairpins can be longer than a note"* (702).
18. 2026-11-02 — *"it is common to find a hairpin stretch from bar 12-16 on every staff that there is music on in that system. it is not a rule but something worth exploring..."* (701).
19. 2026-11-10 — on dynamic claim boxes: *"My only concern would be that the boxes are the appropriate sizes and that they're not taking in other things."* (607).
20. 2026-11-11 — *"it boxes MP, but it's actually a part of the word sempre. So that should be a word"* (ROADMAP 2.303 row).
21. 2026-11-25 — *"Tau 3 is a part of an F. That's actually a part of sfor..."* (436; a sharp read on dynamic ink).
22. 2026-11-27 — *"Beams are thicker and are a single stroke a second beam on the staff runs mostly parallel. A hair pin is a specific. Symbol with thinner ink that forms a v shape on its side...."* (380).
23. 2026-11-29 — *"Hairpins should be read first on the page-wide level and then already be claimed, so they could not be reclaimed as a flag or anything on the tip"* (376).
24. 2026-12-01 — *"the hairpin begins wherever it is locationally in the bar - irregardless of ties"* (345; page-facts 243); and *"Start that fix - hairpin first"* (ROADMAP 2.377 row).
25. 2026-12-02 — touching ink: *"My gut is that it should go to whichever symbol would be harder to read without the ink. Since words are pretty easy to read, I think they should give up the ink?"*, our reading put back and confirmed *"Yes"* (335; page-facts 576).
26. 2026-12-07 — *"hairpins are always on the bottom of a staff, always under a staff"* (313).
27. 2026-12-09 — can a real whole note touch the hook of an f? *"I guess it is possible"* (302; page-facts 573).
28. 2026-12-11 — *"Why are the previous readers not finding those dynamics? That should have been ink claimed long before measure math."* (ROADMAP 2.431 row).
29. 2026-12-15 — *"That is a p. Dynamics always are under the staff unless there are multiple voices in the measure - then there is more freedom around that rule"* (204; page-facts "Words and marks between staves").
30. 2026-12-16 — *"...dynamic markings are written up and down a system on different staffs... once it identifies a few dynamics like crescendo words or letters like P or F, that it takes a closer look in those same bars throughout the rest of the system."* (191).
31. 2026-12-16 — *"...others are dynamics that should be read by the initial word reader and claimed..."* (189).
32. 2026-12-16 — the strong rule: boxes are only for identifying; the read comes from the ink itself (186; cited by 2.644).
33. 2026-12-18 — *"That should just be 1 hairpin each."* (157; a hairpin across a barline is one hairpin); *"yes any word"* (159).
34. 2026-12-19 — *"Can you send an opus agent out to work on a better way to identify, label and claim words and dynamics? Do we need a better catalog..."* (154); on `pesante`: *"1-3 look like they belong to staff below them. 4-5 look like they are underneath their staff."*; *"When they are not crowded they generally will belong to the staff they are closest to? Maybe?"* (page-facts "Words and marks between staves").
35. 2026-12-22 — *"Words should be the easiest since OCR has focused on that for the longest. Piu F is a unified dynamic (piu almost always comes before something else as a modifier - rarely it is seen by itself meaning more tempo.)"* (110; page-facts 271).
36. 2026-12-23 — *"For slashes. It sounds like it may need to move on the order in which it reads? Are we claiming ink they way I want it to? A dynamic or word should already be claimed. How is this happening?"* (ledger FINDINGS heading, line 1464 — I did not find it as its own DECISIONS line).
37. 2026-12-25 — *"Yes repair"* (18; 2.658); *"Let's send another agent out on Dynamics also. Have it figure out what is keeping all of those last ones from being read."* (13).

---

## 4. Disagreements, and our rules that stand with no word from Sean (listed; no winner picked)

Document against document, or document against tree:
1. DECISIONS line 159 (12-18) says the any-word widening is "Not yet in the code ... `ECHO_ALL_PLAYING_WORDS = False`"; page-facts and the flags table say ON since 12-18. Tree: `echo_all_words_enabled()` True, and the constant `ECHO_ALL_PLAYING_WORDS = False` is also still there.
2. page-facts "expression and dynamic words keep the upper staff" / Sean 12-19 on `pesante` (tiles 1-3 the staff below, 4-5 their own staff) / his "closest staff ... Maybe?" / 2.602's finding that closest-staff is wrong 3 of 10 and "fights confirmed facts in 6 of 26" [L].
3. `più f`: 10-08 "word + dynamic joined as one marking" (a `<words>` plus a `<dynamics>`); 12-22 "a unified dynamic"; Probe CI (12-24) still files "Brahms 'piu f' x5 (the truth makes it one dynamic; piu is a word)" as a truth-or-scorer fault; 2.602 R1 counts "the `f` of `più f`, which his truth files as one word". Whether `più p`, `sempre f`, `poco f` follow is recorded as ours by likeness, not his.
4. Sean 10-13 "closest dynamic we can guess" then "land with blue dyn only" (a narrowed dynamic is ONLY a blue `dyn.`); 2.644 (12-25) writes a re-spelled dynamic blue as a SPECIFIC spelling. The 2.644 rule wording is marked "not yet put to Sean".
5. Sean 12-16 expects dynamics "read by the initial word reader and claimed"; DECISIONS line 189 itself says this "is NOT how it is built (not yet put back to him as a question)".
6. Sean 12-23 "A dynamic or word should already be claimed" against the tree read of the same morning: the slash reader's give-up test is a box test and it was never connected to the letters' ink. Nothing built since (not found).
7. 2.378 stage 6k/6m note "which staff owns a between-staves hairpin NOT decided" against the page fact and Sean 12-07 "always under a staff".
8. 2.487's row cites the brace fact (page-facts line 618, which is about part NAMES such as `Hr.`) for words in a dynamics lane.
9. ROADMAP rows 2.18, 2.18b, 2.27d, 2.6c (second half) still say "BUILT on ..., not merged" beside "done"; their commits are on main [C].

Our rules and numbers with no word of his:
10. 2.68 "about 1.5 staff spaces" for "close"; 2.245 "a hairpin narrower than 1.6 sp is a letter"; 2.254 "3 sp accent limit is ASSUMED"; 2.74's thickness cuts; 2.644's cuts (0.65 sp of blank paper, the `s` cut 0.06); 2.383 r7 rule "CONVENTION ASSUMED, not confirmed by Sean".
11. 2.644 and 2.645 rule wordings (ours); 2.626's rule (landed under the standing instruction).
12. "The neighbours say WHERE, never WHAT" (our reading of his 12-16 closer look; not put back). The closer look for dynamic LETTERS was never built (2.587 closed by us); only the word half was (2.588).
13. The two-voice boundary from his 12-15 answer: "NOT built". Open and not put to him: a dynamic under a staff that RESTS while the staff below plays (3 cases [L]).
14. Sean 11-27 beam-or-hairpin: our one-level-up reading not put back; his 10-09 question "once read as a hairpin may it never be a beam?" has no ruling; 2.520 leaves a hairpin wedge counted as a beam (Brahms p16).
15. LilyPond `_lily_wedge_plan` ends an "under" hairpin on the stop note, not the barline — "needs a ruling" since 11-03 in the waiting list; no answer found.
16. Probe BX's blue doubt "the dynamic, or no dynamic at all" — "Sean's call", not found asked.
17. Closed, parked or landed by us only: 2.413, 2.431, 2.392 (park), 2.496, 2.513, 2.558, 2.587, 2.590; landings of 2.483, 2.626, 2.644, 2.645 under the standing "Land anything that is finished and meets our general criteria"; "no lane" on Probes F, F2, F3, G, I, T, W, BO, BX, CD, CI r1, CY, CZ.

---

## 5. Ideas tried more than once; ideas named and never tried

**Tried more than once.** (1) Reading a dynamic's letters from the INK instead of from detector boxes — at least nine times: 2.107's letter look and ink pick (10-13), 2.487's `s` by left-third ink (12-14), Probe F2, Probe F3 (12-18), 2.587 round 3, 2.602's letter-count probes (12-19), Probe BO (12-23), Probe CI round 1 by ink mass and ink bodies (12-24), Probe CI round 2 which became 2.644 — the only one that landed, and it lands blue. (2) A second detector look at letters: 2.107 (live), 2.587 (closed). (3) "A letter inside a word is the word's, not a dynamic": the 10-08 OCR-string drop (superseded the same day), 2.68, 2.139, 2.303, 2.550 class (b) (not built), 2.602 R3 `OMR_WORD_LETTER_NOT_DYNAMIC`, Probe CI. (4) Who owns touching ink, and the shape of the dynamic's claim: 2.76, 2.284b, 2.296, 2.301, 2.378-5h (parked), 2.383, 2.392 (parked), 2.401, 2.407, 2.413 (not built), 2.431 (nothing kept), 2.520, 2.626. (5) The system or orchestra as a witness: 2.254's across-the-system hint (measured only), 2.303's sibling, 2.496 (failed its landing test), 2.587's closer look (closed), 2.588's echo (landed for words). (6) Which staff owns a dynamic: the September owner-domain work, 2.27d, 2.68, 2.558 (found already in place), 2.590 (count only), 2.602's closest-staff probe (none passes). (7) Hairpin against beam: 2.18b, 2.25b (reverted), 2.74, 2.261, 2.365/2.366/2.367, 2.520. (8) Hairpin reach: the CV reader, 2.254, 2.366(a), 2.377 (branch only), 2.483, 2.589. (9) Hairpin/arc/word ordering: 2.253 (count only), 2.377 (branch only), 2.378-6g. (10) Dynamics claimed "before" something: 2.221, 2.296, 2.322 (no lane), 2.431 (nothing kept), the 12-23 slash read (nothing built).

**Named and never tried** (each is named in a row or FINDINGS; I found no probe or build for it). 2.602 way (d) "the page's own exemplars: not probed". Line-of-type grouping for word letters read as dynamics (2.602 to ledger). A per-letter stroke reader for "one `f` boxed twice" (same). Local staff-line removal that restores the crossing strokes before a letter stroke reader (Probe BO; the 2.402 r5 helpers named). The saved reading keeping each stem's ink run with its head, so a stem ending on a letter can be set aside (Probe F3, tool gap a); sorting F3's 71 "invented" reads (gap b). Probe BO's cheapest next probe: the 4 `s` boxes dropped as twins. Probe BX's blue doubt on a spelled dynamic, including "dynamic or no dynamic at all"; Probe CI's flag "a tripled letter is written blue with one letter fewer as its other reading" as a flag (2.644 reduces a tripled letter inside its own rule — `dynamic_letters_ink.py:79` — which is not the same thing). The closer look for dynamic letters at GATHER at letter_look's scale (2.587's named build). Connecting the slash reader to the letters' ink (12-23 read). The two-voice narrowing; the resting-staff question. Hairpins across a SYSTEM break (2.223 "next"). A hairpin search driven by the across-the-system hint (2.254: "Measured, not built as a search"). Anchoring of dynamic WORDS; pairing a guessed word with its dynamic (2.68, 2.303 open items). 2.221 m4, words inside the staff. `MOVE_ONE_PIECE_DYNAMICS` (built, constant False). The hairpin tip's note by ink instead of box nearness (2.589 leftover). The cross-staff twin join by ink instead of box containment (2.644 leftover). 2.413's "a box with no letter ink claims nothing". 2.434, a sharp also boxed as a dynamic (stopped before build). The LilyPond hairpin-end ruling. 2.377's two built switches were never merged, never read on a whole page on main, and never closed.

---

## 6. What a document claims and the tree contradicts

1. ROADMAP 2.661 lists `OMR_DYNAMIC_CLAIMS_EVERY_LETTER` and `OMR_DYNAMIC_ORCHESTRA` among the switches already tried. Neither name is read anywhere in `tools/` on main; each exists only on its lane branch (`lane-2.392`, `lane-2.496`) [C].
2. ROADMAP 2.658: "REPAIRED ... ready to land". `d958790d7` is not an ancestor of HEAD or of `origin/main`; the repair is not in today's product [C].
3. ROADMAP 2.377 has an empty status column on main; the branch row says "Built 2026-12-01 (`lane-2.377`, both OFF)". The two switches are not on main [C].
4. `python3 -m tools.docindex` state words: 2.407 "starts OPEN, ends BUILT OFF"; (from the earlier sweep) 2.483 "BUILT OFF", 2.550 "PARKED", 2.589 / 2.296 / 2.602 "OPEN". The tree has each lane's commits on main and its switch ON [C]; the index takes the last status word in a long row.
5. The 2.661 row and the brief name a `cv_hairpins` reader. There is no module of that name: the reader is `tools/omr/hairpin_detection.py::detect_hairpins`, tagged `READERS.CV_HAIRPINS`. LEGACY `OMR_CV_HAIRPINS` is OFF, yet STAGED gathers the CV hairpins regardless [C].
6. DECISIONS line 159: the any-word echo "Not yet in the code". The predicate returns True today [C] (item 1 of section 4).
7. ROADMAP 2.18, 2.18b, 2.27d and the second half of 2.6c: "not merged". `63247979`, `f3764c9c`, `264534db`, `cb7f531a` are ancestors of HEAD [C].
8. ROADMAP 2.222 status "claimed ... build lane starting 2026-10-29"; 2.365, 2.366, 2.367, 2.331, 2.384 have EMPTY status columns, while `OMR_HAIRPIN_TWO_ARMS` (2.366a) is ON in the tree [C].
9. Corrections the documents made to themselves, still findable in their first form: Probe F "Breitkopf unreadable" (wrong raster; corrected by F2); Probe G "the saved reading holds no text-reader output" (corrected by 2.601 round 4); Probe CI round 2 "letters filed in the neighbouring bar" (corrected by round 3); the 09-08 standing note "dropped runs are dominated by a lone `s`" (true of the band corpus only).

Scratch files (all under `/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/history/`): `call_switches.sh`, `call_switches2.sh`, `call3.sh`, `call4.sh` (the switch calls), `mark_dynamic.txt`, `mark_hairpin.txt`, `losses.txt`, `waiting.txt`, `rows.txt`, `roadmap_rows.txt`, `roadmap_rows2.txt`.

---

# PART 2 — HOW A DYNAMIC IS READ TODAY, STAGE BY STAGE

Everything in this part is the STAGED path (`tools/omr/staged/`) unless a line says LEGACY. Read from the code at `16cf30ef2` and from
the rows of my own re-adjudications (see "What I ran" at the end). "ink" / "box" stands beside every value.

## 2.1 GATHER — what is on the page

| value | read from | function |
|---|---|---|
| that a letter is there, and which letter (f p m s z r) | **box** (the detector's class) | `gather.gather_dynamic_letters` (`gather.py:5532`), one `Q.DYNAMIC_LETTER` row per detector box |
| where the letter is | **box** | same; `bbox_page_px` |
| how tall / wide the letter's ink is | **ink**, but inside the box only | same; `ink_height_spaces`, `ink_width_spaces` |
| which staff it stands under | **box** centre against the staff lines at that x | same; `local_position_in_staves`, `band_offset_spaces` |
| letter ink running on beside it on its line | **ink** | `Q.DYNAMIC_LETTER_NEIGHBOURS` |
| f strokes, p strokes, an s left of the f | **ink** (where to look: **box**) | 2.644 `dynamic_letters_ink.file_page` -> `read_dynamic_ink`, `count_strokes`, `s_columns`; rows `Q.DYNAMIC_LETTERS_INK` |
| the page's own size of a clear f and a clear p | **ink** | 2.644 `clear_letter_heights` |
| the words of the system | OCR string (**box** = the text window) | the word reader; rows `Q.DIRECTION_WORD` |

Three facts about this stage decide most of what follows.

1. **The detector does not look at the page. It looks at one staff and one bar at a time** (a "cell" crop, with a margin above and
   below). A dynamic printed between two staves is inside the lower margin of the upper staff's crop AND the upper margin of the lower
   staff's crop. So one printed letter arrives as 1 to 5 boxes: whole from one crop, CUT at the crop's edge from the other, sometimes a
   wide box over two letters, sometimes two classes on the same ink. The records of his truth pages (each also holds a title page) carry 3,617 letter rows
   (Litolff) and 919 (Brahms) for 343 and 110 dynamics in his truth [counted by me].
2. **Nothing in GATHER groups the letters into one dynamic on the page.** `Q.DYNAMIC_LETTER` is per box. 2.644's ink reader groups boxes
   into runs (`letter_runs`: side by side within 1.5 spaces, level within 1 space — **box**), per cell.
3. **The ink reader (2.644) already files facts nobody reads.** `n_f = 0` with `f_ink_not_its_size` ("the ink under this f box is not the
   size of this page's f") is filed and ignored; `n_p = 1` under two p boxes is filed and ignored (2.3 below).

The second detector look under note-heads and rests (`gather.gather_letter_look`, 2.107) is live; it adds boxes, it does not change the
model. The word reader is page-wide; the dynamic letters are not, although CLAUDE.md §3.4 lists dynamics among the page-wide marks.

## 2.2 ADJUDICATE — `adjudicators/text.py::adjudicate_dynamic` (line 629), once PER BAR OF ONE STAFF

`ev.subject` is a cell; only letter rows whose glyph was filed under a cell of this bar column are seen. In order:

| step | value decided | read from | function / constant |
|---|---|---|---|
| a | which staff a letter belongs to | **box** centre against the local staff positions | `_staff_it_is_printed_below` (Sean 10-09: "It sits below the staff it belongs to") |
| b | a visiting letter (boxed in a neighbour's crop) is "the same ink" as one already here, and is dropped | **box** overlap >= 0.5 of the SMALLER box, any letter class | `_has_a_twin_on` -> `_same_ink` |
| c | two boxes in the cell are one letter | **box** overlap (0.5 of the smaller; 0.4 of the larger where classes differ) | `_same_ink_groups`, `same_ink_letters` |
| d | where two classes sit on one ink: f or p or small letter | **ink** height in fixed bands: f 2.3-5.0 spaces, p 1.4-2.1, s/z/m/r <= 1.5 | `_identity_of_ink` — consulted ONLY when twins disagree |
| e | a wide box over two letters is dropped | **box** width > 2.9 spaces | `_drop_union_boxes`, `SINGLE_LETTER_MAX_WIDTH_SPACES` |
| f | a letter is a word's letter, not a dynamic | **box** inside a READ word's box, plus neighbours ink | `_inside_a_read_word`, `_is_a_letter_of_a_known_word` (Sean 10-09: "only if it makes a word we know") |
| g | a letter inside an UNREAD line of type is dropped | **box**: a text window holding >= 2 detector letter boxes | `UNREAD_LINE_MIN_LETTERS` (2.588); the "printed letters" repair `OMR_UNREAD_LINE_PRINTED_LETTERS` is built and OFF |
| h | which letters make one dynamic | **box** x-adjacency | run assembly inside `adjudicate_dynamic` |
| i | the order of the letters | **box** centre | `_letter_order_key` |
| j | HOW MANY f or p | **the number of boxes that survived b, c, e** | the run's length — no count is taken |
| k | the spelling | the run's text, if it is in `DYNAMIC_WORDS` | `_close`; else narrowed / abstained `unspellable` |
| l | 2.644: the ink may re-spell | **ink** (the join of run to word: **box**, containment 0.85) | `dynamic_letters_ink.ink_guess_for_word` -> `ink_spelling` |

**How ff and pp are counted (the brief's question).** They are not counted. The count is the number of letter boxes left after the
box-overlap rules b, c and e. One f boxed whole by one crop and in two half-boxes by another is "ff" or "fff"; two p boxed as one wide
box is "p". 2.644 added an ink stroke count but `ink_spelling` uses it in ONE direction only: to make exactly TWO ("Never one" is in its
docstring). An ink count of 1 under a boxed "pp", or of 0 under a boxed "f", changes nothing.

**How the s of sf and the z of fz are found or lost.** The s is a detector box like any other. It is small and sits tucked against the
foot of the f, so its box lies INSIDE the f's box. Where the staff's own crop boxed only the f and the neighbouring staff's crop boxed
the s, step b calls the s "the same ink" as the f (half of the smaller box is covered) and drops it as a duplicate. 2.644's ink look
(`s_columns`, with the staff lines lifted by `lift_lines`) finds some of these and writes `sf` blue; on the staff lines it reports an s
width of 0.0 (Litolff p1 Flutes 39, 41, 42 [counted by me from the rows]).

**Why dynamics are still decided per bar.** There is no page-wide dynamic mark. The subject of the verdict is the cell, the letter rows
are keyed by the cell whose crop produced them, and the ink rows are grouped `by_cell`. CLAUDE.md §3.4 says page-wide marks are read
once on the page-wide pass; for dynamics that pass exists only for WORDS (the word reader) and for the 2.644 ink rows, which are filed
"once per page" but still per cell run. Sean asked for this on 10-09 ("Can we make dynamics system specific rather than cell specific?"),
10-29, 10-30 and 12-16 (part 1 §3, items 6, 13, 14, 31). It has not been built for letters.

## 2.3 EVALUATE and INFER

- EVALUATE `consequences.pair_word_and_dynamic` -> `Q.MARKING`: a word and a dynamic on one line, close (**box** distance, "about 1.5
  spaces", ours), are one marking (Sean 10-08).
- ADJUDICATE `adjudicate_dynamic_anchor` -> staff-scope `Q.DYNAMIC_ANCHOR`: which note a dynamic stands at (**box** x against the note
  columns; Sean 10-09 "If it is on a note, it starts on the note. If it's between notes, it impacts the next one").
- INFER `collapse_dynamic_by_ink` (2.107) may choose among a narrowed dynamic's own candidates; written blue.

## 2.4 EXPORT — three channels write dynamics, joined by text matching

| channel | what it writes | function (`export.py`) |
|---|---|---|
| the cell's `dynamic` verdict | each spelled word, plain; narrowed / unspellable -> blue `dyn.`; a 2.644 or INFER guess -> blue with its spelling | `_place_directions` (7589), `_dynamic_guess` (7834) |
| the word reader's text | the dynamic tokens inside a read word string (`p cresc.`, `piuf`) | `_place_markings`, `_word_dynamics_in_their_own_bar` (2.645) |
| relocation | moves a dynamic to the bar of its note | `_relocate_dynamics_to_their_notes` (2.550; `MOVE_ONE_PIECE_DYNAMICS = False`) |

**"Decided, not written."** I followed all five rows the ledger files that way today (Litolff Bassoons 18; Brahms p1 bar 9 Flute, Oboe,
Clarinet; Brahms p1 Bassoon 13). **None is an EXPORT refusal** [looked by me]. The ledger's reason fires when the bar's verdict holds any
decided word and his dynamic is absent from the file. In bar 9 he has `f` and `p`; the `f` IS written and the `p` was dropped in
ADJUDICATE (step g). In Bassoon 13 he has two `p`; one is written. Bassoons 18 is a truth question (part 3). Probe I's "no wiring gap in
EXPORT" holds. The two old "read ffff, not written" rows were repaired by 2.644; I did not trace why EXPORT did not write `ffff` (NOT
VERIFIED).

**What is left at the spot.** A spelled wrong dynamic is written plain: nothing red, nothing blue. A dropped letter (steps b, c, e, f, g)
leaves a COUNT in the verdict's detail (`letters_dropped_as_duplicate` etc.) and nothing on the page — rule [4.2] ("nothing boxed or seen
is dropped") is not met for dynamic letters. On his pages 427 + 164 letter boxes are dropped as duplicates, 49 + 25 refused as not a
dynamic, 8 + 8 dropped inside an unread line [counted by me, truth cells only]; most are right, and the wrong ones cannot be told apart
in the file.

## 2.5 The hairpin path

Traced by the hairpin half of this study; in full in PART H at the end of this file. In one paragraph: the reader is
`tools/omr/hairpin_detection.py::detect_hairpins` (shared reader, called from STAGED `gather.gather_wedge_boxes` /
`gather_hairpin_claim`; reach in `hairpin_reach.py`); it takes a hairpin only as ONE piece of ink standing alone (kind and the shape
tests: **ink**; left end, right end, staff, start note, stop note: **box**); binding of the two ends to notes is page-wide
(`hairpin_bind.py`), ADJUDICATE `ownership.adjudicate_wedge_anchor`, EXPORT `_place_wedges`.

---

# PART 3 — EVERY LOSS FOLLOWED

## 3.0 The count itself is stale — read this first

The manager's count this afternoon (53 Litolff + 32 Brahms dynamics) was taken from `l2653r2/final3/*.on.*`. Those reads are
re-adjudications of gathers saved on 12-21/12-22, **before lane 2.644's GATHER reader existed**; their dynamic verdicts list
`dynamic_letters_ink` under `missing`, and the Litolff p1/p3 file has 132 dynamics with 0 blue — identical, count for count, to 2.644's
own UNSET arm [counted by me]. So the ledger scored a tree without the newest dynamics lane and reported "same" for dynamics across the
day 2.644 landed.

I re-adjudicated the same saved gathers with the landed 2.644 GATHER rows filed on them (script and files at the end) and ran the same
ledger command on the result:

| plate | manager's count | with 2.644's rows in | right |
|---|---|---|---|
| Litolff full size (7 pages; truth CARRIED, not approved) | 53 | **35** | 298 -> 316 |
| Brahms (2 pages) | 32 | **28** | 91 -> 95 |
| hairpins (both) | 2 + 18 | 2 + 18 | unchanged |

All numbers [counted by me]. 22 rows left the list; every one is the repair 2.644 reported (sf from the ink, fff -> ff), all written
BLUE. No row was added. **The true list today is 63 dynamics, not 85.** The 22 repaired rows are in
`/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/ledger/` (compare with `cmpled.py`).

The manager's four causes ("sf read as f", "wrong letter count", "written where none", "missing") sort by what the truth says, not by
cause (`ledger-1224/cause.py::classify`). Below they are re-sorted by first cause.

## 3.1 The rows — Litolff full size (35). Truth CARRIED from the pocket edition, NOT approved by Sean.

"Printed" is what I see on the page raster at the record's own resolution. Sheets and traces: `looks/fs*.png`, `look2.py`.

| # | where | he has -> we wrote | printed; what the readers saw; first cause |
|---|---|---|---|
| 0 | p1 Bassoons 18 | p -> nothing | **Printed: `cresc.` and `f` under this staff; the `p cresc.` above is under the Clarinets. No p for the Bassoons.** Truth doubtful (T) |
| 1 | p1 Cello&Bass 18 | p -> blue, unnamed | `Basso p cresc. f`. p boxed (0.89); the `r` of `cresc.` boxed as `m` -> run "pm", unspellable. Word unread ("Bassop crese."). (I) |
| 2-4 | p1 Flutes 39, 41, 42 | sf -> f | sf printed ON the staff lines. Own crop boxed only the f; s never boxed; ink look: s width 0.0. (III) |
| 5 | p1 Flutes 43 | sf -> blue, unnamed | same place; boxes f, s and a wide f box over the rest beside it -> "sff". (III) |
| 6 | p1 Viola 43 | sf -> f | sf below the staff, the s tucked at the f's foot. Own crop: f only. The crop below boxed the s (0.59); dropped as a duplicate of the f. (II) |
| 7 | p2 Violin I 63 | p -> pp | `p dolce`. Bar's verdict is p (right). The word reader's string is "Pp dolce"; the word channel wrote the extra p. (VI) |
| 8 | p3 Horn 84 | none -> f | the `c` of `cresc.` boxed as f; ink row says "not the size of an f". Word WAS read. (I) |
| 9 | p3 Violin 94 | ff -> fff | clean ff. Left f, right f and a box over both; the union rule missed (left box 94 px wide, limit 89). (IV) |
| 10 | p3 Trumpet 98 | f -> ff | f followed closely by a note; a second box drawn over the f AND the note-head. Ink count: 1. (IV) |
| 11 | p3 Clarinet 102 | f -> fff | **Printed looks like ff** (two tall strokes crossed by a slur and stems); Oboe and Bassoon have ff here. Ink count: 2. Truth doubtful (T); ours wrong too |
| 12 | p5 Bassoon 146 | p -> blue, unnamed | clean p. Boxed p (0.83) twice and f (0.31) once; twins disagree; ink height 2.1 falls between the fixed bands -> open. Ink count: 1 p. (IV) |
| 13 | p5 Violin 166 | none -> p | `cr` of `cresc.` boxed as p. Ink row: p count 0. (I) |
| 14 | p7 Cello 210 | none -> blue, unnamed | `m` of `dimin.` (I) |
| 15 | p7 Bassoon 211 | none -> f | `d` of `dimin.` boxed f; word unread ("dimtn."). Ink row: not the size of an f. (I) |
| 16 | p7 Violin 216 | p -> pp | one p under a ledger note. Two half-boxes of it from two crops did not overlap enough. Ink count: 1. (II) |
| 17 | p7 Violin 218 | none -> p | `se` of `sempre`. (I) |
| 18-19 | p7 Violin 220, Viola 220 | p -> mp | `sempre più p`: the `iù` boxed as `m` (0.27) + the real p -> "mp", spelled, plain. Word WAS read. (I) |
| 20-21 | p7 Violin 222, Viola 222 | pp -> blue, unnamed | clean pp in open space. Left p boxed as f (0.77) and p; ink height 2.2 between the bands -> open. Ink count: 2 p. (IV) |
| 22 | p7 Violin 228 | ff -> fz | ff under the staff. Own crop saw only the CUT tops (height 1.5): f, f, z; "z by ink height" chosen. The whole ff is in the crop below (0.88, 0.83) and was dropped as the duplicate. (II) |
| 23 | p7 Flute 233 | pp -> p | pp printed ON the staff lines; one p boxed. (III) |
| 24 | p7 Oboe 233 | pp -> mp | pp ON the staff lines; boxes `m` (0.27) and p (0.32). Ink count: 2 p. (III) |
| 25 | p7 Violin 240 | f -> blue, unnamed | f whose top touches a ledger note. Own crop: cut top (f 0.62 / p 0.26, height 1.2) -> open; whole f in the crop below (0.84) dropped. (II) |
| 26, 28 | p8 Trumpet 249, 251 | none -> f | the Timpani's `tr` boxed as f (ink height 0.8, 0.6). (I) |
| 27 | p8 Timpani 249 | pp -> nothing | **I see no pp printed for the Timpani in this bar** (fermata, tr; `ff` is in bar 248). Truth doubtful (T) |
| 29 | p8 Viola 254 | none -> fz | `pizz.`: p and z boxed. (I) |
| 30 | p8 Trumpet 268 | f -> p | f touching a ledger note. Own crop: cut top boxed p (0.35); whole f in the crop below (0.72) dropped. (II) |
| 31 | p9 Horn 274 | p -> pp | `p cresc.`; verdict p (right); word string "Pp cresc." adds a p. (VI) |
| 32, 34 | p9 Flute 283, 286 | sf -> nothing | sf ON the staff lines; **nothing boxed at all**. (III) |
| 33 | p9 Flute 284 | sf -> blue, unnamed | sf ON the staff lines; s, f and a wide f box -> "sff"; ink s width 0.13 against a cut of 0.15. (III) |

## 3.2 The rows — Brahms (28). His own truth.

| # | where | he has -> we wrote | printed; what the readers saw; first cause |
|---|---|---|---|
| 0 | p1 Horn 8 | none -> f | a note's flag and stem boxed f (0.43) beside a read hairpin. (I) |
| 1 | p1 Viola 8 | none -> ff | a `tr` with its wavy line; small boxes (height 1.0-1.7). (I) |
| 2-4 | p1 Flute, Oboe, Clarinet 9 | f, p -> f only | `f` then `p`. The p was boxed 2-3 times (as p and as f). A text window lay over the p and the tied notes; "two detector letters inside an unread line" -> the p's boxes dropped (step g). (V) |
| 5-6 | p1 Violin 11, Viola 11 | none -> blue unnamed; fp | letters of `espr.` (I) |
| 7 | p1 Flute 13 | none -> p | **a p IS printed above the flute's high notes.** Sean 12-15: "That is a p." The truth file is silent; our p is right. (T) |
| 8 | p1 Bassoon 13 | p, p -> one p | two p in the bar; one written. Which rule lost the second: NOT VERIFIED. (V) |
| 9 | p1 Clarinet 15 | none -> blue, unnamed | the part number `1.` boxed z. (I) |
| 10 | p1 Flute 19 | none -> f | the `d` of `dim.`; word WAS read. (I) |
| 11 | p1 Flute 20 | none -> f | **the rehearsal letter A in its box** boxed f (0.60, height 2.8). (I) |
| 12 | p1 Violin 21 | pp -> ppp | pp above and pp below this staff. Kept: one p of the upper pp plus two slivers (height 0.6) of the lower pp cut at the crop edge. (II) |
| 13-14 | p1 Horn 22 | pp on the lower horn staff -> pp on the upper | pp between the two horn staves; the upper staff RESTS, the lower plays. Step a gives it to the staff above. (VII; two rows, one mark) |
| 15-20 | p4 bar 63, Flute, Oboe, Clarinet, Cello (+ an extra p), Contrabass | più f -> blue unnamed / nothing / p and f | `più f` on every staff. The p of `più` boxed p, `iù` boxed m / s / f, the f boxed f: "pmf", "p?ff", or p and f as two dynamics. The word reader read "piuf" on one staff and "ptu", "pruf", "piiif" on the others. 4 of his 9 are right. (I) |
| 21-22 | p4 Horn 66 | f on the lower horn staff -> f on the upper | f between the horn staves, directly over the lower staff's entry after rests; the upper staff is in the middle of a slur. (VII; two rows, one mark) |
| 23 | p4 Trumpet 69 | fz -> f | fz with the Timpani's `tr` touching it. Own crop: f only; the z boxed only by the crop below (0.38), dropped. (II) |
| 24 | p4 Bassoon 70 | none -> p (beside a right mf) | **a flat of the key signature** boxed p. Ink row: p count 0. (I) |
| 25 | p4 Contrabass 72 | none -> p | `cr` of `cresc.` (I) |
| 26 | p4 Bassoon 74 | sf -> mf | sf; the s boxed as `m` (0.42) -> "mf", spelled, plain. 2.644 never looks for an s where an m is boxed. (II) |
| 27 | p4 Violin 78 | f -> blue, unnamed | f touching a ledger line. Own crop: cut top boxed z (0.45); whole f in the crop below (0.87) dropped. (II) |

## 3.3 The groups, by first cause, both publishers together

| group | Litolff | Brahms | hidden (plain and wrong, or silently absent) |
|---|---|---|---|
| I. Ink that is NOT a dynamic letter, boxed as one — a letter of a word, a `tr`, a rehearsal letter, a flat, a note's flag — and written or mixed into a real dynamic | 11 | 15 (9 + the six `più f` rows) | 16; 7 blue; 3 inside a red bar |
| II. One printed letter seen through two staves' crops: the cut copy kept and the whole one dropped, or the small s / z of the other crop dropped as "the same ink" | 5 | 4 | 7; 2 blue |
| III. Printed ON the staff lines: the s, or the whole dynamic, never boxed | 9 | 0 | 6; 2 blue; 1 inside a red bar |
| IV. How many, and f or p, taken from boxes and fixed cut-offs on clean letters | 5 | 0 | 2; 3 blue |
| V. Two dynamics in one bar (`f` then `p`), one dropped | 0 | 4 | 1; 3 inside a red bar |
| VI. The word reader's string doubles a letter (`p cresc.` read "Pp cresc.") | 2 | 0 | 2 |
| VII. Which staff: printed between two staves, belongs to the lower | 0 | 4 (two marks) | 3; 1 inside a red bar |
| T. Truth, not the reader | 3 | 1 | — |
| total | 35 | 28 | |

All counts [counted by me]; every row looked at on the page.

**The likeness.** Groups I, II, IV, V and VI — 46 of the 59 reader losses — are one cause seen from five sides: **a dynamic is never
read as one mark, once, from the page.** It is put together per bar from letter boxes that reach ADJUDICATE through overlapping
staff-and-bar crops, and every question a musician would answer by looking at the ink — is this the same letter? which copy shows all of
it? how many strokes? f or p? a letter standing alone or a letter in a line of type? a letter at all? — is answered from box overlap,
box width, box centre and fixed numbers (0.5 of the smaller, 0.4 of the larger, 2.9 spaces, 0.85, bands 1.4-2.1 / 2.3-5.0). The ink
facts that answer several of them are ALREADY GATHERED by 2.644 and not read, or read one way.

**Counted both ways** (by the reader's own rows, verdict level, every bar of his truth pages that has "marks" complete — 2,788 bars):

| situation | lost | read right in the same situation |
|---|---|---|
| I: a box on ink that is not a dynamic | 26 rows | the existing rules refuse 74 such boxes as "not a dynamic", 19 inside a read word, 16 inside an unread line [counted by me]; no ink test asks it of a lone box |
| II: a small s / z boxed only by the other staff's crop, lying on a lone f | 3 (Viola 43, Trumpet 69; Bassoons 39 already repaired by 2.644) | 0 right bars have such a box (dry run B: changes 0 right) |
| II: the home crop's copy is cut and a whole copy exists | 6 | not separable by boxes (dry run C) |
| III: kept letters lie on the staff lines | 9 | 25 Litolff, 6 Brahms [counted by me from `band_offsets`] |
| IV: f-or-p settled by the fixed height bands | 5 wrong + 5 left open | 25 right |
| VII: between two staves, belongs to the lower | 2 marks | every other between-staves dynamic on the two Brahms pages is given to the staff above and is right (95 right in all) |

**What hangs on them.** Two note losses are caused by dynamics (Litolff p3 Bassoon 102, a head "boxed as dynamicF"; Brahms p4 Clarinet 69,
a head "on a dynamic letter") [ledger, not checked]. Six word losses are the same marks seen from the word side: `cresc.` never read x5
on Litolff and x1 on Brahms, `sempre più` p7, and the four `piuf` extras of Brahms bar 63 [ledger, checked against the rows for bar 63].

**Hidden.** 37 of the 59 reader losses are hidden (written plain and wrong, or absent with nothing at the spot); 14 are blue; 8 sit inside a bar already marked red [counted by me from the ledger's `seen`]. What would mark them TODAY, from rows that exist:
- an f or p box whose ink row says count 0 / "not its size" (5 of group I) -> blue instead of plain;
- a spelled count that disagrees with the ink's stroke count (Trumpet 98, Violin 216, Oboe 233) -> blue;
- a kept letter that has a taller copy on the same ink from another crop (6 of group II) -> blue;
- a dropped letter of another class lying on a kept one (the s, the z) -> blue.

---

# PART 4 — WHAT WOULD READ THEM

## 4.1 Dry runs I ran (outside the pipeline; nothing built; verdict level; every bar of his truth with marks complete: 2,788)

| dry run | reads | changes right | note |
|---|---|---|---|
| B. A small s left of / z right of a lone f, boxed by ANY crop, is its letter, not its duplicate (`dry2.py small`) | 2 | 0 | invents 0; Novello: changes 0 of 74 dynamics |
| A. The ink's stroke count is the count, both ways; count 0 = not a dynamic (`dry1.py`) | 7 | **2** | 4 wrong -> wrong. Both breaks are a CUT copy's ink row answering for the whole letter (Horn 94, Trumpet 168). Novello: removes one plain `f` that is a TREBLE CLEF boxed as f — right |
| C. A kept letter takes the letter of a taller copy on the same ink (`dry2.py cut`, strict) | 1 of 6 | 0 | the other 5 need the ink joined, not boxes |
| D. "The same bar up and down the system": take what 4+ other staves read (`dry3.py`) | 18 | **23** | at 6+ staves: 10 and 12. It cannot decide. It says WHERE to look again, never WHAT (as Sean's 12-16 words were read before) |
| E. `OMR_UNREAD_LINE_PRINTED_LETTERS=1` (2.588, built OFF) on Brahms pp 1, 4, whole pipeline, scored by the ledger | 0 | **1** | Flute bar 9: the p is no longer dropped, but the run rule glues `f` and `p` into one `fp`; Oboe and Clarinet unchanged; every other kind of mark identical |

Dry run A is the instructive failure: the idea is right and the unit is wrong. As long as the reading is per crop copy, a cut copy
speaks for the letter. That is group II again, inside the fix for groups I and IV.

## 4.2 Proposal 1 — one dynamic, read once, from the page (groups I, II, IV, V, VI: 46 rows)

**Cause upstream.** GATHER: letters are filed per detector box per staff-and-bar crop; no stage makes ONE mark of them on the page.

**The rule, as a musician would say it.** A dynamic is a short group of bold slanted letters standing by itself under its staff: f, p,
m, s, z, r, in a spelling that exists. Read it once, where it is printed, whole. It is the same dynamic whichever staff's crop saw it;
the crop that shows all of it is the one to read. Count its f's and p's by their strokes. An f is as tall as the page's other f's and a
p as the page's other p's. **Never:** a letter that is part of a line of type (letters running on at letter spacing: `cresc.`, `dimin.`,
`sempre`, `pizz.`, `più`) is the word's letter, and the word reader owns it — unless the word is one that carries a dynamic (`più f`,
`p cresc.`), where the dynamic is the letter standing apart at its end or start. **Never:** ink that is not the size of a dynamic letter
(a `tr`, a flat, a clef, a note's flag, a boxed rehearsal letter) is not a dynamic at all.

**Page facts that own each value.** Staff: Sean 10-09 "It sits below the staff it belongs to" and 12-15 (two voices). Letter or word:
Sean 10-09 "When p is by itself it is piano when it is surrounded by other letter the context solves it" / "only if it makes a word we
know"; 11-11 "it boxes MP, but it's actually a part of the word sempre"; 12-22 "Piu F is a unified dynamic". Page-wide: 10-09, 10-29,
10-30. Ink, not boxes: 12-16. `sf`: 10-13 "sf should be read as a dynamic - it is letters".

**Stage.** GATHER files ONE row per dynamic mark on the page-wide pass, after the word reader (claim order §3.4): its ink bodies, the
crop copy that shows each whole, stroke counts, sizes against the page's own letters, and what stands beside it on its line.
ADJUDICATE spells it. Where the spelling FOLLOWS (ink size and stroke count agree with the letters, the spelling exists) it is written
plain; where the ink and the boxes disagree, or a size test is the only ground, it is BEST -> blue with both candidates. The sizes come
from the page's own clear letters (2.644's `clear_letter_heights`), not from numbers set on two plates, so they may travel; they still
narrow only, until a third publisher confirms ([4.7]).

**Code it REPLACES** (no old reader beside the new one): in `adjudicators/text.py` — `_has_a_twin_on`, `_same_ink`,
`_same_ink_groups` / `same_ink_letters`, `_identity_of_ink` and its fixed bands, `_drop_union_boxes`, the run assembly and
`_letter_order_key` inside `adjudicate_dynamic`, the "unread line by counting detector boxes" test; in `dynamic_letters_ink.py` — the
per-cell `letter_runs`, `readings_for_word` (the 0.85 containment join) and the one-way `ink_spelling`; in `gather.py` — the per-cell
keying of `gather_dynamic_letters`. What it KEEPS and reads fully: `count_strokes`, `s_columns`, `clear_letter_heights`, `lift_lines`.

**Size (dry-run evidence, not a promise).** B reads 2 with 0 changed. A reads 7 but changes 2 right until the unit is the mark and
not the crop copy. The six cut-copy rows and the five clean-letter rows of group IV need the joined ink. This proposal has NOT had a
clean dry run on every lost and right case; it needs the front-end rounds a building lane is allowed (Sean 12-22) before any code.

**First steps that are small and already proven**, in this order:
1. Connect what GATHER already knows (rule [6.6]; a wiring change, [2.6]): an f or p whose ink row says "not its size" / count 0, and a
   spelled count that the ink count contradicts, are written BLUE, not plain. Un-hides 8 rows today. It is safe only once a cut copy's
   row can no longer speak for the whole letter (the two breaks of dry run A).
2. Dry run B as a rule: a small letter of another class on a lone f is never "the same ink". Reads 2, changes 0, invents 0.
3. NOT 2.588's printed-letters switch: dry run E reads 0 and breaks 1 (4.5).

**What I would not do.** Another box-overlap cut-off (0.5, 0.4, 0.85 and 2.9 are four already). Another second look by the detector
(2.107 live, 2.587 closed). A vote of the system's other staves as a decider (dry run D). A ninth ink-count probe on top of per-cell
boxes: part 1 §5 counts at least nine tries at "letters from the ink"; each kept the box as the unit, and that is why only one landed
and it landed blue.

## 4.3 Proposal 2 — dynamics printed on the staff lines (group III: 9 rows, Litolff only so far)

**Cause upstream.** The detector does not box a small letter that crosses staff lines (twice it boxed nothing at all), and 2.644's ink
look, with the lines lifted, sees an s 0.0 spaces wide there: lifting the line takes the letter's strokes with it. Probe BO (12-23)
failed for this reason and named what must exist first: line removal that restores the crossing strokes.

**Rule.** A dynamic is printed inside the staff when the notes are far above or below it; it is the same letters, crossed by the
lines. **Never** read a rest or a note-head as its letter.

**Stage.** GATHER. Not buildable from today's helpers; it waits on the stroke-restoring line lift. Until then these are the losses
that **cannot be read from the ink as we see it**; what CAN be done today is to stop writing them plain: an f whose box lies on the
staff lines with a rest-free blank to its left is blue, not plain (6 hidden rows). I did not dry-run this.

Counted both ways: 9 lost, 25 right on Litolff and 6 right on Brahms in the same place [counted by me], so "on the staff" alone is not
the cause; the s is.

## 4.4 Proposal 3 — which staff (group VII: two marks, four rows) — a question for Sean first

Sean 10-09: "It sits below the staff it belongs to." 12-15: "Dynamics always are under the staff unless there are multiple voices in
the measure - then there is more freedom." In both Brahms cases the dynamic is above the staff he gave it to. In bar 22 the staff
above RESTS, so the answer FOLLOWS (a resting staff has no dynamic) and could be written plain; part 1 §4 item 13 lists exactly this
as "open and not put to him". In bar 66 both staves play and the answer is only BEST. No rule of his covers it; question Q1 below.

## 4.5 Proposal 4 — two dynamics in one bar (group V: 4 rows)

**Cause.** Step g: a text window that holds two detector letter boxes is "an unread line of type" and its letters are dropped. In
Brahms p1 bar 9 the two "letters" are the ONE p boxed twice. 2.588 built the repair (count printed letters, not boxes) and left it OFF.

DRY RUN E RESULT [counted by me; one re-adjudication of the saved Brahms gather with the switch ON, scored by the same ledger command]:
reads 0, changes 1 right to wrong, nothing else on the two pages moves (dynamics right 95 -> 94; notes, rests, ties, words, hairpins
identical). In Flute bar 9 the p survives step g — and step h (letters side by side are one dynamic, by box distance) then joins the
`f` and the `p`, printed a note apart with a staccato dot between them, into `fp`. In Oboe and Clarinet 9 the p is still dropped (its
boxes are still counted as two letters of a line). So the built repair does not read this group; the cause is one level up: the same
per-bar, per-box assembly. Group V goes with Proposal 1, not to a switch.

## 4.6 Group VI — the word reader's doubled letter (2 rows)

`p cresc.` and `p dolce` are read "Pp cresc." / "Pp dolce" by the OCR and the word channel writes its dynamic token. The bar's own
verdict (p) is right and is the reading from the ink. Rule: where a word's dynamic token and the bar's dynamic are the same ink, the
ink's spelling stands; the OCR string never adds a letter. This belongs inside Proposal 1 (one mark, read once). I did NOT trace the
export line that writes it.

## 4.7 Losses that cannot be read from this ink

- Group III (9) until staff lines can be lifted without taking the letter.
- Litolff p3 Clarinet 102: the letters are crossed by a slur and two stems; the stroke count (2) is the most that can be said — blue.
- Hairpins: Brahms p1 Viola 11 (printed across `espr.`).

## 4.8 (dry run E is reported in 4.5)

## 4.9 Questions only Sean can answer

Each was checked against part 1 §3 (his 37 rulings) and `docs/page-facts.md` through the history sweep; none is answered there.

**Q1 (which staff).** Sheet 3, tiles 1 and 2 (two horn staves each). The boxed dynamic stands between two staves. Whose is it?
(a) the staff above it, always; (b) the staff below when the staff above is resting; (c) the staff whose note it stands right over,
even when both are playing. — His truth says the lower staff both times; our rule from his 10-09 words says the upper.

**Q2 (the carried Litolff truth).** Sheet 3, tiles 4, 5, 6. On the full-size plate I see: tile 4, no p under the Bassoons in bar 18
(only `cresc.` and `f`); tile 5, no pp for the Timpani at the fermata; tile 6, ff rather than f for the Clarinet. Is each (a) as I
see it — the carried truth is wrong there, or (b) as the truth says?

**Q3 (`più f`).** On 12-22 he said "Piu F is a unified dynamic". Should the file show it (a) as one dynamic "più f", or (b) as the
word `più` and the dynamic `f` side by side? And do `sempre più p` and `p cresc.` follow the same way? — Today's truth files `più f`
as one kind and the score calls our word-plus-f wrong; part 1 §4 item 3 lists the disagreement.

**Q4 (blue with a spelling).** On 10-13 he said of an uncertain dynamic "land with blue dyn only". Lane 2.644 now writes a blue
dynamic WITH its guessed spelling (blue `sf`, blue `ff`). Is that (a) what he wants, or (b) should a guess stay a blue `dyn.`?
(Part 1 §4 item 4: "not yet put to Sean".)

**Q5 (two dynamics in one bar).** Sheet 3, tile 8 (Brahms p1 Bassoon 13): his answer has two p's in this bar for this staff. Which two
printed p's are they — is the upper-left one the Clarinet's?

Hairpin questions E1-E4 are in PART H.

---

# WHAT I RAN, AND WHERE IT IS

All under `/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/`. Nothing in the repository was changed; no gather; one
re-adjudication at a time under the shared lock `readj-2.lock.d` (taken and released by my own script).

- `dynarm.py`, `run_arms.sh` — re-adjudication of the saved gathers (`fs-title-1222/f013|f0259|f078.gathered.json`,
  `probe-AY/records/br014.gathered.record.json`, `probe-BI/nov.record.json`) on `16cf30ef2`, every `OMR_*` unset, with 2.644's GATHER
  rows filed by the landed `dynamic_letters_ink.file_page`. Output `arms/*.main.{musicxml,mini-record.json,dyn.json}`.
- `run_ledger.sh`, `ledger/{fs,bra}/ledger.json`, `cmpled.py` — the manager's ledger command on those files; the 63.
- `conv.py`, `x/*.new.pkl`, `x/truth.pkl`, `tr.py`, `look2.py`, `looks/*.png` — the per-loss traces and page crops.
- `arms_ul/`, `run_ledger_ul.sh`, `ledger_ul/` — dry run E.
- `dry1.py`, `dry2.py`, `dry3.py` — the dry runs of 4.1.
- `sheets/` — three crop sheets with keys apart; the fourth sheet is the hairpin one in `hairpins/`.
- `history/part1.md` — part 1 as written by the history sweep; `hairpins/hairpins.md` — the hairpin half.


---

# PART H — THE HAIRPINS (the hairpin half of this study, in full; written by the hairpin sub-agent, its crop sheet looked at by me)

# The hairpins still lost — ROADMAP 2.661, hairpin half (read-only study, 2026-12-25)

Path: **STAGED** throughout (`tools/omr/staged/`, with the shared reader `tools/omr/hairpin_detection.py`). LEGACY is named where it comes up.
Nothing in the repository was changed. Everything I wrote is under
`/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/hairpins/`.

Every number is labelled **[counted by me]**, **[ledger, checked]** or **[ledger, not checked]**.

`CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED` — one convention in this report is ours, not Sean's:
"two heads a line-and-space apart printed side by side are one place in the bar" (group 3). A hairpin that Sean says starts on
only one of two such heads would falsify it. Not confirmed. Everything else rests on his dated words, quoted in section D.

---

## The cause, and the process lesson

**Cause.** No hairpin on these pages is lost because its shape is hard. Each one is lost to **another mark**:

1. **The reader takes a hairpin only as one piece of ink standing by itself.** A hairpin that touches a beam, a slur, a stem, a
   word, the next hairpin or a barline is judged together with what it touches, fails "straight outline" or "stands alone", and
   is dropped **with no row filed** (9 of the 22 rows; 5 of them hidden).
2. **A box of text in which no word was read vetoes a hairpin that was read.** In all 3 cases the "text" box holds no letters at
   all — it was drawn round the hairpin itself plus a slur or a fermata.
3. **The hairpin was read, its kind is right, and it is lost with a NOTE** — the note at one end is unwritten, or two real heads
   under its tip were taken by a false tremolo claim (6 rows; not a hairpin fault).
4. **Its point sits between two heads** and the binder will not choose (2 rows; one of them is two heads of one chord).

Two more rows are not reader losses: the print disagrees with the truth (section B, last two rows).

**No hairpin on these pages was read as the wrong kind.** The ledger's words "a diminuendo is read there" mean his *other*
hairpin in that bar, not a wrong kind [counted by me, all 6 such rows].

**Process lesson.** Three lanes (2.483 on 12-13, 2.513 on 12-14, 2.589 on 12-16) traced these same hairpins, found these same
four causes, and each landed the smallest piece. The largest — ink touching another mark — was named every time and never read
by its strokes: lane 2.377 built a two-arms reader that never left its branch, and run on Sean's page today it reads **0 of the 9**
and invents 1 [counted by me]. Counting by bar hid this: the ledger ranks rows inside a bar, so its row-to-hairpin pairing is
swapped in bars 12 and 16 and three "first losses" are really note losses. **Count hairpin by hairpin, and say for each which
mark it was lost to.**

---

## A. How a hairpin is read today (STAGED), value by value

`python3 -m tools.omr.staged.flow_map --mark hairpin` lists three readers. One is wrong: `gather_wedge_rescue` (gather.py:1077)
is the staccatissimo wedge rescue of ROADMAP 2.138, not a hairpin reader.

**GATHER** — `gather.gather_wedge_boxes` (gather.py:5959) calls `hairpin_detection.detect_hairpins` on the whole page raster.
`_search_bands` runs three passes over each staff's band (from 0.3 spaces under the bottom line to 6 spaces under it, or to
0.3 above the next staff):

- plain: raw ink with the detector's small boxes erased (`blank_point_detections` — the boxes say where to erase);
- reach: vertical strokes of 1.2 spaces or more erased, gaps of 0.5 space closed sideways (`reach_inks`);
- straight runs: only ink lying on a straight run of 1.5 spaces (`straight_runs`), finds of 4 spaces or more.

In every pass a hairpin is **one connected piece of ink** that passes: wide enough, mouth open 0.5 space, outline straight to
0.10 space (`measure_component`, `robust_outline_rms`), converging (`converges`), opening steadily (`extent_trend`), two arms at
the mouth (`mouth_two_arms`), standing alone on the whole page (`_is_isolated`), not a beam between two stems (`stem_joins`).

**ADJUDICATE** — `adjudicators/ownership.adjudicate_wedge_anchor` (6551) → `_wedge_page_binding` (6743) →
`hairpin_bind.bind_hairpin` / `bind_tip`. Abstains `not_between_staves`, `inside_a_word`, `tip_unbound`.

**EVALUATE / INFER** — nothing reads or chooses a hairpin.

**EXPORT** — `export._place_wedges` (6874–7012) writes a decided hairpin on its two notes, or refuses and files a red word
"hairpin unread".

| Value | Ink or box | Read by |
|---|---|---|
| kind (cresc / dim) | **ink**: which end quarter of the piece of ink is taller | `hairpin_detection.measure_component` |
| open, closed, straightness, two arms | **ink** | `measure_component`, `robust_outline_rms`, `extent_trend`, `mouth_two_arms` |
| left end, right end | **box**: the edges of the piece of ink's bounding box, after the band cut and after barlines and stems are erased — not the point and not the end of the arms | `_search_bands`; filed as `bbox_page_px` by `gather_wedge_boxes` |
| which staff | **box**: the staff whose band holds the piece; the band is drawn from one top and one bottom line value for the whole staff (`gather._staff_bands`, 5485), not the lines at the hairpin's own x | `_band_bounds`; checked by `hairpin_bind.between_staves` |
| start note, stop note | **box** on both sides: the box's left and right edge against the centres of head boxes, within one head width | `hairpin_bind.columns`, `bind_tip` |
| the arms, for the ink claim | **box**: two lines drawn from the box's corners; cell strokes lying along them are then claimed | `hairpin_reach.arms`, `claim_strokes`, `gather.gather_hairpin_claim` (16648) |
| "inside a word" | **box** against **box** (hairpin box inside a text box, and the text box taller than the hairpin is wide) | `hairpin_bind.inside_a_word` |

**Where it is still read per bar or per cell, though CLAUDE.md §3 says page-wide:**

1. The ink claim (`gather_hairpin_claim`) is made per **cell crop**: `[[cell, stroke ordinal]]`, two rows where two staves'
   cells meet the hairpin.
2. A hairpin is filed on the cell that holds its box **centre** (`gather._cell_of`, 6144). His truth counts it in the bar where
   it **starts**. For a hairpin that crosses a barline these differ (Violin I bars 18–19).
3. The reach passes erase barlines with every other vertical stroke. A hairpin crossing a barline is then two pieces unless the
   0.5-space rejoin closes the gap. On Violin I bar 18 the gap is 15 px against a 14 px rejoin: two pieces [counted by me].
4. `bind_tip` looks only at the notes of the bar the tip's x falls in (plus the first note of the next bar for a stop).
5. The detector's own hairpin rows carry no page box (1 row on Brahms, `no_page_frame`) [counted by me].
6. The band is per staff with staff-wide line values, not local ([5.2] "measure against the staff locally").

**Refusals that file nothing.** Only four kinds of refusal get a row: no ink, narrower than 1.6 spaces, one stroke at the mouth,
a beam between two stems. A piece refused on outline, convergence, trend or "not alone" leaves **no row** — that is why 5 of
the 9 never-read hairpins are hidden.

---

## B. Every row followed

22 rows: Brahms 20 (17 his first losses, 1 extra of ours, 2 hanging) and Litolff full size 2 [ledger, checked]. His truth has
78 hairpins on Brahms page 1 and 11 on page 4 [counted by me]; 70 are right [ledger, not checked].

Litolff: the truth there is carried over from the pocket edition and **not approved by Sean**; I judged both rows from the print.

"Trace" numbers come from `hx_trace.py`, my instrumented copy of the reader's tests run on the page raster. That harness
reproduces 69 of the 70 saved hairpin reads on Brahms page 1 and 11 of 11 on page 4, same box and kind [counted by me].

### Group 1 — never read: its ink touches another mark (9)

| Where; his → ours | Printed (my look at the raster) | Trace | What a musician sees |
|---|---|---|---|
| Brahms p1 **Flute bar 8**; cresc → nothing | one long thin `<`, 27 spaces, tight under the staff, its upper arm along the beam of the lower voice | one piece with the beam, cut by the band's top edge: outline 0.168 against 0.10, not converging; kind would come out "diminuendo". No row | two thin lines opening to the right under the whole bar |
| p1 **Violin II bar 8**; cresc → nothing | the same long `<`; its lower arm touches the slur of the staff below | stands alone and has two arms (0.98), but hairpin + slur is one piece: outline 0.27. No row | the same hairpin as on the staves above and below |
| p1 **Viola bar 8**; cresc → nothing | the same long `<`; the trill's wavy line of the staff below touches its mouth; the lower arm bends a little | own piece of ink, outline 0.126 against 0.10; two arms at the mouth 0.1 (the wavy line). No row. The ledger's "candidate refused" is the wavy line, not the hairpin | the same hairpin |
| p1 **Violin I bar 12**, the `<`; cresc → nothing. HIDDEN | short `<`, 4 spaces, its mouth meeting the `>` after it | plain pass: passes every shape test (outline 0.022, two arms 1.0) and is refused only "not alone" (touches a stem). Reach passes: glued to the `>` by the 0.5-space rejoin, 13 spaces, outline 0.118. No row | `<` then `>`, two hairpins |
| p1 **Viola bar 11**, the first `<`; cresc → nothing | a `<` printed across the word "espr." | hairpin and letters are one ink: pieces of 0.33 space opening and 1.75 spaces wide. No row | the `<` the violins have, with a word over it |
| p1 **Violin I bar 16**, first `>`; dim → nothing. HIDDEN | short `>` under a slur, after the barline | one piece with the slur and the `<` before: 10 spaces, outline 0.32. No row | a plain short `>` |
| p1 **Violin I bar 16**, second `>`; dim → nothing. HIDDEN | short `>` just above the word "cresc.", after a `<` | one piece with the `<` before it: 8 spaces, outline 0.22; kind would come out "crescendo". No row | `<` then `>` |
| p1 **Viola bar 15**, the `>`; dim → nothing. HIDDEN | short `>`, mouth to mouth with the `<` before it | `<` and `>` are one piece, 9.3 spaces, outline 0.24. The `<` is read by another pass; the `>` gets no row | `<` then `>` |
| p1 **Violin I bar 18**; dim → nothing. HIDDEN in bar 18 | `f`, then one `>` whose mouth is 1.6 spaces before the barline and whose point is in bar 19 | read only from the barline on (`[3434..3648]`), filed in bar 19; `tip_unbound`, start `no_note_at_tip`, 0.9 space past reach. The 1.6 spaces left of the barline are a separate piece, refused | one `>` starting on the last eighth of bar 18 (Sean 12-18: one hairpin) |

### Group 2 — read, then refused "inside a word" by a text box with no word in it (3)

| Where; his → ours | Printed | Trace | What a musician sees |
|---|---|---|---|
| p1 **Violin I bar 15**; cresc → red word | short `<` under a slur; "arco" is printed elsewhere | read, 4.3 spaces. `inside_a_word`, share 1.0, source `unread_word_candidate`; the text box is 224 × 125 px and holds a slur and this hairpin, no letter | a hairpin |
| p1 **Violin II bar 16**; dim → red word | short `>` under a slur | read. Same branch; text box 297 × 156 px holds slurs, note heads and this hairpin, no letter | a hairpin |
| Litolff p8 **Oboe bar 268**; dim → red word | `f` then `>`, beside two fermatas | read. Same branch; text box 277 × 130 px holds the hairpin and two fermatas, no letter | `f >` |

### Group 3 — read; the point lies between two heads (2)

| Where; his → ours | Printed | Trace | What a musician sees |
|---|---|---|---|
| p1 **Flute bar 12**, second `>`; dim → red word | the `>` starts under two heads a line-and-space apart, printed side by side (two voices on one staff) | `tip_unbound`: start `two_columns_at_tip`, heads 33 and 13, margin −0.346 space. The `<` before it STOPS on the same pair and is bound (head 33) | the two heads sound together: one place |
| p4 **Flute bar 73**; cresc → red word | `mf`, then `<` whose point is between the first note (over the `mf`) and the second | `tip_unbound`: start `two_columns_at_tip`, heads 8 and 4, 34 px and 26 px away, margin −0.228 space | a crescendo from the `mf` to the last note; which of the two notes is a real question (E3) |

### Group 4 — read, kind right, lost with a note (6)

| Where; his → ours | Printed | Trace | What a musician sees |
|---|---|---|---|
| p1 **Flute bar 12**, first `>`; dim → red word | short `>` at the start of the bar | decided [35 → 12]; `wedge_anchor_note_not_written`. Start note 35 is one wide box read as a whole-note head on a stem, value narrowed, not written | a `>` on the first notes |
| p1 **Cello bar 8**; cresc → red word | the long `<` of bar 8, ending under the small after-notes of the trill | decided [1 → 18]; same branch. Stop note 18 is a small head, value undecided, not written | the bar-long crescendo |
| p1 **Violin II bar 12**; cresc → red word (ledger: hanging) | short `<` | decided [11 → 18]; same branch. Start note 11 not written (flags disagree) | `<` |
| p4 **Cello bar 78**; cresc → red word (ledger: hanging) | `<` | decided [1 → 8]; same branch. Start note 1 not written (flag ink unread) | `<` |
| Litolff p2 **Horns bar 62**; dim → red word | `sf > p` under tied half notes | decided [bar 62 note → first note of bar 63]; the stop note is not among the written notes; one red "hairpin unread" in the file. Branch inferred, not read from an account | `sf`, a short `>`, `p` |
| p1 **Bassoon bar 12**, first `>`; dim → red word | short `>` ending under two heads printed side by side | `tip_unbound`: stop `head_at_tip_not_usable`. The two heads (detector 0.84, 0.79) are refused as note heads because a **tremolo** claim holds all their ink. No tremolo is printed. Both notes are also unwritten, with no mark of their own | `>` over the first three notes |

### Group 5 — the print disagrees with the truth; counted apart (2)

| Where; his → ours | Printed | Trace | What I think |
|---|---|---|---|
| p4 **Timpani bar 68**; dim → nothing | one small `>` (1.8 spaces) beside the timpani's `f`, directly over Violin I's note; bar 67 has the same `>` over Violin I and no timpani mark | nothing filed (narrower than any hairpin read) | one printed mark, entered twice in his truth: as Violin I's accent and as a timpani hairpin. Question E1 |
| p4 **Contrabass bar 72**; none → cresc (extra) | the Contrabass has the same `<` as the Cello above it | read, bound, written | our hairpin is printed; his truth has it for the Cello only. Question E2 |

**Ledger slips found on the way** [counted by me]: Flute bar 12 — the two reasons are attached to the wrong one of his two
diminuendos; Bassoon bar 12 — the lost one is the first `>`, not the second; Viola bar 11 — the lost one is the first `<`.
Flute 12 (first `>`), Cello 8 and Horns 62 are "first loss at EXPORT" in the ledger; by its own rule for Violin II 12 and
Cello 78 they hang on a note loss.

---

## C. The groups, counted both ways

Counted by the reader's own rule in each case.

**Group 1 — a hairpin whose ink is joined to other ink. 9 lost.**
The reader's own split: a hairpin the plain pass keeps stands alone; one only a reach pass finds was joined to other ink and
cut free. On Brahms pages 1 and 4 [counted by me, `hx_passes.py`]:

- stands alone: **47 read, 0 lost**;
- joined to other ink: **35 read, 9 lost**.

So every never-read hairpin is a joined one, and the reach passes already free four in five. The nine are the ones the three
cuts do not free: touching a slur along its length (3), mouth to mouth with the next hairpin (3), under a word (1), on a beam
(1), across a barline near its mouth (1). Of the 11 hairpins that cross a barline in his truth, 10 are right and 1 is lost
[counted by me from the truth; the 10 "right" lean on the ledger].

- *What hangs on it:* an unread hairpin claims no ink, so its arms are free for the beam, flag and arc readers
  (Sean 11-29; ROADMAP 2.377's false slur; 2.520 "a hairpin wedge counted as a beam"). On these nine I did not check what
  their ink was read as instead.
- *Hidden:* 5 of 9 (the bar has no red mark). What would at least mark them: file a row for a band piece refused on outline or
  "not alone" that still has two thin strokes over 3 spaces or more — then EXPORT's existing red word appears at the spot.
  I did not count how many non-hairpins that would mark.

**Group 2 — a read hairpin lying wholly inside an unread text box. 3 lost.**
On all nine pages, 5 read hairpins lie wholly inside such a box: **2 written, 3 refused** [counted by me]. The only
difference between the two sides is the **height of the box**: the two that pass sit in boxes 57 and 87 px tall, lower than the
hairpin is wide; the three refused sit in boxes 125, 156 and 130 px tall. None of the five boxes holds a word. The other
source of this verdict, a word that WAS read, fired 0 times on these pages.

- *What hangs on it:* nothing. *Hidden:* no — each has a red "hairpin unread" in a red bar.

**Group 3 — the point between two heads. 2 lost.**
150 tips were bound on Brahms pages 1 and 4 and 4 left open [counted by me]. Tips at a side-by-side pair of heads a
line-and-space apart: **4 bound, 1 left open** — and the open one is the same pair of heads another hairpin's stop was bound
to. Which side it falls on depends on a few pixels of the box edge. Tips between two different notes both in reach: 1 lost
(Flute 73); the right side I could not count from the saved record (the runner-up is not saved).

- *Hidden:* no — red word.

**Group 4 — lost with a note. 6.**
75 hairpins were decided on Brahms; 71 written, 4 lost with an unwritten end note [counted by me from the account]; plus Litolff
Horns 62 and Bassoon 12. This agrees with ROADMAP 2.601 round 4 / Probe I, "no wiring gap in EXPORT": in every "decided, not
written" row the hairpin was read, its kind is right, and one of its two notes is not written.

- *Hidden:* the hairpins no. The **two Bassoon notes taken by the tremolo claim are hidden** — they end "not written: the ink
  is another mark's" with no word of their own.

**Group 5 — truth against the print. 2.** Waiting on Sean (E1, E2).

**The six causes of 2.483** (its FINDINGS: "glued to a slur 4; tip at a barline, a letter or a beam 5; read and `tip_unbound` 5;
anchor note not written 4; `inside_a_word` 2; truth counts a barline-crossing hairpin in both bars 3", plus "a clean wedge
refused as isolated 1" — the list adds to 24, not 23 [counted by me]):

| 2.483's cause | Still in today's rows |
|---|---|
| glued to a slur; tip at a barline, a letter or a beam | yes — group 1: Flute 8, Violin II 8, Viola 8, Viola 11, Violin I 16 twice, Viola 15, Violin I 18. Flute 18 was read by 2.589 round 2 |
| a clean wedge refused as isolated | yes — Violin I bar 12 `<`, still refused only "not alone" |
| read and `tip_unbound` | partly — Bassoon 11 and 17 fixed by 2.589; Flute 12 and Bassoon 12 remain |
| anchor note not written | yes, unchanged — Flute 12, Violin II 12, Cello 8 |
| `inside_a_word` | yes, the same two — Violin I 15, Violin II 16 |
| truth counts one hairpin in both bars | no — settled by Sean 12-18 |

I could not match 2.589's five unnamed "touch a slur" hairpins to mine by name.

---

## D. What would read them, largest first

### D1. Read a hairpin by its two strokes, not as a piece of ink (group 1: 9)

- **Cause upstream.** `_search_bands` defines a hairpin as one connected piece of ink. Every pass since 2.254 is another way of
  cutting the piece free (erase verticals, keep straight runs, set point marks aside). A slur along an arm, the next hairpin's
  mouth, or a barline near the mouth cannot be cut by any of them.
- **The rule, as a musician says it.** A hairpin is two thin straight lines that meet at a point and open to one side, under
  its staff. It is still a hairpin when a slur, a beam, a stem, a barline or the next hairpin touches it. Its kind is the side
  it opens to; its ends are the point and the ends of the arms. **Never:** a curve — each arm is straight from end to end, so
  a straight-looking stretch cut from a slur is not an arm; never two lines that do not meet in ink at a point; never anything
  shorter than three spaces (the accent floor that exists).
- **Whose ruling owns each value.** Kind and shape: Sean 2026-11-27, "a specific symbol with thinner ink that forms a v shape
  on its side" (DECISIONS 380). Length: 11-02, "only hairpins can be longer than a note" and "Those short wedges are hairpins"
  (702, 703). Staff: 10-31 and 12-07, "always under a staff" (735, 313). Across a barline: 12-18, "That should just be 1
  hairpin each" (157). Claim order: 11-29, read first and claimed (376). Ends from ink: CLAUDE.md [4.9].
- **Stage.** GATHER, the page-wide pass. The answer FOLLOWS from the shape: READ, written plain.
- **What it would replace.** In the end, the piece-of-ink tests in `hairpin_detection._search_bands` and its three passes
  (`reach_inks`, `straight_runs`, `_is_isolated`, the rejoin), and the box edges as left and right end. Sean 11-13: no old
  reader beside the new one — so it lands only when it re-reads what the old one reads. It does not yet (below).
- **Dry run outside the pipeline** (`hx_pairs.py`; strokes chained column by column from thin ink, cut into straight
  stretches, an arm allowed to go on behind other ink, paired where two lines meet at a point with ink there; numbers taken
  from the code that exists) [counted by me]:
  - reads **5 of the 9** with the right kind: Flute 8, Violin I 12, Violin I 16 twice, Viola 15 — four of the five hidden ones;
  - reads Violin I 18 **whole**, from its mouth before the barline (a sixth, as a corrected left end);
  - changes **0 right**: of the 84 hairpins my copy of today's reader reads on the nine pages it finds 66 again, kind the same in all 66;
  - invents **0** on nine pages (Brahms 1 and 4, Litolff full size 1, 2, 3, 5, 7, 8, 9);
  - by box nearness to the written heads in the account, each of the six has a written note within one head width at both
    ends and no second note in reach — an estimate, not a run of the binder;
  - does not read Violin II 8 and Viola 8 (a slur or wavy line along the arm for most of its length; a bent lower arm) or
    Viola 11 (under a word);
  - Flute 8's point comes out 4.6 spaces too far right (one note late). The point has to be followed along the ink.
- **The same test on lane 2.377's built reader** (`find_arms`, copied from `origin/lane-2.377` d3ae2714c, not on main): reads
  **0 of the 9**, adds 1, and that one is a slur's tail meeting a beam (false) [counted by me]. It needs columns holding
  exactly two strokes, which a touching slur or neighbour breaks.
- **What I would not do.** Not land 2.377's reader as it is. Not another isolation or straightness cut (2.589's test S, arcs
  set aside first, lost 2 real hairpins and read a slur piece). Not lower the three-space floor (2.483: at 1.6 spaces, 8 accents
  and 3 letters of "dim."). Not land the prototype: its numbers were set while looking at Brahms page 1; it has not seen
  another Brahms page or a third publisher, and it re-finds only 66 of 84.
- **Cannot be read from this ink:** Viola 11, as long as words claim first and their ink may not be taken ([3.4]). It can be
  marked.

### D2. A text box with no word in it does not veto a hairpin (group 2: 3)

- **Cause upstream.** `ownership._wedge_page_binding` (6767–6775, the 2.223 fix for Litolff p16 "Bassi") treats every
  `no_reading` text candidate as word ink. The text finder draws candidates round hairpins and slurs; the OCR reads nothing;
  the empty box then refuses the hairpin that is inside it — when the box happens to be taller than the hairpin is wide.
- **The rule.** A word is letters. Where no letter was read, nobody has said a word is there, and a hairpin that has two
  straight arms meeting at a point stands. **Never:** a wedge inside a word that WAS read is a letter, not a hairpin.
- **Whose ruling.** Sean 11-27 (what a hairpin is); CLAUDE.md [2.8] — "could not read it" is not turned into "it is a word";
  page-claim order (words claim first) stays for read words.
- **Stage.** ADJUDICATE. FOLLOWS (the hairpin's own shape was read).
- **What it would replace.** The `unread_word_candidate` branch. The box-height guard in `hairpin_bind.inside_a_word` (its own
  docstring: "NOT CONFIRMED ... the cause is the words reader's box") stays for words that were read.
- **Dry run** [counted by me]: reads 3 (kind right in all 3), changes 0 right, invents 0 on these nine pages — no other read
  hairpin is refused or passed by this branch. Violin I 15 and Violin II 16 each have a written note within one head width at
  both ends (estimate).
- **Not done, and it must be before anything is built:** the control that has to fail — Sean's tile 11, Litolff pocket p16
  "Bassi", real pixels. Since 2.223, 2.245 (narrower than 1.6 spaces is a letter) and 2.366 (two arms) were added at GATHER;
  whether they now refuse "Bassi" by themselves I did not test.

### D3. One place in the bar is one place (group 3: 2)

- **Flute 12.** Cause: `hairpin_bind.columns` makes one column of heads whose box centres are within 0.6 head width; two heads
  a line-and-space apart sit 0.9 apart and become two places. Rule (ours, see top): heads printed side by side because they
  are a line-and-space apart sound together and are one place. Never two notes one after the other. Stage ADJUDICATE; FOLLOWS.
  Replaces the centre-distance test in `columns` for such a pair. Both ways: 4 bound, 1 open; a dry run of the changed column
  rule on the 150 bound tips was not run.
- **Flute 73.** Two answers both fit, so EVALUATE stays silent. Either Sean's answer to E3 makes it follow, or INFER chooses
  the nearer note among the two candidates ADJUDICATE already records and it is written **blue**. Sean 12-01 ("begins wherever
  it is locationally in the bar", DECISIONS 345) and 10-09 ("a single point to start or end - connected to a note", 1594) do
  not say which note.

### D4. Lost with a note (group 4: 6) — nothing to build in the hairpin code

- These come back when their notes do; they belong to the note ledger under their notes' causes. Count Flute 12, Cello 8 and
  Horns 62 as hanging, like Violin II 12 and Cello 78.
- **Bassoon 12 names a cause of its own for the note ledger:** a tremolo claim that holds all the ink of two real heads on a
  staff with no tremolo, and leaves both notes unwritten and unmarked.
- **What I would not do:** move a hairpin's end to another note when its own note is unwritten. It is already marked red.

### D5. Mark what is seen and refused (the 5 hidden)

File a row for a refused band piece that has two thin strokes over three spaces or more. EXPORT then writes its red word.
This is [4.2] ("nothing boxed or seen is dropped") applied to the hairpin reader's silent refusals. Not counted: how many
non-hairpins it would mark.

---

## E. Questions only Sean can answer

Each was checked against `docs/DECISIONS.md` and `docs/page-facts.md`; none is answered there.

- **E1. Brahms page 4, bar 68, the small `>` between the Timpani and Violin I.** Your page has it twice: an accent on the
  Violin I note and a diminuendo for the Timpani. Is it (a) only the violin's accent, as in bar 67, (b) only a timpani
  diminuendo, or (c) both? (Crop: `crops/E1_p4_bar67_69_timp.png`.)
- **E2. Brahms page 4, bar 72, Contrabass.** A crescendo hairpin is printed under the Contrabass as well as under the Cello;
  your page has it for the Cello only. Is the Contrabass one (a) there and missed, or (b) not a hairpin for the Contrabass?
  (Crop: `crops/G1_p4_bar71_73_vc_cb.png`.)
- **E3. Brahms page 4, Flute bar 73.** The crescendo's point is printed between the first note, which has the `mf` under it,
  and the second note. Does the crescendo begin (a) on the first note, with the `mf`, (b) on the second note, or (c) whichever
  is nearer the point? (Crop: `crops/F1_p4_bar72_74_fl_ob.png`.)
- **E4. Brahms page 1, Cello bar 8.** The long crescendo ends under the two small notes after the trill. Does a hairpin end
  (a) on the last full-size note, or (b) on the small notes where they are under its end?
  (Crop: `crops/A3_p1_bar8_va_vc_cb.png`.)

---

## F. The crop sheet (largest group)

- Sheet: `/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/hairpins/hairpins_sheet_joined_ink.png`
- Key: `/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/hairpins/hairpins_sheet_key.txt`

Nine tiles, one staff each from the page raster, a thin red box round the printed hairpin, a tile number in the margin and
nothing of ours on the music.

---

## What I did not verify

- The stroke-pair prototype on any Brahms page but 1 and 4, or on a third publisher (Novello rasters exist; I had no saved
  detector boxes for them). Its numbers were set while looking at page 1.
- My staff finder misses the last staff on Brahms page 1 (26 of 27); on the Litolff pages I did not check its staves against
  the record's.
- That the newly read hairpins bind and are written — estimated from head boxes, not run through `bind_hairpin` or the
  pipeline.
- The "inside a word" change on Litolff pocket p16 "Bassi".
- Litolff Horns 62's EXPORT branch by its reason string (no account file for that read).
- The 70 right on Brahms (the ledger's), and the Litolff truth (carried, not Sean's).
- The account I read is from a later lane read (`l2656r2`) than the ledger's (`l2653r2/final3`); the hairpin boxes agree, the
  two are not proven identical.
- What the ink of the nine never-read hairpins was read as instead.
- Two finds of my harness on page 1 that the saved read does not have (one from the missed staff; one at
  `[1042,5951,1173,5978]`, not looked at).

## Files (all under `/private/tmp/claude-501/s/939606582134/scratchpad/dynamics-study/hairpins/`)

- `hx_extract.py`, `hx_subject.py` — rows out of one saved mini-record at a time; `*.hx.pkl` — what they kept.
- `hx_repro.py` — today's STAGED hairpin read reproduced on the raster; `hx_trace.py` — the same with every test's number.
- `hx_passes.py` — which pass finds each read (alone, or joined and cut free).
- `hd2377.py` — the reader copied from `origin/lane-2.377`; `hx_arms.py` — its dry run.
- `hx_pairs.py` (and `hx_pairs_v1.py`, `hx_pairs_dbg.py`) — the stroke-pair prototype; `arms/` — its crops and per-page JSON.
- `hx_sheet.py`, `hairpins_sheet_joined_ink.png`, `hairpins_sheet_key.txt` — section F.
- `crops/` — working crops, including `W_inside_a_word_three.png` (blue: the unread text box; red: the hairpin as read).
