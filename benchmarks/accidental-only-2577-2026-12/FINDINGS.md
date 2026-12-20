# 2.577: a note wrong only by its accidental (trace; STOPPED PART-WAY 2026-12-17 when the disk filled)
`origin/lane-2.577` 4846d9e5b: `scripts/extract.py` (per head on one page of a saved record: pitch, final accidental
verdict, staff key, barline room, the owner's truth join). Filed by the manager from the lane's text (Sonnet).

## Cause and process lesson
The 21 are THE SAME 21 that 2.559 traced on 2026-12-16
(`benchmarks/accidental-boxed-and-bound-2559-2026-12/FINDINGS.md`), confirmed item by item, not assumed: the night
files and the saved page records score 13 / 5 / 3 (Litolff p3, p2, Brahms p1) and differ on 3 of 4,321 items, none of
them among the 21. MANAGER'S SLIP: the lane was opened from the night ranking without reading the newest lane on the
symbol. A count that is the same on two files is one count, not two.

## What 2.559 already has
12 never boxed (5 broken flats, 3 naturals under a wide head box, 2 signs under a word, 2 naturals refused by shape
limits); 4 boxed and bound as the wrong kind (all already blue); 5 not a sign before their note (Bassoons 53-55 tied
from the previous bar, Cello & Bass 18, Brahms Bassoon 12 possibly a slip in his truth). Boxed and never bound: 0.

## What this lane added
- The right key is carried on every one of the 21 staves; 2.556 changes none of them.
- First loss: GATHER (sign never boxed) 12; ADJUDICATE / EVALUATE (boxed, wrong kind) 4; not a sign 5.
- Room between the barline and a bar's first head, Litolff, heads that need a sign: under one space 2 of 8 read right;
  1.0-1.5 spaces 20 of 25. Small sample; the other rows do not separate.
- Unfinished lead: every sign the readers reached among the 16 stands 0.45 of a space or less from its head; the same
  gap on signs read right was not measured before the disk filled.

## Not done
Groups with both sides counted; a mechanism with file:line; reach; print sheets (2.559's 19 crops are on
`origin/lane-2.559`, `out/print/2559/`).

## The gap measure, finished 2026-12-17 (`origin/lane-2.577` aff5b8b84; `scripts/gap.py`, `run.py`, `sheet.py`)
"A SIGN PRESSED AGAINST ITS HEAD" IS NOT THE LIKENESS: ordinary engraving. Sign-to-head gap, edge to edge in the
note's own rows, staff and ledger lines removed, in staff spaces:
| group | n | median | at 0.45 or less |
|---|---|---|---|
| the 16 lost or wrong-kind signs | 16 | 0.19 | 16 of 16 |
| signs read and written right, the three pages | 124 | 0.19 | 116 of 124 |
Litolff only: lost median 0.22 (14 of 14 at 0.45 or less); right median 0.29 (34 of 42). Slightly closer, few, ranges
overlap. Joined ink does not separate them either: of the 12 never boxed, 1 runs into the head and 3 stand against the
barline; of the right ones 9 of 155 run into the head and 18 of 124 stand against the barline. Caveats: 1-bit scan,
one pixel is 0.06 of a space; a column measure, not a per-sign cut; several broken flats could not be resolved by eye
(Violas 54, 55; Clarinets 56). Not measured: the under-a-word case on the right signs.
Sheet of the 16, print only: `out/print/2577-accidental-only/sheet-16.png` + KEY.txt on the branch (saved, not sent;
the key is cut short on a few staves).
WHAT STANDS: 2.559's split -- 5 broken flats, 3 naturals under a wide head box, 2 signs under a word, 2 naturals
refused by shape limits, 4 wrong kind (blue), 5 not a sign. No single likeness; no lane opened.
