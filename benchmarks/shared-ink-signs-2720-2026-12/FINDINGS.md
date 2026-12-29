# 2.720 probe: a note and a sign that touch share the ink (read-only, nothing built)

STAGED path. Boxes and claims: page gathers of 2026-12-27. Written files scored: main as of 2026-12-28 (after landing run 16; Brahms pages 1 4 5 19 25 from the 2.698 arm with its switch on).
Truth: Sean's 13 pages (3829 notes Litolff, 3467 Brahms). Every "by look" is mine, not Sean's.

## Cause, and the process lesson

**Touching ink is a real cause, but of one note.** Litolff p3, violin, bar 95: the flat printed after the B flat touches it. The page's stroke map holds the flat and most of the head as ONE stroke (3742).
The boxed-sign reader claims that stroke; `not_a_note_first.note_keeps` asks "does the head have a stroke besides the sign's?", finds none, and calls the head the sign read a second time. The head gets no row and is refused `claimed_by:accidental`.

**The same refusal loses two more notes where there is NO sign.** Litolff p9, viola, bar 295: two stacked heads (E flat 3, C3) on one stem were claimed as a filled-in sharp (`page_accidental_ink`, `sharp_stack`).

**Lesson.** The never was asked by counting strokes, not by looking at the shape; where the map fuses two marks into one stroke, counting strokes cannot see the second mark. And the gate that refuses heads (`ink_owner.ask`) already treats shared ink as both marks', as long as the head has its own row: the rule is mostly in the code already.

## Proof line 1: one ink situation, both ways

A real sign and a real notehead whose ink touches (staff lines out), found by box pairs plus a look at every one, and a look at all 151 bars of the 13 pages holding a lost or extra note.

| | touching notes scored | right | not right | lost BY the touching |
|---|---|---|---|---|
| Litolff | 18 | 16 | 2 | **1** (p3 B flat; the A flat after it falls with it) |
| Brahms | 20 | 19 | 1 | **0** |

About a third of these touch only through a ledger-line stub or a hairline. Two more Brahms p19 places are outside his covered bars, and one (p4 bar 66) is a blot, not a note.

The other two losses at touching places have another first cause:
- Litolff p5, oboe, bar 168, A5: the head's only box is filed under the flute's bar and refused as the neighbour staff's; its ledger count did not fit; the oboe's own bar has no box for it. No sign claim holds its ink.
- Brahms p25, bassoon, bar 472, F sharp 3 written F3: the sharp WAS read by its ink and is carried as the second candidate; its weak box (0.30) kept it from being tied.

Comparison, notes with a printed sign (touching or not): Litolff 13 of 401 not right (3.2%), Brahms 28 of 730 (3.8%). All notes: 2.3% and 3.0%.
At touching places 3 of 38 are not right (expected about 1.4 at the ordinary rate): too few to call a difference, and only 1 of the 3 is the touching.

Also looked at:
- Litolff p5, violin, bar 168 (F sharp written F, three notes): the sharp runs into the FLAG of the note before it, not into a head.
- Brahms p4, clarinet, bar 66 (extra G5): a round blot touching a sharp is read as a head. His answer has no such note. Sharing would not remove it.
- **Brahms p14, viola, bar 273: not this cause.** The eighth rest is printed against the treble clef and has no box, so the chord D5+B4 is written half a beat early. In the 12-28 "heads first" test it came right by accident: the natural of the staff ABOVE was read as a sixteenth rest and filled the gap.

## Proof line 2: the rule in a musician's words, with its never

A notehead that touches a sign is still a notehead when its whole round shape is there and at least half of that ink is its own; the ink they share belongs to both. NEVER a head made from a sign: the clotted lower half of a sharp or natural, or a flat's bowl, is not a note.

The "at least half" is OUR number. It was needed because of the two controls below and has nothing else behind it.

## Proof line 3: the dry run

Shape asked with the existing reader `ink_shape_layer.read_page` (fits all boxed marks together, shared ink allowed). Asked only where the rule would act: a head box lying on ink a sign holds, with no head row of its own.

| | sign claims | head boxes asked | whole shape | whole and half its own |
|---|---|---|---|---|
| Litolff, boxed signs | 167 | 2 | 2 (p3, one note) | 2 |
| Litolff, unboxed signs | 16 | 3 | 3 (p9, two notes) | 3 |
| Brahms, boxed signs | 930 | 11 | 0 | 0 |
| Brahms, unboxed signs | 77 | 22 | 3 | 1 (p1, a note already written right) |

**By shape alone the never BREAKS twice**: Brahms p1 `glyph/1/0/0/1/26` (clotted natural, 92% of a head, 39% its own ink) and Brahms p19 `glyph/19/1/8/3/17` (clotted sharp, 90%, 35%). The real heads sit at 66 to 78%. With the half rule: 0 invented.
Whether those two would reach the written file was not run.

Run through all stages and export, head rows added by hand to the saved gather:

| page | notes that come right | right ones changed | invented |
|---|---|---|---|
| Litolff p3 | 2 (B flat 5, A flat 5) | 0 | 0 |
| Litolff p9 | 2 (E flat 3, C3) | 0 | 0 |
| Brahms | none to run | - | - |

Both bars become fully right; their other notes go from blue to plain. **Reads 4 notes on Litolff, 0 on Brahms; changes 0 right; invents 0.**

Controls:
- (a) signs with no note on them: the table above; only the two clotted signs break, and only without the half rule.
- (b) real heads under a wrong sign box: Brahms p10 `glyph/10/0/6/2/6` has its own head row and no sign claim holds it, so the rule never asks. But the shape reader calls its ink a flag, so it would not have saved it. Brahms p25 `glyph/25/0/3/4/26` is a second box on a note already written right.
- The shape reader must never be used to REFUSE: it fails to find the head on 207 of 3742 right Litolff notes and 372 of 3364 right Brahms notes.

Sean's judged answers: `judged score` on p3 and p9, before and after, with `--doc litolff` and `litolff-fullsize`: no answer changed. A weak check: only 20 answers could be placed on these two pages over the two sets (12 right, 7 wrong, 1 abstained, the same before and after). No Brahms page changes, so none was run.

## Which piece would carry it

ONE change, in `page_heads.file_one_claims`: today a head whose strokes are all held by an earlier claim files no row; it would file one naming the shared strokes when its shape is whole and half its own. The sign's claim stays as it is (tested so on both pages) and `ink_owner.ask` needs no change.
It would replace `note_keeps`' stroke-counting twin test as the judge of "same mark read twice". The shape reader runs AFTER the page heads today, so its head fit would have to come earlier; it takes roughly 35 to 150 s a page here with three running at once.

## What failed or is not known

- Touching pairs were found from boxes and claims. A touching note with no box at all would show only among the 151 lost bars, which I looked at.
- The half rule rests on 3 real heads against 2 clotted signs. No third publisher.
- The hand-added rows stand in for the change; the change itself was not written.
- Accidental refusals outside the 13 pages: 8 were seen in partial records, all 8 are sign ink by look. Not a whole-movement count.

## Pictures

- `pic1_litolff_p3_comes_back.png`: the case that comes back.
- `pic2_controls_that_break.png`: the two clotted signs.
- `pic3_litolff_p9_no_sign_there.png`: two real heads claimed as a sharp.
