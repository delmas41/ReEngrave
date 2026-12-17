2.595 round 1 (no records here; scratch paths in the commands). From the repo root, in order:
  zsh measure/run_main.sh OUT DATA      re-adjudicate the saved records with main's defaults, export, bar_truth score (A's baseline)
  python3 measure/count.py FILE SCORE.json ITEMS.json    A: his ties and slurs by class and by what the file says -> data/count_*
  zsh measure/run_probe.sh OUT DATA     the same re-adjudication with the binder and stem_tips instrumented (probe.py)
  python3 measure/trace.py / classify.py   B: each not-right item into the record, first losing step, likeness tags -> data/trace_*, class_*
  python3 measure/stems.py              C, IDEA 2: every arc end against every stem box within 1.0 space -> data/stems_*
  python3 measure/idea1.py              C, IDEA 1: runs not written today, drawable ones, what later deciders say -> data/idea1_*
  python3 measure/sheet.py              diagnostic crops (OURS, not owner tiles): data/L1_chords, L2_step, B1_stacked, B2_notes
