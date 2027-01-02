# Probe EL (ROADMAP 2.755): why the words reader breaks right answers, and the rules that stop it

2026-12-31. PATH: STAGED (GATHER, and one connection in ADJUDICATE). Probe only: no pipeline code changed.
Switch: `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, built OFF. "Measured" means a run on the records or the page ink; "read in code" means not run.
Kept outputs: `library/_manager-reads-1231/probeEL/` (gitignored). Scripts: `scripts/`.

## Cause

The new reader mostly reads better. What breaks is what the other readers are told about its words. Four are connections missing or wrong in the code; two are nevers nobody had written.

**Process lesson.** Sean's sentence was right: staff and barline ink is claimed before words. The claim was on file, but the reader that asked got a rectangle one staff tall instead of the ink.
And replaying one rule at a time hid faults. Together, through export, the rules first broke marks no single dry run had shown.

## The blame is measured

Brahms p1 was read twice with only this switch changed. The switch alone gives 26 of the 26 losses there: 23 false "1." (one more than in the read with every switch on) and three `cresc.` gone.
On the other pages the blame rests on record rows and on the replays below.

## Losses by first cause (43 of the 48)

1. **A barline's claim is one staff tall: 23 false "1."** (Brahms p1 22, p8 1). Measured.
   `gather.gather_barline_claim` (gather.py:377) files a rectangle from the top line to the bottom line; `gather._lm_held` (16752) holds only the ink inside it. The barline between staves counts as free, and the letter copier (2.710) lays a "1." on it. The new reader itself put no word on a line.
2. **A word known by its shape comes too late, or not at all: 13.** Measured.
   Three `cresc.` (p1 bar 16), five `più f` and three extra p (p19 bar 364), two `a 2` (p19 bar 352).
   `pws.page_words_before` is set only at gather.py:20936, a branch the default `page_pass.run_page_pass` skips, so earlier pages never reach the reader.
   A shape also needs three clean copies, and these reads hold two to four pages. That part is the short read, not a fault.
3. **`a 2` is thrown away as text: 1** (p5 Clarinet 84, extra p). Measured. `page_words.words_there` (890, filter at 906) keeps only words of three letters or more; the 2 is then read as a p.
4. **A word claims a separate mark under its letters: 3 staccatos** (p25 Cello 475, Violin 475, Bassoon 473). Measured. `word_ink.name_letters` (word_ink.py:161) takes every stroke in the word's rectangle.
5. **The bar's dynamic rule is not told about the new words: 1** (p8 Clarinet 148, the p of `p espr.`). Measured.
   `adjudicate_dynamic` builds its word boxes from `Q.DIRECTION_WORD` rows only (adjudicators/text.py:798). `espr.` known by shape is not one, so its p is spelled with the real p and the bar is refused.
6. **`ù` and `f` read as one `mf`: 1** (the extra staccato, Oboe 364). Measured. The dynamic claim made for that `mf` then hides that the dot belongs to the i of `più`.
7. **An older wrong reading uncovered: 1** (Litolff p1 Clarinets 18, C#4 to Cb4). Measured.
   Before, the word box `p cresc. f` held 71% of a printed sharp, so the sharp was refused and C# came from another staff. Now the sharp is free, and `accidental_family.py` (392) calls it a flat, `one_stem_with_a_bowl`. It reads it so in both arms. This belongs to the accidental reader.

The other five are other switches': Litolff p5 Clarinet 159 (three) and Flute 169, Brahms p8 Oboe slur 141.

## The rules

Each has one ink situation both ways, the rule with its never, and the dry run. "Lost" and "right" are by the reader's own rule; ink owners come from `claim_readout ink`.

**Rule 1. A word is never placed on ink a barline or a staff line owns.** BUG ON MAIN.
- Situation: ink the copier would call a letter, standing on a line. Brahms p0, p1, p7, p8: 68 false "1."; right: 2 real "1." and 3 dynamics. Litolff offers no lost case (it prints too few "1." to copy), so a real Brahms "1." shape was planted there: 43 false places on the seven pages.
- Never: a word that only touches or crosses a line is not refused.
- Dry run: Brahms 68 to 3 (one of the 3 is new), the 5 right ones kept. Litolff planted 43 to 3; its 3 real fills (`cresc.`, two `sf`) kept. Of 0 words the new reader placed itself on the 14 answered pages is half the ink a line's (highest 0.35).
- What is left is never a line. On p0 all three stand on the 9 of a 9/8 at a line's end (a correction: the checkpoint said one stood on a double barline). The planted three stand on a rest and on the V of two `Vcl.`
- With the switch off it changes no fill on any answered page, so it can land alone.

**Rule 2. A word this score has printed clearly three times is known on every later page, before the dynamics are read; `a 2` counts as a word.** TWO BUGS ON MAIN (the skipped line; the three-letter filter). Both act only with the switch on.
- Situation: a printed word the text reader misspelled, its shape known from earlier pages.
- Never: a word whose shape has not been seen three times clean.
- Dry run: earlier pages make 25 more words known in time (Brahms 24, Litolff 1), and 17 `a 2` (all Brahms). All are printed there (our look, not Sean's). None taken away.
- Averaging every page's copies adds 32 words, all printed, but alone it loses one right `dim.` (Brahms p14: fit .86 on its own copies, .75 on all 19). With the earlier pages connected that word is kept. So the two go together.

**Rule 3. A word claims the ink of its letters, never a separate mark that begins under their feet.** NEW RULE.
- Situation: a small separate piece under a word. 541 word claims with the switch on and 310 with it off, both publishers.
- Never: a letter's own foot or tail, or a full stop.
- Dry run: frees the 3 lost staccatos, one staccato already read, and one speck of dirt (Litolff p5). No letter ink taken.
- Two wordings FAILED first: measuring from the highest piece freed the letters of a `Cresc.`; handing on a shape-known word's whole box took a right staccato (Violin 475). The letters' ink must be claimed, not the box.

**Rule 4. A letter that belongs to a word we know is never spelled as a dynamic, also where the bar falls back to its letter boxes.** BUG (two missing connections in `adjudicate_dynamic`).
- Situation: a p, f or m box inside a known word, in a bar where one other box stayed unread.
- Never: on the page reader's own guess that letters are a "tr". That wording took a real `ff` (Brahms p5 Violin 84).
- Dry run: brings back the p of `p espr.`, removes the false p in Flute 63 and Viola 364.

**Rule 5. A dynamic that starts inside a known word gives the word its letters back and keeps the rest.** NEW RULE, thin.
- Situation: `ù` and `f` read as one `mf`. Fires on two places, both Brahms p19, both printed `più f`. Litolff has no case, so it is NOT proved on a second publisher.
- Never: a dynamic that stands wholly outside the word (`p cresc.`).

## All five together, through all five stages and export

`scripts/combined.py` replays last night's ON records with the five rules, the pipeline's own functions doing the filing, and writes the file; `bar_truth` scores it on all 14 answered pages.

- **Against the switch as built: 42 of the 43 losses are gone.** Right to wrong 0, right to gone 0. 33 wrong marks become right and 15 missing ones are written, all on Brahms. Litolff's seven pages do not change either way.
- **Still lost: 1**, Litolff Clarinets 18 (cause 7).
- **One new wrong mark:** Brahms p19 Contrabassoon 364 is written `più ff`, blue, where Sean has `più f`. It was unread before, with the switch on and off. An unread mark sends the bar to its letter boxes, which count one f twice. Not solved.
- **Control:** the same replay without the rules matches last night's file on every answered item but two (`cresc.` Clarinet 481, `sempre più` Flute 217). The replay drops phrases the reader was holding open, in both arms; those two are the replay's, not the rules'.
- The wording of rules 3 and 4 was corrected after these same pages broke. So 0 is a result on the pages the rules were shaped on, not a forecast.

## What the switch gains (all 24 switches on against off, 14 answered pages)

Words right: Brahms 121 to 140, Litolff 76 to 83. Words missing: 26 to 17, and 20 to 14. Wrong dynamics: 32 to 24, and 12 to 8.
Litolff p5 gains nothing because the old reader already has 18 of its 21 words. Both arms miss the same three: two `Vcl.` and one `pizz.`

## Recommendation

1. Fix rule 1 now, as a bug, by itself: the claim must be the barline's ink. `barline_ink.py` (2.376) already measures the whole line, but no other reader asks it.
2. Rules 2, 3 and 4 make the switch safe on the pages read. Build them together with rule 1, then turn it on. Rule 5 goes in the same build with its reach of two stated.
3. The sharp at Clarinets 18 goes to the accidental reader's lane. Under Sean's 12-23 ruling an uncovered older reading does not hold the landing.

## Not checked

- No page was read with the rules built; the replay changes saved records. Claims other readers made earlier from a word or a dynamic stay as they were, except the ones named in `combined.py`.
- `cresc.` and `a 2` come back with copies from 13 Brahms pages. A whole movement has more; that was not run.
- "Printed there" is our look at crops, not Sean's.
- Brahms p0 and p7 have no answers from Sean, so their "1."s were judged by our look.

Crops: `out/print/words-1231/` (red box = the mark): 1 false "1." place on a barline, 2 `cresc.` bar 16 Bassoon, 3 staccato under `pizz.`, 4 `più f` Oboe 364, 5 the p before `espr.`, 6 the printed sharp, Litolff Clarinets 18.

---

# ROADMAP 2.756: the five rules built (2026-12-31)

PATH: STAGED. Branch `lane-2.756-words-reader-rules`. All five switches default OFF.

## Cause, and the process lesson

Cause (the probe's, confirmed by the build): the words were mostly read well; the other readers were not told about them (a barline claim one staff tall, earlier pages never
handed to the words reader, "a 2" filtered out, the bar's dynamic rule not told of shape-known words).
Process lesson: once a word's letters stop counting, a bar that was unread is spelled from its remaining letter boxes, and a doubled box for one printed f is then written `ff`.
Both new wrong marks are that. A rule that makes a bar readable has to be checked for what the bar then says, on answered and unanswered bars.

## Rules, switches, where each value is read

| rule | switch | ink or box |
|---|---|---|
| 1 | `OMR_COPIED_WORD_NEVER_ON_A_BARLINE` | ink: the barline rule's own carved pixels, where a barline claim's column says which rule |
| 2 | `OMR_WORDS_KNOWN_FROM_EARLIER_PAGES` | ink: clean copies' shapes matched on the page; "a 2" admitted by its text |
| 3 | `OMR_WORD_LEAVES_THE_MARK_UNDER_ITS_FEET` | ink pieces (page strokes), their places relative to the letters' feet |
| 4 | `OMR_KNOWN_WORD_LETTER_IS_NO_DYNAMIC` | box: the detector's letter boxes, told apart by the word reader's rows |
| 5 | `OMR_DYNAMIC_GIVES_A_WORD_ITS_LETTERS_BACK` | box: letters split by box centre against the word's right edge. Not finished by rule 4.9 |

Rules 2 to 5 do anything only with `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE` on. Rule 1 acts on its own. Rule 5 reaches two places, both Brahms p19, no Litolff case.

## Tests and checks

`tools/omr/tests/test_words_rules_2756.py` (15, real pixels and rows). It, the words, letter-copier, note-mark, dynamics, direction, flag and registry test files pass with
the five switches unset and ON. `staged.check`: 253 open on the branch before the gap fix against 255 on main; rule 1 reads two stroke fields that were listed as unread, and
those two `KNOWN_GAPS` lines are removed (wiring 86 problems, 0 unaccounted, 0 stale).

Unset proof: the replay with the five switches unset writes byte-identical files to origin/main's tools on Brahms p18-19 and Litolff p6-9 (words switch on in both).

## The read: five rules on against the words switch alone

`scripts/replay2756.py NAME all|none book` on last night's saved ON records (no page read), nine slices, all 14 answered pages, `bar_truth compare --no-record`.
`book` = earlier pages and copies from every page the probe kept (13 Brahms, the Litolff ones), as the probe did.

His judged items: right to wrong **0**, right to gone **0**, wrong to right 35, unwritten to right 9, unwritten to wrong **1** (so `bar_truth` reports FAILS on p19).
Litolff: none of his judged items moved.

Exported files, per slice:
- Brahms p0-1: 22 false "1." gone.
- Brahms p3-5: `f` +3, `p` -1, unread-dynamic marks -3.
- Brahms p7-8: "1." -41, `cresc.` +1, `p` +1, unread-dynamic mark -1.
- Brahms p13-14: no change.
- Brahms p18-19: `f` +3, `ff` +1, `p` -3, unread-dynamic marks -4, one staccato gone (the dot of a `più`).
- Brahms p24-25: staccato +2, staccatissimo +1.
- Litolff p1-3: no change. p4-5: no change to any mark.
- Litolff p6-9: `p` -4 (the p of `più`, by our look at the page), `ff` +1, unread-dynamic marks -2.

## The two new wrong marks (one likeness)

- Brahms p19 Contrabassoon 364: `più ff` in blue, Sean has `più f`. Two boxes on the one f (both start at x 2117, one wider) are counted twice once the word's p is gone.
  What would read it: count the f once by its own ink (one ink mark, one f). Not one of the five rules; not fixed.
- Litolff p6 Horn, bar 6 of the slice (not an answered bar; our look): `ff` where one f is printed. The f of `più f` is cut by the barline at x 2076 into two boxes in two
  bars; with rule 4 bar 5 now reads, and bar 6 gets both halves. Same cure.

## Leftovers, not fixed

Litolff Clarinets 18 (printed sharp read as a flat by the accidental reader): unchanged between these two arms. Litolff Flute bar 5 of the p6 slice shows no `f` in either arm.

## Not checked

- No page was gathered or read; no GATHER wiring ran. In particular rule 2's line in `gather()` that hands earlier pages to the reader is untested: the replay hands them itself.
- Each rule alone (dropped by the manager; no judged item went right to wrong, so none was traced).
- Unset identity with the words switch off, and on any slice beyond the two above.
- The words switch off against on with the rules; the probe's 43 losses were not re-counted one by one.
- Unanswered bars, beyond the Litolff p6 look.
- The whole fast tier (runs at the landing); `docs/data-flow.md` not regenerated.


























# ROADMAP 2.757: each letter checked by its own ink (2026-12-31, built OFF)

Switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, STAGED only. Sean: *"Checking each letter by its ink is good. Make that happen"*, and that it should be
plain whether a mark is one F, two or three by comparing it with a model of each.

## Cause, and the process lesson

CAUSE: the per-bar rules count a printed letter by its boxes. Two boxes on one f count twice where one box is wider than a letter is allowed to be (Brahms p19
Contrabassoon), or where a barline puts them in two bars and their joined width passes 2.9 spaces (Litolff p6 Horn). The page reader read the Brahms one as a
single f, but its bar fell back to the boxes because of a second read in the same bar.

LESSON: (1) the first design counted upright stems; Sean's model comparison is simpler and answers sf too. (2) Two of my own first "facts" were wrong and were
found only by looking at the print: a verdict of `fff` on Litolff p3 is a printed ff (there is NO printed fff on these pages), and the first build read three
printed ff as f because a box round the whole mark was put on the same letter as the box on its second f -- the tests passed, the page replay caught it.

## The rule

Take the ink a dynamic's f (or p) boxes point at (staff lines, stems, barlines lifted). Compare it with this score's own copies of f, ff, fff, sf, fz, fp (p, pp,
ppp), taken by the letter copier from marks standing free; never a drawing. The misfit counts ink the model does not explain AND model ink the mark does not
fill. It answers only where the best is good (at most 0.22), the best model with another count is worse by 0.10 or more, the winner has three clean copies, and
-- for an answer of two -- little ink on the letters' own line is left over. Otherwise no answer: the row is filed with why and today's reading stands. It only
ever joins boxes; it never adds a letter.

INK OR BOX: which ink is the mark -- ink, but WHERE to look is the union of the boxes (box). How many letters -- ink. Which of the two letters a box stands on --
the BOX's centre against the ink's two places (box; not finished by rule 4.9). Which bar -- the box's own bar, as before (box). Rule 5 division -- the letter's
printed piece (ink) against the word's right edge, which is still the word reader's box (box). The join across a barline -- ink.

## What changed (2.756 five rules ON, against the same plus this switch; 9 slices, 14 answered pages plus Litolff p6; no page read)

- Brahms: one bar. p19 Contrabassoon `ff` -> `f` (print: one f). Wrong -> right on his answers: 1 dynamic (written blue).
- Litolff: three bars. p6 Horn `ff` -> `f` (print: one f, across the barline). p6 Clarinet and p3 Oboe `ff` blue -> `ff` plain (print: ff).
- Right -> wrong on his answers: 0, in every kind, on all 14 answered pages.
- Six of nine slices byte-identical. Unset: byte-identical to the parent on bra1819 (Brahms) and lit69 (Litolff).
- Rule 5's two places on Brahms p19 write the same with the switch on.

## The models on the answered pages (f family, marks counted once)

Against the page reader's READ spelling (a second reader of the same ink, not his answers): 329 agree, 0 disagree, 26 no answer. 39 more answered where the page
reader read nothing: all right by my own look at the shapes (an agent look, not his). No printed fff exists on these pages, so the fff side is UNTESTED; a
printed fff has no free copy to make a model from, and would be answered only by refusing (the leftover guard).
Margins: a real f scores 0.03-0.08 against f and 0.40-0.48 against ff; a real ff 0.06-0.09 against ff and 0.45-0.51 against f. sf against ff is the near pair:
on Brahms a few sf fit both about alike and get no answer.

## Tests and checks

`tests/test_letters_by_ink_2757.py` (real ink of both publishers) with the dynamics, words, flag, registry and flow-map files: 1166 passed unset; ON, 2 failures
were fixed (the data-flow page; a 2.756 rule-5 test now pins the switch unset). `staged.check`: 254 against the parent's 253 -- the one new entry is
`reach_live`: a quantity read only when an OFF switch is on. It goes when the switch lands ON.

## Not checked

No page read or GATHER run: the replay files the letter-ink rows with the pipeline's own function over the probe's saved page looks (ink thresholded), models
pooled from the slices. Only the slices of the 14 answered pages (and Litolff p6). No third publisher. The cuts (0.22, 0.10, 0.22) are set on these two plates:
they may only leave a mark unanswered, but a joined count of one is a decision. Needs `OMR_LETTER_MOLDS_FILL` (ON): without it no models, nothing filed.

## 2.757 round 2 (2027-01-01): the count never makes a bar sure while a letter runs into writing nobody read

STAGED. Same switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, still OFF in the code. Measured on the 01-01 landing's saved records; no gather, no page read.

### Cause, and the process lesson

CAUSE: "più" was not read on the 01-01 page read (the words switches were off), so its `p` reached the dynamic reader as a letter. The one printed `f` beside it has
two boxes, so the bar counted `p f f`, which spells nothing, and was written as a blue `dyn.`: a miscount was standing in for "cannot tell". The ink count rightly made
the two `f` one, and the bar became a plain `p` and a plain `f`.

LESSON: round 1 measured the switch only with the words rules ON, where the `p` is already the word's. A switch is replayed with its neighbours both on and off
before it is called clean. The clean-copy count was NOT the cause (the same slices as round 1).

### The losses (all Brahms p19 bar 364; `out/print/letters-by-ink-r2-0101/`)

- Contrabassoon: was blue `dyn.`, became plain `p` (he has none) and `f` (he has "più f"). `contrabassoon_364.png`.
- Violin (second violin staff): the same two. `violin_364.png`.
- Printed, my look: "più f" on each. The ink said of the `f`: one letter (leftover f 0.12, ff 0.37, sf 0.29 / f 0.12, ff 0.39, sf 0.28). Of the `p`: nothing
  (`no_two_models_to_tell_apart`: the slice holds 2 clean `p`, no `pp`). Clean copies in this slice: f 17, ff 1, sf 2, p 2.

### The rule

A bar is asked with and without the count. Where the answers differ and a letter of the bar has writing running on from it that no reader has read, the bar
keeps the answer without the count, and the record says so (`letter_ink_count_not_used`, with the letters). NEVER written plain on the strength of the count while
such writing stands there. A letter already given to a read word is not a letter of the bar (claim order), so with "più" read the count stands.

Ink or box. Ink: how many letters, whether writing runs on beside a letter and how far (GATHER's neighbour measure). Box: what that writing is already known to be
(another letter's box, a read word's box); which of a mark's two places a box stands on (box centre, as round 1); where to look for the ink (union of boxes, as
round 1); which bar (as round 1). Nothing moved from box to ink this round.

### How it was measured, and what a re-decide cannot show

Each saved 01-01 unset gather was re-decided twice on this tree (ADJUDICATE to EXPORT), the `on` arm with `gather.gather_letter_ink` run from the gather's
`molds.pkl` (the landing's mechanism; lit45 has none and borrowed the real ON gather's rows). It cannot show the switch's one in-loop GATHER effect: the letter
pieces `file_page` hands the word reader's rule 5, which acts only with the words switches on.

Words off, 14 answered pages: right to wrong 0, unwritten to wrong 0, no scored item moves. Seven slices write the same file. Three bars change, each blue `ff`
to plain `ff` (print `ff`, my look): Litolff p3 Oboe and Clarinet (the scorer sees no change in his items), Litolff p6 Clarinet (a page he has not answered).

Words on (2.756 r2's replay: words, five rules, whole-score store, on the 12-31 records; its branch merged locally only, not on main), `bra1819` and `lit69`,
count off against on: Brahms p19 bar 364 Contrabassoon `più ff` to `più f` (wrong to right 1, blue); Litolff p6 Horn `ff` to `f` and Clarinet blue `ff` to `ff`
(page not answered). Right to wrong 0, unwritten to wrong 0. The other slices were not replayed with words on.

### One letter boxed twice (added after the words family went ON; Sean 01-01)

CAUSE: with "più" read (main's default now), Brahms p19 bar 364 Contrabassoon wrote `più ff` for one printed f: the detector has two boxes on it, one reaching 1.5
spaces past the f onto empty paper, and the box rule calls two boxes one letter only where the two BOXES together are no wider than 2.9 spaces.

Rule: **the same ink boxed twice is one letter; two separate letters stay two.** GATHER (`dynamic_mark.one_letter_boxed_twice`, same switch, no score model
needed): both boxes hold the same ink (nine tenths of the ink under either is under both; staff lines, stems, barlines lifted) AND the whole printed mark that ink
belongs to, followed past the boxes to letters standing level beside it, is no wider than one letter (2.9 spaces). NEVER two boxes whose ink differs; NEVER a mark
wider than one letter, so an ff boxed twice on its second f is left alone (the first f may have no box). ADJUDICATE connects the pair into the twin grouping.

Margins: marks of the 14 answered pages counted by the score's own letters (our count, not his): one letter at most 2.65 (Breitkopf) / 3.00 (Litolff) spaces wide, two
at least 3.15 / 3.06. The first build measured only the ink inside the boxes and would have joined boxes on the second f of printed ff's (contact sheet, our look);
that case is now the control (`test_letters_by_ink_2757_r2.py`). A second fault of the first build: a wide box clipping 3 px of the `ù` pulled it into the mark.

Reach, 14 answered pages: 294 box pairs share a letter by this rule; the box rule already counted 279 as one. The other 15 (all one printed letter, our look:
`out/print/letters-by-ink-r2-0101/boxes_joined_that_the_box_rule_counted_twice.png`) stand in 16 bar dynamics. The join alone changes ONE written dynamic: Contrabassoon
364 `più ff` to `più f`, wrong to right (blue both). The other 15 bar dynamics write the same with and without it (not matched one by one to his answers); right to
wrong 0.

### Full switch on the tree with words ON

bra01, bra1819, lit03 from the 01-01 words-on real gathers; the other six slices from the 01-01 saved gathers (no word rows). Each re-decided with the switch unset
and on, 14 answered pages: right to wrong 0, unwritten to wrong 0. Written dynamics that change: Brahms p19 364 Contrabassoon `più ff` to `più f` (right); Litolff p3
Oboe and Clarinet and p6 Clarinet blue `ff` to plain `ff` (print `ff`, our look; not judged). Litolff p6 Horn `ff` to `f` appears only with the whole-score word
store replayed (one f cut by a barline; not judged).

### Checks

Gate, merged tree (origin/main aa5cede61): switch unset, one record per publisher byte-identical to main (`bra01`, `lit45`); dynamic, letter, word, flag and registry test
files 1551 passed, 2 skipped, unset and on; `staged.check` with the switch on 254 open, main 254.

### Not checked

No page read or gather. Words on for seven of the nine slices. No printed `fff` on these pages, and no `fff` copy: the refusal of an unmatched third letter is
tested only by an `ff` met with no two-letter model. A printed `ff` written `fff` on Litolff p3 (Clarinet, his bar 102) is the same with the switch off and on.
Whether the neighbour measure ever takes a slur or accent for writing on other publishers: it only keeps the earlier answer.


## 2.756 round 2 (2027-01-01): a score's words are learned before it is read

STAGED. Switch `OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE`, built OFF (needs the words switch). Code: `staged/word_store.py`, `gather.gather_word_store`.
Measured by replay on the saved 12-31 landing records (no gather, no page read). Tree: a6a610a39 plus this lane.

### Cause (verified)

The landing account was right. Rule 2 knows only the pages inside the read. Pages 0-1 of Brahms hold two clean copies of `cresc.` (three are needed);
pages 18-19 hold `cresc` 2, `piu` 2, and four `a 2` of which no three are alike. No known word existed for bar 16, 352 or 364.
Replaying those slices with the store (all copies free of other ink) gives the words back.

**Process lesson.** A dry run must load only what a real read loads. The earlier replay was handed word shapes from 13 pages.
Second lesson, from this round: a replay that patches a saved record must patch it the way GATHER files it. Mine first threw away a whole two-box unread line
where a real read keeps the second box, and that showed as an extra p (Litolff p7 bar 219) that no real read would write.

### The store

`python3 -m tools.omr.staged.word_store build <pdf>`: the words reader on every page of the score, short processes of six pages, two at a time.
Saved under `library/_shared-records/word-stores/<pdf hash>-dpi600/<reader version>/`. A read loads only copies whose ink stands free (2.710's test).
No store, another score's, another reader's or a half-built one is not used, and the record says which. The pocket Litolff is refused.

- Brahms imslp317803: 86 pages, 1181 copies (781 free), 950 s, 3.5 MB on disk. Built with long-lived processes, peak 14 GB each.
- Litolff imslp575951: 87 pages, 635 copies, 769 s, 2.3 MB, peak 6 GB a process (six-page processes). Brahms was not re-measured that way.
- The version hashes `page_words.py`, the lexicon and the Mac reader: a change to any of them means a rebuild. The two stores here were built one line
  of `page_words.py` earlier (the gate in `words_there`, which the page pass does not use) and carried to the new version by hand.
- Main's landing 0101 changed `page_words.py`, so after a merge both stores must be built again.

### The 12-31 losses, words + five rules + store against unset

- Brahms p1 bar 16 `cresc.` (Bassoon, Cello, Bass): fixed.
- Brahms p19 bar 352 `a 2` (Flute, Horn): fixed.
- Brahms p19 bar 364 `più f` and extra p (Cello, Bass, Bassoon): fixed. Oboe staccato that was the dot of the i: fixed.
- Brahms p19 bar 364 Contrabassoon: half fixed. `più` is right; the one printed f is written twice (`più ff`, blue). That is lane 2.757, not tried with it.
- Litolff p1 Clarinets bar 18 beat 1, C#4 written Cb4 (blue): not fixed (accidental reader, below).

### Against unset, all fourteen answered pages (Brahms 1,4,5,8,14,19,25; Litolff 1,2,3,5,7,8,9)

- Brahms: right to wrong 0, right to gone 0, wrong to right 42, unwritten to right 28, unwritten to wrong 1 (the Contrabassoon).
- Litolff: right to wrong 1 (Clarinets 18), right to gone 0, wrong to right 9, unwritten to right 8, unwritten to wrong 1:
  p7 Violin bar 218 `sempre più` written as `sempre` (blue). `sempre` is now known; the `più` shape did not fit, so it stays unread text.
- The same words reader without the store: Brahms right to wrong 6 and right to gone 8; Litolff right to wrong 1.

### Clarinets bar 18: why a sharp is read as a flat

`accidental_family.read_type`, one-stem branch. Only one upright is long enough to count (2.31 spaces); the other is broken between the bars (a look at the crop).
What is left is "one stem, a piece low to its right", which the reader calls a flat. The stem stands at 0.35 of the mark's width; flats in the same record
stand near 0.10. The detector said sharp. Would fix (not tried): a flat has nothing standing above its bowl to the right of its stem; where short pieces of a
second upright stand there, answer `unclear`, never flat.

### Checks

Unset byte-identical to a6a610a39 (file, coverage, word rows) on Brahms p0-1 and Litolff p4-5. Word, dynamic, letter, flag, registry and record test files:
1044 passed, 2 skipped with all seven switches on; unset the same set had two failures (one test stub, one stale data-flow page), both fixed and re-run.
`staged.check` 254 unset and on. Tests from real pixels: `tests/test_word_store_2756.py`.

### Not checked

No page was gathered or read, so `gather_word_store` and the gather wiring are proved only by tests and the replay. The replay patches the record by hand.
Nothing was run on the current main (2.757 and landing 0101 are not in it). The letter copier (2.710) does not use the store. No other score or publisher,
no computer without the Mac reader. Whether any store word is a wrong word was not looked at page by page; only the answered bars say.
Scripts: `scripts/replay_store_r2.py`, `scripts/score_store_r2.sh` (work files in `library/_manager-reads-0101/l2756r2/`).

---

# ROADMAP 2.767: a sharp with one upright broken is never called a flat (2027-01-01)

PATH: STAGED GATHER. Switch `OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT`, OFF. Branch `lane-2.767-broken-sharp-is-never-a-flat`.

## Cause, and the process lesson

Cause: the printed sharp (Litolff p1, Clarinets, bar 18, the second C sharp, on the ledger line below the staff) is printed with its right upright missing
between the two bars. `accidental_family.read_type` counts only an upright of half a space or more, so it counts one; the two bars and the remains of the
other upright are its "bowl"; one upright with a bowl is a flat, and that answer replaces the detector's `sharp`. The detector (0.38) and the corner
shape check on the same row both said sharp. It was wrong with the words switch off too, unseen because the word box claimed the sign.
Process lesson: a one-upright test cannot tell "no second upright" from "a second upright in pieces"; and a reading that overrides another reader of the
same ink needs to show the sign it names, not only fail to find the other.

## The rule

A flat is one upright with a closed bowl at its foot and nothing crossing it. Where two bars run out of the upright's LEFT side, and a thin piece of a
second upright stands where a sharp's would (up at the first one's top or down at its foot), the sign is not named: blue, with `sharp` and `flat` both on
the record, the detector's first. Never on one of the two marks alone; never a sharp from the shape; never a sharp where no sign was boxed; never a key
signature box; changes only a "flat". Both marks are read from INK (the staff-erased cell around the strokes' upright), in staff spaces; the box only
seeds the strokes; which sign is shown first is the detector's (BOX). It does not look for a closed bowl.

## Margins (every saved accidental row of the 14 answered pages' slices, 2856 rows, 1228 flat readings, both publishers)

- Both marks: 1 reading, Clarinets 18 (2 bars; upright pieces above and below).
- Two bars out to the left and no upright piece: 3 flats (bra35 p4 0/7/2/2, bra1819 p19 0/11/0/28 key, 1/7/0/3; crops: flats crossed by line remains).
- A piece high up and no two bars: 3 Brahms flats. A piece low only: 17 Litolff accidental flats, 27 Litolff key flats, 10 Brahms.
  So neither mark alone can be used. Upright pieces above AND below without bars: 1 real flat (bra35 p4 0/1/2/3, a chord's other sign).
- The upright-piece test alone (above and below) named only Clarinets 18 (plus that one) over 18 settings of its width, length and place.
  The two bar numbers were not swept. Four sizes are measured on these two plates; the rule only narrows.
- One case in the world of these records: this is a rule with reach 1.

## Measured (saved records, replayed; no page read or gathered)

- Reading change with the switch on: 1 of 2856 rows. Unset: all 2856 family readings equal origin/main's own function (`b2767_identity.py`).
- Litolff p0-3, words switch off: the written file is identical on and off (the sign is claimed by the word box there).
- Litolff p0-3, words switch + five 2.756 rules + r2 word store (r2 branch merged locally, never pushed; its store is named by hand because today's
  tree hashes the reader differently): one note changes in the whole file, C flat to C sharp, blue. Clarinets 18 beat 1: before Cb4 (blue), after C#4 (blue).
  `bar_truth` unset against words + fix, pages 1, 2, 3: right to wrong 0, right to gone 0.
- Pages 5, 7, 8, 9 and all Brahms pages: not replayed (no reading changes there, so the switch cannot change their files).

## Checks

Accidental, sign, flat, flag, registry, record and stroke-map test files (`-m "not slow"`): ON 1370 passed, 1 expected failure. Unset run had two
failures, both the missing flag-doc row; row added, those files re-run and passed. The five tests here: pass unset and on. `staged.check` 255 unset
and on (main: 255). Tests build their switch themselves, so ON and unset run the same assertions.

## Not checked

- No page gathered, so the GATHER call sites are proved by the test and the row sweep, not by a read. The replay patches the saved rows with the
  pipeline's own functions (`b2767_patch.py`).
- Other publishers; whole movements; the page reader of unboxed signs (`page_accidental_ink`, `not_a_note_first`), which calls `read_type` directly
  and is not covered.
- Unanswered pages in the slices (their rows were not swept).
- A sharp whose second upright leaves no piece at all, or whose bars are too faint: still read a flat.
