2.594 round 3 (no records here; scripts point at the lane's scratch, edit S= to rerun).
queries/probe.py      re-adjudicate a saved gathered record with the page-arc binder instrumented: every binder call's ends, extension, trace ends, heads (ink centre, box, stem tips, usable)
queries/ana.py        per arc END: gap to its note's head ink / stem, across (head widths) / along (spaces), stem side or head side, aim of the last stretch; judged = the run's bar in the owner's bar truth
queries/dist.py       the distributions per group and plate -> data/end_measures.txt
queries/reach_groups.py  2.338's reach (ink_reach) per group -> data/reach_groups.txt
queries/cont.py       pieces that continue another curve: gap and turn between one piece's end and the next start -> data/continues.txt
queries/step3.py      OMR_ARC_END_BY_INK case by case (probe ON vs OFF) -> data/end_by_ink_case_by_case.txt
queries/capture.py    the binder inputs of named runs -> tools/omr/tests/data_arc_end_at_its_stem_2594.json.gz
queries/stem.sh       the arm: OMR_ARC_END_AT_ITS_STEM re-adjudicated on top of the round-1 switches; cmp_*/hid_* are its compare vs ON (on2)
data/stem_both_vs_on.txt  every bar-truth item that moved, ON -> ON + OMR_ARC_END_AT_ITS_STEM + OMR_NOT_DROPPED_ARC_BOTH_NOTES (scored with the fixed scorer)
queries/sheet.py      diagnostic crop sheets (ours, not owner tiles)
