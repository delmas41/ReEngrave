# 2.754: a head with white inside is measured as a half note

STAGED GATHER only (`annotate/far_head_reader.py`, `staged/gather.py`). Switch
`OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE`, built OFF. Sean
2026-12-31: *"Half note fix build is a go."*

## Cause

The far-head reader found the whole head in its own ink, then judged it by
the height limit for a BLACK head, because the detector had named a half note
black. The ink was "too tall for one head", so the reader silently started the
ledger count from the box.

## Process lesson

A silent fall-back hid a correct ink reading. Where a reader gives up on the
ink, the row has to say so (rule 4.2). The class name of a box is a box fact;
it chose an ink size limit, and nothing showed that it had.

## Ink or box, per value

| value | read from |
|---|---|
| which head is looked at, and that it is beyond the staff | box |
| "the box calls it black" (when the question is asked at all) | box (detector class) |
| where the head's ink starts and stops, its height | ink, grown from the box (`lg.head_ink_box`) |
| the column the ledger lines are looked for in | box (unchanged, Probe EK) |
| the page's half-note head height | ink (the page's own hollow heads) |
| white inside | ink (`head_interior_white`, share of the middle rows) |
| ledger lines and the place counted | ink (lines and head), from the box's column |
| note value (half, quarter) | NOT changed: still the detector class |

The last row matters: the switch changes only the height limit the ink is
judged by. It does not rename the head or change any duration.

## Real read, GATHER to EXPORT (2026-12-31, measured)

Litolff imslp575951, `--pages 4-5` and `--pages 6-7`, switch unset against ON,
each arm its own gather. Reads and records:
`library/_manager-reads-1231/l2754/`. Scripts: `scripts/read.sh`,
`scripts/run1.sh`, `scripts/cmp2.py` (record against record), `scripts/far.py`.

Exported file, by plate (file bars in brackets):

- p4: one tie, Bassoon upper E4 [bars 22-23], guessed (blue) becomes plain. No
  note changes. No truth for this page; the print shows the two half notes
  tied (our own look, not Sean's).
- p5: Horn 169 [bar 57] B3 becomes C4 (his answer), and the tie into it is
  written; its first note goes plain.
- p6: no change.
- p7: Violin II 224 [bar 54] B3 becomes A3 (his answer).

`bar_truth compare --plate litolff-fullsize`: p5 pitch wrong->right 1, tie
wrong->right 1; p7 pitch wrong->right 1 (it was plain and unmarked); right->wrong
0, unwritten->wrong 0 in every kind. Pages 4 and 6 have no truth.

Why the Bassoon tie moved although its pitches did not: that E4 is also a half
note the box calls black. Its place is the same, but it is now counted from its
ink, so the rule that reads a far tie by each note's own ledger lines no longer
refuses it.

Unset against clean origin/main (pages 4-5, a second gather by main's own
code): exported MusicXML and coverage file byte-identical; every verdict the
same. The record differs only in the new row detail on 29 far-head rows (and
timing fields). The `ink_fell_back_to_box` filing therefore does not change the
exported file. Not run against main: pages 6-7.

The boxes already ruled "not a note" (`glyph/5/1/0/11/7` B5->A5,
`glyph/7/0/6/18/2` G3->A3, `glyph/7/0/7/16/17` C3->D3): none is written in
either file, so nothing is invented. A fourth box changes on p4
(`glyph/4/0/5/15/4`, B3->C4), on a staff held out of the file; the twin rows
re-owned from these boxes are unwritten in both files too.

Fired on 6 far heads on pages 4-5 and 8 on pages 6-7. Of the heads whose ink
was "too tall", 15 of 21 (pages 4-5) and 36 of 44 (pages 6-7) still fall back
to the box, and the row now says so. Those are not this switch's business.

`staged.check`: exit 1 and open=255 on clean origin/main and on this branch;
the only difference is the test-file count (975, 976).
