# Probe EM (ROADMAP 2.760): what would turn blue to black

STAGED path. Read-only: nothing in `tools/` changed, no page read, no gather. 2026-12-31 / 2027-01-01.
CONVENTION ASSUMED: accidentals in different parts at one beat agree in sounding pitch. WHAT WOULD FALSIFY IT: a bar where they do not (chromatic, bitonal). NOT CONFIRMED as a reason for black.

## Cause and lesson

Blue is mostly right: 796 of 867 judged blue notes and rests (Brahms 299/335, Litolff 497/532). Some of it is blue because of colouring, not doubt: a guessed tie or slur paints its whole note. The doubt that IS real has two main sources: which accidental, and which line or space on Litolff's half notes.
Lesson: a right rate by itself does not separate. "An accidental we are unsure of" is right 189 of 205 and still holds 16 wrong ones; only a second witness separated them.

## What was read

- Files: `library/_manager-reads-1231/landing/*.unset.musicxml` (tree 8aa37a330) for Brahms p1 4 5 14 19 and Litolff full-size p1 2 3 5; `library/_manager-reads-1230/unset/` for Brahms p8 25 and Litolff p7 8 9, whose 12-31 read was not finished. Two trees in one count.
- Robustness: the 12-30 read with 24 switches ON (`allon`). Nineteen switches went ON in main after these files; `allon` is the nearer picture of today.
- Judge: `tools.omr.staged.bar_truth`. "Right" = pitch and value both right (ties scored apart). "Black, wrong" baseline by the same rule: Brahms 90 of 3,870 notes (2.3%), Litolff 87 of 3,360 (2.6%).
- Whole rests the slice wrote as `whole` are taken as right: the slice has no meter. An effect of cutting pages out, in both arms.
- Scripts: `library/_manager-reads-1231/probeEM/` (`em_notes`, `em_pages`, `em_sign`, `em_ctrl`, `em_gain`, `em_marks`, `em_wedge2`, `em_slur`, `em_crop`).

## Blue notes and rests by cause (B = Brahms page, L = Litolff page)

| why it is blue | B1 | B4 | B5 | B8 | B14 | B19 | B25 | L1 | L2 | L3 | L5 | L7 | L8 | L9 | Brahms right/judged | Litolff right/judged |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| which accidental | 23 | 25 | 8 | 6 | 20 | 52 | 18 | 11 | 11 | 6 | 16 | 5 | 1 | 8 | 138/147 | 51/58 |
| line or space: half note |  |  |  | 2 | 1 |  | 1 | 14 | 23 | 14 | 11 | 29 | 11 | 20 | 2/2 | 121/122 |
| only an arc at it is guessed | 2 | 2 | 4 | 3 | 5 | 2 | 5 | 12 | 3 | 18 | 2 | 4 | 4 | 20 | 20/20 | 62/62 |
| note kept on stem-end ink | 2 | 4 | 3 | 3 | 2 | 1 | 6 | 7 |  | 7 | 13 | 9 | 2 | 14 | 18/19 | 48/52 |
| two or more doubts | 1 | 2 | 4 | 4 | 5 |  | 2 | 4 | 11 | 10 | 13 | 8 | 3 | 6 | 15/17 | 47/55 |
| line or space: black note |  | 1 | 2 | 1 |  |  | 2 | 4 | 7 | 6 | 9 | 10 | 11 | 6 | 4/6 | 51/53 |
| other | 2 |  | 2 | 3 | 4 | 2 | 4 | 4 | 2 | 18 | 2 | 2 | 2 | 3 | 6/13 | 30/32 |
| line or space: near steps | 1 | 4 | 3 | 5 | 3 |  | 2 | 2 | 1 | 5 | 2 | 3 | 1 | 3 | 16/17 | 14/17 |
| rest (any reason) | 2 | 2 | 1 | 4 | 1 | 2 | 3 | 4 | 1 | 4 | 4 | 2 |  | 3 | 13/13 | 18/18 |
| far note, ledger lines unread | 1 | 1 |  |  | 1 | 1 | 1 | 8 | 3 | 3 | 1 | 6 | 2 | 3 | 4/5 | 18/26 |
| stem shared with its chord | 3 | 5 |  |  | 2 | 5 | 2 | 1 | 2 |  | 1 |  |  | 2 | 17/17 | 6/6 |
| pitch taken over a tie | 1 | 1 | 2 | 1 |  | 2 |  |  | 5 |  |  |  | 2 | 1 | 6/6 | 8/8 |
| flags or beams unclear | 2 | 4 | 1 |  |  | 3 | 2 |  |  |  |  | 1 | 1 |  | 10/12 | 2/2 |
| which accidental (chosen) | 1 |  | 3 |  | 1 | 5 |  |  |  | 3 | 1 |  |  |  | 6/10 | 4/4 |
| dot from its chord |  | 3 | 10 |  |  | 1 |  |  |  |  |  |  |  |  | 14/14 | 0/0 |
| which voice |  |  | 5 |  |  | 2 |  |  |  | 1 |  | 4 | 1 |  | 5/7 | 6/6 |
| length without a stem |  | 1 |  |  | 2 |  | 1 | 2 |  |  |  |  | 3 |  | 0/4 | 5/5 |
| accidental from another staff |  |  | 1 |  | 3 | 2 |  | 1 |  |  |  |  |  |  | 5/6 | 1/1 |
| line or space: other |  |  |  |  |  |  |  | 2 |  |  | 2 | 1 |  |  | 0/0 | 5/5 |
| all | 41 | 55 | 49 | 32 | 50 | 80 | 49 | 76 | 69 | 95 | 77 | 84 | 44 | 89 | 299/335 | 497/532 |

890 in all. 23 are not in a bar he has answered (20 of them Brahms p8). A manager's count of "blue marks" is larger: it also counts blue arcs, staccatos and words.

Other blue: arc elements 86 Brahms, 139 Litolff; articulations 67 and 1; words, dynamics and our own labels 132 and 118.
- Blue ties, judged at the note they start from: 53 of 53 right (Brahms 9, Litolff 44).
- Blue solid slurs: Brahms 5 right, 0 wrong, 21 "seen near his"; Litolff 7 right, 4 wrong, 14 "seen near his". Too few; they stay blue.

## Ideas, ranked

### A. Colour the arc, not the note (accidental blue)
- Rule: a doubt about a tie or slur is a doubt about the arc; the notehead under it keeps its own colour. Never where the note's own pitch, sign, value or owner is guessed, or its pitch was taken over the tie.
- Witness: none needed; the note was read by itself. His words, 12-31: *"blue is only what we are guessing (with confidence)"*.
- Where: `tools/omr/staged/export.py` `mark_guessed_note_xml` colours the whole `<note>` for any guess; 2.593 r8 later gave the arc element its own blue, and the note's colour stayed.
- Dry count: 86 notes go black: 82 right, 0 wrong, 4 not judged (Brahms 20/0/3, Litolff 62/0/1). With 24 switches ON: 144 notes: 135 right, 3 wrong, 6 not judged. All 3 wrong are Brahms under one rule, `arc_goes_to_the_staff_whose_notes_it_reaches` (glyph/5/0/5/5/1, 8/0/3/3/17, 14/1/7/4/0); they are wrong for their own reasons, and the rate (3 of 138) is about that of black notes.
- Cost: those 3 wrong notes would lose a blue that was there by luck.
- Also: our reason words in blue ("tie: the other note of a held chord...", "tie or slur: follows a guessed note") repeat what the blue arc already says: 14 Brahms, 57 Litolff printed labels of this kind. Whether to keep them is his choice.
- Proof of reach (one hour): replay the colouring on the saved `allon` files, list every note whose only guess is an arc, and check none carries another guess or a red bar. Brahms and Litolff both.

### B. The same accidental, printed on another staff at the same beat
- Rule: we see an accidental on this note but are not sure which; another instrument has the same sounding note, with that accidental printed and read in black, at the same beat: then it is that accidental. Never from the same bar alone; never where no sign was seen on the note itself; never from a blue witness; transposing parts compared as they sound.
- Witness: another staff's own ink. Independent of this sign's ink, though not of the same engraver or of a beat we misplaced.
- Dry count: signed notes Brahms 81 black right, 0 wrong, 2 not judged; Litolff 21 right, 0 wrong. With the notes that only carry that sign on through the bar: 112 and 34 right, 0 wrong, 2 not judged. ON arm: 110 and 35 right, 0 wrong. (18 more keep a second doubt and stay blue.)
- It can fail, and says so where it should: 15 wrong blue signs on their own notes; none has a same-beat witness, 4 have one in the same bar, 11 have none. Black signed notes wrong with such a witness: 2 of 1,039, and neither is a wrong sign (one invented head, one wrong line).
- Limits: I chose "same beat" after seeing both, on these 14 pages (his 12-25 ruling already had it). In 37 of the 115 cases the same letter is also heard otherwise in that bar; all 37 judged are right, but this is the chromatic case he warned about. Transposition is missing for some parts in these slices, which hides witnesses. 0 wrong of 146 does not prove 0: the 95% floor is about 97%.
- NEEDS HIS WORD. 12-15 *"Not always"*; 12-23, about line or space, *"Keep it blue - As harmony gets more complex..."*; 12-25 he allowed another staff to give a BLUE sign. The difference to put to him: here the note has its own printed sign; the other staff only confirms which. His 24 tiles of 11-26: 22 of 24 right, the 2 wrong were not accidentals at all.
- Question: "We see an accidental on this note but are not sure which one. Another instrument has the same note with that accidental, printed clearly, at the same beat. May we write ours in black?"
- Proof of reach: run `em_gain.py` unchanged on answered pages not used here (Litolff p4, 6, 10), and on a chromatic page; it must give 0 wrong.

### C. A sign whose own ink names it
- Rule: the ink itself has a sharp's or a natural's shape. Never a flat; never where the ink is unclear.
- Dry count: sharps and naturals Brahms 68 right 0 wrong, Litolff 16 right 0 wrong. With flats: 81 right 2 wrong, 21 right 0 wrong. Those 2 wrong are one printed natural read as a flat (Brahms p1 Cello bar 9, crop 5) and the note it carries to.
- Brahms p8, 25 and Litolff p7-9 have no record here, so they are not in this count. Largely the same notes as B: do not add them.
- Prior work: Probe CB (loss-ledger-2601 FINDINGS) closed a like idea: on a third publisher (Novello) 5 of 5 "naturals" were sixteenth rests. So C needs a third publisher before anything; B does not lean on this shape.

### D. A note on its chord's stem
- Rule: the note stands in a chord on one stem; the line that confused us was a sharp's or natural's leg beside it. Never where two stems go opposite ways.
- Witness: the chord's stem, his 12-25 ruling (one stem = played together).
- Dry count: Brahms 17 right 0 wrong; Litolff 6 right 0 wrong. 23 is a small number. Proof of reach: the same count on the other answered pages and the movement reads, plus a list of every head where a sign's leg was set aside and the note was wrong.

### E. Litolff's half notes, line or space
- Rule: the half note looks like this page's other half notes on that line or in that space.
- Dry count: Litolff 121 right, 1 wrong (p9 glyph/9/1/1/10/12: printed F sharp, written F; the place is right, the sign is missing). Brahms 2 right, 2 not judged.
- The biggest single block of Litolff blue, but there is NO second witness: it is the same ink looked at twice, and effectively one publisher. By rule 4.7 that narrows, it does not decide. Needs about 40 tiles or a third publisher first. Another staff agreeing may not be used: 12-23 *"Keep it blue"*.

A, B and D together: Brahms 149 black right, 0 wrong, 5 not judged; Litolff 102 right, 0 wrong, 1 not judged. That is 257 of 890. ON arm: 177 and 126 right, 3 wrong (A's three), 8 not judged.

## Tried and not good

- Same accidental anywhere in the bar: would blacken 4 wrong Brahms signs for 4 right.
- Staccato wedges (blue: wedge or dot?), using other staves at the same beat: where only wedges stand elsewhere, 30 right, 7 wrong (all Brahms p25 Horn bar: he has dots). Stays blue.
- Note kept because a stem ends on it: 66 right, 5 wrong. Black note's line or space on a second look: 55 right, 4 wrong. Near steps: 30 right, 4 wrong.
- Two blue signs agreeing with each other: 13 right, 0 wrong, 2 not judged; but never from a blue witness (12-25).

## What must stay blue

- Far notes whose ledger lines we could not read: 22 of 31 right.
- Signs with unclear ink and no witness; two signs that both fit; a length read without a stem (Brahms 0 of 4).
- A pitch taken over a tie from a guessed note (14 of 14 right, but it is as sure as its source).
- Anything the bar sum chose, a dot supplied from other parts, and every INFER collapse: rule 4.3, his rulings. Not reopened here.
- Line or space confirmed only by harmony (12-23).
- Arcs themselves, wedges, clef and key guesses.

## Words and dynamics (small counts)

Blue dynamics read whole: Brahms 7 right 5 wrong, Litolff 16 right 1 wrong. Words taken from a sister staff: 13 right 5 wrong (1 mixed), 4 right 1 wrong. Dynamics spelled from their letters' ink: 4 and 7 right, 0 wrong; letter mold by players: Brahms 10 right, 0 wrong. The last two are worth a look once there are more of them.

## Crops (`out/print/blue-to-black-1231/`, box = the blue note; each opened and checked)

1. `1-arc-only-litolff-p3-oboe.png`: A. Plain half note A, blue only for its tie.
2. `2-arc-only-brahms-p5-violin.png`: A. Lower E flat of a held chord.
3. `3-same-sign-litolff-p2-violin.png`: B. A natural in Violin 2, printed in Violin 1 above at the same beat.
4. `4-same-sign-brahms-p4-oboe.png`: B. Oboe B natural with broken ink; flute has the same above.
5. `5-must-stay-blue-brahms-p1-cello.png`: printed B natural, we wrote B flat; no witness at that beat.
6. `6-must-stay-blue-litolff-p1-violin.png`: an eighth rest read as a sharp; no witness.

## Not checked

- The 12-31 reads of Brahms p8, 25 and Litolff p7-9, and today's main with nineteen more switches ON.
- Any page outside the 14, any third publisher; `judged score` tiles were not replayed. No pipeline code was run.
- Crops: my look at six print crops and a sheet of twelve (half notes, chord stems, stem ends), not every case.

## 2.761: the arc rule built (`OMR_CURVE_DOUBT_LEAVES_ITS_NOTE_BLACK`, OFF). STAGED. 2027-01-01

Cause: not a limit of MusicXML or LilyPond. A guessed tie or slur was carried on the NOTE's guess record, `mark_guessed_note_xml` (and `lilypond._lily_event_status`) colour a note for ANY guess, and 2.593 r8 later gave the curve its own colour without taking the note's away. A wiring shortcut. Lesson: when a colour moves to a new element, check who still paints the old one.

Rule: a note is blue only for a doubt about the note; a doubted tie or slur colours the curve. NEVER: a note with a doubt of its own; a pitch that came to it over the doubted tie; a curve that would then be coloured nowhere. A chord's slur is drawn blue on the chord's first note. The record keeps its candidates as `reengrave:curve-guessed`.

Measured: saved records of the 14 answered pages re-decided on this branch (Brahms p8, 25 from the 12-30 gather), export OFF against ON. Notes blue to black: Brahms 50 (43 right, 2 wrong, 5 not judged), Litolff 69 (69 right). `bar_truth compare`: right to wrong 0, right to gone 0 on all 14 pages. No curve lost a colour; 5 slurs on chords' first notes gained blue. The only other differences in the files are the note colour and the record's label. Unset: MusicXML and LilyPond byte-identical to origin/main on `lit45` and `bra01`.

Wrong, both under `arc_goes_to_the_staff_whose_notes_it_reaches`, neither with any doubt of its own filed (so the warning is now lost):
- Brahms p5, Horn bar 47 (his 84), C4 (tie): a note he does not have on that beat.
- Brahms p14, Violin bar 39 (his 277), B5 for B flat 5 (slur): the flat not read.
The probe's third (Brahms p8 Bassoon bar 25) stays blue.

Stays blue although only a curve is named (12 notes): 7 where the named curve is not written on the note (Brahms p8 Bassoon 25, 26; Litolff Clarinet 46, Trumpet 95 twice, Horn 56, Horn 106); 5 where the note's pitch came over the doubted tie (Brahms p25 Flute 28; Litolff Oboe 90, Clarinet 57, Oboe 106, p7 bar 62). The first group is a fault of its own: a doubt about a curve that the file does not draw.

Not done: our blue reason words beside the curve are unchanged. LilyPond colours one slur and one tie per event (as before). Sibelius was not opened: the file carries `color` on `<tied>` / `<slur>`; what Sibelius keeps on import is not checked.

Files: `library/_manager-reads-1231/l2761/` (`replay.py`, `score.py`, `out/`).
# Lane 2.762 -- the sign another part prints, and the leg beside the chord's stem (built OFF, 2027-01-01)

## Cause
A sign we see but cannot name is blue because only our own ink was asked. Rule A asks one more witness: another staff's own
printed sign, on the same sounding letter, at the same beat. Rule B: a note was blue for a doubt between two stems where the
second upright is a leg of the sharp or natural beside the chord.
Process lesson: the one "wrong" note is a scorer row about the rest before it; read the bar before calling a sign wrong.

## The rules
A. `OMR_SIGN_FROM_ANOTHER_PART` (OFF). Stage EVALUATE (`confirm_sign_by_another_part`); EXPORT drops the which-sign doubt.
Never: another beat; no sign on our note; a guessed or undecided partner; two partners that disagree; the same ink; an unknown
transposition; after 1900 or year unknown; against our own decided reading. Names the page fact: docs/page-facts.md section 1,
2027-01-01. Why the witness counts: it is a different staff's own sign in different ink; it is read by the same reader from the
same raster, so it is not a second source in the page-facts sense.
Values: sign = ink; beat = box (head x); letter = the pipeline's pitch verdict; transposition = staff identity; year = catalog
publisher year (Litolff 1870) or dossier composer period (Brahms: "romantic", no engraving year on file).
B. `OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM` (OFF). Decided where the guess is assembled (EXPORT); the stem chosen does not change.
Never: another head on that upright; an upright not the length of the sign's own legs; a kept stem that only nearly touches.
Upright, join, length = ink; the sign's box only says where to look.

## Measure (14 answered pages, saved records re-decided, no page read, ON against unset)
Judged right->wrong 0 and unwritten->wrong 0 on all 14 pages, each switch alone and both. No pitch or accidental changed.
Nothing outside a <note> changed. Unset export equals origin/main's (rg attributes aside for Brahms) on Litolff p4-5 slice and
Brahms p1.

Blue to black, right / wrong / not judged:
A alone: Brahms 87 / 1 / 2 (p1 10, p4 18, p5 5, p8 0+2 not judged, p14 11+1 wrong, p19 33, p25 10); Litolff 19 / 0 / 0
(p1 1, p2 9, p3 5, p5 3, p9 1).
B alone: Brahms 13 / 0 / 0 (p1 2, p4 5, p14 1, p19 4, p25 1); Litolff 2 / 0 / 0 (p1 1, p5 1).
Both: Brahms 100 / 1 / 2; Litolff 21 / 0 / 0.
Some further notes lose this doubt and stay blue for another reason (both on: Brahms 2, Litolff 6; all on right bars).

Wrong: Brahms p14 Viola bar 273, B natural: the sign is right by his bar ("Bn4"); the scored error is the eighth rest before
it, which we do not write. The note was blue before and is black now.
Not judged: Brahms p8 two G flats (parts 1 and 8, bar 45).

Octave: the rule takes the same sounding letter in ANY octave. Of the changed notes, partners only in another octave: Brahms 27,
Litolff 13, none judged wrong. Litolff p2 Violin II (the probe's lead case) is one of them. NOT put to Sean yet.

## Tried before
2.669 rule 2 supplies a BLUE sign where none is seen (ON); this confirms a SEEN one and writes it black. 2.486 letter doubt;
2.751/2.752 sign at the note's height / same print. His warnings: 12-15 "Not always", 12-23 "Keep it blue" (harmony), 12-25
chromatic music must work.

## Tests and checks
`tests/test_sign_from_another_part_2_762.py` (19, real record rows). 78 files with both switches ON: 1748 passed, 2 failed
(data-flow page stale; evaluate order list), both fixed and re-run. `staged.check` with switches ON: open 254, ok; a copy of
origin/main also counts 254.

## Not checked
No gather or page read. Brahms p25 was replayed from the 12-30 all-switches record, so its base differs from the other pages.
`judged score` not run (the rule changes no value in the record). The whole fast tier not run. No answered pages exist outside
these 14 (the pocket pages are not used). Litolff string staves with no name in a slice have no known transposition, so A does
not fire on them there; how many notes that or a disagreeing partner blocked was not counted.

## Lane 2.762 round 2 -- an octave partner names the sign and stays blue (Sean 2027-01-01, "Pre 1900 yes in blue"). STAGED, same switch, OFF

Cause: round 1 let a partner in any octave write the note black; he allows black only for the same sounding pitch.
Process lesson: the partner's own sign must be read, not guessed -- the first replay turned a right A natural into A-flat
(Litolff p5 bar 170) from a partner whose flat was itself a blue guess.

Rule: same sounding pitch and beat -> black; only octaves -> the sign is named (INFER takes it where it was left open,
candidates kept) and the note stays blue; partners that disagree, or a guessed partner -> nothing.

Measure (14 answered pages, saved records re-decided, no page read, ON against unset), right / wrong / not judged:
- Black (same pitch): Brahms 48 / 1 / 1 (p1 4, p4 8, p5 3, p8 0+1 not judged, p14 3+1 wrong, p19 22, p25 8);
  Litolff 9 / 0 / 0 (p1 1, p2 3, p3 5).
- Named, still blue (octave): Brahms 40 / 0 / 1 (p1 6, p4 10, p5 3, p8 0+1, p14 8, p19 11, p25 2);
  Litolff 13 / 0 / 0 (p2 8, p5 3, p9 2).
- Judged right->wrong 0. The one wrong black is Brahms p14 Viola bar 273 (as in round 1: the sign is right by his bar, the
  scored error is the rest before it, which we do not write); it was blue before.
- Written file: no pitch and no <accidental> differs on any of these pages. The octave case changes only the record, plus
  one Litolff note whose blue guess now gives the partner as its reason (right).
- Unset export is byte-identical to origin/main (6f360c063) on Litolff p5 slice and Brahms p1 slice.

Year: no engraving or publication year for imslp317803 is on file (library sidecar, catalog, dossier). Brahms fires only on
the composer's era, filed on each row as "year from the composer's era, not the print (romantic)". Page 1 prints the work's
first publication (1877), not this edition's engraving. DECISIONS 2026-12-29 says the engraving year counts; if this
complete edition was engraved after 1900 the rule must not fire on it. The year needs asking.

Checks: 278 passed (this lane's tests, flag, flow-map, infer, capture, reach, ink-rules, evaluate-order);
`staged.check` switches ON 255, and origin/main also counts 255.
Not checked: no gather or page read; whole fast tier; `judged score`; pages outside these 14.
