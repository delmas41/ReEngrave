# 2.600 -- a printed rest is written: the rests lost on Sean's six new Litolff pages (2026-12-18)

## The manager's pre-check (OURS; from his bar truth and the saved read of main e05e3d7a6; nothing checked on the print)
On Litolff pp 2, 4, 6, 8, 9, 10, of the rests that hang on no earlier loss 1,065 are right and 58 lost
(`data/lost_rests_main_e05e3d7a6.json`, one row each with its place and his bar). Sorted by HIS bar they are three
shapes of about equal size, not one:

| shape (his bar) | lost (right elsewhere) | in the saved read | seen | where |
|---|---|---|---|---|
| the other player's whole-bar rest in a two-voice bar (`C6/2 || R`) | 19 (49) | no rest read 18 | hidden 13, red 5 | Oboe 11, Flute 7; pp 4, 6, 8, 9 |
| a quarter rest after a note (`Eb5+Bb5/4 r/4`) | 20 (362) | no rest read 11, a rest written in the bar 9 | red 18 | Oboe 7, Bassoon 4; pp 6, 10, 4 |
| an eighth rest before notes (`r/8 E5/8*3`) | 18 (110) | no rest read 11, a rest written in the bar 6, read and not written 1 | red 14 | spread; pp 6, 2 |
| a lone whole rest | 1 | no rest read | red | Trumpets 46 |

40 of the 58 have NO rest read at their bar; 37 stand in a bar already marked red, 17 are hidden. In 32 bars the rest
is the bar's only wrong note, rest or length. 42 of the 58 stand on the bar's first beat.

Earlier work on the same ground: 2.561 (23 printed rests lost at five steps), 2.585 (built OFF, held: a rest-sized
piece read alone before the join; and its follow-up -- 7 of 10 bar-start rests TOUCH another mark and are never a
candidate), 2.531 (landed ON: a block above a line is a half rest, below a line a whole rest), 2.567 (a rest stands
free), 2.598 (a rest's knob is never a dot). Page facts: a whole rest means the bar; two silent voices share one
whole rest; in a two-voice bar a rest moves to another line and keeps its kind; a single note in a two-voice bar is
unison and no rest is written for the other player unless one is printed.

## Round 1 (2026-12-17/18; Opus; `origin/lane-2.600` ff0d956a3; switch `OMR_OTHER_PLAYERS_WHOLE_REST`, default OFF; the lane's numbers, filed by the manager, who checked the branch, the switch default and the lane's 12 tests)
**Cause.** In a bar where one player plays and the other rests, the resting player's whole rest is printed hanging
from the middle, 2nd or bottom line. The whole-rest search (`gather_empty_bar_rest_search`) looks only under the 4th
line, where the rest stands when one player has the bar, and the detector drew no box on 18 of the 19 lost ones. The
49 right ones are the same block with a rest or notehead box on it.

**Process lesson.** The manager's three shapes were sorted from HIS TRUTH, not from the ink: 7 of the "quarter rest"
and "eighth rest" losses are this same block (the bar's `|| R`). The right cut came from counting page strokes
against both truths.

**Proof of reach (CLAUDE.md section 6).** (1) One ink situation -- a filled block at least as wide as a whole rest,
hanging under the middle, 2nd or bottom line, no other stroke touching it -- counted on page strokes: Litolff pp 2,
4, 6, 8, 9, 10: 26 lost, 64 right, 1 where his bar has none (p6 system 1 staff 1 bar 9; the print shows a block
there -- a possible slip in the truth, tile asked for). Brahms pp 1, 4: 0 lost, 6 right. (2) The rule is Sean's
(2026-12-15, scope general): *"If it's below a line, then it's a whole."* Never: a block sitting on a line; a hollow
block; one narrower than a whole rest; one another stroke touches; one a head or rest box already reads or a page
claim names; two such blocks in a bar; a second rest on a block already written. (3) Dry run outside the pipeline:
reads 21, all lost rests; changes 0 right; reads 0 where his bar has none. The 5 not read sit under a notehead box or
a page head claim.

**Built** (STAGED ADJUDICATE + EXPORT): `rest_search._other_players_whole_rest` (reason
`other_players_whole_rest_hangs_from_a_lower_line`), `export._place_other_players_whole_rest` (written blue, in its
own voice), and a take-back in `_size_rest_alone_in_its_voice` where the playing line does not fill the bar alone
(p6 bar 153: a misread head; the first build pushed his notes two beats late). Line, side, width, height, fill and
bar: ink. "Already read by a head or rest box": box, used only to say another reader owns the ink. Fill floor 0.8 is
the lane's (his whole rests fill 0.82-0.98, hollow heads 0.28-0.52).

**Measured** (single pages, each re-adjudicated from the 20261213-night gather, `bar_truth compare`): rests
unwritten->right, all blue: Litolff p4 +7, p6 +6, p8 +2, p9 +2 (17 written; 4 taken back: 6/0/0/8, 6/0/1/8,
8/0/0/5, 9/1/1/6). Right->wrong 0, unwritten->wrong 0, judged right->wrong 0 on those four. Red bars unchanged.
Litolff p2, p10 and Brahms p1, p4 byte-identical.

**Not clean yet (the manager's check):** `staged.check` on the branch prints `staged.wiring status=broken` (main:
ok, same count 246). Sent back for that, for the full page sample by `lane_report --from adjudicate`, and for a sheet
of the 6 Mozart blocks the rule would read (third publisher; no truth there).

**Leftovers, back to the ledger (2.601), not another round:** 5 blocks under a notehead box or head claim; quarter
and eighth rest ink under a wrong-kind box (arpeggio, flag, accidental, clef), about 11; small rests touching other
ink, about 10; Brahms p1's 12 lost rests (meter-change bars, displaced small rests in the other voice).

## Round 1b (2026-12-18; `origin/lane-2.600` 75c7de069, merged with main 4eb67f180; the lane's replay, whose report the manager read: `data/on-read-2026-12-18/report.txt`)
- **The broken wiring check, its cause:** the new rule reads the whole-rest search row's `bar_width_px` (to scale the
  block's page box into the bar's frame) and `wiring.py` still listed that detail as a known gap ("recorded only,
  nothing reads it"); the check called the entry stale. The stale entry was removed (the check is not silenced);
  `docs/data-flow.md` regenerated.
- **The full page sample**, rule off against on, both re-adjudicated from the 13 December night's record
  (`lane_report --flag OMR_OTHER_PLAYERS_WHOLE_REST --from adjudicate --tag 20261213-night --workers 1`, 62 min):

| | Litolff (pp 2, 4, 6, 8, 9, 10, 11, 16) | Brahms (pp 0, 4, 5, 8, 12, 14, 19, 25) |
|---|---|---|
| written file | rests +17, nothing else | NOTHING CHANGED |
| red bars | 81 -> 81 | 72 -> 72 |
| notes not written | 2005 -> 2005 | 2882 -> 2882 |
| blue marks (the lane's count) | 856 -> 873 | 504 -> 504 |
| his judged answers right->wrong / unwritten->wrong | 0 / 0 (348 tiles) | 0 / 0 (263 tiles) |

- **His bar truth** (`bar_truth compare`, Litolff pp 2, 4, 6, 8, 9, 10; Brahms p4): rests unwritten->right 17 (15 had
  been lost in bars the file left unmarked), right->wrong 0, unwritten->wrong 0. All 17 gained rests stand on his
  truth pages and all 17 are right. Not seen: Litolff p3, Brahms p1 (outside the sample; the lane's single-page run
  of Brahms p1 was byte-identical).
- **Sean, 2026-12-18:** the truth tile (Litolff p6 Oboe bar 167) *"Yes whole rest."*; the sheet of the six Mozart
  blocks the rule would read *"Mozart looks good"* (DECISIONS; `answers.json`). The Oboe 167 block is under a notehead
  box, so this rule does not read it; the lane says the head-boxed path (2.270) already writes it as a blue
  whole rest in its own voice in both arms -- not scored against the rebuilt truth.
- The replay ran on a tree where the dot rule was still OFF; both arms alike.

**Verdict (OURS):** meets the general criteria (DECISIONS 2026-12-14); sent to a small landing agent to land ON.
