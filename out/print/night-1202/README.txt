Question for every tile: What is the mark inside each orange box? (a note and its value, part of another mark, or nothing)
The orange box is the notehead reader's own box for that mark (from the night's exported-file listing); nothing else is drawn.
Each tile is one staff: left strip = the staff's start (clef, key) when far from the mark, a white gap, then the bars around the mark.
Sheets: litolff_changes_24.png, brahms_changes_24.png (24 tiles each, 4 across, random order, gained and lost mixed, blind).
Hidden keys: litolff_changes_24.key.json, brahms_changes_24.key.json (tile -> page, system, staff, bar, box, GAINED/LOST, what was written).
Changes: notes written on 11-30 night and not 12-02 night (LOST) vs written 12-02 and not 11-30 (GAINED); lane_report.diff_arms, place-matched.
Drawn from: Litolff 29 LOST / 19 GAINED, 12 each; Brahms 43 LOST / 94 GAINED, 12 each. Random seed 1202 (shuffle, first 12 placeable).
Skipped for no placeable box: Litolff 1 (a lost note the listing holds with no box/page), Brahms 0; 4 of Litolff's 48 changed notes have no box at all.
