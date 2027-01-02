# Facts about the page that are load-bearing

Each of these has cost at least one lane and is still true. Moved out of
`CLAUDE.md` §10 on 2026-10-13 (`docs/claude-md-migration-2026-10-13.md`),
with Sean's rulings of 2026-10-12/13 added at the end. Sean's rulings are
the dated lines in `docs/DECISIONS.md`. How the two relate (Sean,
2026-10-13):

1. **They must never quietly disagree.** When a ruling changes or narrows a
   fact here, this file is updated in the same commit, saying where it
   applies.
2. **Every ruling carries its scope**: general, or a named publisher /
   score / kind of staff. A scoped ruling is never applied outside it.
3. **A lane that finds the two disagreeing does not pick a winner.** It
   stops and asks Sean (with a crop where that helps).

The conventions registry (`tools/omr/conventions.py`) is the
machine-readable form.

## 1. Rhythm and notation

- A whole rest means the BAR whatever the meter; a lone quarter rest does
  not. A lone dotless whole rest is the bar, sized to the `<time>` in force
  (ROADMAP 2.98, print-confirmed 12 of 12, 2026-10-12).
- **A whole or half rest never touches two staff lines** (Sean, 2026-09-29:
  *"The rest should never touch 2 different staff lines."*; scope: whole and
  half rests only; ROADMAP 2.35). **A bar with no notes expects a whole rest**
  (2026-10-01: *"Every measure should have notes or rests."*; accidentals,
  ties and stems each imply notes there; ROADMAP 2.55). **Proximity proves
  nothing**: a rest box and a note box overlapping are two marks *"very close
  together"* (2026-09-29), and a whole rest in a bar refuses no notehead
  (2026-10-01, *"Leave the whole rest alone"*).
- **A whole rest that stands alone in its bar is written as read when the only other notes in that strip of the page belong to the staff above or below** (Sean, 2026-12-24: *"Yes plain"*, answering "May a whole rest that stands alone in its bar be written as read when the only other notes in that strip belong to the staff above or below?", shown seven such bars; SCOPE: general). OURS: the other notes are the neighbour's when their own ink says so -- they stand on the other staff's lines, or hang from it by their ledger lines and stem -- never because they are merely nearer to it, and never by the middle of a box. NEVER: a bar that holds a note or rest of this staff's own, read or unread (his whole-rest m2 tile 2, 2026-10-29: a rest in a bar with a black head and a beam, *"no"*) -- that rest stays a guess or the bar stays marked. Replaces, for these bars, our 2026-10-29 wording "blue when another head or rest shares it" (ROADMAP 2.636).
- **In a bar with more than one voice, a single note or a single rest is unison** (Sean, 2026-11-19, SCOPE:
  general). His words, asked whether to limit it to wind pairs: *I think it should be broader than wind pairs. If there's a rule, it should just be that if there is a measure with multiple voices in it, even if it goes down to a single note or a single rest, those are treated as unisons unless there is a solo marking in the score, giving instruction to go down to a single instrument.*
  NEVER: never read the single note as one player alone, and never write a rest for the other player, unless a
  solo marking is printed. OUR READING (not his words): "solo marking" covers "1.", "2.", "Solo"; no engraving
  manual was reached, the Brahms print agrees where it can be checked (horns bars 91/93, one stem and two
  ties; `benchmarks/voice-line-of-time-2026-11/FINDINGS.md`).
- **Players sharing one staff: one line is unison unless a "1." is printed; two voices are the players divided, upper and lower; back to one line is unison again** (Sean, 2026-12-16, SCOPE: general, any staff of more than one player; unprompted, on lane 2.569's finding): *"If there is a single line and multiple players and somewhere on the staff, it has an A1 or a number one than it is a single player, otherwise all of the instrumentalist play the single line in unison where breaks into two voices those instrumentalist automatically divide up one takes a lower line and the other takes the higher line and when it goes back to a single line, it is implied unison unless there is an A1 or a 1."* NEVER: never read a single line as one player alone without a printed marking; never fold two printed voices into one line. THE MARKINGS, his words the same day when told our reading: *"It can be \"a1\" solo or soli"* -- so "a 1" / "a1", "Solo", "Soli", and "a number one" ("1."). OUR READING (not his words): "I." as the roman form, and "2." / "II." for the second player alone; the marking may stand anywhere on the staff before the passage; how long it holds was not said. No reader of these markings is built. ROADMAP 2.572.
- **"a 2" clarifies that one line is played by both players; it stands over the first single note after two voices** (Sean, 2026-12-28,
  shown Brahms p4 Flute bar 75, a two-note chord then single notes, "a 2" over the first of them; SCOPE: general, any staff shared by
  two players). His words: *"A2 implies that both instruments are playing the same line. The writing went from 2 voice to a single voice - this. Is meant to clarify that even though there is one note - the 2 instruments are still both playing it."* It CLARIFIES: with no
  "a 2" the single line is unison all the same, unless "1." or a solo marking holds (2026-12-16, above). OURS, not confirmed: so an
  "a 2" is never tied to a chord of two different notes when a single note stands under it.
- **A printed "1." holds until the part's next marking ("a 2" or "2.")** (Sean, 2026-12-27, shown Brahms p1 bars 15-18,
  Flute down to Contrabassoon, the "1." over the Oboe's D-flat in bar 15 boxed, and asked how long a printed "1." holds -- this bar only,
  until the part's next marking, or until the phrase ends: *"B"*, the part's next marking; SCOPE: general, any staff shared by
  players). So the first player alone plays from the "1." on, across barlines and rests, until "a 2" or "2." is printed for that part;
  never ended by the barline or a rest alone. OURS, not confirmed: a printed "Solo" or "Soli" holds the same way; a new movement
  or a part's long tacet ends it.
- **Notes on one stem, on a staff shared by two players: one note each -- unless the instrument can play
  several notes at once** (Sean, 2026-11-19, SCOPE: general). Shown Brahms bassoons bar 80 (two dotted notes
  on one stem, two ties): *"One note each"*. Then: *The exception to the chords going to different players would be if the instrument is able to play multiple notes at one time. None of the woodwinds can, but the strings obviously can play double stops and triple stops and quadruple stops.*
  NEVER: never both notes to both wind players; never split a string chord between players on the stem alone.
  OUR READING (not his words): brass goes with the woodwinds (one note at a time); upper note to the upper
  player; where the instrument is not known, neither rule is applied.
- **Timpani, harp and piano are one player per staff** (Sean, 2026-11-19, SCOPE: general): *Timpani is one player as long as it is on one staff. Harp and piano are only one player per staff.*
  NEVER: never two players read from one timpani, harp or piano staff. OUR READING: no unison copy and no
  sharing-out there; two stems at one place are one player's two lines.
- **A rest rectangle above a line is a half rest; below a line it is a whole rest** (Sean, 2026-12-15: *"If the rectangle is above a line, it's a half. If it's below a line, then it's a whole."*; SCOPE: general). Whichever line it is: the side of the line decides, never which line, never the detector's class (the two are the same rectangle). Never a rest from a tie's or slur's ink (his tile 1, same day).
- **In a bar with two voices a half rest moves to another line and is still a half rest; each voice adds up on its own** (Sean, 2026-12-15, on five boxed Mozart rests, `2531-sheets/answers.json`: *"Tile 2 is a half note rest. It's above the line."* ... *"All of those are because there's multiple voices in those measures, and the lower voice adds up and the top voice adds up separately."*; SCOPE: his five Mozart (Barenreiter) tiles; the general wording is OURS). For the reader: which line a rest block stands on does not say its kind; a block sitting on top of a line is a half rest, one hanging under a line a whole rest (2.531's edge rule, OURS, confirmed on those five). Never: a bar's sum taken across both voices to decide the kind.
- **Two silent voices on one staff share ONE whole rest** (Sean, 2026-11-17, SCOPE: general). His words, given
  to replace our vaguer wording: *"When two voices on the same staff both have a full measure of silence, it is
  standard to simplify to a single whole rest centered in the measure. Keeping two stacked whole rests in an
  empty bar creates unnecessary visual clutter and is generally avoided in modern music engraving."* The
  two-stacked-rests exceptions (two players' first bar of silence; dense counterpoint) are *"very very rare"*.
  For the reader: an empty bar on a staff is written with one whole rest, once, in one voice -- never one per
  voice; two whole-rest readings in one bar are one printed rest seen twice. Where the rest sits in the bar is no part of this rule (see the next fact).
  **The simple form** (Sean, 2026-11-17, same evening): *"Whenever there is a whole note rest in a bar, it applies
  to all voices in the previous bar."* Clarified at once: *"I should clarify whenever there is only a whole note
  rest in a bar."* THE RULE AS WE WORDED IT, CONFIRMED BY SEAN (*"I like your version of it"*): a bar that holds ONLY a whole rest is silent for every voice
  that staff was carrying; the writer puts one whole rest and nothing else for that bar -- no second rest, and no
  voice left open to make the bar red.
- **A whole rest need not be centred in its bar** (Sean, 2026-10-29: *"The whole doesn't need to be centered. We just need to be able to read it and claim the ink. If there is nothing else in the bar it should be easy to determine."*; scope: general). Its shape, read against the local lines, decides it; its x position in the bar is not evidence against it.
- **Reading order** (Sean, 2026-10-16: *"Notehead first, stem second, beam or
  flag third"*, then chords sharing a stem, then a tremolo slash or anything
  else; scope: general; ROADMAP 2.149): a later step reads the earlier
  answers and never overturns them, and a head reading *"should not be able
  to be overturned without significant proof"* (2.148).
- **Beam, flag, slash** (Sean, scope: general; ROADMAP 2.69-2.74, 2.126,
  2.146, 2.194): *"A beam must not only connect to its note but also to
  another note"* and *"A beam never has an arc"*, and it is thicker than a
  hairpin's line (2026-10-09); open heads are never beamed except tremolo
  (2026-09-30); *"A hollow note with nothing on the stem is always a half
  note"* (2026-10-09); a flag hook hangs from ONE side of the stem tip, a
  slash crosses both; a hook seen rules out a quarter (2026-10-09); a flag
  seen on a stem is a flag even inside a detector "beam" box (2026-10-22: *"if
  there is a flag it should be treated as a flag"*); *"Clean tip means no
  beam"* (2026-10-16); a staff line between a beam and its stem is not a gap
  (2026-10-15); a beam OWNS the stemmed notes under its width even where the
  ink between stem and beam is broken (2026-10-28: *"the beam covers the
  width of where those notes with stems occur. that is how I would determine
  that they were all 8th notes that belong to that beam even though the ink
  is broken"*; ROADMAP 2.202f) -- qualified 2026-12-03, asked again on a
  stem standing short of its beam: *"sort of but that is a rare thing and it
  could make things worse once you add multiple beams or dotted notes which
  are regular occurrences"*: the beam's cover says the note belongs to the
  group, it does not by itself say WHICH value where the group carries more
  than one beam or a dot; nothing new is built on it. **A second beam may be
  shorter than the first, by the rhythm** (Sean, 2026-12-03, scope: general:
  *"if one beam is connecting 4 notes and another beam is connecting 3 of
  those 4 notes, then you obviously have a dotted 1/8 and 3/16 or an 1/8 and
  3/16"*), so a beam count is read at each note's own stem and never carried
  along the group. **Two beams of the same length can run together** where
  the second is at an angle (same date, on Brahms tiles
  `out/print/beam-2393-tiles/`: *"one runs into the other and starts to look
  like a beam that is twice the width of a normal beam"*; *"clearly 2 at one
  end, but then they join and become one very large"*): a block twice a
  beam's width on Brahms was two beams on all eight tiles he judged; on
  Litolff the three thick blocks he judged were one beam -- thickness alone
  never decides (ROADMAP 2.393, 2.397).
- **A beam is told from a staff line by its thickness, its length and its stems** (Sean, 2026-12-10: *A beam will always have a unique thickness from a staff line. And we should be able to erase staff lines when we're looking at beams, because staff lines are the length of the whole page. But also beams are unique because they have stems attached to them at the edge of its unique thickness, both in the front and behind.*;
  scope: general; ROADMAP 2.419): a beam's thickness differs from a staff line's; a staff line runs the whole width
  of the staff, so when reading beams the line may be taken out (its own thickness only) and what is left is beam ink;
  a beam has stems joined to it at its ends, front and back, at the edge of its thickness. Where a beam lies ON a staff
  line, the ink thicker than the line is the beam's. Where a beam lies along a staff line, the beam is taken to lie on top of the line; the overlapping ink is the line's AND the beam's, and whether it counts in the beam's own thickness is settled by which reading gets more answers right on the print, not by convention (Sean, 2026-12-11, asked always vs only where the beam needs it: *"Whichever gets us more right answers"*; 2.433 r1 'always' lost 14 beamed eighths on Litolff p4/p10) (Sean, 2026-12-11, *C. Engravers donut either way but it is assumed that the beam is on top of the staff son any ink that overlaps belongs to both but is necesarry for the beam.*; scope: general; ROADMAP 2.430/2.433). (Thickness separating one beam from two is the entry above.)
- **Heads sharing one stem** (Sean, 2026-10-17: two heads that disagree "can't
  be decided"; scope: woodwinds and brass since 2026-11-21 -- on strings different lengths together are real print, see the stem line below; ROADMAP 2.165): two that disagree leave the
  value UNDECIDED; with three or more, one dissenter makes the value GUESSED
  (blue) to the majority.
- **Stems and voices** (Sean, 2026-10-10/11; scope: general; ROADMAP 2.12m,
  2.87): *"All stems should be connected to a notehead"* -- a check at a LATER
  stage, never a GATHER refusal; *"When one note has stems going up and down it
  is always 2 voices"* (a unison), so such a head is never collapsed.
- **A stem always sticks out past its notes at one end, single notes and chords alike** (Sean, 2026-12-29: *"Yes it does"*,
  shown Litolff's first page, Bassoons bar 7, a down stem running into a lump of ink; SCOPE: general). So a lump of ink the
  stem goes into and never comes out of is not a notehead of that stem (ROADMAP 2.687).
- **A stem belongs to its note's own staff only** (Sean, 2026-11-13: *"Yes"*;
  scope: general; ROADMAP 2.306 r7): where a head shows in a neighbouring
  staff's padded crop, its stem is filed with the staff the note belongs to and
  never as a copy in the neighbour's cell; the neighbour's view of that head
  carries no stem of its own.
- **An augmentation dot always stands in a SPACE, never on a line** (Sean, 2026-10-14: *"Always in a space"*; scope: general engraving; ROADMAP 2.128): in its note's own space; after a note on a line, in the space **above** by default, and **below** for the lower (stems-down) voice of two on one staff or the lower note of a second in a chord (Sean, same day, *"Yes"* to the researched rule; PROVISIONAL for 19th-c. German plates -- Brahms p.0 labels: 41 above, 15 apparent "below" are the lower chord partner's above-dot, 4 are a lower voice, 0 contradictions). Registry: `docs/engraving-conventions.md`.
- **A double dot is two dots side by side on one line; dots stacked one above the other belong to two notes of a chord** (Sean, 2026-12-08: *"Yes that is the convention"*; asked: "Is a double dot always two dots side by side, with stacked dots belonging to two chord notes?"; scope: general engraving; ROADMAP 2.406).
- **A dotted rest is read from its dot; the score's habit and its date only lean a doubtful dot, never ban one** (Sean, 2026-12-29, SCOPE: general; ROADMAP 2.721 rule `rest_dot`, built OFF). His words: *"our pipeline needs to be able to read them because we will have scores that use them. Modern engravers after 1900 use them with compound meters. But before 1900, it was common for them not to use them."* The ruling, proposed by the manager and accepted (*"Yes, record that ruling on dotted rests"*): (1) a dot printed in a space just right of a rest, which no note can own, makes it a dotted rest in any score of any date; (2) the score shows its own habit -- in compound meter a beat of silence filled with a quarter rest plus an eighth rest says it does not use dotted rests, a printed dotted quarter rest says it does -- and that habit is a prior, never a ban; (3) the date only sets the starting lean (before 1900 "no dotted rests", after 1900 in compound meter "dotted rests") until the page has shown its habit, and the page outranks the date; (4) the habit decides only a dot in DOUBT (one a neighbouring note, a staccato or a speck could also own): in a score that does not use dotted rests it is not given to the rest; in one that does the bar may choose and the rest is GUESSED (blue); (5) a sure dot against the habit is still written, GUESSED (blue); (6) NEVER is a dot seen beside a rest dropped silently -- not used, the spot is marked. NOT MEASURED: both truth scores are pre-1900; the "uses them" side needs a post-1900 score with his answers before it may decide. A flat "a rest carries no dot" is wrong as a general rule.
- **A rest is never as small as a staccato wedge** (Sean, 2026-12-29, SCOPE: general; lane 2.730). Shown Brahms p5 Contrabass bar 88: *"A stacato! A rest could never be that small."* A small tailless mark standing at a note is that note's staccato, on either side of the stem (there it stands past the tip of an up stem); never a rest. Measured beside the rule (lane 2.730, two plates only): wedges 0.61-0.98 of a staff space tall, the smallest real rest 1.75.
- **A dot the engraver left off one part is supplied from the parts beside it, in blue** (Sean, 2026-12-30, SCOPE: general; ROADMAP 2.741, not yet built). Shown Brahms p19 Clarinet bar 352 (no dot after the note on the page; the bar needs one; the Oboe and Bassoon, same rhythm, print theirs): *"Write it blue"*; asked "Should a missing dot always be written blue when the bar needs it and the other parts print it?": *"Yes, as a rule"*. The rule: where a bar is short by exactly one dot, and the other parts with the same rhythm in that bar print the dot, the dot is written GUESSED (blue). Never: where no other part prints it; where the bar is short by anything but one dot; never plain; never a note changed in any other way (rule 4.3, its third exception). **CORRECTED 2026-12-30 (Sean):** this line first said "never a DECIDED note moved", which was OUR wording and cannot hold on his own case: Clarinet 352 is read for certain as a plain quarter because no dot is printed. Asked "may a note we read for certain as a plain quarter be given the dot the other parts print, written blue?": *"Yes, write the dot in blue"*. So a note read plain for certain may gain exactly this one dot, in blue; nothing else about it changes (ROADMAP 2.745, built OFF). OURS: "the same rhythm" is the same values at the same beats in that bar on another staff of the system.
- **A note that fills the bar by itself takes no augmentation dot** (Sean, 2026-12-28: *"We should also create a rule that doesn't allow for an augmentation dot on any note when that note fills the bar by itself."*; scope: general; ROADMAP 2.713). OURS: "fills" is the note's plain value against the meter in force (a half note in 2/4); a dotted half in 3/4 or 6/8 is not touched, and a plain value longer than the bar means the head is misread, not the dot.
- **A dot stands close beside its note, a little more than half a notehead's width at most -- and further where there are several dots** (Sean, 2026-12-17: *"not sure about distance. Maybe a bit more but not much. When there are multiple dots they can go further"*; asked: "can a real dot stand more than about half a notehead's width from its note, for example pushed right by a flag or by the other head of a second?"; scope: general engraving, given as NOT SURE; ROADMAP 2.598). OURS: distance may only NARROW a dot (raise doubt), never decide or refuse one alone; "multiple dots" is read by us as the second dot of a double dot and the dots of a chord set in one column -- not put back to him. Measured on the dots he has judged, from ink: real dots 0.07-0.42 head widths from the head's edge (`benchmarks/dot-belongs-to-its-note-2598-2026-12/FINDINGS.md`).
- **A tremolo slash is never oval: always a thick diagonal line** (Sean, 2026-10-15: *"They are never oval shaped - always thick diagonal lines"*; scope: general engraving; ROADMAP 2.137). **Its ends are square-cut, a head's are round** (Sean, 2026-10-27: *"The slash is octogonal and the notehead is oval. Both at a slant. The slash is a thick line without rounded edges."*; scope: general engraving; ROADMAP 2.214): slant and length do not separate them, the corners do. It crosses one stem and joins no other note (2.49, 2.71), so a box over one is never a notehead, and a slash never changes the written value.
- **A tremolo slash is a rectangle slanted across its stem, on both sides of it, joined to no other stem; its angle and width vary** (Sean, 2026-12-22, shown twelve full-size Litolff slashes, six our finder reads and six it refuses, and asked what makes them all tremolo slashes: *"the angle width are different on almost all of those. I just know that it is a rectangular shape with some sort of slant on both sides, of the stem. But it's not connected to any other stems and any other shapes that are rounded or look different than that are not a part of the slash."*; scope: general engraving). Ours: no fixed angle or width defines a slash -- its straight-edged shape across ONE stem does; never joined to another stem (a beam); rounded or different ink touching it (an *f* printed through it, a head's rim, a dot) is not part of it and is separated by ink, never by another mark's box. Dry run owed before it is built (ROADMAP 2.601 Probe BL).
- **On a whole note, which has no stem, the tremolo slashes stand where a stem would go -- under or above the note** (Sean, 2026-12-25 late, told that the MOLA reading found tremolo strokes on stemless notes placed where the stem would be, against the fact above that a slash crosses its stem: *"when notes have a stem the slash goes through the stem. Whole notes do not have stems and the tremolo slashes go where a stem would go - under or above the note."*; SCOPE: general). So the fact above holds for every note that HAS a stem; a whole note's slashes cross nothing and stand in the stem's place. OURS: "where a stem would go" = centred on the head's column, above or below it, by the side its stem would take; a reader that requires a stem under a slash must not refuse a whole note's slashes for that, and must not take them for a hollow head or a loose stroke (the 2026-12-23 fact stands: a hollow head is on ONE side of its stem). Not yet counted on our plates; no reader uses it today (DECISIONS 2026-12-25).
- **A half note's middle is WHITE, though the opening is not always a clean oval; a black head with barely a speck of white is a black note** (Sean, 2026-12-25, shown four full-size Litolff heads read as halves on a hair of white: *"The black notes that have white are barely a speck of white. Those should not be confusing"*; *"It's not necessarily always a clean oval but the middle is white not a streak of black surrounded by white on either side - unless it is had a hollow head"*; SCOPE: said of the Litolff tiles, worded as general -- not yet seen on another publisher's worn black heads; asked what the last clause meant, the same day: *"I guess a ledger line can go through a head but whenever the box covers 2 heads there is not a ledger line - it falls between them"* and, correcting our reading of that: *"since we're counting first where the ledger lines faces are and then determining what the notes are, we should know if that hollow head is actually on a ledger line or not, and if it falls off of one, then the boxes is clearly wrong"* -- the ledger lines and spaces are counted FIRST; whether a hollow head stands on a ledger line is then known, and a box that sits where no counted line is (a box lying between two heads) is a wrong box (SCOPE: hollow heads on and beyond ledger lines, shown on full-size Litolff; not yet measured both ways). ROADMAP 2.662, 2.663 rule B; DECISIONS 2026-12-25).
- **A hollow notehead stands on ONE side of its stem; a tremolo slash is on BOTH sides** (Sean, 2026-12-23, told that nine of ten slashes invented by the slash dry runs were a hollow head, loose from its stem, taken for one side of a slash: *"It shouldn't be confused with hollow notehead that are disconnected because they only run in one side of the stem - slashes are on both sides"*; SCOPE: general). CONFIRMED 2026-12-27 (shown full-size Litolff p5 Violin II bar 169, a dark slanted bar crossing the stem under two half notes, our reader's black head `glyph/5/1/8/11/2`, and asked slash or note: *"Trem slash - it is on both sides of the stem - that is a rule preventing it from being a notehead..."*): a dark slanted bar that runs on both sides of its stem is a tremolo slash and is NEVER a notehead. Still OURS: a head on one side with a dot, a slur or another head on the other side is not a slash. ROADMAP 2.623.
- **A grace note never counts in the bar sum, and is significantly smaller than a regular note** (Sean, 2026-10-16: *"Grace Notes never take up math in the measure. They are significantly smaller by proportion to the regular note size. Som have a little slash through them but nit always."*; scope: general engraving; ROADMAP 2.156). **CORRECTION 2026-10-16 (Sean):** the slash being optional was his guess, not a confirmed fact (*"I am not sure the slash is optional… I was guessing. I don't know about notes after a trill. Your research would be the most reliable info we have."*) -- what a slash (or its absence) means, and where notes after a trill belong, rest on the 2.156 research (`benchmarks/omr-grace-notes-2026-10/RESEARCH.md`), each rule CONVENTION ASSUMED / NOT CONFIRMED until the sources and the print check it; no rule may yet treat a missing slash as evidence either way.
- **A dot may touch a flag but not mostly overlap it** (Sean, 2026-10-09;
  ROADMAP 2.69): overlap, not contact, makes it part of the flag. **A staccato
  is not an augmentation dot** (2026-10-07: *"they are staccato markings above
  the notes"*): a lengthening dot sits to the RIGHT of the head.
- A dot sits a space higher on a line note (the usual case); the box window is asymmetric and misses the below-line dots (`OMR_DOT_POSITION_JOIN`).
- Two beams printed close are still two beams: where the paper between them
  shows beside the note's own stem the note is a sixteenth, even if the two
  bars merge into one block right at the stem (Sean 2026-11-25, "Beams - yes";
  SCOPE general, measured on Breitkopf Brahms and Litolff; ROADMAP 2.349).
  Never on thickness alone: one thick beam and a fused pair can be equally thick.
- A beam runs from the first stem it joins to the last, and a stem stands at
  the SIDE of its head -- so the outer note's centre is half a head past the
  stroke. Stems: up -> right, down -> left; right-and-down does not exist
  (96 of 96 against print, `benchmarks/omr-head-fill-2026-09/FINDINGS.md`).
- **A stem shared by a chord runs through its notes, and a second puts heads
  on BOTH sides of it** (Sean, 2026-10-26, on the 2.204 tiles: "main tip of
  stem is down but there is a note above sharing the same stem"; "stem shares
  seconds which put note heads on both sides of the stem"; "Stems that share
  notes are more complicated when it comes to which side the stem is on and if
  it goes up or down"; scope: general). So the side rule above reads only an
  isolated head: in a chord the direction is the stem's tip beyond its OUTER
  head, every head on it shares that stem, and a head of a second stands on
  the far side -- **the HIGHER note of a second always on the RIGHT of the
  stem, the lower on the left, stem up or down** (Sean, 2026-11-13: *"Yes,
  always"*; scope: general engraving; ROADMAP 2.306 r8), so two heads on
  opposite sides with the higher on the LEFT are two voices, not a second;
  and **where two voices share a column, one stem up and one down, the UPPER
  head takes the up stem and the LOWER the down stem** (Sean, 2026-11-14:
  *"Always when it is 2 voices. Obviously chords are not always multiple
  voices. One of the voices may not have stems if it has rests."*; scope:
  general; ROADMAP 2.306 r9); a long stem through stacked heads is a chord stem, never a
  barline (2.204c: all 3 "barline" tiles were chord stems).
- **Two notes a second apart on one stem always stand on opposite sides of it; two heads on a neighbouring line and space on the SAME side of one stem are never two notes** (Sean, 2026-12-22, asked whether two half-note heads on a neighbouring line and space on the same side of one stem are ever two notes, and told "a step" meant a second of either size: *"If that is what you mean by step (a second of some kind) then any 2 notes that are a step away will always be on opposite sides of the stem."*, and: *"Never 2 notes on the same side that close to each other"*; scope: general engraving, any head kind, a half step or a whole step alike; it completes the 2026-10-26 / 11-13 fact above). Ours: where a reader finds a head at two neighbouring places on the same side of one stem, that is ONE head seen twice (ROADMAP 2.614, 2.610) -- which of the two places is the head is still read from the ink, never chosen.
- **A barline runs from the top line to the bottom line of every staff in the system, whether the staff holds notes or rests; between the staves the printer may break it for a word. A row of stems stands only where there are notes, and each stem ends at a notehead; a row of stems right beside a real barline is never a second barline** (Sean, 2026-12-21, shown Sheet B -- full-size Litolff p7 bars 218|219, a barline stopped between the staves for "sempre piu p", and p8 near 268-269, a tutti chord's stems beside the real barline -- and this wording of OURS, asked "Is that right?": *"Yes, build it"*; scope: general engraving). Never a barline from stems alone, however many staves they stand on; never a barline refused only because a word breaks it between the staves. The numbers beside it are ours and measured, not his (ROADMAP 2.612; loss-ledger FINDINGS Probe AX).
- **A chord's stem can run in both directions past its notes, and a short
  stem is not by itself a grace note** (Sean, 2026-10-26: "In a chord the stem
  can go in both directions"; a ~1-space stem beside a note "is either a grace
  note or could be connected to a beam with notes further and closer away to
  the beam"; scope: general). So a vertical that reaches past the touching
  heads at both ends may still be a chord stem; and a short stem means a grace
  note only with a small head, otherwise it is a full-size note whose beam
  passes close to it in a beamed group (stems shorten toward the beam).
- **On a WOODWIND or BRASS staff every note on one stem shares one written value; on a STRING staff it need not** (Sean, 2026-11-21, SCOPE: woodwinds and brass for the rule, strings for the exception; ROADMAP 2.78, 2.306). Shown two chords in context -- Brahms second violins about bar 94 (*"two dotted quarters, and at the bottom there is a quarter note that's not dotted"*) and Beethoven 5 first violins bar 21 (*"three quarter notes with a half note on top"*): *Both of those examples are string section parts, which allow for a lot more flexibility because the section can be divided up or individual players can play double stops or triple stops and then keep certain notes going. So whereas the rule is definitely true before for brass and woodwinds, it doesn't work for strings.*
  **READ vs WRITE (Sean, 2026-12-12, SCOPE: string staves for the reprint, every other staff for voices; ROADMAP 2.447, 2.449).** After his own research (Gould: different lengths on one stem is an old engraving shortcut, no longer advised; modern Urtext editions split it into voices. NOTE 2026-12-30, wording, from a book check: that is too flat for strings -- the same source's strings guidance allows unequal lengths on one stem for notes that start a held three- or four-note chord; his ruling below is unaffected), asked how a string chord with mixed lengths should be written: *"If I am a violinist, it would make more sense for me to read that as a quadruple stop and have it the same length of a half note implying that the earlier notes are obviously shorter and can't be sustained... What is there and just re-printing that but only allowing that for the string instruments, the rest should all be split into multiple voices."* Then *"Yes"* to the manager's restatement:
  - READ: every note is recorded exactly as printed (head fill, dot, its own length); nothing is forced to share a value at reading.
  - WRITE, STRING staff: reprinted as printed -- ONE chord on one stem, lasting its longest printed note (a double/triple/quadruple stop); the shorter notes keep their printed look (a black notehead on the chord's longer value, no dot where none is printed), never written as a second voice.
  - WRITE, every OTHER staff (woodwind, brass, and any staff not known to be strings): notes of different lengths printed together are separate voices, each with its own length and its own rests.
  - **WOODWIND and BRASS: any notes printed together are different voices, whether they share one stem or stand on two** (Sean, 2026-12-14, SCOPE: woodwind and brass staves, general; strings excepted). Shown Brahms p1 bar 9 (Flute, Oboe, Clarinet: a two-note chord on one stem, then rests for one player) -- *"Woodwinds and brass can only play one note at a time. So whenever there are multiple notes, it has to be a different voice. That is not the case for strings, as you noted. You can proceed that way."* So a wind or brass chord is never written as one player's chord: each note is its own voice with its own rests, equal lengths included (this widens the line above, which spoke only of different lengths). OURS, not put back to him: upper note first voice, lower second; three notes, three voices; a staff whose instrument is NOT known is not touched by this rule (it stays as the line above writes it). NEVER on a string staff; never invent a rest to fill a voice (a voice that does not fill its bar leaves the bar marked). ROADMAP 2.519.
  The instrument must be KNOWN (staff identity) before the string reprint is used; where it is unknown the chord is held and marked (unchanged). Timpani, harp and keyboard were not asked.
  NEVER: never change a note's printed length in the READING to match its stem-mates on a string staff; never write mixed lengths on one stem for a wind or brass staff (they become voices); never invent a rest in the string reprint. A whole note never has a stem (2.78).
- **A note is an eighth (or shorter) ONLY on positive evidence on the page**
  -- a flag or a beam read on its stem, or a value shared from its stem
  (Sean, 2026-10-12: *"only when we see evidence of an eigth should it be
  called that"*). Bar arithmetic may never choose the shorter value for a
  stem with no flag and no beam seen; at most it settles the longer one, or
  abstains -- EXCEPT (Sean, 2026-12-26, SCOPE general: *"Whichever fills only Blue"*) where every other note in the bar is DECIDED and
  this note's own ink has narrowed it to exactly two lengths: the bar may then choose whichever of the two fills it, the shorter
  included, written GUESSED (blue) with both lengths carried; never a third length, never where another note in the bar is open. The bar sum may CONFIRM a value the page already supports (a
  flag/beam reading, sub-threshold flag-tip ink, a refused-but-present beam
  stroke, the stem's shared value, at a measured likelihood), never SUPPLY
  one. A missed flag is recovered by reading it (ROADMAP 2.104), not by
  arithmetic.
- **The written value comes from the shape; a tuplet changes the sounding
  duration, not the written one.** A tuplet exists ONLY where its printed
  marking (the 3, with or without bracket) is SEEN; then the notes under it
  become tuplet notes, quarters or eighths alike. A tuplet is never inferred
  from the arithmetic, and a bar that would only add up under an unmarked
  tuplet gives no confirmation (Sean, 2026-10-13).
- **Arcs and hairpins are READ PAGE-WIDE** (Sean, 2026-10-30: *"the actual symbols reach past cell and should be read page wide."*; scope: general): a slur, tie or hairpin runs past its bar and its staff's padded crop, so the page-wide pass reads and claims each one whole; a detector box in a cell is only a witness to it, never the mark (ROADMAP 2.240; plan-2026-10-28-page-claim-order §10).
- **A hairpin printed across a barline is ONE hairpin** (Sean, 2026-12-18, shown Brahms p1 bars 17-19 Flute and Bassoon and asked whether each hairpin that crosses a barline is one hairpin, not two: *"That should just be 1 hairpin each."*; scope: general -- ours, one level up from the tiles): it begins in the bar where its ink begins and continues into the next bar; it is never a second hairpin in the bar it runs into. In the bar truth the continuing bar carries `hairpin-<kind>-cont` and `hairpin-stop`, never a bare second `hairpin-<kind>` (ROADMAP 2.589, 2.448).
- **An arc ends at the notes standing where its ink ends** (reworded 2026-11-15, ROADMAP 2.310; scope: general, both plates).
  - CONVENTION (Sean, 2026-11-15, "Perfect" to this sentence; it joins his 2026-11-05 *"Often arcs stop short. Closest note works"* and his 2026-11-13 *"if there are any notes in a chord at the same point where an arc ends then that is where it should end"*): an arc ends at the notes standing where its ink ends, on the staff it sits over. It often stops a little short of them; then it belongs to the closest of those notes.
  - NEVER: it never reaches past a nearer note to a farther one, and never to a note on another staff. Where two notes are about equally close, we don't choose (abstain, counted).
  - EVIDENCE (beside the rule, not in it): our earlier wording "binds to the CLOSEST note ... no fixed reach cut-off" once bound a head 83 staff spaces away (`page_arc_bind.py`); every reach number in the binder is a measurement on Litolff and Brahms, never the rule; 2.305 r1 tile 5 (an arc written between two notes with no arc between them) is the judged "never" case.
  - An arc running off one system joins the piece that picks up on the next (Sean, 2026-11-05: *"Anything that needs to be done to connect arc separated by systems is fine"*; ROADMAP 2.271; see "An arc across a system break is ONE arc in two pieces" below).
- An arc is drawn OVER its notes, a hairpin BETWEEN them. A tie's two heads
  are at one staff position. Our measurement (September 2026, `benchmarks/omr-arc-grammar-2026-09/FINDINGS.md`, Brahms and the first Litolff pages) found an empty interval between one position
  (<= 0.168 sp) and two (>= 0.435 sp); SCOPE: not general -- on Litolff pp 2-3, 25 arc ends sit inside it (0.08-0.42 sp, scan tilt). Where both
  ends read to the SAME step, 8 of 8 are ties in Sean's bar truth, so equal steps under 0.435 sp are one note (ROADMAP 2.460); where the steps
  differ by one (7 ties and 6 slurs in truth) position cannot tell them and the arc stays unread. Of two stacked arcs
  the one NEARER the noteheads is the tie (ROADMAP 2.75). *"There is never a
  tie between 2 notes on the same beat"* (Sean, 2026-10-02; scope: general):
  a tie's heads are at different onsets.
- **POSSIBLE (his word), not yet counted on the plates: a tie that leaves the end of a system joins the first note of the next system even where no curve is printed entering; and a lone curve leaving a system with no curve entering the next is a tie** (Sean, 2026-12-25 evening, unprompted, told that 23 lost ties leave the last note of a system: *"A few possible conventions: 1 When a tie is leaving the end of a system, naturally attach it to the first note in the next system, even if the next system doesn't show the entrance of a tie coming in. We will know for sure it is a tie if there are both a tie and a slur leaving the system, because it will be the one closer to the notes. If there are two arcs, a slur and a tie, then the tie arc guarantees that those notes that it's connecting are on the same line or space and at the same pitch. 2. If there is a single arc leaving a system, and we don't see an arc in the next measure of the following system. Then we should write it as a tie because if it were a slur, we would see the ark in the next system."*; SCOPE: his "possible conventions", general engraving as worded; COUNTED the same evening by Probe DA, ROADMAP 2.659, ledger FINDINGS "PROBE DA": a lone curve leaving with none entering -- 5 places on his pages, all ties, no slur; no slur leaving with nothing entering on 20 places; ties with no printed entrance exist on both publishers; of two curves stacked on ONE side the nearer is the tie every time. BOUNDARY, from his own bars: two curves leaving on OPPOSITE sides of a two-note chord are both ties, one for each note (Brahms p1 Horn bar 22; Litolff p1 bar 48), so "two arcs = a tie and a slur" is said of curves stacked on the same side. The first convention is what `OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE` already does (2.595 r4, ON since 2026-12-20). Still "possible": counted on few places, and our reader misses some printed entrances). It AMENDS the fact below: the second piece of an arc across a system break may be absent when the arc is a tie. It ADDS a third way a curve is known to be a tie to "A sure note sets the unsure note it is tied to" above (same line or space; a slur already over it; and now a lone curve leaving a system with none entering). Of two curves leaving together the nearer to the notes is the tie (the stacked-arcs fact above), and its two notes are on the same line or space and the same pitch. OURS, not his yet: "the first note" is the same instrument's, and of a chord the note on the same line or space; never said of a system whose next system was not read (DECISIONS 2026-12-25).
- **An arc across a system break is ONE arc in two pieces** (Sean 2026-11-13, "Correct"; SCOPE: general): an arc
  that runs off the right end of a system continues as a second piece at the left of the SAME INSTRUMENT's
  staff on the next system (or the next page). Its ends are the last note under the first piece and the first
  note under the second; both on the same pitch = a tie, otherwise a slur. Staves are matched by instrument,
  never by staff index (ROADMAP 2.305 r4).
- **A tie and a slur very often stand together** (Sean, 2026-12-17, told that our reading allows one arc per place and loses a tie nested inside a slur and the second tie of a tied chord: *"whatever the rule is, it's not allowing the two arcs to encompass the same space is a big find because it is very common for there to be ties and slurs together"*; scope: general). OURS, one level up and not yet put back to him as a sentence: one note may carry a tie AND a slur, and each note of a tied chord its own tie; no reader may allow only one arc at a place or one arc per note (ROADMAP 2.595). Which of two stacked arcs is the tie is the line above: the nearer.
- **In one voice, a held two-note chord is tied on both notes or on neither; in two voices the two notes may do different things** (Sean, 2026-12-25 night, asked whether the other note of a held two-note chord is always tied when one is, and whether the second tie may be written in blue: *"it is one voice, then yes. But it may be 2 voices - in which case they can do different things."*; SCOPE: general). OURS: one voice = the two heads on one stem, read from the stem's ink; the second tie is written GUESSED (blue). Counted before his answer by the ties-and-slurs study: no exception in 464 held chords on his pages (its count, voices not separated) (DECISIONS 2026-12-25; ROADMAP 2.670). ONE STEM IS THE TEST, ON WIND STAVES TOO: asked whether two notes sharing one stem count as one voice for this rule on a wind staff (where his 12-14 ruling makes them two players' voices), Sean 2026-12-25: *"2 notes sharing the same staff imply they are playing the same rhythm. If there is only one stem in one direction they are playing together and in a similar fashion."* (and, correcting himself: *"Not staff - I meant stem"*) Counted on his bars by Trace DE round 3: held two-note chords on one stem tied on both 145, on neither 271, on one only 0.
- **Two players on one staff: ONE SHARED STEM when their rhythm is exactly the same, OPPOSITE STEMS (first player up, second down) whenever they are independent, even for one beat** (Sean, 2026-12-25 night, unprompted, after ruling that the held-chord tie rule goes by the stem; he gave it as the standard convention "according to Elaine Gould's Behind Bars and MOLA (Major Orchestra Librarians' Association) guidelines"; SCOPE: general, modern standard practice as he states it -- on our older plates each point is counted before a reader leans on it (rule 4.7: a convention is a prior)). His words: *"In music engraving, sharing a single stem is standard when two players share the exact same rhythm, while opposite stems are required when their rhythms differ."*
  - ONE SHARED STEM (same rhythm): *"When two woodwind players on the same staff play different pitches in the exact same rhythm, they share a single stem."* Stem direction *"Determined by the note furthest from the middle line"*. A second: *"The higher note goes on the right side of the stem, and the lower note goes on the left, regardless of whether the stem points up or down."* *"They share a single set of rests."* Articulations and dynamics: *"Placed once, usually below the staff (or following standard single-line placement), applying to both players."* Voice crossing: *"If Player 2 crosses above Player 1, use opposite stems ... so the players don't accidentally read the wrong line."* No "a 2" is needed: two noteheads make it clear.
  - OPPOSITE STEMS (different rhythms): *"Separate stems -- Player 1 with stems up, Player 2 with stems down -- are used whenever the two parts are rhythmically independent, even for a single beat."* Required *"if one player holds a sustained note while the other moves, or if one has rests while the other plays"*, and *"if Player 2's pitch goes higher than Player 1's, even if their rhythms are identical"*. Unisons: *"If both players land on the exact same pitch while using opposite stems, the noteheads merge into one (except for half notes, which sit side-by-side so both stems are visible)."* Rests: *"Each layer gets its own rests, positioned higher or lower on the staff to match its stem direction."* Dynamics and slurs are duplicated above (first player) and below (second player); "1." or "2." is needed if one player rests for a full bar.
  - OUR READING, one level up, not his words: (a) one stem in one direction = the two notes move together -- same length, same rests, ONE set of slurs, ties in pairs (his held-chord tie rule above; counted on his bars: 0 of 416 one-stem chords tied on one note only); (b) on opposite stems a slur above and a slur below are two players' slurs, not a slur and a tie; (c) a second on one stem has its higher note on the right, so two heads side by side at one stem are one chord, not two columns; (d) on a shared stem the upper note is the first player -- crossing is never printed there. It agrees with the facts already here (every note on one stem of a wind staff shares one written value, 2026-11-21; the higher note of a second on the right; one head with two stems is one written value, 2026-11-29; players sharing one staff, 2026-12-16) and does not change the 12-14 ruling on how the FILE writes wind notes (two voices) (DECISIONS 2026-12-25; ROADMAP 2.672).
  - SOURCE NOTE (ours, 2026-12-25 late): a full read of MOLA's Guidelines for Music Preparation (2017, 2006, 2001) found no statement about stems, rests, unisons or dynamics on a shared staff; MOLA names Gould's "Behind Bars" as a resource. The convention is Gould's. His words above are left as he gave them (`benchmarks/loss-ledger-2601-2026-12/mola-conventions-2026-12-25.md`).
- **In a tied chord, the curve under the chord belongs to the lower note and the curve over it to the upper note** (Sean, 2026-12-27, shown full-size
  Litolff p3 Horns bars 88-89 -- two notes on one stem, one curve over the chord and one under it, a box where the lower curve arrives at the
  next chord -- and asked whether the curve under always belongs to the lower note and the curve over to the upper: *"yes"*; SCOPE: general).
  NEVER bound by which head the tip is nearer when the tip stands level with both. Bites 19 lost Litolff chord ties (Probe DT, 2.702).
- **A tie or slur whose ink we have, but whose kind or notes we cannot settle, is drawn in RED between the notes it reaches -- never dropped, and parts of a bar may stand in red beside a bar that is otherwise read** (Sean, 2026-12-30, SCOPE: general; rule 4.2; ROADMAP 2.744 round 2, 2.750): *"Why does it have to drop? The tie if the notes differ. I would rather have the arc visible, even though maybe it looks like a slur. In red. Part of what we might need moving forward is not just full bars in red, but aspects of bars in red that stand out. That way we're not dropping anything. If we have the ink for a tie or a slur, but don't know what notes it goes to, we should have that slur or tie in red instead of dropping it."* Asked whether a curve we see but cannot settle may be drawn in red between the notes it reaches, red on a curve meaning "seen, but not settled": *"Yes to the red curve"*. OURS: drawn with a slur's shape; ends at the notes its ink reaches by our best reading; no note renamed on its account; scored as not read, never as a right or wrong slur; where no written note can carry it the text note at the spot stays. Not yet built; whether Sibelius keeps the colour of a curve on import is not checked. **RED IS RESERVED FOR A SYMBOL THAT WOULD OTHERWISE DISAPPEAR** (Sean, 2026-12-30 evening, SCOPE: general): asked whether a curve we see but cannot connect should be red or blue, given his 12-22 answer (blue) and this one (red): *"Red should be reserved for symbols that would disappear. If they are already blue then leave them blue"*. So a curve already drawn blue stays blue; only a curve that would not be written at all is drawn red.
- **Of a tie and a slur stacked, the tie is the curve closest to the notes; the slur is on the outside, above or below** (Sean, 2026-12-25, asked "when a tie and a slur are stacked and the curves hang under the notes, which curve is the tie -- the one nearer the heads, or always the lower one?": *"The tie is always the one closest to the notes and the slur is on the outside above or below."*; SCOPE: general engraving). It settles the wordings "the bottom" (2026-10-09; 2026-12-25 earlier), "closer to the staff" and "the nearer is the tie" elsewhere in this section: nearness to the NOTES decides, above or below them. With his words of the same day (under "The arc carries the accidental"): the two notes of that tie are the same pitch, set by the first (DECISIONS 2026-12-25; ROADMAP 2.659).
- **A slur that ends at a tied group ends on its FIRST note** (Sean, 2026-12-25, told "on your plates a slur that ends at a tied group ends on its first note (Brahms, 4 times against 0)": *"The one small convention is good"*; SCOPE: these older engraved plates -- counted on Brahms only, four cases when he was told; recounted on his recorded bars 2026-12-30: 20 ends at a tied group, all Brahms, every one on the first note, none on a later one -- a book check the day before had 13; Litolff and Novello give no case. NOTE 2026-12-30, wording: "the modern practice is the reverse" was too strong -- current practice also allows a slur to end at a tied group's first note). So a slur's end may stand on a note that also starts a tie (DECISIONS 2026-12-25; ROADMAP 2.659).
- **A sure note sets the unsure note it is tied to; a curve is known to be a tie only when the two notes are on the same line or space, or when a slur already stands over it** (Sean, 2026-12-25, told our reading "the sure note sets the unsure one in either direction": *"Agree that a sure note should change the unsure note if it is tied but that can only be known to be a tie if it is on the same line or space or if there is already a slur above it"*; SCOPE: general). OURS, not yet confirmed: "on the same line or space" is read from the two heads' own ink against each other, and "a slur above it" means a second curve outside it at those notes, above or below (his "the slur is on the outside above or below", same day). Never a tie on nothing but two readings one line or space apart (DECISIONS 2026-12-25; ROADMAP 2.659).
- **A slur is right when its ends land on the right BEATS; the pitch of the notes it lands on does not matter to the slur. Only a tie
  needs its two notes' pitch -- and the tie, joining exactly two notes of one pitch, helps find the note** (Sean, 2026-12-27, after being
  told that lost curves kept turning out to be notes written at a wrong pitch: *"currently if an arc is connected to a note but it is the wrong pitch it doesnt matter if it is a slur - that only matters if it is a tie and then  we have the tie to help us find the note and there are only 2 notes invloved in the tie. the moment ther are more than 2 notes it is definitly a slur and just landing on the correct beat is enough. canthat help us simplify this?"*; SCOPE: general).
  NEVER count a slur wrong because a note under its end has a wrong pitch (that is the note's own loss); never judge a tie by beat alone.
  WRITE THE SLUR at its beats even where its notes' pitches are off or uncertain (Sean, same day: *"then a slur could be fine even if it's pitches are off. that also makes it easier for me to change later because I only have to move a note not alos track down a missing slur"*): never drop a slur because
  which head of a chord it ends on cannot be told -- a wrong pitch costs one note to move, a dropped slur costs finding it again.
- **A tie joins exactly TWO ADJACENT notes of the SAME pitch; anything else is a slur** (Sean, 2026-10-29: *"a tie only ever happens between 2 adjacent notes of the same pitch. Different pitch or spanning multiple notes is always slur. When there are multiple arcs the tie is always closer to the staff than the slur."*; scope: general engraving). So the arc KIND follows from its two end heads once they are read: same pitch and adjacent -> tie; different pitch, or more than two notes under it -> slur. The detector's tie/slur class is a prior, never the decision. **Same pitch is read from POSITION** (Sean, 2026-11-03: *"Tiles 2,3 and 9 are clearly ties going from the same note to the same note. No way that can be confused as a slur"*; scope: general): two end heads at the same staff position on one staff, measured locally at each head, are the same note whether or not a ledger count (absolute pitch) was read; an unread pitch is doubt only where the two positions differ, never evidence of a different pitch.
- **A tie carries its accidental across the barline** (Sean, 2026-10-30: *"A tie carries an accidental even across a bar line."*; scope: general): the tied-to note keeps the start note's pitch, printed accidental or not; an unprinted accidental at the stop of a tie is not a pitch change (ROADMAP 2.223; `tie_spelling_differs` must not refuse it).
- **An arc between the same notes is a tie** (Sean, 2026-11-24: *"That is definitely a tie. Those are the same notes. The rule should be as simple as the same notes. And if the tie carries over to the next measure, there may or may not be an accidental but if there is not one, it is implied."*; scope: general): a printed accidental on the tied-to note is a restatement, never a reason to call the arc a slur; never a tie between notes of different pitch. Our reading, ROADMAP 2.344 round 2 (ours, not put to Sean): "the same notes" means the same SOUNDING pitch -- a stop that prints none after a start that prints one is the same note (the tie carries it, above); a stop that prints one the start does not is a courtesy and a tie where the start already sounds it (the key, or an accidental earlier in its bar) and a slur where it changes the pitch (E-flat under a 3-flat key, then a printed natural); an accidental or a key nobody read decides nothing and the arc is marked "arc: tie or slur unread".
- **In a bar of two voices, a tie or slur bends AWAY from the middle: the upper voice's arcs go up, the lower voice's down** (Sean, 2026-12-12, asked of two Litolff arcs -- p4 top staff, two half notes on one ledger note; p16, two black notes at one height, stems up, each arc ending at the second note's stem -- "tie or slur?": *"Those are both ties and the reason their ties is above connecting where the stems are is because there's multiple voices in that measure and so when there's multiple voices, the tie arc arcs away from the middle the top voice arcs up and the bottom voice arcs down. That sounds like it could be a confusing rule for other cases definitely worth fixing."*; scope: general; ROADMAP 2.460, 2.465). So an upper voice's tie can sit above its stems and END AT THE STEM TIP, not beside the head: it still joins the two heads of that stem's voice, and is still a tie when they are the same note. Never read an arc's end at a stem tip as a slur for that reason alone.
- **Which side an arc is drawn on never decides tie or slur** (Sean, 2026-12-12, after the two-voice ruling above: *"The rule that ties are note side and slurs are stem side is way too simple and strict. There are plenty of instances like multiple voices or range where the slur and tie might be on the same side or on a side that they don't normally go on"*; scope: general; ROADMAP 2.465). Ties and slurs may stand on the head side or the stem side, above or below, for voices or for range. The kind follows from the notes the arc joins (two adjacent notes of the same pitch = a tie, anything else a slur), never from its side, and an end binds to the note whose head OR stem ink it reaches (2.338). Our 2.338 wording "a tie sits beside the ONE head it ties" is too strict where it decides kind or refuses an end.
- **A slur that stops short of its note points at it: continue the curve at the angle it ends at, and it runs into the note it reaches** (Sean, 2026-12-19, asked of one boxed slur at Litolff p4 Cello bars 88-89, "does it end on the first note of bar 89 or the second, and what on the page tells you": *"The slur is meant to reach the second quarter. One way to help determine that is to create an imaginary extension of the slur, continuing the angle that it's at, and it will run into the correct note. So even though it stops short of the note, if it were to continue, it would run into the note that it's supposed to connect to."*; SCOPE: a slur's end where its ink stops short of any note; general as far as we know, one plate asked). OURS: "one way to help" -- a witness read from the slur's own ink, not a rule that decides alone; its never is not his yet; not built (ROADMAP 2.595 leftovers, loss ledger). **He trusts it** (Sean, 2026-12-20, asked "is there any place where continuing the slur's curve would point at the wrong note?", choices no, trust it / yes, I'll explain: *"No, trust it"*; and the same day, restating the rule: *"a continuation of the curve of the slur would run into the note that it belongs to"*). OURS: so where the continued curve lands on a note his truth does not give, the fault is looked for first in our following of the slur's ink (the stroke not followed tip to tip, a straight line where the curve turns, another arc's ink) and only then put to him as a case; it is the CURVE that is continued, never a straight line off its tip; and it is a different rule from ours "the end takes the note its tip stands over" (`OMR_ARC_END_WHERE_ITS_INK_ENDS`, failed, OFF). Not built; Probe AI (ledger FINDINGS) is its first fair count. **Narrowed the same night** (Sean, 2026-12-20, shown Litolff p4 Violin I bar 104 -- a slur over two beamed eighths whose tip has only just passed the second head, its continued curve running into the third -- and asked what tells him it stops at the second note: *"It's a combination of things, including how close the notes are together, and the fact that the other notes have markings. But with 2 8th notes like this and a slur over the top, the rule that I gave you before is not really going to work, because this just covers the 2 notes that it has a slur for. I wonder if something like when notes are close together, it should just cover them, and when the note is too far away to determine, then we continue the edge. Or if it lands in between notes and we're not sure, because what is true about this one is it only barely just goes past the second note. And a lot of times when these questions come up, it goes significantly more past the note, but not enough to really get close to the note that it's actually pointing to."*; SCOPE: slur ends; one case shown, his own generalisation offered as "I wonder if"). OURS, not confirmed: a slur that covers its notes ends on them -- a tip that only barely passes a note ends on that note; the continued curve is for a tip standing well out in the gap, or between two notes where we cannot tell; the notes' closeness and a mark of its own on the next note are witnesses, never the rule alone; where "barely" ends is measured on his answered slurs as a share of the way to the next note, not yet measured. **Confirmed** (Sean, 2026-12-20, shown our reading as three lines -- a slur ends on the last note its ink stands over, even if the tip runs a little past it; the curve is continued only when the tip stands well out in the gap, short of the next note, or between two notes where we cannot tell; close-set notes and a marking on the next note support the reading but never decide it alone -- and asked "Is that right?": *"Yes that's right"*). The boundary between "a little past" and "well out" is still ours and unmeasured.
- **A slur whose end runs past one note's stem on its way to the next note ends on that next note** (Sean, 2026-12-27, shown Brahms p1 Viola
  bars 17-18 -- a slur from bar 17 rising across the barline toward the beamed pair at the start of bar 18, its tip passing the first note's
  stem -- and asked first note or second: *"Second note"*; SCOPE: this case, Breitkopf). NEVER bound to a note only because the tip touches its
  stem. OURS, not confirmed: the general rule -- the end goes with the note the curve is travelling toward, as with a slur that stops short.
- **A natural sign is read by its shape: two staggered stems with the box between** (Sean, 2026-11-04, on the 12 2.263 tiles, all natural: *"Those all seem pretty clearly readable to me."*; scope: the natural sign in the engraved font of both acceptance plates, Brahms and Litolff; a cut-off on the stagger margin is a measurement on these two plates and may only NARROW elsewhere until a second publisher confirms it). A natural the family reader reads from its own stems (`accidental_family`, ROADMAP 2.263b) may be written READ; flats and sharps are not covered by this ruling.
- **A natural is a squared box with ink standing up on its left and hanging down on its right; its window may be filled; it is never rounded like a notehead** (Sean, 2026-12-17, after lane 2.599 found 33 naturals on the Litolff truth pages printed filled-in solid and read by no reader, and after naming one of them on a tile (*"a Nat"*): *"We should have. Rule that some sort of rectangular box with an ink on the left side above and the right side below is a natural sign. It is not rounded like a notehead and may or may not have the hollow window due to vas ink."*; scope: the natural sign, general -- his words name no publisher). OURS: "vas ink" is his dictation for the ink having filled the window in (bad or heavy ink). OURS, the boundary it names: a natural and a notehead can both be a solid black blob of about a head's size, so the test between them is SHAPE -- squared and upright with a stub up at the left and a tail down at the right (a natural), against rounded, an oval lying on its side (a notehead). It extends the line above (two staggered stems with the box between): the box is still there, open or filled. What it does not say: the sizes (ours, taken from the page's own naturals; a cut-off fitted on Litolff only NARROWS until another publisher confirms it), and nothing about flats or sharps. A natural read this way from a filled-in block is written GUESSED (blue) until Sean's tiles or a second publisher say otherwise (ours). ROADMAP 2.599.
- **An accidental stands in the same bar as its note** (Sean, 2026-11-25, answering "does a sharp, flat or natural ever stand before a barline for the first note of the next bar, or is it always in the same bar as its note?": *"Always same bar"*; scope: general, an accidental printed for a note -- key and cancelling accidentals belong to the signature, below). A barline between a mark and the note it would alter means the mark is not that note's accidental; never an accidental taken from the other side of a barline (ROADMAP 2.352).
- **One head with two stems is one written value** (Sean, 2026-11-29, SCOPE: general; said of the unison
  eighths on the quarter-or-eighth sheet `out/print/tip-ink-2/`). His words: *"In the previous sheet - Some of those unison 8ths have the top stems going really high off the page. If one direction of the stem is visible and readable, there is only one written unison note and another stem goes up in a different direction they will match in duration."*
  OUR READING, one level up: where a single notehead carries a stem up and a stem down (a unison for two
  voices), both voices have the same length; read it from whichever stem can be read (its flag or beam) and
  give the other the same. NEVER: never two different values from one unison head; never a value for either
  voice when neither stem can be read. This is about ONE head; notes printed together as separate heads on
  a string staff may still differ in length (2026-11-21).

- **A dot does not touch its note** (Sean, 2026-11-26, on 24 marks standing in a note's dot place: *"In none of those cases are the ink of the dot connected to the note, but the ledger lines are all connected to the ink of the note that they are a part of."*; asked whether a dot ever touches its note: *"I can't think of a time where it would. It would become very hard to distinguish from the note if it touched it. It shouldn't - whether some edition accidentally did that through ink mistakes I don't know but it would be a rarity."*; scope: general engraving). A dot is a piece of ink standing apart from its notehead; ink that is one piece with the head is part of the note or of its ledger line, never its dot. Tell them apart by the ink, on the page, not by a shape or size cut and not by stroke-map pieces (the stroke map files joined ledger ink as separate blobs). A dot fused to its head by a print flaw is a rarity: abstain and mark, never guess (ROADMAP 2.359).
- **A mark of one kind has a predictable size on a page, and its box should match that size; never a sliver of a box for a notehead** (Sean, 2026-12-21, correcting his 2026-09-29 sentence "All regular noteheads are the same size": *"I misspoke. I did not mean to say that. Only that, generally speaking, a notehead of a particular type, any particular symbol, generally Should have a relatively predictable and the box match that. So we shouldn't have small slivers of box for node heads as an example."*). He added: *"I was not saying that hollow and black no hands were the same size"* (noteheads). SCOPE: general, any symbol; the size is PER KIND (a half note's head, a black head, a whole note are each their own kind). Ours, measured and not his: on the larger Litolff a half note's head is about 15% taller and 8% wider than a black head, on Breitkopf about 6% wider and no taller (Probe BA, loss-ledger FINDINGS) -- so the size is read from the page's own heads of that kind, never one size for all heads and never a ratio carried between publishers. Code that still holds one size for all heads (`annotate/standard_head_box.py`, `far_head_reader`, `head_extent`'s too-tall bound) does so on OUR premise, not on a ruling.
- **Every beam lies within one bar** (Sean, 2026-11-04: *"Every beam is within a bar - horizontal is easy. Vertical is hard because beams can be outside of a cell or show up in multiple cells."*; scope: both acceptance plates, Brahms and Litolff): a beamed group never crosses a barline, so a beam's joined stems are in one bar. The hard direction is VERTICAL: a beam can stand above or below its own cell, or appear in two cells' padded crops; read it on the page and dedupe by page stroke, never trust one cell's piece (ROADMAP 2.260c M4).
- An articulation belongs to the note whose notehead side faces it, opposite
  the stem (ROADMAP 2.12f). OURS, undated, no ruling of Sean's on file for it:
  this line says on which SIDE the mark is printed. WHICH NOTE takes it is his
  2026-12-22 ruling further down this section ("the note on its stem, whatever
  its pitch"); read the two together -- they do not disagree (note added
  2026-12-24, ROADMAP 2.647, after Probe CQ).
- **A staff that prints no new key keeps its own last printed key** (Sean 2026-12-02: *"make it a general rule"*; scope: general; evidence: Brahms 1 mvt 1, B-flat clarinet at the second ending, printed p11-12). Where other staves print a key change and one staff prints nothing, that staff stays in its last printed key until it prints another. The majority-of-staves rule says only that a change happens at that bar; it never gives the new key to a staff that printed none.
- **A flat never carries a notehead** (Sean 2026-12-02: *"A flat never carries a notehead."*; scope: general). A flat-shaped mark joined by ink to a notehead is that note's stem and flag (an eighth), never an accidental.
- **A hairpin begins where it is printed in the bar, whatever the ties do**
  (Sean, 2026-12-01, asked "when a tie ends exactly where a hairpin starts, does
  the hairpin always begin on that tied note?": *"the hairpin begins wherever it
  is locationally in the bar - irregardless of ties"*; scope: general; ROADMAP
  2.377). A tie touching a hairpin's point says nothing about where the hairpin
  starts; its start is its own point's place in the bar.
- A hairpin sits UNDER its staff, so a note between a staff and the hairpin
  beneath it belongs to that staff; a note BELOW the hairpin belongs to the
  staff below (Sean, 2026-10-31: *"hairpins are always below the staff any
  notes next to a hairpin below it belong to the staff below any notes above
  a hairpin belong to the staff above"*; scope: general; ROADMAP 2.240).
  A hairpin is owned by the staff ABOVE it, not by the notes it is closest
  to (Sean, 2026-11-02, Brahms p19 bars 358-361, short wedges sitting near
  the next staff's notes: *"all hairpins are below and those from the crop
  belong to the staff above, not the notes they are closest to"*; scope:
  general). **Accent or hairpin by length** (same day; scope: general):
  *"Accents can be above or below but are always only for one note. Hairpins
  can be one note in length also but only hairpins can be longer than a
  note"* -- a wedge longer than one note is a hairpin; a one-note wedge may be
  either, and position alone does not decide it (an accent may be above or
  below; a hairpin is below its own staff).
- **A staccato dot or an accent is attached to ONE specific note -- the note on its stem, whatever its pitch and however
  many heads the stem carries** (Sean, 2026-12-22, asked whether staccato dots should be checked note by note as
  accents now are: *"Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they
  are or how many heads are on the stem."*; the same day, of accents: *"Those need to fall in the correct notes"*;
  scope: general). OURS: "a specific note" is the note or chord at one place in the bar -- one stem; a chord takes
  the mark once; the mark is right only at that place, never by count within the bar, and never moved to a
  neighbour because the count comes out.
- **`più f` is ONE dynamic; `più` is a modifier** (Sean, 2026-12-22, told that nine `più f` on Brahms p4 were lost
  and asked whether `più f` is one marking or a word plus a dynamic: *"Piu F is a unified dynamic (piu almost always
  comes before something else as a modifier - rarely it is seen by itself meaning more tempo.)"*; scope: general.
  It sharpens his 2026-10-08 *"they only mean something together"*: the pair is not a word beside a dynamic, it is
  the dynamic). OURS: `più` followed by a dynamic letter is written and counted as one dynamic marking; a `più`
  read with nothing after it is a place to look again for what it modifies before it is taken as a tempo word;
  whether `più p`, `sempre f`, `poco f` follow the same rule is ours by likeness and not yet his.
- **Words and marks between staves** (Sean, 2026-10-08/09/11; scope: general;
  ROADMAP 2.66, 2.68, 2.12m): tempo and technique words are printed ABOVE
  the staff they govern, so one in the gap belongs to the LOWER staff
  (*"It belongs to the staff below"*); expression and dynamic words keep the
  upper staff. A letter counts as a word only *"if it makes a word we know"*.
  A dynamic on a note anchors to it; between notes, to the NEXT one. Any other
  mark between two staves with nothing more specific to decide it belongs to
  the staff BELOW (2026-10-11, *"Yes, it's a convention"*).
  **The one accent printed between Violin II and Viola at Brahms p5 bar 89 is Violin II's, not both parts'** (Sean, 2026-12-29:
  *"No wait. It is violin 2"*, replacing his first answer minutes before, the viola; SCOPE: that place). The staff-below
  convention above does NOT decide an accent there: both chords stand near it, and it is the upper staff's.
  **The one accent between Trumpets and Timpani at Brahms p5 bars 84 and 85 is the Trumpets'** (Sean, 2026-12-29: *"Trumpets"*;
  SCOPE: those two places): right under the trumpets' note, above the timpani's *tr*; the upper staff's again.
  **An expression word between two staves is NOT always the upper staff's** (Sean, 2026-12-19, shown five
  `pesante` in the gap between two staves on Brahms p4 and asked whether each belongs to the staff above or below:
  *"1-3 look like they belong to staff below them. 4-5 look like they are underneath their staff."* SCOPE: those
  five places, Breitkopf; this narrows "expression and dynamic words keep the upper staff" above -- it is not a rule
  that decides alone). OURS, not confirmed, to be put back to him in his words before it is a fact: the word belongs
  to the staff it is printed AGAINST -- 1-3 stand just over the lower staff's notes, far from the staff above (which
  rests in tile 1); 4-5 hang directly under their staff beside its `più f`. Until confirmed, a reader that cannot
  tell which staff the word is printed against writes it marked, never plain on the upper staff by rule (ROADMAP 2.602).
  **Where they are not crowded, a word between two staves generally belongs to the staff it is closest to** (Sean,
  2026-12-19, told our reading of his five `pesante` answers -- "the word belongs to the staff it is printed against" --
  *"When they are not crowded they generally will belong to the staff they are closest to? Maybe?"*; SCOPE: general, but
  HIS OWN HEDGE STANDS -- "generally", "Maybe?": a prior that may NARROW or order two candidates, never decide plain
  alone; where the gap is crowded nothing is ruled). OURS: "closest" is measured ink to ink, the word's own ink against
  each staff's lines, locally; "crowded" is not defined yet and must be before a rule uses it (ROADMAP 2.602).
  **A dynamic is under its staff, unless the bar holds more than one voice**
  (Sean, 2026-12-15, shown Brahms p1 Flutes bar 13 in print -- two flutes on
  one staff, a `p` above the upper flute's high D-flat -- and asked *"Is that
  `p` the flutes' dynamic in this bar?"*: *"That is a p. Dynamics always are
  under the staff unless there are multiple voices in the measure - then
  there is more freedom around that rule"*; SCOPE: general, instrumental
  staves). This narrows "dynamic words keep the upper staff" above: it holds
  wherever the bar has ONE voice.
  **Where the bar below a dynamic holds more than one voice, the dynamic is the TOP voice's of that bar** (Sean,
  2026-12-26, shown Brahms p1 bar 22 and p4 bar 66 -- a `pp` and an `f` printed in the gap between the two horn staves,
  each of which he had given to the LOWER horn staff -- and asked what makes the `f` the lower staff's, the note it
  enters on or the nearer staff: *"Dynamics can be above when there are multiple voices in the bar. In these cases it
  belongs to the top voice of the measure below the dynamic"*; SCOPE: general, instrumental staves; it replaces OUR
  earlier "both readings fit" for the gap). So: in the gap between two staves a dynamic is the UPPER staff's when the
  bar of the staff below holds one voice, and the TOP VOICE's of the staff below when that bar holds more than one;
  never decided by distance. OURS, not confirmed: "more than one voice" is read from the bar itself (two stem
  directions, or one player's rests beside the other's notes -- his p4 bar 66 has a second voice that only rests);
  two players on one stem are one voice. OURS, told to him and not answered: in p1 bar 22 the staff above also RESTS,
  and a resting staff has no dynamic. BUILT ALREADY for the gap
  (ROADMAP 2.68, 2026-10-09, *"It sits below the staff it belongs to"*; counted
  again by 2.558 on 2026-12-16: STAGED `adjudicate_dynamic` writes all 239 gap
  dynamics on the saved pages on the staff they are printed under, by position,
  never by distance). NOT built: the two-voice rule above (ROADMAP 2.694). OPEN, not put to him:
  a dynamic under a staff that RESTS in that bar while the staff below plays
  (3 on those pages; written on the resting staff today).
  **Two dynamics in one gap may belong to different staves: each goes with the part that comes in at it** (Sean,
  2026-12-26, shown Brahms page 1 bars 12-14, Flutes down to Contrabassoon, the four `p`s of bar 13 boxed and lettered --
  D under the Oboes, A at the left and B at the right between the Clarinet and Bassoon staves, C under the Bassoons -- and
  asked which are the Bassoons': *"D is oboe. A is clarinets. And C and B are bassoons."*; SCOPE: that bar). A and B
  stand in the SAME gap over a Bassoon bar of two voices: A, at the Clarinets' entering note, is the Clarinets'; B, over
  the Bassoons' upper voice where it comes in, is the Bassoons'. OURS, not confirmed: the 2026-12-26 rule above ("the top
  voice of the measure below") takes a gap dynamic only where that upper voice has a note beginning at the dynamic's
  place; a gap dynamic standing at the upper staff's own note stays the upper staff's (lane 2.694's count: of 19 Litolff
  gap dynamics over a bar of two or more voices his truth moves none to the staff below alone).
  **A marking over a staff of two voices is the voice's that needs it; two players moving together are one unit and share it**
  (Sean, 2026-12-29, shown Brahms p25 bar 490, Oboe down to Horn, the "dim." between Clarinet and Bassoon boxed: *"It belongs to the upper voice of the bassoon. The lower voice only has the P dynamic and doesn't need the diminuendo. But the upper voice does. The clarinets have one above it that belong to both voices because they work together in thirds. So even though there's two notes, they're really functioning as one unit. So the dynamic above them belongs to both."*;
  SCOPE: that bar; the first half is his 2026-12-26 rule above). There a held upper Bassoon note takes the "dim." and the lower
  one, which rests after its first beat, does not. **The "p" between Oboe and Clarinet in the same bar is the Oboe's** (Sean, the
  same day: *"Oboe only"*, because *"The other staffs have a dynamic marking already underneath them. So that would rule it out from going to any of those."*; SCOPE: that "p"). So a "p" and a "dim." printed side by side in one gap may
  belong to different staves. OURS, not confirmed as general: a staff with its own dynamic underneath does not take
  the one printed above it, and a "dim." never belongs to a staff that rests from there on.
  **A marking that belongs to a voice -- an accent like `sf` as much as a level like `p` -- may stand above or below, as the space allows; the
  other tests decide whose it is** (Sean, 2026-12-27, told that lane 2.694's gap rule kept every accent (`sf`, `sfz`, `fz`, `fp`) with the
  staff above and moved only levels: *"Why not SF I think any marking relating to a voice can be put above or below, depending on
  space but all of the other factors do apply"*; SCOPE: general). So an `sf` in the gap is owned by the same tests as a `p` -- the
  part that comes in at it, the voices of the bar below, what each part already carries -- and where it stands (above or below)
  is not itself a test of its owner. OURS, not confirmed: "already carries" works differently for an accent, which strikes one
  note and is printed again at every note it strikes, so an `sf` is never "the same dynamic already shown"; lane 2.694 measures
  the 13 Litolff gap `sf` his truth keeps on the staff above against these tests before any rule moves one.
- **A dynamic printed across a barline belongs to the bar after it, where its note starts** (Sean, 2026-12-27, shown Brahms p1, Timpani down to Viola, the 1st Violins'
  pp printed mostly before the barline under the end of bar 20 while the 2nd Violins, Violas and Timpani print theirs after it, and asked whether it belongs to
  bar 21 or the end of bar 20: *"Bar 21"*; SCOPE: this case, Breitkopf). NEVER placed by the middle of its ink alone. OURS, not confirmed: the general rule --
  a dynamic that straddles a barline goes with the first note after it, the more so where the other staves print the same marking there.
  **A dynamic is printed only where it changes or a part comes in; the same dynamic is not restated for a part that has it**
  (Sean, 2026-12-26, asked whether a dynamic between two staves goes to whichever part comes in at that spot:
  *"It depends on if a part comes in and whether or not that same dynamic has already shown up before. If a flute has come in earlier in 3 bars before it has a dynamic marking, and then 2 oboes come in different parts, and there's 2 Ps there, I would generally think that it is because that it belongs to they both belong to the oboes, because there's no reason to restate the same dynamic marking. You only add one if it changes."*;
  SCOPE: general, HEDGED -- "generally"). So of two like dynamics standing where parts come in, neither is the part's
  that already carries that dynamic: both belong to the parts coming in. OURS: whose dynamic a gap mark is turns on two
  things read from the page -- which part has a note BEGINNING at the mark, and which dynamic each part is already
  carrying; it is a prior that may order or narrow two candidates and mark the choice, never decide plain by distance
  (lane 2.694 round 2 counts it both ways before anything is wired).
  **A part coming in after rests has its dynamic restated; a part already playing carries the one it has** (Sean,
  2026-12-26, shown full-size Litolff page 1 Clarinets and Bassoons bars 17-19 -- `p cresc.` printed between the two
  staves, only `cresc.` and `f` under the Bassoons -- and asked whether the Bassoons have a `p` in bar 18:
  *"Bar 18 it looks like not. The systems above have whole rest, needing a dynamic to be restated, but the bassoon has t
  he C natural half note in the bar before it, which is probably is already carrying a dynamic from before it."*;
  SCOPE: that bar; the reason he gives is general and HEDGED -- "probably"). OURS: this is a prior for INFER and for
  checking truth, never a reader's rule -- it may make a missing dynamic on an entering part a place to look again; it
  never supplies a dynamic and never removes a printed one.
  **Dynamics are printed up and down a system at one place** (Sean, 2026-12-16, on reading the manager's list
  of dynamics and words still lost on his pages -- `sf` written `f`, a printed `p` or `cresc.` not written on
  some staves of a bar where others have it: *"oftentimes there will be different dynamics for different parts.
  But what is most common is that dynamic markings are written up and down a system on different staffs. And
  even if they're slightly different, they're generally in the same place. So we should have a part of the
  reader that once it identifies a few dynamics like crescendo words or letters like P or F, that it takes a
  closer look in those same bars throughout the rest of the system."*; SCOPE: general, dynamic letters and
  dynamic words such as `cresc.`, the staves of one system). OURS, one level up, not put to him: the staves
  that have a dynamic say WHERE to look on the others, never WHAT is printed there (his own words: the parts
  may differ); a dynamic is written on a staff only from ink read on that staff; a staff where the closer look
  reads nothing gets nothing, and no mark for it. A sibling staff's READ word naming an UNREAD text line at the
  same place is already built, GUESSED (2.303 part 1, `OMR_UNREAD_WORD_SIBLING`). NOT built: the closer look
  for dynamic letters and for words never boxed (ROADMAP 2.587, 2.588).
  **Words are printed up and down a system at one place, too** (Sean, 2026-12-18, shown the sheet
  `out/print/2588-r3/same_word_up_and_down_the_system.png` and asked *"May the closer look across a system be used
  for words like arco and espr., not only dynamics?"*: *"yes any word"*; SCOPE: general, any playing word, the staves
  of one system -- it widens the fact above from dynamic letters and dynamic words). OURS, unchanged from above: the
  staves that have the word say WHERE to look on the others, never WHAT is printed there; a word is written on a staff
  only from ink read on that staff. The fact below still binds it: pizz. and arco name only a STRING staff. Built and ON
  for dynamic words (2.588 round 3, `OMR_WORD_INK_ECHO`); ON for any playing word since 2026-12-18 (2.588 round 4,
  `OMR_WORD_INK_ECHO_ALL_WORDS`).
  **pizz. and arco name only a STRING staff** (Sean, 2026-12-12, Brahms p1 tile 34, asked whether a "pizz." printed between the timpani and violin I staves belongs to the violins or the timpani: *"Pizz can only belong to strings - never a timp. Those markings were being written above the staff they correspond to."*; scope: general; ROADMAP 2.448). It confirms the rule above for pizz./arco: printed above the staff it governs, so in the gap it is the LOWER staff's -- and never a wind, brass or timpani staff's, whichever is nearer.

- **A note read in a bar that has an unread hole: its beat may be confirmed by the other instruments in the same column -- before
  the hole only** (Sean, 2026-12-23: *"Use it for notes before the hole. But keep the notes after the hole blue."*, answering:
  when a note we read in a bar with an unread hole lines up with other instruments' plainly read notes on the same beat, may it
  be written black -- with the choices before the hole only / before and after / keep all blue, and told that on his pages the
  column agreed 53 times right and twice wrong, both wrong ones standing after the hole). OURS: a note standing BEFORE the hole
  in its bar, whose place in the column agrees with plainly read notes of other staves on that beat, is written plain; a note
  AFTER the hole stays blue whatever the column says; the bar stays marked red for its hole either way; a note with a doubt of
  its own (place, sign, length) stays blue for that. The column is a second witness from a different source (other staves'
  ink), which is why it may confirm. SCOPE: general. Not built yet (ROADMAP 2.630).

- **Another instrument's note never makes a close-call line-or-space plain** (Sean, 2026-12-23: *"Keep it blue - As harmony gets
  more complex and more dissonant, there could be all kinds of notes falling in the same place at seconds. So blue is the best we
  could do."*, answering: when our close look chooses a line or space and another instrument plainly playing that same note at
  that moment agrees, may the note be written black -- told it was right 58 of 58 on his pages). Harmony is not evidence for a
  note's place on the staff: a head whose place is a close call stays blue unless its own ink settles it. SCOPE: general. Do not
  rebuild (the blue-guess study's suggestion 4).
- **A beam is always a straight line; never an arc shape** (Sean, 2026-11-18, restating 2026-10-09, asked whether the beam-tip confusion was unclaimed arcs or a claim not holding: "a beam can not have an arc shape. It can be diagonal of flat but it is always a straight line without a bend."; SCOPE: general; DECISIONS 2026-11-18 "CLAIMED ONCE MUST HOLD; A BEAM IS STRAIGHT", ROADMAP 2.317). (Added to page-facts 2026-12-24 by the documentation pass, ROADMAP 2.647: until then the ruling stood in DECISIONS only.)
- **Two instruments sounding the same note name at the same moment do not always carry the same accidental** (Sean, 2026-12-15, asked in words with no picture: *"when two instruments sound the same note name at the same moment, do they always carry the same accidental, so that a disagreement in our file should be marked blue with both spellings? (Yes, mark blue / Not always -- and if so, tell me when they can differ)"*: *"Not always"* -- he did not say when; SCOPE: general). OURS (the manager's reading, not his words): the agreement of accidentals across staves is a PRIOR, not a law -- a rule resting on it may only narrow; it may never change a pitch and never decide one (ROADMAP 2.486, `OMR_CROSS_STAFF_LETTER_DOUBT`). (Added to page-facts 2026-12-24 by the documentation pass, ROADMAP 2.647: until then the ruling stood in DECISIONS only.)
- **Another staff at the same bar with the same accidental may give a note its accidental, in BLUE** (Sean, 2026-12-25 evening, shown that for 26 of 36 lost Litolff signs another staff reads the sign right: *"I would be okay with another system or another staff at the same bar having a same accidental give a blue note."*, after: *"The problem with this is that in more traditional music that is diatonic, this would work really well. But the more chromatic the music gets, the harder it would be for a different system to line up with that accidental. Not to mention the fact that with the transposing instruments, it adds another layer of complexity. There definitely is something that we could work out here But whatever it is has to work with chromatic music also. Although generally I would say it goes to strange sharps or flats or moves keys that it does that board. The only exceptions I can think of are bitonal music, like Holst."*; SCOPE: accidentals; a GUESSED reading only, never plain; not bitonal music (his example: Holst); counted the same evening by Probe DB: 17 of 35 Brahms bar-columns are chromatic and the rule changes no right note there with its guard). **A note WRITTEN PLAIN with no sign seen takes the other staff's sign too, in blue, at the same BEAT only and with the guard** (Sean, 2026-12-25 night, asked "Should another staff's accidental also give a blue sign to a note we wrote plain?": *"Yes, same beat only with the guard"*); the guard, OURS as worded to him: silent in any bar where that note name is heard both altered and not. It AMENDS the fact above (2026-12-15: two instruments on the same note name do not always carry the same accidental, so a disagreement raises no doubt and the note is left plain): an AGREEING accidental on another staff may now supply the note's sign in blue; a disagreement still changes nothing by itself. OURS, not his yet: "another system or another staff" is another instrument's staff at that bar; a transposing instrument is compared in sounding pitch; "it does that board" = across the board, the parts move to strange sharps or flats together; never a sign where no other staff shows one; whatever is built must hold in chromatic music, which our two plates do not test (DECISIONS 2026-12-25; ROADMAP 2.669, Probe DB).
- **The arc carries the accidental and helps establish the note -- not the note the arc** (Sean, 2026-12-21, unprompted, after the manager said several of the wrong-accidental tied notes sit in a chain of ties whose natural or sharp was printed bars earlier: *"When an arc connects one note to another, across bar lines, the arc should carry the accidental and help establish the note, not the note itself. That is how a human would read it."*; SCOPE: not given). NOT YET A SETTLED FACT: the DECISIONS line says "the rule's wording and its never are not yet agreed". OURS, to be put back to him: two neighbouring heads on the same line or space joined by an arc are a tie by where they sit, and the tied-to note then takes the tied-from note's accidental. Read it with "An arc between the same notes is a tie" (2026-11-24) in this section. (Added to page-facts 2026-12-24 by the documentation pass, ROADMAP 2.647: until then the ruling stood in DECISIONS only.) **2026-12-25, Sean**, asked what to write where two notes are joined by a short curve over a barline, the heads look level and we read one a line or space off: *"If 2 notes are on the same space or line and are joined by a tie over a barline and the second note does not have an accidental the. The first note and tie set the pitch of the following note. If there are not a tie and a slur then the bottom is definitely a tie and the notes are the same set by the first note."* SCOPE: two notes on the same line or space, tied over a barline, the second with no accidental of its own (general engraving). SETTLED by it: in that case the first note and the tie set the second note's pitch. OURS, not yet confirmed: where our two readings of the heads disagree the tie and the second note are written blue; his last sentence is read as "where both a tie and a slur stand at the notes, the bottom curve is the tie" (the word "not" taken as a slip), and what "bottom" means when the curves hang under the notes is put back to him -- until then "Of two stacked arcs the nearer is the tie" in this section stands unchanged (DECISIONS 2026-12-25). ANSWERED the same day: *"The tie is always the one closest to the notes and the slur is on the outside above or below."* -- see "Of a tie and a slur stacked" in this section; his last sentence above is therefore read: where both a tie and a slur stand at the notes, the curve closest to the notes is the tie.

- **Two boxes that cover the same ink are one letter of a dynamic, counted once; two separate letters stay two** (Sean, 2027-01-01, on Brahms p19 Contrabassoon 364 where one printed f was written "ff": *"Can we make a fix that only allows for one box per dynamic?"*, and to our wording *"Yes your wording is better"*; DECISIONS 2027-01-01). SCOPE: general. The number of letters comes from the ink, never from the number of boxes.
- **An accidental we see but cannot name is taken as the one another instrument prints clearly on the same sounding note at the same beat** (Sean, 2027-01-01, on Probe EM's first idea: *"the first one could be turned on for music before 1900"*; DECISIONS 2027-01-01). SCOPE: music composed before 1900 — by the year the work was composed, not the year the edition was engraved (Sean, 2027-01-01: *"Go by composed year"*; our Brahms edition has no engraving year on file and may be a 1920s engraving). Never from the same bar alone, never across a different beat. Our reading, not yet his words: written black when the partner's sign is itself READ. A partner an octave away also names the sign, and then ours is written BLUE (Sean, 2027-01-01, asked "May the other instrument's note be an octave away, or must it be the very same pitch?": *"Pre 1900 yes in blue"*).
- **A note is blue only for a doubt about the note; a doubt about its tie or slur colours the curve, not the note** (Sean, 2027-01-01: *"Leave note black."*; 2026-12-31: *"blue is only what we are guessing (with confidence) Black is sure and red is unsure."*). SCOPE: general.

## 2. Header: clef, key, meter

- **Only a clef stands before the key accidentals**; no rest or note is ever
  read there. **Key accidentals appear in the fixed order** of flats (Bb, Eb,
  Ab, Db, ...) or sharps (F#, C#, G#, ...), so an out-of-order or missing
  one marks where to look again (Sean, 2026-10-12; ROADMAP 2.99/2.100). A
  `flag`, `arpeggiato`, `tie` or `timeSig*` box standing in the key slots is
  a key accidental; a rest box where the printed time signature stands is a
  meter digit.
- A key change, and a meter change, is printed at one bar on every staff of
  the system (meter: Sean, 2026-09-30). **A majority of the system's staves
  showing it is enough** (Sean, 2026-10-01: *"if most of the bars confirm the time
  signature then it should run on all of the staves"*; reaffirmed "Yes",
  2026-10-27; scope: general; ROADMAP 2.47b): when more than half the staves
  read their trailing cell as signature-only, it is not a bar on any staff of
  that system.
- **Cancelling accidentals at a key change are part of the key signature**
  (scope: general): the naturals that cancel the old key, printed before the
  new key's accidentals, belong to the signature's run, not to any note
  (Sean, 2026-10-20: "Canceling accidentals should be considered key
  signature"; claimed-area step 3, ROADMAP 2.178).
- **A transposing instrument prints its own written key** (scope: general):
  its key signature has a different number of flats or sharps from the
  concert key the rest of the system prints, and its accidentals are
  transposed with it (Sean, 2026-10-22: "transposing instruments treat
  accidentals differently. So, yes they will have a different key and amount
  of flats or sharps"). So the system's key count never carries onto a
  transposing staff; its count comes from its own instrument's transposition
  (roster/dossier) or from what that staff reads (ROADMAP 2.187).
- A cautionary meter after a system's last barline governs no bar. A meter
  is printed at a movement's start and at every change, and a change HOLDS
  until a printed change back -- the return is always printed (Sean,
  2026-09-28). So where the bars overturn a carried change, a printed return
  was MISSED: label the switch and mark the bar, never switch silently. The
  carry is WEIGHED by the bars, not gated.
- Sean's middle-line convention is strong and where it looks wrong it is
  measuring the grid.
- **A transposed score is known by its key signatures: the transposing instruments show a different key signature from the rest** (Sean, 2026-12-25 night, unprompted: *"we need a way to distinguish concert C scores from transponder scores. Visually I would know because it would show different key signatures for the transposing instruments. If it doesn't then there are no keys (chromatic music) and all the accidentals are written in or it is a concert scores transposed for the reader not the musician."*; SCOPE: general). OURS: "transponder" is dictation for "transposed"; where the key signatures do NOT differ the page alone does not say which of his two cases it is, and no transposition is taken from the key signatures; horns and trumpets, which by old convention print no key signature, are not a witness either way (DECISIONS 2026-12-25; ROADMAP 2.671).
- **The octave of a transposing part is decided by the instrument's range, with Adler as the default where the books disagree** (Sean, 2026-12-25 night, told that four older books read an unmarked horn "in C" an octave lower and Adler as written, and that no book tells old from new bass-clef horn notation: *"We need answers that can make this decision automated. I trust Adler over the others. One way would be able to look at the range. If it is playing something that is out of range then the octave would be the other direction."*; SCOPE: general, transposing instruments whose octave the printed name does not settle). OURS: Adler's reading is tried first; a plainly read note out of the instrument's sounding range under it, and in range an octave away, turns the octave; both fit = Adler's default with a note at the part; neither fits = nothing written, the part marked. The conventions themselves are from references, not his word: `benchmarks/loss-ledger-2601-2026-12/transposition-conventions-round2-2026-12-25.md` (DECISIONS 2026-12-25; ROADMAP 2.671). NOT YET for a horn in BASS clef (old or new notation): asked whether the same test should decide it, Sean 2026-12-25: *"I don't know about the transposition. We need more information to decide that. Research."* -- held, no transposition written, until research reports (DECISIONS 2026-12-25).
- **A horn in bass clef in a score from before 1900 is written a fourth below where it sounds** (Sean, 2026-12-29, after the research he asked for on 12-25: *"French horn engraving transitioned from "old notation" (bass clef written a fourth below concert pitch) to "new notation" (bass clef written a fifth above concert pitch) gradually between roughly 1900 and the 1940s, with 1920 serving as the standard historical dividing line. Note that this shift only applied to the bass clef; treble clef horn parts have consistently been written a fifth above concert pitch. So I would say any score pre-1900 that has a bass clef for the French horn, assume fourth down."*; SCOPE: horns in bass clef, scores before 1900; it replaces the "NOT YET" above for them). 1900 and later is not ruled. OURS: "a fourth" is the horn in F; another crook keeps the same octave difference from its treble-clef reading (built, OFF, ROADMAP 2.740, `OMR_OLD_HORN_NOTATION`, which replaced 2.724(b)'s copy; 2.671 named it). **Confirmed for the horn in C** (Sean, 2026-12-29, shown Brahms horns in C going into bass clef at bar 494-495: *"Sorry- sound as written"*, correcting a first "octave below"): a horn in C in bass clef before 1900 sounds as written, an octave above its treble-clef reading. His whole rule for the C crook, same evening: *"Treble clef sounds an octave lower in this era -  bass clef for C horns sound as written"*. **The year that counts is the year of engraving** (Sean, 2026-12-29: *"year of engraving"*), not the year of composition and not a later reprint. **The composer's period decides first** (Sean, 2026-12-29, later the same evening: *"Use traditional (old)  horn engraving rules with all composers from the classical period."*); the year of engraving is for the rest. Asked whether that takes in Brahms: *"Classical and romantic"* (Sean, 2026-12-29). SCOPE: composers of the classical and romantic periods, whatever the year of engraving.
- **A clef nobody saw is a guess** (Sean 2026-12-13: *"Clef blue from instrument name"*, answering whether a
  clef taken only from the instrument's name should be written blue instead of plain; found on Novello, where
  the bassoon and trombone lines print C clefs and the name alone said bass). The instrument's usual clef is a
  prior, never a reading: written, flagged blue, and it stays a guess wherever it is carried. SCOPE: general.
  Ours, not yet put to him: the same for a clef resting only on a key-signature fit (ROADMAP 2.481).
  **Only the clef is blue; the notes under it stay plain** (Sean 2026-12-22: *"Just the clef in blue - I know that
  will impact everything on that line, but if the other notes are on the right spaces or line that I don't wanna
  lose that information to a Blue reading"*, answering whether the notes under a clef guessed from the instrument's
  name should be blue too; shown Novello, the bassoons' tenor clef written bass). A note's blue speaks for its own
  line or space and its own sign; the guessed clef is flagged once, at the clef. SCOPE: general.
- **Under a guessed key only the key is blue; the notes under it stay plain** (Sean, 2026-12-23: *"Yes, just the key in blue"*,
  answering: under a guessed key signature -- one we could not read on a line and filled in from the same instrument's other
  lines -- should only the key be blue, the same as for a guessed clef; told that on his pages the notes blue only for this were
  right 48, wrong 2 for other reasons, and that a wrong key is harder to spot by eye than a wrong clef). The filled key itself
  is written and flagged blue with its candidates; a note with a doubt of its own stays blue for that. SCOPE: general. Not built
  yet (ROADMAP 2.628, round 2).
- **A C clef is one or two upright lines and a shape that moves away from a dip at its centre -- a B or a K**
  (Sean 2026-12-22, shown twelve print-only C clefs, alto and tenor, from Novello, Litolff and Breitkopf, six that
  we read and six that we lose, not told which, and asked what makes them the same mark and what is never one:
  *"They are very different but they all have a vertical line or 2 and a shape that moves away from a dip in the
  center. They look like a B or a K  - The B is like a K that doesn't circle around."*; sheet
  `out/print/questions-1222/c_clefs_sheet.png`). SCOPE: general (three publishers on the sheet). OURS, not his
  words: the K is Novello's form, two arms springing from the centre and not curling back; the B is Litolff's and
  Breitkopf's, the same two arms curled round into bowls -- one mark; the dip at the centre is the point the clef
  is placed by (the line it sits on names alto or tenor); the uprights may be one or two, thin or thick, in either
  order. His answer gave no never. OURS, for the reader: never a staff line counted as part of the shape; never an
  upright alone with nothing springing from a centre. The reader today (`clef_pagewide.py`, `c_bars`) asks for a
  share of ink in a fixed box and for the thin upright on one side only (ledger FINDINGS 'Probe BK').
- **A page truth is not an encoding truth**: a clef prints per system and is
  declared once; MusicXML writes a slur at each end; Verovio draws one
  accidental per `<alter>`. Do not divide one by the other.
- **Two witnesses off the same raster fall silent together**: the bars are
  not an independent umpire over a bad meter reading; an arbiter correlated
  with one party sides with its family (through ink, convention, frame, or
  a shared assumption). A second witness must come from a different source
  (`source_kind: catalog`, the roster, a clef-free range check).
- **A clef is read, never assumed** (Sean, 2026-11-22, asked "is a C clef on a bassoon staff always a tenor clef?": "Needs to be read - never assumed"; SCOPE: general). OUR READING (not his words): no clef is named from the instrument, from another clef on the staff, or from a clef printed back later; if no ink measure names its line, it stays unread and marked (ROADMAP 2.324). (Added to page-facts 2026-12-24 by the documentation pass, ROADMAP 2.647: until then the ruling stood in DECISIONS only.)
- **A clef claims only its own ink, and a treble clef in the middle of a line needs its spiral** (Sean, 2026-11-20, asked whether to "cut the claimed area to the clef's own ink, and require the treble clef's spiral mid-line so tiles 1 and 10 are refused": "Definitely cut the claimed area to only its ink and require the spiral as you suggested."; SCOPE: the page-wide clef reader, ROADMAP 2.324; `benchmarks/clef-read-once-2026-11/answers.json`). (Added to page-facts 2026-12-24 by the documentation pass, ROADMAP 2.647: until then the ruling stood in DECISIONS only.)

## 3. Geometry and ownership

- **An accidental goes with its note, never with the nearer staff** (Sean, 2026-12-22, asked "does a sign printed just before a note on ledger lines always belong to that note, even when it sits closer to the staff above?": *"accidentals should go with notes not proximity to staff lines"*; scope: general). The sign belongs to the note it stands before and so to that note's staff; where the note sits on ledger lines its staff is the one its ledger lines name, and how near the sign's box lies to another staff decides nothing. Found on Breitkopf p4 (Contrabass bars 59-62, Horn bar 74: a flat before a ledger-line note given to the staff above; ledger FINDINGS 'Probe BE'). This sharpens the entry below: "the staff it stands on" is its note's staff.
- **A sharp, flat or natural seen before a note but not tied to a note makes that note a guess** (Sean, 2026-12-24: *"Yes, blue"*, answering "When we can see a sharp, flat or natural before a note but cannot tell which note it belongs to, should that note be written as a guess?", told the cost as last counted: 13 wrong notes caught for 15 right notes turned blue; SCOPE: general). OURS: the note is each head the sign could belong to on its own staff; the guess carries both readings (with the sign, without it); ink the reader has refused as not a sign is not such a sign. Not built yet (Probe CE counts it on today's files).
- **An accidental belongs to a note of the staff it stands on** (scope:
  general; Sean, 2026-10-23: "Every accidental belongs to the same note that
  the staff belongs to"): the note to its right on that staff, never a note
  of the staff above or below. A neighbouring staff's padded crop boxing the
  same ink is a copy, not a second owner (ROADMAP 2.186, 2.201).
- **Shape from the class, role from the geometry** (Sean, 2026-09-23, scope:
  general): a detector class is a shape claim (good) plus a role guess (not);
  no gather filter keys on the role half. So all accidentals are ONE family
  and key-signature vs in-bar is decided by position (2026-10-22, *"treat all
  accidentals the same"*; ROADMAP 2.201); double sharps are real and the x is
  read (*"we definitely need the x for double sharps"*, ROADMAP 2.192); and
  colour is applied at EXPORT only (*"the color should just be applied at
  output"*, ROADMAP 2.194).
- **Boxes at a bar's left edge** with little head ink are *"almost entirely
  tie ends"* (Sean, 2026-10-17; ROADMAP 2.160): a GATHER fault, not notes.
  **A clef is sized to the staff** and clef-sized ink at the header IS the
  clef (2026-09-23).

- **The measure cell is padded 4 spaces (6 where the neighbour is far)** and
  on a conductor's page that reaches the next staff's ink; cross-staff
  ownership is decided by the PAGE OWNER first (2.240 step 3,
  `OMR_PAGE_OWNER_READ`, Sean 2026-10-31: one owning staff per page mark from
  staff lines, ledgers, stem, the hairpin witness, arcs by their end notes);
  the old `glyph_owner` ladder (ladder completeness, then range, then
  distance) decides ONLY where the page owner abstains -- where it overrode
  the page owner it was wrong 11/11. A resolved contest DROPS the loser -- it
  never relocates it. Do not grow the pad. SCOPE: general. (Updated
  2026-11-03, Sean "Update the distance".)
- **The ledger lines name the owner, and they are authoritative** (Sean,
  2026-09-28): a note far from its staff has ledger lines TOWARD its own
  staff and none toward the other. Nearness is only a hint and never
  overrides them; where a ledger reading disagrees with the print, the RUNG
  FINDING is wrong, not the rule. **The head's STEM is a second, independent
  owner witness** (`OMR_STEM_OWNER`, ON, 2026-10-08, 10 of 10 tiles right):
  both agree -> the owner is decided; they disagree -> **the ledger lines
  decide the owner, plain, not blue** (Sean, 2026-10-28, option B: *"2.216
  let's go with B for now"*; (we should reconsider after a lot of measuring on
  different scores); SCOPE: Litolff + Brahms, 8 tiles, ledger right 8/8, stem
  0/8; `OMR_OWNER_LEDGER_WINS`, default ON since 2026-10-28 (Sean "land 2.216"); reverses the
  2026-10-27 "GUESSED blue with both staves" for this case only); only one can
  be read -> use it. Sean, 2026-10-27, why a stem can point away from its own
  staff: *"multiple voices in a bar where the upper voice is above the staff
  and the lower voice is below the staff."* (*"I like that plan."* Scope:
  general; ROADMAP 2.216.) **There is no such thing as a far note
  with no ledger line** (Sean, 2026-09-29: a head outside the staff touches
  the outer line, touches a ledger, or has one through it; farther than one
  notehead always has ledgers), so "no rungs found either way" is always OUR
  failure -- a missed rung, a misread head, or a note that is not far:
  abstain and count it, and a clean empty reading at a step the owner would
  need refutes that owner. **The head is still written, blue** (Sean,
  2026-12-03: *"Stay blue"*, asked blue or red; scope general): the ledger
  COUNT abstains and is counted; the note is written GUESSED with its
  candidates (landed 2026-11-02, 2.248 r4), never plain and never red.
- **Measure against the staff LOCALLY** (Sean, 2026-09-30: *"scans will shift
  the geometry, and therefore anything that uses geometry compared to the
  staff needs to be measuring locally instead of globally"*): a scanned staff
  tilts and changes spacing across a system (Litolff p3: 7 px of wander, ~5%
  in spacing), and ~1 px at the head decides a near-boundary pitch. Any
  position relative to the staff reads the staff lines AT THE SUBJECT'S x
  **or its own bar's own five lines** (the per-bar find, `OMR_CELL_LINE_FIND`,
  ON: Sean, 2026-10-27, it is local enough and working; ROADMAP 2.57); a
  staff-wide or page-wide value is never local (ROADMAP 2.48, parked).
- **Ledger lines are their own read, by ink, beside the head** (Sean,
  2026-10-01: *"Most of them on these old scores were done by hand so they
  are not even necessarily even or predictable by geometry. It can only be an
  ink read for the lines."*; and 2026-12-23, of the far-notehead finder (ROADMAP 2.631) after its first round placed
  heads by measured distances: *"we've measured all the spaces and know that many of these spaces are not even. And that
  measurements don't work."* -- OURS: a far head's place is a COUNT of the ledger strokes the ink shows and what the last one
  does to the head (through it, touching it, clear of it), never a distance compared with the staff spacing or another gap;
  scope: general, measured on Litolff -- rungs at
  1.03-1.11 of staff spacing, a step wrong by the 4th rung -- while Breitkopf
  holds 1.00, `benchmarks/omr-ledger-extrapolation-2026-09/`): a head outside
  the staff is placed ONLY by counting its own printed ledgers, never by
  extending the staff spacing or any grid past the outer line
  (`OMR_FARHEAD_LEDGER`, `measure_ledger_rungs`). **The ledger lines are the
  ONLY far-head position witness** (Sean, 2026-10-27: *"I lean towards just
  focusing on ledger lines"*; scope: general): a spacing measured off the same
  raster is not a second witness (Litolff ledgers sit ~0.27 sp further out;
  on 2026-10-08 the ledger reader was right on 10 of 12 tiles, geometry on 1).
  This retires the 2026-10-01 *"combine that way"*
  (`combine_farhead_position`, `annotate/ledger_grid.py`, wired into no staged
  stage). The walk outward does not
  stop at a wide gap while the head is farther out; a ledger THROUGH a head
  (stubs on both sides) means the head is ON it; a head in the first space
  just outside the staff, touching the outer line with no ledger, is an
  on-staff note placed against the staff lines. Any new position reader
  defers to this read outside the staff (2.212 broke two heads by not).
  Sub-rulings (Sean, scope: general): ledgers exist only OUTSIDE the staff
  and only where there are notes (2026-09-24); a wide gap is a place to LOOK,
  never to assume a line you cannot see (2026-10-01/07); the line must touch
  the head's ink -- on either side is enough -- and text ink or an
  accidental's ink is never a ledger (2026-10-01/05); a visible ledger at the
  head's staff-side edge beats a "rung" hidden inside the head (2026-10-06,
  24 of 24); nothing lies above a tenuto, so a dash with a head on it or
  beyond it is a ledger (2026-10-10; ROADMAP 2.84).
  **Two heads on one stem standing straight above one another and touching are a third apart** (Sean, 2026-12-23, asked *"When two heads on one stem stand straight above one another and touch, are they always a third apart, so that if one is on a ledger line the other must be on the next line?"*: *"I think so. I can't imagine. 4th touching"*; SCOPE general, his "I think so"). OURS: a third is line-to-line or space-to-space, so where one head of such a pair is on a ledger line the other is on the next line even when the first head's ink covers that line's ends; a second stands on the other side of the stem, a fourth does not touch. Used by the far-head finder (ROADMAP 2.631 round 3); never to place a head that does not touch its neighbour.
- **A hollow head's position is its detector box centre, except where its one hole says another** (Sean, 2026-10-01, on the 2.50 sheet: *"The red is almost
  always right and better"*; scope: Litolff + Brahms; **superseded in part 2026-11-03**: `OMR_HEAD_HOLE_POSITION` landed ON, 11 of 11 tiles right, ROADMAP 2.252 r4 --
  a hollow head whose one hole and own ink centre stand at another position than its box centre is placed at the hole, scope: in-staff heads, hollow classes,
  Litolff + Brahms; the 2026-10-01 line stands for every head the hole read refuses, and outside the staff the ledger lines alone place a head). Stale until the
  2.260e M6a commit: this line said the hole was never used. A reader that re-centres a head on any other ink needs Sean's tiles first (2.212 did, unasked).
- **On a worn plate the upper head of a hollow third may be no more than a single stroke: one line on one side of the stem, one space up from the lower hollow head on the same side, about the head's width, not oval** (Sean, 2026-12-14, SCOPE: Litolff's worn stacked hollow heads; ours to extend to nothing else until another publisher shows it): *"These hollow heads in 3rds are really rough. Lots of ink missing. I am not sure what we can do other than imply the best possible outcome. Visually I can see that the upper line is about the same width and spacing as the lower head but it is not oval and missing a lot of ink. Maybe deduction because nothing else would look like that. A beam would connect other notes and be at the stems tip. A trem slash lives on both sides of the stem. This is a single line on one side of the stem up one space from the lower note on the same side and about the same width as the note."* It is read by deduction -- nothing else looks like that: a beam joins other notes and sits at the stem's tip; a tremolo slash lives on both sides of the stem. OURS: such a head is GUESSED (blue), a third above the lower head, never plain and never another interval; never a stroke that is a staff or ledger line, an arc's end or an articulation. NOT BUILT (ROADMAP 2.516 round 3).
- **On a worn older plate a hollow head's ink may stop short of the stem, or stay open on the side away from the stem; it is still a hollow head** (Sean, 2026-12-16, SCOPE: worn older editions, shown Litolff p3 Horns bar 50 and Bassoons bar 82, the lower heads of a second and a third; not confirmed on another publisher): *"7 is a second, heads on either side of the stem, and 9 is a third apart. Regardless of the distance, it just looks like a lot of the ink on these white note heads either doesn't come all the way to the stem or doesn't close on the side away from the stem with the slit. So it looks like it could be a very thin quarter note or a tremolo slash style shape just on one side of the stem. I think we need to get a little bit looser on how we interpret reading a half note or a hollow note head. The newer editions will be much easier, but these older editions, there's a lot of ink that just doesn't connect, and we still need to be able to read them. I don't know if that's a retrain issue for YOLO, or if we just need a second reader that goes through and identifies these notes. There's really nothing else they could be. But figuring out all the appropriate rules and ways of identifying them is the complexity here."* NEVER (ours, to be measured on his judged marks by ROADMAP 2.574 before any rule decides): never a filled black head, never a flag, never a tremolo slash across a stem, never over blank paper. OUR READING (not his words): this widens the single-stroke fact above from the upper head of a third to any head of a hollow chord, and lets a worn hollow head stand a hair clear of its stem (the one exception to joining by ink, 2026-11-18).
- **A cell index restarts per system**; key a bar on (page, system, cell).
- **A canonical cell frame cannot answer a cross-staff question**; page
  pixels are carried beside it, DECLINED rather than defaulted.
- **Litolff MERGES and Breitkopf SHATTERS**: ink components are not marks on
  either plate; 46 of 180 sampled "notehead" boxes were not noteheads
  (`benchmarks/omr-notehead-width-2026-09/FINDINGS.md`) and a third of
  Breitkopf's stemless heads are barlines. A notehead is ~1.3 staff spaces
  wide; the width floor costs 0 of 103 confirmed heads
  (`benchmarks/omr-shape-role-2026-09/FINDINGS.md`). On the Litolff plate a
  half note's hole is a thin slanted sliver, so a centre window reads mostly
  ink (ROADMAP 2.70).

- **Where a tremolo slash crosses its stem, the crossing belongs to BOTH** (Sean, 2026-11-23:
  *"The point where a stem and a slash cross each other belongs to both."*; asked: "where a tremolo
  slash crosses its stem, is the small patch where they overlap part of the stem, part of the slash,
  or both?"; SCOPE: a tremolo slash and the stem it crosses -- ours to extend to nothing else). The
  stem runs on through the slash; the slash is the whole slanted bar. That patch claimed by stem and
  tremolo is not ink counted twice, and a check must not call it a contradiction; NEVER more than the
  crossing itself: the stem above and below is the stem's alone, the bar either side the slash's alone.

- **Where a slur or tie crosses a stem, a barline or a letter, the crossing belongs to BOTH** (Sean,
  2026-12-01: *"Both marks"*; asked: "Where a slur or tie crosses another printed mark (a note's
  stem, a barline, or a letter of *dim.*), whose ink is the small patch where they cross? Is the
  crossing both marks', or only the stem's, barline's or letter's?"; SCOPE: a slur or tie and the
  stem, barline or letter it crosses -- ours to extend to nothing else). Neither mark loses the
  patch to the other, and a check must not call it claimed twice; NEVER more than the crossing
  itself. Nothing is built on this yet (ROADMAP 2.378 stage 4/5).

- **A real whole note can touch the hook of an f** (Sean, 2026-12-09, asked "can a real whole note touch the hook of an f?": *"I guess it is possible"*; SCOPE: general, a printed dynamic's letter f and a whole-note head). A dynamic's letter claim never refuses a head as a whole note only because it touches an f's hook. ROADMAP 2.392; no code change yet.
- **A black head with ink beside it and no stem joined is a quarter or an eighth, either** (Sean, 2026-12-09, asked "quarter or eighth?": *"with no stem it could be either. Probably best to determine with measure math if everything else is sure."*; SCOPE: general). Ours, labelled ours, not yet put back to him: the note stays narrowed quarter|eighth from its ink; where every other event in the bar is DECIDED, the bar sum may choose between the two and the note is written GUESSED (blue). Widens CLAUDE.md s4's second exception (the bar chooses only the LONGER) for this case. ROADMAP 2.399; nothing built yet.

- **Where a word's or dynamic's ink runs into a notehead, stem, beam or flag, the touching ink is the NOTE's; the word gives it up** (Sean,
  2026-12-02: *"My gut is that it should go to whichever symbol would be harder to read without the ink. Since words are pretty
  easy to read, I think they should give up the ink?"*; asked, on the sheets `out/print/word-touches-note/touching-1.png` and
  `touching-2.png`: "where the tail of an *f* runs into a stem, is that bit of ink the stem's, the letter's, or both?"; the reading
  put back to him and confirmed *"Yes"*; SCOPE: a printed word or dynamic and the notehead, stem, beam or flag its ink touches).
  The word is still read and written, from its shape and the letters that stand clear. His principle, general: contested ink
  goes to the mark that would be harder to read without it. NEVER a reason to drop the word; NEVER applied to a slur or tie
  crossing a stem, barline or letter (the fact above: both marks). Count: 144 of 1,742 words, dynamics and names on 30 saved
  pages touch a note part by ink (`benchmarks/claim-order-2026-12/FINDINGS.md` "Words touching notes"). Nothing is built on
  this yet (ROADMAP 2.378 stage 5).

- **Staff lines and barlines are seen first, and where a later mark overlaps a barline the overlapping ink is the LATER mark's**
  (Sean, 2026-12-01: *"I would want things like staff lines and bar lines to be seen first, but where
  something else overlaps that like say a sharp sign ... or a [clef] sign runs into a bar line the ink
  where they cross over would need to belong to the new symbol not the old symbol ... if something
  really needs the ink to be identified correctly. It should claim the ink."*; said on the proposed
  barline -> clef/key/meter -> noteheads waterfall, ROADMAP 2.378 stage 4; SCOPE: staff lines and
  barlines against any mark that overlaps them). Our reading (ours): a barline labels its ink for
  later readers and is never cut away from a mark that touches it; the barline still stands as a
  barline. The same rule as the staff-line fact below, now for barlines. Nothing is built on it yet.

- **Where a mark crosses a staff line, the crossing ink is the MARK's** (Sean, 2026-11-10:
  *"In reality, those cross sections function as a member of both. But because the staff lines
  are so consistent, it doesn't really matter that they claim it. It does matter that it's
  claimed for the symbols, because that helps us distinguish what those symbols actually look
  like."*; scope: general -- every mark that crosses a line: clef, key and meter signs,
  noteheads, stems, rests, accidentals, arcs). A staff line is still read as ONE continuous
  line (it is consistent enough to need no claim on the crossings); in the ink account and in
  the labelling tool the crossing pixels are counted for the mark, never for the staff, and
  never as claimed twice. Shape readers see a mark WITH its crossings (ROADMAP 2.293).

## 4. Identity: which instrument is on which staff

- **`Basso` and `Bassi` printed inside a system name the LOWEST staff, whichever side of it they are printed on; for the other part names between two staves (`Vcl.`) there is no fixed side** (Sean, 2026-12-19, shown six Litolff part names between two staves -- `Vcl.`, `Basso`, `Bassi.`, `Basso pizz.`, `Basso. arco`, a `Bassi.` under the bottom staff -- and asked whether each belongs to the staff below it or the staff above it: *"No real consultancy here just that basso and basso can only ever refer to the lowest staff. Not exactly sure on the others"* -- voice-typed; OURS: "consistency", and "basso and bassi"). Scope: ours, one level up from the tiles -- the string basses' staff, the lowest of the system, on these plates; not confirmed on another publisher. So a `Basso` / `Bassi` read between the cello staff and the bass staff is written on the bass staff, and one under the bottom staff on that staff; a `Vcl.` between two staves is NOT settled by its side -- it is written where today's rule puts it and marked, never moved by a guess (ROADMAP 2.602).
- **The label lexicon** (`instruments.py`): aliases are GLOBAL, so a widening
  admitted for one score is admitted for every score; cross products are
  DERIVED; `Tp.` is Timpani in German and Trumpet in English and is resolved
  by the page's own other labels; a bare `Basso.` reads as a bass VOICE
  without the roster; 29 of 29 unresolved non-treble staves on the scan
  corpus print no label at all. A worn margin label is named only from the
  catalog roster + the system's gap + exactly one lexicon neighbour, never
  by widening the lexicon (ROADMAP 2.94).
- **A word printed between braced staves names every staff in the brace**
  (Sean, 2026-10-12, on Brahms `(C)` / `Hr.` / `(Es)`: *"the bracket makes
  them all horns"*): the word names the WHOLE braced group, each staff
  keeping its own crook; the extent is the BRACE, which may span more than
  two staves. The brace by itself names nothing -- it also groups
  Fag./K-Fag. and 1./2. Viol., which are different parts (ROADMAP 2.95;
  reading the brace is the named gap).
- **A five-staff string system starts its line treble, treble, alto, bass,
  bass** (Sean, 2026-12-15, asked *"At the start of a line, does a five-staff
  string system always read treble, treble, alto, bass, bass (allowing the
  cello an occasional tenor or treble clef)?"* -- *"Yes, at a line's start"*).
  SCOPE: general; at a SYSTEM START only (a clef may change inside the line);
  the cello's occasional tenor or treble clef was part of the question he
  agreed to. OURS, one level up, not put to him: an unnamed five-staff system
  whose middle staff does not read alto is therefore not known to be the
  strings, and staff COUNT alone never names a system (ROADMAP 2.541; the
  case that exposed it, Tchaikovsky 4 scherzo pdf 141, is evidence, not the
  rule).
- **A score's first page usually names every instrument that plays in the
  movement -- usually, not always** (Sean, 2026-12-15, asked *"does a score's
  first page name every instrument that plays in the movement? (Yes, always /
  Usually, not always)"* -- *"Usually it does have all instruments"*, with two
  common exceptions in his words: **doubling instruments** -- *"If a player
  switches instruments later in the movement (e.g., Flute 2 doubling Piccolo),
  the first page typically lists only the primary instrument (Flute 2) or
  indicates the doubling (Flute 2 / Piccolo), rather than creating a separate
  empty staff for the auxiliary instrument from measure one"*; and **massive
  orchestras (cut-away / condensed scores)** -- *"In very large 20th- and
  21st-century orchestral works (30+ staves) ... Some modern publishers omit
  instruments that do not enter until much later, provided there is a clear
  Instrumentation Page at the very front of the bound score"*).
  SCOPE: general. OURS, one level up, not put to him: the first page is the
  first place to take a movement's lineup from, but it is a PRIOR and never
  proof that the lineup is complete -- an instrument named later that the
  first page did not name is a doubling or a late entry, not a misreading; a
  staff whose name changes mid-movement to a doubling instrument is the same
  player's staff; and an instrumentation page before the music, where one is
  printed, is a second source for the lineup (ROADMAP 2.555, 2.552).
- **The condensed count cannot come from the page** (`Viola` = 1 part in one
  edition, 2 in another); it is an encoding property. **Identity loss on the
  staged path is PLACEMENT, never naming**: every part on both shared
  records is already named (the part takes its name from the first staff
  carrying one) and `OMR_HOLD_OUT_UNIDENTIFIED` gates on the SLOT. What is
  still held out is a condensed `Violoncello e Basso` staff narrowed to two
  slots, which is a convention decision (Sean, 2026-09-22: *the string
  family always includes all five; four lines means the bass doubles the
  celli or enters later*; confirmed for the five Litolff staves, ROADMAP
  2.93), not a reading gap.
- **A system that prints no instrument names had the same staves as the system above on the page he was shown -- "not sure if that can be a strict rule"** (Sean, 2026-12-15, with Tchaikovsky 4's scherzo, Jurgenson, printed page 142 in front of him, asked *"When a system prints no instrument names, does it have the same staves, in the same order, as the system just above it?"*: *"Those are all the same. Not sure if that can be a strict rule..."*; SCOPE: that page; elsewhere a PRIOR only). OURS, not confirmed: an unnamed system may take the lineup of the system above only as a GUESS (blue, carrying the candidates), and only where the page itself agrees (the same number of staves, the same clefs, the same key signatures staff for staff); never a decided name, never where the count or a clef differs. What breaks it is not known: he was not asked (ROADMAP 2.537, 2.527). (Added to page-facts 2026-12-24 by the documentation pass, ROADMAP 2.647: until then the ruling stood in DECISIONS only.)

## 5. Tried and rejected -- do not rebuild

Each is in `docs/DECISIONS.md` on its date. REJECTED = measured and dropped;
PARKED = kept off, not refuted; NOT LANDED = built, measured a net loss or no verdict, left OFF. Do not reopen either without new evidence and
Sean's tiles.

- REJECTED `OMR_DETECTOR_VIEWS_WHICH=close`: 0 of 3 of Sean's tiles right (2026-10-19, ROADMAP 2.172); only the small view runs.
- REJECTED `OMR_ARC_RECLASS` (the position grammar as a gate): +130 scan edits, all tie->slur, unreliable arc-end pitches (2026-10-09, 2.75).
- REJECTED 2.50 hole-centre for hollow heads: *"The red is almost always right"*, the box centre stays (2026-10-01).
- REJECTED `combine_farhead_position` (the "combine that way" far-head combine): ledger lines only, see §3 (2026-10-27).
- REJECTED 2.25b hairpin exclusion from beams: REVERTED, a real down-stem beam wrongly dropped, 2 of 2 crops (2026-10-09).
- REJECTED `OMR_DYNAMIC_INK_PICK`: the ink picked the wrong dynamic 2 of 2, so a narrowed dynamic exports blue with all candidates (2026-10-13, 2.107).
- REJECTED far-head head templates (`annotate/head_template.py`, `annotate/far_head_reader.py`): net negative or no gain beyond round 8 and breaks right heads where it misfits; stays on its branch (2026-10-02/04).
- REJECTED the 2.48 staff-line comb: five independently traced lines scored 134 right->wrong against 11 wrong->right (2026-09-30); ROADMAP 2.48 PARKED 2026-10-01.
- HELD, NOT REJECTED: `OMR_BEAMS_FROM_STROKES` (2.202) and `OMR_STEMS_FROM_STROKES` (2.204) are ink-map steps 3 and 4, OFF and waiting on the staff-line eraser path (the eraser thinned the beams 2.202 read); they are re-measured once the eraser lands -- build ON them, do not rebuild them elsewhere.
- PARKED `OMR_STACKED_HOLLOW_PAIR` (2.132, 2026-10-15), `OMR_SECOND_HOLLOW_DETECTOR` (2.114, 2026-10-14; gain small, Litolff-tuned cut-offs), `OMR_MARK_SHAPE_LINE_REMOVED` (2.133, 2026-10-15; line removal did not separate wedges from dots), `OMR_BEAM_LEVEL_NEEDS_A_JOINED_STEM` (2.153, 2026-10-16; the join reader came first), `OMR_WHOLE_REST_INK_LEAVES_BAR` (2.141 fix 3, 2026-10-15/16), `OMR_REST_WIDTH_FLOOR` (2.150, 2026-10-16), `OMR_REFUSED_HEAD_NO_DURATION` (2.143, 2026-10-16; a replay/tile aid only), `OMR_INFER_LEDGER_OWNER_HEADS` (2.136 W2, 2026-10-15; 1 of 3 on Litolff).
