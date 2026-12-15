# 2.538 A trio is not a new movement (lane-2.538; STAGED, ADJUDICATE `adjudicators/movement.py`, `adjudicate_movement_start`)

## Cause and process lesson

CAUSE. The cut at pdf 142 is two cues, `label_reset` + `tempo_word`, and the `label_reset` is margin NOISE, not names. System 142/0 is the Trio's second half (the print: `Picc.` on the top staff only, `Tempo I.` under the system, 3 sharps as on the system before it, no title, no meter). The label reader filed 6 margin texts on its 6 staves (`|`, `A`, `’ PB`, `chy`, ...; none with an instrument hit, `reader_alias` empty on all 6). The system before it (141/2) filed 0 labels, so the cue's "previous system printed none" branch fired (`_label_reset_fires` returns True when `prev` is empty). `Tempo f.` (the word `Tempo I.` misread) is a `tempo` word at cell 0: second cue, 2 of 4, the cut. The same shape as Dvorak 9 / Simrock p7/0 (2.477: OCR of music read as labels).

THE FIX ALREADY EXISTS. `OMR_MOVEMENT_NEEDS_NAMES` (2.477, on main, default OFF: a label reset counts only labels that name an instrument) removes the cut on the real record: no boundary, one movement. I built NO new flag (nothing to build: the one deciding cue that fired wrongly is the one 2.477's flag already narrows; a second flag for it would be rule 9's duplicate). What I added: one real-rows control test (below).

PROCESS LESSON. (1) A cue that reads another reader's output (margin labels) must say what it read, not only that it read something: 2.477 built that for a fifth-score-in-waiting and left it OFF with one case; this is its second, on another publisher, with a worse cost (985 notes dropped, 17 parts named "Staff pNNN", meter carry cut). Two independent cases in two publishers are the evidence the flag lacked; the manager can now flip it on 2 cases, not 1. (2) The cost of the cut was not what the 2.533 report said. Fixing the cut (ON) gains the meter carry and the names, but the 43 staves on pages 142-145 stay held out and no notes are gained (table below): the root cost is 2.537 (a score that drops resting staves and prints short names), not the cut. A fix of the cut alone buys a smaller file than the report implied. (3) 2.533 said the cut was "at the Trio" and the brief repeated "its Trio"; the print shows the Trio opens at pdf 140 (`Meno mosso`, system 140/1) and pdf 142/0 is mid-Trio (`Tempo I.`, 3 sharps; the dossier holds key changes at bars 133 (3 sharps), 170 (5 flats) and 218). The record's pdf 142/1 (12 staves, flats) is the bar-170 change. Nothing at 142 is a section start.

## Step 0 (a): the cues at every place a boundary was decided or weighed

`movement.py` weighs four cues only: `tempo_word` (a tempo-category direction word at cell 0), `meter_statement` (a meter glyph at cell 0 on >= 60% of staves), `label_reset` (>= 50% of staves carry a margin label, and the previous system had none or shorter ones), `wider_indent` (top staff's left edge >= 1.15 x the document median). A boundary needs `label_reset` AND one more. It does NOT weigh: a double barline (no quantity in the record), a key change, the number of staves, a title-like line. What the record holds on those at the cut: staves 5 (141/2) -> 6 (142/0) -> 12 (142/1); key: print shows 3 sharps on both sides of the cut, flats at 142/1; no meter glyph at cell 0 on either (m0 = 0); no title in the print.

Systems where any cue fired, or a decision was made (every other system fires none). `lab` = margin labels filed / of which a lexicon hit (`named`); indent px. Scores: Tch = Tchaikovsky 4 mvt 3 Jurgenson (record 20261215-fourth, 23 systems); Moz = Mozart 40 Baerenreiter (20261214-third, 44); Beet = Beethoven 5 Litolff (20261213-night, 31); Brah = Brahms 1 Breitkopf (20261213-night, 53).

| score | page/sys | staves | tempo_word | meter_stmt | label_reset (lab / named) | indent | cues fired | verdict (OFF) | verdict (ON, 2.477 flag) |
|---|---|---|---|---|---|---|---|---|---|
| Tch | 136/0 (opening) | 17 | `Allegro.` yes (not a candidate: first system) | 16/17 | 17 / 16 | 1008 | (first system, never a boundary) | - | - |
| Tch | 140/0 | 5 | no | no | no (1: `4`) | 1244 | wider_indent | refused (1 cue) | refused |
| Tch | 140/1 | 5 | `Meno mosso` yes | no | no (1: `7 |`) | 518 | tempo_word, wider_indent | refused (no label reset) | refused |
| Tch | 140/2 | 7 | `Meno mosso.` yes | no | no (0) | 523 | tempo_word, wider_indent | refused (no label reset) | refused |
| Tch | 141/0 | 5 | no | no | yes (4 / 4: `Fl. II.`, `Ob.`, `Cl.`, `Fag.`) | 399 | label_reset | refused (1 cue) | refused |
| Tch | **142/0** | 6 | `Tempo f.` (= `Tempo I.`) yes | no | **yes (6 / 0: `|`, `A`, `’ PB`, `chy`)** | 456 | **label_reset, tempo_word** | **DECIDED boundary** | refused (tempo_word only) |
| Tch | 142/1 | 12 | no (`ten`, `Tr. basso.` expression, part) | 1 stave | no (2 / 0: `|`) | 459 | wider_indent | refused | refused |
| Moz | 5/1 | 8 | no | no | yes (8 / 1: OCR noise) | 283 | label_reset | refused (1 cue) | no cue fires |
| Beet | 4/0 | 11 | no | no | no | 1133 | wider_indent | refused | refused |
| Beet | 14/0 | 12 | no | no | no | 1417 | wider_indent | refused | refused |
| Brah | 3/0 | 14 | `Allegro.` yes | 3/14 | no (14 / 14, same as before) | 643 | tempo_word | refused (1 cue; Brahms's own `Un poco sostenuto` -> `Allegro` mid-movement) | refused |
| Brah | 7/0 | 11 | no | 1 | no | 1057 | wider_indent | refused | refused |

All four records: OFF verdicts 3 abstain (`no_boundary_detected`) and 1 decided (the Tchaikovsky cut); ON verdicts 4 abstain. Per-system raw values for all 151 systems: `benchmarks/trio-not-a-movement-2538-2026-12/data/{tch,beet,mozart,brahms}.json` (script `trace.py`; the OFF cues, the ON cues and every system's counts). Counting cues over 4 records: no real boundary is in any of them (each record is one movement), so the one decided boundary is a false one, and ON loses no true boundary on these records (there is none to lose).

## Step 0 (b): the print at the cut

`~/Desktop/ReEngrave-manager-briefs/2026-12-14/2538-sheets/tchaik4_mvt3_cut_142_before_left_after_right.png` (nothing drawn on it; left: the last system of pdf index 141, printed page 142; right: the first system of pdf index 142, printed page 143). I read: left: 5 staves, no names, `cresc.` under four staves, a boxed `E` (rehearsal letter), `f` at the last bar, key 3 sharps, no double bar, no meter. Right: 6 staves, `Picc.` at the top staff only (the other five unnamed), `ff` on each staff, `Tempo I.` under the system, the page number `143`, key 3 sharps, no double bar at the start, no meter, no title. Page 143's second system (12 staves) opens `Cor. 1.2.`, `Cor. 3.4.`, `Tr. F`, `Tr. sup.`, `Tr. basso`, `Timp. Des As.` in flats.

## Step 0 (c): what a real boundary has that this did not

Dossiers (`data/dossiers/`): each of the four works is held as ONE dossier per movement (`tchaikovsky-sym4-mvt3`: 414 bars, 2/4 throughout, 24 parts, key changes at bars 133 / 170 / 218; `mozart-sym40-mvt1` 299 bars; `beethoven-sym5-mvt1` 502; `brahms-sym1-mvt1` 513). So the movement count is known and is 1 for each of the four records (it may confirm, it never supplies). The dossiers hold no page ranges. The library holds no multi-movement whole-work record for Litolff or Brahms (the four saved records are single movements; the 4.2b real boundary, Beethoven 5 / Litolff pdf 16 -> 17, was gathered as two pages and its record was not kept; only its crops and cue table are in `benchmarks/omr-movements-2026-09/FINDINGS.md` §3). That one real boundary had: a tempo heading `Andante con moto` above the top staff, a FULL name list reprinted on every staff (`Flauti.`, `Oboi.`, `Clarinetti in B.`, ... `Basso.`, all with lexicon hits), and a wider first-system indent (3 of 4 cues; it prints no meter statement). The Tchaikovsky place has the opposite: one name printed (`Picc.`), margin text that names nothing, and a tempo word that is a return (`Tempo I.`). The record already observes: how many margin texts name an instrument (`reader_alias`, 16 of 17 at the opening, 0 of 6 at the cut), the tempo word and its category, meter glyphs at cell 0, the indent. It does NOT observe: a title, a double barline, a new page, or a printed key change at a system start as a cue the movement decision reads. Nothing needed to be added for this fault.

## What was built, and its never

No tools change. One control added (REAL rows, 63 KB fixture of the three systems' gather rows from the fourth-score record): `tools/omr/tests/test_staged_movement_trio_2538.py` + `tools/omr/tests/fixtures/movement_trio_2538_tchaikovsky4_jurgenson_p136_p141_p142.json`. Three tests: OFF reproduces the cut (fails if the fault is gone: that is the control that can fail); ON no cut where the margin names no instrument; and the never side, the same score's own opening system (16 named, `Allegro.`) placed where the cut was: ON still finds the movement start. The rule the flag already carries, in a musician's words: a new movement reprints the instruments' names; margin text that names no instrument is not a name and starts nothing. Never a movement cut where the margin names no instrument.

Why I did not add a "full lineup" requirement (the brief's stronger wording): 141/0 prints 4 names on 5 staves after a system with none and fires `label_reset` alone; that never produces a cut by itself, and no case in the four records needs more than "names an instrument". A full-lineup threshold would be a number tuned on one score (CLAUDE s4). Open for the manager: a trio that reprints partial names under a `Meno mosso` plus a wider indent would still cut ON.

## Controls

- Replayed OFF reproduces the 2.533 record: movement 2 = 17 parts named `Staff pNNN...`, 43 staves held out, 985 notes `staff_not_identified`, no `<time>` (re-adjudicated and re-exported here: same figures).
- Test control above: OFF cut, ON no cut, ON still cuts a real opening of names.
- Every ON replay calls the same decision on the same frozen log, flag toggled in-process; OFF == the verdict saved in the record on all four (Tch decided with the same spans; the others abstain).

## Measure: Tchaikovsky record, re-adjudicated (every stage) and re-exported, OFF against ON

| | OFF | ON (OMR_MOVEMENT_NEEDS_NAMES=1) |
|---|---|---|
| movements found | 2 (pdf 136-141 / 142-145); dossier 1 | 1; dossier 1 |
| parts on pdf 142-145 | 17 (a separate file) | 17 (the same 17 parts as pdf 136-141) |
| of those, named | 0 (all `Staff p142-s0-0 ...`) | 16 (as on pdf 136; the 17th is the piccolo, unread on the first page) |
| meter carried | none: 0 `<time>`, 194 bars unpadded without a meter, 3 systems "meter?" | carried: whole movement 53 `<time>` (OFF 39 + 0); 756 bars unpadded without a meter against 822 (628 + 194), "meter?" systems 5 against 7 (4 + 3) |
| staves held out (pdf 142-145) | 43 | 43 (file total 51 = 8 + 43) |
| notes on the page, pdf 142-145 (host notes, non-rest) | 109 (+ 149 rests) | 104 (+ 147 rests) |
| notes dropped `staff_not_identified`, pdf 142-145 | 985 (record dropped 1902 all reasons) | 994 (1909) |
| events written, both files | 2335 + 296 = 2631 | 2624 |
| guessed (blue) marks | 502 + 46 = 548 | 584 |
| unread empty bars | 29 + 14 = 43 | 43 |

Read plainly: the cut is gone and the names and the meter now reach pdf 142-145, but the 43 held-out staves are still held out (the join still finds no slot for staves printed with short names and dropped resting staves: 2.537) and the page's notes did not rise (104 against 109, in the 7-event range of the drop; not traced). So 2.538's flag fixes the structure, not the 985 dropped notes; those wait on 2.537. Pages 136-141 are unchanged (93 `staff_not_identified` before and after).

Other three records, OFF against ON: identical verdict (abstain `no_boundary_detected` both arms, Beethoven / Mozart / Brahms). The flag changes only `Q.MOVEMENT_SPANS`; an unchanged verdict means an unchanged file, so no re-export was run on them (Beethoven 787 MB, Mozart 523 MB, Brahms 2.4 GB). No change to list.

## Landing test, line by line (as fixed in the brief)

- The scherzo is one movement: with the flag ON, yes (spans empty, one movement). Flag default OFF, so main still cuts it.
- No boundary lost or added on Litolff, Brahms, Mozart: none lost or added (verdicts identical OFF/ON, all abstain; the records hold no true boundary to lose).
- The two tuned plates unchanged: the Litolff (Beethoven) and Brahms movement verdicts are identical OFF/ON, and no code changed, so `bar_truth` compare and `judged score-file` could not differ; not run.
- Fast tier green: see the line below.
- `python3 -m tools.omr.staged.check`: TOTAL open = 251 (main 251; not above).

- Fast tier (`pytest -m "not slow" tools/omr/tests -q -n 2`, run alone after the other lane's pytest ended, on the branch with the new 3-test file): 13383 passed, 16 skipped, 6 xfailed, 0 failed, 1437 s.

## Not run

No gather, no OCR. No re-export of the Beethoven, Mozart or Brahms records (movement verdict identical). `bar_truth` and `judged score-file` (nothing changed in code or verdicts). No tiles to Sean (no question that his answers or the labelled page cannot settle; the print shows the place is mid-trio). The part of the print "Tempo I." versus `Tempo f.` read: the word reader gave `Tempo f.`; its category is still `tempo`. The 7-event drop on pdf 142-145 (ON) was not traced. Pages 146-158 of the score are not in the record. One tiny pytest file (the new test, 1 s) was run once while another lane's pytest was alive, before I saw it.

Branch `lane-2.538`. Flag recommendation to the manager: `OMR_MOVEMENT_NEEDS_NAMES` has two cases now (Simrock p7/0, Tchaikovsky 142/0), two publishers, zero true boundaries in the four saved records lost; the real-opening control passes ON.
