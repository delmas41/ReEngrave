# 2.599 -- a printed natural, sharp or flat reaches its note

STAGED. GATHER `page_accidental_ink.py` (the sign read from its own ink); ADJUDICATE `adjudicate_accidental_owner`
for the signs read and not given to their note (round 2). Written by the manager from the lane's reports (a hook
refuses lane writes of this file); numbers are the lane's unless marked. Branch `origin/lane-2.599`.
Sean, 2026-12-17, by voice: *"Send Elaine out for accidentals"* (ours: send a lane out).

## Round 1 (2026-12-17, Opus; count 2f57fbfbc, build a29f35ec2; nothing landed, switch OFF)

### Cause and process lesson
About a quarter of the losses (33 of 123) are a natural the Litolff plate filled in solid: the little window between
its two uprights is black. The stroke map cuts it into a short top stub, a solid body and a bottom stub. The
sharp-stack finder looks only for sharps and is too short for a natural; and the solid body is held as a HEAD's ink
by the solid-blob rule, which looks at area and fill and never at shape.
LESSON: a GATHER refusal that looks only at size and fill takes a sign's ink for a head. "A notehead is an oval
lying on its side" belongs in the rule, as the musician would say it.
(Manager's: the three earlier traces, 2.495 / 2.559 / 2.577, could not see this on 12 signs; 123 with the kept side
beside them could. A count that stops at "not one fault" on a dozen cases is re-run when the truth grows.)

### The count, both sides (the 12-16 night record and the page raster; no gathers)
The 123 Litolff first losses the bar-truth scorer labels "accidental only" (pp 2, 4, 6, 8, 9, 10), each through the
stages; the same measures on the 185 notes Sean scores right that carry a sign we read.

| first stage where it went wrong | lost (of 123) |
|---|---|
| A. no sign stands before this note (no sign-high ink left of the head; ties and carried signs) | 20 |
| B. a natural filled in to one block, read by no finder | 33 |
| C. other ink no finder reads (12 refused at the seed stroke, 5 silent in the stack finder, 10 held by an earlier claim, 4 no seed) | 31 |
| D. read as a sign, and it does not reach the note (17 bound to another note, 17 owner abstained, 4 bound here and still lost, 1 refused) | 39 |

A filled-in block of any kind: 48 of the lost, 11 of the kept. A filled-in natural: 43 lost, 11 kept -- and the 11
kept are all ones a reader already finds (10 detector-boxed, 1 by its own ink). No sign-high ink: 21 lost, 0 kept.
Set aside: the 20 of group A (Clarinet p4 bar 92 shows no sign and no tie the lane can see: possibly his truth).

### Built, OFF: `OMR_ACCIDENTAL_FILLED_NATURAL` (all in `page_accidental_ink.py`)
THE RULE: a natural is two uprights, the left standing higher and the right hanging lower. Where the print has filled
the window between them it is one narrow black block about a natural tall, its left upright sticking up out of the
top and its right hanging out of the bottom. It stands just left of a notehead, at that head's own line or space, in
the same bar, on the same staff, and is given to that note, written GUESSED (blue).
NEVER from ink an earlier claim holds (barline, word, arc, dynamic, header), a real head's ink or another sign;
never left of the clef; never to a note across a barline or on another staff; never a block with no note at its
height. A page with fewer than 3 naturals already read gives no size to compare against: it abstains, counted.
Sizes come from the page's own naturals (their ink, measured inside the detector's natural boxes).
INK OR BOX: kind ink; size ink; the sign's height and claim ink; which note ink (the head's ink edge and centre) --
BUT TWO BOX STEPS REMAIN: candidate heads are first filtered by their box centre, and the head's staff comes from
its box's cell key. Not finished by CLAUDE.md §4. The cut-offs (height 0.85-1.2 of the page's naturals, 0.35 of a
space off the head's height) are fitted on Litolff: they only narrow. Narrowing a shape that fits two kinds: not built.
New functions: `filled_naturals`, `head_shaped`, `head_at_its_height`, `page_natural_ink`, `natural_size_of_page`,
`block_ends`, `natural_ends_why`, `ink_extent_sp`, `_union_ink`, `_detector_naturals`; wired into `read_page` and
`gather_page_accidental_ink`; claim tag `fused: filled_natural`. Outside the file: two rows in `docs/flags-2026-09.md`.

### Reader-level result (six Litolff pages, OFF against ON on the same inputs; NOT the exported file)
- 36 new naturals: 33 on a note where Sean has a natural; 2 the right sign on a head we place a step off (Cello p8
  bar 238, Clarinet p8 bar 227); 1 where his bar has none -- Viola p6 bar 152, his `Ab3/8*3 G3/8` (answered in a
  batch, "41-80 all correct"). The manager looked at the print: a narrow black block with a stub up at its left and a
  tail down at its right stands before the first note; the next bar has F sharp. ASKED OF SEAN
  (`out/print/2599-r1/viola_p6_bar152.png`).
- Lost signs now read: group B 28 of 33, and 3 of group D. Groups A and C: 0.
- Group B still unread, 5: Oboes p2 bar 21 and Oboe p8 bar 229 (a piece held by the BARLINE claim, whose rectangle
  is wider than the barline's ink -- the holder's fault, reported, not taken); Viola p4 bar 84 (inside the word
  rectangle of *cresc.*); Clarinet p4 bar 102 (1.26 of the page's natural height); Clarinet p8 bar 225 (head 0.39 of
  a space off).
- Signs already read that changed: 0 on six pages. Brahms truth pp 1 and 4: 0 new, 0 changed (its naturals are
  open: nothing filled-in passes).
- Controls from real pixels (`test_accidental_filled_natural_2_599.py`, 12 pass; the manager ran them): three lost
  naturals fail OFF and pass ON; two kept naturals unchanged; never-controls -- a quarter rest, a stem with a flag, a
  stem between heads, fused signs with no note at their height, the natural held by the barline. Each never was
  removed in turn and its control failed. Related accidental tests 316 pass; `staged.check` 246 to 246.
- NOT MEASURED: the exported file (whether ADJUDICATE gives each new sign to the same note); a third publisher
  (Mozart 40 has no cell map); the 33 "right" crops were checked against his truth, not looked at.
MANAGER'S CHECKS: branch and both commits exist; only `page_accidental_ink.py`, its test and data, the flags page
and the benchmark changed; the predicate is OFF unless set; 12 tests pass in the lane's tree.

### Next (round 2, sent)
Group D, the 39 signs read and not given to their note; the two box steps; the groups split by sign kind (32 of the
123 are sharps: is a filled-in sharp or flat the same fault?); one page read OFF and ON for the exported file.
Barline and word claims wider than their ink go to 2.570's list.

### Sean's answer on Viola p6 bar 152 (2026-12-17)
*"a Nat"* -- the boxed mark is a natural; the bar is A natural three times, then G. So 34 of the 36 new naturals
stand where the print has one (the other 2 are the right sign on a head we place a step off), and his bar truth has
a slip at that bar, to be rebuilt by the 2.448 session (`answers.json`, DECISIONS 2026-12-17).
