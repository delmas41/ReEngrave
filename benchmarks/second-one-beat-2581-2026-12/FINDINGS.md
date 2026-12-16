# 2.581: two players' heads printed at one column stand at one beat (Brahms p1 Flutes 12). BUILT OFF, not landed
`origin/lane-2.581` 5c06a21eb (Opus, 2026-12-17), base `origin/lane-2.568-r2` + main (no `tools/` change from main).
Flag `OMR_SECOND_TOUCHING_ONE_STEM_ONE_BEAT`, STAGED EXPORT only (`staged/export.py`: `_group_chords`,
`_stem_facts_of`; against 2.568 r2 it changes `staged/export.py` and one test file). Filed by the manager from the
lane's text; the bar-truth lines below were RE-RUN BY THE MANAGER on the lane's files (`scratchpad/l2581/out/`).

## Cause and process lesson
THE BRIEF'S PREMISE WAS WRONG (manager): Flutes 12 holds no unison. At beats 2 and 2.5 the two players stand a SECOND
apart, B natural over A flat, each tied across: upper head left of the column with its stem up, lower head right with
its stem down, both stems at one x. By `docs/page-facts.md` (Sean 2026-11-13/14) that is TWO VOICES, not a second on
one stem -- the lane's flag name says "second touching one stem"; the page's words are "two voices at one column".
The bar fails in three steps: (1) each head touches both stems, so the stem reader leaves each undecided between two
stems (`stem_value.py:614`, `two_stems`); (2) 2.519 parts the bar into two lines correctly (6 + 6 eighths) and it is
given back to one line because a tie from bar 11's last A flat (bar 11 written as one line) lands on the lower
player's head (`export.py:3156`); (3) as one line, heads group by x at 0.6 of a head (`voicing.py:236`) and a second
joins only on one decided stem (`voicing.py:133`), so B5 and A flat become two events in sequence and every later
note slides a beat. With all flags OFF the same split already happens at beat 2.
Lesson: "unison" was our reading; one look at the crop showed a second between two players. Trace the bar through
each stage before naming the case.

## Rule
Two heads a second apart that touch a common stem (the stem reader's contact, decided or narrowed) sound at one beat:
one chord from the existing chord builder, never two events in sequence. NEVER: no common stem; differing values;
both stem directions decided and opposite; a head already in a chord; across a rest; a wind bar already parted into
two lines. LIMIT: the contact is the stem reader's BOX contact, not ink (CLAUDE.md asks for ink).

## Both sides (his three pages)
Fires: Brahms Flutes 12 only (1 pair in arm a, 2 in arm b), all right by his truth; Litolff 0. Same box shape with no
common stem: Litolff 31 pairs, Brahms 1; 26 in his bars, all notes in sequence written right today -- the stem test
keeps them apart.

## Measure (arms: a = main + the 2.572 pair; b = a + 2.568 cannot-tell; c = b + this rule)
a -> c, manager's re-run of `bar_truth compare`:
- Brahms p1: pitch unwritten->right 4; value unwritten->right 4; tie wrong->right 1, unwritten->right 1; hairpin
  unwritten->right 1 (all in marked bars). `BAR TRUTH CHECK (brahms): right->wrong 0, unwritten->wrong 0`.
- Litolff p2: pitch unwritten->right 2; value unwritten->right 2; `UNWRITTEN->WRONG p2 Horns bar 48 [tie] beat 0 D5:
  Sean tied | ON not tied (blue)` -- 2.568's own known loss; the tool says CHECK FAILS on it.
- Litolff p3: nothing moved.
Lane's figures: b -> c changes only Flutes 12 on Brahms (pitch wrong->right 2, unwritten->right 4, extra wrong->right
4, ties 1 + 1), nothing on Litolff. Flutes 12 under c: 12 of 12 pitches and values, both ties; the bar stays marked
(an unread box elsewhere). Red / blue: Brahms a 9/113, b 10/114, c 9/114; Litolff a 17/186, b and c 17/182. Judged
right->wrong 0 on both plates. Check with all four flags on: 249 (this base predates 2.572 round 3; main is 246).
Tests: 8 new from bar 12's real rows + 7 related files, 86 passed off and on.
`test_flag_docs_match_predicates` fails on `OMR_CANNOT_TELL_NEVER_OVERTURNS` (2.568's flag has no doc row yet).

## Not run / left
Mozart, Tchaikovsky, lane_report, judged_claims, flow_map, the fast tier. Upstream left: the stem reader's two-stem
narrowing at a shared column; the bar-11 tie give-back (bar 11 is itself never parted into two lines).
