# 2.716 How ReEngrave should read printed words (rounds 1 to 3)

Read-only exploration. Nothing under `tools/` was changed, nothing downloaded. All of it concerns the STAGED word reader
(`tools/omr/direction_text.py`, called by `gather.gather_direction_words`), called "today's reader" below.
Counts on Brahms and Litolff are against Sean's truth pages. Counts on Dvořák and Saint-Saëns are OUR reading of the print
(an agent's eye), not Sean's.

## 1. The cause, and the lesson

**Cause.** The letters are mostly easy to read; we make them hard before anyone reads them. Today's reader takes ink away first
(boxes of other marks are wiped, so letters go missing), looks only through small windows chosen from what is left, and judges each
window alone. Of 58 lost words in round 1: 10 were wiped by another mark's box, 14 were never shown to a reader, 19 were shown and
misread or refused, 15 were read right and then lost or misplaced (10 of those are real losses, 4 are scoring only, 1 is a question
about the truth).

**What the reader sees, tried each way** (257 printed words on 13 truth pages, Apple's reader):

| The page as shown to the reader | Right | Invented |
|---|---|---|
| Untouched, in large overlapping pieces | 183 | 1 |
| Staff lines taken out | 179 | 0 |
| Staff lines and already-claimed ink taken out | 122 | 1 |
| Whole page at once | 53 | 0 |

Taking the staff away does not help. Taking the claimed ink away does harm. This supports Sean's ruling that words claim first.

**Lessons.**
1. A result on the scores a rule was built on is not a result. On two unseen scores the design stayed nearly clean but found fewer words.
   One idea gained 19 words with nothing new invented on the old scores, then wrote about 150 false words on the Dvořák (section 6).
2. Reading is one problem and knowing the word is another. On the French score most of what was not written had been read correctly
   and thrown away, because our list has no French words, no part names and no "1º".

## 2. The design in a musician's words

1. Read the untouched page first, in large overlapping pieces, everywhere: above the top staff, between staves, inside staves.
2. A word spelled exactly right is sure, and claims its ink before anything else.
   Never a word taller than 5 staff spaces. Never a "1." whose ink runs into something else.
3. The score teaches us its own lettering: sure words on its other pages become patterns, which are slid over the page.
   Never a pattern from fewer than 3 copies. Never where another letter stands against the fit. Never where the reader spells a
   different word from the list.
4. A misspelling becomes a word only if its shape agrees. Never on spelling alone (that invented "sotto", "mesto", "offen").
5. A second reader looks only at boxes still unread, and counts only if two readers agree.
6. Whose word: player numbers, part names, pizz., arco, div., unis., ten. and tempo words belong to the staff BELOW; cresc., dim.,
   dolce and the like to the staff ABOVE. The bar is where the first letter stands. A phrase stays whole.

Dynamics keep their own reader (Apple reads 38 of 425; patterns find 135 with hundreds of false fits).
A word claims its letters' own ink, not its box: 113 of 257 words have other ink running through the box.

**Frozen settings** (`frozen/`, checksums in `frozen/SHA1`, unchanged after the new scores were seen): 600 dpi; pieces 1600 x 900 with half
overlap; Apple's reader at full size; Tesseract on the whole page at half size (psm 11, eng+fra), exact words of 4 letters or more;
pattern fit 0.80 or better; 3 copies; a pattern under 0.75 of the word's usual width dropped; misspelling plus shape 0.60; word height at most 5 spaces.

## 3. Rounds 1 and 2: the truth pages (13 pages, 257 printed words)

| | Brahms (162) | Litolff (95) | Invented |
|---|---|---|---|
| Today's reader | 116 | 73 | 1 |
| Exact spelling only | 112 | 81 | 0 |
| + patterns | 155 | 89 | 0 |
| + misspelling confirmed by shape | 156 | 89 | 0 |
| + second reader | 156 | 91 | 0 |

- 247 of 257 against 189. Leaving out the 27 words these tools themselves found: 223 of 230 against 189.
- 35 of 41 lost words come back; 14 of those also come back in lane 2.710. One word today's reader had right is lost (Litolff p7 "sempre più").
- On all 42 pages (without the second reader): 166 words today's reader lacks, 164 right by our eye, 2 wrong. 18 of today's words were not found; all 18 are printed.
- Read twice, all three readers gave the same answer. The wobble we have seen is the 17-second time limit, not the readers.

## 4. Round 3: two scores nobody had looked at

Dvořák, Symphonic Variations (Simrock 1888) and Saint-Saëns, Symphony 2 (Durand 1878). Eight music pages each, chosen by a fixed rule
before reading, two dense pages each, plus front pages. Patterns came from 50 and 49 music pages.

### Everything written, checked on the print (8 pages each)

| | Dvořák / Simrock | Saint-Saëns / Durand |
|---|---|---|
| With Apple's reader | 130 written, 127 right, 3 wrong | 32 written, 32 right |
| Without Apple | 121 written, 118 right, 2 wrong, 1 invented | 28 written, 27 right, 1 invented |

- The 3 wrong (2 without Apple) are one mistake: "in" ("Clarinetti in C", "in tempo") written as "più".
- The 2 inventions without Apple are both "a 2" read off noteheads.

### What was missed: four pages read by our eye before any output was opened

Musical words and player marks (part names, headings and the rehearsal letter are counted below):

| | Printed | With Apple | Without Apple | Today's reader |
|---|---|---|---|---|
| Dvořák p11 (dense) | 31 | 29 | 28 (+1 invented) | 28 |
| Dvořák p38 (faint print) | 19 | 12 | 10 | 5 (1 wrong: "fine" on a "dim.") |
| Saint-Saëns p44 (dense) | 5 | 1 | 1 | 0 |
| Saint-Saëns p66 | 5 | 4 | 0 | 0 |
| **Dvořák / Simrock** | **50** | **41** | **38** | **33** |
| **Saint-Saëns / Durand** | **10** | **5** | **1** | **0** |

Page numbers are PDF page indexes counted from 0. Today's reader ran with its own note boxes but without its hairpin-erase step, so its count
may differ slightly in the pipeline. It was run on these four pages only (and Saint-Saëns p2: nothing written).

**The four pages flatter us on the Durand.** On Saint-Saëns p18, not one of the four, both versions miss at least nine printed "cresc.",
all in broken, faint italics. They came to light by accident, through the test in section 6. Misses on the other pages are not counted.

**Not written at all on the four pages** (outside the table):
- Part names above the staff: 0 of 10 on p44 (Fl., Hb., Cl., Bns, Cors. in both systems), 0 of 2 "Velle et C. B." on p66.
- Headings and instructions: "Var. 6.", "Var. 26.", "Clar. in G", "2 Gdes Fl. et Pte Fl.", "2 Gdes Fl: sans Pte Fl:". Today's reader does write "Var." once.
- The rehearsal letter A (p44).

### Short marks, apart from the rest (with Apple, 16 pages)

| Mark | Written | Right | Missed on the four pages |
|---|---|---|---|
| a 2 | 11 | 11 | 1 of 7 |
| 1º | 0 | - | 4 of 4 |
| 1. | 1 | the ink is right, but it is the "I." of "Tempo I.", not a player | none printed |
| più | 3 | 0 (all three are "in") | none printed |
| lone letters | 0 | - | 1 of 1 |

### Front pages

The design has no settled rule for these. Tried after the fact: a word of 4 letters or more counts only if Apple and Tesseract, both on the
whole page at half size, spell it the same. On four front pages: 95 words, all printed, no gibberish. The plain pages come out nearly whole.
The ornamental Dvořák title ("Symphonische Variationen", "Dvořák") is read by neither.
The same rule on the 16 music pages gives 46 words not on our list, 43 right (Flauti, Clarinetti, Tutti, sans, Cors.). The 3 wrong are "crese." twice
and "Drack" for "Druck": two readers can make the same slip. So such a word may claim its ink, but should not be written as sure.

### Whose word, and which bar

- Staff: we looked at every case where the rule disagrees with the nearer staff (27) and at the pizz./arco cases on six pages. Two written words go to the wrong staff.
  Dvořák p21: "p pizz." stands under its own staff, on one line with its dynamic. Dvořák p11: a "cresc." stands above a staff carrying two players.
  Two missed "dim." on p38 also stand above their own staff, and the rule would send them to the resting staff above.
  Cases where rule and nearer staff agree were not each checked.
- Bar: only tempo phrases cross a barline. The first-letter rule works only if the phrase is whole, and it was not: "Lento e molto tranquillo" and
  "Un poco meno mosso" came out in pieces, twice each, because "e" and "Un" are not on the list.

## 5. What failed, its cause, and the rule it would need (none applied)

| Failure | Cause | Rule it would need |
|---|---|---|
| "in" written as "più" (3) | The Simrock pattern lost the stem of its p, so it was really "iù" | A pattern has as many letters as its word; a short word both readers spell alike stands, and shape has no say |
| "cresc.", "dim." missed on faint pages (7 on Dvořák p38, at least 9 on Saint-Saëns p18) | Broken letters. The Durand gave one sure "cresc." in 49 pages, so no pattern existed | More ways to earn a pattern (section 6). Not a lower cut: 0.70 gave 36 false words on the old scores |
| 1º, part names, French words, headings | Mostly read, but not on our list | 1º as a player mark; the score's own part names; two readers alike for ordinary words |
| "espressivo" (1) | Read "espressiro"; no pattern for it | A long word one letter off, seen alike by two readers |
| "di.", "din" for "dim." | Misspelling rule starts at 4 letters | From 3 letters, with shape |
| Phrases in pieces (4) | Link words not on the list | Words on one line at word spacing are one phrase |
| Word above a two-player staff, or beside a dynamic | Rule 6 looks only at the kind of word | A word on one line with a dynamic goes with it; never to a staff that rests while the other plays |

## 6. Without Apple's reader (Tesseract and Surya only)

Old truth pages: 205 of 257 (Brahms 130, Litolff 75), 1 invented ("1.", Litolff p8). With Apple 247 and 0. Today's reader 189 and 1.

- **The 5 inventions** in round 2's quick figure were four "1." and one "a 2". The frozen rules already removed four of them.
- **A surer first step works.** "a 2" needs a pattern or Surya to agree, and "1." needs Surya. This was proposed on the old scores before the new ones
  were opened. It removes the last old invention and both new ones, and keeps every right "a 2" it was tried on (7 old and 7 new). Small numbers.
  The price: without Apple no "1." is read at all.
- **The extra misses** (43 against the Apple version): più 16, cresc. 6, sempre più 5, pesante 4, Vcl. 4, "1." 3, five others once each.
  Tesseract seldom spells these right, so no patterns form.
- **The second reader is not worth its time here:** about 1,240 boxes on the old pages gave 1 word, 1,499 on the new pages gave none.
- **Learning patterns from repeated misspellings** (the same ink three times or more, named by the nearest word): old scores 205 to 224, nothing new invented.
  New scores: on the Durand it found 10 real words the frozen version without Apple had missed (nine of them the "cresc." on p18) and 2 false "zart".
  On the Dvořák it wrote about 150 false words, "forte" and "ten" on noteheads and slurs. **Not usable as it stands.**
  We had loosened its naming limit from 0.42 to 0.55 on the old scores to catch più, and the groups that wrote false words all sit above 0.42. But 0.42
  also lets through one wrongly named group ("Tromp." taken for "trem"; it wrote nothing on these pages). Whether the stricter limit is safe needs a third unseen score.

**Our view:** without Apple the design beats today's reader on both the old and the new pages, but by much less than with Apple. Whether the program may depend on a Mac is Sean's decision.

## 7. Cost

Seconds a page, machine busy with other work: Apple 8 to 16, Tesseract 3 to 6, patterns 3 to 16, second reader 7 to 10; about 20 to 45 in all.
Today's reader took 38 to 71 for the reading alone on the four pages. Without Apple the second reader alone costs 25 to 45.

## 8. What it would retire, if built

Wiping ink before words are read, and the staff-lines-out retries; `above_first_measure_only`; sibling windows, echo and copied-word repairs;
near-spelling without shape; the "front of a longer marking" refusal; the 17-second clock on words.

## 9. Not known

- Low-resolution scans (Danse macabre was set aside for that). Other publishers. Engraved PDFs.
- Misses on the 12 new music pages that did not get a full look.
- Whether any rule in section 5 works. None has been tried.
- What the design does to the exported file. Nothing was run through the five stages.
- Sean has not judged any of the new-score words.
- Not tested: grey against black-and-white, padding alone, Surya's own text finder (not on the machine).

Worth trying, not downloaded: Tesseract Italian data (2.7 MB, Apache 2.0); PaddleOCR Latin reader and finder (13 MB, Apache 2.0);
Kraken CATMuS print (23 MB, CC BY 4.0). All are small local text readers.

Questions already sent for Sean: may the design depend on Apple's reader? Brahms p25: does the "dim." printed between Clarinet and Bassoon belong to both?

## 10. Files (all in `/private/tmp/claude-501/s/939606582134/scratchpad/l2716/`)

**Keep, the design:** `frozen/` whole (`design5.py`, `shape2.py`, `shape.py`, `score2.py`, `opt.py`, `sbox.py`, `place.py`, `vis.m`, `SHA1`), and `opt.py`
beside it (one change after freezing: it finds staves for the new scores; no setting).
**Keep, round 3:** `r3lib.py`, `r3prep.py`, `r3read.py`, `r3shape.py`, `r3second.py` (run the frozen design on any score); `r3pick.py`, `r3/pick.json` (page choice);
`r3/eye.json` (our reading of the four pages); `r3count.py`, `r3full.py`, `r3today.py`, `r3ctl.py` (counts and control); `r3old.py` (reproduces section 3);
`r3short.py` (second witness for short marks); `r3rep.py`, `r3repscan.py` (the idea that failed); `r3title.py`, `r3plain.py`, `r3owner.py`; `crops_mv.py` (contact sheets).
**Keep, data:** `r2/words_x.json` (the 257 printed words with places).
**Pictures:** `round3_dvorak_written_1.png`, `_2.png`, `_3.png`, `round3_saint-saens_written.png` (every word written, with Apple); `round3_why_in_became_piu.png`;
`round3_owner_rule_exceptions.png`; `round2_new_words_42_pages.png`; `round2_words_only_today_reads.png`; `round1/brahms_p1_bar16.png`; `round1/litolff_p5_bar145.png`.

## 11. The build (ROADMAP 2.722, branch `lane-2.722`, code 8124917ae, switch `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, default OFF)

**Cause.** Words were looked for last, bar by bar, on a page from which every detected box, slur, beam and stem had already been erased.
**Process lesson.** The count of words found (247 of 257) said nothing about the marks beside them. Every right-to-wrong in the replays came from
a word taking, or not taking, the letter next to it (the f of `più f`, the p of a misspelled `più`). Replay the neighbours of a mark, not only the mark.

**Edits outside the word reader** (each acts only with the switch on): `dynamic_mark.file_page` (a letter inside a known word is the word's);
`export._place_markings` (a guessed dynamic is not written a second time inside its word's marking) and `export._guessed_modifier_with_its_dynamic`
(a guessed `più` is written in one direction with its dynamic, page-facts "`più f` is ONE dynamic"), with the matching lines in `_word_guess_xml`, the mark counter and
`lilypond._direction_suffix`. Nothing in `adjudicators/` was edited. No conflict with the claim order ruled 2026-10-28.

**The three lines (6.8).** (1) Situation: a printed word on his 13 truth pages, 257: today's reader has 189 right and 68 lost. (2) Rule: a word is read from the page as printed; exact spelling is
sure; a misspelling is a word only where its shape agrees with the score's own sure copies, or with a word read on another staff of the system; NEVER a word where no
letters stand, NEVER a guess written plain. (3) Dry run: 247 of 257 with the Mac's reader (Brahms 156, Litolff 91), 0 invented; 211 without it, 0 invented, 2 wrong.
Run at bb3dda751; the code commits after it change how a word is filed and use the other staves' words, which the dry run does not count. Patterns there come from all the pages read so far, more than the few pages of one read.

**What was read, and what was not.** Sean changed rule 6.10 (2) on 2026-12-30 (one shared page read after landing), so the lane's reads were stopped part way.
Read with the switch ON, all five stages, on 8124917ae: Brahms p4, p14; Litolff p5, p7, p8, p9. **Not read ON: Brahms p1, p5, p19, p25; Litolff p1, p2, p3.**
The unset side is the 2026-12-29 gathers of lane 2.714b, and for Litolff p5 this branch's own unset read.

**Page reads, ON against unset, his truth on main 8a4986906** (`bar_truth compare` / `score`; words and dynamics right):

| page | words right | dynamics right | wrong to right | unwritten to right | right to wrong | right to gone |
|---|---|---|---|---|---|---|
| Brahms p4 | 19 to 21 | 55 to 58 | word 3, dynamic 2 | word 2, dynamic 2 | 0 | **staccato 1** |
| Brahms p14 | 13 to 22 | 31 to 32 | word 6, dynamic 2, pitch 1, value 1, extra note 1 | word 3, dynamic 1 | 0 | 0 |
| Litolff p5 | 18 to 18 | 31 to 31 | 0 | 0 | 0 | 0 |
| Litolff p7 | 7 to 9 | 41 to 41 | word 1 | word 1 | 0 | 0 |
| Litolff p8 | 14 to 17 | 26 to 26 | word 1 | word 3 | 0 | 0 |
| Litolff p9 | 4 to 4 | 74 to 75 | dynamic 1 | 0 | 0 | 0 |

Words right on the six pages: Brahms 32 to 43, Litolff 43 to 48. **Right to wrong 0; right to gone 1.**

**The one lost mark is this reader's fault; it is fixed on `lane-2.722-dotfix` (section 12), not on `lane-2.722`.** Brahms p4, Clarinet, bar 75: `a 2` stands straight over a note with a staccato dot. The word's ink box
takes in the dot (it ends at y 4521, the old reader's at 4506), and the dot is no longer written. The rule it breaks: never a claim on ink another mark holds. Look at
`page_words.letter_ink`: a dot under a word that is not a full stop on its line is not a letter. No code was changed after the reads. The replays did not show it because they keep the old ink claims.

**Replays before the reads** (saved gathers, words and dynamics read again; right to wrong 0 on every page): words right Brahms p4 17 to 21, p14 13 to 23, p25 31 to 37; Litolff p1 11 to 16, p3 12 to 13,
p5 17 to 20, p7 14 to 16, p8 16 to 19. p7 and p14 ran on 8124917ae, the other six on f8238219b, one filing change earlier. Brahms p1, p5, p19 and Litolff p2, p9 were not replayed on
late code. The Litolff p5 gain of the replay did not appear in the page read (18 to 18); why was not looked into.

**Ink or box.** Place, start and end of a word, its staff and its bar: ink (its letters' own pieces). Spelling: the text reader on the page's ink. A misspelled word nothing explains keeps the text reader's box. Where a dynamic is run
together with a word and cannot be cut, the word's pattern gives the place (ink).

**Question for Sean.** No question arose.

**Tests.** Symbol's test set (45 files) on 8124917ae: unset 917 passed, 8 skipped; ON 917 passed, 8 skipped. `staged.check` open=255 unset, open=255 ON. Unset proof: Brahms p14 read whole, unset, on ca04dc80c is byte-identical to the 12-29 file; the saved unset
records of Brahms p14 and Litolff p5 exported again on 8124917ae are byte-identical. The later GATHER edits stand behind the switch; no whole unset read was made on 8124917ae.

**Not done.** The dot fault above; the seven pages not read ON; the shared change report by kind (`lane_report`) and `judged score` were not run on the page reads, and his judged claims other than the bar truth
were not counted; the fast tier (the landing's); origin/main is not merged into the branch. Still not read in the dry run (10): Brahms "1." three, più two, a 2 one; Litolff p5 pizz., p7 sempre più two, p8 arco.
Case book: not used, as rules.md 6.12 says for a GATHER reader and for words (the brief said yes); the replay on his truth pages was used instead. Some sure words carry odd capitals as the Mac read them (`CreSC.`, `BassO.`).

**What was tried before, and how this fits.** 2.602 LANDED (five word-admission switches; still apply). 2.605 LANDED (a run owns its reader server; not touched). 2.617 LANDED (scorer: `più f` is one mark). 2.658 LANDED (a word in a
bar with no notes; unchanged). 2.695 read-only (most lost words are lost at the reading; the reason for this build). 2.701 probe on letter molds, then 2.710 LANDED (molds; this reader's fills are filed first so a word is filled once).
2.707 LANDED (text marks claim their own ink; this reader files into it). 2.715 LANDED (a word is written at its note; unchanged). 2.694 and 2.665 LANDED (dynamics read once; they now see the words known by shape).

## 12. A note's dot beside a word is not the word's (branch `lane-2.722-dotfix`, same switch, default OFF)

**Cause.** `page_words.letter_ink` took every separate piece of ink in or near the reader's box as a letter, without asking whether it stands on the word's line. **Process lesson**: the replays
keep the old ink claims, so they cannot show a mark lost to a claim; a word's claim is checked against the small marks beside it.

**Rule** (`page_words.not_the_words`; every value from ink). A word's ink is its letters, the dots and accents over them, and the full stop on their line. Not the word's: a mark that begins under the
letters' feet; a mark over their tops where no letter carries a dot or accent, or past a last letter that carries none. NEVER the full stop, the dot of an i, or a broken bit of a letter that goes
under the line. The first form also refused a mark before the first letter; it cut the broken half off the a of `a 2` (Brahms p9, p10, p16, p24) and was dropped. Both broken bits are now tests.

**What it captures.** Saved pictures of 42 pages (Brahms p1-26, Litolff p0-15), 618 words, code before against after: the same words on the same staves; 24 words give up a mark (Brahms 20, Litolff 4), each looked
at, no letter, i-dot or full stop lost. That is bar 75 and 23 other places. On the six pages read ON: bar 75 and 7 others (Brahms p4 `cresc.`, `pesante`, two more `a 2`; Litolff p5 `arco.`, two `cresc.`); some are
specks or a dot of the word above, not a note's dot. The mark reader run again on the ON record of Brahms p4 with the words' ink cut this way: 205 marks as recorded, then 206; the one gained is the staccato of bar 75, none lost. Only
that one had been lost there. Litolff p5 has no such mark and is unchanged. In this check 3 of the 5 words of p4 and 2 of the 3 of p5 were narrowed; the others stand in claims not matched by place.

**Left as they were** (the ink does not settle it): a mark at letter height past the end (Brahms p12 `cresc`), a point on the line before the word (Brahms p22 `marc.`, p19 `pesante`), a mark over a word that has an i.

**Checks.** The symbol's test set: unset 935 passed, 8 skipped; ON 935 passed, 8 skipped. `staged.check` with the switch ON: open=255. Five real windows of a mark by a word fail on the old code (Brahms p4 bar 75 among them)
and pass now; ten words with their own full stop from both publishers, three dotted i's and two broken letters pass. Dry run 247 of 257, 0 invented, as before. Replays: words right Brahms p4 21, Litolff p5 20, p7 16, the same
as before the fix; right to wrong 0. Unset: Litolff p7 replayed is byte-identical. **Not checked**: no page gathered; Brahms p14, Litolff p8 and p9 not replayed (no word's ink changes there).
