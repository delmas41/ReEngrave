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
   - Brahms p25 (his truth; none of the 18 there): 122 right signs read, 18 silent, 0 changed, 0 invented.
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
