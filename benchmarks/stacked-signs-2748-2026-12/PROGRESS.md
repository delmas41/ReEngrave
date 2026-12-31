# Lane 2.751, finishing round (2026-12-31): checkpoint before a computer restart

**Superseded the same day: the replay and the unset check are done; see the end of `FINDINGS.md`. The list below is history.**

Branch `lane-2.751-sign-at-its-notes-height` (main merged in). STAGED path. Switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, built OFF.

## Done

- Serialization bug (bug on main, no switch), its own commit `fb17a0308`: `accidental_twin_ink.refusal` stored a Subject in
  `accidental_twin.note_beside` (Brahms p25 `glyph/25/0/3/4/26`). Test from the real gather rows, failed before, passes after.
  Nothing reads the field, so the exported file is unchanged (read in code).
- Tie gap: `export._carry_the_sign_guess`, called from `_record_tie_spans` where a carry is written, switch ON only.
  Test `test_tie_carries_a_guessed_sign_2_751.py` over the real Litolff p10 heads.
- `_record_tie_spans` is the only place EXPORT moves a value across a tie (read in code). `flow_map --consumer` prints nothing for it.

## Measured

- `staged.check`: 255 open, ON and unset.
- Listed registry / flag / sign tests, switch ON: 232 passed, 4 skipped.
- Litolff p10-11 (switch ON, saved gather replayed): one change against the lane's earlier ON file, `glyph/10/1/3/14/4`
  (the note tied to the guessed natural) now blue with B2 / Bb2.
- Brahms p19: ON MusicXML and LilyPond identical to the lane's earlier ON files; bar truth right->wrong 0, unwritten->wrong 0 (page 19 only).
  The judged-tiles text differed from the earlier one; not inspected (the written files are identical).

## Same hole with the switch unset (main)

2.614's block (`OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, ON by default) already carries a ONE-INK accidental guess across a tie
(Brahms p19 shows three such tied notes, blue on main). A sign chosen by INFER (2.669, 2.690, 2.711) or seen and narrowed
(2.653, 2.638) on the first note is not carried: by reading the code, not measured. Report, do not fix outside the switch.

Also not covered, in either arm: the tied note whose pitch already equals the first note's (nothing carried) while the first note's
sign is unsure -- Brahms p19 has five such pairs (`two_sign_shapes_fit`, `accidental_family`). Outside the brief; manager's choice.

## Half-done / not done

- Replay of the other pages was stopped: Brahms 14 (decide killed part way), Litolff 5, Brahms 4-5, 1, 7-8, 24-25, Litolff 1-3, 7-9.
- Unset tests: stopped part way. Unset byte-identical check after the export change: not re-run (the change is behind the switch).

## Exact next step

`scripts/l2751f/` holds the replay scripts (they use absolute paths into this session's scratchpad; edit `F=`, `L=` and the worktree).
`/private/tmp` may be cleared by the restart, taking the lane's earlier OFF/ON baselines (`scratchpad/l2751/arm`) and the saved page
records (`scratchpad/l2726/reads/saved/*.rec.json`). If they survived:

    bash queue.sh bra1314:brahms:14 lit45:litolff:5 bra35:brahms:4,5 bra01:brahms:1 bra78:brahms:7,8 bra2425:brahms:24,25 lit03:litolff:1,2,3 lit69:litolff:7,8,9

(about 10-20 min a group on a shared machine). Read in each group: `ties.json` (ties from a guessed sign), `bt.txt`, and whether the
ON files differ from the earlier ON files (they should differ only where `ties.json` shows a new carry of a 2.751 or INFER sign).
If they are gone, cut pages from the night records with `slice.py` and run OFF and ON.
Then, unset: `python3 -m pytest -q` over the same test list, and add the result to FINDINGS.md.

Unchanged from FINDINGS: the scorer's 1 right->wrong at Brahms p14 Viola 276 (note already half a beat early; sign right on the
print); Violin 362, Bassoon 276, Litolff Bassoon 221, Clarinet 296 to the loss ledger.
