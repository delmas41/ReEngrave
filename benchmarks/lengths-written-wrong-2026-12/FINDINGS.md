# Lane 2.518 report (Sonnet; trace done, one flagged draft built, NOT for landing). Branch lane-2.518.

## Cause and process lesson
The "rest / value's own" row (STAGED, current-main read r2513, e7056f7bb) is 27 roots on Brahms p1 (11 bars) and 15 on Litolff p2+p3 (14 bars; 9+6). It is almost never "a length read wrong". 20 of the 27 Brahms roots are ONE thing: a wind staff with two voices (a note line and a rest line printed together) written as ONE voice with the rests laid after the notes (bars count 5, 5.5, 8, 6, 4 against 3). Every one of those bars is already red. Litolff's 15 are 11 different things.
Lesson: the scorer's "rest or value" is a bucket of onset errors; ask what the BAR looks like first. Also two scorer blind spots found (below), so list what the scorer can see before counting.

## Step 0 split (kind; hidden / marked / blue by root)
Brahms 27: 2 hidden, 22 marked plain, 3 blue. Litolff 15: 5 hidden, 9 marked plain, 1 blue.
- Rest unwritten or at a shifted time because the voice is wrong: Brahms 23, Litolff 1.
- A note's value wrong: Brahms 2 (Flute 11 chord member 0.5 for 1; Viola 11 last note quarter for eighth+tie = bar-end flag, 2.463's case), Litolff 2 (Bassoons 50 dotted half for half; Oboes 21 half for quarter, chord fused with another staff's heads).
- Rest read as a note / note as a rest: Litolff Cello&Bass 82 (quarter rest read as a half head), plus the row's rest-for-note items in Brahms Oboe 9.
- Whole-rest wrong value: Brahms Oboe 11 and Litolff Clarinets 32 (a neighbouring staff's whole rest taken as 4.0).
- Scorer artefact, 3 roots: a bar whose only content is a `rg="cell/..."` whole-bar rest (no glyph stamp) is not placed, so truth items there read "unread" although the file wrote a rest: Litolff Clarinets 82 (file wrote a blue whole-bar rest), Brahms Horn 21, Violin 15 (both cells unplaced; Violin 15's printed notes are in fact missing). `_fill_gaps` cannot reach the last cell of a page.
- Not this row (scorer already puts elsewhere): a note one early event shifted (2.507).
Seeded 12 per plate (seed 2518, my look, sheets below): Brahms 12 roots = 7 bars, all real (Violin 15 real for its notes, root is the placement blind spot); Litolff 12 bars, 11 real, 1 artefact (Clarinets 82). 0 truth slips seen. Not a third unreal, so I went on.

## Step 1 table (roots; bars; hidden / marked / blue; plate)
| mechanism | first loss | roots | bars | h/m/b | plate |
|---|---|---|---|---|---|
| Two voices on a wind staff written as one voice: a rest standing in a note's column is not made a second voice (`_voice_split` needs an up and a down chord at one column); rests land after the notes | EXPORT voice split (record has `Q.VOICES` None / no pair); glyphs all read, rest boxes decided `rest_class` | 14 (Flute 9, Oboe 9, Oboe 11, Clar 10) | 4 | 0/14/0... all marked (4 blue in Oboe 9? none) | Brahms p1 |
| Same, with the bar's first column two heads on two stems fused into one chord: record splits voices, export chord straddles (`event_straddles_two_streams`, Bassoon 13), or voices written but voice 2 loses its first note and its rests start early (Clar 9) | EXPORT chord grouping / stem fusion | 6 Brahms + 1 Litolff (Cello&Bass 18) | 3 | 0/4/3 | both |
| First rest of a beamed group not read (Flutes 18, Oboes 18, Oboes 22 at the left of the bar; Bassoons 37 rest never boxed) | GATHER never boxed (Flutes 18: a mark at the rest's place boxed `accidentalDoubleSharp` 0.3) | 4 | 4 | 0/4/0 | Litolff p2 |
| Bar-rest or rest never boxed / refused where Sean has a rest | Clarinets 67 refused `rest_stands_where_no_rest_hangs` (ADJUDICATE abstains); 68, 70 never boxed; second clarinet's whole rest printed under the staff | 3 | 3 | 3/0/0 | Litolff p3 |
| One ink read by the wrong reader: a neighbour's whole rest decided 4.0 (`rest_hangs_from_own_line`, `rest_class`) in this bar; a quarter rest read as a whole-class head `whole_class_on_a_stem` (Cello&Bass 82); a bar rest boxed as a wide head, abstained `wide_box_unread` (Trumpets 46); heads of another staff in the chord (Oboes 21) | GATHER / ADJUDICATE | 5 + Oboe 11's 4.0 | 5 | 0/5/0 | Litolff (+Brahms Oboe 11) |
| Voices written, but voice 1's rests start an eighth late by a hidden forward | EXPORT `_place_voices_in_time` | 3 (Horn 8) | 1 | 0/0/3 | Brahms |
| Bar-end flag unseen (Viola 11; 2.463) / chord member value (Flute 11) / dot (Bassoons 50) | various | 3 | 3 | 0/3/0 | both |
| Scorer cannot place the bar | tooling | 3 | 3 | 3 hidden | both |
Biggest: 20 roots, 6 Brahms bars, all red already (nothing hidden). Hidden part of the whole row is only 7 of 42 roots.
Where they fall in earlier lanes: 2.463 (bar-end flag) = Viola 11 only; 2.456 (dots) = Bassoons 50 only; 2.455 counted note-note pairs and explicitly did NOT count rests in a second voice ("a later look") -- this is that look; 2.459 (narrowed values) = none of these (no `narrowed` values in the roots); 2.498/2.499/2.500 = the wrong-reader row.

## Built (step 2), flag OFF, not for landing
`OMR_REST_BESIDE_NOTE_IS_VOICE_TWO` (export.py `_rest_beside_note_streams`, one function in `_voice_split`, commit on lane-2.518). Rule: a rest standing in a note's column is the other voice's; notes stay in voice 1, all rests to voice 2. Never: where no rest stands in a note's column; never invents a rest or moves a note. Owning rule: page-facts 2026-11-14 "One of the voices may not have stems if it has rests" (CONVENTION ASSUMED, NOT CONFIRMED by Sean). Read: re-export of the r2513 gathered records (export only, same record OFF and ON, ~8 s a plate).
Brahms p1 OFF -> ON on Sean's bars (bar_truth compare): pitch wrong->right 7, unwritten->right 7; value wrong->right 3, unwritten->right 7; rest unwritten->right 7; extra wrong->right 19; tie wrong->right 5, unwritten->right 8. Against: right->wrong 11 (all items that are NEW extras in already-red bars: 5 marked plain, 6 blue, 0 hidden), unwritten->wrong 2 (marked), value right->gone 2. Red bars: "does not add up" 14 -> 12.
Litolff p2+p3: no gain (value unwritten->right 1) and losses: right->wrong 6 extras, unwritten->wrong 2, right->gone 11. So the rule fits Brahms Breitkopf, not Litolff (one stem per head there).
Landing test (>= 8 values wrong->right: 10 met; right->wrong 0: FAILS 11+6; unwritten->wrong plain 0: FAILS 4; judged right->wrong: NOT RUN). It does not land. Next step if wanted: restrict to bars where the voice-2 rests end exactly where voice 1's notes need them (bar sum closes), look at the 11 new extras on the print, and keep Litolff out until its 6 losses are looked at. No controls from real pixels were written (draft only), fast tier NOT run, no tiles.

## Sheets (print only, nothing drawn, numbered; key = bar per number)
/private/tmp/claude-501/s/939606582134/scratchpad/r2518/sheets/brahms_01.png, brahms_02.png, brahms_key.json
/private/tmp/claude-501/s/939606582134/scratchpad/r2518/sheets/litolff_01.png, litolff_02.png, litolff_key.json
Scratch tools: cut.py, trace.py, xm.py, vtrace.py (voice-split reasons per bar), vlog_*.json, b_on/off.xml, l_on/off.xml in /private/tmp/claude-501/s/939606582134/scratchpad/r2518/

## Not run
No new page gather (all from r2513's current-main records; the clean read was before the trill scorer, scorer here is current main); no judged replay; no fast tier; no tiles; no pixel controls; Litolff Clarinets 68/70 and Flutes 18 "never boxed" were read from the record's boxes, not re-looked on the print beyond the sheet; the hidden-forward cause of Horn 8 is read from the XML, not traced to the placer.

# Round 2 (after 0d5946f6b)

## Cause / lesson
The draft's losses were my own tolerance: "same column" used a whole head width (about 140 px in export units), so any rest standing one head left of the bar's first note counted. Real same-column rests (Brahms Flute 9 843/846, Clarinet 10 265/267) are 2-3 px apart. Lesson: a column test must be measured on the real cases (a few px), not borrowed from the divisi pair tolerance. Second lesson: with the rule made safe it fires on almost nothing, because the 20 Brahms roots are mostly one DIFFERENT cause: the first column's two heads on two stems are fused into one chord, so voice 2 can never fill its bar. That is chord grouping / stem decision (GATHER side, a different function from `_voice_split`), left alone.

## Step 1 loss table (my look at the bars; 11 + 2 Brahms, 6 + 2 Litolff)
(a) rule acted where the print has ONE voice: 13. (b) right about two voices, a second step misplaces: 8. (c) scorer pairing: 0.
- Brahms Oboe 11 (3 items: rests 6, 7 extra, whole-bar rest 0 unwritten): a chord and rests in one voice, the whole rest below is voice 2's; the rests stood a head-width+ from the chord (a). 
- Brahms Bassoon 11 (1 extra rest): the rest box over a mark, truth has no rest there (a, misread). Bassoon 13 (1): rests 118 px from the chord (a).
- Brahms Clarinet 10 (4: two G4 extras, slur extra, tie unwritten->wrong): two voices TRUE (rest 265 under the dotted half 267); the down-stem notes after it stayed in voice 1 (b). Fixed in round 2 by moving single down-stem heads to voice 2.
- Brahms Flute 9 (4: 3 extras, a value): two voices true; first chord fused (B4+G5 one chord on one stem) and Ab6 values 0.5 for 1 (b, the fusing).
- Litolff p2 + p3 (8): Clarinets 18 (2), Clarinets 32 (2), Cello&Bass 34, 32, 77, Trumpets 18: a rest FIRST in the bar, a head-width before the note, one voice (all a). Clarinets 32's quarter-wide whole rest is the second voice's R, but the leading eighth rest is voice 1's.
Never that separates them (a musician's words): a rest sits in the other voice only when it stands straight under or over a note, not merely beside it.

## The rule (flag `OMR_REST_BESIDE_NOTE_IS_VOICE_TWO`, OFF; `_voice_split` + `_rest_beside_note_streams`; call-site bar-sum check)
Rule: a rest printed straight under or over a note (centres within a third of a head's width) is the other voice's rest; the notes stay in voice 1, a single head on a down stem goes with the rest, a rest standing apart is shared (unison, page-facts 2026-11-19) and written once.
Never: never split a chord of two or more heads; never act on a string staff or where the meter is unknown; never invent a rest or change a note's value; never keep the split unless each voice, placed in time, fills the bar exactly (else the bar is split as before and stays red as before, counted `rest_beside_note_voice_two_refused_bar_does_not_fill`).
Owning rules checked: page-facts 2026-11-14 (upper up / lower down; one voice may be rests), 2026-11-19 (a single rest not in a note's column is unison), 2026-11-17 (one whole rest), DECISIONS 2026-11-26 (a rest can run into another note: not touched, the whole-rest R case is left), 2.439 (`OMR_VOICES_PLACED_BY_X` untouched; placement done by the existing `_two_stems_streams`), READ vs WRITE 2026-12-12 (string staff refused at the call site).
First-column fusing: a DIFFERENT function (chord grouping / stem decision at GATHER, `one_chord`), not fixed here.
Controls (real bars' event x / stem / head count): `tools/omr/tests/test_rest_beside_note_voice_two_2_518.py`, 6 pass: Clarinet 10 and Flute 9 must split (Flute 9's two-head chord untouched); Oboe 11 and Litolff rest-first must not; no-note bar; the string-staff refusal is at the call site and has NO control (not built).

## Test line by line (re-exported OFF vs ON, same record, saved 12-13 night)
- Sean's bars, Brahms p1: wrong/unwritten -> right: pitch 2 + 1, value 1 + 1, rest 0 + 1, extra 2, tie 0 + 2, slur 1 = 11. Needed >= 20: FAILS.
- right -> wrong: Brahms 1 (slur extra at Clarinet 10, hidden); unwritten -> wrong plain: 1 (Clarinet 10 Bb4 tie "not tied": the bar now fills so its red mark is gone while a tie stays unread). Needed 0: FAILS. Litolff p2 + p3: 0 and 0.
- Judged right -> wrong: NOT RUN (no changed bar is on a judged tile as far as the 3 changed bars go; not checked).
- Whole movement red bars: Brahms 492 -> 491 (7154 bars, 3 changed: Brahms P3 bar 10 red -> not red, P2 130 and P3 97 plain both); Litolff 464 -> 464 (6024 bars, 1 changed, plain both). Not above OFF: passes.
- Seeded 12 of changed bars: only 3 + 1 changed; the one on Sean's pages (Clarinet 10) looked at above; the other 3 not looked on the print.
- Fast tier: NOT RUN (the landing test fails first).
Verdict: the rule can be made safe (0 right -> wrong on Litolff, 1 hidden tie/slur pair on Brahms) but it then covers 3 bars of 7154, 11 gains, not 20. The bigger part of the 21 is the fused first column; that needs the stem/chord decision (GATHER side) and is a separate lane. Clarinet 10's hidden tie loss is the bar sum closing over a missing tie (needs the tie reader, 2.4xx), so it cannot be separated by this rule.
Branch lane-2.518 pushed; sha in the message.
