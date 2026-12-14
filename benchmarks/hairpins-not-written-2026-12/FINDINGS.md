# 2.483 — a printed hairpin is written. BUILT; 10 of the 33 on Sean's Brahms page now right; nothing else moves. LANDS ON.

Manager-written from the lane reports of 2026-12-13/14. Branch `lane-2.483` 3746f757d. Flag `OMR_HAIRPIN_STRAIGHT_ARMS`
(`tools/omr/hairpin_detection.py` +22, `staged/hairpin_reach.py` +10, one call in `gather.py`); a test with three real-pixel
fixtures (a clean cresc, a slur-glued cresc, an accent that must stay refused).

## Cause, and the lesson
The 33 hairpins not written on Brahms p1 are not one cause. The largest: 10 clean short wedges refused only on the raw
straightness number -- a ragged tip or mouth; the arms are straight to 0.013-0.022 sp once the worst 15% of columns are set
aside. Rule: a hairpin's two arms are straight; a speck of ink at the tip or mouth does not make them bent. Never an accent (the
existing 3-space floor: a first cut at 1.6 sp added 8 accents and 3 letters of "dim."; the floor removed all 11).
The other 23: glued to a slur 4; tip at a barline, a letter or a beam 5; read and `tip_unbound` 5 (three on a head ADJUDICATE
left unusable); bound and not written because the anchor note is not written 4; `inside_a_word` 2; Sean's truth counting one
barline-crossing hairpin in both bars 3 (a question owed to him); a clean wedge refused as isolated 1.
**Lesson (the read, not the wedge): two identical flag-off reads of this page disagreed by 45 pitches because the Surya OCR
timed out under machine load -- labels lost, the document key check skipped. An arm whose log holds "worker silent for" is
re-run, never compared (DECISIONS 2026-12-14).**

## The clean read (Brahms p0-p1, both arms 0 timeout lines; the fresh OFF matches the earlier clean OFF on every total)
Sean's p1 bars, OFF -> ON: hairpin right 46 -> 56, unwritten 33 -> 23; 10 unwritten -> right (Flute 11 cresc + dim, Bassoon 12
cresc + dim, Violin 11, Violin 15 x2, Violin 16 cresc + dim, Viola 16); 0 right -> wrong, 0 right -> gone; 69 unchanged (the 11
existing finds that shifted 1 px kept their bindings). Pitch, tie, slur, dynamic, value, rest: identical in both arms.
Judged right -> wrong 0 of 249. The earlier "8 Flute pitches right -> wrong" was read noise.
The lane's own first target ("at least 15 of 33") cannot be met by one cause of 10: reach, not harm.
Not checked: added hairpins on the other frozen pages by a read -- the replay found 0 adds there (at a LOWER accent floor than
the one now in the code, so no more can be added now).
