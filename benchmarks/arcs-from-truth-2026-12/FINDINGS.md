# 2.470 — which printed ties and slurs are really missing or wrong, from Sean's bar truth, and where each is first lost (STAGED, read-only)

Manager-written from the lane report of 2026-12-13 (the lane's hand-back tool failed; its report came as plain text). Branch `lane-2.470`
8c5f39638; scripts beside this file. Truth = Sean's answered bars (Litolff p2, p3; Brahms p1) and his Brahms p0 labels. The grouping is the
lane's (OURS), by fixed rules plus its look at every tile on the print; no tiles went to Sean. The manager looked at Litolff `sheet01.png`:
tiles 4, 6, 8, 9, 11, 12 plainly show two-note chords with one tie above and one below.

## Cause and lesson
- The binder attaches ONE arc at each end of each chord. A two-note chord printed with two ties, one above and one below, loses the second:
  refused (`step_conflict`, `step_between`, `end_unbound`) or bound across the two pitches and written as a slur. The top Litolff loss.
- On Brahms the top losses are arc ends refused beside their note in crowded two-player bars, and arcs across system breaks.
- The largest group of all is not an arc fault: about 67 arcs wait on a NOTE that is not written.
- **Lesson:** lanes 2.421-2.429 sized their work by refusal reason on the record; most of that bucket never reaches the file. The chord's
  second tie, which no refusal reason names, does. Count against Sean's truth in the exported file, by place, before sizing a bucket.

## Population (per note: stricter than the official scorer's per-chord tie count)
| plate | ties | slurs |
|---|---|---|
| Litolff p2 | 71: 44 right, 14 missing, 13 wait on a note | 8: 5 right, 2 wrong end, 1 missing, 1 extra |
| Litolff p3 | 71: 39 right, 13 missing, 19 wait | 47: 33 right, 14 missing, 8 extra |
| Brahms p1 | 120: 88 right, 11 missing, 21 wait, 4 extra | 78: 50 right, 7 wrong end, 17 missing, 4 wait, 7 extra |
| Brahms p0 (Sean's labels, 2.311 judge) | 44: 37 right, 7 unread | 42: 33 right, 6 unread, 3 wrong |

## First-loss groups
1. **A chord's second tie, lost or written as a slur** (ADJUDICATE `page_arc_binding`): about 20. Litolff p2 7; p3 4 plus 6 extras written
   as slurs; Brahms p1 1; p0 2. Checked: 17 by the lane's look, the 2 Brahms p0 cases are Sean's labels. Prior: 2.425 sized stacked arcs
   only at system breaks (2); 2.460 handled equal steps.
2. **An end refused beside its note** (`end_far_beyond_head`, `two_columns_at_end`, `unread_ink_at_end`, `continues_in_another_curve`): about
   28. Litolff p3 5; Brahms p1 17 (five in Flute bars 11-12, two players); Brahms p0 6 (3 missing + 3 slurs the old box path ends on the
   wrong note). NOT CHECKED. Prior: 2.424 and 2.429 built OFF, file byte-identical -- measured on Litolff pages the box path already wrote;
   2.338, 2.358 earlier.
3. **Across a system or page break:** about 22. Litolff p2 5, p3 2, Brahms p1 11, p0 4. The residue after 2.422 (ON); mostly zero or one
   edge piece was read. Partly checked by the lane's look.
4. **A slur between stepping notes refused** (`step_between` / `step_conflict`): 9 (Litolff p3 8, Brahms p1 1). Named and left.
5. Small, left: one of two slurs on a chord pair dropped at EXPORT 3; no page run and no detector box 6; Litolff p2 Violin I bars 38, 42 (a
   two-eighth slur ending on the third note) 2; Brahms p1 Bassoon bars 11, 13 (ties on the wrong pair) 3; extras not traced 11.

**Waiting on an unwritten note (counted apart): about 67** -- Litolff p2 15, p3 24, Brahms p1 26, Brahms p0 2 (P191, P192). Example: Violin
I bar 27 F4 never boxed (2.461 ground). Why each note is missing was NOT traced.

## Side measures
(a) The guards that still read an arc's side (`head_on_the_arcs_far_side`, `nearer_note_on_another_staff`, `owner_far_side` from
`far_side_ends`). Litolff: 4 runs, none over a truth arc on their own staff; 3 over a truth arc on another staff, 2 of them moved there and
written (looks right). Brahms: 11 runs, 3 over a truth arc on their own staff (1 tie missing; 1 tie right in the file anyway; the Violin 2
bar 8 slur missing). Cost of the guards: at most 3 truth arcs. On Brahms p0 only the lost arcs were traced.
(b) Litolff p13 `glyph/13/1/3/2/5` (judged, unwritten -> wrong on the 12-13 night): 12-10 refused `arc_ends_unread`; 12-12 2.444
`OMR_CHORD_HEAD_RINGS` (388f14c3d) read a new head `glyph/13/1/3/3/6` at the tie's right end (confidence 0.05, E3); 12-13 the old box path
saw the two ends 0.745 sp apart in height and decided "slur". The lane's look: the chord is a second and the new head looks real; the
fault is the height comparison. Not checked by Sean.

## Top builds
1. "Each note of a chord carries its own tie: two notes, two ties, one above and one below. Never one tie for both, never a tie joining two
   pitches." ADJUDICATE `page_arc_binding`, binding each HEAD rather than each chord. About 20 real on four pages. A whole-movement count
   needs: chords with arc runs on both sides whose two ends are both chords.
2. "An arc ends at the note its ink reaches, even in a crowded two-player bar; never at a note past its tip." ADJUDICATE. About 28, 17 on
   Brahms p1. Needs Brahms pages, not the Litolff pages 2.424 / 2.429 used.
3. Arcs across a break: about 22; GATHER, the edge pieces go unread. Before any build, a look at which piece goes unread.

Contact sheets (one staff, a thin box at the end notes, nothing of ours drawn; `key.json` in each folder), in the lane's worktree
`agent-ac5cb2fbeee5af300/out/print/`: `2470-litolff-arcs/sheet01..05.png` (53 tiles) + `p13-tile18-region.png`; `2470-brahms-arcs/sheet01..06.png` (62).

## Not done
Why each waiting note is missing; tiles to Sean; the 11 untraced extras; side measure (a) on the Brahms p0 arcs that are right.
