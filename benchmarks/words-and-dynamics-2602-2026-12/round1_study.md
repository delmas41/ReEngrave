## Round 1: the study (2026-12-19; Opus; `lane-2.602` 6377b0039; read-only, nothing in the pipeline changed; the study's numbers, from its scripts on the saved reading of main d1f8983df plus its own look at crops; Sean has seen none of it)

**Cause.** What may be written is decided by two exact catalogs that never consult each other's ink. Words: `direction_lexicon.TERMS` plus the Gradus terms library (1,760 terms; scope by language). Dynamics: the detector's six letter classes spelled into one of 17 dynamics. A reading one letter off is refused; a word's letters can be spelled as a dynamic; a text line can take a dynamic's letter.

**Process lesson.** Count the reader's own strings on BOTH plates before calling a confusion a publisher's. `CTESC.` for `cresc.` comes back on Brahms p1 bars 15-16 (9 cells), hidden because the echo writes those words. Probe W's "Litolff only" was a count of losses, not of readings.

**Part 1: the count by cause** (`count_items.py`, `join_items.py`, `words_by_cause.py`; Breitkopf / Litolff)
- Words right 37 of 80 / 60 of 95. Of the not-right:
  - truth or scorer spelling 17 / 5 (`a2`/`a 2` 6, `piu-f`/`piu` + `f` 8, `pesan te`, `pesanté`, `'cresc.'`, `sempre-piu` 2, `below:bassi`, `cres` 2);
  - not a word 14 / 6 (accent 14, `ten` 2, trill line 2, `fermata2`, `free-time`);
  - read nearly, refused 1 / 11 (`Pp crese,`, `Bassop cresc.`, `c7esc.`, `sempre pre`, `dimtn.`, `CTES&C.`; Brahms `priu`);
  - never shown to the reader 8 / 6 (player number `1.` ×4, no reader; `a 2` above the system's top staff; `cresc.` crossing a barline; stacked `espr.` over `arco`; `Basso pizz.` touching; `cresc.` between two beamed voices);
  - shown, nothing usable 2 / 1 (Litolff Cl 83 read `cre`, cut at the barline);
  - read as another word 1 / 1 (a note read as `A`);
  - read right, filed on another staff: his 0 / 5, ours 1 / 2 (part names `Vcl.`/`Basso` between cello and bass; Brahms `pesante` in the Timpani/Violin gap);
  - invented 2 / 6 (`A PIZZ.` copied onto Flute and Oboe 9; `faster`, p6 bar 168).
- Dynamics right 87 of 101 / 291 of 343 (`dyn_by_cause`, run inline; dynamic `stage` read from the lean `dynamic` verdict):
  - `s`/`z` of `sf`/`fz` not counted 4 / 10;
  - one letter boxed twice 2 / 12;
  - letters merged 1 / 3;
  - another letter (`p`<->`f`) 4 / 4;
  - spelling left open, blue 1 / 7;
  - no box 0 / 8;
  - letter given to another staff 2 / 1;
  - letter held by a text line 0 / 7 (Litolff p6 bar 168, 5 to 7: the `f` ink is filed `by: word`, `letters_inside_an_unread_line`).
- Ours where he has none 21 / 17:
  - letters of a printed word 5 / 11 (`sempre più` ×9, `pizz.`, a `P` token in `P Cres`; Brahms `espr.` ×2, `dim.`, `cresc.`, the `p` of `più`);
  - the `f` of `più f`, his phrase 8 / 0;
  - not a letter 4 / 2 (a note ×2, trill, rehearsal `A`, `1.`, bar number `49`);
  - a real mark on the other horn staff, or his truth lacks it 4 / 1;
  - nothing seen in the cell 0 / 3.
- Likeness on both plates: a word's letters and a dynamic's letters on one line of type, owner undecided (16 + 7 rows); a word between two staves filed by a rule his truth disagrees with (`pesante`, part names).

**Part 2: inventory** (what decides a word or a dynamic)
- `TERMS`: about 150 tempo / expression / part / dynamic words, plus connectives and 15 dynamic tokens inside a phrase; exact match after folding; any digit refused (so `1.` is never read).
- `musical_terms` (Gradus copy): scoped to Italian + Latin + the composer's and edition's languages; any other language admitted at 5+ letters. On the nine pages it admitted exactly 1 word: `faster`, wrong.
- The connective `a` admits `sempre A` and `A PIZZ.`: 2 wrong, 0 right.
- `instruments.py` margin labels: global aliases.
- Detector classes F/P/M/S/Z/R, spelled by `adjudicate_dynamic`; an unspellable run is written blue `dyn.` or abstains.
- 2.588: ink echo ON; near miss one letter off a sibling's READ word, 5+ letters, OFF; keep refused readings OFF.
- 2.303 part 1 ON: letters inside an UNREAD line in their own cell are not dynamics. It misses lines that cross a barline and lines that were READ.
- `bar_truth.canon` / `norm_mark`: the scorer's own spellings (`cres` is not `cresc.`).
- `conventions.py` and the dossiers: nothing on words or dynamics.
- Claims: word tier 1, dynamic tier 6, one claim step (`word_dynamic`). The text-line finder blanks dynamic boxes, then groups the rest of the ink into lines, so the two readers take each other's letters both ways.

**Part 3: how a musician reads them.** Each line is marked as a page fact (with its date) or as ours.
- Dynamics sit under their staff unless the bar holds two voices (fact, 2026-12-15).
- Dynamics and words are printed up and down a system at one place (facts, 2026-12-16 and 12-18).
- Tempo and technique words stand above the staff they govern, so one in the gap is the lower staff's; expression and dynamic words keep the upper staff (fact, 2026-10-08/09/11). His truth on Brahms p4 bar 59 `pesante` disagrees: it is question 2.
- `pizz.`/`arco` are a string staff's only (fact, 2026-12-12).
- A letter counts as a word only if it makes a word we know (fact, 2026-10-08).
- Word ink touching a note goes to the note (fact, 2026-12-02).
- The players' marks are `1.`, `a 1`, solo, soli, `a 2` (DECISIONS 2026-12-16).
- Part names `Vcl.`/`Basso`/`Bassi.` inside the system: read them (2026-10-08); which staff they name is not ruled: question 1.
- OURS: a dynamic's bold italic face cannot be told from a word letter's by stroke thickness inside the detector box (`face_probe.py`: R 0.47 / W 0.35 sp on Litolff, 0.35 / 0.30 on Brahms; overlap 34% and 42%). So face is not a second witness yet; place on the text line is.

**Part 4: ways forward**
- **(a) His catalog plus a confusion-aware "close"** (`catalog_probe.py`; catalog of 1,194 single-word forms from TERMS and the in-scope library; confusion classes taken from Litolff p2 only).
  - Held-out lost words read right: Litolff 7 of 24 (Tpt 18, Vn I 34, Cl 83, Cl 217, Vc 210, Bsn 274, Vla 254 found on the staff above); 2 more in part (`sempre` without `più`); 2 one bar early (`basso p cresc`). Brahms 0 of 12.
  - Right changed 0.
  - Refused readings where he has no word: Litolff 140, Brahms 56; reached 6 / 1. Of these, 3 are real words placed off (`basso p cresc`, `Bassi.`, `pizz`) and 4 are inventions (`fine` ×2 from the tail of `dimin.`, `salt`, `alle a`).
  - With "never 4 letters or fewer without a sibling's READ word": reads 5 + 2 in part, invents 2, both placement.
  - Cost: small (an ADJUDICATE rule over the kept readings; needs 2.588's keep-readings ON).
  - Generality: the confusion holds on Brahms by strings; Mozart not run (lock held all session; `run_moz.sh`, `catalog_mozart.py` ready).
- **(b) Kind from place and face:** face fails as above; place not probed separately.
- **(c) Claim first** (`claim_probe.py`, `claim_probe2.py`): every text line takes 25 of the 38 dynamics of ours but 52 + 24 right ones; read lines without a dynamic token in their reading take 0 / 10 of ours, 4 / 6 right. NO.
- **(d) Page exemplars:** not probed.
- **(e) A second reading:** Probe W, worse.
- **(f) Specific fixes:** no other-language admission (1 wrong / 0 right; worth 6 words and 5-7 dynamics); no lone `a` token (2 wrong / 0 right). Both are single situations on one plate each: not lanes by the gate.

**Part 5: first build** (a), gate lines as in the report:
1. Litolff 11 lost / 14 right, Brahms 1 lost / 9 right.
2. Rule OURS: a near miss is written blue with every catalog word it is close to; never 4 letters or fewer without a sibling's READ word; never across a barline.
3. Reads 5 (+2 in part), changes 0 right, invents 2 (both part-name placement, settled by question 1).
- Questions put to Sean: the two sheets in `out/print/2602-r1/`.
- Leftovers to the ledger (2.601): `1.` with no reader (4); a word crossing a barline (2); `a 2` above the system's top staff (2); the dynamic letter count (Probes F2/F3 blockers unchanged).

Scripts are in `benchmarks/words-and-dynamics-2602-2026-12/`; crops and intermediate JSON are in `/private/tmp/claude-501/s/939606582134/scratchpad/r2602/`.