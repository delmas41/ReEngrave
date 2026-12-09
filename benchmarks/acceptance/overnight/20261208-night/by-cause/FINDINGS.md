# Overnight 20261208-night: the lost notes and words, by cause (STAGED)

The compare of 20261208-night against 20261202-night is in `../README.txt`:

| | notes | exported words |
|---|---|---|
| Litolff | +25 -65 | -61 |
| Brahms | +12 -16 | -36 |

Sean's judged answers went right->wrong 0 times on both plates.

Two questions here:
- Which of the lost notes were real notes?
- Which switch, landed ON between 12-02 and 12-08, lost each one?

## Method
1. `changes.py` and `classify.py` sorted every lost or gained note into four kinds:
   - MOVE: the same ink under a new id.
   - COPY: a P12 copy on a doubled staff.
   - REPLACED.
   - GONE.

   The crops are in `out/print/overnight-20261208-bycause/`. They were looked at by the manager and the agent, not by Sean.
2. `arms.py litolff` re-ran ADJUDICATE `--through infer` on the 20261208-night gather in three arm types:
   - `on`: every switch ON.
   - `all`: every switch OFF.
   - One arm for each of 10 switches, with that switch alone OFF.

   A gone note that comes back in exactly one single-switch-OFF arm is that switch's loss. Notes are matched by glyph id, or else by the same page and a centre within 8 px.
3. Control:
   - All 43 GONE/REPLACED notes are absent in `on`, so it reproduces the overnight.
   - 40 of the 43 come back in `all`.
   - The 3 that do not are the same ink read again as a different note, so they are not switch losses.

## Litolff: 43 notes gone, by switch
Each one came back with exactly one switch OFF.

| switch | gone | what the print shows |
|---|---|---|
| `OMR_INK_GATE_MORE_DECIDERS` | 24 | About 17 are rests the old file wrote as notes, and 4 are the hook of an `f`; both are correct removals. 3 are REAL losses: p5 bar 5/0/8/13, heads 4, 7 and 14 (`ABSENT`, or not a note mark). |
| `OMR_BEAM_PIECE_IS_NOT_A_HEAD` | 10 | Beam pieces the old file wrote as notes; correct removals. |
| `OMR_WHITE_INSIDE_THE_HEAD` | 4 | REAL loss: the p13 chord 13/1/0/0 (heads 6, 14, 16, 19). |
| `OMR_INK_GATE_NAMED_INK` | 1 | REAL loss: p7 7/0/3/5/0, the note after "più f". Fixed by 2.401 r2 (`OMR_WORD_GIVES_UP_A_HEAD_BY_INK`). |
| `OMR_STEM_GROUP_BY_INK` | 1 | REAL loss: p7 7/0/7/4/4 (beams ambiguous / two stems). |
| none (not back in `all` either) | 3 | 6/0/0/9/1, 6/1/1/9/7, 8/0/8/7/0: the same ink, read differently. |

Of the 65 lost Litolff notes:
- 14 MOVE and 8 COPY are not losses.
- About 33 are correct removals.
- 6 are real losses, owned by four switches. One of them, p7 "più", is fixed.

Still open:
- p5 5/0/8/13 (ink gate, more deciders).
- The p13 chord (white inside the head).
- p7 7/0/7/4/4 (stems grouped by ink).

## Brahms
16 notes lost. These were looked at on crops only; no arms were run. 3 are real losses:
- p1 1/0/6/0/15: a dynamicF box with no f ink took the head. This is a new cause and is not built.
- p3 3/0/10/4/3.
- p5 5/0/2/7/1.

## Words
Litolff lost 61 exported words and Brahms 36. All but 3 are the file's own annotations ("unread note" and the like), which went with the bars they marked. The 3 real words lost are "Cresc." on Brahms p18.

## Lesson
A switch landed because its touched pages agree can still lose a few real notes elsewhere in the movement. On a saved gather, one arm per switch, with that switch alone OFF, names the owner in about 25 min per arm, with no new gather.

Fold this sort into the overnight compare (ROADMAP START HERE, 12-08), so that each re-gather reports real losses by switch, not counts.

Each arm writes a 2.6 GB mini-record. Delete it once its `symbols.json` exists: on 12-08, ten of them took free disk down to 25 GB.
