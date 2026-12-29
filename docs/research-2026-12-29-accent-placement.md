# Where an accent stands (research, 2026-12-29; ROADMAP 2.719)

Sean asked for it: *"Send out a sonnet agent to research accents - I think they generally do go to the side of the head away from the stem. Check MOLA and. The gradus vercel library"*. A prior from references, never his word and never a page fact.

## Sean's belief
**It holds as the default, for one part on a staff.** It breaks:
1. **Two parts on one staff:** upper part's marks above, lower part's below, so at the stem end.
2. **Marcato (^):** usually above, whatever the stem.
3. **A chord on a long stem** (one note far off the staff): the mark may stand at the stem tip near the staff. This is Sean's own ruling (2026-10-10); I found no source for it.
4. **Some house or genre styles** put accents above regardless (big band; second-hand).

Nothing I read says the rule also tells you which of **two staves** owns a mark.

## 1. Default side, single voice
- **Accent:** notehead side, centred on the head (SOURCE READ: Essential Dictionary; LilyPond).
- **Staccato, tenuto:** same side. If they stand alone on the stem side they may centre on the stem (Dorico, second-hand). The Essential Dictionary says centre on the head even then.
- **Staccatissimo:** same side; the Essential Dictionary centres it on the stem for the opposite stem direction. Sources disagree only on this sideways placing.
- **Marcato:** preferred above the staff (Essential Dictionary, SOURCE READ). "Always above" (Dorico, in our conventions file; Gould p.117 as reported) is stronger.

## 2. Exceptions
- **Two voices:** stem side (Dorico, second-hand). LilyPond's voice settings were not opened.
- **Mixed stems in a beam:** INFERRED that each mark follows its own note's stem. No source read states it.
- **Whole notes:** no statement found. INFERRED: the side the head would face if it had the normal stem.
- **Far off the staff:** only the long-stem chord case above.
- **Forced above:** fermatas and ornaments (including tr) go above regardless of stem, except on shared staves (Essential Dictionary, SOURCE READ). This is not said of accents.
- **Slurs:** accent usually outside the slur end; staccato and tenuto inside it (Dorico, second-hand). The Essential Dictionary (SOURCE READ) has the slur usually between accent and head for winds and brass, and shows an accent inside too. LilyPond lets the slur go around the accent.
- **Ties:** no placement rule found beyond Dorico shifting the mark 1/4 space (our conventions file).
- **Stacking:** staccato nearest the head, tenuto next, then accent; trill and fermata outside (LilyPond script.scm priorities, SOURCE READ; accent's order inferred from its unset priority). Staccato plus accent stay on the same side (Essential Dictionary).
- **Strings, brass, percussion:** no orchestral side rule found.

## 3. Staff and distance
- Accent preferably **outside the staff**; inside is allowed when it must be, and the engraver chooses between closeness and clarity (Essential Dictionary). A run of accents is best outside (Gould p.120, second-hand).
- Staccato and tenuto go in the next space from the head (Essential Dictionary).
- Distance for an accent: LilyPond's padding is 0.2 staff space. I found no published engraving distance.

## 4. Two close staves, note side fits both
**No source I read addresses it.** MOLA's guidelines have no accent or articulation text at all. The only related material is about dynamics on shared staves or grand staves.

## 5. 19th-century German houses
**Nothing found on Breitkopf or Litolff.** Henle's blog (SOURCE READ) says Beethoven, Mendelssohn and Schumann set accents consistently at the head or above, while Schubert wrote them wherever there was room. That is about composers, not engravers. A forum says some older editions put stem-side staccatissimo above the staff (second-hand). No evidence for "accents always above" in our houses.

## Against what we already had
- `docs/conventions/from-the-literature.md` (Articulations) and C51 in `docs/engraving-conventions.md` already give: notehead side, two-voice stem side, marcato above, centring, tie offset. Page-facts and DECISIONS add: one accent, one note, one part.
- Confirmed. Refinements: marcato is "preferred" above in one book, not "always"; accent-outside-the-staff is a preference; stacking and slur order were not in C51's statement.

## Sources
| source | where | mark |
|---|---|---|
| Gerou & Lusk, Essential Dictionary of Music Notation, pp.14-21, slurs c.p.130, ornaments p.104, fermata | https://dn790006.ca.archive.org/0/items/EssentialDictionaryOfMusicNotation_201303/EssentialDictionaryOfMusicNotation_text.pdf | SOURCE READ (text extraction; layout scrambled) |
| LilyPond script.scm | https://raw.githubusercontent.com/lilypond/lilypond/master/scm/script.scm | SOURCE READ |
| LilyPond notation manual | https://lilypond.org/doc/v2.24/Documentation/notation/expressive-marks-attached-to-notes | SOURCE READ; no side rule |
| MOLA Guidelines for Music Preparation | https://s2.smu.edu/robfrank/MOLA.pdf | SOURCE READ; keyword search, nothing |
| Dorico help (articulations, slurs) | https://www.steinberg.help (archive pages refused fetch) | SECOND-HAND (search excerpts, repo quotes) |
| Gould pp.117, 120 | forum reports, https://musescore.org/comment/516111 | SECOND-HAND |
| Henle blog | https://blog.henle.de/en/wp-json/wp/v2/posts/2058 | SOURCE READ |
| Grove "Accent" (1st ed., Wikisource) | https://en.wikisource.org/wiki/A_Dictionary_of_Music_and_Musicians/Accent | SOURCE READ; no side rule |
| Steinberg forum, older editions | https://forums.steinberg.net/t/move-accent-horizontally/135252.md | SECOND-HAND |
| Forsyth, Berlioz, Rimsky | Gradus library .txt | keyword search: nothing on placement |
| Adler 3rd ed. | whole book (pp.1-80 by the agent, pp.81-852 by the manager) | keyword search: nothing on side |
| Grove vols 1-5 | Gradus library PDFs | keyword search: no placement rule |

Gould, Read, Ross and Stone themselves were **not** opened. SMuFL and MuseScore/Finale/Sibelius manuals added nothing new or were not opened.

## One accent between two staves: OURS TO TEST
Stem facts below are from the task brief; no scan was looked at.

| candidate | p5 b89 (Vln II) | p5 b84, 85 (Trumpets) | p4 b60 (Cello) |
|---|---|---|---|
| A. Refuse a note whose stem side faces the mark (one-voice staff) | no decision, both fit | right: Timpani is excluded | stems not given |
| B. When both fit, the upper staff takes it (mark under a staff) | right | right (A already decides) | **wrong** if Viola also fits; not reached if A excludes the Viola |
| C. A mark outside a `tr` is not the tr note's accent | not applicable | right: trill stands nearer its note than the accent | not applicable |
| D. Nearest notehead | not measured | not measured | not measured |
| E. Snug test: owner is the note the mark sits the normal small distance from (next space, or just outside staff) | not measured | not measured | not measured |
| F. Follow the same figure on neighbouring staves and bars (where this part's accents stand) | not checked | not checked | not checked |

- **A** is the only one with engraving support. It is a veto, never a chooser, and never applies to a two-voice staff, a marcato or a long-stem chord.
- **C** is a stacking convention backing A on bars 84-85.
- **B** has no source. Do not adopt it on these cases.
- **E and F** are what a musician would try for bar 89; both need measuring on judged cases, and may only narrow until a second publisher confirms.
- Where nothing separates them, abstain and flag it.

Four places prove nothing by themselves.


## Added by the manager, from the print (OURS, not Sean's)
Brahms p4 bar 60, second beat: the Viola is stem up with its head low, the Cello stem down with its head high, and the one accent stands between
them, on the notehead side of BOTH, exactly as at p5 bar 89. The two answers go opposite ways (89 the upper staff, 60 the lower), so candidate B
("the upper staff takes it") and its opposite ("the staff below") are each wrong once. Candidate F fits both: at bar 60 the Basses play the Cello's
figure with their accent over the note, stem down; at bar 89 Violin I has the same stem-up chord with its own accent under the heads, and so do the
Cellos and Basses. In a musician's words: where the accent fits both notes, look at a neighbouring part with the same figure and the same stem, and see
on which side ITS accent stands. Two places only: to be counted both ways on his 13 pages before it is anything.
