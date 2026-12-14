# 2.484 — ties and slurs across a line break, or stopped beside their note: STOPPED AFTER THE TRACE. Nothing built, no flag.

Manager-written from the lane report of 2026-12-13. Branch `lane-2.484` 92ad3863a (trace scripts, `trace-litolff.txt`,
`trace-brahms.txt`, crops; no code under `tools/`). Method: the arc binding re-run on the 12-13 night's saved page slices (Litolff
p1-4, Brahms p0-2) on main b903d2497, every attempt to join two arc pieces across a break logged. Control: the replay scores exactly
the night's figures on Sean's three pages (ties 170 right / 41 wrong / 54 unread; slurs 196 / 34 / 66).

## Cause and lesson
- Neither of 2.470's two groups is one cause. 2.470 called a case "across a break" whenever its census could not place one end: 7
  of its 18 cross no line break at all (one end's note is simply not written where the truth puts it). In "end stops beside its
  note" four different refusals were pooled, running through separate parts of the binder.
- **Lesson:** a group's label is a guess until each case is traced in the record -- the same mistake that sank 2.474, caught this
  time by the trace before any code. Nothing at the arc binder reaches 10 cases on Sean's pages.

## Across a break (18 from 2.470)
- 11 really cross a line: 6 -- THE PIECE WHERE THE ARC PICKS UP ON THE NEXT LINE IS NEVER READ (short, right after the clef and key;
  GATHER `page_arcs`; seen on the print by the lane: Litolff p2 Clarinets and Horns bar 48, p3 Horns 64; Brahms p1 Flute and Clarinet
  bar 14, Horn 2 bar 22); 1 a chord's lower note never detected (Litolff p2 Flutes 48); 1 the piece filed on the staff above (Brahms
  p1 Bassoon E4); 1 both pieces bound and the join refused as "two voices" at EXPORT (Brahms p1 Bassoon D-flat 3); 1 inner end between
  two notes about equally near (Litolff p3 Violin I 63); 1 joined but written a tie where truth has a slur (Litolff p2 Violin II).
- 7 are not across: 6 wait on an end note not written at the truth place; 1 "unread ink at the end".

## End stops beside its note (33)
- 14 the end judged too far past the head: 4 end at the STEM, normal for a slur on the stem side (Litolff p3 Flutes 50, 71; Brahms p0
  bar 243, p1 Violin I 18); 2 lower ties of two-note chords (2.474's ground); 8 NOT CHECKED.
- 9 the end between two notes about equally near (stacked tie and slur, or between beamed neighbours: mixed, not one rule).
- 6 unread ink at the end (3 are 2.474's chord-head cases).
- 4 other.

## Probe, dropped
2.424's OFF flag `OMR_ARC_END_TOUCHES_ITS_NOTE` (the end touches its note's stem) cherry-picked and replayed: Litolff byte-identical;
Brahms 2 arcs written, 0 items moved on Sean's p1 bars. It does not recover the stem-end cases.

## Who checked
Sean checked none of these. The lane looked at the across cases named above and 13 of the "beside" cases on the print; the rest is
the record's own reason word. Crops (the lane's, red boxes, not blind tiles): lane worktree `agent-a62217677c793c0e5/out/print/2484-arcs/`.

## Also found
`bar_truth compare --plate brahms` with the symbols files crashes in `render` (TypeError; passed to lane 2.485).

## What follows (not opened: under the size rule)
Read the short arc piece at the start of a line, after the clef and key (GATHER, about 6 real cases on Sean's pages). Arcs not
written stays the largest row because about 67 of them wait on a NOTE that is not written: the arc binder is not where the row is lost.
