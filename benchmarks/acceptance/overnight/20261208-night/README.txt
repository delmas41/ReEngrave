compare_20261029 20261208-night vs 20261202-night docs [beethoven5-litolff brahms1-breitkopf] tree 5e8022109621950f5b9e6b2f4fe3a1e22b57a64a start 2026-12-08T17:07:08Z

== Manager summary (machine-assembled from the files named; rule-derived flags are CANDIDATES for a human reading)
Acceptance (20261202-night as run | 20261202-night re-exported by THIS tree | 20261208-night):
  Litolff PRINTED NOTES written 8426 of 8753 -> 8389 of 8691 (candidate lost 327 -> 302)  [by-box figure below: notes reaching file]
  Litolff notes reaching file [boxes] 9331/12039 -> 9291/12039 (0.775 -> 0.772); held-out bars 0 -> 0; red bars 276 -> 248; bars add up 5512 -> 5552; unread bars 105 -> 106; parts named 12/12 -> 12/12
  Brahms  PRINTED NOTES written 16056 of 16573 -> 16052 of 16526 (candidate lost 517 -> 474)  [by-box figure below: notes reaching file]
  Brahms  notes reaching file [boxes] 16177/24454 -> 16173/24454 (0.662 -> 0.661); held-out bars 0 -> 0; red bars 363 -> 339; bars add up 6651 -> 6675; unread bars 59 -> 58; parts named 14/14 -> 14/14
Sean's judged tiles, SAME current index, today's scorer on BOTH records (right/wrong/narrowed):
  Litolff 218/12/7 -> 221/10/6 ; right->wrong 0, right->gone 0, wrong->right 2, unwritten->wrong 0, unwritten->right 1
  Brahms  196/15/0 -> 196/15/0 ; right->wrong 0, right->gone 0, wrong->right 0, unwritten->wrong 0, unwritten->right 0
What changed in the exported file (gained/lost by kind; place-matched, lane_report.diff_arms; BASE and TAG both exported by THIS tree from SAVED verdicts):
  Litolff whole movement:
     notes +25 -65 | rests +33 -4 | accidentals +3 -2 | flags +14 -19 | beams +38 -21 ~17 | ties +8 | slurs +1 -3 ~1 | articulations +4 -3 | note values ~32 | pitches ~4 | blue marks +73 -49 | dynamics -2 | words +15 -61
     paired 11472 hosts (11510, 11506) red 276 248 blue 1463 1487 not written 4153 4183
  Litolff frozen sample pages:
     notes +9 -22 | rests +15 -2 | accidentals +2 | flags +8 -10 | beams +21 -11 ~7 | ties +2 | slurs +1 -1 ~1 | articulations +1 -1 | note values ~16 | pitches ~3 | blue marks +31 -22 | dynamics -1 | words +3 -26
     paired 5765 hosts (5778, 5780) red 123 108 blue 774 783 not written 1976 1982
  Brahms  whole movement:
     notes +12 -16 | rests +9 -7 | accidentals +4 -2 ~1 | dots +4 | flags +8 -7 | beams +10 -6 ~4 | ties +5 -5 ~1 | slurs +10 -10 | articulations -1 | note values ~10 | pitches ~5 | blue marks +21 -39 | dynamics +4 -3 | words +7 -36
     paired 23321 hosts (23342, 23340) red 363 339 blue 1739 1721 not written 10261 10264
  Brahms  frozen sample pages:
     notes +8 -6 | rests +1 -1 | accidentals +3 -1 | dots +4 | flags +6 -5 | beams +6 -4 ~2 | ties +4 | slurs +1 -1 | note values ~4 | pitches ~1 | blue marks +6 -9 | words +2 -9
     paired 6850 hosts (6857, 6859) red 92 87 blue 531 528 not written 2895 2894
First two stages (GATHER + ADJUDICATE), readout diff per family (a diff exits 1 when the records differ -- that is its normal 'differences found', not a failure):
  Litolff: 476 differences in all; provenance differences: [["code", "commit", "9d71ce4907e7c2c214f3b739ded0b805af8b1c71", "1784571d3d30ee2638649414d088eaa95b492330"]]
     accidental         gathered 1511 -> 1511, matched 1511, only-BASE 0, only-TAG 0, pairs with a changed answer 19
     dynamic            gathered 1602 -> 1602, matched 1602, only-BASE 0, only-TAG 0, pairs with a changed answer 4
     note               gathered 12039 -> 12039, matched 12039, only-BASE 0, only-TAG 0, pairs with a changed answer 277
     rest               gathered 2980 -> 2980, matched 2980, only-BASE 0, only-TAG 0, pairs with a changed answer 2
     slur               gathered 1989 -> 1989, matched 1989, only-BASE 0, only-TAG 0, pairs with a changed answer 7
     tie                gathered 1523 -> 1523, matched 1523, only-BASE 0, only-TAG 0, pairs with a changed answer 6
     matched 1:1, nothing changed: (other classes), articulation, clef, dot, fermata, key, ornament, time, tuplet, wedge
  Brahms : 1039 differences in all; provenance differences: [["code", "commit", "9d71ce4907e7c2c214f3b739ded0b805af8b1c71", "1784571d3d30ee2638649414d088eaa95b492330"]]
     accidental         gathered 6540 -> 6540, matched 6540, only-BASE 0, only-TAG 0, pairs with a changed answer 60
     articulation       gathered 1474 -> 1474, matched 1474, only-BASE 0, only-TAG 0, pairs with a changed answer 7
     dynamic            gathered 3942 -> 3942, matched 3942, only-BASE 0, only-TAG 0, pairs with a changed answer 3
     note               gathered 24454 -> 24454, matched 24454, only-BASE 0, only-TAG 0, pairs with a changed answer 111
     rest               gathered 8870 -> 8870, matched 8870, only-BASE 0, only-TAG 0, pairs with a changed answer 7
     tie                gathered 11989 -> 11989, matched 11989, only-BASE 0, only-TAG 0, pairs with a changed answer 1
     matched 1:1, nothing changed: (other classes), clef, dot, fermata, key, ornament, slur, time, tuplet, wedge
Abstention reasons that moved (old -> new; logs_diff.txt has all; decided verdicts that moved are listed there too):
  beethoven5-litolff
   stem_direction                   stem_has_no_head                              0       58      +58
   stem_value                       ambiguous_stem                              726      766      +40
   head_stem                        two_stems                                   178      215      +37
   duration                         not_a_note_mark                             275      300      +25
   stem_value                       not_a_member                               1236     1260      +24
   duration                         beams_ambiguous                             283      261      -22
   stem_direction                   stems_disagree                              842      863      +21
   head_ink_is_a_rest               no_head_refused_on_the_ink                 1644     1663      +19
   unboxed_ink_is_a_rest            claimed_by_another_class                     79       62      -17
   notehead_is_an_eighth_rest       not_refused_as_too_narrow                   104      120      +16
   notehead_is_an_eighth_rest       claimed_by_another_class                     25       13      -12
   notehead_is_not_a_notehead       claim_narrowed:word                          12        1      -11
   tie_pair                         not_a_tie                                  1251     1241      -10
   stem_value                       stem_levels_unread                           41       33       -8
   DECIDED verdicts that moved (quantity: base -> tag): accidental_owner 711 -> 712; arc_kind 3474 -> 3476; head_ink_is_a_rest 21 -> 2; head_stem 9325 -> 9286; notehead_is_not_a_notehead 11863 -> 11876; stem_direction 9386 -> 9307; stem_value 3898 -> 3835; tie_pair 1360 -> 1372; unboxed_ink_is_a_rest 1
   ABSTENTIONS 47295 -> 47447; 32 reasons moved, 91 unchanged
  brahms1-breitkopf
   accidental_owner                 refused_not_an_accidental                    89      138      +49
   accidental_owner                 no_candidate                                557      513      -44
   stem_value                       not_a_member                               1862     1892      +30
   head_stem                        no_stem                                    6195     6172      -23
   dot_role                         ink_owned_by_another_mark                    63       82      +19
   dot_role                         dot_role_ambiguous                          425      406      -19
   stem_value                       no_stem                                    6372     6354      -18
   duration                         not_a_note_mark                            1204     1222      +18
   stem_direction                   stems_disagree                              361      344      -17
   stem_value                       ambiguous_stem                              305      294      -11
   head_stem                        two_stems                                    72       61      -11
   notehead_is_not_a_notehead       claim_narrowed:word                          11        1      -10
   stem_value                       lone_head                                  8305     8296       -9
   notehead_is_an_eighth_rest       not_refused_as_too_narrow                   483      492       +9
   DECIDED verdicts that moved (quantity: base -> tag): accidental_owner 3713 -> 3710; duration 27634 -> 27616; dynamic 6637 -> 6636; head_ink_is_a_rest 2 -> 0; head_stem 17777 -> 17806; notehead_is_not_a_notehead 24383 -> 24396; stem_direction 18588 -> 18604; stem_value 7538 -> 7546; tie_pair 4510 -> 
   ABSTENTIONS 107364 -> 107322; 36 reasons moved, 82 unchanged
The 2.229 product ranking on the new records (fix-actions per page, biggest first; the '10-29 rank' column is FINDINGS.md quoted, not recomputed):
  litolff ranking, fix-actions per page over 8 loaded pages, biggest first by TAG (BASE=base TAG=tag)
  kind                                             BASE/pg    TAG/pg    delta   10-29 rank   (totals BASE -> TAG)
  ties and slurs not written (arcs)                   45.5      45.1     -0.4            -   364 -> 361
  printed notes not written (candidate lost)          21.0      19.0     -2.0            -   168 -> 152
  red bars                                            15.4      13.5     -1.9         27.3   123 -> 108
  unread empty bars                                    7.6       7.6     +0.0         31.0   61 -> 61
  dots abstained (dot_role_ambiguous, specks out; mostly non-dot ink, 2.234)       5.2       5.1     -0.1            -   42 -> 41
  blue notes (check load)                             91.0      90.9     -0.1        138.4   728 -> 727
  blue rests (check load)                              5.8       7.0     +1.2          3.8   46 -> 56
  -- named apart, not ranked (counted once elsewhere, or not a loss; nothing dropped) --
  old tie-pairing refusals no page run witnesses (not lost ties: that path writes nothing since 2.305; ~9 real arcs of 96 sampled)      10.2      10.2     +0.0            -   82 -> 82
  second halves of arcs across a system break (one arc, counted once above)       0.6       0.6     +0.0            -   5 -> 5
  boxes refused as too narrow (mostly not notes: 0 real of 24 sampled; STILL inside the notes row)       4.9       3.8     -1.1            -   39 -> 30
  -- old figures, kept for comparison with earlier nights (boxes; not fix-actions, not additive) --
  ties and slurs not written (boxes, old figure)     205.5     205.2     -0.2         83.0   1644 -> 1642
  pitched heads not written (boxes, old figure)       14.6      13.8     -0.9         34.3   117 -> 110
  BASE old figure 'pitched heads not written (boxes)' 117; the same heads inside the notes row above: value_undecided 86 + no_pitch 0 lost notes (clusters of boxes)
  BASE notes: written 4195 of 4363 printed; named apart (never lost notes): duplicates of a written note 1171 boxes, non-note ink 332 boxes, duplicate with no written twin 15 boxes; candidate lost by fate {'value_undecided': 86, 'owned_no_twin': 3, 'clipped': 12, 'too_narrow': 39, 'other': 28}
  BASE arcs: old-box refusals 45 + page runs read and not written 319; named apart: old tie-pairing refusals 82, system-break second halves 5, boxes replaced by a written page arc 829, old box path retired 549 (bookkeeping boxes), boxes that are no arc 311, unwitnessed page runs 0 (mostly fakes; counting them: 364)
  TAG old figure 'pitched heads not written (boxes)' 110; the same heads inside the notes row above: value_undecided 79 + no_pitch 0 lost notes (clusters of boxes)
  TAG notes: written 4183 of 4335 printed; named apart (never lost notes): duplicates of a written note 1169 boxes, non-note ink 360 boxes, duplicate with no written twin 14 boxes; candidate lost by fate {'value_undecided': 79, 'owned_no_twin': 3, 'clipped': 12, 'too_narrow': 30, 'other': 28}
  TAG arcs: old-box refusals 44 + page runs read and not written 317; named apart: old tie-pairing refusals 82, system-break second halves 5, boxes replaced by a written page arc 830, old box path retired 549 (bookkeeping boxes), boxes that are no arc 311, unwitnessed page runs 0 (mostly fakes; counting them: 361)
  BASE dots row: 59 abstained dot_role_ambiguous, 17 of them dot-class boxes under the stroke floor (specks) -> 42 counted
  TAG dots row: 58 abstained dot_role_ambiguous, 17 of them dot-class boxes under the stroke floor (specks) -> 41 counted
  brahms ranking, fix-actions per page over 8 loaded pages, biggest first by TAG (BASE=base TAG=tag)
  kind                                             BASE/pg    TAG/pg    delta   10-29 rank   (totals BASE -> TAG)
  ties and slurs not written (arcs)                   37.8      37.5     -0.2            -   302 -> 300
  printed notes not written (candidate lost)          17.6      15.6     -2.0            -   141 -> 125
  red bars                                            11.5      10.9     -0.6         20.5   92 -> 87
  dots abstained (dot_role_ambiguous, specks out; mostly non-dot ink, 2.234)      10.0       9.0     -1.0            -   80 -> 72
  unread empty bars                                    1.2       1.1     -0.1         14.5   10 -> 9
  blue notes (check load)                             57.0      56.9     -0.1        107.0   456 -> 455
  blue rests (check load)                              9.4       9.1     -0.2         13.2   75 -> 73
  -- named apart, not ranked (counted once elsewhere, or not a loss; nothing dropped) --
  old tie-pairing refusals no page run witnesses (not lost ties: that path writes nothing since 2.305; ~9 real arcs of 96 sampled)      25.4      25.4     +0.0            -   203 -> 203
  second halves of arcs across a system break (one arc, counted once above)       2.1       2.1     +0.0            -   17 -> 17
  boxes refused as too narrow (mostly not notes: 0 real of 24 sampled; STILL inside the notes row)       4.0       2.9     -1.1            -   32 -> 23
  -- old figures, kept for comparison with earlier nights (boxes; not fix-actions, not additive) --
  ties and slurs not written (boxes, old figure)     388.9     388.6     -0.2        160.0   3111 -> 3109
  pitched heads not written (boxes, old figure)        7.8       7.0     -0.8         46.3   62 -> 56
  BASE old figure 'pitched heads not written (boxes)' 62; the same heads inside the notes row above: value_undecided 56 + no_pitch 0 lost notes (clusters of boxes)
  BASE notes: written 4708 of 4849 printed; named apart (never lost notes): duplicates of a written note 1016 boxes, non-note ink 1139 boxes, duplicate with no written twin 12 boxes; candidate lost by fate {'value_undecided': 56, 'owned_no_twin': 5, 'clipped': 7, 'too_narrow': 32, 'other': 41}
  BASE arcs: old-box refusals 30 + page runs read and not written 272; named apart: old tie-pairing refusals 203, system-break second halves 17, boxes replaced by a written page arc 2003, old box path retired 619 (bookkeeping boxes), boxes that are no arc 2544, unwitnessed page runs 0 (mostly fakes; counting them: 302)
  TAG old figure 'pitched heads not written (boxes)' 56; the same heads inside the notes row above: value_undecided 50 + no_pitch 0 lost notes (clusters of boxes)
  TAG notes: written 4710 of 4835 printed; named apart (never lost notes): duplicates of a written note 1018 boxes, non-note ink 1154 boxes, duplicate with no written twin 11 boxes; candidate lost by fate {'value_undecided': 50, 'owned_no_twin': 6, 'clipped': 8, 'too_narrow': 23, 'other': 38}
  TAG arcs: old-box refusals 30 + page runs read and not written 270; named apart: old tie-pairing refusals 203, system-break second halves 17, boxes replaced by a written page arc 2003, old box path retired 619 (bookkeeping boxes), boxes that are no arc 2544, unwitnessed page runs 0 (mostly fakes; counting them: 300)
  BASE dots row: 109 abstained dot_role_ambiguous, 29 of them dot-class boxes under the stroke floor (specks) -> 80 counted
  TAG dots row: 101 abstained dot_role_ambiguous, 29 of them dot-class boxes under the stroke floor (specks) -> 72 counted
Files (machine-local, /Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare):
  beethoven5-litolff musicxml  3.9 MB
  beethoven5-litolff ly  0.5 MB
  beethoven5-litolff pdf  4.7 MB
  brahms1-breitkopf musicxml  7.3 MB
  brahms1-breitkopf ly  0.6 MB
  brahms1-breitkopf pdf  9.8 MB

Surprising / worse (rule-derived candidates; a human reads each against the print):
  - Litolff: notes reaching the file DOWN 9331 -> 9291
  - Litolff: unread bars UP 105 -> 106
  - Brahms : notes reaching the file DOWN 16177 -> 16173

== Process: how we got it
== commits
BASE 9d71ce4907e7c2c214f3b739ded0b805af8b1c71  TAG 1784571d3d30ee2638649414d088eaa95b492330
git log --oneline 9d71ce490..1784571d3: 196 commits (49 merges, 147 non-merge)
changed under tools/omr: 89 files changed, 10016 insertions(+), 190 deletions(-)
files changed by area: tests 62, staged 27

== ROADMAP items named in commit subjects (19; one line each, with the commit, in /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/project-status-next-steps-cfb8e2/benchmarks/acceptance/overnight/20261208-night/process.txt):
  2.288 2.369 2.373 2.378 2.383 2.384 2.385 2.386 2.388 2.389 2.390 2.391 2.393 2.395 2.396 2.397 2.398 2.399 2.400
== 'Land' commits (the ones that flip a default)
  ff2a1fd2e Land 2.389 r3 ON: OMR_SLASH_NO_PAPER and OMR_DOUBLE_SHARP_NEEDS_A_HEAD default ON (Sean 2026-12-06: "Land with both on")
  0b3511a7e Land ROADMAP 2.378 stage 6l ON: OMR_BARLINE_CLAIM_FIRST default ON (Sean 2026-12-06: Yes)
  aeec5bf61 Land 2.386 r9 ON: OMR_STEM_GROUP_BY_INK default ON (Sean 2026-12-06: "Land stems now.")
  49ee9c5f4 Land 2.386 r10 ON: OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM default ON (Sean 2026-12-07: "Land it")
  a4267a408 Land 2.383 r7 ON: OMR_INK_GATE_NAMED_INK + OMR_INK_GATE_MORE_DECIDERS default ON (Sean 2026-12-07: "Land with both on")
  9d7bae5ef Land 2.378 stages 6k+6m OFF: OMR_HAIRPIN_PAGE_INK default OFF (Sean 2026-12-07: Fix the doubling then land)
  0c5ec00bd Land ROADMAP 2.391 + 2.390 r2 ON: OMR_BEAM_PIECE_IS_NOT_A_HEAD, OMR_ACCIDENTAL_LETTER_SHARP, OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN default ON (Sean 2026-12-08: Land bot
  ca492e769 Land ROADMAP 2.399 + 2.400 r2 ON: OMR_NO_STEM_SEEN_IS_NOT_READ, OMR_WHITE_INSIDE_THE_HEAD default ON (Sean 2026-12-08: On)

== flag DEFAULTS that differ (same AST scanner on both trees; ON = the default state)
flag                               BASE     TAG      GATHER? read in (TAG tree)
OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN absent   ON       no      export.py
OMR_ACCIDENTAL_LETTER_SHARP        absent   ON       YES     page_accidental_ink.py
OMR_BARLINE_CLAIM_FIRST            absent   ON       no      claim_order.py, page_pass.py
OMR_BEAM_PIECE_IS_NOT_A_HEAD       absent   ON       no      adjudicators/beam_piece_ink.py, adjudicators/notehead_precision.py
OMR_BRACKET_OWN_INK                absent   ON       YES     adjudicators/stroke_owner.py, bracket_ink.py, claim_order.py
OMR_DOUBLE_SHARP_NEEDS_A_HEAD      absent   ON       no      adjudicators/family_precision.py, adjudicators/unboxed_rest.py
OMR_GATHER_LEDGER_EARLY            absent   ON       YES     gather.py, page_pass.py
OMR_HAIRPIN_PAGE_INK               absent   ON       YES     gather.py
OMR_HAIRPIN_STAFF_ABOVE            absent   ON       YES     adjudicators/stroke_owner.py, gather.py, hairpin_reach.py
OMR_INK_GATE_MORE_DECIDERS         absent   ON       no      adjudicators/family_precision.py, adjudicators/notehead_precision.py, adjudicators/unboxed_rest.py
OMR_INK_GATE_NAMED_INK             absent   ON       no      ink_owner.py
OMR_NO_STEM_SEEN_IS_NOT_READ       absent   ON       no      adjudicators/rhythm.py, export.py
OMR_SLASH_NO_PAPER                 absent   ON       no      page_tremolo.py
OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG absent   OFF      no      adjudicators/rhythm.py, stem_group_ink.py
OMR_STEM_FROM_PAGE_INK             absent   OFF      no      adjudicators/rhythm.py
OMR_STEM_GROUP_BY_INK              absent   ON       no      adjudicators/rhythm.py, stem_group_ink.py
OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM absent   ON       no      stem_group_ink.py
OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL absent   OFF      no      stroke_owner.py
OMR_WHITE_INSIDE_THE_HEAD          absent   ON       no      adjudicators/rhythm.py, adjudicators/unison_two.py
OMR_WHOLE_REST_HANGS_FROM_LOCAL_LINE absent   ON       no      adjudicators/rhythm.py
OMR_WORD_OWN_INK                   OFF      ON       YES     adjudicators/stroke_owner.py, claim_order.py, gather.py
(21 flags changed default; 226 flags seen by the scan at BASE, 246 at TAG)

== every OMR_* NAME in non-test source: added since BASE (20) / gone (0)  [catches value flags the scan misses]

blind spot: a flag read through a path the scan cannot parse and already present at BASE is NOT listed even if its default moved.


-- the two runs, from their logs and records
wall (summary.txt)   BASE ref origin/main commit 9d71ce4907e7c2c214f3b739ded0b805af8b1c71 through infer start 2026-12-03T03:45:05Z  | done 2026-12-03T10:24:04Z total_wall_min 398
                     TAG  ref origin/main commit 1784571d3d30ee2638649414d088eaa95b492330 through infer start 2026-12-08T09:17:12Z  | done 2026-12-08T15:40:12Z total_wall_min 383
== beethoven5-litolff
  wall min  BASE 88  TAG 85   (exit codes 0 / 0)
  ── EVALUATE: 22232 fired, 267838 skipped
  -> ── EVALUATE: 22224 fired, 267914 skipped
  ── INFER: 101 inferred, 63 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
  -> ── INFER: 102 inferred, 63 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
  LOG warnings/errors (lines matching warn|error|traceback|exception|failed|warning sign): BASE 3, TAG 3
  TAG: ⚠️ checked_nothing (never two independent signals -- corroborated NOTHING, however busy it looks): ['instrument_across_systems', 'key_signature_across_systems', 'measure_count_across_staves']
  TAG: ⚠️ DISAGREEMENTS: 4 (each implicates its WHOLE group, not its dissenter)
  TAG: ── INFER: 102 inferred, 63 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
== brahms1-breitkopf
  wall min  BASE 310  TAG 297   (exit codes 0 / 0)
  ── EVALUATE: 55636 fired, 711548 skipped
  -> ── EVALUATE: 55639 fired, 711533 skipped
  LOG warnings/errors (lines matching warn|error|traceback|exception|failed|warning sign): BASE 3, TAG 3
  TAG: ⚠️ checked_nothing (never two independent signals -- corroborated NOTHING, however busy it looks): ['clef_across_systems', 'instrument_across_systems', 'key_signature_across_systems', 'measure_count_a
  TAG: ⚠️ DISAGREEMENTS: 19 (each implicates its WHOLE group, not its dissenter)
  TAG: ── INFER: 172 inferred, 0 skipped  ⚠️ every one is LABELLED and supersedes a recorded narrowing
== beethoven5-litolff
beethoven5-litolff-mvt1-whole-20261202-night.record.json
  722 MB  commit 9d71ce4907e7c2c214f3b739ded0b805af8b1c71 dirty=False  weight routing routed/scanned
  rows {'observations': 597576, 'abstentions': 77978, 'verdicts': 207350}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "1-16", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
beethoven5-litolff-mvt1-whole-20261208-night.record.json
  748 MB  commit 1784571d3d30ee2638649414d088eaa95b492330 dirty=False  weight routing routed/scanned
  rows {'observations': 597589, 'abstentions': 77994, 'verdicts': 207344}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "1-16", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
SETTINGS/ENV difference first -> last record (IDENTICAL): 
== brahms1-breitkopf
brahms1-breitkopf-mvt1-whole-20261202-night.record.json
  2318 MB  commit 9d71ce4907e7c2c214f3b739ded0b805af8b1c71 dirty=False  weight routing routed/scanned
  rows {'observations': 1461012, 'abstentions': 165701, 'verdicts': 480343}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "0-26", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
brahms1-breitkopf-mvt1-whole-20261208-night.record.json
  2368 MB  commit 1784571d3d30ee2638649414d088eaa95b492330 dirty=False  weight routing routed/scanned
  rows {'observations': 1460627, 'abstentions': 165729, 'verdicts': 480345}
  settings {"args": {"against": null, "cell_map": null, "conf": 0.25, "dpi": 600, "imgsz": null, "ink_rows": false, "movements": null, "no_roster": false, "no_weight_routing": false, "ocr": true, "pages": "0-26", "pdf": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf", "route_weights": false, "sheet": null, "surya": true, "through": "infer", "weights": "auto", "work_id": null}, "env_overrides": {"OMR_SURYA_KEEP_ALIVE": "0"}}
SETTINGS/ENV difference first -> last record (IDENTICAL):

-- record size and what grew (record_growth.py; rows by array and quantity, ~bytes = len(json) of each row)
== beethoven5-litolff
file size MB: BASE 722  TAG 748   (x1.03)
  observations  rows   597576 ->   597589   ~MB    273 ->    273
  abstentions   rows    77978 ->    77994   ~MB     26 ->     26
  verdicts      rows   207350 ->   207344   ~MB    445 ->    472
biggest growth by ~bytes (array / quantity: rows, ~MB):
  verdicts      ledger_is_not_a_ledger             rows     7659 ->     7659   ~MB    8.7 ->   24.6
  verdicts      stem_direction                     rows    12039 ->    12039   ~MB    9.3 ->   13.6
  verdicts      dynamic_is_not_a_dynamic           rows     1602 ->     1602   ~MB    1.0 ->    4.8
  verdicts      notehead_is_not_a_notehead         rows    12039 ->    12039   ~MB   53.5 ->   55.1
  verdicts      notehead_is_a_whole_rest           rows    12039 ->    12039   ~MB    7.2 ->    8.1
  verdicts      duration                           rows    16695 ->    16688   ~MB   47.0 ->   47.8
  observations  claimed_area                       rows    25109 ->    25119   ~MB   12.1 ->   12.2
  verdicts      articulation_is_not_an_articulation rows       21 ->       21   ~MB    0.0 ->    0.1
  verdicts      head_stem                          rows    12039 ->    12039   ~MB   10.4 ->   10.4
  verdicts      tuplet_marker_is_not_a_marker      rows       12 ->       12   ~MB    0.0 ->    0.1
  verdicts      arpeggiato_is_not_an_arpeggiato    rows     1900 ->     1900   ~MB    5.4 ->    5.4
  verdicts      glyph_owner                        rows    10145 ->    10145   ~MB   26.8 ->   26.8
  verdicts      unboxed_ink_is_a_rest              rows     1665 ->     1665   ~MB    1.7 ->    1.7
  verdicts      tie_pair                           rows     3512 ->     3512   ~MB    2.7 ->    2.7
== brahms1-breitkopf
file size MB: BASE 2318  TAG 2368   (x1.02)
  observations  rows  1461012 ->  1460627   ~MB    678 ->    678
  abstentions   rows   165701 ->   165729   ~MB     57 ->     57
  verdicts      rows   480343 ->   480345   ~MB   1664 ->   1719
biggest growth by ~bytes (array / quantity: rows, ~MB):
  verdicts      ledger_is_not_a_ledger             rows     7817 ->     7817   ~MB   12.0 ->   29.5
  verdicts      stem_direction                     rows    24454 ->    24454   ~MB   25.7 ->   37.3
  verdicts      notehead_is_not_a_notehead         rows    24454 ->    24454   ~MB  115.1 ->  124.1
  verdicts      dynamic_is_not_a_dynamic           rows     3942 ->     3942   ~MB    2.5 ->   11.2
  verdicts      articulation_is_not_an_articulation rows     1474 ->     1474   ~MB    0.9 ->    3.7
  verdicts      stroke_owner                       rows     6699 ->     6699   ~MB  127.6 ->  129.9
  verdicts      notehead_is_a_whole_rest           rows    24454 ->    24454   ~MB   15.1 ->   17.1
  observations  claimed_area                       rows    49352 ->    48969   ~MB   25.8 ->   26.1
  verdicts      arc_is_not_an_arc                  rows    16697 ->    16697   ~MB   48.7 ->   49.0
  verdicts      duration                           rows    35292 ->    35297   ~MB  212.5 ->  212.7
  verdicts      accidental_is_not_an_accidental    rows     6540 ->     6540   ~MB   17.5 ->   17.8
  verdicts      rest_is_not_a_rest                 rows     8871 ->     8871   ~MB   31.9 ->   31.9
  verdicts      arpeggiato_is_not_an_arpeggiato    rows      856 ->      856   ~MB    2.5 ->    2.5
  verdicts      dynamic                            rows     6699 ->     6699   ~MB   10.2 ->   10.2

What the logs and records do NOT carry, so it is not estimated here: per-stage wall time (the run prints none), detector or OCR call counts, 
peak memory. Proxies that ARE recorded: pages, record size, row counts (above), EVALUATE fired/skipped and INFER inferred/skipped (logs_diff).

== Apples to oranges (read before believing any delta above)
1. The TAG tree is NOT the BASE tree plus one change: git log --oneline 9d71ce490..1784571d3: 196 commits (49 merges, 147 non-merge). That is the point of the night, but it means no delta below has ONE cause; causes come from `readout diff` per family and the lanes' own reports.
2. Flags that act in GATHER and did not exist (or were off) at BASE -- the records differ in what was SEEN, not only decided: OMR_ACCIDENTAL_LETTER_SHARP, OMR_BRACKET_OWN_INK, OMR_GATHER_LEDGER_EARLY, OMR_HAIRPIN_PAGE_INK, OMR_HAIRPIN_STAFF_ABOVE, OMR_WORD_OWN_INK
3. Flags absent at BASE (the baseline lacked the mechanism entirely): 20 (OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN, OMR_ACCIDENTAL_LETTER_SHARP, OMR_BARLINE_CLAIM_FIRST, OMR_BEAM_PIECE_IS_NOT_A_HEAD, OMR_BRACKET_OWN_INK, OMR_DOUBLE_SHARP_NEEDS_A_HEAD, OMR_GATHER_LEDGER_EARLY, OMR_HAIRPIN_PAGE_INK, OMR_HAIRPIN_STAFF_ABOVE, OMR_INK_GATE_MORE_DECIDERS, OMR_INK_GATE_NAMED_INK, OMR_NO_STEM_SEEN_IS_NOT_READ, OMR_SLASH_NO_PAPER, OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG, OMR_STEM_FROM_PAGE_INK, OMR_STEM_GROUP_BY_INK, OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM, OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL, OMR_WHITE_INSIDE_THE_HEAD, OMR_WHOLE_REST_HANGS_FROM_LOCAL_LINE)
4. BASE as run (tree 9d71ce490) vs the same BASE record re-exported by this tree (5e8022109): they DIFFER in beethoven5.arcs_count, brahms1.arcs_count -- exporter/acceptance changes move the headline with NO new gather; the middle column in the headline is the fair BASE
5. Judged tiles: BASE and TAG both scored NOW by the same scorer on the same index (judged_compare.py), so the d51e3967c scorer change (written values incl. blue) cannot show up as a move. The numbers in the 20261022-night README (159/32/6 Litolff, 142/21/5 Brahms) were the old scorer and are NOT comparable with the ones above.
6. Ranking and 'what changed in the file': both arms exported by THIS tree's exporter from the records' SAVED verdicts (no re-adjudication), so an exporter change between the commits is in neither delta. The ranking's page sample is the frozen one (benchmarks/lane-report/sample.json); 'whole movement' lines use every page holding staves. The '10-29 rank' column came from a DIFFERENT gather (main 1b47854a4, sample pages only) and is quoted, not recomputed.
7. Settings/env: the provenance settings/env difference first -> last record (IDENTICAL): Provenance records only explicit env overrides (OMR_SURYA_KEEP_ALIVE) and CLI args, NOT the whole shell environment: an inherited OMR_* variable at BASE cannot be ruled out. The TAG process's environment snapshot: not captured (the gather had already exited)
8. Detector weights: 20261202-night -> deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt; 20261208-night -> deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt; same file name. that file's mtime is 2026-09-04 (before both nights) -> unchanged on disk
9. Walls are single runs on a shared box: the overnight box load (other lanes, the web app, other agents) is not recorded, so a wall-minute delta of a few minutes is noise.
10. Machine-local inputs not versioned here: the PDFs under library/ and omr-weights/ (same paths both nights); page range comes from each record's provenance args.pages (SETTINGS diff above).
