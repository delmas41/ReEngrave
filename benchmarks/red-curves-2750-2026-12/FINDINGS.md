# Probe EJ (ROADMAP 2.750): the curves written only as a text note

STAGED path. Read-only; nothing in `tools/` changed. 2026-12-30. Branch `probe-EJ` off b9296a55d.

## Cause and process lesson

The text notes are not a list of missing curves. A note "arc: ..." is a remark hung on a NOTE, and most of them stand
beside a curve the file already draws. Counting words was counting remarks, not curves. The curves that really are
missing mostly carry no note at all.

Lesson: count by the traced curve (the account file's `arc/<page>/<n>` rows), never by the words in the exported file.

## What was read

- The seven switches-off reads `l2726/reads/*.unset.musicxml` (Litolff pdf 0-9, Brahms pdf 0,1,3,4,5,13,14,18,19),
  their `.report.json`, and the `.full` `.account.json.gz` (the `.full.musicxml` is identical to `.unset.musicxml` on all 7).
- Per-end detail and note ink from saved page gathers (`l2737/rec/*.unset`, `r2714b/rec`, `l2721/rec/lit035`). Those are
  other gathers of the same pages (row ids differ; matched by witnesses or place). Pages with no saved gather: Litolff
  4 and 6, Brahms 3, 13, 18 (none answered).
- Truth: `data/hand-truth/bars` (ties and slurs marked on his answered bars).

## The counts, checked

176 "arc: tie or slur unread", 53 "arc: ends not joined", 1 "arc from unread note" = 230 words. 664 slur starts and 1,185
tie starts (1,849), 164 slurs with a colour. All as the manager had them. (A plain `grep -c` gives 106 for "ends not
joined" because the words are repeated inside an `<other-direction>` record.)

## What stands beside each word

- 53 "ends not joined": ALL 53 are already drawn, as a BLUE dashed curve (2.621, Sean 12-22 "should be blue").
  Only the colour differs from the 12-30 ruling.
- 17 "tie or slur unread" and the 1 "from unread note": already beside a RED dashed curve (2.595).
- The other 159 "tie or slur unread":
  - 66 stand by no missing curve: every traced curve naming that note is drawn (40 of them have "a second curve read
    on the same two notes", the 2.595 r3 mark).
  - 37 stand for a curve that lacks two written notes.
  - 27 stand for a second copy, or a curve whose two notes already carry one.
  - 8 are joined across the system break already.
  - 2 are on ink a hairpin or word claims.
  - 5 could be drawn red, all 5 only if a curve may run between two voices.
  - 14 could not be linked (page without a saved gather).

So of the 229, none becomes a new red curve today; 5 would with the two-voice allowance; 70 are curves already drawn that
are blue or red today.

## The traced curves the file does not draw: 347 of 2,113, by first cause

Every one is a traced page line with its own tips (ink). Which note an end goes to: the binder's choice is measured from
the ink tip to the head BOX; 2.621's "nearest note" is measured to the note's own head and stem INK.

| first cause | Brahms | Litolff | can a red curve go between two written notes? |
|---|---|---|---|
| half off a system edge, already joined and drawn across the break | 42 | 24 | nothing to do (checked: the known end carries a curve into another system) |
| half off a system edge, not joined | 75 + 4 | 13 + 1 | 5 yes; 88 no |
| the end note is not in the file (staff held out, bar not written) | 5 | 68 | no; 65 of the 73 stand in a red bar |
| a second copy, or the two notes already carry a curve | 36 | 30 | no (see the never below) |
| the binder could not name an end | 9 + 1 | 12 + 4 | 5 yes; 21 no |
| two voices: both ends known, the writer refuses | 7 | 6 | yes, if the writer allows it |
| ink claimed by a hairpin or word | 6 | 1 | no |
| other (bound, not written) | 2 | 1 | no |

"Cannot say which tie or slur" alone is not among them: a curve bound at both ends with its kind open is already drawn
(red dashed, 16 in these files).

Why no two notes, among the 112: system edge 88 (one tip only 22, neither tip 28, both tips at one note 10, not measured 27,
one with two notes), binder end not named 21 (not measured 11, one tip only 7, one note both ends 3), other 3.
"At a tip" = a written note's ink within 2 spaces (the binder's own `END_BEYOND_HEAD_SPACES`). At 1 / 2 / 3 spaces the
curves with two distinct notes are 35 / 56 / 64 before any cause is set aside.

## Buildable size

- 10 (Brahms 5, Litolff 5) between two written notes with the writer as it is.
- 13 more (Brahms 7, Litolff 6) if a red curve may cross two voices (`_slur_in_one_voice`).
- None of these 23 carries a text note today: they are silent.
- Ends: of the 50 curves with two notes (before E2 and A are removed) both ends were named by the binder on 12, one by
  nearest-note-to-the-tip on 27, both on 11. A tip end is a guess. 18 of the 50 touch a blue (guessed) note. Not split
  again for the 23.

## Dry run on his answered bars (by place and beat; pitch of the note does not count for a slur)

The 10 (buildable today): his slur on these two notes 3, his tie on these two notes 2, a slur or tie of his at one end
only 3, he has no curve in these bars 1, not on his bars 1. So 5 land right, 3 are real curves landing on a wrong note,
1 looks like a red mark on no curve of his, 1 unchecked.

The 13 (two voices): his slur 7, his tie 1, one end only 2, not on his bars 3. 8 right, 2 half, 0 on nothing.

The 53 blue curves already drawn, if made red: both ends right 8 (slur 3, tie 5), one end only 19, a curve in the bars but
not at these notes 4, no curve of his 4, not on his bars 18. On the checkable 35: 8 right, 27 not. 17 of the 53 have an
end more than 3 spaces from the note it goes to (2.621 takes the nearest note at ANY distance); 20 are within 1 space.

The 16 red dashed already drawn: both ends right 8, one end 2, not on his bars 6.

Never-a-second-curve, tested: of the curves refused because the two notes already carry one (E2, separate ink), his bars
show a tie OR a slur there, never both (0 of 24); the 18 "second curve on the same two notes" are all "his tie only".
A red curve there would double a curve he writes once.

## The rule, in a musician's words (ours, not yet put to him)

"A curve printed on the page that the file draws nowhere is drawn once, in red, from the written note standing at one of
its tips to the written note standing at the other, its kind left open."
Never: a note renamed, re-pitched or re-timed for it; a note far from the tip, or on another staff, taken for want of a
better; a second curve on two notes that already carry one; a curve on ink a hairpin or word claims; a red curve where one
end has no written note (the text note stays, and belongs at that spot); scored as a slur or tie, right or wrong.

## Silent drops (rule 4.2)

Traced curves, neither drawn nor noted: 103 outside red bars (system-edge half 39, two notes already carry a curve 28,
binder end 14, two voices 9, note not in file 8, claimed ink 3, second copy 2), and 75 more whose only mark is their red
bar (65 held staff).

Boxed only, never traced: 368 detector boxes (Brahms 234, Litolff 134; tie 334, slur 34) refused `old_box_path_retired`
on no traced line, no curve, no note, bar not red. These are BOXES, several may be one curve and some are surely not
curves; not checked. A further ~4,900 boxes are refused `ink_is_a_staff_line` (a decision that they are not curves; no
spot note either).

## What a switch already settles

The eight arc switches (2.726, 2.728, 2.734), `l2726/arm/o_unset` against `o_eight` (7 page gathers, not the same page set
as the 229): "tie or slur unread" 141 -> 123, "ends not joined" 34 -> 21, red dashed 11 -> 6, slur starts 453 -> 444, tie
starts 884 -> 892. No all-24-switches read exists (`allon/` holds no file; it was waiting for the lock). The `.on` files in
`l2726/reads` show 176 -> 151 and 53 -> 36; which switches they carry was not verified. 2.744 (branch) adds open curves.

## What EXPORT and the scorer would need (not changed)

EXPORT: `export._draw_seen_not_joined` with `arc_seen_not_joined.choose` (it already draws from the two tips; needs a
distance limit, red instead of blue, a voice allowance, and to keep its `curve_on` guard); `export._dashed_seen_slurs` and
`export._seen_arc_word_xml` (colour), or reuse `export._dashed_unread_slurs`, which is already red; `export._slur_in_one_voice`
for two voices; `export._mark_open_runs` / `_mark_half_written_arcs` to drop the words where the red curve now stands.
The system-edge halves need the join (`export._join_one_pair`), not this rule.

Scorer: `bar_truth._drawn_unread_arc` already leaves a dashed #D00000 slur out of the slur score, so a red curve drawn that
way is not scored right or wrong. `bar_truth._seen_arc_drawn` (blue) feeds `written_events` / `score_bar` for "seen": if the
2.621 curves turn red that test must follow or those ties score `unread`. If the words are removed, check that the bar still
counts as marked (`bar_truth.red_marks_of` reads words and brackets only).

## One thing for Sean or the manager

Sean 12-22: arcs seen and not connected "should be blue". Sean 12-30: a curve we cannot settle is drawn red. The 53 blue
curves are exactly that case. The newer ruling would turn them red; put it to him rather than assume (CLAUDE.md 5.1).

## Prior work

2.621 (seen arcs drawn blue), 2.595 (open kind drawn red; second-curve mark), 2.709 (traced slur at its beats), 2.704
(curve looks for its note: no lane), 2.703 (system-end join, landed), 2.702 / 2.705 / 2.708 (probes DT, DV, DX), 2.725 (DZ),
2.732 (EB), 2.726 / 2.728 / 2.734 (landed OFF), 2.744 (tie order repair, building).

## Not verified

Words-to-curve linking uses the other gathers' end candidates; 14 unlinked, 141 of the 347 not measured by tip (mostly
Litolff pdf 4, held staff). Truth matching is by the note box lying in his bar box and by beat, my own walk, not
`bt.py score`. Whether Sibelius keeps a curve's colour. The 368 boxed-only curves were not looked at. The crops were
looked at once by the agent; no judgement of his.

## Crops (`out/print/red-curves-1230/`)

`system_end_half_brahms_p1.png`, `held_staff_brahms_p19.png`, `binder_end_not_named_litolff_p9.png`,
`two_voices_brahms_p19.png`, `second_curve_same_notes_brahms_p1.png`, `claimed_by_hairpin_brahms_p1.png` (this one looks
to hold a real slur as well as the hairpin: "claimed" is not proof it is no curve).
