# 2.575 -- TRACE: a far note's ledger lines "unread" (STAGED GATHER + ADJUDICATE). No build.

Filed by the manager from the lane's report (Sonnet, 2026-12-17). `origin/lane-2.575` 297381c46 (scripts, the per-head
table `far_table.json`, `groups.txt`, `reach.txt`, `size.txt`; print sheets `out/print/2575-far-heads/`, not sent).
The raster ledger counter and the pairing of his notes to written heads are the LANE'S OWN and unvalidated.

## Cause and process lesson
The mechanism the brief named (ADJUDICATE's ladder counts only the detector's `ledgerLine` boxes) is real but small:
it refuses 2 real heads on his pages. It is NOT what makes the blue far-head guesses. Those come from GATHER's own
ledger reader abstaining -- and on his pages all 8 such guesses are right.
LESSON (manager's slip, second today): 2.573's one-bar finding was carried to 180 + 37 notes without a count; the
count on his 305 far notes came first here and resized the question.

## Groups (his 305 far notes, Litolff pp 2-3 and Brahms p1)
- Written, ledgers read right: Litolff 142, Brahms 104 (boxed fewer than printed 51 / 39; equal 50 / 62; more 41 / 3).
  GATHER's reader counts the printed ledgers off the raster whatever the detector boxed.
- Written as a blue guess (`far_head_ledger_unread`): 8, all Litolff, all RIGHT by box centre; printed lines equal
  the lines his pitch needs in all 8.
- Written WRONG: 12. Accidental only (position right): Litolff Clarinets 18 C#4, 21 C#4; Brahms Violin 9 B3 as Bb3.
  ONE LEDGER STEP OFF with a decided position: Litolff Flutes 18, 45, 48, 51, 53, 54, Clarinets 18 A3, Violin II 32.
  Brahms Bassoon 12: not a ledger case (clef unresolved).
- Not written: 39 by his truth (Litolff 25, Brahms 14); 16 + 9 not located (chord mates unwritten too); the others
  have a box and a kept verdict and are lost downstream (untraced). Two real heads refused
  `stem_end_ink_unladdered`: Litolff p2 Flutes 44 Eb6 (three lines printed) and Viola 48 D3 (one).
- Everything else, 10: heads not at the row his pitch names (clef change or repeated pitch).

## Mechanisms
A. GATHER ledger reader abstains when its gap-regularity test fails: `count_ledgers_between`,
   `tools/omr/annotate/ledger_grid.py:3948` (gaps accepted 0.7-1.5 sp, constants :3378-3379); `no_line_at_the_note_box`
   from `find_note_line` :3670; then `Q.NOTEHEAD_POSITION` abstained (`position.py:39`) -> `far_head_ledger_unread`
   (`head_extent.py:232`, `ownership.py:2470`). Litolff pp 1-3: 190 observed, 190 abstained (56 are not heads).
B. ADJUDICATE `_unladdered` (`notehead_precision.py:3220`, fires :4465) counts only `ledgerLine` boxes in the cell.

## Reach of counting printed ledger ink (the lane's probe)
Where the reader abstained: right 8 of 8 (would turn 8 blue plain; changes no pitch). Not written: right for 10 of 12
located heads, both refused heads included. Applied where the reader DID read: worse than today (breaks 7 right, fixes
2 of the 8 one-step-off). So a printed-ink count belongs only where the reader abstains. The 8 one-step-off heads are
a different question: is the head ON the last ledger line or in the space BEYOND it.

## Movement sizes (from the 20261216-night written files; no right/wrong claim)
Blue `far_head_ledger_unread`: Litolff 180 (Flute 80, Violin 24, Oboe 17, Trumpet 15, Bassoon 13, Viola 9, Clarinet 8,
Horn 5, Cello 5, Contrabass 4; p4 22, p12 21, p16 16, p31 15); Brahms 37 (Flute 15, Violin 5, Cello 5, Horn 3).
`stem_end_ink_unladdered` refused: Litolff 22, Brahms 16.

## Prior work
3.4g-3 (`Q.LEDGER_INK_UNDER`) is a witness for abstaining on a rung, not fed to the gap fit or `_unladdered`; 2.216
decides the owner only; 2.224 introduced `stem_end_ink_unladdered`; 2.444 finds heads, not ledger counts.

## Not done
The on-the-rung against beyond-the-rung decision behind the 8; why about 25 unwritten far heads are lost downstream;
Brahms Bassoon 12's clef; `docs/ink-rules.md`.
