# Engraving rules on ties and slurs: research report

Marks: [read at source] = the page was fetched and the statement is on it; [secondary source] = a forum, tracker or search summary that reports the rule (often citing a book I could not open); [from general knowledge, not verified] = standard practice from memory, no source reached.
None of the printed manuals (Gould, Ross, Read, Stone, Powell, Henle/Baerenreiter/Breitkopf/Schirmer manuals, MOLA) could be reached. Statements attributed to them are second-hand.
Abbreviations: Coulon = J.-P. Coulon, "Repository of music-notation mistakes" (PDF, 2011, musixtex docs on CTAN; text read, figures not readable). DoricoDoc = Steinberg Dorico help pages. LP = LilyPond docs. A-SlurInter / A-SlursBuilder = Audiveris source files (SlurInter.java, SlursBuilder.java, development branch), read via raw GitHub.

## 1. Where a tie and a slur start and end against the noteheads

1. A tie runs from just inside one notehead to just inside the next, ties being kept close to the heads; a slur starts and ends just above (or below) the heads. [Powell, "Music Engraving Today", as quoted on a MuseScore forum] [secondary source]
2. A tie normally extends from notehead to notehead without touching them. [Ross, "The Art of Music Engraving", as quoted via search summary] [secondary source]
3. Coulon rule 3.1: a slur takes off and lands above or below the CENTRES of the heads; a tie takes off and lands vertically aligned with the BOUNDARY (edge) of the head and not higher than the head. Slur ends may move off the head centre only to avoid colliding with stems. So a tie is "quieter" (lower, closer to the head) than a slur. [Coulon, sec. 3.1] [read at source]
4. In LilyPond the tie keeps a small gap from the notehead (default 0.2 staff-space) and a larger gap from a stem (0.35). [LP internals, Tie, details: note-head-gap, stem-gap] [read at source]
5. LilyPond tie tips are kept off staff lines by a clearance (tip 0.45, centre 0.6 staff-space), so tie tips sit in the spaces, not on lines. [LP internals, Tie, details] [read at source]
6. Slur ends on the notehead side by default for one voice with consistent stems; the stem side is used when stems must carry the slur (several voices). [MuseScore forum moderators, search summary] [secondary source]
7. On the stem side, slurs on unbeamed notes attach a short distance from the end of the stem; with beams the ends sit over or under the beam. [DoricoDoc slur endpoints; Finale manual, via search summary] [secondary source]
8. Where stems of the group point in different directions, Dorico puts slur ends close to the heads so the curve follows the pitch contour. [DoricoDoc via search summary] [secondary source]
9. Slur end points are about centred horizontally on the noteheads in traditional practice. [MuseScore forum comment, search summary] [secondary source]
10. A slur's ends should not rest on or merge into a staff line (Audiveris rejects candidates whose end lies within 0.2 interline of a line at a shallow angle of at most 15 degrees). This is a recognizer's rule, not an engraving rule. [A-SlursBuilder] [read at source]

## 2. Curve direction

1. Single notes, both stems the same direction: the tie curves away from the notes, on the notehead side (opposite the stem). [DoricoDoc tie direction; Gould via MuseScore forum] [read at source for Dorico; secondary for Gould]
2. Single notes with stems in different directions: the tie curves up by default in Dorico; Gould is quoted as "curve away from the stems". [DoricoDoc; MuseScore forum] [read at source; secondary source]
3. Chord, single voice, even number of tied notes: the ties split evenly, upper half curve up, lower half curve down. Odd number: the extra middle tie goes toward the notehead side. [DoricoDoc tie direction] [read at source]
4. Outer ties of a chord point outward (top tie up, bottom tie down); only inner ties of chords of more than two notes vary between editors. [MuseScore developer on Gould, search summary] [secondary source]
5. Chord with both tied and untied notes: ties curve toward the stem end by default (Dorico), changeable. [DoricoDoc] [read at source]
6. Two or more voices on one staff: ties sit on the stem side of each voice (up-stem voice up, down-stem voice down). Where pitches overlap or interlock across voices, treat all as one chord. [DoricoDoc] [read at source]
7. A slur goes on the notehead side for a single voice; in two voices the upper voice slur goes above, the lower below. [general practice; MuseScore forum] [secondary source]
8. In LilyPond a tie or slur in polyphony must stay in its voice, and the direction can be forced (tieUp/Down, slurUp/Down). [LP notation, ties and slurs pages] [read at source]
9. A slur is under-curved (tips up) or over-curved (tips down); MusicXML encodes this as orientation (overhand = tips down, underhand = tips up) separate from placement above/below. [MusicXML 4.0 reference, tied and slur] [read at source]

## 3. Ties in chords

1. One tie per tied note; do not use a single tie for a whole chord. Some earlier epochs used one tie for all notes of a chord, but this is now so often misread that every tie should be drawn. [Coulon 3.3] [read at source]
2. In LilyPond a tie on a chord connects only heads with equal pitch; unequal chords get no tie for the odd heads. [LP notation, ties] [read at source]
3. Inner ties of a chord are shorter and stay in the spaces between heads; two ties in the same space are kept apart by a tie-to-tie collision distance (0.45 staff-space in LP). [LP internals, Tie details] [read at source]
4. Ties on an interval of a second: the two ties go in opposite directions (outer ones outward), and the heads of the second are displaced left/right as usual; the tie on the displaced head starts after it. [LilyPond list post via search summary] [secondary source]
5. Stagger: tie tips of neighbouring ties in a chord can start at different x because heads of a second are offset; tips need not be aligned. [from general knowledge, not verified]
6. Inner ties on dotted heads may start before the dots or after them (MuseScore options); the option exists because dots sit in the space where the tie would start. [MuseScore handbook] [read at source]
7. Ties may be "inside" (start/end beside the heads) or "outside" (above/below the heads); single notes and chords have separate defaults. [MuseScore handbook] [read at source]
8. A chord's ties must be balanced vertically (LP penalises an uneven vertical gap between the outer ties and an uneven length). [LP internals, Tie details] [read at source]

## 4. A tie and a slur together

1. Of two curves stacked, the tie is the one nearer the heads; the slur is outside it. [general practice; LP `avoid-slur` default "inside" keeps the tie within the slur] [read at source for the LP default; the rule itself [from general knowledge, not verified]]
2. Modern default: a slur starts on the FIRST note of a tied group and ends on the LAST note of it, so the slur shows the full length of the phrase. [DoricoDoc, slur position relative to tie chains, via search summary] [secondary source]
3. Historical editions: some older editions end a slur on the FIRST note of a tied group and start it on the LAST, which saves vertical space (shorter slurs). [DoricoDoc via search summary] [secondary source]
4. A slur can be started in the middle of a tie chain only by hand; the choice is first-or-last, not arbitrary. [Steinberg forum reply, search summary] [secondary source]
5. A tie and a slur on the same side of the same head is legal (Audiveris allows it) while two slurs on the same side of one head are flagged. [A-SlursBuilder] [read at source]
6. Coulon 3.5 treats the combination of ties and slurs (bowed-instrument case: tie inside a slur, slur kept as one long curve) as obvious; figures unreadable. [Coulon 3.5] [read at source, text only]
7. Notes joined by a tie plus a dot or ornament: placement of the sign relative to the tie is addressed in Coulon 3.4 (figures only). [Coulon 3.4] [read at source, text only]

## 5. Chains of ties

1. A chain (A tied to B tied to C) is a series of ties of the same pitch, each drawn separately; each tie is its own start/stop pair. [MusicXML tied element] [read at source]
2. Dorico and others treat the chain as a "tie chain" for slur-ending purposes (see 4.2). [DoricoDoc] [secondary source]
3. In a chain, directions are normally kept the same for the whole chain unless stems change. [from general knowledge, not verified]
4. A note in the middle of a chain has both a stop and a start tie on it; the MusicXML order of the two elements must match the score. [MusicXML tied element] [read at source]

## 6. Across a barline, a system break, a page turn

1. A tie across a barline is a normal tie; it is used where a note crosses the barline. Barline ties are usual in both old and modern scores. [LP notation, ties] [read at source]
2. Across a system break, a tie is drawn as TWO half-ties: the first piece runs from the first note to the end of the system; the second piece starts at the start of the next system, in front of the second note, and ends at it. [MusicXML tied continue; general practice] [read at source for encoding; general rule from general knowledge, not verified]
3. The second half starts after the clef and key signature (and time signature if any), not before the clef: it hangs in the space just before the second note. [general practice] [from general knowledge, not verified]
4. The two pieces are shorter and flatter than a full tie, with the open tip pointing away from the note ("hanging"); MuseScore gives hanging ties a minimum length. [MuseScore handbook (minimum length); rest from general knowledge] [read at source for the minimum length]
5. The slur is the same: two partial slurs, the second starts at the left of the next system (after the key signature) and ends on the note; the partial slurs may follow the contour of the notes they span or angle away from the staff. [MuseScore handbook; MusicXML slur continue] [read at source]
6. MusicXML: the slur and tied elements of type "continue" carry the extra bezier data for the pieces on each system. [MusicXML 4.0, slur and tied] [read at source]
7. LilyPond places a broken tie's second piece high on a tied note with an accidental, to clear the accidental; a broken slur ends lower, so it may meet the accidental. A contributor says this slur placement follows Gould's convention; another says he has seen published broken ties crossing the accidental. No firm rule. [LilyPond user list, Nov 2021] [secondary source]
8. A tie's second half is not always printed: a hanging tie to a note on the next system is sometimes omitted in old editions; printing the second half is the modern rule. [from general knowledge, not verified]
9. A tie across a page turn is the same as across a system break; a tie across a page turn is avoided if possible by the engraver (page turns are placed at rests). [Coulon 1.2 on page turns, indirect] [read at source (page turns only)]
10. Audiveris pairs a slur ending the system to a slur starting the next system if the facing heads are on the same part-relative staff and their pitch positions differ by at most 4 interlines; the match is kept inside one sheet (page). [A-SlurInter] [read at source]
11. Audiveris "ending orphan": a slur with no right head and no right extension that ends past the staff's right edge or in the last measure past its midpoint; "beginning orphan": no left head and no left extension and starts in the first measure before the midpoint of the measure after the staff header. [A-SlurInter] [read at source]
12. Audiveris cross-system ties need tie-compatible heads and the same part-relative staff index, and may even cross sheet boundaries. [A-SlurInter] [read at source]

## 7. Accidentals on a tied note

1. A tied note needs no new accidental at the second note in the next bar if it is the same pitch; the accidental is not repeated after a barline for a tied note. [Wikipedia accidentals, via search summary; MuseScore] [secondary source]
2. At the start of a new system, the accidental is repeated as a courtesy accidental (often in parentheses) on the continued tied note; Gould (pp. 80, 112) is cited. [MuseScore feature request citing Behind Bars, Steinberg forum] [secondary source]
3. This is not universal: some editions (an Eulenburg Stravinsky edition is named) omit the reminder; keyboard music can be clear without it. [LilyPond tracker; Finale list] [secondary source]
4. Dorico historically did not offer the reminder at a system start because accidentals are computed before system breaks are known. [Dorico developer reply, via search summary] [secondary source]
5. Later notes of the same pitch in the same bar are governed by the usual bar rule: a tied-over accidental does NOT carry beyond the tie in the next bar, so a later note in that next bar of that pitch is read by the key signature unless re-marked. [from general knowledge, not verified]
6. Audiveris tie-compatibility: same step and octave, and accidentals must match (both absent or same shape); other accidental differences are left to the caller. [A-SlurInter] [read at source]
7. Coulon section 4 (accidentals) discusses cautionary accidentals and notes some redundant ones in old editions are legitimate. [Coulon 4.11] [read at source, text only]

## 8. Slurs over rests, grace notes, nested, phrase, dashed

1. A slur must start and end on notes, not rests; a slur across a rest is allowed in a phrase, but ends are on notes. [from general knowledge, not verified]
2. Grace notes: a slur from a grace note to the main note is shorter; a grace-note slur with the main note slur on top is common; Dorico has a separate option for slurs starting on a grace note and ending on tied notes. [DoricoDoc via search summary] [secondary source]
3. Nested slurs: the inner slur is drawn closer to the notes, the outer one outside it, and the two do not cross. [from general knowledge, not verified]
4. A phrasing slur is a longer slur over shorter articulation slurs; LilyPond draws it as a separate object, nearly identical in look. Overlapping slurs in one voice need labels. [LP notation, slurs] [read at source]
5. A dotted slur is the best way to mark an editorial slur. [Coulon 3.6] [read at source]
6. LP supports solid, dotted, dashed, half-dashed and half-solid slur and tie styles; MusicXML line-type supports solid, dashed, dotted, wavy. [LP; MusicXML] [read at source]
7. LP "doubleSlurs" draws two slurs for legato chords (one above the other). [LP notation, slurs] [read at source]

## 9. Laissez vibrer and other ties to nothing; repeat ties

1. Laissez vibrer: a tie that connects a note to nothing; used in harp, piano, percussion, strings. [LP notation, ties] [read at source]
2. MusicXML encodes it as a tied element of type let-ring on a single note. [MusicXML tied] [read at source]
3. A tie into a first or second ending: the tie from the last bar before the repeat jumps to the second ending; in print a short "hanging" tie or l.v.-style tie is shown at the first note of the second ending. [Steinberg and MuseScore forums, search summary] [secondary source]
4. LP \repeatTie marks a tie that enters an alternative ending; a tie that reaches an ending normally needs no mark. [LP notation, ties] [read at source]
5. A tie attached to only one note (to a repeat or coda) uses two tied elements on that note, start first then stop, in the order of the score. [MusicXML tied] [read at source]
6. The l.v. on the first note of a second ending is just a graphic sign of a tie back; "a long-standing tradition" in engraving. [Steinberg forum, search summary] [secondary source]

## 10. Tremolo and tied notes

1. A tie between tremolo (bowed or fingered) notes is normal; the tremolo strokes are drawn on the stem and the tie is drawn as usual. [from general knowledge, not verified]
2. Fingered tremolo between two pitches is drawn with a beam; it uses slur-like curves only if stated; do not read the curve as a tie unless the pitches match. [from general knowledge, not verified]
3. A tie from a tremolo note to another, where the stroke count carries on, is rare and the tie goes to the notehead as usual. [from general knowledge, not verified]

(I found no source on this subject; treat section 10 as unverified.)

## 11. Lengths and heights; tie vs short slur between two notes a line or space apart

1. A tie joins two notes of the same pitch; a slur joins different pitches. This is the defining difference, not the drawing. [MuseScore handbook; MusicXML] [read at source]
2. By drawing: a tie is, by default, slimmer and often flatter than a slur; the flat shape is "something nice to have", but the same-pitch relation is the only criterion that tells the player it is a tie. [MuseScore forum, search summary] [secondary source]
3. The ends differ: tie ends sit at the head edge or inside it, not higher than the head (Coulon 3.1); slur ends sit above or below the head centre, and farther from the staff on the notehead side. For notes a step apart, the tie's two ends are at one height, the slur's ends differ by about a line or space. [Coulon 3.1] [read at source; the "differ by a line or space" part is from general knowledge, not verified]
4. A tie never slopes; a short slur between two notes a line or space apart slopes from the lower head to the higher head. A tie has two tips on one horizontal level (same pitch = same staff position). [from general knowledge, not verified]
5. LilyPond tie height is capped at 1.0 staff-space (height-limit) with a shape ratio of 0.333, while slur height limit is 2.0 with a ratio of 0.25. So a LilyPond tie is lower than a slur of the same length. [LP internals, Tie and Slur] [read at source]
6. LilyPond tie thickness is 1.2 (the same default as a slur) at the widest point, line-thickness 0.8. So thickness alone is not a reliable difference in LilyPond; in print, hand-drawn ties are often thinner at the ends. [LP internals] [read at source]
7. LP tie `between-length-limit` of 1.0 and a minimum-length penalty make a tie have a lower limit on length; ties between adjacent notes are normally one note-gap long, but a tie can span a barline. [LP internals, Tie details] [read at source]
8. A tie joins only ADJACENT notes of the same line in the same voice: nothing else of that voice stands between the two heads. [Audiveris: no chord intrudes into the space between the heads, over about 25% of the box height] [read at source]
9. Audiveris tie test (a slur becomes a tie only if all hold): both ends have heads, same staff; same step and octave; same accidental state; right head at most one measure beyond the left; no other chord in the box spanning both heads and stem tails (intrusion over about 25% of the box height disqualifies); neither end shares a beam group with a chord in the box; mirrored heads ignored. [A-SlurInter] [read at source]
10. Therefore OMR tie-vs-slur is decided by PITCH EQUALITY of the two bound heads, not by shape. If one head's pitch is misread by one line or space, a true tie is wrongly called a slur and a short slur can be called a tie. [inference from A-SlurInter] [read at source, inference mine]
11. Audiveris slur candidate limits: width at least 0.7 interline (full credit at 1.5), bulge (height) at least 0.07 (full credit at 1.0), mid-angle at least 10 degrees from vertical (full 25), arc spans at most 190 degrees (best 170 to 190), minimum radius 0.4, seed length at least 0.5. These are inclusive of ties. [A-SlursBuilder] [read at source]
12. A US patent (7847175) describes a tie-vs-slur step done late in the pipeline: thin the leftover ink near detected notes to an arc, then classify using arc shape, stroke thickness of the original image, and the associated notes. I could not read its text. [patent, via search summary] [secondary source]
13. A curve between two same-pitch notes is NOT always a tie (a CCARH article says so, citing Bach's St Matthew Passion): it can be a slur. [CCARH, via search summary] [secondary source]
14. ISMIR 2014 evaluation paper: tie read for slur (and the reverse) does not change rhythmic accuracy, which is why it is a known lower-cost error class. [ISMIR 2014 paper, via search summary] [secondary source]

## 12. Nineteenth-century plate practice and publisher differences

1. Plate engravers punched noteheads and clefs but cut slurs and beams by hand; slur shape therefore varies more from plate to plate than in modern output. [Museums Victoria; Henle plate example, via search summary] [secondary source]
2. In lithographic reprints from plates, fine slurs and ties came out faint or vanished (Chopin first editions study). A missing curve may be a reproduction loss. [Chopin online (chopinonline.ac.uk), via search summary] [secondary source]
3. Some older editions put a slur on the first note of a tied group and end it on the last in reverse (see 4.3). [DoricoDoc via search summary] [secondary source]
4. Old editions may repeat redundant accidentals. [Coulon 4.11] [read at source]
5. In older prints one tie sometimes served for a whole chord (Coulon 3.3). [read at source]
6. I found nothing reachable on how Litolff, Breitkopf & Haertel or Novello differed from each other on ties and slurs. [no source] [from general knowledge, not verified: none]

## 13. How OMR systems bind a slur/tie to notes and decide tie vs slur

1. Audiveris builds slur candidates from arcs, fits circles, grades them by shape, then prunes overlapping ones (shared end point keeps the best grade; short candidates (less than half the longest) removed; those riding a staff line removed). [A-SlursBuilder] [read at source]
2. Each slur end is linked to a head by a SlurHead relation on a left or right side; the search areas are at each end of the curve and the best left/right head pair is chosen. [A-SlurInter] [read at source]
3. A slur with a missing head at an end and no cross-system extension is "abnormal"; ties are exempt from that check. [A-SlurInter] [read at source]
4. A slur is a tie when the conditions in 11.9 hold; this is tested on the heads found, so tie status depends on correct head pitch. [A-SlurInter] [read at source]
5. Cross-system: slur pairs are matched by facing heads (same part-relative staff, at most 4 interlines apart); orphans that match nothing are purged unless manual. [A-SlurInter, A-SlursBuilder] [read at source]
6. When several ties leave a chord toward the same side from different chords, Audiveris splits the chord. [A-SlursBuilder] [read at source]
7. Audiveris data model: each system has its own graph of interpretations with relations; only the strongest survive. [Audiveris docs, via search summary] [secondary source]
8. A practitioner (MuseScore forum, OMR researcher) says bounding boxes are poor for slurs and the underlying parametric curve should be fitted and stored. [forum, search summary] [secondary source]

## Sources reached
- Audiveris source on GitHub (raw): SlurInter.java and SlursBuilder.java [read].
- LilyPond docs: notation pages for ties (writing rhythms) and slurs (expressive marks as curves); internals pages for Tie and Slur [read]. The essay page had nothing on ties and slurs.
- W3C MusicXML 4.0 reference: tied and slur elements [read].
- Coulon, "Repository of music-notation mistakes" (CTAN PDF, text only) [read].
- MuseScore handbook, slurs and ties [read]; LilyPond-user list post Nov 2021 [read].
- Dorico Pro 5.1 tie curvature direction page [read].
- Web-search summaries (second-hand) for: Dorico slur-position and tie options, MuseScore/Steinberg forum threads, Wikipedia accidentals, Finale manual, CCARH article, ISMIR 2014 paper, US patent 7847175 abstract, Chopin online printing notes.

## Sources not reached
- Elaine Gould "Behind Bars"; Ted Ross; Gardner Read; Kurt Stone; Powell "Music Engraving Today" (all quoted only second-hand); Henle, Baerenreiter, Breitkopf, Schirmer house rules; MOLA guidelines.
- Dorico tie placement/options pages on archive.steinberg.help (403); MuseScore forum node pages (403); Sibelius, Finale full handbooks, SMuFL, MNX text.
- Audiveris wiki/handbook pages on slurs (404); Hankinson McGill thesis (table of contents only); the patent text (scanned image).
- Any source on Litolff, Breitkopf & Haertel or Novello practice; any source on tremolo with ties (section 10 is unverified).
