# 2.482 — the "extra notes" on Sean's bars: STOPPED AT STEP 0 (16 minutes). Nothing built, no flag. The count was the yardstick's.

Manager-written from the lane report of 2026-12-13. Branch `lane-2.482` e579ba7ae. Scripts kept in
`~/Desktop/ReEngrave-manager-briefs/2026-12-13/2482-scripts/` (`fixscore.py`: the scorer with hidden notes and `<forward>` timed;
`redbars.py`: which cases sit in a bar the file marks red). Crops: lane worktree `agent-a89d0350e636567fd/out/print/2482-notes-not-printed/`.

## Cause and lesson
- The 52 "extra notes" (`bar_truth score`, kind `extra`: Brahms p1 38, Litolff p2 + p3 14) are mostly NOT notes written unmarked.
  Brahms p1: 36 of 38 sit in bars the file already marks red (30 in "does not add up" bars, written as read and drawn red by Sean's
  10-19 ruling; 6 blue notes in bars with a red unread spot); 2 are a hidden voice copy the scorer counts.
- Two faults in the scorer (`bar_truth`, 2.475): it reads each NOTE's colour, never the BAR's red mark, so "plain" is not "hidden
  from Sean"; and it skips `print-object="no"` notes and `<forward>` without keeping their time, so a voice after a rest printed
  once slides by that rest's length.
- **Lesson:** this row opened on a count nobody had checked against how the file marks its bars (rule 7: who says it's right). The
  trace-first rule caught it in 16 minutes, before any code.
- MANAGER'S OWN CHECK (not the lane's script; a bar counts as marked if its measure carries any red `<words>`), 12-13 night, PLAIN
  cases only: Brahms p1 extra 29, of which 27 in a red-marked bar; PITCH WRONG 15, of which 14 in a red-marked bar; tie wrong 14 / 8;
  slur wrong 17 / 2. Litolff p2 + p3: PITCH WRONG 55, of which 13 in a red-marked bar (42 truly unmarked); extra 11 / 4; tie wrong
  20 / 2; slur wrong 17 / 2; dynamic wrong 12 / 2. So the hidden wrong pitches are a Litolff problem; on Brahms p1 almost every
  plain-wrong note already stands in a red bar.

## Step 0 (each case traced through a fresh re-adjudication of the night slices, which reproduces 38 and 14 exactly)
| where it is first lost | Brahms p1 | Litolff p2+p3 |
|---|---|---|
| two-voice bar written as one stream, inside a red bar | 20 (6 bars: Fl 9, Ob 9, Ob 11, Cl 10, Bsn 11, Bsn 13) | 1 |
| scorer: hidden copy or `<forward>` not timed | 3 | 5 |
| voice 2 loses or misplaces its first event (red bar or unread spot) | 6 | 0 |
| chord head boxed twice (Horn bar 8), red bar | 4 | 0 |
| missing heads shift the voice (Bsn 12, blue, unread spot) | 2 | 0 |
| next bar's heads filed in this bar at the 6/8 change (Violin bar 8) | 2 | 0 |
| extra heads / duplicate head / tremolo, inside red bars | 0 | 5 |
| UNMARKED: an extra middle head in a hollow chord | 0 | 3 (Fl 50, Fl 53, Bsn 73) |
The 20 one-stream notes have four different upstream causes (two voices' heads fused on one chord; heads never read; a second
voice's whole-bar rest; chord heads on two stems that EXPORT refuses to split).

## Tried and dropped (do not rebuild)
Letting EXPORT split a chord whose heads stand on two stems across the record's two voices: 46 chords split on two Brahms pages,
15 right->wrong and 5 unwritten->wrong on Sean's bars. The export's refusal protects those bars.

## Who checked
Red-bar membership: from the written file, all 52. On the print, the lane's look: 8 cases (Horn bar 8, Bsn 11 rest box over blank
paper, both Violin bar 8 heads, Fl 9, Fl 50, Fl 53, Bsn 73). 44 NOT checked on the print. `b-horn8-chordC3.png` is unreliable.

## What follows
2.485: the yardstick says what Sean can SEE (a wrong note in a red bar is marked, not hidden) and times hidden notes and `<forward>`.
Not opened: "two-voice bars written as one stream" (7 bars, 21 notes; a red-bar lane, four sub-causes to sort first); the extra middle
head in a hollow chord (3 cases, under the size rule).
