# Probe EL (ROADMAP 2.755), the words reader: checkpoint 2026-12-31 09:50, before a restart

Probe only: no pipeline code changed. PATH: STAGED GATHER, switch `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE` (built OFF).
Kept outputs: `library/_manager-reads-1231/probeEL/` in the main checkout (2.2 GB, gitignored). Scripts: `scripts/` here.

## Sean's question: "I thought that staff and barline ink was claimed before words so the word reader shouldn't be able to take those"

He is right about the order. What fails is the check.

1. **Was the ink claimed?** (measured, `claim_readout ink`) Yes, staff lines and barlines were. The false "1."s sit on it: on Brahms p7 and p8, 97 to 100% of the ink called free there has an owner; on p0 and p1,
   92 to 100% at 17 or 18 of 26 places. Exceptions seen: the second line of a double barline (5 places, p0 and p1) has no owner even in `claim_readout`; two sit on the 9 of a 9/8 at a line's end. The dot by `pizz.` was NOT claimed yet: note marks are read after words.
2. **Who asks the claims?** (read in code) The new reader never does: `page_words.py`, `gather.gather_direction_words`, `gather.gather_page_word_fills`. The letter copier (2.710) does, after all claims are written: `gather._lm_held` (gather.py:16752), used by `gather_letter_mold_fills` (17056).
3. **Why did it let them through?** (measured) All the false "1."s come from the letter copier, none from the new reader. The new reader supplies the three real "1."s that first make a "1." mold. `_lm_held` turns a barline's claim into the
   ink inside a rectangle one staff tall, so the barline between the staves counts as free. Only 41 to 59% of the barline ink is held there (p0 41, p1 59, p7 51, p8 50). It is not stage order and not claims unwritten.

**Rule: a word is never placed on ink a staff line, barline or note mark already owns.** Dry run so far (`scripts/dry.py`; control: the replay gives the record's own fills exactly, 26 and 47):

- Holding all barline and staff-line ink: Brahms p1 22 false "1." to 0; p0 4 to 3 (one of them new); p7 29 to 1 and p8 15 to 1, those two being real printed "1."s (looked at). The three dynamics filled on p8 stay.
- Holding every note mark, clef, key and meter too: p0 leaves 1, p1 gains 1 new false one (box 4526,7117). Not looked at yet.
- Words the new reader placed itself (90 on p0, p1, p7, p8): none has half its ink owned by a line or a note mark. Highest: line 0.28 (`cresc. molto`), note mark 0.36 (`arco`). So a cut at one half refuses no word there.
- **Not run: the other Brahms pages and all of Litolff.** The rule is not proved on both publishers yet.

## The other losses, by cause

**A. A word needs three clean copies before its shape is known, and a two-page read often has fewer.** With the switch on the old reader does not run at all (docstring of `gather_direction_words`), so nothing is left where the new one misspells.
- p1 bar 16 `cresc.` (Bassoon, Cello, Contrabass): read `CTeSC.`, `ctese.`; two clean copies in the read, so no pattern (measured). Whether it is found with the whole score's copies is NOT run.
- p19 bar 364 `più f` and bar 352 `a 2`: two and four clean copies in the read, no pattern for either (measured). With the copies of the 13 gathered Brahms pages the shape finds `più` on seven staves at bar 364 and `a 2` on Flute and Horn (0.92, 0.95, 0.95) (measured by replay, not through export).
- So these may be losses of the two-page read, not of a whole movement. The extra fills that wider copies bring have NOT been checked against the print.

**B. A wiring fault: words known by shape never use earlier pages.** `pws.page_words_before` is set only at gather.py:20936, in the `else` branch. The default path is `page_pass.run_page_pass`, which never sets it.
Read in code, and confirmed: on the six Brahms pages compared, no word that needs an earlier page is on the record; Brahms p4, p5 and p8 show the difference. Such a word is known too late, so its p is read as a dynamic.

**C. `words_there` (page_words.py:906) returns only words of three letters or more**, so `a 2` is never known as text while dynamics are read. p5 Clarinet bar 84, extra p: the shape knows `a 2` there (0.92) and the filter drops it (measured); that this alone writes the p is inferred.

**D. The word's claim takes every stroke inside its rectangle.** p25 staccatos (Cello 475, Violin 475, Bassoon 473), all three measured: the box reaches down with the tail of the p, or a few pixels low, and `word_ink.name_letters` (161) names the dot hanging under the letters; the mark reader then refuses it as `part_of_a_letter`.
My earlier guess (the dot of the i) was wrong. Rule: a spot that begins under the letters' feet, apart from them, is never the word's. Dry run on the splitter's strokes FAILS as it stands: without its never it frees all three but also cut feet of a p; with it, it misses the Bassoon.
Next measure: the same on whole connected pieces, with `page_words.not_the_words`.

**E. p8 Clarinet bar 148 `p espr`.** The old reader gave the p inside the word. Now the letter copier finds the real p at 0.981 and refuses it because an f shape explains slightly more ink (880 against 833) (measured, on the record). No rule yet.

**Not traced:** Litolff p1 Clarinets bar 18 (known only: the old claim was one box `p cresc. f`, the new one is the letters of `cresc.`); Litolff p5 no gain; the extra staccato, Oboe bar 364; this switch's share of the gains.

## Half-done

- One-page read of Brahms p1: the ON arm finished (`p1.words.*`). The unset arm was stopped for the restart and must be run again; it is the same one allowed page.
- `mold.py` done for bra01, bra35, bra78 only. Claim canvases done for all 15 pages; page looks done for all nine reads (Litolff p0 left out, no cell map).

## Next step

Scripts name the old scratch folder: first set `P=` / `L=` in them to the kept folder, the ON records to `library/_manager-reads-1230/allon/`, the switch-off records to `off-records/`, Litolff cell maps to `cellmaps/`. `slim2.py` rebuilds the `*.slim.pkl` files (not kept).
From the worktree with `PYTHONPATH=$PWD`:

1. `python3 mold.py N` for bra1314 bra1819 bra2425 lit03 lit45 lit69, then `python3 dry.py N` for all nine; look at every "1." kept or new.
2. `python3 mis.py N book` for all nine; check each extra word against the print and Sean's bars.
3. Rule D on connected pieces, both publishers. Then the untraced losses.
4. The unset arm of `read1.sh`, then `python3 -m tools.omr.staged.bar_truth compare --plate brahms --page 1 --no-record p1.unset.musicxml p1.words.musicxml`.
5. Six checked crops in `out/print/words-1231/`, FINDINGS.md, recommendation.
