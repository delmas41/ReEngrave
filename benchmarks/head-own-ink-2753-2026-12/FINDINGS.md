# Probe EK (ROADMAP 2.753): count the ledger lines from the head's own ink

STAGED only. Read-only: nothing under `tools/` changed. 2026-12-30/31. Case book: no -- a probe, and the case book re-runs nothing in GATHER.

- CONVENTION ASSUMED (a): two heads that touch, one above the other, are a third apart. Sean, 12-23: *"I think so. I can't imagine. 4th touching"*.
- CONVENTION ASSUMED (b): the biggest round body of ink where the box looks is the head, or the heads, of that chord. OURS, NOT CONFIRMED.
- WHAT WOULD FALSIFY THEM: two touching heads a fourth apart; a round body that is a dot, a rest or a letter.

## CAUSE

Sean asked of Violin II 224: *"I thought we used the box to get approximate location and then went with ink. Did that not happen there?"*
It happened, and was then thrown away. Since 2.312 the count starts from the head's own ink. On Violin 224 the reader found the whole head
(`out/print/head-ink-1230/1_violin_224.png`), measured it as too tall to be one head, and went back to the box without saying so. The limit it
used is the one for a BLACK head (1.35 staff spaces): the detector had named this half note black. The page's own half notes are 1.45 tall and
this one is 1.50. Horn 169 is the same case. In the other four the ink is two half notes touching: too tall for one head, so back to the box; or
one trimmed piece that passes for a head in the space between them.

CORRECTION TO PROBE EI: "begins at the box's middle" is true only where the ink was refused. The box also still sets the column the lines are
looked for in and the row a line's end is looked for in.

## PROCESS LESSON

Every earlier try asked "where is THE head in this ink?" of ink that holds two heads, or a head and a line. Ask first how many heads the ink
holds. And a rule that is clean on the answered pages is not clean yet: round 4 changed nothing right on them and broke two notes on pages
nobody had looked at.

## WHY RIGHT NOTES BROKE IN THE EARLIER TRIES

From each lane's own FINDINGS and code; not re-run here except where marked (EK).

| try | what it took as the head's ink | right notes it broke, and why |
|---|---|---|
| 2.39 | a standard head drawn round the BOX's middle | Brahms sliver boxes lie on the head's edge: black heads read hollow, 8 of 8 looked at |
| 2.39b | the fullest head-sized window near the box | the fullest window is often where STEM MEETS BEAM: Litolff `glyph/3/0/6/4/3` moved off its head. Place check: 5 new right, 4 old right, the rest not heads |
| 2.41 | the best-filled tilted oval, staff lines erased | other ink is fuller: a tie over the head, a flat, stem and beam, the next head on the stem. Two touching heads fell onto one place |
| 2.248 | ink grown from the box and trimmed; place by distance | Brahms p5 `glyph/5/0/1/5/20`: a bare LEDGER STUB taken as the head. Litolff p6 `glyph/6/1/0/5/4`: half a hundredth over a rounding edge. It measured distance and did not count lines |
| 2.50 | the middle of the white | a line through the head opens the white: 275 of 352 silent, the rest scattered by half a space |
| 2.454, 2.469, 2.494, 2.505 | ink middle, or a stack's two ends, on every head | staff lines cut a stack of half notes into pieces that each look like a head in a space; ties, beams, dynamics spoil the ends |
| 2.312 (ON) | the trimmed ink; box where it is "not one head" | broke none, because it gives up on touching heads. That silent give-up is today's loss |
| 2.576 | a line through the white | 2 right hollow heads of 5 moved (Clarinets 21, Violin I 45) |
| 2.593 round 1 | ink in the head's rows | nine black heads: beam or slur crossing, stem, another voice's head, all taken as the head |
| Probe DF 7, 10 | each hole, or the white's height | the upper head's white is open at the right and runs into the lower head's: 4 to 6 right notes in every form |
| EK round 1 | today's trimmed ink with no way back to the box | 92 right notes (EK). 52 are two heads touching, read as one head between them |
| EK round 1 | the round ink taken whole | 159 right notes (EK): 92 stacks of two or three; 56 more whose height fits no stack |

THE PATTERN. One ink situation accounts for most of it: **the ink is a head joined to something else head-sized or line-thick, and the try
returned one middle for all of it.** Litolff joins heads a third apart by a ledger line; Brahms joins black heads a third apart directly.
GONE: raw data for 2.39 to 2.50 was not found; those rows rest on the lanes' own words.

## THE THREE LINES (6.8)

### 1. One ink situation, both ways
"The head's own ink is not one head, so the reader goes back to the box", by the reader's own rule (`ledger_grid.head_ink_box`), on every note
beyond the staff he has answered. Fourteen pages: Litolff 1, 2, 3, 5, 7, 8, 9; Brahms 1, 4, 5, 8, 14, 19, 25.

| | lost | right |
|---|---|---|
| Litolff | 8 of 15 | 162 of 890 |
| Brahms | 1 of 7 | 180 of 1,064 |

With the stacks the reader wrongly passed as one head (Flutes 54, one of Bassoon 298): Litolff 10 | 169, Brahms 1 | 189. Lost notes are the
ledger's first losses (2.601); one, Violin 95, is an open question about the record: the page shows a line through that head.

WHOSE INK (`claim_readout ink`): on the 6 notes read, the round ink is held by notehead, stem and ledger line only; in two, about a third is held
by nobody. On 116 right notes checked, 13 have a twentieth or more held by another mark (flag 7, dynamic 3, rest 2, word 1); none moved.
NOT checked: Litolff 8 and Brahms 1, 8, 14, 25. This list was made with round 4's rule, which answers more notes than round 5's.

### 2. The rule, in a musician's words (OURS)
*The box says where to look. Fill in the white of the heads and take the lines, stems and slurs away: what is left is round ink. If it is as
tall as one head on this page, it is the head. If it is as tall as two or three heads a third apart, it is that many heads, and each box is the
head it stands in order for. The ledger lines are counted to the middle of that head.*
NEVER where the ink is some other height. NEVER where it ends on a ledger line (a head resting on a line is taller by the line). NEVER where
there are fewer boxes than heads. NEVER where two marks stand side by side. NEVER on one head the reader already took from its own ink. There,
today's answer stands.

When the head touches: another head -> counted as above; a ledger line through it -> part of the round ink, no harm; a ledger line at its end ->
silent; a stem or slur -> thinner than half a space, falls away; a second or an accidental beside it -> silent.

INK: how many heads, their height, middle, the lines. BOX: where to look, which head of a stack, and the reader's first question whether the note
is beyond the staff at all. SIZE: the page's own black and half heads. Numbers of ours, chosen on these pages: half a staff space for "round",
half a line's thickness of tolerance, a third = 0.95 to 1.15 staff spaces, side by side = wider than 1.75.

### 3. The dry run
The harness first: today's reader re-run gives the filed answer on 4,206 of 4,209 far heads; the other 3 have no filed row and get no place.

| round | what it asked | reads | right changed | what was wrong |
|---|---|---|---|---|
| 1 | no way back to the box | 4 | 92 | two heads read as one between them |
| 1 | the round ink whole | 6 | 159 | the same |
| 1 | split by height, nearest head, every head | 4 | 10 | a line's thickness allowed; box on the join |
| 1 | the same, only where today goes back to the box | 3 | 4 | one box over two heads; a fused line |
| 2 | strict height; boxes in order; only where today goes back | 2 | 0 | too narrow |
| 3, 4 | every stack; taller window; cut a fused line off | 5, then 6 | 0 | on six unseen Brahms and Litolff pages: 2 right notes broken, 2 notes of the staff below counted to the staff above |
| **5** | **round 4 without the cut; silent where the ink ends on a line** | **6** | **0** | -- |

READS 6: Violin 224, Horn 169, Flutes 54, Flutes 55, Bassoon 298 twice. The ledger hangs 11 more losses on these. All are Litolff; Brahms 0.
Bassoon 298 is counted as a chord: the record pairs our two notes crosswise, and the ink gives E flat and C, his two notes.
CHANGES 0 of 1,954 right notes. It answers 127 of them: 124 at his place, 3 as today's count, which a later step already corrects.
INVENTS 0: it adds no note. Two extra boxes standing on Flutes 55 and Bassoon 298 move with their heads.

LEFT of Probe EI's eight: Oboe 102 (one box over two heads; `6_oboe_102_still_lost.png`) and Flute 168 (its ink ends on a line).

WITH 2.727 ON (`OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE`): identical, 0 of 2,021 heads differ on Litolff 7, 8, 9 and Brahms 4, 5. The switch
acts at the staff's edge, this rule beyond it.

CONTROL INSIDE THE STAFF (it can fail, and does): all 5,030 heads he has answered inside the staff, placed by the middle of the round ink taken
whole: 1,375 land elsewhere. Where the ink is told to be one head: 2,651 at his place, 14 elsewhere. In 11 of the 14 the box's own middle is
off by the same amount (a clef difference in the join, not the ink); the other three are Litolff Violin II 24, Clarinet 94 and Horn 252.

UNSEEN PAGES (no answers of his; the agent's own look only). Litolff 4, 6 and Brahms 3, 13, 18, 24 broke round 4 and so shaped round 5.
Then, with round 5 frozen, three pages nobody had looked at (Brahms 0, 7; Litolff 0): it answers 43 heads, all Brahms, each at the place today's count
gives; it moves none, and is held back on 22. That is agreement with our own reading, not proof. Litolff 0 has nothing for it to answer, so on
Litolff the rule has no unseen test that could have failed beyond pages 4 and 6 (8 answers, none moved).

### 4. The smallest change, alone (`scripts/named.py`)
*A half note is measured as a half note even when the box calls it black: if the round ink shows white inside, use the page's half-note height.*
Nothing else changed; today's reader otherwise. Reads 2 (Violin 224, Horn 169), changes 0 right, invents 0. Right notes named black with white
inside: 109 (Litolff 32, Brahms 77); on 60 of them the page has no half-note height on file, so nothing is asked, and the other 49 stay put.

## CAN IT BE A LANE

Small, and one publisher: X = 6, Brahms 0. Lane 2.752 (same print, blue) already covers 5 of the 6 by its own row; only Horn 169 is new. What
this adds is the cause: read from the note's own ink, not borrowed from a neighbour. OUR VIEW: not a lane of its own for size. The smallest
change (section 4) is a one-condition fix that reads the note Sean asked about; it could ride with another GATHER lane on this reader. The
go-back to the box is silent today and should at least be filed as such.

FOR THE LEDGER: one box standing on two touching heads means a note is MISSING, not only misplaced: Oboe 102 (F), Flute 109 (B flat), Brahms
Flute 490 (C). Three seen; not counted across the pages.

## NOT VERIFIED
- Raster re-reads only. No export, no ADJUDICATE to EXPORT run, no judged replay, no page read.
- Records: `l2726/reads/saved`, gathered 2026-12-30 from lane 2.726's tree, switches unset; its commit could not be read from here.
- The numbers were chosen while looking at the answered pages. No third publisher.
- Head heights come from the page's boxes (`page_size`), so "as tall as a head" is still a box measurement.
- Scripts are in `scripts/`; they read scratch pickles and will not run without them.
