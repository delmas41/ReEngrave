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
