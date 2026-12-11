compare_20261029 20261210-night vs 20261208-night docs [beethoven5-litolff brahms1-breitkopf] tree 7a8d548451f950189d550a81b1d3ce912b06125b start 2026-12-11T15:13:28Z

== Manager summary (machine-assembled from the files named; rule-derived flags are CANDIDATES for a human reading)
Acceptance (20261208-night as run | 20261208-night re-exported by THIS tree | 20261210-night):
  Litolff PRINTED NOTES written 8389 of 8691 -> 8409 of 8686 (candidate lost 302 -> 277)  [by-box figure below: notes reaching file]
  Litolff notes reaching file [boxes] 9291/12039 -> 9314/12039 (0.772 -> 0.774); held-out bars 0 -> 0; red bars 248 -> 237; bars add up 5552 -> 5574; unread bars 106 -> 102; parts named 12/12 -> 12/12
  Brahms  PRINTED NOTES written 16052 of 16526 -> 16027 of 16469 (candidate lost 474 -> 442)  [by-box figure below: notes reaching file]
  Brahms  notes reaching file [boxes] 16173/24454 -> 16148/24454 (0.661 -> 0.660); held-out bars 0 -> 0; red bars 339 -> 305; bars add up 6675 -> 6700; unread bars 58 -> 64; parts named 14/14 -> 14/14
Sean's judged tiles, SAME current index, today's scorer on BOTH records (right/wrong/narrowed):
  Litolff 242/44/6 -> 253/36/3 ; right->wrong 0, right->gone 0, wrong->right 8, unwritten->wrong 0, unwritten->right 3
  Brahms  196/15/0 -> 196/15/0 ; right->wrong 0, right->gone 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
What changed in the exported file (gained/lost by kind; place-matched, lane_report.diff_arms; BASE and TAG both exported by THIS tree from SAVED verdicts):
  Litolff whole movement:
     notes +91 -68 | rests +11 | accidentals +9 -5 | flags +67 -69 ~3 | beams +96 -47 ~37 | ties -2 | slurs +2 -6 | articulations +4 -2 | tuplet notes +1 | note values ~71 | pitches ~3 | blue marks +102 -91 | words +69 -92
     paired 11454 hosts (11506, 11535) red 248 237 blue 1487 1498 not written 4183 4163
  Litolff frozen sample pages:
     notes +38 -34 | rests +7 | accidentals +3 -4 | flags +20 -39 ~2 | beams +55 -21 ~19 | ties -2 | slurs +2 -4 | articulations +2 -1 | note values ~19 | pitches ~1 | blue marks +56 -43 | words +33 -43
     paired 5755 hosts (5780, 5789) red 108 99 blue 783 796 not written 1982 1979
  Brahms  whole movement:
     notes +77 -102 | rests +4 -1 | accidentals +31 -21 | dots +31 -78 | flags +42 -46 ~4 | beams +55 -12 ~30 | ties +34 -10 | slurs +30 -14 | articulations +5 -4 ~1 | note values ~64 | pitches ~11 | blue marks +125 -186 | dynamics +4 -9 | wedge
     paired 23239 hosts (23340, 23318) red 339 305 blue 1721 1660 not written 10264 10288
  Brahms  frozen sample pages:
     notes +22 -18 | rests +1 | accidentals +9 -2 | dots +9 -13 | flags +17 -6 ~1 | beams +9 -3 ~6 | ties +12 | slurs +9 -5 | articulations +2 ~1 | note values ~14 | pitches ~5 | blue marks +23 -45 | dynamics +1 -1 | wedges +1 | words +17 -32
     paired 6841 hosts (6859, 6864) red 87 83 blue 528 506 not written 2894 2889
First two stages (GATHER + ADJUDICATE), readout diff per family (a diff exits 1 when the records differ -- that is its normal 'differences found', not a failure):
  Litolff: 496 differences in all; provenance differences: [["code", "commit", "1784571d3d30ee2638649414d088eaa95b492330", "7a8d548451f950189d550a81b1d3ce912b06125b"]]
     accidental         gathered 1511 -> 1511, matched 1511, only-BASE 0, only-TAG 0, pairs with a changed answer 3
     dynamic            gathered 1602 -> 1602, matched 1602, only-BASE 0, only-TAG 0, pairs with a changed answer 1
     note               gathered 12039 -> 12039, matched 12039, only-BASE 0, only-TAG 0, pairs with a changed answer 360
     matched 1:1, nothing changed: (other classes), articulation, clef, dot, fermata, key, ornament, rest, slur, tie, time, tuplet, wedge
  Brahms : 778 differences in all; provenance differences: [["code", "commit", "1784571d3d30ee2638649414d088eaa95b492330", "7a8d548451f950189d550a81b1d3ce912b06125b"]]
     accidental         gathered 6540 -> 6540, matched 6540, only-BASE 0, only-TAG 0, pairs with a changed answer 8
     articulation       gathered 1474 -> 1474, matched 1474, only-BASE 0, only-TAG 0, pairs with a changed answer 11
     dot                gathered 10115 -> 10115, matched 10115, only-BASE 0, only-TAG 0, pairs with a changed answer 3
     dynamic            gathered 3942 -> 3942, matched 3942, only-BASE 0, only-TAG 0, pairs with a changed answer 8
     note               gathered 24454 -> 24454, matched 24454, only-BASE 0, only-TAG 0, pairs with a changed answer 395
     slur               gathered 4708 -> 4708, matched 4708, only-BASE 0, only-TAG 0, pairs with a changed answer 4
     tie                gathered 11989 -> 11989, matched 11989, only-BASE 0, only-TAG 0, pairs with a changed answer 5
     matched 1:1, nothing changed: (other classes), clef, fermata, key, ornament, rest, time, tuplet, wedge
Abstention reasons that moved (old -> new; logs_diff.txt has all; decided verdicts that moved are listed there too):
  beethoven5-litolff
   stem_direction                   stem_has_no_head                             58        4      -54
   stem_value                       ambiguous_stem                              766      738      -28
   head_stem                        two_stems                                   215      187      -28
   stem_value                       lone_head                                  4140     4122      -18
   duration                         head_fill_from_ink                           82       64      -18
   duration                         not_a_note_mark                             300      288      -12
   duration                         beams_ambiguous                             261      273      +12
   unboxed_ink_is_a_rest            shape_cannot_tell                           150      142       -8
   stem_value                       not_a_member                               1260     1265       +5
   dot_role                         ink_owned_by_another_mark                    20       25       +5
   dot_role                         dot_role_ambiguous                          102       97       -5
   stem_value                       ink_stem_member_unread                       10        6       -4
   notehead_is_not_a_notehead       claim_narrowed:word                           1        5       +4
   stem_value                       stem_levels_unread                           33       30       -3
   DECIDED verdicts that moved (quantity: base -> tag): accidental_owner 712 -> 715; duration 12538 -> 12555; head_stem 9286 -> 9314; notehead_is_not_a_notehead 11876 -> 11873; stem_direction 9307 -> 9360; stem_value 3835 -> 3883; unboxed_ink_is_a_rest 1445 -> 1453; unison_voices 494 -> 493
   ABSTENTIONS 47447 -> 47294; 24 reasons moved, 99 unchanged
  brahms1-breitkopf
   duration                         beams_ambiguous                             184      234      +50
   notehead_is_an_eighth_rest       not_refused_as_too_narrow                   492      521      +29
   notehead_is_an_eighth_rest       no_ink_under_box                           2635     2608      -27
   dot_role                         ink_owned_by_another_mark                    82      108      +26
   stem_value                       not_a_member                               1892     1916      +24
   duration                         not_a_note_mark                            1222     1246      +24
   dot_role                         dot_role_ambiguous                          406      382      -24
   voices                           no_voice_convention_fits                    319      308      -11
   duration                         head_fill_from_ink                          211      200      -11
   stem_value                       stem_levels_unread                           41       33       -8
   notehead_is_not_a_notehead       taller_than_one_head                         10        4       -6
   duration                         taller_than_one_head                         10        4       -6
   tie_pair                         not_a_tie                                  2986     2981       -5
   stem_value                       lone_head                                  8296     8301       +5
   DECIDED verdicts that moved (quantity: base -> tag): accidental_owner 3710 -> 3711; arc_kind 16623 -> 16622; dot_role 9552 -> 9550; duration 27616 -> 27558; dynamic 6636 -> 6637; head_ink_is_a_rest 0 -> 2; head_stem 17806 -> 17805; notehead_is_an_eighth_rest 309 -> 310; notehead_is_not_a_notehead 24
   ABSTENTIONS 107322 -> 107372; 33 reasons moved, 83 unchanged
The 2.229 product ranking on the new records (fix-actions per page, biggest first; the '10-29 rank' column is FINDINGS.md quoted, not recomputed):
  litolff ranking, fix-actions per page over 8 loaded pages, biggest first by TAG (BASE=base TAG=tag)
  kind                                             BASE/pg    TAG/pg    delta   10-29 rank   (totals BASE -> TAG)
  ties and slurs not written (arcs)                   45.1      46.0     +0.9            -   361 -> 368
  printed notes not written (candidate lost)          19.0      18.2     -0.8            -   152 -> 146
  red bars                                            13.5      12.4     -1.1         27.3   108 -> 99
  unread empty bars                                    7.6       7.6     +0.0         31.0   61 -> 61
  dots abstained (dot_role_ambiguous, specks out; mostly non-dot ink, 2.234)       5.1       4.5     -0.6            -   41 -> 36
  blue notes (check load)                             90.9      91.6     +0.8        138.4   727 -> 733
  blue rests (check load)                              7.0       7.9     +0.9          3.8   56 -> 63
  -- named apart, not ranked (counted once elsewhere, or not a loss; nothing dropped) --
  old tie-pairing refusals no page run witnesses (not lost ties: that path writes nothing since 2.305; ~9 real arcs of 96 sampled)      10.2      10.2     +0.0            -   82 -> 82
  second halves of arcs across a system break (one arc, counted once above)       0.6       0.6     +0.0            -   5 -> 5
  boxes refused as too narrow (mostly not notes: 0 real of 24 sampled; STILL inside the notes row)       3.8       3.8     +0.0            -   30 -> 30
  -- old figures, kept for comparison with earlier nights (boxes; not fix-actions, not additive) --
  ties and slurs not written (boxes, old figure)     205.2     206.1     +0.9         83.0   1642 -> 1649
  pitched heads not written (boxes, old figure)       13.8      12.9     -0.9         34.3   110 -> 103
  BASE old figure 'pitched heads not written (boxes)' 110; the same heads inside the notes row above: value_undecided 79 + no_pitch 0 lost notes (clusters of boxes)
  BASE notes: written 4183 of 4335 printed; named apart (never lost notes): duplicates of a written note 1169 boxes, non-note ink 360 boxes, duplicate with no written twin 14 boxes; candidate lost by fate {'value_undecided': 79, 'owned_no_twin': 3, 'clipped': 12, 'too_narrow': 30, 'other': 28}
  BASE arcs: old-box refusals 44 + page runs read and not written 317; named apart: old tie-pairing refusals 82, system-break second halves 5, boxes replaced by a written page arc 830, old box path retired 549 (bookkeeping boxes), boxes that are no arc 311, unwitnessed page runs 0 (mostly fakes; counting them: 361)
  TAG old figure 'pitched heads not written (boxes)' 103; the same heads inside the notes row above: value_undecided 73 + no_pitch 0 lost notes (clusters of boxes)
  TAG notes: written 4186 of 4332 printed; named apart (never lost notes): duplicates of a written note 1169 boxes, non-note ink 369 boxes, duplicate with no written twin 14 boxes; candidate lost by fate {'value_undecided': 73, 'owned_no_twin': 3, 'clipped': 12, 'too_narrow': 30, 'other': 28}
  TAG arcs: old-box refusals 50 + page runs read and not written 318; named apart: old tie-pairing refusals 82, system-break second halves 5, boxes replaced by a written page arc 830, old box path retired 549 (bookkeeping boxes), boxes that are no arc 311, unwitnessed page runs 0 (mostly fakes; counting them: 368)
  BASE dots row: 58 abstained dot_role_ambiguous, 17 of them dot-class boxes under the stroke floor (specks) -> 41 counted
  TAG dots row: 53 abstained dot_role_ambiguous, 17 of them dot-class boxes under the stroke floor (specks) -> 36 counted
  brahms ranking, fix-actions per page over 8 loaded pages, biggest first by TAG (BASE=base TAG=tag)
  kind                                             BASE/pg    TAG/pg    delta   10-29 rank   (totals BASE -> TAG)
  ties and slurs not written (arcs)                   37.5      36.2     -1.2            -   300 -> 290
  printed notes not written (candidate lost)          15.6      13.8     -1.9            -   125 -> 110
  red bars                                            10.9      10.4     -0.5         20.5   87 -> 83
  dots abstained (dot_role_ambiguous, specks out; mostly non-dot ink, 2.234)       9.0       8.6     -0.4            -   72 -> 69
  unread empty bars                                    1.1       1.1     +0.0         14.5   9 -> 9
  blue notes (check load)                             56.9      54.6     -2.2        107.0   455 -> 437
  blue rests (check load)                              9.1       8.6     -0.5         13.2   73 -> 69
  -- named apart, not ranked (counted once elsewhere, or not a loss; nothing dropped) --
  old tie-pairing refusals no page run witnesses (not lost ties: that path writes nothing since 2.305; ~9 real arcs of 96 sampled)      25.4      25.4     +0.0            -   203 -> 203
  second halves of arcs across a system break (one arc, counted once above)       2.1       2.1     +0.0            -   17 -> 17
  boxes refused as too narrow (mostly not notes: 0 real of 24 sampled; STILL inside the notes row)       2.9       2.9     +0.0            -   23 -> 23
  -- old figures, kept for comparison with earlier nights (boxes; not fix-actions, not additive) --
  ties and slurs not written (boxes, old figure)     388.6     387.4     -1.2        160.0   3109 -> 3099
  pitched heads not written (boxes, old figure)        7.0       5.6     -1.4         46.3   56 -> 45
  BASE old figure 'pitched heads not written (boxes)' 56; the same heads inside the notes row above: value_undecided 50 + no_pitch 0 lost notes (clusters of boxes)
  BASE notes: written 4710 of 4835 printed; named apart (never lost notes): duplicates of a written note 1018 boxes, non-note ink 1154 boxes, duplicate with no written twin 11 boxes; candidate lost by fate {'value_undecided': 50, 'owned_no_twin': 6, 'clipped': 8, 'too_narrow': 23, 'other': 38}
  BASE arcs: old-box refusals 30 + page runs read and not written 270; named apart: old tie-pairing refusals 203, system-break second halves 17, boxes replaced by a written page arc 2003, old box path retired 619 (bookkeeping boxes), boxes that are no arc 2544, unwitnessed page runs 0 (mostly fakes; counting them: 300)
  TAG old figure 'pitched heads not written (boxes)' 45; the same heads inside the notes row above: value_undecided 39 + no_pitch 0 lost notes (clusters of boxes)
  TAG notes: written 4714 of 4824 printed; named apart (never lost notes): duplicates of a written note 1014 boxes, non-note ink 1173 boxes, duplicate with no written twin 10 boxes; candidate lost by fate {'value_undecided': 39, 'owned_no_twin': 6, 'clipped': 7, 'too_narrow': 23, 'other': 35}
  TAG arcs: old-box refusals 28 + page runs read and not written 262; named apart: old tie-pairing refusals 203, system-break second halves 17, boxes replaced by a written page arc 2003, old box path retired 619 (bookkeeping boxes), boxes that are no arc 2544, unwitnessed page runs 0 (mostly fakes; counting them: 290)
  BASE dots row: 101 abstained dot_role_ambiguous, 29 of them dot-class boxes under the stroke floor (specks) -> 72 counted
  TAG dots row: 96 abstained dot_role_ambiguous, 27 of them dot-class boxes under the stroke floor (specks) -> 69 counted
Files (machine-local, /Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261210-night/compare):
  beethoven5-litolff musicxml  3.9 MB
  beethoven5-litolff ly  0.5 MB
  beethoven5-litolff pdf  4.6 MB
  brahms1-breitkopf musicxml  7.3 MB
  brahms1-breitkopf ly  0.6 MB
  brahms1-breitkopf pdf  9.8 MB

Surprising / worse (rule-derived candidates; a human reads each against the print):
  - Brahms : notes reaching the file DOWN 16173 -> 16148
  - Brahms : unread bars UP 58 -> 64
  - Litolff ranking: 'ties and slurs not written (arcs)' UP 45.1 -> 46.0 per page
  - Litolff ranking: 'ties and slurs not written (boxes, old figure)' UP 205.2 -> 206.1 per page

== Process: how we got it
== commits
BASE 1784571d3d30ee2638649414d088eaa95b492330  TAG 7a8d548451f950189d550a81b1d3ce912b06125b
git log --oneline 1784571d3..7a8d54845: 132 commits (26 merges, 106 non-merge)
changed under tools/omr: 69 files changed, 10421 insertions(+), 58 deletions(-)
files changed by area: tests 44, staged 25

== ROADMAP items named in commit subjects (27; one line each, with the commit, in /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/project-status-next-steps-cfb8e2/benchmarks/acceptance/overnight/20261210-night/process.txt):
  0.92 2.389 2.392 2.396 2.397 2.398 2.399 2.401 2.402 2.403 2.404 2.405 2.406 2.407 2.408 2.409 2.410 2.411 2.412 2.413 2.414 2.415 2.416 2.417 2.418 2.419 2.420
== 'Land' commits (the ones that flip a default)
  901356aa2 Land ROADMAP 2.401 r1 + 2.404 r1 ON: OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES, OMR_HEAD_TWIN_OF_AN_ACCIDENTAL default ON (Sean 2026-12-08: Land both on)
  c6db1bb07 Land ROADMAP 2.406 r1 ON: OMR_DOT_SIDE_BY_SIDE default ON, double-dot page fact (Sean 2026-12-08: Yes that is the convention and land)
  4f546ca1b Land ROADMAP 2.405 and 2.401 r2 ON: OMR_EIGHTH_REST_TALL_TAIL and OMR_WORD_GIVES_UP_A_HEAD_BY_INK default ON (Sean 2026-12-08: land on)
  e115a674b Land ROADMAP 2.404 r2 ON: OMR_NOT_A_NOTE_CLAIMS_FIRST default ON (Sean 2026-12-08: On)
  d7cc13ec9 Land ROADMAP 2.410 ON (OMR_EVERY_GUESS_SHOWN) and 2.411 bycause tool (Sean 2026-12-08: Now)
  31a864306 Land ROADMAP 2.409 ON (OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES, Sean 2026-12-08: Land on)
  dfac7aeda Land ROADMAP 2.412 ON (OMR_GUESSES_KEPT_AT_EVERY_WRITE, Sean 2026-12-09: On for 2.412); record Sean's 2.392 and 2.399 answers
  db9f0928b Land ROADMAP 2.414 ON (OMR_FILLED_HEAD_NEVER_A_HALF, Sean 2026-12-10: Land on)
  259bb8d10 Land ROADMAP 2.418 ON (OMR_HOLLOW_HEAD_NEVER_A_QUARTER, Sean 2026-12-10: Land both on)
  5d43fbb56 Land ROADMAP 2.419 + 2.407 ON (OMR_BEAMS_READ_ON_THE_PAGE, OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK; Sean: Read one Brahms page then land)

== flag DEFAULTS that differ (same AST scanner on both trees; ON = the default state)
flag                               BASE     TAG      GATHER? read in (TAG tree)
OMR_BEAMS_READ_ON_THE_PAGE         absent   ON       YES     adjudicators/rhythm.py, beam_ink.py, beam_strokes.py
OMR_DOT_SIDE_BY_SIDE               absent   ON       no      adjudicators/rhythm.py
OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK absent   ON       YES     gather.py, word_ink.py
OMR_EIGHTH_REST_TALL_TAIL          absent   ON       no      adjudicators/unboxed_rest.py, export.py
OMR_EVERY_GUESS_SHOWN              absent   ON       no      export.py
OMR_FILLED_HEAD_NEVER_A_HALF       absent   ON       no      adjudicators/rhythm.py
OMR_GUESSES_KEPT_AT_EVERY_WRITE    absent   ON       no      export.py, export_unison.py
OMR_HEAD_TWIN_OF_AN_ACCIDENTAL     absent   ON       no      adjudicators/accidental_twin_ink.py, adjudicators/notehead_precision.py
OMR_HOLLOW_HEAD_NEVER_A_QUARTER    absent   ON       no      adjudicators/rhythm.py
OMR_NOT_A_NOTE_CLAIMS_FIRST        absent   ON       YES     gather.py, not_a_note_first.py, page_pass.py
OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES absent   ON       no      ink_owner.py
OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES absent   ON       no      adjudicators/rhythm.py, consequences.py, export.py
OMR_WORD_GIVES_UP_A_HEAD_BY_INK    absent   ON       no      word_ink.py
(13 flags changed default; 246 flags seen by the scan at BASE, 259 at TAG)

== every OMR_* NAME in non-test source: added since BASE (14) / gone (0)  [catches value flags the scan misses]
  + OMR_STEM_TIP_ENDS_AT_ITS_BEAM      staged/beam_ink.py
      not seen by the default scan; read as: (no environ line; named only)
      docs/flags-2026-09.md default column: no row in docs/flags-2026-09.md

blind spot: a flag read through a path the scan cannot parse and already present at BASE is NOT listed even if its default moved.


-- the two runs, from their logs and records
wall (summary.txt)   BASE ref origin/main commit 1784571d3d30ee2638649414d088eaa95b492330 through infer start 2026-12-08T09:17:12Z  | done 2026-12-08T15:40:12Z total_wall_min 383
                     TAG  ref origin/main commit 7a8d548451f950189d550a81b1d3ce912b06125b through infer start 2026-12-11T07:44:20Z  | done 2026-12-11T15:12:22Z total_wall_min 448
== beethoven5-litolff
  wall min  BASE 85  TAG 97   (exit codes 0 / 0)
  ── EVALUATE: 22224 fired, 267914 skipped
  -> ── EVALUATE: 22239 fired, 267855 skipped
  LOG warnings/errors (lines matching warn|error|traceback|exception|failed|warning sign): BASE 3, TAG 3
  TAG: ⚠️ checked_nothing (never two independent signals -- corroborated NOTHING, however busy it looks): ['instrument_across_systems', 'key_signature_across_systems', 'measure_count_across_staves']
  TAG: ⚠️ DISAGREEMENTS: 4 (each implicates its WHOLE group, not its dissenter)
  TAG: ── INFER: 102 inferred, 63 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
== brahms1-breitkopf
  wall min  BASE 297  TAG 350   (exit codes 0 / 0)
  ── EVALUATE: 55639 fired, 711533 skipped
  -> ── EVALUATE: 55627 fired, 711587 skipped
  ── INFER: 172 inferred, 0 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
  -> ── INFER: 173 inferred, 0 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
  LOG warnings/errors (lines matching warn|error|traceback|exception|failed|warning sign): BASE 3, TAG 3
  TAG: ⚠️ checked_nothing (never two independent signals -- corroborated NOTHING, however busy it looks): ['clef_across_systems', 'instrument_across_systems', 'key_signature_across_systems', 'measure_count_a
  TAG: ⚠️ DISAGREEMENTS: 19 (each implicates its WHOLE group, not its dissenter)
  TAG: ── INFER: 173 inferred, 0 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
== beethoven5-litolff
beethoven5-litolff-mvt1-whole-20261208-night.record.json
  748 MB  commit 1784571d3d30ee2638649414d088eaa95b492330 dirty=False  weight routing routed/scanned
  rows {'observations': 597589, 'abstentions': 77994, 'verdicts': 207344}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "1-16", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
beethoven5-litolff-mvt1-whole-20261210-night.record.json
  782 MB  commit 7a8d548451f950189d550a81b1d3ce912b06125b dirty=False  weight routing routed/scanned
  rows {'observations': 632390, 'abstentions': 77994, 'verdicts': 207359}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "1-16", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
SETTINGS/ENV difference first -> last record (IDENTICAL): 
== brahms1-breitkopf
brahms1-breitkopf-mvt1-whole-20261208-night.record.json
  2368 MB  commit 1784571d3d30ee2638649414d088eaa95b492330 dirty=False  weight routing routed/scanned
  rows {'observations': 1460627, 'abstentions': 165729, 'verdicts': 480345}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "0-26", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
brahms1-breitkopf-mvt1-whole-20261210-night.record.json
  2416 MB  commit 7a8d548451f950189d550a81b1d3ce912b06125b dirty=False  weight routing routed/scanned
  rows {'observations': 1518835, 'abstentions': 165733, 'verdicts': 480330}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "0-26", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
SETTINGS/ENV difference first -> last record (IDENTICAL):

-- record size and what grew (record_growth.py; rows by array and quantity, ~bytes = len(json) of each row)
== beethoven5-litolff
file size MB: BASE 748  TAG 782   (x1.05)
  observations  rows   597589 ->   632390   ~MB    273 ->    298
  abstentions   rows    77994 ->    77994   ~MB     26 ->     26
  verdicts      rows   207344 ->   207359   ~MB    472 ->    485
biggest growth by ~bytes (array / quantity: rows, ~MB):
  observations  beam_ink_at_stem                   rows        0 ->    28269   ~MB    0.0 ->   22.0
  verdicts      duration                           rows    16688 ->    16698   ~MB   47.8 ->   51.4
  verdicts      notehead_is_not_a_notehead         rows    12039 ->    12039   ~MB   55.1 ->   58.2
  observations  page_beam_ink                      rows        0 ->     6199   ~MB    0.0 ->    2.2
  verdicts      ledger_is_not_a_ledger             rows     7659 ->     7659   ~MB   24.6 ->   26.3
  verdicts      stroke_owner                       rows     5343 ->     5343   ~MB   64.6 ->   66.0
  observations  claimed_area                       rows    25119 ->    25452   ~MB   12.2 ->   13.1
  verdicts      arc_is_not_an_arc                  rows     3512 ->     3512   ~MB   11.0 ->   11.9
  verdicts      rest_is_not_a_rest                 rows     2980 ->     2980   ~MB    9.8 ->   10.4
  verdicts      arpeggiato_is_not_an_arpeggiato    rows     1900 ->     1900   ~MB    5.4 ->    5.9
  verdicts      accidental_is_not_an_accidental    rows     1511 ->     1511   ~MB    4.3 ->    4.7
  verdicts      dynamic_is_not_a_dynamic           rows     1602 ->     1602   ~MB    4.8 ->    5.2
  verdicts      dot_role                           rows      619 ->      619   ~MB    2.1 ->    2.2
  verdicts      flag_is_not_a_flag                 rows      297 ->      297   ~MB    0.9 ->    0.9
== brahms1-breitkopf
file size MB: BASE 2368  TAG 2416   (x1.02)
  observations  rows  1460627 ->  1518835   ~MB    678 ->    721
  abstentions   rows   165729 ->   165733   ~MB     57 ->     57
  verdicts      rows   480345 ->   480330   ~MB   1719 ->   1729
biggest growth by ~bytes (array / quantity: rows, ~MB):
  observations  beam_ink_at_stem                   rows        0 ->    48255   ~MB    0.0 ->   36.9
  verdicts      duration                           rows    35297 ->    35275   ~MB  212.7 ->  220.5
  observations  claimed_area                       rows    48969 ->    52413   ~MB   26.1 ->   29.8
  observations  page_beam_ink                      rows        0 ->     6508   ~MB    0.0 ->    2.3
  verdicts      dot_role                           rows    10115 ->    10115   ~MB   35.2 ->   35.9
  verdicts      stroke_owner                       rows     6699 ->     6699   ~MB  129.9 ->  130.5
  verdicts      notehead_is_not_a_notehead         rows    24454 ->    24454   ~MB  124.1 ->  124.6
  verdicts      arc_is_not_an_arc                  rows    16697 ->    16697   ~MB   49.0 ->   49.2
  verdicts      dynamic_is_not_a_dynamic           rows     3942 ->     3942   ~MB   11.2 ->   11.3
  verdicts      glyph_owner                        rows    36316 ->    36316   ~MB  190.3 ->  190.5
  verdicts      wedge_anchor                       rows      553 ->      553   ~MB    5.3 ->    5.5
  verdicts      arc_kind                           rows    16739 ->    16741   ~MB  194.7 ->  194.8
  verdicts      movement_spans                     rows        1 ->        1   ~MB    4.3 ->    4.4
  verdicts      articulation_is_not_an_articulation rows     1474 ->     1474   ~MB    3.7 ->    3.8

What the logs and records do NOT carry, so it is not estimated here: per-stage wall time (the run prints none), detector or OCR call counts, 
peak memory. Proxies that ARE recorded: pages, record size, row counts (above), EVALUATE fired/skipped and INFER inferred/skipped (logs_diff).

== Apples to oranges (read before believing any delta above)
1. The TAG tree is NOT the BASE tree plus one change: git log --oneline 1784571d3..7a8d54845: 132 commits (26 merges, 106 non-merge). That is the point of the night, but it means no delta below has ONE cause; causes come from `readout diff` per family and the lanes' own reports.
2. Flags that act in GATHER and did not exist (or were off) at BASE -- the records differ in what was SEEN, not only decided: OMR_BEAMS_READ_ON_THE_PAGE, OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK, OMR_NOT_A_NOTE_CLAIMS_FIRST
3. Flags absent at BASE (the baseline lacked the mechanism entirely): 13 (OMR_BEAMS_READ_ON_THE_PAGE, OMR_DOT_SIDE_BY_SIDE, OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK, OMR_EIGHTH_REST_TALL_TAIL, OMR_EVERY_GUESS_SHOWN, OMR_FILLED_HEAD_NEVER_A_HALF, OMR_GUESSES_KEPT_AT_EVERY_WRITE, OMR_HEAD_TWIN_OF_AN_ACCIDENTAL, OMR_HOLLOW_HEAD_NEVER_A_QUARTER, OMR_NOT_A_NOTE_CLAIMS_FIRST, OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES, OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES, OMR_WORD_GIVES_UP_A_HEAD_BY_INK)
4. BASE as run (tree 5e8022109) vs the same BASE record re-exported by this tree (7a8d54845): IDENTICAL headline (exporter/acceptance changes between the commits do not move these numbers)
5. Judged tiles: BASE and TAG both scored NOW by the same scorer on the same index (judged_compare.py), so the d51e3967c scorer change (written values incl. blue) cannot show up as a move. The numbers in the 20261022-night README (159/32/6 Litolff, 142/21/5 Brahms) were the old scorer and are NOT comparable with the ones above.
6. Ranking and 'what changed in the file': both arms exported by THIS tree's exporter from the records' SAVED verdicts (no re-adjudication), so an exporter change between the commits is in neither delta. The ranking's page sample is the frozen one (benchmarks/lane-report/sample.json); 'whole movement' lines use every page holding staves. The '10-29 rank' column came from a DIFFERENT gather (main 1b47854a4, sample pages only) and is quoted, not recomputed.
7. Settings/env: the provenance settings/env difference first -> last record (IDENTICAL): Provenance records only explicit env overrides (OMR_SURYA_KEEP_ALIVE) and CLI args, NOT the whole shell environment: an inherited OMR_* variable at BASE cannot be ruled out. The TAG process's environment snapshot: not captured (the gather had already exited)
8. Detector weights: 20261208-night -> deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt; 20261210-night -> deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt; same file name. that file's mtime is 2026-09-04 (before both nights) -> unchanged on disk
9. Walls are single runs on a shared box: the overnight box load (other lanes, the web app, other agents) is not recorded, so a wall-minute delta of a few minutes is noise.
10. Machine-local inputs not versioned here: the PDFs under library/ and omr-weights/ (same paths both nights); page range comes from each record's provenance args.pages (SETTINGS diff above).
