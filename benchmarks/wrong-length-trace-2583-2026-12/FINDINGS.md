# 2.583: notes and rests written with the wrong length (trace; no build)
`origin/lane-2.583` af1eafc01: scripts in this directory on the branch; five print sheets + KEY.txt in
`out/print/2583-wrong-length/` (saved, not sent). Filed by the manager from the lane's text (Sonnet, 2026-12-17). The
lane's numbers; several group memberships are by its own reading, not traced one by one (it says which).

## Cause and lesson
BRAHMS p1 FLUTES 9, THE SECOND Ab6: ITS FLAG IS CUT OFF BY THE BAR'S CROP (GATHER). The crop reaches 6 staff spaces
above the top line (`PAD_MAX_STAFF_LINES = 6`, `tools/omr/measure_extractor.py:66`, applied ~2171): top edge page y
399. The stem rises to y 347 (the STAGED reach reader's tip); the flag spans y 372-435. About 27 px of the flag and the
stem's top lie above the crop. No flag box; the stem in the crop is a 1.6-space piece marked cut at the top
(`cut: "t"`, the 2.260a marker, `rhythm.py:3584`), and nothing turns that marker into "cannot tell".
`_tips_from_strokes` (`rhythm.py:4129ff`) skips vertical strokes, the flag's tail inside the crop reads as vertical,
the tip comes out clean, and the value is DECIDED a quarter (`head_and_marks`). `CUT_TIP` (`beam_strokes.py:1280`)
would make a cut stem say "cannot tell"; it is False (2.318 round 4: "no judged note needs it"). Not executed: the
tip-reader step is read from the stroke rows and the code.
Lesson: of the 78 "length" items on his pages only a handful are length-reading failures; most are notes or rests
slid, lengths held open, or heads never read. One bucket ("rest or value") hid that.

## The 78 (Brahms p1 31 on the two-lines arm; Litolff pp 2-3 47), by what the ink shows
| group | items | first loss | owner |
|---|---|---|---|
| 1. Flag past the crop | Brahms 2 (Ab6 + the B5 hanging on it) | stem tip 1.9 spaces outside the crop | none |
| 2. Length held open: beams | Brahms 5, Litolff 4 | `beams_ambiguous`, note left out | 2.568 |
| 3. Length held open: two flag boxes of different class on one stem | Brahms 2 (+4 hung rests), Litolff 1 | `flags_disagree` | 2.568 |
| 4. Length held open: other | Litolff 3 | `flag_ink_unread`, `dot_seen_beside`, `head_fill` | 2.568 |
| 5. Dot or fill wrong | Brahms 2 (Horn 8, Horn 22), Litolff 4 | dotted half as a half; pairs 3 for 2, 2 for 1 | none (opposite errors: not one rule) |
| 6. Rest at a bar's start missing, the next note slid early | about 22 (Litolff rests 11 + slid notes ~11; Brahms rests ~11 incl. hung) | rest unread or written as the next note's chord | 2.561, 2.566 |
| 7. Two players | Brahms about 7 (Clarinet 10, Bassoon 13, Horn 8) | head right, slot wrong | 2.572 |
| 8. Head refused or never boxed | Brahms 2, Litolff about 15 | not a length problem | 2.570, 2.571, 2.578, 2.575 |
No 12-15 / 12-16 answer overrules a length or rest entry.

## Other side, group 1 (far heads whose stem leaves the crop)
Brahms p1: 8 real heads; written right 6; wrong 1 (the Ab6); 1 unmatched whole note. Litolff: 9, 1 right, the rest
unmatched half notes. On the three pages only the Ab6 is a flagged note whose flag the crop takes. Of 128 Brahms notes
matched to his answers with the stem tip inside the crop, 118 are right.

## Reach
Group 1: where the reach reader's tip lies outside the crop, the tip is not "clean" (narrow, or read the flag from the
page at the real tip): 1 value + the hung B5 and extras (about 3 items on Brahms p1), 0 right->wrong here. Movement
size not counted. Groups 2-4 (about 15) wait on 2.568 (blocked by Flute 12 -> 2.581). Group 6 is the largest and is a
beat slide, 2.561's ground.

## Not looked at
Per-item crops for most Litolff cells; a real run of the tip reader; Viola 11 Ab3, Flute 11 Ab5, Litolff Bassoons 50.
