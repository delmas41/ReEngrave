# Ties and slurs: engraving rules, second pass

Method note. Web fetches came back through a page-summarising fetch tool, except where I extracted raw text myself (PDF text via pdftotext). "Read at source by me" means I fetched the page or text and read it, not a snippet. Where a statement came only from a search-result snippet, it is marked [secondary source]. No 19th-century engraving manual was reachable in full text (see the end). Quotes are kept to a few words.

Sources are abbreviated:
- GL = Gerou and Lusk, "Essential Dictionary of Music Notation" (1996), chapters "Slurs" pp. 122-129 and "Ties" pp. 143-148. I read the archive.org OCR text. The drawings are lost in OCR, so only the text rules are used.
- GEH = Gehrkens, "Music Notation and Terminology" (1914), Project Gutenberg #19499.
- ELN = "Elements of notation and harmony", archive.org id elementsofnotati00bussuoft (early 20th century; I did not confirm author or year).
- DOR = Dorico Pro help pages, steinberg.help.
- REB = Rebelo, Fujinaga, Paszkiewicz, Marcal, Guedes, Cardoso, "Optical Music Recognition: State-of-the-Art and Open Issues" (2012).
- MP = Hajic jr. and Pecina, "In Search of a Dataset for Handwritten OMR: Introducing MUSCIMA++" (arXiv 1703.04824).

## 1. Where a tie and a slur start and end against the noteheads

1. A tie begins to the right of the first notehead and ends to the left of the next notehead, and does not touch either head. A tie also begins right of an augmentation dot, never through it. Both ends sit at the same horizontal level. Source: GL, "Ties", pp. 143-144, "Beginning and ending", "Avoid augmentation dots". [read at source by me]
2. A slur on the notehead side begins and ends centred over (or under) the notehead, near it but not touching it. It must not "hang in space", so the reader never has to guess the end notes. Source: GL, "Slurs", p. 123, "Placement on the notehead". [read at source by me]
3. A slur on the stem side begins on the stem side at mid-stem, to the right of an up-stem and never crossing it. It ends sloping toward the notehead, away from the stem end, centred on the head. If beaming is involved it begins or ends at the end of the stem and never crosses the beam. Source: GL, pp. 123-124, "Beginning from the stem", "Ending on the stem". [read at source by me]
4. A slur starts or ends outside staccato and tenuto marks, centred on the mark. If there is an accent, the slur end is usually between the accent and the head. Source: GL, p. 128, "Slurs and articulations". [read at source by me]
5. IMSLP's typesetting guideline asks only that each tie or slur visibly start and end at a note. The end need not be at the note centre, but must be close enough to clearly belong to it. Source: IMSLP:Typesetting Guidelines. [read at source by me]
6. Dorico's default slur end is 1/2 space above a head in a space and 1/4 space above a head on a line. On the stem side, slur ends sit a short distance from the stem end. A staccato or tenuto mark sits inside the slur end, which lifts the end. An accent sits outside the slur end. Source: DOR 5.1, "Slur endpoint positions". [read at source by me]
7. LilyPond's essay says that in the hand-engraved edition it compares, slurs lie closer to the noteheads than in the computer-engraved one. It gives no number. Source: LilyPond Essay on automated engraving, 1.1 "The LilyPond story", and 1.3 "Beauty contests" (the slur scoring example, where one candidate grazing a head is penalised). [read at source by me]

## 2. Curve direction (single notes, chords, two voices)

1. Ties curve opposite to the stem: stem down means the tie curves above the head, and stem up means it curves below. A tie on a whole note is treated as if the note had a stem. Where the two notes' stems point in different directions, the tie is placed above. Source: GL, p. 145, "Direction on the staff". [read at source by me]
2. Two parts on one staff: ties and slurs go above for the upper part and below for the lower part. Source: GL, p. 125 (slurs) and p. 145 (ties). [read at source by me]
3. A slur goes on the notehead side if all stems agree. When stems point both ways, the slur is always placed over. A very long phrase may be placed over regardless of stem direction. Source: GL, p. 122, "Slur direction on the staff". [read at source by me]
4. A slur that begins and ends on the same pitch, and so could be mistaken for a tie, goes on the stem side. Source: GL, p. 126, "Differentiating slurs from ties". [read at source by me]
5. Dorico: if the stems at the two ends agree, the tie curves away from the notes on the notehead side. If they differ, it curves upward by default. With several voices, ties go on the stem side of each voice. Where pitches overlap or interlock (seconds), all voices are treated as one. Source: DOR 5.1, "Tie curvature direction". [read at source by me]
6. ELN says the slur is "regularly" drawn toward the note heads. For ties it says the head side is the usual placement (notation rule 6). Source: ELN, section 100 and rule 6. [read at source by me]
7. Wikipedia: a slur goes above when stems point down and below when stems point up. Ties usually go opposite to the stem unless two or more voices sound at once. Source: Wikipedia "Slur (music)" and "Tie (music)". [secondary source]
8. A slur slopes with the phrase: up for an ascending phrase, down for a descending one. It stays level when it begins and ends on the same note. Source: GL, p. 125, "Slur direction". [read at source by me]

## 3. Ties in chords

1. For a chord, the highest tied note's tie is above and the lowest tied note's is below. For notes in between, ties on the middle line and above go above, and ties below the middle line go below. Source: GL, p. 147, "Direction of ties for chords". [read at source by me]
2. For tied notes a second apart, the ties go in opposite directions wherever possible. Ties on seconds should have their ends adjusted so they do not collide. Source: GL, p. 147. [read at source by me]
3. If only some notes of the chord are tied, the uppermost tied note takes its tie above and the lowermost takes its tie below. Source: GL, p. 147. [read at source by me]
4. The ends of ties within one chord are aligned with each other. Source: GL, p. 147, "Alignment of tie ends". [read at source by me]
5. Dorico: for an even number of tied notes, ties split evenly between curving toward the notehead end and the stem end. For an odd number, most curve toward the notehead end. In chords with both tied and untied notes, ties curve toward the stem end by default. Source: DOR 5.1, "Tie curvature direction". [read at source by me]
6. In a measured arpeggio, ties are sometimes extended to the whole unbroken chord to avoid clutter. GL calls this "traditionally considered incorrect". Source: GL, p. 148, "Ties in measured arpeggios". [read at source by me]
7. Whole chord held: each note gets its own tie. If only some notes are held, the tie goes only on those. Source: Wikipedia "Tie (music)". [secondary source]
8. One slur serves a whole chord when there is one stem per chord. Source: GL, p. 125, "Slurs with chords". [read at source by me]
9. Old practice of a single tie for a whole chord: nothing found.

## 4. A tie and a slur together

1. Modern rule: a slur must include both notes of the tie, whether the tie is at its start or its end. Source: GL, p. 127, "Beginning or ending with a tie". [read at source by me]
2. Exception ("elision"): where one phrase ends and the next begins on tied notes, the first slur may end on the first tied note and the second may begin on the second tied note. Source: GL, p. 127, "Elisions". [read at source by me]
3. Dorico says modern practice starts the slur on the first note of the tie chain and ends it on the last. In historical editions the slur may instead end on the first note and start on the last. The reason given is that shorter slurs take less vertical space. Source: DOR, "Slur position relative to tie chains". [read at source by me]
4. When slur and tie occur together on chords, put the slur on the side opposite the tie, at a noticeable angle, so they cannot be confused. Source: GL, p. 126, "Differentiating slurs from ties". [read at source by me]
5. When a slur connects chords with tied notes inside, GL's advice is to combine the tied notes into a single note with the opposite stem direction. Source: GL, p. 126. [read at source by me]
6. Dorico puts a slur end 1/4 space beyond an existing slur or tie that starts or ends on the same note. Source: DOR 5.1, "Slur endpoint positions". [read at source by me]
7. A tie and a slur can coexist, but must be made visually distinct. Source: Wikipedia "Tie (music)". [secondary source]
8. A forum thread reports editors who leave out a tie when the two notes lie under a longer slur. This is a risk that no tie is printed at all under a slur. Source: notat.io forum thread "Inquiry on the origin of ties" (search result). [secondary source]

## 5. Chains of ties

1. With more than two tied notes, a separate tie joins each neighbouring pair. Source: GL, p. 146, "Multiple tied notes". [read at source by me]
2. For a slur on a tie chain, see 4.3 (modern slur covers the chain, old editions may end on the first note). Source: DOR. [read at source by me]
3. Avoid tied notes inside a beamed group where practical, and break the beam group where the tie falls. Source: GL, p. 36, "Ties and beams". [read at source by me]

## 6. Across a barline, a system break, a page turn

1. A tie that wraps to a new staff ends level with the end of the staff, and its second half continues immediately after the key signature (or clef). Both halves keep the same horizontal level. Source: GL, p. 146, "Wrapping from staff to staff". [read at source by me]
2. A slur that wraps ends at a slight angle (ascending or descending) aligned with the end of the staff. On the next staff it continues at a slight angle right after the key signature or clef. Its first note must be far enough to the right that it is clear the slur does not begin on that note. Source: GL, p. 125, "Wrapping from staff to staff". [read at source by me]
3. A wrapped slur stays over if it was over, and under if it was under. Its slope continues logically from the previous staff. Source: GL, p. 125. [read at source by me]
4. If a time signature falls where a tie runs, the tie is broken so it does not hit the time signature. Source: GL, p. 148, "Adjustment of ties". [read at source by me]
5. Dorico: ties across a system break have both ends centred on the noteheads' own height, so the vertical position is the same on both sides. Tie ends for accidentals across the break are positioned automatically. A minimum tie length at the start of a system is an option, and the spacing of the first notes may be widened to give the tie room. Source: DOR 5.1 pages and forum (search summary only for the spacing remark). [read at source by me for ends; secondary source for spacing]
6. MUSCIMarker's annotation rule treats each half separately: annotate each half and attach only the notes in that half. A single-note half is flagged by validation but is acceptable, and both halves are marked as the same class. Source: MUSCIMarker documentation, "Annotation Instructions". [read at source by me]
7. Second half printed or not at a page turn: nothing found.

## 7. Accidentals on a tied note

1. An accidental carries over to a tied note in the next bar, and reappears only when the note is struck again. Source: GL, "Accidentals" (p. 34-35 area, line "An accidental carries over to a tied note"). [read at source by me]
2. ELN: when a chromatically altered note is tied across a barline, many composers do not repeat the accidental in the new bar, unless a new staff or page begins at that point. If the same altered tone is struck again right after the tied notes, it takes the accidental again. Source: ELN, section 30. [read at source by me]
3. GEH: the accidental carries across the barline through a tie for the tied notes' combined value. Unless repeated, the note then returns to its normal pitch for the rest of the measure. Source: GEH, section 25, Figs. 16-17. [read at source by me]
4. Courtesy accidental at a new line: ELN (rule 2 above) is the only primary-text hint, as the case of a new staff. Whether it is parenthesised: nothing found in this pass. MOLA's "Music Preparation Guidelines": I extracted the text of the PDF I could read and it has no statement on ties or tied accidentals. Source: ELN section 30; MOLA PDF text. [read at source by me]
5. A tied note whose second end carries an accidental pushes the tie end to the right of the accidental, which Dorico handles automatically. Source: DOR search summary, "ties across breaks". [secondary source]

## 8. Slurs over rests, grace notes, nested slurs, dashed slurs

1. Grace-note slurs are usually smaller to match the notes. As grace notes are stemmed up, the slur is usually below, and may sit more toward the inner edges of the heads. A grace-note slur may elide with the main slur. Source: GL, p. 127-129, "Grace-note slurs". [read at source by me]
2. A short slur used as "let ring" goes only on notes of long duration and is angled slightly. A fermata is placed outside the end of a slur. Source: GL, p. 129, "Let ring slurs". [read at source by me]
3. Broken (dashed) ties are used to accommodate lyrics for multiple verses. Source: GL, p. 148, "Broken (dashed) ties". [read at source by me]
4. A true phrase mark on bowed-string parts uses a broken line, because slurs there also mean bowing. Source: Wikipedia "Slur (music)". [secondary source]
5. A slur with a number marks an irregular group such as a triplet. ELN adds that this slur is drawn shorter than a tie or legato slur, to keep it distinct. Source: GEH section 55 D; ELN section 14 and 17. [read at source by me]
6. Dots under or over a slur or tie mark notes as somewhat detached. Source: GEH, section 56. [read at source by me]
7. Slurs over rests, and nested slurs in orchestral plates: nothing found.

## 9. Laissez-vibrer, ties to nothing, ties into first/second endings

Nothing found in this pass. The only near hit is GL's "let ring" short slur (see 8.2). Dorico forum titles about ties in second endings appeared in search results but I did not read them.

## 10. Tremolo and tied notes

Nothing found. (GL's tremolo chapter, pp. 150-151, was visible but I found no tie-specific line.)

## 11. Lengths, heights, and short slur versus tie (most important)

1. GEH: a slur may be very short and look much like a tie, or very long. Its length and shape alone do not identify it; its function does. Source: GEH, section 55. [read at source by me]
2. GL: the tie's shape is somewhat like a slur's, but "the placement, positioning and use" differ, so the two should not be confused. Source: GL, p. 143, "Ties". [read at source by me]
3. Endpoint x position separates them in GL: a tie begins right of the first head and ends left of the next, off the heads (and right of any dot). A slur's ends are centred on the heads (notehead side) or at the stem (stem side). Source: GL, pp. 123-124 vs pp. 143-144. [read at source by me]
4. Endpoint y: a tie begins and ends at the same horizontal level. A slur between notes a line or space apart follows the pitch direction (slopes up for rising, down for falling). Source: GL, p. 143 (tie "same horizontal level") vs p. 125 (slur direction). [read at source by me]
5. Side: the tie is opposite the stem, on the head side. A slur between two same-pitch notes that could be mistaken for a tie is put on the stem side, so the same-pitch curve on the stem side is a slur. Source: GL, p. 145 vs p. 126. [read at source by me]
6. Staff-line behaviour: the centre of a tie curve sits in a space and avoids touching lines. The ends may cross a line slightly, since that is better than just touching. Longer ties raise or lower the curve centre to the next space. The shape should be kept so that it "looks like a tie, not a slur", even in uncommon cases. Source: GL, p. 145 "Placement on the staff", p. 148 "Adjustment of ties". [read at source by me]
7. Pitch: a tie joins two consecutive notes of the same pitch (an enharmonic tie, such as C sharp to D flat, is allowed). A slur spans notes of different pitch. Source: GEH 54 and Fig. 31; ELN section 34. [read at source by me]
8. REB (survey Table 1 and Section on musical reconstruction): a tie "almost touches the notehead centre" while a slur is "set somewhat above or below" the head. It also says that to decide whether a curved line between two notes is a slur or tie one must consider the pitch of the two notes. Source: REB, Table 1 and the reconstruction section. [read at source by me]
9. Caution: the first and second sources disagree on how close the tie sits to the head (GL: off the head; REB: nearly touching the centre). Use as a prior only.
10. Same-pitch curves are not always ties. Bach's St Matthew Passion is cited as a case where a curve between same pitches is something else. Source: Wikipedia "Tie (music)" page referenced in search result. [secondary source]
11. History: the tie first appears in print in 1523 (Cavazzoni). Early pianists such as Beethoven used it to indicate gentle reiteration of a repeated pitch. So in older music a tie-shaped line may mean re-striking. Source: Wikipedia "Tie (music)". [secondary source]
12. Numbers for length and height: none found in the paper texts. Dorico offers a tie "height" and "minimum tie length" setting but its pages gave no numbers. Source: DOR 5.1. [read at source by me]
13. MUSCIMA++ counts, for scale: 2601 slurs and 704 ties in 140 handwritten pages, so about 3.7 slurs per tie. Source: MP, symbol-count table. [read at source by me]

## 12. Nineteenth-century plate practice and publisher differences

1. Nothing found on Litolff, Breitkopf and Haertel, Novello, Peters or Simrock specifically.
2. The one period-style hint on old practice is the Dorico page (4.3): older editions may end the slur on the first note of a tie chain and begin it on the last. This is attributed to "historical editions" in general, with no publisher named. [read at source by me]

## 13. How OMR systems bind slurs and ties and tell them apart

1. REB: the tie versus slur decision needs the pitch of the two notes. Source: REB, Section 3. [read at source by me]
2. MP: noteheads in a chord share slur and beam symbols, a stem, and flags. Accidentals, ledger lines, ties and ornaments link only to the head they directly affect. Source: MP, Fig. on the notation graph, plus search summary of the MUSCIMarker page. [read at source by me for the first part; secondary source for the tie remark]
3. MUSCIMarker guidance: link a slur to every notehead it affects (ties link two heads). In a chord all heads share the slur. A grace note's slur is shared with its main note. Source: MUSCIMarker "Annotation Instructions". [read at source by me]
4. US patent 7847175 (a score recognition device): recognise slurs and ties after the notes, restricting candidates to those near detected notes. The arc shape, original thickness and relation to the notes decide slur versus tie. I could not read the patent text (scanned image), so I rely on search summary. Source: USPTO 7847175. [secondary source]
5. A convolutional sequence model represents a tie by giving the first note the pitch and replacing later tied notes' pitches with a tie marker. Source: arXiv 1707.04877 (search summary only). [secondary source]
6. Audiveris handbook "Curves" page: not reached (404).

## Sources reached and read

- Gehrkens, Music Notation and Terminology (1914), Project Gutenberg #19499: read the tie and slur sections (section 54-56, 25, 5).
- ELN (archive.org elementsofnotati00bussuoft), both halves of the text for tie and slur.
- Gerou and Lusk, Essential Dictionary of Music Notation, chapters on Slurs and Ties and the accidental and tremolo pages (archive.org OCR, extracted myself).
- Dorico Pro 5.1 help: slur endpoint positions, slur project-wide options (summary only), slur position relative to tie chains (v3 archive text), tie curvature direction, ties project-wide page (only an overview).
- LilyPond Essay (big page, v2.25) and the Learning Manual page on slurs versus ties.
- MOLA Music Preparation Guidelines (PDF text, about 18 000 characters): no statement on ties or slurs.
- IMSLP Typesetting Guidelines; Wikipedia "Tie (music)" and "Slur (music)".
- REB (2012), PDF text read by me; MUSCIMA++ arXiv paper, PDF text read by me; MUSCIMarker annotation instructions.

## Sources tried and not reached

- Gamble, Music Engraving and Printing: the archive.org copy (musicengravingpr0000gamb) is a lending copy. The text URL returned navigation only, then 401. Not read.
- Nineteenth-century German Notenstich and Notenschrift manuals, Novello primers: no full text found by search.
- Behind Bars (Gould): no free text found.
- Sibelius and Finale manuals, MuseScore handbook style pages: not read in this pass.
- Dorico tie options pages for numeric defaults and ledger-line avoidance: the 5.1 page is an overview only, and the archive host returned 403.
- Audiveris Curves page: 404. US patent 7847175: image-only PDF. MuseScore forum node 372471: 403.
- LilyPond Notation Reference chapters on ties, slurs and laissez vibrer and the tie-formatting source comments: not read.
