# Bar truth from Sean's answers (ROADMAP 2.448, 2026-12-12)

**Cause and process lesson.** The only full truth was one Brahms page Sean boxed mark by mark; Litolff progress was
measured by the pipeline's own counts. Box-labelling needs Sean at the computer; answering side-by-side bar tiles does
not. So truth now comes from his answers on bars (what the bar HOLDS: pitches, values, rests), not from boxes.

## Step 1 -- everything Sean has labelled, in one store

`python3 -m tools.omr.hand_truth.truth_store` writes `data/hand-truth/TRUTH-STORE.json` (generated, `--check`).
Keyed by place; a cell is truth for a kind only where his recorded passes swept that kind
(`completeness.families_covered`, conservative). Counts (staff-bars = one bar on one staff), 2026-12-12:

| publisher | every mark judged | some kinds swept | labelled, not swept | single marks answered |
|---|---|---|---|---|
| Breitkopf (Brahms 317803) | 104 (pdf 0) | 55 heads/rests/acc/dots/slurs/ties/hairpins/clefs (pdf 1-3); 11 hollow heads | 10 | 369 |
| Litolff 984073 (Beethoven 5) | 0 | 25 rests+accidentals; 10 hollow heads | 73 (both Litolff eds.) | 448 |
| Litolff 575951 (hi-res Beethoven 5) | 0 | 53 rests+accidentals+hollow heads | | 0 |
| Simrock (Dvorak 405834) | 0 | 109 heads/rests/acc/dots/slurs/ties/dynamics/hairpins/clefs; 24 rests/acc/hollow | 1 | 0 |

No source anywhere says the VALUE or PITCH of a note except the single answered marks (values) -- box truth has
no stems/beams/flags swept outside Brahms p0. 1,536 answered tiles name no page (older galleries) and cannot be placed.

## Step 2 -- Litolff 984073 pdf page 2 (bars 17-48), bar by bar

**Page and why:** pdf 2 is on the held-out list (Sean 2026-10-08) and is the one Litolff page production's weights
never trained on (`INVENTORY.json` held_out_pages_seen_by_production lists only Brahms pdf 1 and Litolff pdf 3).
2 systems x 11 staves x (17 + 15) bars = 352 staff-bars.

**Our reading:** the 20261210-night GATHER re-adjudicated and exported on main f32931ac9 (no flags set),
`read_page.py` (65 s, page 1 loaded for meter/key, never counted). Of 352 staff-bars we write 113 as one whole-bar
rest, 23 red, 57 with a blue mark, 4 nothing written.

**Tiles:** `tiles.py` -> `out/print/2448-bar-truth/litolff-p2/` (29 sheets; `key.json` maps each number to its
place). Left: the printed bar with its staff's clef and key from the system start; nothing of ours drawn. Right:
our written bar engraved by Verovio, blue/red as the product writes them, plus one plain line.

### Filled before sending (Sean 2026-12-12, relayed: *"its function is to try to fill out as much as it can on its own before sending things to me"*)

The sheets first sent (pipeline-only, sheets 1 and 25) are REPLACED: every tile's right side is now MY best complete
reading (`filled/litolff-p2.txt`, format in its header), drawn by `tiles.py --filled`; black = an event the program
wrote at that onset, orange = one I added or changed (`fill.py provenance`, matched by onset + pitches + written
value, never by box). Each bar was read off a crop with tick marks at its OWN local staff lines (scratch
`zoom2.py`), checked against the key, the 2/4 bar (`bar_sum_problems` refuses a bar that does not add up), the
harmony of the other staves (transposing B-flat clarinets / E-flat horns) and the sequences (Vl I 34-37 is the same
two bars a step higher, which is how bar 36 reads D, not the program's E-flat).

| | count |
|---|---|
| staff-bars | 352 (232 with music, 120 whole-bar rests in my reading; the program had 113) |
| events the program wrote that I kept | 594 |
| events I added or changed | 58, in 42 bars |
| bars left with a question for Sean | 5 (Cl 33, Vla 33, Fl 48, Cl 48, Vla 48), each with its two choices |
| red / nothing-written bars left | 0 (the program had 23 red + 4 nothing written) |

What I found the program missing, by kind (my reading; Sean's answers decide): notes dropped at the start of a beamed
group after an eighth rest (Fl/Ob/Cl 18, 22, 32 -- the rest then counted wrong); the last eighth of a four-eighth
group (Vl I 35, Vl II 35, Vla 38 with its natural); a half note tied across the bar (Fag 24, Vl I 27, Fl 44); seconds
(Hn 48 D+E); B-natural vs B-flat under a dominant chord (Fag 48 B+D, not C; Vl II 21); and one notation the program
has no reading for: **half notes with one slash on the stem** (Vl II 45-47, Vla 45-48; repeated eighths) -- the
program read the slash as a filled head or a voice.

**My additions' accuracy is measured only after Sean answers** (`score.py`, step 3).

### Recording answers and scoring (built before his answers; no number here is a result)

`answers.py add` records each answer verbatim with the question it answered (`answers/litolff-p2.jsonl`);
`answers.py build` writes the answered bars, by place, to `data/hand-truth/bars/imslp984073/2.json`, which the
truth store's `bar` source reads. `score.py` scores the program's export (and my filled reading, and my additions)
against those bars only, WRONG first. **Control (it can fail):** with a stand-in truth equal to my reading, mine
scores 0 wrong and the program's export does not; turning one bar of the stand-in into the program's reading (Vl I
36 E-flat) moves exactly one pitch from my column to its column and one of my 58 additions to wrong. The stand-in
truth is a control only, kept in scratch, never in `data/`.

### First answers (Sean 2026-12-12, sheet 1 of the FIRST, program-only version, commit 465836a6a)

He answered tiles 1-10 of the first sheet 1 (numbering kept in `key-v1-465836a6a.json`; answers are stored by
place, so the version does not matter to the truth). 9 bars are truth; tile 4 (Flutes 21, "missing the note you have
grayed in") is held until he confirms OUR reading of his words: the grey head (the product's blue G6, drawn grey by
the sheet's colour reduction) is printed and belongs. Two process lessons from his answers:
- **Ties across a barline were not drawn** on any tile (Verovio draws no tie with one end; tiles 6/7). Fixed: a tie
  into or out of the bar is drawn to a hidden note in a short bar beside it (`fill.score_xml`).
- **The sheet's colour reduction turned blue into grey** on the first version; the palette now keeps orange and
  blue (`answers`/tiles commit). A colour the question depends on is checked on the reduced file.
- A unison of two voices on one head is one note (tiles 3, 5 "correct"): the scorer counts it once.

### Second answers (tiles 11-26, 34-40) and round 2

23 more bars are truth (32 in all). His corrections were mostly about what my reading LEFT OUT rather than got
wrong: the voices (two players in unison drawn with stems both ways; one player resting drawn as a whole rest
hanging below the staff), dynamics (p, f, ff, cresc.) and fermatas. One pitch fix: Cl 18 is A3+C#4 (I had a third
higher), and one missing note: Cl 19 is F+A. **Process lesson:** a pre-fill that has only notes and rests still
makes him dictate everything else; the reading now carries voices, dynamics, words and fermatas
(`{marks}` in `filled/`, drawn on the tile), started from the program's own marks (fff->ff and unread 'dyn.' filled
from the same staff's neighbours, labelled mine) and the bar-wide rules his answers showed (bar 21 fermata over the
rest, bar 24 over the half, ff in bar 22, a dynamic under the first NOTE when the bar opens with a rest).
Round 2 (`sheets-round2/`) holds only the bars he has not answered; tile numbers are unchanged. The Fag 18-24 crops
were unreadable (a clef/key claim on that staff ran across the system); the header strip is now capped at 12 staff
spaces inside the first bar.

### Round 2, tiles 4-91 (92 bars truth)

59 more bars, 47 of them "correct" as sent. The rest were marks, plus a few ties and slurs: cresc. in bar 18
on every staff (Tr, Timp, Vl I, Vla were missing it; Timp 18 had a wrong f), the bassoon a2 tie into bar 24 below
as well as above, arcs between bars in Vl I 17-18 and Vl II 16-17 (my reading draws no slurs yet), and NO
natural on a note tied over the barline (Vl II 28/32: "it would be carried over from the tie"). Rendering now
draws ties into and out of each voice separately (above for voice 1, below for voice 2) and prints no accidental
on a tied-in note. **Open (Sean):** Vl I 21 is a quadruple stop printed with three black heads (quarter) under a
hollow G (half), one chord. It is recorded as printed; how to encode it is his question.

## First score: Litolff p2, 350 of 352 bars judged (2026-12-12)

Sean answered every bar of the page across two rounds of sheets (tiles 174 Vl I 35 and 251 Cl 17 are held: 174 for a
wider crop he has been sent, 251 because its right side did not draw). Truth: `data/hand-truth/bars/imslp984073/2.json`
(350 bars; marks judged on every bar except the 9 answered from the first sheets, which showed none).

**The program's reading** is STAGED ADJUDICATE..EXPORT re-run at f3fdac9f0 (main this morning) on the 20261210-night
GATHER (`read_page.py`; 2.444 and 2.446, landed since, change GATHER and are not in it). Command:
`PYTHONPATH=. python3 benchmarks/bar-truth-2026-12/score.py --sheet-dir out/print/2448-bar-truth/litolff-p2 --read <read dir> --filled benchmarks/bar-truth-2026-12/filled/litolff-p2.txt`
(counts in `score-litolff-p2.json`). Of the notes on the page the program wrote 456 pitches right, 38 wrong and left
33 unread; values 487 right / 5 wrong / 33 unread; rests 230 / 3 / 5; 9 notes or rests the page does not have; ties
45 / 6 / 20; tremolo slashes 0 / 0 / 14; dynamics 74 / 11 / 9; cresc. words 7 / 0 / 12; fermatas 15 / 1 / 6.
~~slurs and staccato are not written at all~~ -- **withdrawn 2026-12-12: a scorer fault** (`fill.program_marks` never
read `<slur>` or `<staccato>`; the manager caught it). Re-scored below ("The scorer reads every mark"). Where the
wrong ones are:
- **The opening rest of a bar read as a note** (bar 18 Fl/Ob/Cl): the eighth rest is missed and every pitch after it
  slides one place, so one miss costs three or four wrong pitches.
- **Naturals and sharps not carried** (Vc 18 B natural x3, Vl I 39 E natural x2, Vl II 21 B natural, Cl 21 C#,
  Vl II 20 F# written E#).
- **The page's last bar** (bar 48: Fl, Ob, Cl, Hn, Fag, Vla all wrong) and the bars just before it, where the
  chords are close and at the system's right edge.
- **A2 unisons written as extra notes** (Fag/Cl/Hn/Ob 21-22) and **dynamics one step off** (fff for ff, f for sf).

**My filled reading** (the pre-fill on the tiles): pitch 519 / 7 / 1, values 523 / 3 / 1, rests 233 / 1 / 4, ties
70 / 0 / 1, dynamics 77 / 8 / 9. Of the 57 notes and rests I added or changed, 54 were right and 3 wrong (Cl 18's
two chords a third high, Vc 18's lower voice). Of the 342 bars answered on the filled sheets, 290 were exactly as sent (notes and marks) and 315 had
the notes exactly as sent; most of his corrections were marks.
**Process lesson:** the program's wrong pitches come in runs from ONE upstream miss (a rest, an accidental in force,
the edge of the system) -- score by place, and read the first wrong mark in a bar before the rest. **Open:** the
quadruple stop in Vl I 21 (three black heads under a hollow G on one stem) is scored as written here; how to encode
it is Sean's question.

Tiles 174 and 251 answered later the same day (Vl I 35 B-flat x3 D, no sign before the first note; Cl 17 a whole
rest): all 352 bars of the page are Sean's truth. The score above was run on 350; rerun `score.py` for the 352.

## What a filled reading must carry (from Sean's answers on Litolff p2) -- the checklist for the next pages

Sean (2026-12-12): *"I like this process, but I do think that I would prefer no more than four sheets at a time"*:
sheets now go in batches of four (`tiles.py --batch`, default 4). Before a page is sent, its filled reading carries:
- **Every rest at its onset**, the opening eighth rest above all (bar 18's missing rest cost three wrong pitches each).
- **Two players on one staff**: both playing one pitch = a2 unison, two voices `X || X` (stems both ways, ties above
  and below); one resting = `X || R` (the whole rest hangs below the staff); a chord on one stem = both players.
- **A string staff that divides** ("Basso" in Vc/Cb 18: cello above, bass below) = two voices.
- **Accidentals in force**: a natural or sharp printed earlier in the bar holds for the bar; a note tied over the
  barline carries its accidental with no sign printed; a courtesy accidental is noted.
- **Marks**: every dynamic (sf is not f; ff is not fff), cresc./dim. words (on EVERY staff of the bar), fermatas
  (over a rest too), "Basso"/"a2"-type words, slurs and staccato dots, ties into and out of the bar.
- **Clef changes** at their printed place (Fag tenor clef at the END of bar 35, bass clef again at the end of 37).
- The program's draft of a page (`tiles.py --draft FILE`) is the starting point; it is never truth.

**Score on all 352 bars, with Sean's string-chord ruling** (2026-12-12, DECISIONS at 427a079cc: a string chord
with mixed printed lengths is read as printed and written as one chord of its longest note). The scorer now counts
a shorter note on a string staff right when it is written at the chord's longest printed length (Vl I 21's three
quarter heads written as halves); on every other staff mixed lengths stay separate voices and are scored as such.
Program: pitch 458 right / 39 wrong / 34 unread; value 493 / 2 / 34 (was 5 wrong: the three were Vl I 21); rest
231 / 3 / 5; marks unchanged. My filled reading: pitch 523 / 7 / 1; value 530 / 0 / 1; my additions 56 right, 3 wrong.

## Litolff page 3 (bars 49-82): all 320 staff-bars are Sean's truth (2026-12-12)

Seven batches of at most four sheets (Sean 12-12: long voice answers get lost). Of 320 tiles sent filled, Sean
changed the notes of 2 (bassoons and viola bar 77: an E-natural printed against the key) and one tie (horns bar 62
tied into 63, settled on a larger crop). Marks he corrected: the bassoons' slurs in bars 67-82 are two, one per
player, above and below; violin I bar 64 lies under a slur from bar 63. The rest of his notes were faults of our
DRAWING, each fixed in `fill.py`/`tiles.py` and the sheets rebuilt with numbering unchanged: decrescendo hairpins
drawn as crescendo; arcs forced above (now opposite the stems, Sean's question answered: yes); a tie into a bar
drawn on the wrong side; a page's and a system's first bar not taking their ties in from the bar before (the
system one looked up the staff by NUMBER, and the second system has fewer staves -- same fault on Brahms p1); a
lone whole rest of one player drawn low (now at the fourth line where the other player leaves room); rest bars cut
off at the right (the drawn bar had no meter, so Verovio sized it too narrow).

`score.py` on page 3 (program read at 7df763208, context pages 2-3) -- the program's export: pitch 332 right / 42
wrong / 16 unread; value 367/2/16; tie 38/12/21; extra 10; slashes 0/0/18. (~~dynamics 23/1/0; slurs 0/0/82~~:
withdrawn, a scorer fault -- see the next section.)
**The rest line (32 right / 122 wrong) is an artifact of how we ran it, not a program fault on a movement**: the
run starts at page 2, which prints no meter, so the export carries no `<time>` at all on page 3 and writes each
whole-bar rest as four quarters in a 2/4 bar. A whole-movement run sees the meter on page 1; re-read page 3 with
context from page 1 before using its rest count. My filled reading scores 0 wrong only because the truth is my
reading with Sean's corrections applied -- the fair measure is the line above (2 notes, 1 tie, the bassoon slurs).

## The scorer reads every mark -- the "0 slurs" was ours, not the program's (2026-12-12)

The manager found that `fill.program_marks` read only dynamics, cresc./dim. words and fermatas from the program's
file, so every slur and staccato the program wrote counted as unread (Sean had asked whether we had slurs and lost
them: we had them -- p3's file holds 47 slur starts, 47 stops, 21 staccatos). `score.py` now reads every mark the
truth can name, one spelling for the truth, the program and my reading (`canon`): each `<slur>` start/stop (one per
slur number and onset, not one per chord note), a slur open over a whole bar = `slur-through` (followed bar to bar
through the part), one staccato per event, wedges (hairpins), printed words, clef changes. Matching decisions:
- `slur2-x` (both players on one stem, a slur each: Sean, p3 tiles 114-120) counts as TWO slurs: a file with one
  slur there scores one right and one unread.
- p2's `arc-to-next` / `arc-from-prev` are a slur leaving / entering the bar.
- The program's own red UNREAD words are not printed words: an "arc: tie or slur unread" / "slur to unread note"
  stands against a truth slur as UNREAD (never wrong; a leftover one may be a tie, scored with the events, and counts
  nowhere); the blue "dyn." (a dynamic seen, not named) stands against a truth dynamic as unread, and is wrong where
  the truth has none. The red "unread note", "meter?" and tie notes are scored with the events.
- Clef changes are scored only where the page's truth records them as marks (p3 yes; p2's answers predate clef
  marks -- its tenor clefs are in the notes of tiles 144 and 323).

Corrected marks, the program's export (right / wrong / unread):

| page | slur | staccato | dynamic | word | fermata | hairpin |
|---|---|---|---|---|---|---|
| Litolff p2 (352 bars) | 14 / 0 / 1 | 10 / 5 / 0 | 74 / 11 / 9 | 7 / 0 / 9 | 15 / 1 / 6 | 0 / 0 / 0 |
| Litolff p3 (320 bars) | 66 / 17 / 32 | 0 / 2 / 0 | 23 / 3 / 0 | 1 / 0 / 1 | 0 / 0 / 0 | 0 / 0 / 1 |

p2's marks are judged only on the sheets after the first ones (where marks were shown), so its slur count is 15, not
all of the page's. Most of p3's 17 wrong slurs are TIES the program wrote as slurs: an arc over held notes of one
pitch (horns 62-64, clarinets 50-55, oboes and horns 49-51). Of the 32 unread: strings 19 (Vl I 9, Vl II 6, Va 4),
bassoons 8 (on the double slurs of bars 67-82), flutes 5. My filled reading on p2 drew no slurs or staccato (15 and 10 unread) -- the
first sheets showed none; p3's reading scores clean only because it IS the truth with Sean's corrections applied.

**Sean 2026-12-12 (Brahms p1 tile 34), a page fact for the word readers:** *"Pizz can only belong to strings - never a
timp. Those markings were being written above the staff they correspond to."* -- pizz./arco name only a string
staff, and are printed ABOVE the staff they belong to (so a pizz. just below the timpani is the violins'). Not yet
in `docs/page-facts.md` (this lane does not land; the manager to carry it).


**Timpani tremolo with dots (Sean, 2026-12-12, Brahms p1 bar 21, tile 85).** One slash through the stem of a dotted half and six small staccato dots above the one note: a measured tremolo played as six short, bouncing eighths. The truth writes it `G2/2.*` with `staccato@0`; the six dots live in the answer's note, since the grammar holds one staccato per onset.

## Order from here (Sean 2026-12-17)

State: 2,197 bars are Sean's truth -- Litolff pages 2, 3, 4, 6, 8, 9 (1,995) and Brahms page 1 (202). Page 9 scored:
the program's export 24 pitches wrong and 24 unread of 455; my filled reading 0 wrong after his answers.
Asked whether to keep on Litolff (11, 16 filled) or move to the seven filled Brahms pages, Sean: *"Switch to Brahms after
page 10"*. Litolff 11 and 16 are set aside (filled, sheets built, not sent); Brahms 4, 5, 8, 12, 14, 19, 25 follow page 10.
Why: Breitkopf shatters where Litolff merges, so a fix is checked on both; 202 Brahms bars against ~2,000 Litolff could
not show a Brahms regression.
Litolff page 10 complete (319 of 319, 2026-12-17): the program's export 85 pitches wrong and 65 unread of 640, slurs 30
wrong of 42; my filled reading 0 wrong after his answers (my additions 143 right, 0 wrong). Litolff truth: 7 pages, 2,314 bars.

## 2026-12-21 -- carried to the full-size Litolff (imslp575951), awaiting Sean's look (ROADMAP 2.606 step 3)

Sean 2026-12-20, "Yes, carry them". `carry.py` carried pocket pages 2,3,4,6,8,9,10 (2,314 bars) to full-size pdf pages
1,2,3,5,7,8,9 by the place map, matched against the full-size whole-movement read
(`library/_shared-records/beethoven5-litolff-fullsize-mvt1-whole-20261220.record.json`, main 789e8d0fd; its cells and
staves pulled out once by streaming, 15 MB peak). Written to `data/hand-truth/bars/imslp575951/`; NOT yet truth until
Sean has seen the sheets in `out/print/2448-bar-truth/carry-fullsize/`.

- Five pages carry with every bar on one full-size cell of the same index, same systems/staves/bars per system; worst
  edge 0.63 staff space.
- Two pages, where the full-size READ cut the bars differently from the print (looked at on the print; Sean's bars are
  right): full p7 system 0 -- the barline between bars 218 and 219 is printed and the read missed it (21 bars for 22);
  full p8 system 1 -- the read put a barline after the first chord of the Adagio bar 268 (13 bars for 12). Carried with
  `--read-disagrees 8,9`: every bar keeps the print's order (Sean's cell index); 218, 219 and 268 take the place map's
  box; every disagreement is written in the file (`read_disagrees`).
- First try took bar 268's box from the read's cell (it held most of the bar) and left the opening chord outside every
  box; the sheet showed it. A match now also needs both edges within a staff space of the mapped bar (the clean pages'
  worst is 0.63).
- Sean's three p4 corrections are in (full p3): Bassoon 89 Cb, Violins/Viola 106 Eb, Horn 94 D tied.
- Not carried: his judged tiles and the labelled pages.

## 2026-12-26 -- two Flute slips on Litolff page 4 / full-size page 3, corrected by Sean

Sean, shown the Flute staff of the full-size print page 3 with both heads boxed
(`out/print/2673-r9/flute_p3_bars_101_111.png`, Probe DF round 9) and asked whether
bar 101's top note is D and bar 111's last eighth is B-flat: "Yes, both" (DECISIONS
2026-12-26 16:17). Both rows were answered "good" on the pocket sheets of 12-16
(batch-04, tiles 145 and 155), so the slip was in his 12-16 look at the pocket tile,
not in the carry. Recorded as later answers on the pocket rows (a later answer on a
place replaces the earlier one), pocket page 4 rebuilt, full-size page 3 re-carried:
bar 101 `Bb5+D6/4 r/4`, bar 111 `Eb6/8 Bb5/8*3 || Eb6/8 Bb5/8*3`. Nothing else in
either file moved. Lesson: a pocket tile answered "good" can still be wrong where two
heads sit a third apart high on the staff; the full-size print settles it.

## 2026-12-26 evening -- Oboe 273 and Violin I 35 corrected on the full-size print

Sean, shown the full-size print only (`out/print/2673-r11/oboe273_violin95.png`,
`out/print/2683-r1/violinI_bar35.png`), asked "Do all three read as the print looks --
E-flat and C; A-flat; a natural?": "C Eb. And Ab - violin B natural" (DECISIONS
2026-12-26 18:08). Recorded as later answers on the pocket rows the full-size rows are
carried from, pocket pages rebuilt, the full-size pages re-carried:
- Oboe bar 273 (pocket p9 tile 134, full-size p8): `D5+F5/4 r/4` -> `C5+Eb5/4 r/4`
  (the E-flat is the key's; no sign printed).
- Violin I bar 35 (pocket p2 tile 174, full-size p1): `Bb4/8*3 D5/8` ->
  `Bn4/8 B4/8*2 D5/8`. On 12-12 he could not read the cut-off sign on the pocket tile
  and accepted our B-flat reading ("clean paper before the first note"); the full-size
  print shows a natural squeezed against the barline. Lesson: the OURS reading he
  accepted on a pocket crop was wrong where the print was too small to show the sign;
  a sign he cannot read on the pocket score is asked again on the full-size print.
- Violin bar 95 (full-size p3): no change; the truth already ends on `Ab5!`.
Nothing else in the truth moved (four event lines, two per printing).

## 2026-12-26 late -- Litolff page 2 / full-size page 1 Bassoons bar 18 has no `p`

Sean, on a large tile of Clarinets and Bassoons bars 17-19 (full-size print), asked whether
the Bassoons have a `p` in bar 18: "Bar 18 it looks like not ..." (DECISIONS 2026-12-26;
page fact "A part coming in after rests has its dynamic restated"). The `p cresc.` printed
between the staves is the Clarinets'. Recorded as a later answer on pocket p2 tile 27
(marks `cresc.@0 p@0` -> `cresc.@0`), rebuilt and re-carried; only that marks line moved
in each printing. His 12-12 "Tile 27 is correct" was given on a pocket tile where the
shared `p cresc.` sat between the two staves.

## 2026-12-26 late -- Litolff page 9 / full-size page 8 Timpani bar 249 has no `pp`

Sean, on a large tile of Trumpets and Timpani bars 247-250 (full-size print), asked whether
the Timpani have a `pp` in bar 249: "Ff". OURS (the manager's, put back to him): no `pp`;
the Timpani are still `ff` from bar 248, nothing printed under 249. Recorded as a later
answer on pocket p9 tile 60 (marks `fermata@0 pp@0 tr@0` -> `fermata@0 tr@0`), rebuilt and
re-carried; only that marks line moved in each printing. The `pp` had come from our 12-17
fill and was not in his words on tile 60 ("just the low E, and then above it is a small
TR"): a mark our sheet drew that he did not mention was taken as his.

## 2026-12-26 late -- Litolff page 4 / full-size page 3 Clarinet bar 102 is `ff`

Sean, on a large tile of Clarinets and Bassoons bars 101-103 (full-size print, the dynamic
under the Clarinet staff boxed), asked `ff` or `f`: "Ff" (DECISIONS dd8f6153d). Recorded as
a later answer on pocket p4 tile 176 (marks `f@0 slur-stop@1.5` -> `ff@0 slur-stop@1.5`),
rebuilt and re-carried; only that marks line moved in each printing. With Bassoons 18 and
Timpani 249 this closes the three carried dynamics doubts; all three were marks on our
sheet that his "correct" or note-only answers let stand.

## 2026-12-26 late -- Brahms page 4 Timpani bar 68 has no diminuendo

Sean, on a large tile of Trumpets, Timpani and Violins bars 67-69 with the small `>` between
the Timpani and Violin I boxed, asked whose it is: "Accent" (DECISIONS aee565171). OURS (the
manager's): it is Violin I's accent, already in the truth. Later answer on brahms-p4 tile 57
(marks `f@1.5 staccato@1.5 hairpin-dim@1.5 hairpin-stop@2` -> `f@1.5 staccato@1.5`),
rebuilt; only that marks line moved. Lesson: on 12-17 our interpretation turned his "a small
hairpin decres after the F mark" into a Timpani hairpin; a small `>` between two staves can
be the other staff's accent, and is asked on a large tile before it is placed.

## 2026-12-26 late -- Brahms page 4 Contrabass bars 71-73 have both hairpins

Sean, on a large tile of Viola, Cello and Contrabass bars 71-73 with the two hairpins under
the Contrabass boxed (A in 71, B from 72 into 73): "Yes, both" (DECISIONS 651a5c9c7). Later
answers on brahms-p4 tiles 202-204 give the Contrabass the Cello's hairpin marks
(71 `hairpin-cresc-cont@0 hairpin-stop@1.5`, 72 `hairpin-cresc@1.5`, 73
`hairpin-cresc-cont@0 hairpin-stop@2.8`); rebuilt, only those three marks lines moved.
Hairpin A's start was not on his tile: bar 70 already holds `hairpin-cresc@1.5` from tile
201, and a print crop of bars 70-73 shows the wedge opening under the dotted-quarter C after
the `p`, as in the Cello; kept. Not changed, noted: bar 72's `slur-start@1` sits on the
eighth rest (the D-flat is at 1.5, where the Cello's slur starts, and where the print's slur
begins) -- a fill slip of ours, to be put to Sean before it is moved.

## 2026-12-27 -- Brahms p4 Clarinet bar 73 gains its crescendo

Sean, shown Brahms p4 bar 73 with the crescendo between the Clarinet and
Bassoon staves boxed: *"It is under clarinets."* (DECISIONS 0933d81ee). The
truth had no hairpin on the Clarinets there (tile 133, answered "good" on
batch 04). A later answer on tile 133 adds `hairpin-cresc@1`. The print shows
three crescendos in this bar -- under the Oboe, between Clarinet and Bassoon,
and under the Bassoon -- so the Bassoon keeps its own (tile 142). The start
at beat 1 is OURS, read from the print to match the other two. Truth rebuilt;
one marks line moved.

## 2026-12-27 -- Litolff bars 83 and 228 carry "Vcl." and "Basso."

Sean, shown full-size Litolff p3 bar 83 and p7 bar 228 (Viola, Cello, Bass):
*"Yes, both"* for each -- "Vcl." on the Cello staff and "Basso." on the Bass
staff (DECISIONS 2026-12-27 12:13 and 12:14). The pocket printing (p4 bar 83,
p8 bar 228) prints the same two words in the same places (checked on both
prints), so the gap was in the pocket truth and the carry copied it. Later
answers: p4 tile 113 adds `Vcl.@0`; p8 tile 209 adds `Vcl.@0` and tile 224
`Basso@0` (spelled as the existing bar-83 `Basso@0`, tile 312, which already
had it). Truth rebuilt and re-carried; three marks lines moved per printing.

## 2026-12-27 -- Litolff Clarinet bar 221: the chord is B-natural and E-natural

Sean, shown full-size Litolff p7 bars 220-221 with the Clarinet chord boxed:
*"B Nat and E Nat - sings in front of both notes"* (DECISIONS 2026-12-27
13:04). The truth had `Bn4+Eb5` (pocket p8 tile 27, answered "good" on
batch 01). The pocket printing prints the same two signs. A later answer on
tile 27 writes `Bn4+En5/2`; truth rebuilt and re-carried; one event line
moved per printing.

## 2026-12-27 -- Brahms p5 tiles 81-120 answered; slurs drawn on the notehead side

Sean answered batch 03 (tiles 81-120, Cello and Contrabass bars 80-96 and the
staves before them): 35 good. Corrections: 83, 84, 91 and 92 (Cello and
Contrabass bars 82-83) gain a slur from the G-flat eighth through its tied
quarter to the last F -- three notes under it (*"It's from the second 8th
note, that G flat, to the last F"*). His remark at 91 settles his question
on 83, which is OURS. 87 (Cello 86) gains a staccato on the first eighth.
Page 5 now has 120 of 252 bars judged.

Same day, Sean on the tiles: *"slurs and ties should be note head side"*. The
tile drawing (fill.py) forced every one-player slur above unless every note in
the bar sat below the middle line, so slurs over stems-up groups were drawn on
the stem side. Leaving the side to Verovio does not fix it: under a stems-down
beam it also drew the slur below. Now each slur's side comes from the stems of
its two notes -- a stem points down where the group's farthest note from the
middle line is on or above it, up where it is below. Below where both stems
point up, above otherwise. One slur per player in a two-voice bar stays above
and below, and "slurs-below" stays below. Ties were already on the notehead side
(checked on test bars). Of the answered bars with one-player slurs, 72 draw
differently. A sample checked by eye: every changed slur moved to the notehead side.
The sheets already drawn but not yet sent (Brahms p5 batches 04-06; p8, p12,
p14, p19, p25) used the old drawing. Their saved read is gone, so they cannot
be redrawn without a new page read.

## 2026-12-27 -- Brahms p5 tiles 121-160 answered

Sean answered batch 04: 34 good. Corrections are all unisons with stems both ways.
Horn and Trumpet 87 (tiles 136, 147): the three notes after the opening chord.
Horn 91-94 (tiles 140-143): the B-flat and D tied over the bar, with arcs above
and below. He calls them "ties or arcs"; they join the same pitch, so OURS
reads them as one tie per player. Also the D eighth in 92 and the D quarter
that opens 94. They are written as a second voice with spacers before and
after the unison, as on tiles 1, 24 and 26. Page 5 now has 160 of 252 bars
judged. In a test drawing of these bars, Verovio shows one stem and one tie at
each unison. That is a tile-drawing limit; the truth holds both players.

## 2026-12-27 -- Brahms p5 tiles 161-200 answered; three-note chords tie only their top two

Sean answered batch 05: 31 good. Most corrections are one figure. A three-note
string chord tied over the bar ties only its top two notes, because the next
bar's chord holds only those two (*"I only see ties on the top two notes"*).
He corrected it at Violin I 93-94 (168, 169), Violin II 91, 93, 94 (176, 178,
179) and Viola 89 (184). In 169 the "slur underneath" he saw was the tile's
tie on the bottom D4. The same figure stood in four bars he passed as good:
Violin I 89 and 91 (164, 166), Violin II 84 and 89 (69, 174). A tie joins two
notes of one pitch, and each next bar lacks the bottom note, so those four are
untied too, labelled OURS. A check over page 5 now finds no tie without a
matching note in the next bar. Two other corrections: Violin I 96 (171) has no
low B-flat under the second note's G-flat; Viola 89 (184) gains C5 in its first
chord. He named that note twice ("missing a note", "a note on the second space
above the staff"); OURS reads it as one note, matching Violin II. His note at 180,
that incoming ties were both drawn above, came from the extra tied bottom note
in the hidden chord before the bar. With the truth fixed they draw above and
below. Page 5 now has 200 of 252 bars judged.
Sean then gave the convention: *"Those are all string parts, where the
instrument plays a triple stop, but it moves off of the low note and only
holds the 2 high notes. This is something that a wind player or brass player
could not do."* (DECISIONS 2026-12-27; it confirms the page fact of
2026-11-21 on string chords).

## 2026-12-27 -- Brahms p5 complete

Sean answered batch 06 (tiles 201-252, the last of the page, sheets 23-24 rest
bars): all good. Brahms p5 (bars 79-96) now has every bar judged, 252 of 252.

## 2026-12-27 -- Brahms p14 begun

Sean answered Brahms p14 (bars 263-281) batches 01-02, tiles 1-80: all good. Its
truth file starts at 80 of 248 bars judged. Page 14 went ahead of 19, 8 and
12 because its first batch has one slurred tile; those pages' sheets were drawn
before the notehead-side slur fix and carry many slurs.

Batch 03 (tiles 81-120): 39 good. Tile 90 (Viola bar 272) gains a tremolo
slash on its dotted half ("Bar 90 is just missing a tremolo slash"), Eb3/2.*.
Tiles 116 and 119 were judged with the slur drawn on the stem side (old
drawing); Sean was told to judge only whether the slur is there. Truth: 120 of 248.

Batch 04 (tiles 121-160): all good (tile 131's slurs judged present, drawn on
the stem side by the old drawing). Truth: 160 of 248.

Batch 05 (tiles 161-214): all good. At 173 and 177 Sean first saw an alto
clef on the print side and a treble clef on ours ("It looks like what I see is
an alto clef. But what it's showing on the new one is a treble clef"). The
print has a treble clef after the eighth rest in Viola 273, holding to the alto
clef at the end of 278; the reading has both. The print tile for 274-278 opened
with the system-start alto clef and did not carry the treble clef of 273
(`left_image` `clef_at` comes from the program's clef claims, which missed this
mid-bar clef) -- the same tile fault as Litolff p6 bassoons 146-152. Shown a
crop of 273-279, Sean judged 173-177 good. Truth: 214 of 248.

Batch 06 (tiles 215-248, rest bars): all good. Brahms p14 (bars 263-281) now
has every bar judged, 248 of 248.

## 2026-12-27 -- Brahms p25 begun

Sean answered Brahms p25 (bars 472-491) batch 01, tiles 1-40. 27 good as drawn.
- Flute 480-481, Clarinet 479-481, Horn 478-481 (tiles 5, 6, 14-16, 37-40): "the
  second dotted quarter ... has a flat in front of it". The reading already had
  the flat pitch; the first chord is tied over the barline and the second,
  struck again, prints its sign again. These sheets (cbdeecaad, 2026-12-13) were
  drawn before the tie-accidental drawing fix (f8b64ba6d, Litolff p4 tile 16),
  which now prints it. Every later p25 sheet carries the same old drawing.
- Clarinet and Horn 481 (16, 40): "a tie above and a tie below". The lower arc
  runs from the flat to the natural printed at the start of 482, so it cannot
  be a tie; ours: the tie on the top note and a slur drawn below.
- Bassoon 475-476 (20, 21): the last chord's top D-flat prints a flat again
  (Db3!).
- Horn 472 (30): one slash and six staccatissimo wedges under the one chord, six
  short eighths, as the Brahms p1 timpani; the hairpin was in the reading, and
  the tile dropped it because no note begins where it starts (ours).
- Horn 474 (32): the third eighth is a unison with stems both ways.
Truth: 40 of 260.

Batch 02 (tiles 41-80): 36 good as drawn. Trumpet and Timpani 472 (41, 44) carry
the six wedges under the slashed note, as Horn 472; in 473 (42, 45) Sean sees
"just the slash", no wedges -- taken off, and off Horn 473 (tile 31) too, the
same figure with none printed (ours). Viola 479-481 (74-76): the D-flat
reprinted after the tied chord, already in the reading (old drawing). Truth:
80 of 260.

Batch 03 (tiles 81-120): Flute and Clarinet 483-484 (98, 99, 113, 114) "an arc
above and an arc below": the lower arc joins two different notes, so the tie is
on top and the slur drawn below (ours, as 481); Clarinet 482 (112) gets the
same side for the slur coming in. Flute and Clarinet 485 (100, 115): "only one
arc", the tie on the top note -- the slur over the bar is taken off. Oboe and
Clarinet 488 (109, 118): the hairpin is in the reading; the old drawing drops a
hairpin that starts where no note begins, so it showed only in 489. Flute 491
(106): arcs into it should sit above and below (drawing). Truth: 120 of 260.

Batch 04 (tiles 121-160, Clarinet 491 to Violin II 490) answered 2026-12-27.
Horn II 482 (138): the lower arc coming in from 481 is the slur, drawn below
(as Horn 481). Every other change is the old drawing, the reading unchanged:
Clarinet, Bassoon and Horn I 490-491 (121, 128, 137) tie the lower note and
slur the top note, so the arcs sit below and above; the hairpins Sean missed in
Horn I 486 and 488 (132, 134) and the ones he placed across Bassoon 488-489 and
Violin II 486-487 and 488-489 are in the reading and on the print, and the old
sheets drop a hairpin that starts where no note begins. Truth: 160 of 260.

Batches 05-06 (tiles 161-260: Violin II 491, Viola, Cello and Contrabass
482-491, then 69 whole-bar rests) answered 2026-12-27: all good. Brahms page 25
is complete: 260 of 260 bars judged.

## 2026-12-28 -- Brahms p19 begun (bars 351-370, 271 tiles)

Batch 01 (tiles 1-40, Flute, Oboe and Clarinet 351-361 and on) answered by
Sean. Flute and Oboe 356 into 357 (6-7, 17-18): "only has ties, not a slur" --
the slur over the tied chord is taken off. The flats and naturals he called on
a chord struck again after a tied one (Flute/Oboe 355 Cb, 357 Bn; Clarinet 355
Db) are in the reading; the sheets predate the tie-accidental drawing fix.
Flute 352 (2): the a2 the tile shows is the Oboe's; the Flute's own a2 sits
above its high Ab6 off the tile, so the bar keeps one (OURS, from the print).
Truth: 40 of 271.

## 2026-12-28 -- marks Sean confirmed were dropped by the build (fixed)

The manager found almost no marks in Brahms p5, p14 and p25 truth. Cause: `answers.py add` stores `marks` only
when given, and every "good" (and every correction that changed only notes) was stored with `marks: null`; the
build wrote that null with "marks" in `kinds_complete` -- so the dynamics, words, hairpins and slurs the tiles drew
(e.g. p25 Violin 478 "arco p espr.", tile 53) and Sean confirmed read as "no marks". Pages 1 and 4 were recorded
with the marks named, so they were whole. Process lesson: a confirmation must store what it confirmed, not only
what changed.

Fix: the build now takes a null-marks answer's marks from the tile he answered -- the key as it stood in the commit
of the sheets he answered (`git show <sheets commit>:key.json`), only where that tile's events match what he was
shown -- and writes `marks_from: "shown on the tile he answered"`. Where that is not on record the bar's marks are
unknown ("marks" out of `kinds_complete`), never none. His answers are untouched.

Bars now carrying marks: Brahms p5 33 -> 198, p14 0 -> 151, p25 39 -> 212, p19 8 -> 32, p1 95 -> 96, p4 168
(unchanged). Litolff pocket p2/p3 gained only empty marks; ten bars answered on question tiles (pocket p2 nine,
p6 one; print-only crops whose key is not on record) are now marks-unknown, carried to full-size p1 and p5.
The manager's p14 example: "p dolce sempre" is held at Violin 273 beat 1.5, where "p dolce" is printed ("sempre"
runs on into 274).

## 2026-12-28 -- Litolff page 1 (full-size) / pocket page 2 Flutes bars 22-24 are two voices in unison

Sean, in the manager session's chat on the full-size print, asked whether the Flutes in bars 22-24 should be
two voices in unison like the Oboes and Clarinets beside them: *"Yes"* (relayed to this session the same day;
no DECISIONS line yet). The pocket rows (tiles 5-7 of the first sheets) were one voice; they are replaced by
later answers -- `r/8 Ab5/8*3 || r/8 Ab5/8*3`, `F5/2~ || F5/2~`, `F5/2 || F5/2` -- and the full-size page is
re-carried. Only these three bars changed on either printing. Their marks stay not judged: the ff under the
first eighth of bar 22 and the fermata over bar 24 are the manager's look at the print, not his answer.

## 2026-12-28 -- Brahms p4 Flute bar 75: the "a 2" belongs to the second note

Sean, in the manager session's chat with the "a 2" boxed on the print (DECISIONS main d60410e3f): it says both
players still play the one line where the writing goes from two voices to one, and *"It belongs over the second
note"*. Tile 117 (batch-03) is replaced by a later answer that moves only that mark, `a2@0` -> `a2@1` (the F6);
the notes and staccatos stand as he judged them on 12-17.

## 2026-12-28 -- Brahms p4 Horn bar 78: the first chord is C octaves

Sean, in the manager session's chat with the chord boxed and enlarged on the print, asked "C and C" or "D and D":
*"C octaves"* (relayed the same day; no DECISIONS line yet). His 12-17 "good" (tile 153, batch-04) was given to a
tile that showed D3+D4; a later answer replaces it with `C3+C4/8 r/8*2 C4+C5/8 r/8*2`, marks unchanged. A
"good" on a tile does not guarantee every head was looked at. (Of today's two other corrections, Flutes 22-24
was our own one-voice recording of a tile he called correct, and Flute 75 moved a mark; neither was a slip of
this kind.)

## 2026-12-28 (night) -- 45 recorded beats of dynamics and words moved to the note they are printed at (2.715)

Sean, told that 45 of his recorded answers put a dynamic or word at the start of the bar when it is printed at a
later note, beside his 2026-10-09 rule (*"If it is on a note, it starts on the note."*): *"Yes"* (DECISIONS main
517a28649; the list is `benchmarks/loss-ledger-2601-2026-12/mark-beats-corrected-2715.tsv`). Each is a later
answer on its source row -- the pocket Litolff answer the full-size row is carried from, or the Brahms p25 tile --
that moves only the named mark; events, every other mark, his note and interpretation are kept. Rebuilt and
re-carried; a row-by-row compare of every generated truth file against the tree before: 85 beats moved (the 45
named, 40 of them full-size Litolff, plus the same 40 on the pocket source rows) and no other change.

Left as he recorded them, for him to rule on (a dynamic or word at beat 0 in a bar whose first note is later):
Brahms p25 bar 472 `cresc.@0` on Violin I, Violin II and Viola (first note at 0.5); full-size Litolff p5 Flute 167
`cresc.@0` (first note at 0.5; the Oboe, Clarinet and Bassoon at 167 are among the 45); full-size Litolff p5
Contrabass 145 `pizz.@0` (first note at 1; its `p` is among the 45). The rehearsal letter at Brahms p14 Flute 273
and `Basso@0` are bar-level and not counted. This check sees only bars whose first note comes after beat 0; a
mark printed at a later note of a bar that starts with a note cannot be found from the data.

## 2026-12-29 -- Brahms p5 bar 89: the accent between Violin II and Viola is Violin II's

Sean, shown one large tile with the accent boxed and asked both / second violins only / violas only, first said
*"Accent belongs to viola"*, then *"No wait. It is violin 2"* (DECISIONS main 37c536388, corrected in 525fb0a82;
ROADMAP 2.719). Both his tiles of 12-17/12-27 carried `accent@1.5` (174 Violin II, 184 Viola). Later answers:
tile 184 loses the accent (keeps `staccatissimo@0`, his chord corrections and our interpretation); tile 174 was
first taken off on his first word and is restored as he judged it. Violin I keeps its own accent, printed under
it.

Bars 84 and 85, the accent between Trumpets and Timpani in each bar: *"Trumpets"* (DECISIONS main b06dd7ada).
Tiles 53 and 54 (Timpani, "good" on 12-17) lose `accent@1.5` by later answers; their `f` and `tr` stay, and the
Trumpets keep theirs. A compare of every generated truth file against the tree before tonight: three marks
removed (Timpani 84, Timpani 85, Viola 89 `accent@1.5`), no other change.

### Litolff p1 bar 18 (full-size), the "p" under the basses (2026-12-29)

Sean, shown one large tile (`out/print/2715-r3/litolff_p1_bar18_basso_p.png`) and asked where the "p" after
"Basso" starts: *"On the basses first note"* (DECISIONS main 5dbb41bf1; ROADMAP 2.715). His round-2 answer
(pocket p2 tile 99, carried to full-size page 1) had `p@0`; a later answer moves it to `p@0.5`, the basses'
first note after their eighth rest. `Basso@0` and `cresc.@0` stay as he recorded them. A compare of every
generated truth file against the tree before: one beat moved in the pocket bar and the same in its full-size
carry, no other change.

### Brahms p4 Flute 78 "a 2"; Litolff p1 Flutes 24 fermata (2026-12-29)

Two answers Sean gave the manager session, each on one large tile of the print with the mark boxed
(`out/print/questions-1229/` in the manager's worktree; no DECISIONS line yet):

- Brahms p4 bar 78, "Whose 'a 2' is this? Oboe only / Flute and Oboe": *"Oboe only"*. Flute tile 120 loses
  `a2@1.5` by a later answer; the Oboe (tile 129) keeps it. Nothing else in either bar changes.
- Litolff p1 (full-size) bar 24, "Should I add the fermata in the red box to the Flutes?": *"Yes"*. Pocket p2
  tile 7 gets `fermata@0` and is carried to full-size page 1. The bar's marks were unknown before (the 12-28
  two-voice correction left them so); they are now written complete, which is OURS from the same tile (no other
  mark in the bar; the tie from bar 23 is in the events), labelled in the row's interpretation.

A compare of every generated truth file against the tree before: those three bars, nothing else.

### Brahms staccatos: only the printed dots (2026-12-29)

Sean, asked by the manager session "Should your recorded answers hold only the dots that are printed?" (or also
record a dot the music clearly wants but the page doesn't show), told it settles twelve places: *"Only what is
printed"* (no DECISIONS line yet; pictures `benchmarks/marks-by-ink-2719-2026-12/pictures/`). He saw one of the
twelve on a tile (p25 Contrabass 480); the other eleven are OURS from the print under his rule, each checked here on
the pictures and against the bar's events before it was entered, and labelled in the row's interpretation. All
twelve hold (p25 Viola 475 at beat 1.5: the dot to its right is the full stop of "pizz.", not a staccato).

- Out (recorded, not printed): p4 Bassoon 60 @0, Timpani 78 @2.5; p19 Flute 355 @1; p25 Viola 475 @1.5,
  Contrabass 480 @0 and 481 @0.
- In (printed, not recorded): p4 Viola 70 @2.5, Contrabass 76 @2.5, Clarinet 78 @0, Cello 78 @0; p5 Viola 86 @0,
  Contrabass 86 @0.

A compare of the four rebuilt pages against the tree before: those twelve marks, nothing else (four rows whose
marks came from the tile shown now carry them in the answer).

### Brahms p25 Oboe 490: the "dim." is the Clarinets' (2026-12-29)

Sean, to the manager session (no DECISIONS line yet), on the "dim." between Clarinet and Bassoon: *"It belongs to
the upper voice of the bassoon. ... The clarinets have one above it that belong to both voices because they work
together in thirds."* So the "dim." between Oboe and Clarinet is the Clarinets'. He was told it would come off the
Oboe unless he said otherwise and did not object; that is recorded as told-and-not-objected, not as his words. Asked
whose the "p" beside it is: *"Oboe only"*. Tile 111 (Oboe) keeps `p@0` and loses `dim.@1.5` by a later answer.
Clarinet and Bassoon stay `p@0 dim.@1.5`; the notation cannot say which voice a mark belongs to, so the Bassoon's
dim. (upper voice only, by his words) is not written as such. The Flute was not asked about. Compare against the
tree before: that one mark, nothing else.

### Brahms p19 tiles 41-120 answered (2026-12-29)

Sheets 5-8 (batch 2, sheets 46c425fab). Thirty-eight good, including tiles 45, 58 and 59, where he was told the
slur was drawn on the wrong side and to judge only whether the slur was right. Two changes:

- Tile 54 (Horn 351): *"missing arcs into the first two notes above and below"*. On the print, two ties come into
  the C4+C5 from bar 350, one above and one below. Bar 350 is on page 18, which has no truth, and the notation puts
  a tie on the bar it leaves, so the two ties are kept in the row's note only. The events are unchanged.
- Tile 63 (Horn 355): *"the second note, the E flat, is unison and should have stems going in both directions"*:
  `D5+F5/4 Eb5/8 D5+F5/4.~ || s/4 Eb5/8 s/4.`. OURS: only the E flat is unison; the chords keep one stem, as at
  the earlier unisons he named.

Tiles 81-120 (sheets 9-12, batch 3, sheets 46c425fab): all forty good, including tiles 95 and 102, where the
slur was drawn on the wrong side and he was told to judge only whether the slur was right. Page 19 now has 120
of 271 bars judged.

Tiles 121-160 (sheets 13-16, batch 4): thirty-nine good. Tile 158 (Bassoon 368): *"second dotted quarter is
unison and needs stems in both directions"*, so it is `Bn1+Bn2/4. G3/4. || s/4. G3/4.`. Page 19 now has 160 of 271
bars judged.

### Brahms p1 Viola bar 8: two slurs (2026-12-29)

Sean was shown a boxed tile by the manager session (`out/print/questions-1229b/brahms_p1_viola_bar8_second_slur.png`;
DECISIONS 2026-12-29 "BRAHMS p1 VIOLA BAR 8 HAS TWO SLURS"). Asked whether the curve under the staff is a second
slur for the lower notes, he said *"Yes a slur under also"*. Tile 49 gets a later answer: `slur-start@0 slur-stop@4`
becomes `slur2-start@0 slur2-stop@4`, one slur per player. The upper slur he recorded stays. OURS from the print:
the lower slur starts under the first chord and ends under the last note, the same span as the upper. A compare of
page 1 against the tree before: that one bar's marks, nothing else. Brahms has no full-size carry.

### Brahms p19 tiles 161-200 answered (2026-12-29)

Sheets 17-20 (batch 5, sheets 46c425fab). Thirty-three good, including tiles 170-172, where the slur is drawn on
the wrong side. Changes:

- Tile 181 (Horn 367): he saw *"a number 3 over the top of it"* and did not know what it meant. Written as `3.@1.5`,
  like the `1.` he named before. OURS, not confirmed: it is a player number, so the third horn plays alone (this staff
  holds the third and fourth horns).
- Tiles 187-190 (Violin 364-367): the unisons he named, stems both ways, with ties above and below, written as a
  second voice: 187 `|| s/4. En5/4.~`; 188 and 189 `|| E5/4 s/8 En5/4.~`; 190 `|| E5/4 s/8 s/4.`, whose last
  note he kept as one voice.
- Tiles 192 and 193 (Violin 369-370): the naturals he saw on the B's are already in the reading (`Bn4`). The old
  sheets were drawn before the tie-accidental drawing fix (f8b64ba6d) and dropped the sign on a note struck again
  after a tied one. The events are unchanged, and the row says so.

Page 19 now has 200 of 271 bars judged.

### Brahms p19 tiles 201-253 answered (2026-12-29)

Sheets 21-24 (batch 6, sheets 46c425fab; sheet 24 holds the rest bars, tiles 230-253). Forty-nine good (his
"230 through 253 are good").

Tiles 212-213 (Cello 362-363) and 221-222 (Contrabass 362-363): he named the flats on the F's (first and last note
of 362; the third note of 363, whose first note is tied in). The reading already has `Fb4` throughout, and the old
sheets drew these F's without their signs. The events are unchanged and each row says so. His aside about the
clef ("space clef. C") he settled himself: it is bass clef, as drawn.

Page 19 now has 253 of 271 bars judged.

### Nine corrections from the manager's question tiles (2026-12-29)

Sean answered each on one large tile (`out/print/questions-1229b/`, answers.json n 2-9; one DECISIONS line each,
2026-12-29). Each answer is recorded as a later answer to the bar's tile, with his earlier words kept. Where a bar
was taken from the print, it is labelled OURS.

- Brahms p5 bar 96, Cello and Contrabass: the second note, under the accent, becomes `Eb3` (*"Eb"*; *"Contrabass is
  Eb also"*). The Contrabass head on the tile sits in the same space.
- Brahms p4 Oboe 73: the slur into bar 74 starts on the E-natural (*"On the E Nat"*): `slur-start@2.5` becomes `@1`.
- Brahms p4 Contrabass 72: the longer curve starts on the D-flat (*"On the D flat"*): `slur-start@1` becomes `@1.5`.
  The Cello above, not asked, already records `slur-start@1.5`, so it does not have the same slip.
- Brahms p1 Bassoon: the long slur from bar 18 ends on bar 21's first note (*"the note after the bar line."*). Bar 20's
  `slur-stop@2.5` becomes `slur-through@0`; bar 21 already records the stop.
- Brahms p1 Violin II and Viola, bar 18: the short inner curve is a slur of its own (*"It is"*, *"Yes it is"*). Each
  gains `slur-start@1 slur-stop@1.5` beside the longer `@1`-`@2`. These are the first recorded bars where two slurs
  share one end.
- Litolff p9, pocket edition (full-size p8), Bassoons 261: both slurs from bar 260 end on the second note (*"On the
  second note"*, twice): `slur2-stop@0` becomes `@1`. This was carried to full-size p8.

A compare by place of the four rebuilt pages and the carry against the tree before: those nine bars and the one
carried bar, nothing else.

### Brahms p19 complete: tiles 254-271 answered (2026-12-29)

Sheet 25 (batch 7, rest bars): all eighteen good (*"254 through 271 are all good"*). Page 19 has all 271 bars
judged. Bar truth now holds 13 whole pages: Brahms 1, 4, 5, 14, 19 and 25, and Litolff 2, 3, 4, 6, 8, 9 and 10
(pocket edition, carried to full size).

## Brahms page 8 (bars 136-160) begun: tiles 1-40 answered (2026-12-29)

The sheets were drawn at 46c425fab, before the notehead-side slur drawing (a88c67a31) and the tie-accidental fix
(f8b64ba6d). Sean asked for a careful check against the images and his notes. Each remark was checked on the
print of page 8 system 0 and on the end of page 7. 38 bars recorded; tiles 26 and 27 are held.

- **Slurs he named that the reading already has** (tiles 2-6, 14-16, 25, 28): the lower voice's slur over the
  barline (Oboe 137-141, Clarinet 140-141, Bassoon 139-142). The old drawing did not draw a lower voice's slur
  across a barline. The marks are unchanged and each row says so.
- **A slur passing through a bar, missing from the reading** (`slur-through@0` added): Oboe 142 (the lower slur
  141@1.5 to 144@1.5) and 144 (the upper slur 142@0 to 145@1.5), Clarinet 143 (142@1.5 to 144@1.5), all named by
  him (tiles 7, 9, 18). Bassoon 142 (the upper slur 141@1.5 to 144@1.5) is OURS: he named only the tie there.
- **Slurs that come over from page 7** (tiles 11 and 22, his words): Clarinet 136 `slur-start@0` becomes
  `slur-through@0`, Bassoon 136 `slur2-start@0` becomes `slur2-through@0`. On page 7 these slurs run past bar
  135's last note to the page edge. The Oboe and Horn (tiles 1 and 32, which he answered "good") show the same on
  both pages. Put to him on one tile (`out/print/2448-bar-truth/questions/brahms_p8_bar136_slurs_from_page7.png`,
  not committed): *"Oboe and horn do cross the page"*. Both become `1.@0 slur-through@0`.
- **Hairpins between Clarinet and Bassoon** (tiles 12-17, 24-25): he saw two hairpins in several bars and was not
  sure whose they were. On the print they stand in two rows. The upper row follows the Clarinet's entries
  (crescendo at its beat-1.5 entry, decrescendo the next bar) and the lower row the Bassoon's, the same pattern as
  the Oboe's own hairpins. At 142 the Clarinet rests at beat 0, so the decrescendo there is the Bassoon's. The
  reading already gives one hairpin a bar to each, as the rows do; kept, OURS, told to him.
- **espr. on tile 3** (Oboe 138): it stands over the Clarinet's entry in bar 138, the way the Oboe's espr. in 137
  stands over its own entry. It is the Clarinet's (recorded there), not added to the Oboe. OURS, told to him.
- Tiles 26 and 27 (Bassoon 140-141) were not in his answer. They are held.

Page 8: 38 of 275 bars judged.

## Litolff Bassoon bars 84-85: the upper A is natural (Sean 2026-12-29)

Asked by the manager session on one tile (`out/print/ties-1229/slip_bassoon84.png`, answers.json n 17, DECISIONS
2026-12-29), "Is the upper note under the red tie A natural or A-flat?" -- Sean: *"A natural"*. The print has a
natural before each of the two A's in bar 84. Pocket p4 (and so full-size p3) Bassoon 84 `An2+Ab3/2~` becomes
`An2+An3/2~`, and 85 `A2+Ab3/2` becomes `A2+A3/2`. Pocket p4 was rebuilt and the full-size carry re-run, with the
usual misses unchanged. A compare by place shows only those two bars changed on each plate.

## Litolff Viola bar 168: the first eighth is C (Sean 2026-12-30)

Asked by the manager session on one tile (`out/print/step-off-1230/6_viola_168_question.png`, DECISIONS 2026-12-30,
ROADMAP 2.749), "Is the note in the red box the same note as the three after it?" -- Sean: *"Yes, the same note"*.
On the print the boxed head stands at the same height as the lower notes of the three chords after it. Pocket p6
(and so full-size p5) Viola 168 `Bb2/8 C3+C4/8*3` becomes `C3/8 C3+C4/8*3`. The B-flat came from the program's
reading, which his "216 is correct" passed. Rebuilt p6 and re-carried; a compare by place shows only this bar
changed on each plate.
