# Probe EH: signs stacked before a chord (ROADMAP 2.748)

Read-only probe, STAGED path. Nothing built in `tools/omr`. Branch `probe-EH`.
Case book: no -- a probe builds nothing; its dry run is its own check.

CONVENTION ASSUMED: each sign before a chord belongs to the note level with it; the top sign stands nearest the heads and the next lower one is pushed left.
WHAT WOULD FALSIFY IT: a printed column where a sign stands level with one note and is meant for another.
NOT CONFIRMED by Sean. Every Brahms stack looked at among the 18 agrees. The reader uses only "level with the note", not the push to the left.

## What was tried before

- **BF**: only named the situation (two signs, one box). Measured no reader.
- **BU** (two rounds): paired the uprights after the staff lines were lifted. Best 6 of 22 read, 14 right signs given a wrong one. Lifting the lines cuts the signs. It named "the same dry run before the lines are lifted" as next.
- **CE** (became 2.638): sorted out whose sign a box is. Cannot help when one box covers two signs.
- **CJ round 3**: found the line eraser cutting flat bowls; 4 single signs read, 0 changed, 0 invented. Singles only.
- **CK** (became the stacked-flat rule): the upper sign's stem was read into the lower flat. Flats only.
- **DG** (five rounds): the open middle of a sign, and pooled shapes. Litolff's middles are filled in, and pooled shapes do not carry between publishers.
- **DN round 2**: fitted whole page shapes at the note's height with the lines in. 7 of 27 read, silent on 62 of 167; a natural's window looks like a whole flat.
- **EG**: counted 18 lost against 225 not, and named the cause. It did not crop each one.
- Nobody had run BU's cut before line removal as such. DN is the nearest.

## Cause

The sign is found as a box or a blob and then given to a note. Two touching signs make one box, so one reading serves both notes or the second note gets none. The ink itself is mostly plain to read. EG's ink-claim windows (`claim_windows_read.txt` on `origin/probe-EG`) show most of these columns already claimed as `accidental`: found, but not separated. Claims were not re-run here.

Looking at all 18 in the print: they are not all stacks. Clarinet 149, 296 and 302 and Violin 168 show one sharp. Oboe 274's truth counts one of two flats as printed.

## The reader

For each head of a chord, at its own height, on the 600-dpi page with the staff lines in: find the uprights left of the heads and how far each reaches above and below that height. Flat: one upright, long above, a bowl at its right. Natural: left upright reaches up, right one down. Sharp: both reach both ways. One upright serves one sign. Reach is measured from ink, in spaces of that bar's own lines; the head's box gives only where to look. Shapes are learned from the same edition's other pages.

## Rounds

"Changed" = a sign right today read as a different sign. "Invented" = a sign on a right note that has none. All signs, single ones included, both publishers.

1. Uprights at each head's height: reads 10 of 18 (1 more wrong), changes 15, invents 78. The note before reads as a flat; Litolff's broken naturals read as flats.
2. Nothing left of the previous note; broken uprights followed: reads 10 (1 wrong), changes 6, invents 7.
3. Chord read together, one upright one sign: reads 12 (1 wrong), changes 1, invents 10.
4. A flat needs a real bowl and no tail: reads 13 (1 wrong), changes 0, invents 2.
5. A flat's bowl falls away at the right: reads 13, wrong 0, changes 0, invents 1.
   Held-out checks of round 5 as it stood:
   - Brahms p25 (his truth; none of the 18 there): 122 right signs read, 19 silent, 0 changed, 0 invented.
   - Five pages he has not answered (Litolff 4, 6; Brahms 3, 13, 18), our own heads, judged by OUR look at the print: 18 disagreements with today, 15 the reader right, **3 the reader wrong**: a clean natural read as a sharp on a chord, two eighth rests read as flats (one on a chord).
6. A sharp's or natural's two uprights must be two strokes (round 5 used both edges of one); ink already named a rest is never a flat: **reads 12, wrong 0, changes 0, invents 1** (Litolff Oboe 268, small cadenza notes; two single notes on two stems, not a chord). On the unanswered pages 15 disagreements, all 15 the reader right by our look. Those pages taught round 6, so they are no longer held out. p25 after round 6: 0 changed, 0 invented.

Round 6 fed only OUR heads and OUR pitches gives the same 12 (`round6_own_heads.txt`). On chords there: Brahms 542 and Litolff 169 right signs, 577 read and 134 silent, 0 changed; 2,552 right chord notes with no sign, 0 invented. It also reads 7 more chord notes that are lost today. The first own-heads run showed one more change and one more invention; both came from this probe taking an earlier staff place than the one the final pitch uses.

Counting single notes too, it also puts a flat on Litolff Cello 248 (a flag), a note already lost.

Read: Brahms Viola 263, Viola 276, Oboe 274, Oboe 365, Oboe 366 (both notes), Violin 363; Litolff Clarinet 149, 155, 296, Violin 168, 170.
Not read: Brahms Bassoon 276 (lost by round 6's two-stroke rule), Bassoon 362, Violin 362; Litolff Bassoon 170, 221 (natural broken in pieces), Clarinet 302 (sharp run together). All are silent, none wrong.

Ideas B (count the signs first) and D (cut before line removal) were not run as separate rounds: A with C needs no cut.

## The three lines (rule 6.8)

1. A sign printed before a note of a chord (two or more heads on one stem): 18 lost (Brahms 10, Litolff 8); 711 right (Brahms 542, Litolff 169).
2. "Look left from each note of the chord, at that note's own height; the sign standing there is that note's sign. Never give one sign to two notes, and never take a rest, a flag, a barline or the note before for a sign; where the sign cannot be told, say so."
3. Dry run on chords: reads 12 of 18, changes 0 right, invents 0. Lane size 12.

## Where the fix lives

Both stages. GATHER: file one reading per head of a chord, in `sign_before_note_ink.gather_signs_before_notes`, which today works on ink with the lines lifted. ADJUDICATE: `adjudicate_sign_before_note` only adds a sign where none is written, so it must also be allowed to settle against the sign a shared box gave (`adjudicate_accidental_owner`). EVALUATE's `apply_printed_accidental` and `apply_sign_read_before_its_note` then carry it to the pitch.
Read today: place from `gather_accidental_positions` / `file_accidental_position` (box and ink); kind from the detector's class, `gather_sign_own_ink` and `adjudicate_sign_by_its_ink`; owner from `adjudicate_accidental_owner`.

Switches built OFF: no all-ON read exists yet (`allon` still waits for its other half), so this is not measured. Of its 24 switches only `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK` touches signs, and EG found it fixes Viola 370, not one of the 18.

## Not verified

- The cut-offs were tuned on these pages; p25 is the only page with his truth that did not shape them, and it holds none of the 18. No Litolff page with his truth was held out.
- Shapes were learned from signs his truth names; a build must learn them from our own named signs.
- No pipeline run: the exported file was not checked. A seen, unread sign must still end blue or red; not built.
- Brahms p8 was not read: no saved read of it was found among the lane reads.
- 15 of 15 on unanswered pages is our look, not Sean's.

---

# LANE 2.751 (2026-12-30): the sign level with each note of a chord, built OFF

STAGED path. Branch `lane-2.751-sign-at-its-notes-height`, switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`.
Case book: yes -- the replay below is the check on the bars the rule fires on; the case book proper was not run.

## Cause and process lesson

**Cause.** The signs of a chord touch, or stand in one box. Our readers asked "what is this blob?" and got one answer for two signs. The strokes are clean, but only at the right note's height, and an upright is lost when the staff lines are rubbed out.

**Lesson.** A dry run on the probe's own notes and hand-named signs is not the build. With our own learned shapes and our own stems the same rule read three signs the probe could not, lost one it could, and first invented signs on the two *unanswered* Litolff and Brahms pages (the letters "ff", a key flat, a broken natural). Every one of those became a never. The unanswered pages found what the answered ones could not.

## What was built

GATHER `sign_at_notes_height.measure_page`, called inside `gather_signs_before_notes`: one row per note of a chord, saying which sign's uprights fit at its height. ADJUDICATE `adjudicate_sign_at_notes_height` reads the notes of one stem together. EVALUATE `narrow_sign_at_notes_height` leaves the spelling open between that sign and what the note had, for that note and the later notes of the same letter and octave in the bar. INFER `choose_sign_at_notes_height` chooses the sign. EXPORT writes it blue.

It is a decision of its own beside `adjudicate_sign_before_note`, not inside it, so that unset nothing moves and the arc readers of that decision are untouched.

It speaks over a boxed sign only where that box is shared with another note, or where two boxes were tied to one note. It never speaks where a sign was read from its own ink for that note.

**Ink or box.** Place: ink (the uprights' own columns). Kind: ink (how far each upright runs up and down from the note's height, lines in). Owner: ink (the note's line or space at its own x; the chord from the stem its ink touches). The chord's boxes only say where the search ends on the right; boxes of rests and dynamics only bar their columns.

**Cut-offs.** All were tuned on our two plates, so none decides; every one only narrows and the note ends blue: fit no worse than 6, next kind at least 2 worse, a flat with more than .4 ink at its upper right is no flat, broken uprights joined under .42 space, search 3.2 spaces left. Shapes are learned from the page's own named signs; under three examples or a wide spread, a starting shape stands. A kind is named only if the page's shapes or the starting shapes name it and the other set names no different one.

**Prior work.** Probes BF, BU, DG, DN (above); 2.653 (`gather_signs_before_notes`, extended here), 2.669 (another staff's sign, left to run after this rule), 2.720 (a note and a sign that share ink: tested, nothing built), 2.737.

## Of the probe's 18

- **Read, 14:** Brahms Viola 263, Viola 276, Oboe 274, Oboe 365, Oboe 366 (both notes), Bassoon 362, Violin 363; Litolff Clarinet 149, 155, 302, Bassoon 170, Violin 168, 170.
- **Not read, 4:** Brahms Violin 362 (a sign seen, flat or natural not told apart: blue, as before), Bassoon 276; Litolff Bassoon 221, Clarinet 296.
- That is **11 of the probe's 12**, plus three it was silent on. Clarinet 296, its twelfth, is not reached: our own place for that note is one step off, so its sign does not stand at the height we look.
- **Bassoon 276, Bassoon 221 and Clarinet 296 are still written plain and wrong.** Nothing fits at Bassoon 221; at Clarinet 296 the only near fit is a natural, which is what is written; at Bassoon 276 a sharp fits badly (7.9). Moving the "seen" line from 6 to 9 would turn Bassoon 276 and two other lost Litolff notes (Clarinet and Oboe 283) blue, and 10 right notes with them. Not done: a choice for the manager.

Three more lost notes are read: Litolff Viola 54, Bassoons 81; Brahms Bassoon 84.
## Replay from saved gathers, all five stages, switch on against off

No page read. Only the reader after the page-wide pass and the later stages ran again. The replay tool refuses these records without `--force` because they were read on an older commit, so it stamps them `proof: false`; on Litolff 1-3 every re-run row was compared with the saved ones and only ids and timings differ.

**Litolff, answered pages 1, 2, 3, 5, 7, 8, 9.** Now right, all blue: Viola 54 (G flat), Bassoons 81 (E flat), Clarinet 149 (C sharp), Clarinet 155 (G sharp, and two later ones in the bar), Bassoon 170 (A), Violin 168 (F sharp, and two later ones), Violin 170 (A), Clarinet 302 (C sharp). Pitches wrong to right 12, right to wrong 0, invented 0. One tremolo slash is also written now (p1-3).

**Brahms, answered pages 1, 4, 5, 8, 14, 19, 25.** Now right, all blue: Violin 9 (B natural), Bassoon 84 (A, and a later one), Viola 263 (D natural), Oboe 274 (D flat), Viola 276 (F sharp), Bassoon 362 (C flat), Violin 363 (D flat), Oboe 365 (E), Oboe 366 (A and E), Bassoon 472 (F sharp, and a later one). Pitches wrong to right 12, invented 0. One tie is also written now (p4-5).

**The bar-truth command prints FAIL on Brahms p14: right to wrong 1.** Viola 276's lower note was already written half a beat early, as a plain F. It is now a blue F sharp at the same wrong beat. The command names an extra note by its pitch, so "extra F" went and "extra F sharp" came. The sign is right on the print; the beat was wrong before. No other page fails.

Judged tiles: the same tallies on and off on every page. Right plain notes turned blue: 0. Places where a seen sign now ends blue or red that was plain before, beyond the notes named above: 0. Red bars: unchanged.

## Pages Sean has not answered (our look, not his)

Litolff 10 and 11, Brahms 7 and 24; the probe used none of them.
- **One disagreement with today's file: Litolff p10, second system, Bassoon, bar 14 of the system, lower note.** Today plain B flat; a natural is printed. Ours: right.
- It was first *missed*. The staff's key was not read; INFER filled it, and the key's flat was written plain in the second EVALUATE pass, after our rule's one turn. The rule is now asked again there (test with the same shape). No answered page showed this.
- **Open: the note tied to it in the next bar (`glyph/10/1/3/14/4`) follows to B natural but is written PLAIN.** EXPORT's `_record_tie_spans` carries the blue across a tie only for the 2.614 half-note guess, not for this one (by reading the code, nor for 2.669's or 2.690's). It is tie code, outside this lane's fence, so not touched. The only case on the 16 pages. It should be closed before the switch goes on.
- All other readings agree with today's file and, by our look, with the print. Brahms 7: nothing to say.
- Earlier dry run on the probe's own unanswered pages (Litolff 4, 6; Brahms 3, 13, 18), reader only, not the written file: 5 new readings on Brahms 13 and 18, all right by our look; none on the others.
- Three places there where a natural is printed, our reader says natural, and an older strokes reading says flat. We hold our tongue, because a sign read from its own ink is not overruled: `glyph/3/1/3/0/34`, `glyph/18/1/3/6/31`, `glyph/13/1/1/5/13`. A choice for a later round.

## Checks

Tests from the real page pixels: 25 (the 17 signs read, 4 silent, Oboe 268, a natural not a sharp, a rest not a flat, the "ff" letters, a broken natural, a key flat). Registry, flag and sign tests: 1,861 passed on and unset. `staged.check` 255 open, as on main. After the second-turn fix the ON files of Litolff 1, 2, 3, 5, 7, 8, 9 and Brahms 4, 5, 14, 19 were made again and are unchanged; Brahms 1, 7, 8, 24, 25 were made once, with it in. Unset, Litolff 1-3 and Brahms 19 give byte-identical MusicXML and LilyPond against main.

Two tests were changed on purpose: the list of rules INFER asks a second time now has two names, and the EVALUATE order names the new rule. `gather_coverage` now follows a reader's own reader.

## Seen on the way, not ours

On Brahms p25 `adjudicate_notehead_is_not_a_notehead` (`claimed_by:accidental`, `glyph/25/0/3/4/26`) puts a Subject, not its text, into its detail; writing that record as plain JSON fails, switch on or off. The replay script turned it into text.

## Not verified

- No page read and no whole fast tier (as briefed); the landing's proof is still to come.
- All cut-offs come from these two editions.
- A page this rule has never been tuned near, from a third publisher, was not tried.
- A tie or arc settled before the second-turn choice is not settled again.

---

# LANE 2.751, finishing round (2026-12-31): tie carry, a save bug, unset check

STAGED path. Switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, still built OFF. Case book: no -- nothing new is read from the page.

**Cause.** A tie carried a sign to the next note but not the doubt about it: EXPORT `_record_tie_spans` copied the blue across only for the 2.614
half-note guess. **Lesson.** A value that moves in EXPORT must take its flag with it; the reader that guessed cannot see where the value goes next.

## Built

- Behind the switch, `export._carry_the_sign_guess`: a note that takes its sign across a written tie from a guessed note is blue too, pitch
  unchanged (read in code: it only adds the flag). It also covers sign guesses the switch did not make (2.669, 2.711 in INFER), switch ON only.
- No switch (bug on main), commit `fb17a0308`: Brahms p25 could not save its record (a Subject stored where its text belongs).

## Unset

Byte-identical MusicXML and LilyPond, lane against `origin/main`, decided again from the same saved gather: Litolff p10-11, Brahms p18-19 and
Brahms p24-25. On p24-25 main cannot save the record at all; the check turned that one Subject into text before writing. This also covers
`fb17a0308` alone. The listed registry, flag and sign tests: 232 passed, 4 skipped, unset (and 232 ON before the restart). `staged.check` 255
open on and unset (measured before the restart).

## The open case (not built) -- for Sean

Where the tied note already has the same pitch, nothing is carried, so it stays plain even though the first note's sign is a guess.
Example, Brahms p19, first flute staff: the dotted-quarter chord A-flat and C with a natural before it, tied over the barline. The first A is blue
("A-flat, or is that natural its own?"); the A it is tied to is black. Looking at the print, the natural belongs to the C (our look, not Sean's).
Question for him: should a note tied to a blue note be blue too, even when the doubt changes nothing written there?
Also not carried with the switch unset (main): a sign guess from INFER or a narrowed sign, across a tie (read in code; Litolff p4 shows a chain
of three tied E notes plain on main and blue ON).

## Replay of the answered pages, switch on against off (2026-12-31)

Saved gathers only, no page read of the night kind; the post-pass reader and later stages ran again (`proof: false`). The ON files were made on the
merged tree; the OFF files are the lane's own of 12-30, not made again. Brahms p19 is the file made before the restart.

Pages 1, 4-5, 8, 14, 19, 25 (Brahms) and 1-3, 5, 7-9 (Litolff full-size). `bar_truth`, moved items only:

- Brahms: pitch wrong to right 12, natural wrong to right 3, ties unwritten to right 1, extra wrong to right 1 and right to wrong 1.
- Litolff: pitch wrong to right 12, slashes unwritten to right 1.
- **Right to wrong: 0 but the known Brahms p14 Viola 276** (the note was already half a beat early; it is now a blue F sharp, as printed).
- Judged tiles: the same OFF and ON in every group.

Against the lane's 12-30 ON files, after leaving out evidence row ids: Litolff 1-3 and Brahms 1 identical. New blue from the tie carry: Litolff
p4 3 notes, p7 1; Brahms p3 1, p13 1, p14 1. No pitch changed. Brahms p24 (unanswered) differs only because this round re-ran p25 alone there.

## Not checked in this round

- Unanswered pages were not replayed again (Litolff 4, 6 as whole groups, 10-11 after the fact of the earlier run; Brahms 3, 7, 13, 18, 24).
- The OFF files were not remade on the merged tree (unset identity shown on three saved gathers instead).
- No page read, no whole fast tier, no `staged.check` after the restart.
- The queue scripts of this round are in `library/_manager-reads-1231/l2751/` (machine-local).























