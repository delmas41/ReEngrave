2.596 r1 (a study; no pipeline change). From the repo root, in order (WORK = a scratch dir):
  zsh measure/run_main.sh WORK              re-adjudicate the saved page records (manager's data_2594: Litolff pp1-3, Brahms pp0-1) on main, export, bar_truth score
  ARM_XML=WORK/P.main.musicxml python3 measure/export_fates.py WORK/P.main.readj.record.json WORK/P.fates.json   (P = litolff, brahms)
        export again (byte-identical to the arm's file, checked) keeping each box's placement fate + a compact verdict extract
  python3 measure/analyze.py WORK WORK/popA.json > popA.txt     population A: every head held back for value on his 3 pages, matched to his truth
  python3 measure/already_written.py WORK > already.txt          heads narrowed at some stage that the file writes today, by rule
  python3 measure/pop_b.py <frozen-sample work dir> P > data/popB_P.txt   population B, size only (streams the OFF mini-record)
  python3 measure/sheet.py WORK/popA.json out/print/2596-r1      the crop sheet (print, 600 dpi; the box is the reader's detector box)
Control: red bars 17 / 9 and blue 182 / 114 reproduce the 2.594 landing (data/run_main_summary.txt).
