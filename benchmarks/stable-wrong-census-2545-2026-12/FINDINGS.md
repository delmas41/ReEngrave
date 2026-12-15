# 2.545 -- THE STABLE WRONG: the 99 wrong things on Sean's three pages that do not change under a one-pixel crop move. A CENSUS; nothing built.

STAGED throughout. Lane agent (Opus), 2026-12-15, branch `lane-2.545` from origin/main 1faa462bd. No code under `tools/`, no flag, no gather,
no page read, no adjudicate run. Traced on 2.535's own BASE records (the records that wrote the 99: `litolff.base1` / `brahms.base1`
`.gathered.record.json`, fully adjudicated through INFER on main 7f1fdd22d, in the 2.535 worktree `out/2535/w/`), its MusicXML, and one
instrumented RE-EXPORT of the Brahms BASE record (`scripts/vtrace.py`: `_voice_split` / `_place_voices_in_time` logged; export only,
nothing written back). Print crops from the pipeline's own `render_page` at 600 dpi.

## Cause, and the process lesson
CAUSE. The 99 are not one fault, and more than half were already traced: 47 by place by earlier lanes, 10 more by the same mechanism and
reason word, 1 a possible slip in the truth. Of the 41 left, ONE group is large: 19 (all Brahms, none hidden) are bars where two players
share a staff and play DIFFERENT rhythms (one holds or rests while the other moves). The record either finds no voice convention that fits
(`adjudicate_voices` abstains `no_voice_convention_fits`) or refuses the resting player's rests as rests (`rest_stroke_into_a_head`,
`rest_outside_its_staff`), so one voice does not fill the bar, the exporter cannot place the two voices in time, and the bar is written as
ONE voice in time order: the music of two players interleaved. The convention that owns it is already recorded and was answered on this very
page (Sean 12-14, Brahms p1 bar 9: wind notes printed together are different voices). The rest of the 41 are small: 10 are dynamics and
player numbers (6 another printed mark boxed as a dynamic or a trill, 4 a dynamic printed at the barline given to the bar before), and they
are 7 of the 10 hidden unexplained items.
LESSON. "Stable" is not "one rule": a stable wrong thing is a rule deciding the same way every time, and the rules are as many as the
kinds. What the stable set does show cleanly is WHERE the hidden ones live: of the 49 stable hidden, 32 are already traced; the 10
untraced hidden ones are almost all MARKINGS (dynamics, player numbers), which no bar arithmetic can flag -- while the largest untraced
group (two players) is never hidden, because the bar does not add up. And for process: the census list the manager gave named nine lanes;
four more (2.493, 2.513, 2.524, 2.496) held places in the 99. A census row is matched against EVERY lane that traced his three pages, by
the ROADMAP's own mention of the page, not by a named list.

## Step 0: the 99, and what earlier lanes already explain
Status: P = explained by PLACE by an earlier lane (named); M = the same mechanism and reason word, checked in the record here, not on that
lane's list by place; U = unexplained (traced below); S = a possible slip in his truth (listed apart, never counted). Colour: plain/hidden =
written plain in a bar not marked; plain/red bar = plain in a red bar; blue = written as a guess.

| status | items | hidden |
|---|---|---|
| P, by place | 47 | 32 |
| M, same mechanism + reason word | 10 | 6 |
| S, possible slip in the truth | 1 | 1 |
| U, unexplained | 41 | 10 |
| all | 99 (Litolff 49, Brahms 50) | 49 |

P and M by lane: 2.512 slurs and chord ties 16 + 3 M (Oboe 8, Clarinet 10, Flute 18 hairpin arm, Violin II 18, Viola 18, Horns 49-50, Horns
62-64; Bassoon 18-21 truth slip); 2.493 ties leaving the last bar of a line 7 (Brahms Flute 14, Bassoon 14, Horn 22 x2; Litolff p2 bar 48
Flutes, Oboes, Horns); 2.495 accidentals 7; 2.519/2.520 Brahms Flute 9 5 (the bar now red; Sean *"Fix bar 9 first"*); 2.532 / 2.516 stacked
pairs and far heads 7 + 1 M; 2.532 cause 5 (Oboes 18 / 32, head ink centred on the top line, his bar a step higher) 4 -- a truth-or-print
question already with the manager; 2.524 eighth rests merged with a line or beam 2; 2.513 fermata boxed twice 1 + staccato on a low-score
dot box 3 M (`dot_role` `centred_and_offset_from_a_head`, boxes 0.27-0.56, no dot printed); 2.536 tie ends in two voices 1; 2.496 (held)
`sf` read as `f` 3 M (the `s` never boxed; on Flutes 39 the letter-neighbour reading sees ink 0.13 sp left of the f).
The 99 rows, one per item: at the end of this file.

41 unexplained >= 25: the trace went on.

## The unexplained 41, by first departure (stage, rule, reason)
| group | n | hidden | first departure (stage, rule, reason word, evidence) |
|---|---|---|---|
| G1 two players on one staff, different rhythms, written as one voice or the wrong voices | 19 | 0 | see below; all Brahms p1 bars 8-13 |
| G2 another printed mark boxed as a dynamic or a trill | 6 | 3 | GATHER wrong box class; ADJUDICATE keeps it |
| G4 an accidental not applied | 6 | 1 | three mechanisms (below) |
| G3 a dynamic printed at the barline given to the bar before | 4 | 4 | ADJUDICATE `adjudicate_dynamic`, letters assembled per bar |
| ties, other | 3 | 1 | Viola 11 (Brahms): the tie is decided only by the old box pairing (`paired`), not written, the last eighth written a quarter (2.536's cause A ground); Bassoons 23 (Litolff): `tie_pair` abstained `no_stop_head` |
| slur end one note off | 3 | 1 | Brahms Violin 8 start, Violin I 18 -> 20 end; Litolff Violin I 42 end; not traced (three singles) |

G1, by bar (the re-export's own reason words):
- Clarinet 10 (5 items): `adjudicate_voices` abstained `no_voice_convention_fits`; no two heads stand in one column, so 2.519's wind rule
  never tags the bar; written as one voice (`r/8 Bb4/2. G4/4~ G4/4.~` for his `Bb4/2.~ || r/8 G4/4~ G4/4.~`).
- Bassoon 13 (6): the upper player's three eighth rests are refused by `adjudicate_rest_is_not_a_rest` (`rest_stroke_into_a_head` x2,
  `rest_outside_its_staff` x1, detector boxes 0.85-0.89); his voice cannot fill the bar; 2.519's placer refuses
  (`the_fuller_voice_does_not_come_to_the_bar`); the record's own split is refused `event_straddles_two_streams`; one voice.
- Bassoon 12 (2): the same placer refusal; the export falls back to the record's two-voice split, which pairs notes to the wrong players
  (2.532 saw these as "onsets shifted").
- Horn 8 (5): split by the exporter's stems (`divisi_from_exporter_stems`) and placed in time, but the lower player's rests and his tied C
  are lost and the B moves into the lower voice.
- Flute 11 (1): the lower player's quarter written as an eighth in the split bar (same bar as 2.536's cause C tie).
In a musician's words: THE RULE BELIEVES a bar on one staff is one player unless both players' notes stand together, or each player's
part is complete; THE PRINT SHOWS two players reading one staff, one holding a long note or resting (his rests printed high, above the
other's notes) while the other moves. CONVENTION: OWNED. page-facts: *"Woodwinds and brass can only play one note at a time. So whenever
there are multiple notes, it has to be a different voice"* (Sean 2026-12-14, shown Brahms p1 bar 9 -- this page); *"One of the voices may
not have stems if it has rests"* (Sean, stems and voices); a single rest in a multi-voice bar is unison (Sean 2026-11-19). What is not
written down: that a player's rests stand displaced above or below the other player's notes and are still rests -- the refusal words
`rest_outside_its_staff` / `rest_stroke_into_a_head` are where that is missing. The plain question: *"When two players share a staff and one rests while the other plays, his rests are printed high, above the other player's notes, sometimes outside the staff or touching a stem. Are those always his rests?"* Sheet `G1_two_players_one_staff.png`
(1 Clarinet 10, 2 Bassoon 13).

G2 (6): the player number "1." boxed `ornamentTrill` (Brahms Oboe 13 0.61, Flute 17 0.72) or as a dynamic letter (Clarinet 15, `z` 0.59 ->
blue "unnamed dynamic"); the letters of "espr." boxed `dynamicF` (Violin I 11 -> blue unnamed dynamic); an eighth note's flag boxed `dynamicF`
0.43 (Horn 8, spelled f); the rehearsal letter A boxed `dynamicF` 0.60 (Flute 20, spelled f). THE RULE BELIEVES a box of a dynamic or trill
class is that mark unless another reader already holds its ink; THE PRINT SHOWS a player number, a word, a flag and a rehearsal letter.
CONVENTION: OWNED in part -- page-facts *"A letter counts as a word only if it makes a word we know"* and the solo-marking reading ("1.",
"2.", "Solo" are player markings, OURS on the 11-19 line); no fact says a rehearsal letter or a flag is never a dynamic, and none is needed
(it is a box-class fault, not a convention). Sheet `G2_other_mark_boxed_as_dynamic_or_trill.png` (3 Flute 17, 4 Flute 20).

G4 (6): (a) Litolff Cello & Bass 18 x3: a natural is printed before the upper B (B3) only; his bar gives the bass's B2 natural too; our
carry is same-octave (EVALUATE `apply_printed_accidental` `carried_in_bar` on B3 only, B2 `from_key_signature`). CONVENTION MISSING -- the
plain question: *"In Litolff Cello & Bass bar 18 one natural stands before the cellos' B; the basses play B an octave lower with no sign.
Does the natural hold for the basses' B too?"* (b) Oboes 21: the natural before the chord's lower B is boxed as two noteheads (F4, E5,
score 0.28, both decided notes) and written; the B stays B-flat from the key. (c) Clarinets 18: the sharp before C in a dense chord column
is never boxed. (d) Bassoons 56: a printed natural not applied, not traced further. Sheet `G3_accidental_sign_never_boxed.png` (5 Cello &
Bass 18, 6 Oboes 21).

G3 (4, all hidden): Brahms Violin I 20/21: `pp` printed across the barline -> p in bar 20, p in bar 21 (the dynamic verdict for bar 21
drops the duplicate letters and keeps one); Litolff Bassoons 18 and Timpani 18: in "p cresc. f" the f stands just before the barline and
belongs to bar 19's first note; it is written in bar 18 (on the Bassoons it replaces his p: the bar's own p is "moved out"). THE RULE
BELIEVES the letters a bar's crop holds are that bar's dynamic; THE PRINT SHOWS a dynamic at the barline that belongs to the note after
it. CONVENTION: OWNED -- page-facts *"A dynamic on a note anchors to it; between notes, to the NEXT one"*; the claim-order rule (CLAUDE §3:
dynamics are read once on the page-wide pass, never per bar) is what `adjudicate_dynamic` does not yet do. Sheet
`G4_dynamic_at_the_barline.png` (7 Brahms Violin I 20-21, 8 Litolff Timpani 18).

## Possible slips in his truth (never counted either way)
- Brahms p1 Flute 13 (item 8): a `p` is printed above the high D-flat; his bar's note says "no p printed". Sheet `S_possible_slip_flute13_p.png`.
- Already with the manager from earlier lanes and listed P above: Litolff Oboes 18 and 32 (2.532 cause 5, 4 items); Brahms Bassoon 18-21 slur (2.512).
- Cello & Bass 18 (G4a) may be a slip or a convention; it is put as the question above.

## The hidden ones alone (written plain in a bar not marked): 49 of the 99
P 32, M 6, S 1, U 10. The 10 unexplained hidden: G3 dynamic at the barline 4, G2 player number / mark as dynamic or trill 3 (Oboe 13, Flute 17,
Flute 20), G4 1 (Clarinets 18 C sharp), tie 1 (Bassoons 23), slur end 1 (Violin I 42). G1 (two players) has NONE hidden: every one sits in
a red bar or is blue. 7 of the 10 unexplained hidden are markings, not notes.

## Groups ranked by size, and the top five
| rank | group | n (hidden) | rule that owns the value | stage that would fix it | lane that carries it |
|---|---|---|---|---|---|
| 1 | G1 two players, different rhythms | 19 (0) | page-facts wind/brass voices (Sean 12-14, this page's bar 9); stems and voices (rests need no stem); one rest in a multi-voice bar is unison | ADJUDICATE: `adjudicate_voices` (a player's line of time with his own rests) and `adjudicate_rest_is_not_a_rest` (a displaced rest is a rest); EXPORT placer then has two full voices | NONE carries it. 2.519 (landed) owns the wind split but needs both voices placeable; 2.544 (claimed) is the voice placing reading TIES; 2.531 (held) is whole vs half rests, not displaced eighth rests |
| 2 | G2 another mark boxed as dynamic / trill | 6 (3) | page-facts: a letter is a word only if it makes a word we know; solo markings "1." (ours) | ADJUDICATE `dynamic_is_not_a_dynamic` / the trill's verdict: a box whose ink the word reader or a flag holds is not a dynamic (claim order: words are claimed first) | none |
| 3 | G4 accidental not applied | 6 (1) | page-facts: an accidental belongs to its note; the octave question is MISSING (above) | GATHER (sign never boxed / boxed as heads) and EVALUATE carry (octave) | 2.495 stopped at the trace (same mechanism, its 17 only); none open |
| 4 | G3 dynamic at the barline | 4 (4) | page-facts: a dynamic between notes anchors to the NEXT one; CLAUDE §3 claim order (page-wide, never per bar) | ADJUDICATE `adjudicate_dynamic`: assemble letters page-wide, then bind to the next note | none; 2.496 (built OFF, held) reads a marking down the orchestra, not across the barline |
| 5 | ties, other / slur ends | 3 each | page-facts: a tie joins two adjacent same-pitch notes; an arc across a break is one arc | ADJUDICATE `tie_pair` / page arc binder | 2.544 (claimed, ties into voices); 2.536 step 2 (OFF) |
Hidden-weighted, the order is G3 (4 of 4 hidden) and G2 (3) ahead of G1 (0): the user can find every G1 bar by its red mark; he cannot find G3.

## Built / never / controls / measure
Nothing built, no flag. The census's own control: the assignment script asserts all 99 rows carry exactly one status, and the stable /
hidden totals reproduce 2.535's (99; Litolff 49, Brahms 50; hidden 49). The re-export trace (`vtrace.py`) wrote no file and changed no
code; its BASE export is the one 2.535 scored.

## Not run
No gather, no page read, no adjudicate run, no fast tier, no `staged.check` (no code changed). Not traced: Bassoons 56 natural, the three
slur ends, Horn 8's exact loss inside the placer. G1's sub-counts rest on one record (2.535 BASE); not checked on the 12-13 night record.
Tiles to Sean: none sent (the lane may not contact him); two plain questions are written above (G1 displaced rests, G4a octave).

## The 99 rows
| # | plate | where | kind | truth | wrote | colour | status | lane / group |
|---|---|---|---|---|---|---|---|---|
| 1 | bra p1 | Flute bar 9 | pitch | B5 | a rest | plain/red bar | P | 2.519/2.520 |
| 2 | bra p1 | Flute bar 9 | rest | 0.5 | 1.0 | plain/red bar | P | 2.519/2.520 |
| 3 | bra p1 | Flute bar 9 | extra | none | Ab6 | plain/red bar | P | 2.519/2.520 |
| 4 | bra p1 | Flute bar 9 | extra | none | B5 | plain/red bar | P | 2.519/2.520 |
| 5 | bra p1 | Flute bar 9 | extra | none | rest | plain/red bar | P | 2.519/2.520 |
| 6 | bra p1 | Flute bar 11 | tie | tied | not tied | plain/red bar | P | 2.536 |
| 7 | bra p1 | Flute bar 11 | value | 1 | 0.5 | plain/red bar | U | G1 two players |
| 8 | bra p1 | Flute bar 13 | mark:dynamic | none | p | plain/hidden | S | slip |
| 9 | bra p1 | Flute bar 14 | tie | tied | not tied | plain/hidden | P | 2.493 |
| 10 | bra p1 | Oboe bar 8 | slur | none | slur bar 8 beat 0 -> bar 8 beat 2.5 | plain/hidden | P | 2.512 |
| 11 | bra p1 | Oboe bar 8 | slur | slur bar 8 beat 0 -> bar 8 beat 4 | slur bar 8 beat 0 -> bar 8 beat 1.5 | plain/hidden | P | 2.512 |
| 12 | bra p1 | Oboe bar 8 | slur | none | slur bar 8 beat 2.5 -> bar 8 beat 4 | plain/hidden | P | 2.512 |
| 13 | bra p1 | Oboe bar 13 | mark:trill | none | tr | plain/hidden | U | G2 other mark as dynamic/trill |
| 14 | bra p1 | Clarinet bar 10 | pitch | Bb4 | a rest | plain/red bar | U | G1 two players |
| 15 | bra p1 | Clarinet bar 10 | pitch | G4 | Bb4 | plain/red bar | U | G1 two players |
| 16 | bra p1 | Clarinet bar 10 | value | 1 | 3 | plain/red bar | U | G1 two players |
| 17 | bra p1 | Clarinet bar 10 | extra | none | G4 | plain/red bar | U | G1 two players |
| 18 | bra p1 | Clarinet bar 10 | slur | none | slur bar 10 beat 3.5 -> bar 11 beat 0 | plain/red bar | P | 2.512 |
| 19 | bra p1 | Clarinet bar 10 | extra | none | G4 | plain/red bar | U | G1 two players |
| 20 | bra p1 | Bassoon bar 12 | pitch | Ab3 | F3 | blue | U | G1 two players |
| 21 | bra p1 | Bassoon bar 12 | pitch | Bb3 | B3 | blue | U | G1 two players |
| 22 | bra p1 | Bassoon bar 13 | pitch | Db4 | a rest | plain/red bar | U | G1 two players |
| 23 | bra p1 | Bassoon bar 13 | tie | not tied | tied | plain/red bar | U | G1 two players |
| 24 | bra p1 | Bassoon bar 13 | value | 0.5 | 1 | plain/red bar | U | G1 two players |
| 25 | bra p1 | Bassoon bar 13 | extra | none | Db4 | plain/red bar | U | G1 two players |
| 26 | bra p1 | Bassoon bar 13 | extra | none | E3 | plain/red bar | U | G1 two players |
| 27 | bra p1 | Bassoon bar 13 | extra | none | E4 | plain/red bar | U | G1 two players |
| 28 | bra p1 | Bassoon bar 14 | tie | tied | not tied | plain/hidden | P | 2.493 |
| 29 | bra p1 | Horn bar 8 | mark:dynamic | none | f | plain/red bar | U | G2 other mark as dynamic/trill |
| 30 | bra p1 | Horn bar 8 | extra | none | rest | blue | U | G1 two players |
| 31 | bra p1 | Horn bar 8 | rest | 1.0 | 0.5 | blue | U | G1 two players |
| 32 | bra p1 | Horn bar 8 | extra | none | rest | blue | U | G1 two players |
| 33 | bra p1 | Horn bar 8 | tie | not tied | tied | blue | U | G1 two players |
| 34 | bra p1 | Horn bar 8 | extra | none | C5 | blue | U | G1 two players |
| 35 | bra p1 | Violin bar 8 | slur | slur bar 8 beat 0.25 -> bar 8 beat 1.25 | slur bar 8 beat 0 -> bar 8 beat 1.25 | plain/red bar | U | slur end |
| 36 | bra p1 | Violin bar 11 | mark:dynamic | none | an unnamed dynamic | blue | U | G2 other mark as dynamic/trill |
| 37 | bra p1 | Viola bar 11 | tie | tied | not tied | plain/red bar | U | other tie |
| 38 | bra p1 | Viola bar 11 | value | 0.5 | 1 | plain/red bar | U | other tie |
| 39 | bra p1 | Flute bar 17 | mark:trill | none | tr | plain/hidden | U | G2 other mark as dynamic/trill |
| 40 | bra p1 | Flute bar 18 | slur | none | slur bar 18 beat 1.5 -> bar 18 beat 2 | plain/hidden | P | 2.512 |
| 41 | bra p1 | Flute bar 20 | mark:dynamic | none | f | plain/hidden | U | G2 other mark as dynamic/trill |
| 42 | bra p1 | Clarinet bar 15 | mark:dynamic | none | an unnamed dynamic | blue | U | G2 other mark as dynamic/trill |
| 43 | bra p1 | Bassoon bar 18 | slur | slur bar 18 beat 2.5 -> bar 20 beat 2.5 | slur bar 18 beat 2.5 -> bar 21 beat 0 | plain/hidden | P | 2.512 slip |
| 44 | bra p1 | Horn bar 22 | tie | tied | not tied | plain/hidden | P | 2.493 |
| 45 | bra p1 | Horn bar 22 | tie | tied | not tied | plain/hidden | P | 2.493 |
| 46 | bra p1 | Violin bar 18 | slur | slur bar 18 beat 2.5 -> bar 20 beat 2.5 | slur bar 18 beat 2.5 -> bar 20 beat 2 | plain/red bar | U | slur end |
| 47 | bra p1 | Violin bar 20 | mark:dynamic | none | p | plain/hidden | U | G3 dynamic at the barline |
| 48 | bra p1 | Violin bar 21 | mark:dynamic | pp | p | plain/hidden | U | G3 dynamic at the barline |
| 49 | bra p1 | Violin bar 18 | slur | none | slur bar 18 beat 1 -> bar 18 beat 1.5 | plain/hidden | P | 2.512 |
| 50 | bra p1 | Viola bar 18 | slur | slur bar 18 beat 1 -> bar 18 beat 2 | slur bar 18 beat 1 -> bar 18 beat 1.5 | plain/hidden | P | 2.512 |
| 51 | lit p2 | Oboes bar 18 | rest | a rest | D5+G5 | plain/red bar | P | 2.524 |
| 52 | lit p2 | Oboes bar 18 | pitch | G5 | F5 | plain/red bar | P | 2.532 c5 slip |
| 53 | lit p2 | Oboes bar 21 | pitch | B4 | Bb4 | plain/red bar | U | G4 accidental not applied |
| 54 | lit p2 | Oboes bar 22 | rest | a rest | Ab5 | plain/red bar | P | 2.524 |
| 55 | lit p2 | Oboes bar 32 | pitch | G5 | F5 | plain/hidden | P | 2.532 c5 slip |
| 56 | lit p2 | Oboes bar 32 | pitch | G5 | F5 | plain/hidden | P | 2.532 c5 slip |
| 57 | lit p2 | Oboes bar 32 | pitch | G5 | F5 | plain/hidden | P | 2.532 c5 slip |
| 58 | lit p2 | Clarinets bar 18 | pitch | A3 | E4 | plain/hidden | P | 2.532 2b |
| 59 | lit p2 | Clarinets bar 18 | pitch | C#4 | C4 | plain/hidden | U | G4 accidental not applied |
| 60 | lit p2 | Bassoons bar 18 | mark:dynamic | p | f | plain/hidden | U | G3 dynamic at the barline |
| 61 | lit p2 | Bassoons bar 23 | tie | tied | not tied | plain/hidden | U | other tie |
| 62 | lit p2 | Horns bar 19 | mark:staccato | none | staccato | plain/hidden | M | 2.513 |
| 63 | lit p2 | Timpani bar 18 | mark:dynamic | none | f | plain/hidden | U | G3 dynamic at the barline |
| 64 | lit p2 | Timpani bar 21 | mark:fermata | none | fermata | plain/hidden | P | 2.513 |
| 65 | lit p2 | Violin II bar 21 | pitch | B4 | Bb4 | plain/hidden | P | 2.495 |
| 66 | lit p2 | Cello & Bass bar 18 | pitch | B2 | Bb2 | blue | U | G4 accidental not applied |
| 67 | lit p2 | Cello & Bass bar 18 | pitch | B2 | Bb2 | blue | U | G4 accidental not applied |
| 68 | lit p2 | Cello & Bass bar 18 | pitch | B2 | Bb2 | blue | U | G4 accidental not applied |
| 69 | lit p2 | Flutes bar 39 | mark:dynamic | sf | f | plain/hidden | M | 2.496 (held) |
| 70 | lit p2 | Flutes bar 42 | mark:dynamic | sf | f | plain/hidden | M | 2.496 (held) |
| 71 | lit p2 | Flutes bar 48 | pitch | D6 | C6 | blue | M | 2.532 2b |
| 72 | lit p2 | Flutes bar 48 | tie | tied | not tied | plain/hidden | P | 2.493 |
| 73 | lit p2 | Oboes bar 48 | tie | tied | not tied | blue | P | 2.493 |
| 74 | lit p2 | Clarinets bar 48 | pitch | G4 | A4 | plain/hidden | P | 2.532/2.516 |
| 75 | lit p2 | Clarinets bar 48 | tie | tied | not tied | plain/hidden | P | 2.516 |
| 76 | lit p2 | Bassoons bar 39 | mark:dynamic | sf | f | plain/hidden | M | 2.496 (held) |
| 77 | lit p2 | Horns bar 48 | tie | tied | not tied | plain/red bar | P | 2.493 |
| 78 | lit p2 | Violin I bar 42 | slur | slur bar 42 beat 0 -> bar 42 beat 0.5 | slur bar 42 beat 0 -> bar 42 beat 1 | plain/hidden | U | slur end |
| 79 | lit p2 | Viola bar 48 | pitch | F3 | G3 | plain/hidden | P | 2.532/2.516 |
| 80 | lit p3 | Flutes bar 49 | tie | tied | not tied | blue | M | 2.512 |
| 81 | lit p3 | Flutes bar 54 | mark:staccato | none | staccato | plain/hidden | M | 2.513 |
| 82 | lit p3 | Flutes bar 55 | extra | none | D6 | blue | P | 2.532 2b |
| 83 | lit p3 | Oboes bar 50 | tie | tied | not tied | blue | M | 2.512 |
| 84 | lit p3 | Clarinets bar 50 | pitch | G4 | A4 | plain/red bar | P | 2.532/2.516 |
| 85 | lit p3 | Clarinets bar 52 | tie | tied | not tied | plain/red bar | M | 2.512 |
| 86 | lit p3 | Bassoons bar 50 | pitch | D3 | Eb3 | plain/red bar | P | 2.532/2.516 |
| 87 | lit p3 | Bassoons bar 54 | pitch | A3 | Ab3 | plain/hidden | P | 2.495 |
| 88 | lit p3 | Bassoons bar 55 | pitch | A3 | Ab3 | plain/hidden | P | 2.495 |
| 89 | lit p3 | Bassoons bar 56 | pitch | A3 | Ab3 | blue | U | G4 accidental not applied |
| 90 | lit p3 | Horns bar 49 | slur | none | slur bar 49 beat 0 -> bar 50 beat 0 | plain/hidden | P | 2.512 |
| 91 | lit p3 | Horns bar 49 | tie | tied | not tied | plain/hidden | P | 2.512 |
| 92 | lit p3 | Horns bar 50 | slur | none | slur bar 50 beat 0 -> bar 51 beat 0 | plain/hidden | P | 2.512 |
| 93 | lit p3 | Horns bar 62 | tie | tied | not tied | plain/hidden | P | 2.512 |
| 94 | lit p3 | Horns bar 64 | tie | tied | not tied | plain/hidden | P | 2.512 |
| 95 | lit p3 | Violin I bar 50 | pitch | B4 | Bb4 | plain/hidden | P | 2.495 |
| 96 | lit p3 | Violin II bar 49 | pitch | B4 | Bb4 | plain/hidden | P | 2.495 |
| 97 | lit p3 | Viola bar 52 | pitch | Gb3 | G3 | plain/hidden | P | 2.495 |
| 98 | lit p3 | Viola bar 54 | pitch | Gb3 | G3 | plain/hidden | P | 2.495 |
| 99 | lit p3 | Violin I bar 75 | mark:staccato | none | staccato | plain/hidden | M | 2.513 |
