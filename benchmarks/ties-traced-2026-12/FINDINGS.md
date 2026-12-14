# 2.491 — ties traced case by case. STOPPED AFTER THE TRACE (10 minutes; nothing built). The hidden tie errors are NOTE errors.

Manager-written from the lane report of 2026-12-14. Branch `lane-2.491` 868f3271d (`cases.tsv`, one row per case, and the two
scripts that made the table; no code under `tools/`). Scored on the 12-13 night export with the fixed scorer (2.485); the lane
reproduced the manager's sizes exactly (Litolff p2 + p3 ties wrong 24, 18 hidden; not written 37, 22 hidden; right 81).

## Cause, and the lesson
Of the 40 hidden tie errors on Litolff p2 + p3, 32 are a NOTE wrong or missing: the scorer marks a tie "not written" only when the
note it starts from is not written at its pitch (all 22), and 10 of the 18 "wrong" ones end on a note that is wrong or missing.
30 of the 32 sit in tied wind two-note chords (p2 bars 44-48, p3 bars 49-55), mostly chords above the staff on ledger lines or two
notes a step apart: chord note one step off 17, chord member missing 13, accidental wrong 2.
**Lesson: before an arc lane is sized, check both of the tie's notes in the scorer's own items. Ten minutes; it would have sized
ties before 2.470, 2.473 and 2.474 were opened.**

## Step 0
| first loss | Litolff, of 40 | Brahms p1, of 6 |
|---|---|---|
| start note not written at its pitch (the note's lane) | 22 | - |
| end note not written at its pitch (the note's lane) | 10 | - |
| THE TIE'S OWN | 8 | 6 |
| - across a line break | 2 (the next line's arc piece never read) | 5 (3 piece never read, 1 piece filed on the staff above, 1 join refused at export) |
| - arc never read, or read in two unjoined pieces | 3 (Flutes 46 C6; Bassoons 46 Eb3; Horns 62 G4, arc touches the "sf") | - |
| - arc end refused near its note | 3 (Bassoons 45 C3 by 0.03 space; Flutes 50 D6 stops at the barline; Horns 44 C5) | 1 (Violin 16) |
| tied to the wrong pair / written where none is printed / the scorer | 0 / 0 / 0 | 0 / 0 / 0 |

What the other lanes' flags turn right, of the 40 (their saved OFF/ON reads, fixed scorer): 2.473 0; 2.474 1 (Bassoons 45 C3);
2.469 chord heads 4 (Oboes 45 Eb5 and G5, Flutes 54 C6, Trumpets 52 C5) -- when the note is fixed its tie comes with it.

## Manager's added check (slurs, same night files, 2.485 round 2)
Slur errors hidden: Litolff unread 26 + wrong 15, Brahms unread 6 + wrong 15. The "wrong" ones are slurs WRITTEN where Sean has none
(e.g. Litolff Flutes bars 48-49 -- the same tied wind chords: an arc over two notes written at different pitches is written a
slur). So a slur lane is NOT opened until the chord notes are right. Not traced.

## Not done
Why each chord note is one step off (2.486 / 2.469's ground; asked of 2.486). One oddity: p3 bar 49, the first bar of its line --
the Clarinets chord and the Bassoon D3 are both written one step high. The scorer checks a tie only on its start note.
CHECKED on the print by the lane's look: 14 cases across all the Litolff causes (every tie is printed). Not by Sean.
