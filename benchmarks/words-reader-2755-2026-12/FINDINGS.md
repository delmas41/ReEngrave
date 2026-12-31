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
